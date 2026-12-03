package lint

import (
	"embed"
	"encoding/json"
	"fmt"
	"strings"
)

// Semantic rules need judgment, so the binary does not call a model. It emits
// one Task per rule (instructions + items); the caller — Claude running the
// skill, or a Haiku subagent — answers each Task; Verify then applies the
// deterministic guards and turns answers into findings.
//
//	spec-lint tasks  SPEC.md            → []Task (JSON)
//	(model answers each task)           → []Answer (JSON)
//	spec-lint verify SPEC.md answers    → []Finding

//go:embed prompts/*.md
var promptFS embed.FS

func prompt(name string) string {
	b, err := promptFS.ReadFile("prompts/" + name)
	if err != nil {
		panic("missing embedded prompt " + name) // build-time invariant
	}
	return string(b)
}

// Task is one semantic rule over the requirements it applies to.
type Task struct {
	Rule         string         `json:"rule"`
	Instructions string         `json:"instructions"`
	AnswerShape  string         `json:"answer_shape"`
	Glossary     []glossaryItem `json:"glossary"`
	GenericNouns []string       `json:"generic_nouns,omitempty"`
	Items        []TaskItem     `json:"items"`
}

type TaskItem struct {
	ID          string `json:"id"`
	Requirement string `json:"requirement"`
	Target      string `json:"target,omitempty"`
}

// Answer is what the model returns for one Task.
type Answer struct {
	Rule  string            `json:"rule"`
	Items []json.RawMessage `json:"items"`
}

type verdictItem struct {
	ID         string `json:"id"`
	Verdict    string `json:"verdict"`
	Evidence   string `json:"evidence"`
	Reason     string `json:"reason"`
	Suggestion string `json:"suggestion"`
}

type nounItem struct {
	ID        string `json:"id"`
	Phrase    string `json:"phrase"`
	SynonymOf string `json:"synonym_of"`
	Reason    string `json:"reason"`
}

const (
	verdictShape = `{"rule": "<rule>", "items": [{"id": "REQ-n", "verdict": "pass|fail|unsure", "evidence": "<verbatim words from the requirement, empty on pass>", "reason": "<one sentence>", "suggestion": "<rewritten requirement on fail, else empty>"}]}`
	nounShape    = `{"rule": "GLOSS-01", "items": [{"id": "REQ-n", "phrase": "<verbatim noun phrase>", "synonym_of": "<exact glossary term or empty>", "reason": "<one sentence>"}]}`
)

// genericNouns never need declaring (GLOSS-01). Kept small and fixed so
// "is this a domain noun?" has one answer across runs.
var genericNouns = []string{
	"time", "duration", "millisecond", "second", "minute", "hour", "day", "week",
	"byte", "request", "response", "error", "error message", "message", "value",
	"field", "list", "number", "text", "status code", "page", "screen", "button",
	"system", "data", "result", "attempt",
}

// verdictRule is a yes/no rule over one slot of each selected requirement.
type verdictRule struct {
	ID     string
	Prompt string
	Target func(r *Requirement) (string, bool)
}

var verdictRules = []verdictRule{
	{
		ID: "EARS-20", Prompt: "ears-20.md",
		Target: func(r *Requirement) (string, bool) {
			if r.EARS == nil || r.EARS.Trigger == "" {
				return "", false
			}
			return r.EARS.Trigger, true
		},
	},
	{
		ID: "EARS-22", Prompt: "ears-22.md",
		Target: func(r *Requirement) (string, bool) {
			switch {
			case r.EARS == nil:
				return "", false
			case r.EARS.Trigger != "":
				return "When: " + r.EARS.Trigger, true
			case r.EARS.Condition != "":
				return "If: " + r.EARS.Condition, true
			}
			return "", false
		},
	},
	{
		ID: "EARS-24", Prompt: "ears-24.md",
		Target: func(r *Requirement) (string, bool) {
			if r.EARS == nil {
				return "", false
			}
			return r.EARS.Response, true
		},
	},
}

type glossaryItem struct {
	Term    string   `json:"term"`
	Kind    string   `json:"kind"`
	Flags   []string `json:"flags,omitempty"`
	Aliases []string `json:"aliases,omitempty"`
	Values  []string `json:"values,omitempty"`
}

func glossaryContext(g *Glossary) []glossaryItem {
	out := make([]glossaryItem, 0, len(g.Terms))
	for _, t := range g.Terms {
		out = append(out, glossaryItem{
			Term: t.Name, Kind: string(t.Kind), Flags: t.Flags, Aliases: t.Aliases, Values: t.Values,
		})
	}
	return out
}

// Tasks returns the semantic work for a document. Rules with nothing to judge
// are omitted.
func Tasks(d *Doc) []Task {
	gloss := glossaryContext(d.Glossary)
	var tasks []Task

	if len(d.Glossary.Terms) > 0 {
		var items []TaskItem
		for _, r := range d.Requirements {
			if r.BadID == "" {
				items = append(items, TaskItem{ID: r.ID, Requirement: r.Text})
			}
		}
		if len(items) > 0 {
			tasks = append(tasks, Task{
				Rule: "GLOSS-01", Instructions: prompt("gloss-01.md"), AnswerShape: nounShape,
				Glossary: gloss, GenericNouns: genericNouns, Items: items,
			})
		}
	}

	for _, vr := range verdictRules {
		var items []TaskItem
		for _, r := range d.Requirements {
			if r.BadID != "" {
				continue
			}
			if target, ok := vr.Target(r); ok {
				items = append(items, TaskItem{ID: r.ID, Requirement: r.Text, Target: target})
			}
		}
		if len(items) == 0 {
			continue
		}
		tasks = append(tasks, Task{
			Rule:         vr.ID,
			Instructions: prompt("verdict-common.md") + "\n\n" + prompt(vr.Prompt),
			AnswerShape:  strings.Replace(verdictShape, "<rule>", vr.ID, 1),
			Glossary:     gloss,
			Items:        items,
		})
	}
	return tasks
}

// VerifyResult carries findings plus how many model claims the guards rejected.
type VerifyResult struct {
	Findings []Finding `json:"findings"`
	Dropped  int       `json:"dropped"`
}

// Verify turns model answers into findings. Guards:
//   - an answer for an unknown rule or requirement is an error / ignored;
//   - a finding whose evidence is not verbatim in the requirement is dropped;
//   - GLOSS-01 nouns that resolve to a declared term, enum value or generic
//     noun are dropped;
//   - semantic findings are never errors: fail → warning, unsure → info.
func Verify(d *Doc, answers []Answer) (VerifyResult, error) {
	byID := map[string]*Requirement{}
	for _, r := range d.Requirements {
		if r.BadID == "" {
			byID[r.ID] = r
		}
	}
	known := map[string]bool{"GLOSS-01": true}
	for _, vr := range verdictRules {
		known[vr.ID] = true
	}

	var res VerifyResult
	for _, a := range answers {
		if !known[a.Rule] {
			return res, fmt.Errorf("answer for unknown rule %q", a.Rule)
		}
		var fs []Finding
		var dropped int
		var err error
		if a.Rule == "GLOSS-01" {
			fs, dropped, err = verifyNouns(d, byID, a.Items)
		} else {
			fs, dropped, err = verifyVerdicts(a.Rule, byID, a.Items)
		}
		if err != nil {
			return res, fmt.Errorf("%s: %w", a.Rule, err)
		}
		res.Findings = append(res.Findings, fs...)
		res.Dropped += dropped
	}
	SortFindings(res.Findings)
	return res, nil
}

func verifyVerdicts(rule string, byID map[string]*Requirement, raw []json.RawMessage) ([]Finding, int, error) {
	var fs []Finding
	dropped := 0
	seen := map[string]bool{}
	for _, m := range raw {
		var it verdictItem
		if err := json.Unmarshal(m, &it); err != nil {
			return nil, 0, fmt.Errorf("decode item: %w", err)
		}
		r := byID[it.ID]
		if r == nil || seen[it.ID] || it.Verdict == "pass" {
			continue
		}
		seen[it.ID] = true
		if it.Verdict != "fail" && it.Verdict != "unsure" {
			return nil, 0, fmt.Errorf("%s: verdict %q is not pass|fail|unsure", it.ID, it.Verdict)
		}
		if it.Evidence == "" || !containsFold(r.Text, it.Evidence) {
			dropped++
			continue
		}
		f := Finding{
			Rule: rule, Line: r.Line, Severity: SevWarning,
			Message:    fmt.Sprintf("%s: %s (%q)", r.ID, strings.TrimSpace(it.Reason), it.Evidence),
			Suggestion: strings.TrimSpace(it.Suggestion),
			Context:    "model verdict: " + it.Verdict,
		}
		if it.Verdict == "unsure" {
			f.Severity = SevInfo
			f.Message = fmt.Sprintf("%s: model unsure — %s (%q)", r.ID, strings.TrimSpace(it.Reason), it.Evidence)
		}
		fs = append(fs, f)
	}
	return fs, dropped, nil
}

func verifyNouns(d *Doc, byID map[string]*Requirement, raw []json.RawMessage) ([]Finding, int, error) {
	generic := map[string]bool{}
	for _, n := range genericNouns {
		generic[n] = true
	}
	var fs []Finding
	dropped := 0
	seen := map[string]bool{}
	for _, m := range raw {
		var it nounItem
		if err := json.Unmarshal(m, &it); err != nil {
			return nil, 0, fmt.Errorf("decode item: %w", err)
		}
		r := byID[it.ID]
		phrase := strings.TrimSpace(it.Phrase)
		if r == nil || phrase == "" {
			continue
		}
		if !containsFold(r.Text, phrase) {
			dropped++
			continue
		}
		norm := normalizeNoun(phrase)
		if d.Glossary.Lookup(phrase) != nil || generic[norm] || generic[strings.TrimSuffix(norm, "s")] ||
			anyEnumValue(d.Glossary, norm) {
			dropped++
			continue
		}
		key := it.ID + "|" + strings.ToLower(norm)
		if seen[key] {
			continue
		}
		seen[key] = true

		if syn := d.Glossary.Lookup(it.SynonymOf); syn != nil {
			fs = append(fs, Finding{
				Rule: "GLOSS-02", Line: r.Line, Severity: SevWarning,
				Message:    fmt.Sprintf("%s: %q looks like a synonym of glossary term %q", r.ID, phrase, syn.Name),
				Suggestion: fmt.Sprintf("use %q, or declare %q as an alias of it", syn.Name, phrase),
				Context:    strings.TrimSpace(it.Reason),
			})
			continue
		}
		fs = append(fs, Finding{
			Rule: "GLOSS-01", Line: r.Line, Severity: SevWarning,
			Message:    fmt.Sprintf("%s: domain noun %q is not in the glossary", r.ID, phrase),
			Suggestion: fmt.Sprintf("declare **%s** (<kind>) — … under ## Glossary", titleCase(norm)),
			Context:    strings.TrimSpace(it.Reason),
		})
	}
	return fs, dropped, nil
}

func anyEnumValue(g *Glossary, s string) bool {
	for _, t := range g.Terms {
		for _, v := range t.Values {
			if v == s {
				return true
			}
		}
	}
	return false
}

func containsFold(haystack, needle string) bool {
	return strings.Contains(strings.ToLower(normalizeSpace(haystack)), strings.ToLower(normalizeSpace(needle)))
}
