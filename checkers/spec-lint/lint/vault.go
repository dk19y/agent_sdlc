package lint

import (
	"io/fs"
	"os"
	"path/filepath"
	"regexp"
	"strings"
)

// A spec may live in a vault of linked notes instead of carrying its own
// "## Glossary". The vault is then the glossary: every note whose properties
// name a kind is a term, the note's name is the term's name, and its text is
// the definition, written as in v0.
//
//	---
//	kind: event
//	failure: true
//	aliases: [storage outage]
//	---
//	The [[Web App]] cannot reach object storage.
//
// The spec names a term with a [[link]]. A link is reduced to the words it
// shows before any rule runs, so the rules read the same sentences either way.

// Link is one [[Target]] or [[Target|shown]] in a requirement or a definition.
type Link struct {
	Target string
	Shown  string // empty when the link shows its target
	Line   int
}

var reLink = regexp.MustCompile(`\[\[([^\]|#]+)(?:#[^\]|]*)?(?:\|([^\]]*))?\]\]`)

// stripLinks replaces each link with the words it shows and returns the links found.
func stripLinks(text string, line int) (string, []Link) {
	var links []Link
	out := reLink.ReplaceAllStringFunc(text, func(m string) string {
		p := reLink.FindStringSubmatch(m)
		l := Link{Target: strings.TrimSpace(p[1]), Shown: strings.TrimSpace(p[2]), Line: line}
		links = append(links, l)
		if l.Shown != "" {
			return l.Shown
		}
		return l.Target
	})
	return out, links
}

// vaultRoot is the nearest folder above the spec that Obsidian has opened as a
// vault, or the spec's own folder when there is none.
func vaultRoot(spec string) string {
	start := filepath.Dir(spec)
	for dir := start; ; dir = filepath.Dir(dir) {
		if st, err := os.Stat(filepath.Join(dir, ".obsidian")); err == nil && st.IsDir() {
			return dir
		}
		if dir == filepath.Dir(dir) {
			return start
		}
	}
}

// loadTermNotes reads every term note under root. Notes with no kind are other
// documents (a PRD, an ADR, another spec) and are left alone.
func loadTermNotes(root, spec string) (*Glossary, error) {
	g := &Glossary{}
	err := filepath.WalkDir(root, func(path string, e fs.DirEntry, err error) error {
		if err != nil {
			return err
		}
		if e.IsDir() {
			if path != root && strings.HasPrefix(e.Name(), ".") {
				return filepath.SkipDir
			}
			return nil
		}
		if filepath.Ext(path) != ".md" || filepath.Clean(path) == filepath.Clean(spec) {
			return nil
		}
		data, err := os.ReadFile(path)
		if err != nil {
			return err
		}
		if t := parseTermNote(path, string(data)); t != nil {
			g.Terms = append(g.Terms, t)
		}
		return nil
	})
	return g, err
}

// parseTermNote returns nil when the note declares no kind.
func parseTermNote(path, src string) *Term {
	props, body, first := frontmatter(src)
	kind, ok := props["kind"]
	if !ok {
		return nil
	}
	t := &Term{Name: strings.TrimSuffix(filepath.Base(path), ".md"), Path: path, Line: first}
	parseKind(t, strings.Join(kind, ","))
	if v := props["failure"]; len(v) == 1 && strings.EqualFold(v[0], "true") {
		t.Flags = append(t.Flags, FlagFailure)
	}
	t.Aliases = append(t.Aliases, props["aliases"]...)

	// The definition is the note's text up to its first sub-heading.
	var def []string
	started := false
	for i, raw := range strings.Split(body, "\n") {
		line := strings.TrimSpace(raw)
		if strings.HasPrefix(line, "## ") {
			break
		}
		if line == "" || strings.HasPrefix(line, "# ") {
			continue
		}
		if !started {
			t.Line, started = first+i, true
		}
		text, links := stripLinks(line, first+i)
		t.Links = append(t.Links, links...)
		def = append(def, text)
	}
	t.Definition = normalizeSpace(strings.Join(def, " "))
	parseDefinition(t)
	return t
}

// frontmatter reads the "key: value" properties between a note's leading "---"
// lines. A list is written inline ([a, b]) or as one "- item" per line. It
// returns the properties, the rest of the note, and the line the rest starts on.
func frontmatter(src string) (map[string][]string, string, int) {
	props := map[string][]string{}
	lines := strings.Split(strings.ReplaceAll(src, "\r\n", "\n"), "\n")
	if len(lines) == 0 || strings.TrimSpace(lines[0]) != "---" {
		return props, src, 1
	}
	key := ""
	for i := 1; i < len(lines); i++ {
		line := strings.TrimSpace(lines[i])
		if line == "---" {
			return props, strings.Join(lines[i+1:], "\n"), i + 2
		}
		if item, ok := strings.CutPrefix(line, "- "); ok && key != "" {
			props[key] = append(props[key], unquote(item))
			continue
		}
		k, v, ok := strings.Cut(line, ":")
		if !ok {
			continue
		}
		key, v = strings.ToLower(strings.TrimSpace(k)), strings.TrimSpace(v)
		props[key] = nil
		if inner, ok := strings.CutPrefix(v, "["); ok {
			for _, item := range strings.Split(strings.TrimSuffix(inner, "]"), ",") {
				if item = unquote(item); item != "" {
					props[key] = append(props[key], item)
				}
			}
		} else if v != "" {
			props[key] = []string{unquote(v)}
		}
	}
	return map[string][]string{}, src, 1 // never closed: not frontmatter
}

func unquote(s string) string {
	return strings.Trim(strings.TrimSpace(s), `"'`)
}

// byName resolves a link target. A link names a note, so only the term's own
// name counts, not its aliases.
func (g *Glossary) byName(name string) *Term {
	for _, t := range g.Terms {
		if strings.EqualFold(t.Name, name) {
			return t
		}
	}
	return nil
}
