// Package bot answers Telegram and WhatsApp messages: subscriptions, zone lookups, unsubscribes,
// answers to the reminders and cut reports.
package bot

import (
	"context"
	"encoding/json"
	"errors"
	"fmt"
	"log/slog"
	"regexp"
	"slices"
	"strconv"
	"strings"
	"time"

	"aguagdl/api/internal/colonias"
	"aguagdl/api/internal/geo"
	"aguagdl/api/internal/rotation"
	"aguagdl/api/internal/store"
	"aguagdl/api/internal/tg"
	"aguagdl/api/internal/wa"
)

type Store = store.BotStore

type Sender interface {
	Send(ctx context.Context, m wa.Message) (string, error)
}

type TelegramSender interface {
	Send(ctx context.Context, m tg.Message) (int64, error)
	AnswerCallback(ctx context.Context, id string) error
}

// User is who a message came from: a WhatsApp user (business-scoped ID and phone)
// or a Telegram chat.
type User struct {
	Channel string
	ID      string
	Phone   string
}

// Reply is one outgoing message; each channel renders it its own way.
type Reply struct {
	Text          string
	Choices       []Choice // a list on WhatsApp, buttons on Telegram
	Button        string   // the WhatsApp list's button label
	AskLocation   bool     // Telegram: show a button that shares the location
	CloseKeyboard bool     // Telegram: hide that button again
}

type Choice struct{ ID, Title, Description string }

type Bot struct {
	Store         Store
	Sender        Sender
	Schedule      *rotation.Schedule
	Zones         *geo.Zones
	Colonias      *colonias.Index
	BaseURL       string
	PhoneNumberID string // ignore webhooks for other numbers on the same app, e.g. Meta's test number
	ReminderHour  int
	RemindersOn   bool // WhatsApp reminders
	Telegram      TelegramSender
	TelegramOn    bool                                  // Telegram reminders
	NightCap      int                                   // refuse subscriptions that would push a night's reminders past this; 0 = no limit
	Alert         func(ctx context.Context, msg string) // optional, e.g. a failed heartbeat
	Now           func() time.Time
	Log           *slog.Logger

	queue *[]queued // replies held until the inbound message's transaction commits
}

type queued struct {
	To    User
	Reply Reply
}

var (
	zoneRe     = regexp.MustCompile(`^(?:ZONA ?)?([1-7])$`)
	zoneStopRe = regexp.MustCompile(`^BAJA (?:ZONA )?([1-7])$`)
	badZoneRe  = regexp.MustCompile(`^ZONA ?\d*$`)
	stopWords  = []string{"BAJA", "ALTO", "STOP", "DARME DE BAJA", "DEJAR DE RECIBIR AVISOS"}
	// cancelWords back out of a list of colonias or zones; they don't unsubscribe.
	cancelWords = []string{"CANCELAR", "CANCELA", "CANCEL"}
	// answerWords are typed answers to the reminders' questions, whose buttons carry the
	// answer: «Ya no» to «¿Ahorita tienes agua?» must not unsubscribe or search colonias.
	answerWords = []string{"SI", "NO", "YA NO", "SI HAY", "NO HAY", "YA NO HAY", "NO HAY AGUA", "YA NO HAY AGUA", "SIN AGUA", "CON AGUA",
		"YA SE FUE", "SE FUE", "SI TENGO", "NO TENGO", "YA NO TENGO", "POCA", "POQUITA", "POCA AGUA", "POCA PRESION", "BAJA PRESION",
		"YA REGRESO", "YA LLEGO", "YA HAY", "YA HAY AGUA", "REGRESO NORMAL", "NO HA REGRESADO", "NO HA LLEGADO", "TODAVIA NO", "AUN NO",
		"TURBIA", "SUCIA", "CON OLOR"}
	helpWords   = []string{"AYUDA", "MENU", "INFO", "OPCIONES"}
	reportWords = []string{"REPORTAR", "REPORTE", "REPORTAR CORTE"}
	pipaWords   = []string{"PIPA", "PIPAS", "PEDIR PIPA", "SIAPA", "SIAPATEL"}
	writeWords  = []string{"ESCRIBIR", "ESCRIBE", "CONGRESO", "DIPUTADOS"}
	greetWords  = []string{"HOLA", "BUENAS", "BUENOS DIAS", "BUENAS TARDES", "BUENAS NOCHES", "AVISOS", "INICIO", "EMPEZAR"}
	// Municipios span several zones; "TLAQUEPAQUE" is also a colonia in Guadalajara's zone 7.
	municipios = map[string]string{"GUADALAJARA": "Guadalajara", "ZAPOPAN": "Zapopan", "TLAQUEPAQUE": "Tlaquepaque", "SAN PEDRO TLAQUEPAQUE": "San Pedro Tlaquepaque", "TONALA": "Tonalá"}
)

// Handle processes one webhook payload. Returning an error makes Meta retry it later.
func (b *Bot) Handle(ctx context.Context, p wa.Payload) error {
	for _, e := range p.Entry {
		for _, c := range e.Changes {
			if c.Field != "messages" || (b.PhoneNumberID != "" && c.Value.Metadata.PhoneNumberID != "" && c.Value.Metadata.PhoneNumberID != b.PhoneNumberID) {
				continue
			}
			for _, st := range c.Value.Statuses {
				reminder, err := b.Store.UpdateStatus(ctx, st.ID, st.Status)
				if err != nil {
					return err
				}
				if st.Status != "failed" {
					continue
				}
				errs := fmt.Sprintf("%.200s", fmt.Sprint(st.Errors))
				b.Log.Warn("delivery failed", "reminder", reminder, "errors", errs)
				if reminder && b.Alert != nil {
					b.Alert(ctx, "a reminder was not delivered: "+errs)
				}
			}
			for _, m := range c.Value.Messages {
				if err := b.handleMessage(ctx, m, c.Value.Contacts); err != nil {
					return err
				}
			}
		}
	}
	return nil
}

func (b *Bot) handleMessage(ctx context.Context, m wa.Inbound, contacts []wa.Contact) error {
	r := User{Channel: store.WhatsApp, ID: m.FromUserID, Phone: m.From}
	for _, c := range contacts {
		if r.ID == "" && c.WaID == m.From {
			r.ID = c.UserID
		}
	}
	return b.process(ctx, m.ID, func(w *Bot) error { return w.route(ctx, r, m) })
}

// process runs one inbound message. The command, its deduplication marker and its
// replies commit together before any HTTP call: a failed reply must never let a retried
// delivery replay a completed command, but the retry still sends the replies refused.
func (b *Bot) process(ctx context.Context, id string, handle func(*Bot) error) error {
	err := b.Store.ProcessInbound(ctx, id, func(tx Store) error {
		var replies []queued
		worker := *b
		worker.Store, worker.queue = tx, &replies
		if err := handle(&worker); err != nil {
			return err
		}
		for _, q := range replies {
			body, err := json.Marshal(q)
			if err != nil {
				return err
			}
			if err := tx.QueueReply(ctx, id, q.To.Channel, q.To.ID, q.To.Phone, body); err != nil {
				return err
			}
		}
		return nil
	})
	if err != nil {
		return err
	}
	return b.Store.SendReplies(ctx, id, func(body []byte) error {
		var q queued
		if err := json.Unmarshal(body, &q); err != nil {
			b.Log.Error("queued reply unreadable", "err", err)
			return nil
		}
		return b.deliver(ctx, q.To, q.Reply)
	})
}

func (b *Bot) route(ctx context.Context, r User, m wa.Inbound) error {
	switch {
	case m.Type == "reaction":
		// A 👍 on a reminder needs no answer.
		return nil
	case m.Type == "system" && m.System != nil:
		return b.onUserChanged(ctx, r, m.System)
	case m.Type == "text" && m.Text != nil:
		return b.onText(ctx, r, m.Text.Body)
	case m.Type == "location" && m.Location != nil:
		return b.onLocation(ctx, r, m.Location.Latitude, m.Location.Longitude)
	case m.Type == "button" && m.Button != nil && m.Button.Payload == "BAJA":
		return b.unsubscribe(ctx, r)
	case m.Type == "button" && m.Button != nil:
		return b.onText(ctx, r, m.Button.Text)
	case m.Type == "interactive" && m.Interactive != nil && m.Interactive.ListReply != nil:
		return b.onPayload(ctx, r, m.Interactive.ListReply.ID)
	case m.Type == "interactive" && m.Interactive != nil && m.Interactive.ButtonReply != nil:
		return b.onPayload(ctx, r, m.Interactive.ButtonReply.ID)
	}
	return b.text(ctx, r, msgUnsupported)
}

func (b *Bot) onText(ctx context.Context, r User, body string) error {
	n := colonias.Normalize(body)
	switch {
	case n == "" || slices.Contains(helpWords, n):
		return b.text(ctx, r, msgHelp(b.BaseURL, r.Channel))
	case slices.Contains(stopWords, n):
		return b.unsubscribe(ctx, r)
	case zoneStopRe.MatchString(n):
		zone, _ := strconv.Atoi(zoneStopRe.FindStringSubmatch(n)[1])
		return b.unsubscribeZone(ctx, r, zone)
	case slices.Contains(cancelWords, n):
		return b.text(ctx, r, msgCancelled)
	case slices.Contains(answerWords, n):
		return b.text(ctx, r, msgUseButtons(b.BaseURL))
	case slices.Contains(reportWords, n):
		return b.reportLastCut(ctx, r)
	case slices.Contains(pipaWords, n):
		return b.text(ctx, r, msgPipa(b.BaseURL))
	case slices.Contains(writeWords, n) && r.Channel == store.Telegram:
		return b.text(ctx, r, msgWrite(b.BaseURL))
	case zoneRe.MatchString(n):
		zone, _ := strconv.Atoi(zoneRe.FindStringSubmatch(n)[1])
		return b.subscribe(ctx, r, zone)
	case strings.HasPrefix(n, "HOLA ") || slices.Contains(greetWords, n):
		return b.greet(ctx, r)
	case municipios[n] != "":
		return b.text(ctx, r, msgMunicipio(municipios[n]))
	case badZoneRe.MatchString(n) || len([]rune(n)) < 3 || len([]rune(body)) > colonias.MaxQuery:
		return b.text(ctx, r, msgHelp(b.BaseURL, r.Channel))
	}
	matches, exact := b.Colonias.Search(body, 10)
	// Even an exact match asks: a colonia of the same name elsewhere can be in another zone.
	if others := b.Colonias.Others(body); len(others) > 0 {
		return b.otherColonias(ctx, r, others, matches)
	}
	switch {
	case len(matches) == 0:
		return b.text(ctx, r, msgNotFound(strings.TrimSpace(body)))
	case exact && len(matches) == 1:
		return b.onColonia(ctx, r, matches[0])
	}
	text := msgPickColonia
	if len(matches) == 1 {
		text = msgPickOneColonia
	}
	return b.reply(ctx, r, Reply{Text: text, Button: labelSeeColonias, Choices: coloniaChoices(matches)})
}

func coloniaChoices(matches []colonias.Colonia) []Choice {
	choices := make([]Choice, len(matches))
	for i, c := range matches {
		label := zoneLabel(c.Zones)
		choices[i] = Choice{ID: "C:" + c.Key(), Title: c.Name, Description: municipioName(c.Municipio) + " · " + strings.ToUpper(label[:1]) + label[1:]}
	}
	return choices
}

// otherColonias answers for colonias that exist but aren't on SIAPA's rotation list,
// and still offers the look-alike names that are on it.
func (b *Bot) otherColonias(ctx context.Context, r User, others []colonias.Other, matches []colonias.Colonia) error {
	lines := make([]string, len(others))
	for i, o := range others {
		lines[i] = msgOtherColonia(o.Name, municipioName(o.Municipio), o.Zones)
	}
	text := strings.Join(lines, "\n\n")
	if len(matches) == 0 {
		return b.text(ctx, r, text)
	}
	more := msgOrOneOfThese
	if len(matches) == 1 {
		more = msgOrThisOne
	}
	return b.reply(ctx, r, Reply{Text: text + "\n\n" + more, Button: labelSeeColonias, Choices: coloniaChoices(matches)})
}

// onUserChanged follows a subscriber to a new number or business-scoped user ID,
// so reminders stop going to a number that may now belong to someone else.
func (b *Bot) onUserChanged(ctx context.Context, r User, sys *wa.System) error {
	if sys.Type != "user_changed_number" && sys.Type != "user_changed_user_id" {
		return nil
	}
	old := sys.PreviousUserID
	if old == "" {
		old = r.ID
	}
	return b.Store.ChangeUser(ctx, old, r.Phone, sys.UserID, sys.WaID)
}

func (b *Bot) onLocation(ctx context.Context, r User, lat, lon float64) error {
	zones := b.scheduled(b.Zones.Lookup(lat, lon))
	switch len(zones) {
	case 0:
		return b.text(ctx, r, msgOutside)
	case 1:
		return b.subscribe(ctx, r, zones[0])
	}
	return b.pickZone(ctx, r, msgPickZoneAtPoint, zones)
}

func (b *Bot) onPayload(ctx context.Context, r User, p string) error {
	kind, rest, _ := strings.Cut(p, ":")
	switch kind {
	case "BAJA":
		return b.unsubscribe(ctx, r)
	case "Z":
		zone, err := strconv.Atoi(rest)
		if err != nil || !b.Schedule.HasZone(zone) {
			return b.text(ctx, r, msgHelp(b.BaseURL, r.Channel))
		}
		return b.subscribe(ctx, r, zone)
	case "C":
		if c, ok := b.Colonias.ByKey(rest); ok {
			return b.onColonia(ctx, r, c)
		}
	case "REPORT":
		zoneText, date, found := strings.Cut(rest, ":")
		zone, err := strconv.Atoi(zoneText)
		if found && err == nil {
			return b.askReport(ctx, r, zone, date)
		}
		return b.askReport(ctx, r, 0, rest) // older REPORT:date buttons
	case "R":
		// R:zone:date:answer:signature; older buttons are R:zone:date:answer or R:date:answer.
		parts, zone, sig := strings.Split(rest, ":"), 0, ""
		if len(parts) == 4 {
			sig, parts = parts[3], parts[:3]
		}
		if len(parts) == 3 {
			var err error
			if zone, err = strconv.Atoi(parts[0]); err != nil {
				break
			}
			parts = parts[1:]
		}
		if len(parts) == 2 {
			return b.saveReport(ctx, r, zone, parts[0], parts[1], sig)
		}
	case "A":
		// A:zone:date:answer:signature, «¿Ahorita tienes agua?» on a block's notice or
		// reminder; older buttons have no signature.
		parts := strings.Split(rest, ":")
		if len(parts) == 3 {
			parts = append(parts, "")
		}
		if len(parts) != 4 {
			break
		}
		if zone, err := strconv.Atoi(parts[0]); err == nil {
			return b.saveWater(ctx, r, zone, parts[1], parts[2], parts[3])
		}
	}
	return b.text(ctx, r, msgHelp(b.BaseURL, r.Channel))
}

func (b *Bot) onColonia(ctx context.Context, r User, c colonias.Colonia) error {
	zones := b.scheduled(c.Zones)
	// Multi is the * on SIAPA's list: the colonia is split among zones even when the list
	// names one. But with a single scheduled zone there's only one choice to offer, so we
	// subscribe directly instead of asking «¿En qué zona?» with one button.
	split := len(zones) > 1
	switch {
	case len(zones) == 0:
		return b.text(ctx, r, msgColoniaOutside(c.Name))
	case split:
		return b.pickZone(ctx, r, msgPickZone(c.Name, zones), zones)
	}
	// The list's zone appears nowhere on the map for that name: ask instead of guessing.
	if onMap := b.scheduled(b.mapZones(c)); len(onMap) > 0 && !slices.Contains(onMap, zones[0]) {
		both := slices.Compact(slices.Sorted(slices.Values(append(slices.Clone(zones), onMap...))))
		return b.pickZone(ctx, r, msgListMapDiffer(c.Name, zones, onMap), both)
	}
	return b.subscribe(ctx, r, zones[0])
}

// mapZones are the zones SIAPA's map gives every outline with the list entry's name and
// municipio. The list has no postal code, so a homonym's pieces all count.
func (b *Bot) mapZones(c colonias.Colonia) []int {
	if b.Zones == nil {
		return nil
	}
	name, mun := colonias.Normalize(c.Name), colonias.Municipio(c.Municipio)
	var zones []int
	for _, m := range b.Zones.Colonias() {
		if colonias.Normalize(m.Name) == name && colonias.Municipio(m.Municipio) == mun {
			zones = append(zones, m.Zones...)
		}
	}
	return slices.Compact(slices.Sorted(slices.Values(zones)))
}

// upcomingDays returns zone's weekly cut days from tomorrow on, so a schedule change shows the day before it starts.
func (b *Bot) upcomingDays(zone int) []time.Weekday {
	return b.Schedule.WeekdaysOn(zone, b.Schedule.Day(b.Now()).AddDate(0, 0, 1))
}

// scheduled keeps the zones the rotation has, with or without cut days today: the map's and the list's data
// could name another one, and its subscribers would never get a reminder.
func (b *Bot) scheduled(zones []int) []int {
	return slices.DeleteFunc(slices.Clone(zones), func(z int) bool { return !b.Schedule.HasZone(z) })
}

func (b *Bot) pickZone(ctx context.Context, r User, body string, zones []int) error {
	choices := make([]Choice, len(zones))
	for i, z := range zones {
		choices[i] = Choice{ID: fmt.Sprintf("Z:%d", z), Title: zoneTitle(z), Description: zoneDays(rotation.DaysES(b.upcomingDays(z)))}
	}
	return b.reply(ctx, r, Reply{Text: body, Button: labelPickZone, Choices: choices})
}

func (b *Bot) greet(ctx context.Context, r User) error {
	if r.ID != "" {
		s, ok, err := b.Store.Subscriber(ctx, r.Channel, r.ID)
		if err != nil {
			return err
		}
		if ok {
			text, err := b.subscribedText(ctx, s, false)
			if err != nil {
				return err
			}
			return b.reply(ctx, r, Reply{Text: text, CloseKeyboard: true})
		}
	}
	return b.welcome(ctx, r)
}

func (b *Bot) subscribe(ctx context.Context, r User, zone int) error {
	if r.ID == "" {
		b.Log.Warn("message without business-scoped user ID")
		return b.text(ctx, r, msgNoUserID)
	}
	if b.Schedule.Over(b.Now()) {
		// No reminder is left to send, so there's nothing to keep a chat ID or a number for.
		return b.text(ctx, r, msgRotationOver(b.BaseURL, b.Schedule.CheckedES()))
	}
	if !b.Schedule.HasZone(zone) {
		return b.text(ctx, r, msgHelp(b.BaseURL, r.Channel))
	}
	full, err := b.nightFull(ctx, r, zone)
	if err != nil {
		return err
	}
	if full {
		b.Log.Warn("subscription refused: a night would exceed the send cap", "zone", zone, "cap", b.NightCap)
		return b.text(ctx, r, msgFull(b.BaseURL))
	}
	if err := b.Store.Subscribe(ctx, r.Channel, r.ID, r.Phone, zone); err != nil {
		return err
	}
	// A zone change keeps the subscription, and with it an answer that skips a reminder.
	s, _, err := b.Store.Subscriber(ctx, r.Channel, r.ID)
	if err != nil {
		return err
	}
	text, err := b.subscribedText(ctx, s, true)
	if err != nil {
		return err
	}
	return b.reply(ctx, r, Reply{Text: text, CloseKeyboard: true})
}

// nightFull reports whether putting r in zone would make some night's reminders
// exceed what WhatsApp lets us send in 24 hours. Past that, the newest subscribers
// would silently miss reminders, so it's better to say so up front.
func (b *Bot) nightFull(ctx context.Context, r User, zone int) (bool, error) {
	if b.NightCap <= 0 || r.Channel != store.WhatsApp {
		return false, nil
	}
	current, subscribed, err := b.Store.Subscriber(ctx, r.Channel, r.ID)
	if err != nil || (subscribed && current.HasZone(zone)) {
		return false, err
	}
	tomorrow := b.Schedule.Day(b.Now()).AddDate(0, 0, 1)
	for i := range 7 {
		day := tomorrow.AddDate(0, 0, i)
		if !b.Schedule.StartsBlock(zone, day) {
			continue
		}
		zones := []int{zone}
		for z := 1; z <= 7; z++ {
			if z != zone && b.Schedule.StartsBlock(z, day) {
				zones = append(zones, z)
			}
		}
		load, err := b.Store.NightLoad(ctx, zones)
		if err != nil {
			return false, err
		}
		already := subscribed && slices.ContainsFunc(current.Memberships(), func(z int) bool {
			return b.Schedule.StartsBlock(z, day)
		})
		if !already {
			load++
		}
		if load > b.NightCap {
			return true, nil
		}
	}
	return false, nil
}

func (b *Bot) welcome(ctx context.Context, r User) error {
	if b.Schedule.Over(b.Now()) {
		return b.text(ctx, r, msgRotationOver(b.BaseURL, b.Schedule.CheckedES())) // nothing left to subscribe to
	}
	return b.reply(ctx, r, Reply{Text: msgWelcome(b.BaseURL, r.Channel), AskLocation: true})
}

func (b *Bot) remindersOn(channel string) bool {
	if channel == store.Telegram {
		return b.TelegramOn
	}
	return b.RemindersOn
}

// noWater reports whether subscription id said it has no water before the block starting on
// start, which skips the block's evening-before reminder.
func (b *Bot) noWater(ctx context.Context, id int64, start time.Time) (bool, error) {
	ids, err := b.Store.NoWater(ctx, start)
	return ids[id], err
}

func (b *Bot) subscribedText(ctx context.Context, s store.Subscriber, fresh bool) (string, error) {
	channel, zone := s.Channel, s.Zone
	now := b.Now()
	today := b.Schedule.Day(now)
	tomorrow := today.AddDate(0, 0, 1)
	info := subscribedInfo{
		zone: zone, fresh: fresh, base: b.BaseURL, off: !b.remindersOn(channel), over: b.Schedule.Over(now), channel: channel,
		days: rotation.DaysES(b.upcomingDays(zone)),
		hour: rotation.HourES(b.ReminderHour),
	}
	tonight := b.remindersOn(channel) && now.In(b.Schedule.Location()).Hour() < b.ReminderHour
	remindedTonight := tonight && b.Schedule.StartsBlock(zone, tomorrow)
	if remindedTonight {
		dry, err := b.noWater(ctx, s.ID, tomorrow)
		if err != nil {
			return "", err
		}
		remindedTonight = !dry
	}
	// No reminder comes tonight for tomorrow's cut once tonight's run has passed, when tomorrow
	// continues a block or to whoever has no water; nor for the rest of the block under way:
	// warn here.
	if b.Schedule.IsCut(zone, tomorrow) && !remindedTonight {
		info.cutTomorrow = b.Schedule.Block(zone, tomorrow)
	} else if block := b.Schedule.Block(zone, today); len(block) > 1 {
		info.cutsLeft = block[1:]
	}
	// The next message is a block's notice two days before (Telegram only), else its reminder
	// the evening before, whichever is still ahead; the reminder skips whoever has no water.
	for _, cut := range b.Schedule.NextCuts(zone, tomorrow, 14) {
		if !b.Schedule.StartsBlock(zone, cut) {
			continue
		}
		evenings := []time.Time{cut.AddDate(0, 0, -2), cut.AddDate(0, 0, -1)}
		if channel != store.Telegram {
			evenings = evenings[1:]
		}
		i := slices.IndexFunc(evenings, func(d time.Time) bool { return d.After(today) || (d.Equal(today) && tonight) })
		if i < 0 {
			continue
		}
		if i == len(evenings)-1 {
			dry, err := b.noWater(ctx, s.ID, cut)
			if err != nil {
				return "", err
			}
			if dry {
				continue
			}
		}
		info.nextReminder = rotation.DateES(evenings[i])
		if evenings[i].Equal(today) {
			info.nextReminder = "hoy"
		}
		info.nextCut = b.Schedule.Block(zone, cut)
		break
	}
	text := msgSubscribed(info)
	for _, other := range s.Memberships() {
		if other == zone {
			continue
		}
		next := b.Schedule.NextCuts(other, today, 3)
		text += "\n" + msgOtherZone(other, rotation.DaysES(b.upcomingDays(other)), next)
	}
	return text, nil
}

func (b *Bot) unsubscribe(ctx context.Context, r User) error {
	if r.ID == "" && r.Phone == "" {
		return b.text(ctx, r, msgNotSubscribed)
	}
	removed, err := b.Store.Unsubscribe(ctx, r.Channel, r.ID, r.Phone)
	if err != nil {
		return err
	}
	if !removed {
		return b.text(ctx, r, msgNotSubscribed)
	}
	return b.text(ctx, r, msgUnsubscribed)
}

func (b *Bot) unsubscribeZone(ctx context.Context, r User, zone int) error {
	if r.ID == "" {
		return b.text(ctx, r, msgNotSubscribed)
	}
	removed, subscribed, err := b.Store.UnsubscribeZone(ctx, r.Channel, r.ID, zone)
	if err != nil {
		return err
	}
	if !removed {
		return b.text(ctx, r, msgZoneNotSubscribed(zone))
	}
	if !subscribed {
		return b.text(ctx, r, msgUnsubscribed)
	}
	return b.text(ctx, r, msgZoneUnsubscribed(zone))
}

// reportLastCut asks about each subscribed zone's most recent cut, today included.
func (b *Bot) reportLastCut(ctx context.Context, r User) error {
	if r.ID == "" {
		return b.text(ctx, r, msgAnonymousReport(b.BaseURL))
	}
	s, ok, err := b.Store.Subscriber(ctx, r.Channel, r.ID)
	if err != nil {
		return err
	}
	if !ok {
		return b.text(ctx, r, msgAnonymousReport(b.BaseURL))
	}
	type candidate struct {
		zone int
		cut  time.Time
	}
	var candidates []candidate
	beforeJoin, old := false, false
	today := b.Schedule.Day(b.Now())
	tomorrow := today.AddDate(0, 0, 1)
	for _, zone := range s.Memberships() {
		prev, found := b.Schedule.PrevCut(zone, tomorrow)
		if !found {
			old = old || len(b.upcomingDays(zone)) == 0 // a zone left without days isn't waiting for its first cut
			continue
		}
		if prev.Before(today.AddDate(0, 0, -reportDays)) {
			old = true // saveReport would refuse the answer
			continue
		}
		if !s.CreatedAt.Before(prev) {
			beforeJoin = true
			continue
		}
		candidates = append(candidates, candidate{zone, prev})
	}
	if len(candidates) == 0 {
		if beforeJoin {
			return b.text(ctx, r, msgReportBeforeJoin)
		}
		if old {
			return b.text(ctx, r, msgNoRecentCut(b.BaseURL))
		}
		return b.text(ctx, r, msgNoReportYet)
	}
	if len(candidates) == 1 {
		return b.askReport(ctx, r, candidates[0].zone, candidates[0].cut.Format(rotation.DateLayout))
	}
	choices := make([]Choice, len(candidates))
	for i, c := range candidates {
		date := c.cut.Format(rotation.DateLayout)
		choices[i] = Choice{ID: fmt.Sprintf("REPORT:%d:%s", c.zone, date), Title: fmt.Sprintf("Zona %d · %s", c.zone, rotation.DateES(c.cut))}
	}
	return b.reply(ctx, r, Reply{Text: msgPickReportZone, Button: labelPickZone, Choices: choices})
}

// askReport offers the answers for zone's cut on date; zone 0 means the subscriber's zone when they answer.
func (b *Bot) askReport(ctx context.Context, r User, zone int, date string) error {
	d, err := b.Schedule.ParseDate(date)
	if err != nil {
		return b.text(ctx, r, msgNoReportYet)
	}
	prefix := "R:" + date + ":"
	if zone > 0 {
		prefix = fmt.Sprintf("R:%d:%s:", zone, date)
	}
	choices := make([]Choice, len(reportAnswers))
	for i, a := range reportAnswers {
		id := prefix + a.key
		if zone > 0 {
			id = signed(id, r.ID, "R", zone, date, a.key)
		}
		choices[i] = Choice{ID: id, Title: a.title}
	}
	return b.reply(ctx, r, Reply{Text: msgAskReport(rotation.DateES(d)), Button: labelPickAnswer, Choices: choices})
}

// reportDays is how long after a cut it can still be reported.
const reportDays = 14

func (b *Bot) saveReport(ctx context.Context, r User, zone int, date, answer, sig string) error {
	if !slices.ContainsFunc(reportAnswers, func(a struct{ key, title string }) bool { return a.key == answer }) {
		return b.text(ctx, r, msgHelp(b.BaseURL, r.Channel))
	}
	if r.ID == "" {
		return b.welcome(ctx, r)
	}
	s, ok, err := b.Store.Subscriber(ctx, r.Channel, r.ID)
	if err != nil {
		return err
	}
	if !ok {
		return b.welcome(ctx, r)
	}
	if zone == 0 {
		zone = s.Zone
	} else if !zoneTrusted(r.ID, "R", zone, date, answer, sig, s.Memberships()...) {
		return b.text(ctx, r, msgReportClosed) // made-up callback data for another zone
	}
	d, err := b.Schedule.ParseDate(date)
	today := b.Schedule.Day(b.Now())
	if err != nil || !b.Schedule.IsCut(zone, d) || d.After(today) || d.Before(today.AddDate(0, 0, -reportDays)) {
		return b.text(ctx, r, msgReportClosed)
	}
	// BAJA and subscribing again makes a new subscription; only one that already existed
	// when the cut began may report it, so nobody can report the same cut twice.
	if !s.CreatedAt.Before(d) {
		return b.text(ctx, r, msgReportBeforeJoin)
	}
	// A current-zone button whose signature doesn't verify (older unsigned buttons, or
	// made-up callback data) proves no zone or date, so after a zone change it must not
	// authorize a cut from before that change. Signed buttons keep the zone and date the
	// bot actually offered, including after a change.
	if !signatureValid(r.ID, "R", zone, date, answer, sig) && !s.UpdatedAt.Before(d) {
		return b.text(ctx, r, msgReportClosed)
	}
	if err := b.Store.SaveReport(ctx, s.ID, zone, d, answer); err != nil {
		return err
	}
	return b.text(ctx, r, msgThanks)
}

// saveWater keeps an answer to «¿Ahorita tienes agua?» about the block of cuts starting on
// date, from its notice two days before until the block's last day.
func (b *Bot) saveWater(ctx context.Context, r User, zone int, date, answer, sig string) error {
	i := slices.IndexFunc(waterAnswers, func(a struct{ key, title, thanks string }) bool { return a.key == answer })
	if i < 0 || r.ID == "" {
		return b.text(ctx, r, msgHelp(b.BaseURL, r.Channel))
	}
	s, ok, err := b.Store.Subscriber(ctx, r.Channel, r.ID)
	if err != nil {
		return err
	}
	if !ok {
		return b.welcome(ctx, r)
	}
	if !zoneTrusted(r.ID, "A", zone, date, answer, sig, s.Memberships()...) {
		return b.text(ctx, r, msgReportClosed) // made-up callback data for another zone
	}
	d, err := b.Schedule.ParseDate(date)
	block := b.Schedule.Block(zone, d)
	today := b.Schedule.Day(b.Now())
	if err != nil || len(block) == 0 || today.Before(d.AddDate(0, 0, -2)) || today.After(block[len(block)-1]) {
		return b.text(ctx, r, msgReportClosed)
	}
	kept, err := b.Store.SaveWater(ctx, s.ID, zone, d, answer)
	if err != nil {
		return err
	}
	if !kept {
		return b.text(ctx, r, msgReportClosed)
	}
	text := waterAnswers[i].thanks
	if answer == "no" {
		text += "\n\n" + msgPipa(b.BaseURL)
	}
	if answer != "si" {
		text += msgReportMap(b.BaseURL)
	}
	return b.text(ctx, r, text)
}

func (b *Bot) text(ctx context.Context, r User, body string) error {
	return b.reply(ctx, r, Reply{Text: body})
}

// reply queues a reply while an inbound message is processed, else sends it.
func (b *Bot) reply(ctx context.Context, to User, r Reply) error {
	if b.queue != nil {
		*b.queue = append(*b.queue, queued{To: to, Reply: r})
		return nil
	}
	return b.deliver(ctx, to, r)
}

// deliver returns an error only when the reply was refused and trying again may work, e.g.
// Telegram's 429, so the webhook's retry sends it. A reply that can never be sent, or that
// may have been delivered despite the error, is dropped: resending could repeat it.
func (b *Bot) deliver(ctx context.Context, to User, r Reply) error {
	var err error
	if to.Channel == store.Telegram {
		var m tg.Message
		if m, err = TelegramMessage(to.ID, r); err == nil {
			_, err = b.Telegram.Send(ctx, m)
		}
	} else {
		_, err = b.Sender.Send(ctx, whatsAppMessage(to, r))
	}
	var permanent interface{ Permanent() bool }
	var refused interface{ Rejected() bool }
	switch {
	case err == nil:
		return nil
	case errors.As(err, &permanent) && permanent.Permanent():
		b.Log.Warn("reply not delivered", "err", err)
		return nil
	case errors.As(err, &refused) && refused.Rejected():
		return err
	}
	b.Log.Warn("reply may not have been delivered; not retried", "err", err)
	return nil
}

func whatsAppMessage(to User, r Reply) wa.Message {
	rec := wa.Recipient{UserID: to.ID, Phone: to.Phone}
	if len(r.Choices) == 0 {
		return wa.NewText(rec, r.Text)
	}
	rows := make([]wa.Row, len(r.Choices))
	for i, c := range r.Choices {
		rows[i] = wa.Row(c)
	}
	return wa.NewList(rec, r.Text, r.Button, rows)
}

func municipioName(m string) string {
	if name := municipios[colonias.Normalize(m)]; name != "" {
		return name
	}
	return m
}
