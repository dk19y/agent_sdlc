package lint

import (
	"encoding/json"
	"strings"
	"testing"
)

const semSpec = `# T
## Glossary
**Web App** (actor) — the client and API.
**User** (actor) — a person.
**Upload** (entity) — a file a User submits. Has status (Upload Status).
**Upload Status** (enum) — pending, processing, done.
## Requirements
REQ-1: When the User is logged in, the Web App shall show the Upload list.
REQ-2: When the payment fails, the Web App shall handle it gracefully.
REQ-3: When a User submits a file, the Web App shall store the attachment in the bucket.
REQ-4: The Web App shall use TLS 1.3.
`

func answers(t *testing.T, js string) []Answer {
	t.Helper()
	var a []Answer
	if err := json.Unmarshal([]byte(js), &a); err != nil {
		t.Fatal(err)
	}
	return a
}

func TestTasksSelectRelevantItems(t *testing.T) {
	d := Parse("t.md", semSpec)
	got := map[string][]string{}
	for _, task := range Tasks(d) {
		for _, it := range task.Items {
			got[task.Rule] = append(got[task.Rule], it.ID)
		}
		if task.Instructions == "" || task.AnswerShape == "" {
			t.Errorf("%s: missing instructions or answer shape", task.Rule)
		}
	}
	want := map[string]string{
		"GLOSS-01": "REQ-1 REQ-2 REQ-3 REQ-4",
		"EARS-20":  "REQ-1 REQ-2 REQ-3", // ubiquitous REQ-4 has no trigger
		"EARS-22":  "REQ-1 REQ-2 REQ-3",
		"EARS-24":  "REQ-1 REQ-2 REQ-3 REQ-4",
	}
	for rule, ids := range want {
		if g := strings.Join(got[rule], " "); g != ids {
			t.Errorf("%s items = %q, want %q", rule, g, ids)
		}
	}
}

func TestVerifyFindingsAndGuards(t *testing.T) {
	d := Parse("t.md", semSpec)
	res, err := Verify(d, answers(t, `[
		{"rule": "EARS-20", "items": [
			{"id": "REQ-1", "verdict": "fail", "evidence": "the User is logged in", "reason": "a lasting state"},
			{"id": "REQ-2", "verdict": "pass", "evidence": "", "reason": "an event"},
			{"id": "REQ-3", "verdict": "fail", "evidence": "words not in the requirement", "reason": "hallucinated"},
			{"id": "REQ-99", "verdict": "fail", "evidence": "x", "reason": "unknown id"}
		]},
		{"rule": "EARS-22", "items": [
			{"id": "REQ-2", "verdict": "fail", "evidence": "the payment fails", "reason": "a failure belongs in If…then"}
		]},
		{"rule": "EARS-24", "items": [
			{"id": "REQ-2", "verdict": "unsure", "evidence": "handle it gracefully", "reason": "no observable outcome?"}
		]},
		{"rule": "GLOSS-01", "items": [
			{"id": "REQ-3", "phrase": "file", "synonym_of": "Upload", "reason": "means an Upload"},
			{"id": "REQ-3", "phrase": "attachment", "synonym_of": "Upload", "reason": "means an Upload"},
			{"id": "REQ-3", "phrase": "bucket", "synonym_of": "", "reason": "undeclared"},
			{"id": "REQ-3", "phrase": "User", "synonym_of": "", "reason": "wrongly flags a declared term"},
			{"id": "REQ-1", "phrase": "list", "synonym_of": "", "reason": "generic noun"},
			{"id": "REQ-1", "phrase": "session", "synonym_of": "", "reason": "not in the text"}
		]}
	]`))
	if err != nil {
		t.Fatal(err)
	}
	var got []string
	for _, f := range res.Findings {
		b, _ := json.Marshal(f.Line)
		got = append(got, f.Rule+"@"+string(b)+":"+string(f.Severity))
	}
	want := []string{
		"EARS-20@8:warning",   // REQ-1 state used as trigger
		"EARS-22@9:warning",   // REQ-2 failure under When
		"EARS-24@9:info",      // REQ-2 unsure → info
		"GLOSS-01@10:warning", // bucket
		"GLOSS-02@10:warning", // file → Upload
		"GLOSS-02@10:warning", // attachment → Upload
	}
	if strings.Join(got, " ") != strings.Join(want, " ") {
		t.Errorf("findings\n got  %v\n want %v", got, want)
	}
	// hallucinated evidence, declared "User", generic "list", absent "session"
	if res.Dropped != 4 {
		t.Errorf("dropped = %d, want 4", res.Dropped)
	}
}

func TestVerifyRejectsBadAnswers(t *testing.T) {
	d := Parse("t.md", semSpec)
	if _, err := Verify(d, answers(t, `[{"rule": "EARS-99", "items": []}]`)); err == nil {
		t.Error("unknown rule should be an error")
	}
	if _, err := Verify(d, answers(t, `[{"rule": "EARS-20", "items": [
		{"id": "REQ-1", "verdict": "maybe", "evidence": "the User is logged in", "reason": "?"}
	]}]`)); err == nil {
		t.Error("verdict outside pass|fail|unsure should be an error")
	}
}
