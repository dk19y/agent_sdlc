package lint

import (
	"fmt"
	"path/filepath"
	"sort"
	"strings"
	"testing"
)

func fixture(t *testing.T, name string) *Doc {
	t.Helper()
	d, err := ParseFile(filepath.Join("..", "testdata", name))
	if err != nil {
		t.Fatal(err)
	}
	return d
}

func TestGoodSpecIsClean(t *testing.T) {
	d := fixture(t, "upload-good.md")
	if n := len(d.Requirements); n != 6 {
		t.Fatalf("parsed %d requirements, want 6", n)
	}
	if n := len(d.Glossary.Terms); n != 8 {
		t.Fatalf("parsed %d glossary terms, want 8", n)
	}
	for _, f := range Check(d) {
		t.Errorf("unexpected finding: line %d %s %s: %s", f.Line, f.Rule, f.Severity, f.Message)
	}
}

func TestGlossaryParsing(t *testing.T) {
	d := fixture(t, "upload-good.md")
	up := d.Glossary.Lookup("the Upload's")
	if up == nil || up.Kind != KindEntity {
		t.Fatalf("Lookup(the Upload's) = %+v, want entity Upload", up)
	}
	var attrs []string
	for _, a := range up.Attributes {
		attrs = append(attrs, a.Name+":"+a.Type)
	}
	if got, want := strings.Join(attrs, ","), "size:File Size,owner:User,status:Upload Status"; got != want {
		t.Errorf("attributes = %s, want %s", got, want)
	}
	st := d.Glossary.Lookup("Upload Status")
	if got := strings.Join(st.Values, ","); got != "pending,processing,done,failed" {
		t.Errorf("enum values = %s", got)
	}
	if su := d.Glossary.Lookup("Storage Unreachable"); su == nil || !su.HasFlag(FlagFailure) {
		t.Errorf("Storage Unreachable should carry the failure flag: %+v", su)
	}
}

// The bad fixture is the contract for the deterministic rule set: every rule
// that can fire on it, at the line it should fire on.
func TestBadSpecFindings(t *testing.T) {
	d := fixture(t, "upload-bad.md")
	want := []string{
		"1:SPEC-01",   // missing ## Non-goals
		"10:GLOSS-04", // User (person) — unknown kind
		"11:GLOSS-07", // Upload defined with "Upload"
		"11:GLOSS-08", // attribute type Size undeclared
		"12:GLOSS-06", // enum with one value
		"13:GLOSS-03", // Notifier unused
		"14:GLOSS-05", // alias User collides
		"18:EARS-06",  // "load quickly and show notifications"
		"18:SPEC-10",  // quickly
		"18:TYPE-01",  // dashboard not in glossary
		"19:EARS-01",  // missing comma before system
		"19:SPEC-04",  // no acceptance
		"20:EARS-05",  // When + If
		"20:SPEC-04",
		"21:EARS-07", // "or" in trigger
		"21:EARS-08", // passive
		"21:SPEC-04",
		"22:SPEC-04",
		"22:SPEC-11", // and/or
		"22:SPEC-12", // TBD
		"22:SPEC-13", // within 2
		"23:SPEC-04",
		"23:TYPE-02", // "uploading" is not a declared enum value
		"24:SPEC-04",
		"24:TYPE-05", // Where without a feature
		"25:EARS-09", // shall not
		"25:SPEC-04",
		"26:SPEC-03", // duplicate REQ-8
		"27:SPEC-03", // malformed REQ-9a
		"28:EARS-03", // free-form "must"
		"28:SPEC-04",
		"29:EARS-02", // When before While
		"29:SPEC-04",
		"34:SPEC-05", // REQ-42 unknown
		"36:SPEC-06", // Boundaries missing Ask first, Never
	}
	var got []string
	for _, f := range Check(d) {
		got = append(got, fmt.Sprintf("%d:%s", f.Line, f.Rule))
	}
	sort.Strings(got)
	sort.Strings(want)
	if strings.Join(got, " ") != strings.Join(want, " ") {
		t.Errorf("findings mismatch\n missing: %v\n extra:   %v", diff(want, got), diff(got, want))
		for _, f := range Check(d) {
			t.Logf("  %d %s %s: %s", f.Line, f.Rule, f.Severity, f.Message)
		}
	}
}

func diff(a, b []string) []string {
	have := map[string]int{}
	for _, x := range b {
		have[x]++
	}
	var out []string
	for _, x := range a {
		if have[x] > 0 {
			have[x]--
			continue
		}
		out = append(out, x)
	}
	return out
}
