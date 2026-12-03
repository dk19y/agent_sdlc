// spec-lint — lints SPEC.md files: document structure, EARS sentence shape,
// glossary-as-types, plus semantic rules judged by a model outside the binary.
// A spec either carries its own glossary or sits in a vault whose notes are its terms.
//
// Usage:
//
//	spec-lint check  [--json] SPEC.md...           deterministic rules
//	spec-lint tasks  SPEC.md                       semantic work items (JSON) for a model to answer
//	spec-lint verify [--json] SPEC.md answers.json guard model answers, print semantic findings
//
// Exit codes: 0 no error-severity findings, 1 error findings, 2 usage or I/O failure.
// Rules: RULES.md. Skill workflow: SKILL.md.
package main

import (
	"encoding/json"
	"errors"
	"flag"
	"fmt"
	"io"
	"os"

	"spec-lint/lint"
)

const usage = `usage:
  spec-lint check  [--json] SPEC.md...
  spec-lint tasks  SPEC.md
  spec-lint verify [--json] SPEC.md answers.json   (answers.json may be - for stdin)`

func main() {
	if len(os.Args) < 2 {
		fail(errors.New(usage))
	}
	cmd, args := os.Args[1], os.Args[2:]
	var err error
	code := 0
	switch cmd {
	case "check":
		code, err = runCheck(args)
	case "tasks":
		err = runTasks(args)
	case "verify":
		code, err = runVerify(args)
	case "-h", "--help", "help":
		fmt.Println(usage)
		return
	default:
		err = fmt.Errorf("unknown command %q\n%s", cmd, usage)
	}
	if err != nil {
		fail(err)
	}
	os.Exit(code)
}

type fileFindings struct {
	File     string         `json:"file"`
	Findings []lint.Finding `json:"findings"`
	Dropped  int            `json:"dropped,omitempty"`
}

func runCheck(args []string) (int, error) {
	fs := flag.NewFlagSet("check", flag.ContinueOnError)
	asJSON := fs.Bool("json", false, "print findings as JSON")
	if err := fs.Parse(args); err != nil {
		return 0, err
	}
	if fs.NArg() == 0 {
		return 0, errors.New("check: no spec files given")
	}
	var out []fileFindings
	for _, path := range fs.Args() {
		d, err := lint.ParseFile(path)
		if err != nil {
			return 0, err
		}
		out = append(out, fileFindings{File: path, Findings: lint.Check(d)})
	}
	return emit(out, *asJSON)
}

func runTasks(args []string) error {
	if len(args) != 1 {
		return errors.New("tasks: give exactly one spec file")
	}
	d, err := lint.ParseFile(args[0])
	if err != nil {
		return err
	}
	tasks := lint.Tasks(d)
	if tasks == nil {
		tasks = []lint.Task{}
	}
	enc := json.NewEncoder(os.Stdout)
	enc.SetIndent("", "  ")
	return enc.Encode(tasks)
}

func runVerify(args []string) (int, error) {
	fs := flag.NewFlagSet("verify", flag.ContinueOnError)
	asJSON := fs.Bool("json", false, "print findings as JSON")
	if err := fs.Parse(args); err != nil {
		return 0, err
	}
	if fs.NArg() != 2 {
		return 0, errors.New("verify: give a spec file and an answers file")
	}
	d, err := lint.ParseFile(fs.Arg(0))
	if err != nil {
		return 0, err
	}
	raw, err := readInput(fs.Arg(1))
	if err != nil {
		return 0, fmt.Errorf("read answers: %w", err)
	}
	var answers []lint.Answer
	if err := json.Unmarshal(raw, &answers); err != nil {
		return 0, fmt.Errorf("answers must be a JSON array of {rule, items}: %w", err)
	}
	res, err := lint.Verify(d, answers)
	if err != nil {
		return 0, err
	}
	if res.Dropped > 0 && !*asJSON {
		fmt.Fprintf(os.Stderr, "spec-lint: dropped %d model finding(s) whose evidence was not in the spec or that resolve to a declared term\n", res.Dropped)
	}
	return emit([]fileFindings{{File: fs.Arg(0), Findings: res.Findings, Dropped: res.Dropped}}, *asJSON)
}

func emit(out []fileFindings, asJSON bool) (int, error) {
	code := 0
	total := 0
	for i, f := range out {
		if f.Findings == nil {
			out[i].Findings = []lint.Finding{} // JSON consumers get [], not null
		}
		total += len(f.Findings)
		for _, x := range f.Findings {
			if x.Severity == lint.SevError {
				code = 1
			}
		}
	}
	if asJSON {
		enc := json.NewEncoder(os.Stdout)
		enc.SetIndent("", "  ")
		return code, enc.Encode(out)
	}
	for _, f := range out {
		for _, x := range f.Findings {
			file := f.File
			if x.File != "" {
				file = x.File
			}
			fmt.Printf("%s:%d  %-8s %-7s %s\n", file, x.Line, x.Rule, x.Severity, x.Message)
			if x.Suggestion != "" {
				fmt.Printf("    → %s\n", x.Suggestion)
			}
		}
	}
	fmt.Printf("spec-lint: %d file(s), %d finding(s)\n", len(out), total)
	return code, nil
}

func readInput(path string) ([]byte, error) {
	if path == "-" {
		return io.ReadAll(os.Stdin)
	}
	return os.ReadFile(path)
}

func fail(err error) {
	fmt.Fprintln(os.Stderr, "spec-lint:", err)
	os.Exit(2)
}
