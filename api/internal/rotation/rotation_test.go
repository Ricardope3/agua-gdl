package rotation

import (
	"slices"
	"testing"
	"time"

	"aguagdl/api/data"
)

func load(t *testing.T, raw []byte) *Schedule {
	t.Helper()
	loc, err := time.LoadLocation("America/Mexico_City")
	if err != nil {
		t.Fatal(err)
	}
	s, err := Load(raw, loc)
	if err != nil {
		t.Fatal(err)
	}
	return s
}

func day(s *Schedule, v string) time.Time {
	d, err := s.ParseDate(v)
	if err != nil {
		panic(err)
	}
	return d
}

func TestZonesOn(t *testing.T) {
	s := load(t, data.Rotation)
	cases := map[string][]int{
		"2026-10-14": nil,
		"2026-10-15": {2, 4},
		"2026-10-18": {1, 2, 7},
		"2026-10-19": {4, 6},
		"2026-10-24": {3, 5, 7},
		"2027-04-01": nil,
	}
	for d, want := range cases {
		if got := s.ZonesOn(day(s, d)); !slices.Equal(got, want) {
			t.Errorf("%s: got %v, want %v", d, got, want)
		}
	}
}

func TestNextAndPrevCut(t *testing.T) {
	s := load(t, data.Rotation)
	got := s.NextCuts(4, day(s, "2026-10-13"), 3)
	want := []string{"2026-10-15", "2026-10-19", "2026-10-22"}
	if len(got) != len(want) {
		t.Fatalf("next = %v, want %v", got, want)
	}
	for i, d := range got {
		if d.Format(DateLayout) != want[i] {
			t.Errorf("next[%d] = %s, want %s", i, d.Format(DateLayout), want[i])
		}
	}
	if p, ok := s.PrevCut(4, day(s, "2026-10-19")); !ok || p.Format(DateLayout) != "2026-10-15" {
		t.Errorf("prev = %v %v", p, ok)
	}
	if _, ok := s.PrevCut(4, day(s, "2026-10-15")); ok {
		t.Error("no cut before the rotation starts")
	}
}

func TestOverrides(t *testing.T) {
	s := load(t, []byte(`{"start":"2026-10-15","zones":{"2":["thu"]},
		"skip":[{"date":"2026-10-15","zone":2}],"extra":[{"date":"2026-10-16","zone":2}]}`))
	if s.IsCut(2, day(s, "2026-10-15")) || !s.IsCut(2, day(s, "2026-10-16")) {
		t.Error("overrides not applied")
	}
}

func TestPreviousPatternUntilItsLastDay(t *testing.T) {
	s := load(t, []byte(`{"start":"2026-10-15","zones":{"4":["mon","tue"]},
		"previous":[{"until":"2026-11-03","zones":{"4":["mon","thu"]}}]}`))
	for date, want := range map[string]bool{"2026-10-29": true, "2026-11-03": false, "2026-11-05": false, "2026-11-09": true, "2026-11-10": true} {
		if got := s.IsCut(4, day(s, date)); got != want {
			t.Errorf("zone 4 on %s: cut %v, want %v", date, got, want)
		}
	}
	if got := DaysES(s.WeekdaysOn(4, day(s, "2026-11-04"))); got != "lunes y martes" {
		t.Error(got)
	}
	if _, err := Load([]byte(`{"start":"2026-10-15","zones":{"1":["sun"]},"previous":[{"until":"2026-11-03","zones":{"1":["mon"]}},{"until":"2026-11-01","zones":{"1":["mon"]}}]}`), s.Location()); err == nil {
		t.Error("previous patterns out of order were accepted")
	}
	if _, err := Load([]byte(`{"start":"2026-10-15","zones":{"1":["sun"]},"previous":[{"until":"2026-11-03","zones":{"2":["mon"]}}]}`), s.Location()); err == nil {
		t.Error("a previous pattern with other zones was accepted")
	}
}

func TestSpanish(t *testing.T) {
	s := load(t, data.Rotation)
	if got := DateES(day(s, "2026-10-15")); got != "jueves 15 de octubre" {
		t.Error(got)
	}
	if got := DaysES(s.WeekdaysOn(2, day(s, "2026-10-15"))); got != "martes, jueves y domingo" {
		t.Error(got)
	}
	if got := HourES(20); got != "8 p. m." {
		t.Error(got)
	}
}

func TestExpired(t *testing.T) {
	s := load(t, data.Rotation)
	if s.Expired(day(s, "2027-04-29")) || !s.Expired(day(s, "2027-04-30")) {
		t.Error("subscribers are deleted on the 30th day after the rotation's end (31 Mar 2027, our assumed end)")
	}
	open := load(t, []byte(`{"start": "2026-10-15", "zones": {"1": ["fri"]}}`))
	if open.Expired(day(open, "2030-01-01")) {
		t.Error("without an end date nothing expires")
	}
}

func TestOver(t *testing.T) {
	s := load(t, data.Rotation)
	_, end := s.Span()
	if s.Over(end.AddDate(0, 0, 1).Add(-time.Second)) || !s.Over(end.AddDate(0, 0, 1)) {
		t.Errorf("the rotation is over from the day after its end (%s)", end.Format(DateLayout))
	}
	open := load(t, []byte(`{"start": "2026-10-15", "zones": {"1": ["fri"]}}`))
	if open.Over(day(open, "2030-01-01")) {
		t.Error("without an end date the rotation is never over")
	}
}

func TestBlocks(t *testing.T) {
	s := load(t, data.Rotation)
	cases := []struct {
		zone       int
		day        string
		start, end bool
		block      string
		first      string
	}{
		{5, "2026-10-20", true, false, "martes 20 y miércoles 21 de octubre", "2026-10-20"},
		{5, "2026-10-21", false, true, "miércoles 21 de octubre", "2026-10-20"},
		{1, "2026-10-16", true, false, "viernes 16 y domingo 18 de octubre", "2026-10-16"},
		{1, "2026-10-23", true, false, "viernes 23 y domingo 25 de octubre", "2026-10-23"},
		{1, "2026-10-25", false, true, "domingo 25 de octubre", "2026-10-23"},
		{1, "2026-10-30", true, false, "viernes 30 de octubre y domingo 1 de noviembre", "2026-10-30"},
		{2, "2026-10-18", true, false, "domingo 18, martes 20 y jueves 22 de octubre", "2026-10-18"},
		{2, "2026-10-20", false, false, "martes 20 y jueves 22 de octubre", "2026-10-18"},
		{7, "2026-10-31", true, false, "sábado 31 de octubre y domingo 1 de noviembre", "2026-10-31"},
		{4, "2026-10-19", true, true, "lunes 19 de octubre", "2026-10-19"},
		{4, "2026-10-20", false, false, "", ""},
	}
	for _, c := range cases {
		d := day(s, c.day)
		if got := s.StartsBlock(c.zone, d); got != c.start {
			t.Errorf("zone %d %s: starts a block = %v, want %v", c.zone, c.day, got, c.start)
		}
		if got := s.EndsBlock(c.zone, d); got != c.end {
			t.Errorf("zone %d %s: ends a block = %v, want %v", c.zone, c.day, got, c.end)
		}
		if got := DatesES(s.Block(c.zone, d)); got != c.block {
			t.Errorf("zone %d %s: block %q, want %q", c.zone, c.day, got, c.block)
		}
		first, ok := s.BlockStart(c.zone, d)
		if got := first.Format(DateLayout); ok != (c.first != "") || (ok && got != c.first) {
			t.Errorf("zone %d %s: block starts %s %v, want %q", c.zone, c.day, got, ok, c.first)
		}
	}
}

// SIAPA cut its days on 15 Dec 2026 and left zone 7 without any.
func TestDecemberPattern(t *testing.T) {
	s := load(t, data.Rotation)
	if got := s.Zones(); !slices.Equal(got, []int{1, 2, 3, 4, 5, 6, 7}) {
		t.Fatalf("zones = %v: a zone without cut days is still a zone", got)
	}
	week := map[string][]int{
		"2026-12-12": {4, 6, 7},       // Saturday, the 3 Nov pattern
		"2026-12-13": {1, 2, 4, 6, 7}, // Sunday
		"2026-12-14": {1, 2, 4, 5},    // Monday, its last day
		"2026-12-15": {5},             // Tuesday, the new pattern's first day
		"2026-12-16": {3},
		"2026-12-17": {2},
		"2026-12-18": {6},
		"2026-12-19": {4, 6},
		"2026-12-20": {1, 4},
		"2026-12-21": {5},
	}
	for d, want := range week {
		if got := s.ZonesOn(day(s, d)); !slices.Equal(got, want) {
			t.Errorf("%s: got %v, want %v", d, got, want)
		}
	}
	// Zone 5's block runs across the change: Monday by the old pattern, Tuesday by both.
	if got := DatesES(s.Block(5, day(s, "2026-12-14"))); got != "lunes 14 y martes 15 de diciembre" {
		t.Errorf("zone 5's block across the change = %q", got)
	}
	if !s.EndsBlock(5, day(s, "2026-12-15")) || !s.EndsBlock(2, day(s, "2026-12-14")) || !s.StartsBlock(2, day(s, "2026-12-17")) {
		t.Error("the new pattern must close the old one's blocks")
	}
	if got := s.CheckedES(); got == "" {
		t.Error("the checked date must read in Spanish")
	}
}

func TestZoneWithoutCuts(t *testing.T) {
	s := load(t, data.Rotation)
	if !s.HasZone(7) || s.HasZone(8) {
		t.Fatal("zone 7 is known, zone 8 isn't")
	}
	for d := day(s, "2026-12-14"); !d.After(day(s, "2027-04-07")); d = d.AddDate(0, 0, 1) {
		if s.IsCut(7, d) || s.StartsBlock(7, d) || s.EndsBlock(7, d) || s.Block(7, d) != nil {
			t.Fatalf("zone 7 has no cut on %s", d.Format(DateLayout))
		}
	}
	now := day(s, "2026-12-19")
	if got := s.NextCuts(7, now, 3); len(got) != 0 {
		t.Errorf("next cuts = %v", got)
	}
	if got := DaysES(s.WeekdaysOn(7, now)); got != "" {
		t.Errorf("days = %q", got)
	}
	if got, ok := s.PrevCut(7, now); !ok || got.Format(DateLayout) != "2026-12-13" {
		t.Errorf("last cut = %v %v, want Sunday 13 Dec", got, ok)
	}
}
