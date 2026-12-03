package lint

import (
	"regexp"
	"strings"
	"sync"
)

// Kind is closed: rules decide on it (TYPE-01 needs an actor, TYPE-02 an enum…).
type Kind string

const (
	KindActor   Kind = "actor"
	KindEntity  Kind = "entity"
	KindValue   Kind = "value"
	KindEnum    Kind = "enum"
	KindEvent   Kind = "event"
	KindFeature Kind = "feature"
)

var knownKinds = map[Kind]bool{
	KindActor: true, KindEntity: true, KindValue: true,
	KindEnum: true, KindEvent: true, KindFeature: true,
}

// FlagFailure marks an event as abnormal — the thing an If…then requirement handles.
const FlagFailure = "failure"

// Builtin nouns never need a glossary entry. Kept deliberately small.
var builtinTypes = map[string]bool{
	"text": true, "string": true, "integer": true, "number": true, "decimal": true,
	"boolean": true, "timestamp": true, "date": true, "time": true, "duration": true,
	"bytes": true, "id": true, "url": true, "email": true, "list": true,
}

type Term struct {
	Name       string
	Path       string // the term's note; empty when it is declared in the spec's own glossary
	Line       int
	Kind       Kind
	RawKind    string // as written, for error messages when Kind is unknown
	Flags      []string
	Definition string
	Aliases    []string
	Attributes []Attribute
	Values     []string // enum values, lower-cased
	Links      []Link   // links in the definition of a term note
}

type Attribute struct {
	Name string
	Type string
}

func (t *Term) HasFlag(f string) bool {
	for _, x := range t.Flags {
		if x == f {
			return true
		}
	}
	return false
}

// Names returns the term name plus aliases.
func (t *Term) Names() []string {
	return append([]string{t.Name}, t.Aliases...)
}

type Glossary struct {
	Terms     []*Term
	Malformed []Line // lines that start like an entry but don't parse
}

var (
	reEntryStart = regexp.MustCompile(`^\s*(?:[-*]\s+)?\*\*`)
	reEntry      = regexp.MustCompile(`^\s*(?:[-*]\s+)?\*\*(.+?)\*\*\s*(?:\(([^)]*)\))?\s*(?:—|–|-|:)?\s*(.*)$`)
	reAliases    = regexp.MustCompile(`(?i)\baliases?:\s*([^.]+)\.?`)
	reHas        = regexp.MustCompile(`(?i)\bhas\s+([^.]+)\.?`)
	reAttr       = regexp.MustCompile(`^\s*(?:an?\s+|the\s+)?([A-Za-z][\w\s-]*?)\s*\(([^)]+)\)\s*$`)
	reEnumLead   = regexp.MustCompile(`(?i)^\s*(?:one of:?|values?:?)\s*`)
	reListSplit  = regexp.MustCompile(`\s*,\s*(?:or\s+|and\s+)?|\s+or\s+|\s+and\s+`)
)

func parseGlossary(s *Section) *Glossary {
	g := &Glossary{}
	if s == nil {
		return g
	}
	var cur *Term
	for _, l := range s.Lines {
		t := strings.TrimSpace(l.Text)
		if t == "" {
			cur = nil
			continue
		}
		if reEntryStart.MatchString(l.Text) {
			m := reEntry.FindStringSubmatch(l.Text)
			if m == nil || strings.TrimSpace(m[1]) == "" {
				g.Malformed = append(g.Malformed, l)
				cur = nil
				continue
			}
			cur = &Term{Name: strings.TrimSpace(m[1]), Line: l.N, Definition: strings.TrimSpace(m[3])}
			parseKind(cur, m[2])
			g.Terms = append(g.Terms, cur)
			continue
		}
		if cur != nil {
			cur.Definition = strings.TrimSpace(cur.Definition + " " + t)
		}
	}
	for _, term := range g.Terms {
		parseDefinition(term)
	}
	return g
}

func parseKind(t *Term, raw string) {
	t.RawKind = strings.TrimSpace(raw)
	parts := strings.Split(raw, ",")
	k := Kind(strings.ToLower(strings.TrimSpace(parts[0])))
	if knownKinds[k] {
		t.Kind = k
	}
	for _, p := range parts[1:] {
		if f := strings.ToLower(strings.TrimSpace(p)); f != "" {
			t.Flags = append(t.Flags, f)
		}
	}
}

func parseDefinition(t *Term) {
	if m := reAliases.FindStringSubmatch(t.Definition); m != nil {
		for _, a := range reListSplit.Split(m[1], -1) {
			if a = strings.TrimSpace(a); a != "" {
				t.Aliases = append(t.Aliases, a)
			}
		}
	}
	if m := reHas.FindStringSubmatch(t.Definition); m != nil {
		for _, item := range splitTopLevel(m[1]) {
			if am := reAttr.FindStringSubmatch(item); am != nil {
				t.Attributes = append(t.Attributes, Attribute{
					Name: strings.TrimSpace(am[1]),
					Type: strings.TrimSpace(am[2]),
				})
			}
		}
	}
	if t.Kind == KindEnum {
		first := t.Definition
		if i := strings.Index(first, "."); i >= 0 {
			first = first[:i]
		}
		first = reEnumLead.ReplaceAllString(first, "")
		for _, v := range reListSplit.Split(first, -1) {
			if v = strings.ToLower(strings.TrimSpace(v)); v != "" {
				t.Values = append(t.Values, v)
			}
		}
	}
}

// splitTopLevel splits on commas and "and" that are not inside parentheses,
// so "size (File Size), owner (User) and status (Upload Status)" yields three items.
func splitTopLevel(s string) []string {
	var out []string
	depth, start := 0, 0
	for i := 0; i < len(s); i++ {
		switch s[i] {
		case '(':
			depth++
		case ')':
			depth--
		case ',':
			if depth == 0 {
				out = append(out, s[start:i])
				start = i + 1
			}
		}
	}
	out = append(out, s[start:])
	var res []string
	for _, item := range out {
		for _, p := range strings.Split(item, " and ") {
			if p = strings.TrimSpace(p); p != "" {
				res = append(res, p)
			}
		}
	}
	return res
}

// Lookup resolves a noun phrase (articles and possessives stripped, plural
// tolerated) to a term by name or alias.
func (g *Glossary) Lookup(phrase string) *Term {
	key := normalizeNoun(phrase)
	if key == "" {
		return nil
	}
	for _, t := range g.Terms {
		for _, n := range t.Names() {
			nk := strings.ToLower(n)
			if key == nk || key == nk+"s" || key == nk+"es" {
				return t
			}
		}
	}
	return nil
}

// Mentions returns the terms whose name or alias appears as a whole word in text.
func (g *Glossary) Mentions(text string) []*Term {
	var out []*Term
	for _, t := range g.Terms {
		for _, n := range t.Names() {
			if containsWord(text, n) {
				out = append(out, t)
				break
			}
		}
	}
	return out
}

func normalizeNoun(s string) string {
	s = strings.ToLower(strings.TrimSpace(s))
	for _, art := range []string{"the ", "a ", "an ", "each ", "every ", "any "} {
		s = strings.TrimPrefix(s, art)
	}
	s = strings.TrimSuffix(s, "'s")
	s = strings.TrimSuffix(s, "’s")
	return strings.TrimSpace(s)
}

// containsWord is a case-insensitive whole-word (or whole-phrase) match that
// also accepts a plural "s"/"es" or a possessive "'s".
func containsWord(text, word string) bool {
	if word == "" {
		return false
	}
	var re *regexp.Regexp
	if cached, ok := wordRegexCache.Load(word); ok {
		re = cached.(*regexp.Regexp)
	} else {
		re = regexp.MustCompile(`(?i)(^|[^\w])` + regexp.QuoteMeta(word) + `(s|es|'s|’s)?($|[^\w])`)
		wordRegexCache.Store(word, re)
	}
	return re.MatchString(text)
}

var wordRegexCache sync.Map // word → *regexp.Regexp
