package lint

import (
	"fmt"
	"regexp"
	"sort"
	"strings"
)

// Severity is closed: the exit code and reports decide on it.
type Severity string

const (
	SevError   Severity = "error"
	SevWarning Severity = "warning"
	SevInfo    Severity = "info"
)

// Finding is one rule violation at one line.
type Finding struct {
	Rule       string   `json:"rule"`
	File       string   `json:"file,omitempty"` // set when the line is in a term note, not in the spec
	Line       int      `json:"line"`
	Severity   Severity `json:"severity"`
	Message    string   `json:"message"`
	Suggestion string   `json:"suggestion,omitempty"`
	Context    string   `json:"context,omitempty"`
}

// Check runs every deterministic rule. Output is sorted by line, then rule.
func Check(d *Doc) []Finding {
	var fs []Finding
	fs = append(fs, checkSections(d)...)
	fs = append(fs, checkRequirementIDs(d)...)
	fs = append(fs, checkAcceptance(d)...)
	fs = append(fs, checkBoundaries(d)...)
	fs = append(fs, checkLexical(d)...)
	fs = append(fs, checkEARS(d)...)
	fs = append(fs, checkGlossary(d)...)
	fs = append(fs, checkLinks(d)...)
	fs = append(fs, checkTypes(d)...)
	SortFindings(fs)
	return fs
}

func SortFindings(fs []Finding) {
	sort.SliceStable(fs, func(i, j int) bool {
		if fs[i].File != fs[j].File {
			return fs[i].File < fs[j].File // the spec's own findings first
		}
		if fs[i].Line != fs[j].Line {
			return fs[i].Line < fs[j].Line
		}
		return fs[i].Rule < fs[j].Rule
	})
}

func headingLine(d *Doc) int {
	if s := d.Sections[SecGoal]; s != nil {
		return s.Line
	}
	return 1
}

// ── SPEC: document structure ─────────────────────────────────────────────────

var requiredSections = []struct {
	name string
	sev  Severity
}{
	{SecGoal, SevError},
	{SecGlossary, SevError},
	{SecRequirements, SevError},
	{SecAcceptance, SevError},
	{SecNonGoals, SevWarning},
	{SecBoundaries, SevWarning},
}

func checkSections(d *Doc) []Finding {
	var fs []Finding
	for _, rs := range requiredSections {
		s, ok := d.Sections[rs.name]
		if !ok && rs.name == SecGlossary && len(d.Glossary.Terms) > 0 {
			continue // the vault's term notes are the glossary
		}
		if !ok {
			fs = append(fs, Finding{
				Rule: "SPEC-01", Line: 1, Severity: rs.sev,
				Message: fmt.Sprintf("missing section: ## %s", titleCase(rs.name)),
			})
			continue
		}
		if s.Body() == "" {
			fs = append(fs, Finding{
				Rule: "SPEC-02", Line: s.Line, Severity: SevWarning,
				Message: fmt.Sprintf("section ## %s is empty", titleCase(rs.name)),
			})
		}
	}
	if s, ok := d.Sections[SecRequirements]; ok && s.Body() != "" && len(d.Requirements) == 0 {
		fs = append(fs, Finding{
			Rule: "SPEC-03", Line: s.Line, Severity: SevError,
			Message:    "## Requirements has text but no REQ-n: items",
			Suggestion: "write each requirement as its own line: REQ-1: When …, the … shall …",
		})
	}
	return fs
}

func checkRequirementIDs(d *Doc) []Finding {
	var fs []Finding
	seen := map[string]int{}
	for _, r := range d.Requirements {
		if r.BadID != "" {
			fs = append(fs, Finding{
				Rule: "SPEC-03", Line: r.Line, Severity: SevError,
				Message: fmt.Sprintf("malformed requirement ID %q — use REQ-<number>", r.BadID),
			})
			continue
		}
		if first, dup := seen[r.ID]; dup {
			fs = append(fs, Finding{
				Rule: "SPEC-03", Line: r.Line, Severity: SevError,
				Message: fmt.Sprintf("duplicate requirement ID %s (first at line %d)", r.ID, first),
			})
			continue
		}
		seen[r.ID] = r.Line
	}
	return fs
}

func checkAcceptance(d *Doc) []Finding {
	var fs []Finding
	known := map[string]bool{}
	for _, r := range d.Requirements {
		known[r.ID] = true
	}
	covered := map[string]bool{}
	for _, a := range d.Acceptance {
		for _, ref := range a.Refs {
			if !known[ref] {
				fs = append(fs, Finding{
					Rule: "SPEC-05", Line: a.Line, Severity: SevError,
					Message: fmt.Sprintf("acceptance check references unknown requirement %s", ref),
				})
				continue
			}
			covered[ref] = true
		}
	}
	if _, ok := d.Sections[SecAcceptance]; !ok {
		return fs // SPEC-01 already reports the missing section
	}
	reported := map[string]bool{} // a duplicated ID is SPEC-03's problem; report it uncovered once
	for _, r := range d.Requirements {
		if r.BadID == "" && !covered[r.ID] && !reported[r.ID] {
			reported[r.ID] = true
			fs = append(fs, Finding{
				Rule: "SPEC-04", Line: r.Line, Severity: SevWarning,
				Message:    fmt.Sprintf("%s has no acceptance check", r.ID),
				Suggestion: fmt.Sprintf("add \"- %s: <test or command that proves it>\" under ## Acceptance", r.ID),
			})
		}
	}
	return fs
}

var boundaryTiers = []struct {
	label string
	re    *regexp.Regexp
}{
	{"Always", regexp.MustCompile(`(?im)^\s*(?:[-*]\s+|#+\s+)?(?:\*\*)?always\b`)},
	{"Ask first", regexp.MustCompile(`(?im)^\s*(?:[-*]\s+|#+\s+)?(?:\*\*)?ask first\b`)},
	{"Never", regexp.MustCompile(`(?im)^\s*(?:[-*]\s+|#+\s+)?(?:\*\*)?never\b`)},
}

func checkBoundaries(d *Doc) []Finding {
	s, ok := d.Sections[SecBoundaries]
	if !ok || s.Body() == "" {
		return nil
	}
	body := s.Body()
	var missing []string
	for _, t := range boundaryTiers {
		if !t.re.MatchString(body) {
			missing = append(missing, t.label)
		}
	}
	if len(missing) == 0 {
		return nil
	}
	return []Finding{{
		Rule: "SPEC-06", Line: s.Line, Severity: SevWarning,
		Message: "## Boundaries is missing tier(s): " + strings.Join(missing, ", "),
		Suggestion: "list what the agent does without asking (Always:), needs approval for (Ask first:), " +
			"and must never do (Never:)",
	}}
}

// ── SPEC: lexical, over requirement text ─────────────────────────────────────

var vagueTerms = []string{
	"fast", "quickly", "quick", "slow", "easy", "easily", "simple", "simply",
	"user-friendly", "intuitive", "robust", "efficient", "efficiently",
	"appropriate", "appropriately", "adequate", "reasonable", "sufficient",
	"as needed", "as appropriate", "if possible", "where possible", "if necessary",
	"when necessary", "etc", "and so on", "flexible", "seamless", "seamlessly",
	"optimal", "optimally", "gracefully", "properly", "normally", "promptly",
	"various", "several", "some", "many", "few", "minimal", "maximum possible",
}

var (
	reVague       = buildWordAlternation(vagueTerms)
	reAndOr       = regexp.MustCompile(`(?i)\band/or\b`)
	rePlaceholder = regexp.MustCompile(`(?i)\b(TBD|TBC|TODO|FIXME|XXX)\b|\?\?\?`)
	reBound       = regexp.MustCompile(`(?i)\b(within|under|below|above|over|less than|more than|at most|at least|up to|every|after|before)\s+(\d+(?:\.\d+)?)\b(\s*%|\s+[a-zA-Z]+)?`)
	unitWords     = map[string]bool{
		"ms": true, "millisecond": true, "milliseconds": true, "s": true, "sec": true,
		"second": true, "seconds": true, "min": true, "minute": true, "minutes": true,
		"h": true, "hour": true, "hours": true, "day": true, "days": true, "week": true,
		"weeks": true, "b": true, "byte": true, "bytes": true, "kb": true, "mb": true,
		"gb": true, "tb": true, "kib": true, "mib": true, "gib": true, "px": true,
		"percent": true, "times": true, "attempts": true, "retries": true, "items": true,
		"requests": true, "characters": true, "chars": true, "rows": true, "records": true,
		"users": true, "fps": true, "rps": true, "qps": true, "m": true, "km": true,
		"cm": true, "mm": true, "cells": true, "segments": true, "ticks": true,
	}
)

func buildWordAlternation(words []string) *regexp.Regexp {
	q := make([]string, len(words))
	for i, w := range words {
		q[i] = regexp.QuoteMeta(w)
	}
	return regexp.MustCompile(`(?i)(?:^|[^\w-])(` + strings.Join(q, "|") + `)(?:$|[^\w-])`)
}

func checkLexical(d *Doc) []Finding {
	var fs []Finding
	for _, r := range d.Requirements {
		if terms := uniqueMatches(reVague, r.Text, 1); len(terms) > 0 {
			fs = append(fs, Finding{
				Rule: "SPEC-10", Line: r.Line, Severity: SevWarning,
				Message:    fmt.Sprintf("%s uses vague term(s): %s", r.ID, strings.Join(terms, ", ")),
				Suggestion: "replace with a measurable bound or a concrete behaviour",
			})
		}
		if reAndOr.MatchString(r.Text) {
			fs = append(fs, Finding{
				Rule: "SPEC-11", Line: r.Line, Severity: SevWarning,
				Message:    fmt.Sprintf(`%s uses "and/or"`, r.ID),
				Suggestion: "decide which one, or split into separate requirements",
			})
		}
		if ph := uniqueMatches(rePlaceholder, r.Text, 0); len(ph) > 0 {
			fs = append(fs, Finding{
				Rule: "SPEC-12", Line: r.Line, Severity: SevError,
				Message: fmt.Sprintf("%s contains placeholder(s): %s", r.ID, strings.Join(ph, ", ")),
			})
		}
		var unitless []string
		for _, m := range reBound.FindAllStringSubmatch(r.Text, -1) {
			unit := strings.ToLower(strings.TrimSpace(m[3]))
			if unit == "%" || unitWords[unit] {
				continue
			}
			unitless = append(unitless, strings.TrimSpace(m[1]+" "+m[2]))
		}
		if len(unitless) > 0 {
			fs = append(fs, Finding{
				Rule: "SPEC-13", Line: r.Line, Severity: SevWarning,
				Message:    fmt.Sprintf("%s has a bound without a unit: %s", r.ID, strings.Join(unitless, ", ")),
				Suggestion: `state the unit, e.g. "within 2 s" or "at most 10 MB"`,
			})
		}
	}
	return fs
}

func uniqueMatches(re *regexp.Regexp, s string, group int) []string {
	var out []string
	seen := map[string]bool{}
	for _, m := range re.FindAllStringSubmatch(s, -1) {
		v := strings.TrimSpace(m[group])
		if k := strings.ToLower(v); v != "" && !seen[k] {
			seen[k] = true
			out = append(out, v)
		}
	}
	return out
}

// ── EARS: sentence shape ─────────────────────────────────────────────────────

var (
	reModal     = regexp.MustCompile(`(?i)\b(must|should|will|may)\b`)
	reCompound  = regexp.MustCompile(`(?i)\s(and|or)\s|;`)
	rePassive   = regexp.MustCompile(`(?i)^be\s+\w+(ed|en)\b`)
	reTriggerOr = regexp.MustCompile(`(?i)\sor\s`)
)

func checkEARS(d *Doc) []Finding {
	var fs []Finding
	for _, r := range d.Requirements {
		if r.EARSErr != nil {
			fs = append(fs, Finding{
				Rule: r.EARSErr.Rule, Line: r.Line, Severity: SevError,
				Message: fmt.Sprintf("%s: %s", r.ID, r.EARSErr.Message),
			})
			continue
		}
		if r.EARS == nil {
			if reModal.MatchString(r.Text) {
				fs = append(fs, Finding{
					Rule: "EARS-03", Line: r.Line, Severity: SevInfo,
					Message:    fmt.Sprintf("%s is free-form and uses %q; if it is behaviour, write it as EARS with \"shall\"", r.ID, strings.ToLower(reModal.FindString(r.Text))),
					Suggestion: "e.g. When <trigger>, the <system> shall <response>.",
				})
			}
			continue
		}
		e := r.EARS
		if e.ShallN > 1 {
			fs = append(fs, Finding{
				Rule: "EARS-03", Line: r.Line, Severity: SevWarning,
				Message:    fmt.Sprintf(`%s has %d "shall"s — one requirement per sentence`, r.ID, e.ShallN),
				Suggestion: "split into separate requirements",
			})
		}
		if reCompound.MatchString(e.Response) {
			fs = append(fs, Finding{
				Rule: "EARS-06", Line: r.Line, Severity: SevWarning,
				Message:    fmt.Sprintf("%s response may state more than one behaviour: %q", r.ID, e.Response),
				Suggestion: "split so each requirement has one response that one test can verify",
			})
		}
		if reTriggerOr.MatchString(e.Trigger) {
			fs = append(fs, Finding{
				Rule: "EARS-07", Line: r.Line, Severity: SevWarning,
				Message:    fmt.Sprintf("%s trigger has alternatives: %q", r.ID, e.Trigger),
				Suggestion: "one trigger per requirement, or name the alternatives as one glossary event",
			})
		}
		if rePassive.MatchString(e.Response) {
			fs = append(fs, Finding{
				Rule: "EARS-08", Line: r.Line, Severity: SevWarning,
				Message:    fmt.Sprintf("%s response is passive: %q", r.ID, "shall "+e.Response),
				Suggestion: "make the system the actor: the <system> shall <verb> <object>",
			})
		}
		if e.Negative {
			fs = append(fs, Finding{
				Rule: "EARS-09", Line: r.Line, Severity: SevInfo,
				Message:    fmt.Sprintf(`%s is a negative requirement ("shall not") — hard to test exhaustively`, r.ID),
				Suggestion: "state the positive behaviour, or move it under ## Boundaries → Never",
			})
		}
	}
	return fs
}

// ── GLOSS: glossary well-formedness ──────────────────────────────────────────

func checkGlossary(d *Doc) []Finding {
	g := d.Glossary
	var fs []Finding
	for _, l := range g.Malformed {
		fs = append(fs, Finding{
			Rule: "GLOSS-04", Line: l.N, Severity: SevError,
			Message: "glossary line does not parse as **Term** (kind) — definition",
		})
	}

	owner := map[string]*Term{}
	for _, t := range g.Terms {
		switch {
		case t.RawKind == "":
			fs = append(fs, Finding{
				Rule: "GLOSS-04", File: t.Path, Line: t.Line, Severity: SevError,
				Message:    fmt.Sprintf("%q has no kind", t.Name),
				Suggestion: "add one of (actor), (entity), (value), (enum), (event), (feature)",
			})
		case t.Kind == "":
			fs = append(fs, Finding{
				Rule: "GLOSS-04", File: t.Path, Line: t.Line, Severity: SevError,
				Message:    fmt.Sprintf("%q has unknown kind %q", t.Name, t.RawKind),
				Suggestion: "use one of: actor, entity, value, enum, event, feature",
			})
		}
		for _, f := range t.Flags {
			if f != FlagFailure || t.Kind != KindEvent {
				fs = append(fs, Finding{
					Rule: "GLOSS-04", File: t.Path, Line: t.Line, Severity: SevError,
					Message: fmt.Sprintf("%q has unknown flag %q (only events take \"failure\")", t.Name, f),
				})
			}
		}
		if strings.TrimSpace(t.Definition) == "" {
			fs = append(fs, Finding{
				Rule: "GLOSS-04", File: t.Path, Line: t.Line, Severity: SevError,
				Message: fmt.Sprintf("%q has no definition", t.Name),
			})
		}

		for _, n := range t.Names() {
			k := strings.ToLower(n)
			if prev, dup := owner[k]; dup {
				fs = append(fs, Finding{
					Rule: "GLOSS-05", File: t.Path, Line: t.Line, Severity: SevError,
					Message: fmt.Sprintf("%q is already declared by %q (line %d)", n, prev.Name, prev.Line),
				})
				continue
			}
			owner[k] = t
		}

		if t.Kind == KindEnum && len(t.Values) < 2 {
			fs = append(fs, Finding{
				Rule: "GLOSS-06", File: t.Path, Line: t.Line, Severity: SevError,
				Message:    fmt.Sprintf("enum %q lists %d value(s); it needs at least 2", t.Name, len(t.Values)),
				Suggestion: "start the definition with the values: \"pending, done, failed.\"",
			})
		}

		// The Has/Aliases sentences name other terms ("status (Upload Status)"); only the prose counts.
		def := reHas.ReplaceAllString(reAliases.ReplaceAllString(t.Definition, ""), "")
		if containsWord(def, t.Name) {
			fs = append(fs, Finding{
				Rule: "GLOSS-07", File: t.Path, Line: t.Line, Severity: SevWarning,
				Message: fmt.Sprintf("definition of %q uses the term itself", t.Name),
			})
		}

		for _, a := range t.Attributes {
			if builtinTypes[strings.ToLower(a.Type)] || g.Lookup(a.Type) != nil {
				continue
			}
			fs = append(fs, Finding{
				Rule: "GLOSS-08", File: t.Path, Line: t.Line, Severity: SevError,
				Message:    fmt.Sprintf("attribute %q of %q has undeclared type %q", a.Name, t.Name, a.Type),
				Suggestion: "declare it in the glossary or use a builtin (text, integer, number, boolean, timestamp, duration, bytes, id)",
			})
		}
	}

	fs = append(fs, checkOrphans(d)...)
	return fs
}

// GLOSS-03: a declared term no requirement or attribute uses is either dead or
// a sign the requirements use a synonym.
func checkOrphans(d *Doc) []Finding {
	used := map[*Term]bool{}
	for _, r := range d.Requirements {
		for _, t := range d.Glossary.Mentions(r.Text) {
			used[t] = true
		}
	}
	for _, t := range d.Glossary.Terms {
		for _, a := range t.Attributes {
			if ref := d.Glossary.Lookup(a.Type); ref != nil {
				used[ref] = true
			}
		}
	}
	// An enum counts as used when any of its values appears in a requirement.
	for _, t := range d.Glossary.Terms {
		if t.Kind != KindEnum || used[t] {
			continue
		}
		for _, r := range d.Requirements {
			if anyWord(r.Text, t.Values) {
				used[t] = true
				break
			}
		}
	}
	var fs []Finding
	for _, t := range d.Glossary.Terms {
		if !used[t] {
			fs = append(fs, Finding{
				Rule: "GLOSS-03", File: t.Path, Line: t.Line, Severity: SevInfo,
				Message: fmt.Sprintf("%q is declared but no requirement uses it", t.Name),
			})
		}
	}
	return fs
}

// ── GLOSS: links, when the terms are notes ───────────────────────────────────

func checkLinks(d *Doc) []Finding {
	g := d.Glossary
	var fs []Finding
	for _, r := range d.Requirements {
		for _, l := range r.Links {
			t := g.byName(l.Target)
			if t == nil {
				fs = append(fs, Finding{
					Rule: "GLOSS-09", Line: r.Line, Severity: SevError,
					Message:    fmt.Sprintf("%s links to [[%s]], which is not a declared term", r.ID, l.Target),
					Suggestion: fmt.Sprintf("add a note named %q with a kind, or link an existing term", l.Target),
				})
				continue
			}
			if l.Shown != "" && g.Lookup(l.Shown) != t {
				fs = append(fs, Finding{
					Rule: "GLOSS-02", Line: r.Line, Severity: SevWarning,
					Message:    fmt.Sprintf("%s shows %q for [[%s]], which is neither its name nor an alias", r.ID, l.Shown, t.Name),
					Suggestion: fmt.Sprintf("use %q, or add %q to the aliases of the note", t.Name, l.Shown),
				})
			}
		}
	}
	for _, t := range g.Terms {
		for _, l := range t.Links {
			if g.byName(l.Target) == nil {
				fs = append(fs, Finding{
					Rule: "GLOSS-09", File: t.Path, Line: l.Line, Severity: SevError,
					Message: fmt.Sprintf("definition of %q links to [[%s]], which is not a declared term", t.Name, l.Target),
				})
			}
		}
	}
	return fs
}

// ── TYPE: EARS slots checked against glossary kinds ──────────────────────────

func checkTypes(d *Doc) []Finding {
	g := d.Glossary
	if len(g.Terms) == 0 {
		return nil // SPEC-01/02 already cover a missing or empty glossary
	}
	var fs []Finding
	for _, r := range d.Requirements {
		e := r.EARS
		if e == nil {
			continue
		}

		switch t := g.Lookup(e.System); {
		case t == nil:
			fs = append(fs, Finding{
				Rule: "TYPE-01", Line: r.Line, Severity: SevError,
				Message:    fmt.Sprintf("%s: system %q is not in the glossary", r.ID, e.System),
				Suggestion: fmt.Sprintf("declare **%s** (actor) — …, or use an existing actor", e.System),
			})
		case t.Kind != KindActor:
			fs = append(fs, Finding{
				Rule: "TYPE-01", Line: r.Line, Severity: SevError,
				Message: fmt.Sprintf("%s: system %q is a %s, not an actor", r.ID, t.Name, t.Kind),
			})
		}

		for _, st := range e.States {
			if !mentionsEnumValue(g, st) {
				fs = append(fs, Finding{
					Rule: "TYPE-02", Line: r.Line, Severity: SevWarning,
					Message:    fmt.Sprintf("%s: While-state %q uses no declared enum value", r.ID, st),
					Suggestion: "declare the state as a value of an (enum) term, e.g. **Upload Status** (enum) — pending, processing, done.",
				})
			}
		}

		if e.Feature != "" && !mentionsKind(g, e.Feature, KindFeature) {
			fs = append(fs, Finding{
				Rule: "TYPE-05", Line: r.Line, Severity: SevError,
				Message:    fmt.Sprintf("%s: Where-clause %q names no (feature) term", r.ID, e.Feature),
				Suggestion: "Where is for configuration variants; declare the feature, or use While for runtime state",
			})
		}
	}
	return fs
}

func mentionsEnumValue(g *Glossary, text string) bool {
	for _, t := range g.Terms {
		if t.Kind == KindEnum && anyWord(text, t.Values) {
			return true
		}
	}
	return false
}

func mentionsKind(g *Glossary, text string, k Kind) bool {
	for _, t := range g.Mentions(text) {
		if t.Kind == k {
			return true
		}
	}
	return false
}

func anyWord(text string, words []string) bool {
	for _, w := range words {
		if containsWord(text, w) {
			return true
		}
	}
	return false
}

func titleCase(s string) string {
	if s == "" {
		return s
	}
	return strings.ToUpper(s[:1]) + s[1:]
}
