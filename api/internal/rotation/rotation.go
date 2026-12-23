// Package rotation knows SIAPA's weekly rotation: which zones lose service on which days.
package rotation

import (
	"encoding/json"
	"fmt"
	"slices"
	"strconv"
	"time"
)

const DateLayout = "2006-01-02"

var weekdayKeys = map[string]time.Weekday{
	"sun": time.Sunday, "mon": time.Monday, "tue": time.Tuesday, "wed": time.Wednesday,
	"thu": time.Thursday, "fri": time.Friday, "sat": time.Saturday,
}

type Schedule struct {
	loc     *time.Location
	start   time.Time
	end     time.Time
	days    map[int][]time.Weekday
	prev    []period
	skip    map[string]bool
	extra   map[string]bool
	checked string
	source  string
}

// period is a weekly pattern SIAPA used until a day, before the current one.
type period struct {
	until time.Time
	days  map[int][]time.Weekday
}

type override struct {
	Date string `json:"date"`
	Zone int    `json:"zone"`
}

func Load(raw []byte, loc *time.Location) (*Schedule, error) {
	var f struct {
		Start string              `json:"start"`
		End   string              `json:"end"`
		Zones map[string][]string `json:"zones"`
		Prev  []struct {
			Until string              `json:"until"`
			Zones map[string][]string `json:"zones"`
		} `json:"previous"`
		Skip    []override `json:"skip"`
		Extra   []override `json:"extra"`
		Checked string     `json:"checked"`
		Source  string     `json:"source"`
	}
	if err := json.Unmarshal(raw, &f); err != nil {
		return nil, fmt.Errorf("rotation: %w", err)
	}
	if f.Checked != "" {
		if _, err := time.Parse(DateLayout, f.Checked); err != nil {
			return nil, fmt.Errorf("rotation checked: %w", err)
		}
	}
	s := &Schedule{loc: loc, days: map[int][]time.Weekday{}, skip: map[string]bool{}, extra: map[string]bool{}, checked: f.Checked, source: f.Source}
	var err error
	if s.start, err = time.ParseInLocation(DateLayout, f.Start, loc); err != nil {
		return nil, fmt.Errorf("rotation start: %w", err)
	}
	if f.End != "" {
		if s.end, err = time.ParseInLocation(DateLayout, f.End, loc); err != nil {
			return nil, fmt.Errorf("rotation end: %w", err)
		}
	}
	if s.days, err = weekdays(f.Zones); err != nil {
		return nil, err
	}
	for _, p := range f.Prev {
		until, err := time.ParseInLocation(DateLayout, p.Until, loc)
		if err != nil {
			return nil, fmt.Errorf("rotation previous: %w", err)
		}
		days, err := weekdays(p.Zones)
		if err != nil {
			return nil, err
		}
		if len(days) != len(s.days) {
			return nil, fmt.Errorf("rotation previous %s: %d zones, current has %d", p.Until, len(days), len(s.days))
		}
		for z := range days {
			if _, ok := s.days[z]; !ok {
				return nil, fmt.Errorf("rotation previous %s: zone %d not in the current pattern", p.Until, z)
			}
		}
		if n := len(s.prev); n > 0 && !until.After(s.prev[n-1].until) {
			return nil, fmt.Errorf("rotation previous: %s is not after %s", p.Until, s.prev[n-1].until.Format(DateLayout))
		}
		s.prev = append(s.prev, period{until, days})
	}
	for _, list := range []struct {
		items []override
		into  map[string]bool
	}{{f.Skip, s.skip}, {f.Extra, s.extra}} {
		for _, o := range list.items {
			if _, err := time.Parse(DateLayout, o.Date); err != nil {
				return nil, fmt.Errorf("rotation override: %w", err)
			}
			list.into[key(o.Date, o.Zone)] = true
		}
	}
	return s, nil
}

func weekdays(zones map[string][]string) (map[int][]time.Weekday, error) {
	out := map[int][]time.Weekday{}
	for k, names := range zones {
		zone, err := strconv.Atoi(k)
		if err != nil {
			return nil, fmt.Errorf("rotation zone %q: %w", k, err)
		}
		out[zone] = []time.Weekday{} // a zone without cuts (zone 7 since 15 Dec 2026) is still a zone
		for _, n := range names {
			wd, ok := weekdayKeys[n]
			if !ok {
				return nil, fmt.Errorf("rotation zone %d: unknown day %q", zone, n)
			}
			out[zone] = append(out[zone], wd)
		}
		slices.SortFunc(out[zone], func(a, b time.Weekday) int { return isoDay(a) - isoDay(b) })
	}
	return out, nil
}

func key(date string, zone int) string { return date + "/" + strconv.Itoa(zone) }

func isoDay(w time.Weekday) int { return (int(w) + 6) % 7 }

func (s *Schedule) Location() *time.Location { return s.loc }

// Provenance is when the maintainer last checked SIAPA's calendar and where it came from.
func (s *Schedule) Provenance() (checked, source string) { return s.checked, s.source }

// CheckedES is the day SIAPA's calendar was last checked, as "18 de diciembre de 2026", or "".
func (s *Schedule) CheckedES() string {
	d, err := s.ParseDate(s.checked)
	if err != nil {
		return ""
	}
	return fmt.Sprintf("%d de %s de %d", d.Day(), monthNames[d.Month()], d.Year())
}

// Span returns the rotation's first and last day; end is zero when the rotation has no end date.
func (s *Schedule) Span() (start, end time.Time) { return s.start, s.end }

// Day returns midnight of t's calendar day in Guadalajara.
func (s *Schedule) Day(t time.Time) time.Time {
	y, m, d := t.In(s.loc).Date()
	return time.Date(y, m, d, 0, 0, 0, 0, s.loc)
}

func (s *Schedule) ParseDate(v string) (time.Time, error) {
	return time.ParseInLocation(DateLayout, v, s.loc)
}

func (s *Schedule) Zones() []int {
	zones := make([]int, 0, len(s.days))
	for z := range s.days {
		zones = append(zones, z)
	}
	slices.Sort(zones)
	return zones
}

func (s *Schedule) HasZone(zone int) bool {
	_, ok := s.days[zone]
	return ok
}

// Weekdays returns zone's current weekly cut days.
func (s *Schedule) Weekdays(zone int) []time.Weekday { return s.days[zone] }

// WeekdaysOn returns zone's weekly cut days in effect on t's day: a previous pattern
// until its last day, the current one after.
func (s *Schedule) WeekdaysOn(zone int, t time.Time) []time.Weekday {
	d := s.Day(t)
	for _, p := range s.prev {
		if !d.After(p.until) {
			return p.days[zone]
		}
	}
	return s.days[zone]
}

// RetentionDays is how long after the rotation's end subscribers are kept, as the
// privacy notice promises.
const RetentionDays = 30

// Expired reports whether t is on or after the RetentionDays-th day after the rotation's
// end, so the subscribers' numbers must be deleted. Update "end" in rotation.json if SIAPA
// extends the rotation.
func (s *Schedule) Expired(t time.Time) bool {
	return !s.end.IsZero() && !s.Day(t).Before(s.end.AddDate(0, 0, RetentionDays))
}

// Over reports whether t is after the rotation's last day, so no reminder is left to send.
func (s *Schedule) Over(t time.Time) bool {
	return !s.end.IsZero() && s.Day(t).After(s.end)
}

func (s *Schedule) IsCut(zone int, t time.Time) bool {
	d := s.Day(t)
	k := key(d.Format(DateLayout), zone)
	if s.extra[k] {
		return true
	}
	if s.skip[k] || d.Before(s.start) || (!s.end.IsZero() && d.After(s.end)) {
		return false
	}
	return slices.Contains(s.WeekdaysOn(zone, d), d.Weekday())
}

func (s *Schedule) ZonesOn(t time.Time) []int {
	var zones []int
	for _, z := range s.Zones() {
		if s.IsCut(z, t) {
			zones = append(zones, z)
		}
	}
	return zones
}

// BlockGap is the most days between two cuts of one block. Neighbours report the water
// goes a day early and takes days to return, so with at most one free day between two
// cuts it doesn't come back in time: the block gets one round of messages.
const BlockGap = 2

// StartsBlock reports whether zone's cut on t's day begins a block: no cut in the BlockGap days before.
func (s *Schedule) StartsBlock(zone int, t time.Time) bool {
	return s.IsCut(zone, t) && s.near(zone, t, -1) == nil
}

// EndsBlock reports whether zone's cut on t's day ends a block: no cut in the BlockGap days after.
func (s *Schedule) EndsBlock(zone int, t time.Time) bool {
	return s.IsCut(zone, t) && s.near(zone, t, 1) == nil
}

// Block returns zone's cut days from t's day to the end of its block, at most two weeks of them.
func (s *Schedule) Block(zone int, t time.Time) []time.Time {
	if !s.IsCut(zone, t) {
		return nil
	}
	days := []time.Time{s.Day(t)}
	for next := s.near(zone, t, 1); next != nil && len(days) < 14; next = s.near(zone, *next, 1) {
		days = append(days, *next)
	}
	return days
}

// BlockStart returns the first day of the block that zone's cut on t's day belongs to.
func (s *Schedule) BlockStart(zone int, t time.Time) (time.Time, bool) {
	if !s.IsCut(zone, t) {
		return time.Time{}, false
	}
	d := s.Day(t)
	for prev, steps := s.near(zone, d, -1), 0; prev != nil && steps < 14; prev, steps = s.near(zone, *prev, -1), steps+1 {
		d = *prev
	}
	return d, true
}

// near returns zone's closest cut within BlockGap days of t's day, after it (dir 1) or before it (dir -1).
func (s *Schedule) near(zone int, t time.Time, dir int) *time.Time {
	for i := 1; i <= BlockGap; i++ {
		if d := s.Day(t).AddDate(0, 0, dir*i); s.IsCut(zone, d) {
			return &d
		}
	}
	return nil
}

// NextCuts returns up to n cut days for zone, starting with t's day.
func (s *Schedule) NextCuts(zone int, t time.Time, n int) []time.Time {
	var cuts []time.Time
	d := s.Day(t)
	for i := 0; i < 366 && len(cuts) < n; i++ {
		if s.IsCut(zone, d) {
			cuts = append(cuts, d)
		}
		d = d.AddDate(0, 0, 1)
	}
	return cuts
}

// PrevCut returns the last cut day for zone strictly before t's day.
func (s *Schedule) PrevCut(zone int, t time.Time) (time.Time, bool) {
	d := s.Day(t)
	for i := 0; i < 31; i++ {
		d = d.AddDate(0, 0, -1)
		if s.IsCut(zone, d) {
			return d, true
		}
	}
	return time.Time{}, false
}
