// Package lint parses SPEC.md documents and lints them.
//
// A SPEC.md is plain Markdown with a fixed set of "## " sections. Only three
// places carry a light convention a parser relies on:
//
//	Glossary      **Term** (kind[, flag]) — definition. Has attr (Type). Aliases: a, b.
//	Requirements  REQ-n: <one sentence, EARS when behavioural>
//	Acceptance    - REQ-n[, REQ-m]: <how it is checked>
//
// Everything else is free prose. A spec with no "## Glossary" takes its terms
// from the notes of the vault it sits in (vault.go). See ../RULES.md.
package lint

import (
	"fmt"
	"os"
	"regexp"
	"strings"
)

// Section names the parser knows. Matching is case-insensitive.
const (
	SecGoal         = "goal"
	SecGlossary     = "glossary"
	SecRequirements = "requirements"
	SecNonGoals     = "non-goals"
	SecAcceptance   = "acceptance"
	SecBoundaries   = "boundaries"
)

type Doc struct {
	Path         string
	Title        string
	Sections     map[string]*Section // keyed by lower-cased heading
	Glossary     *Glossary
	Vault        string // the folder the term notes were read from; empty when the glossary is in the spec
	Requirements []*Requirement
	Acceptance   []*AcceptanceEntry
}

type Section struct {
	Name  string
	Line  int // line of the "## " heading
	Lines []Line
}

type Line struct {
	N    int // 1-indexed
	Text string
}

// Body returns the section's non-blank text.
func (s *Section) Body() string {
	var b strings.Builder
	for _, l := range s.Lines {
		if strings.TrimSpace(l.Text) != "" {
			b.WriteString(l.Text)
			b.WriteByte('\n')
		}
	}
	return strings.TrimSpace(b.String())
}

type Requirement struct {
	ID      string
	Line    int
	Text    string // the sentence, whitespace-normalised, continuation lines joined, links reduced to their words
	Links   []Link
	BadID   string // set when the line looked like a requirement but the ID was malformed
	EARS    *EARS  // nil when the requirement is free-form (not EARS)
	EARSErr *EARSError
}

type AcceptanceEntry struct {
	Line int
	Refs []string
	Text string
}

var (
	reHeading2   = regexp.MustCompile(`^##\s+(.+?)\s*#*\s*$`)
	reHeading1   = regexp.MustCompile(`^#\s+(.+?)\s*$`)
	reReqLine    = regexp.MustCompile(`^\s*(?:[-*]\s+)?(?:\*\*)?([A-Za-z]+-[A-Za-z0-9.]+)(?:\*\*)?\s*:\s*(.*)$`)
	reReqID      = regexp.MustCompile(`^REQ-[0-9]+$`)
	reAccLine    = regexp.MustCompile(`^\s*[-*]\s+((?:REQ-[0-9]+)(?:\s*,\s*REQ-[0-9]+)*)\s*:\s*(.*)$`)
	reBulletOrNo = regexp.MustCompile(`^\s*(?:[-*]|\d+[.)])\s+`)
)

func ParseFile(path string) (*Doc, error) {
	data, err := os.ReadFile(path)
	if err != nil {
		return nil, fmt.Errorf("read spec: %w", err)
	}
	d := Parse(path, string(data))
	if _, inline := d.Sections[SecGlossary]; !inline {
		d.Vault = vaultRoot(path)
		if d.Glossary, err = loadTermNotes(d.Vault, path); err != nil {
			return nil, fmt.Errorf("read term notes: %w", err)
		}
	}
	return d, nil
}

// Parse never fails: anything it cannot understand becomes a lint finding later.
func Parse(path, src string) *Doc {
	d := &Doc{Path: path, Sections: map[string]*Section{}}
	var cur *Section
	inFence := false

	for i, raw := range strings.Split(strings.ReplaceAll(src, "\r\n", "\n"), "\n") {
		n := i + 1
		if strings.HasPrefix(strings.TrimSpace(raw), "```") {
			inFence = !inFence
		}
		if !inFence {
			if m := reHeading2.FindStringSubmatch(raw); m != nil {
				name := strings.ToLower(strings.TrimSpace(m[1]))
				cur = &Section{Name: name, Line: n}
				if _, dup := d.Sections[name]; !dup {
					d.Sections[name] = cur
				}
				continue
			}
			if m := reHeading1.FindStringSubmatch(raw); m != nil && d.Title == "" {
				d.Title = m[1]
				continue
			}
		}
		if cur != nil {
			cur.Lines = append(cur.Lines, Line{N: n, Text: raw})
		}
	}

	d.Glossary = parseGlossary(d.Sections[SecGlossary])
	d.Requirements = parseRequirements(d.Sections[SecRequirements])
	d.Acceptance = parseAcceptance(d.Sections[SecAcceptance])
	for _, r := range d.Requirements {
		r.EARS, r.EARSErr = ParseEARS(r.Text)
	}
	return d
}

// parseRequirements reads "REQ-n: sentence" items. A requirement runs until a
// blank line or the next item, so long sentences may wrap.
func parseRequirements(s *Section) []*Requirement {
	if s == nil {
		return nil
	}
	var out []*Requirement
	var cur *Requirement
	for _, l := range s.Lines {
		t := strings.TrimSpace(l.Text)
		if t == "" {
			cur = nil
			continue
		}
		if m := reReqLine.FindStringSubmatch(l.Text); m != nil && looksLikeReqID(m[1]) {
			cur = &Requirement{ID: m[1], Line: l.N, Text: m[2]}
			if !reReqID.MatchString(m[1]) {
				cur.BadID = m[1]
			}
			out = append(out, cur)
			continue
		}
		if cur != nil && !reBulletOrNo.MatchString(l.Text) {
			cur.Text += " " + t
		}
	}
	for _, r := range out {
		r.Text, r.Links = stripLinks(normalizeSpace(r.Text), r.Line)
	}
	return out
}

// looksLikeReqID accepts REQ-ish prefixes so that "REQ-1a" or "req-3" are
// reported as malformed instead of silently ignored.
func looksLikeReqID(id string) bool {
	return strings.HasPrefix(strings.ToUpper(id), "REQ-")
}

func parseAcceptance(s *Section) []*AcceptanceEntry {
	if s == nil {
		return nil
	}
	var out []*AcceptanceEntry
	for _, l := range s.Lines {
		m := reAccLine.FindStringSubmatch(l.Text)
		if m == nil {
			continue
		}
		var refs []string
		for _, r := range strings.Split(m[1], ",") {
			refs = append(refs, strings.TrimSpace(r))
		}
		out = append(out, &AcceptanceEntry{Line: l.N, Refs: refs, Text: strings.TrimSpace(m[2])})
	}
	return out
}

func normalizeSpace(s string) string {
	return strings.Join(strings.Fields(s), " ")
}
