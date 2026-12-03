package lint

import (
	"fmt"
	"path/filepath"
	"sort"
	"strings"
	"testing"
)

func TestStripLinks(t *testing.T) {
	text, links := stripLinks("the [[Web App]] shall reject the [[Upload|file]] ([[File Size#Limit]])", 7)
	if want := "the Web App shall reject the file (File Size)"; text != want {
		t.Errorf("text = %q, want %q", text, want)
	}
	var got []string
	for _, l := range links {
		got = append(got, fmt.Sprintf("%s|%s|%d", l.Target, l.Shown, l.Line))
	}
	if want := "Web App||7 Upload|file|7 File Size||7"; strings.Join(got, " ") != want {
		t.Errorf("links = %v, want %s", got, want)
	}
}

func TestFrontmatter(t *testing.T) {
	props, body, first := frontmatter("---\nkind: event\nfailure: true\naliases:\n  - outage\n  - \"storage down\"\n---\nThe definition.\n")
	if got := strings.Join(props["aliases"], ","); got != "outage,storage down" {
		t.Errorf("aliases = %q", got)
	}
	if props["kind"][0] != "event" || props["failure"][0] != "true" || strings.TrimSpace(body) != "The definition." || first != 8 {
		t.Errorf("props = %v, body = %q, first = %d", props, body, first)
	}
	if props, body, _ := frontmatter("No properties here."); len(props) != 0 || body != "No properties here." {
		t.Errorf("a note without properties: props = %v, body = %q", props, body)
	}
}

// The vault fixture is upload-good.md with its glossary moved into term notes.
func TestVaultSpecIsClean(t *testing.T) {
	d := fixture(t, filepath.Join("vault", "Upload files.md"))
	if n := len(d.Glossary.Terms); n != 8 {
		t.Fatalf("read %d term notes, want 8 (Upload PRD.md has no kind and is not a term)", n)
	}
	if got, want := d.Requirements[1].Text, "If the Upload's size exceeds 10 MB, then the Web App shall reject the file with status 413."; got != want {
		t.Errorf("REQ-2 = %q, want %q", got, want)
	}
	up := d.Glossary.Lookup("file")
	if up == nil || up.Name != "Upload" || len(up.Attributes) != 3 {
		t.Fatalf("Lookup(file) = %+v, want Upload with three attributes", up)
	}
	if su := d.Glossary.Lookup("Storage Unreachable"); su == nil || !su.HasFlag(FlagFailure) {
		t.Errorf("Storage Unreachable should carry the failure flag: %+v", su)
	}
	for _, f := range Check(d) {
		t.Errorf("unexpected finding: %s:%d %s %s: %s", f.File, f.Line, f.Rule, f.Severity, f.Message)
	}
}

func TestVaultBadSpecFindings(t *testing.T) {
	d := fixture(t, filepath.Join("vault-bad", "Upload files.md"))
	want := []string{
		":9:GLOSS-09",          // [[Queue]] is no term
		":10:GLOSS-02",         // [[Upload|document]] shows a word that is not an alias
		"Upload.md:4:GLOSS-08", // attribute type File Size undeclared
		"Upload.md:4:GLOSS-09", // and its link goes nowhere
		"User.md:4:GLOSS-04",   // kind: person
	}
	var got []string
	for _, f := range Check(d) {
		file := f.File
		if file != "" {
			file = filepath.Base(file)
		}
		got = append(got, fmt.Sprintf("%s:%d:%s", file, f.Line, f.Rule))
	}
	sort.Strings(got)
	sort.Strings(want)
	if strings.Join(got, " ") != strings.Join(want, " ") {
		t.Errorf("findings mismatch\n missing: %v\n extra:   %v", diff(want, got), diff(got, want))
	}
}
