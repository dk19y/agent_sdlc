package lint

import (
	"regexp"
	"strings"
)

// EARS grammar (strict subset of Mavin et al., RE'09):
//
//	requirement := [where] {while} [when | if] core
//	where       := "Where" FEATURE ","
//	while       := "While" STATE ","
//	when        := "When" TRIGGER ","
//	if          := "If" CONDITION "," "then"
//	core        := ["the"] SYSTEM "shall" RESPONSE
//
// A requirement is treated as EARS when it starts with an EARS keyword or
// contains "shall". Anything else is free-form (quality, constraint, prose) and
// only gets the generic rules.

type Pattern string

const (
	PatUbiquitous Pattern = "ubiquitous"
	PatState      Pattern = "state-driven"
	PatEvent      Pattern = "event-driven"
	PatUnwanted   Pattern = "unwanted-behaviour"
	PatOptional   Pattern = "optional-feature"
	PatComplex    Pattern = "complex"
)

type EARS struct {
	Pattern   Pattern
	Feature   string
	States    []string
	Trigger   string
	Condition string
	HasThen   bool
	System    string // as written, article stripped
	Response  string // text after "shall"
	Negative  bool   // "shall not"
	ShallN    int
	Clauses   []Clause // in written order, for the ordering rule
}

type Clause struct {
	Keyword string // where | while | when | if
	Text    string
}

// EARSError means the sentence tried to be EARS but does not fit the grammar.
type EARSError struct {
	Rule    string // EARS-01, EARS-02, EARS-04, EARS-05
	Message string
}

var (
	reShall     = regexp.MustCompile(`(?i)\bshall\b`)
	reLeadKw    = regexp.MustCompile(`(?i)^(where|while|when|if)\b`)
	reThenLead  = regexp.MustCompile(`(?i)^then\b\s*`)
	reArticle   = regexp.MustCompile(`(?i)^(the|a|an)\s+`)
	reShallNot  = regexp.MustCompile(`(?i)^not\b\s*`)
	keywordRank = map[string]int{"where": 0, "while": 1, "when": 2, "if": 2}
)

// IsEARSCandidate reports whether a requirement should be held to EARS rules.
func IsEARSCandidate(text string) bool {
	t := strings.TrimSpace(text)
	return reLeadKw.MatchString(t) || reShall.MatchString(t)
}

// ParseEARS returns (nil, nil) for free-form requirements.
func ParseEARS(text string) (*EARS, *EARSError) {
	text = strings.TrimSpace(strings.TrimRight(strings.TrimSpace(text), "."))
	if !IsEARSCandidate(text) {
		return nil, nil
	}

	shalls := reShall.FindAllStringIndex(text, -1)
	if len(shalls) == 0 {
		return nil, &EARSError{"EARS-01", `starts with an EARS keyword but has no "shall"`}
	}
	e := &EARS{ShallN: len(shalls)}

	prefix := strings.TrimSpace(text[:shalls[0][0]])
	resp := strings.TrimSpace(text[shalls[0][1]:])
	if m := reShallNot.FindString(resp); m != "" {
		e.Negative = true
		resp = strings.TrimSpace(resp[len(m):])
	}
	e.Response = resp
	if resp == "" {
		return nil, &EARSError{"EARS-01", `nothing follows "shall"`}
	}

	segs := strings.Split(prefix, ",")
	systemSeg := strings.TrimSpace(segs[len(segs)-1])
	preamble := segs[:len(segs)-1]

	if reLeadKw.MatchString(systemSeg) {
		return nil, &EARSError{"EARS-01", `expected ", the <system> shall" after the condition clause (missing comma before the system?)`}
	}
	if m := reThenLead.FindString(systemSeg); m != "" {
		e.HasThen = true
		systemSeg = strings.TrimSpace(systemSeg[len(m):])
	}
	e.System = strings.TrimSpace(reArticle.ReplaceAllString(systemSeg, ""))
	if e.System == "" {
		return nil, &EARSError{"EARS-01", `no system named before "shall"`}
	}

	// Group comma-separated segments into keyword clauses; a segment without a
	// leading keyword continues the previous clause ("When A, B, or C, …").
	for _, seg := range preamble {
		s := strings.TrimSpace(seg)
		if s == "" {
			continue
		}
		if m := reLeadKw.FindString(s); m != "" {
			e.Clauses = append(e.Clauses, Clause{
				Keyword: strings.ToLower(m),
				Text:    strings.TrimSpace(s[len(m):]),
			})
			continue
		}
		if len(e.Clauses) == 0 {
			return nil, &EARSError{"EARS-01", "text before the system is not a Where/While/When/If clause: " + quote(s)}
		}
		last := &e.Clauses[len(e.Clauses)-1]
		last.Text += ", " + s
	}

	return e, e.classify()
}

func (e *EARS) classify() *EARSError {
	kinds := map[string]bool{}
	rank := -1
	for _, c := range e.Clauses {
		r := keywordRank[c.Keyword]
		if r < rank {
			return &EARSError{"EARS-02", "clauses out of order — use Where → While → When/If: " + quote(c.Keyword)}
		}
		rank = r
		switch c.Keyword {
		case "where":
			if e.Feature != "" {
				return &EARSError{"EARS-02", "more than one Where clause"}
			}
			e.Feature = c.Text
		case "while":
			e.States = append(e.States, c.Text)
		case "when":
			if e.Trigger != "" {
				return &EARSError{"EARS-02", "more than one When clause — split into separate requirements"}
			}
			e.Trigger = c.Text
		case "if":
			if e.Condition != "" {
				return &EARSError{"EARS-02", "more than one If clause — split into separate requirements"}
			}
			e.Condition = c.Text
		}
		kinds[c.Keyword] = true
	}

	if kinds["when"] && kinds["if"] {
		return &EARSError{"EARS-05", "combines When and If — a requirement is either a normal event (When) or an abnormal condition (If…then)"}
	}
	if kinds["if"] && !e.HasThen {
		return &EARSError{"EARS-04", `"If" clause without "then" before the system`}
	}
	if e.HasThen && !kinds["if"] {
		return &EARSError{"EARS-04", `"then" is only used after an If clause`}
	}

	switch len(kinds) {
	case 0:
		e.Pattern = PatUbiquitous
	case 1:
		switch {
		case kinds["while"]:
			e.Pattern = PatState
		case kinds["when"]:
			e.Pattern = PatEvent
		case kinds["if"]:
			e.Pattern = PatUnwanted
		case kinds["where"]:
			e.Pattern = PatOptional
		}
	default:
		e.Pattern = PatComplex
	}
	return nil
}

func quote(s string) string { return `"` + s + `"` }
