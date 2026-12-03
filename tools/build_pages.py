"""Build the public site into _site/. The standards page from site/ is the front page. Behind it
sit every note of the vault as a page with working links, backlinks and search, the rule browser,
and an About page.

Usage: python3 tools/build_pages.py   (needs PyYAML and markdown-it-py)

Nothing here is a source: the pages are the notes under docs/, rendered. A [[link]] becomes
a link to that note's page; a link to a file that is not a note goes to the repository.
.github/workflows/pages.yml runs this on every push and publishes the result.
"""
import html
import json
import os
import re
import shutil
from collections import defaultdict

import yaml
from markdown_it import MarkdownIt

import validate
from notes import DOCS, LINK

ROOT = validate.ROOT
OUT = ROOT / "_site"
REPO = "https://github.com/" + os.environ.get("GITHUB_REPOSITORY", "dk19y/agent_sdlc")
BRANCH = os.environ.get("GITHUB_REF_NAME", "draft")
# Folder under docs/ -> what a note there is, and the note one step up from it.
KINDS = {"rules": ("Rule", "rules"), "areas": ("Area", "rules"), "pillars": ("Pillar", "rules"), "tiers": ("Tier", "maturity-matrix"),
         "flow/documents": ("Document", "flow"), "flow/roles": ("Role", "flow"), "flow/autonomy": ("Autonomy level", "flow"),
         "flow/tags": ("Tag", "flow"), "flow": ("Flow", "home"), "reading": ("Reading", "home"), "disciplines": ("Discipline", "home"),
         "governance": ("Governance", "home"), "foundations": ("Foundations", "home"), "agents": ("Agent role", "home"),
         "decisions": ("Decision", "home"), "": ("Start", "home")}

CSS = """
:root { --ink: #0c0c0d; --text: #2b2b30; --muted: #77777d; --faint: #a9a9ae; --line: #e8e8eb; --wash: #f6f6f7; --paper: #fff; --accent: #d4351c; color-scheme: light;
  --sans: -apple-system, BlinkMacSystemFont, "Inter", "Helvetica Neue", Arial, sans-serif; --mono: "SF Mono", ui-monospace, Menlo, Consolas, monospace }
* { box-sizing: border-box }
body { margin: 0; background: var(--paper); color: var(--text); font: 16px/1.65 var(--sans); -webkit-font-smoothing: antialiased }
a { color: var(--ink); text-decoration: underline; text-decoration-color: var(--faint); text-underline-offset: 3px }
a:hover { text-decoration-color: var(--ink) }
:focus-visible { outline: 2px solid var(--ink); outline-offset: 2px }
.top { position: sticky; top: 0; z-index: 5; background: var(--paper); border-bottom: 1px solid var(--line) }
.bar { display: flex; flex-wrap: wrap; align-items: center; gap: 8px 24px; max-width: 1080px; margin: 0 auto; padding: 12px 24px }
.brand { display: inline-flex; align-items: center; gap: 8px; color: var(--ink); font-weight: 650; font-size: 17px; letter-spacing: -.01em; text-decoration: none }
.brand svg { height: 26px; width: auto }
.nav { display: flex; flex-wrap: wrap; gap: 4px 18px; font-size: 14px }
.nav a { color: var(--muted); text-decoration: none } .nav a:hover { color: var(--ink) }
.find { position: relative; margin-left: auto; flex: 0 1 240px }
.find input { width: 100%; font: 14px var(--sans); color: var(--ink); background: var(--wash); border: 1px solid var(--line); border-radius: 6px; padding: 6px 10px }
.find ul { position: absolute; right: 0; top: calc(100% + 6px); width: min(440px, 92vw); margin: 0; padding: 4px 0; list-style: none; background: var(--paper); border: 1px solid var(--ink); max-height: 70vh; overflow: auto }
.find li a { display: block; padding: 7px 12px; text-decoration: none; font-size: 14px; line-height: 1.35 } .find li a:hover, .find li.on a { background: var(--wash) }
.find small { display: block; color: var(--muted); font-size: 12px }
main { max-width: 800px; margin: 0 auto; padding: 28px 24px 96px; overflow-wrap: break-word }
.crumb { font-size: 12px; letter-spacing: .08em; text-transform: uppercase; color: var(--muted); margin-bottom: 6px } .crumb a { color: var(--muted); text-decoration: none }
h1 { color: var(--ink); font-size: 34px; line-height: 1.15; letter-spacing: -.02em; margin: 0 0 20px; text-wrap: balance }
h2 { color: var(--ink); font-size: 21px; letter-spacing: -.01em; margin: 44px 0 10px; padding-top: 18px; border-top: 1px solid var(--line) }
h3 { color: var(--ink); font-size: 17px; margin: 28px 0 6px }
code { font: .86em var(--mono); background: var(--wash); padding: 1px 5px; border-radius: 4px }
pre { background: var(--wash); border: 1px solid var(--line); padding: 14px 16px; overflow-x: auto; line-height: 1.5 } pre code { background: none; padding: 0; font-size: 13px }
blockquote { margin: 18px 0; padding: 2px 0 2px 18px; border-left: 2px solid var(--ink); color: var(--ink); font-size: 18px; line-height: 1.5 }
.scroll { overflow-x: auto; margin: 16px 0 }
table { border-collapse: collapse; width: 100%; font-size: 14.5px; line-height: 1.5 }
th { text-align: left; font-size: 11.5px; letter-spacing: .08em; text-transform: uppercase; color: var(--muted); font-weight: 500 }
th, td { padding: 8px 14px 8px 0; border-bottom: 1px solid var(--line); vertical-align: top } thead tr:not(:has(th:not(:empty))) { display: none }
hr { border: 0; border-top: 1px solid var(--line); margin: 40px 0 12px } hr + h2 { border-top: 0; margin-top: 0; padding-top: 6px } .gen { color: var(--muted); font-size: 13px }
.back { margin-top: 56px; padding-top: 16px; border-top: 1px solid var(--line); font-size: 14px } .back h2 { all: unset; display: block; font-size: 11.5px; letter-spacing: .08em; text-transform: uppercase; color: var(--muted); margin-bottom: 8px }
.back a { display: inline-block; margin: 0 14px 4px 0 }
.hero { padding: 56px 0 8px } .hero h1 { font-size: clamp(40px, 7vw, 64px); margin: 18px 0 10px } .hero .tag { font-size: 22px; color: var(--ink); margin: 0 0 14px } .hero p { max-width: 62ch }
.hero svg { height: 84px; width: auto }
.three { display: grid; grid-template-columns: repeat(auto-fit, minmax(220px, 1fr)); gap: 0 32px; margin: 36px 0 8px } .three div { border-top: 1px solid var(--ink); padding: 12px 0 }
.three b { display: block; color: var(--ink) } .three span { font-size: 14.5px }
.stages { display: grid; grid-template-columns: repeat(auto-fit, minmax(90px, 1fr)); gap: 8px; margin: 18px 0; padding: 0; list-style: none; counter-reset: s }
.stages li { counter-increment: s; border: 1px solid var(--line); padding: 10px 12px; font-size: 13px; line-height: 1.4; color: var(--muted) }
.stages li::before { content: counter(s); font: 11.5px var(--mono); color: var(--faint); display: block } .stages b { display: block; color: var(--ink); font-size: 15px }
.stages li.gate { border-top: 2px solid var(--accent); padding-top: 9px } .note { font-size: 13.5px; color: var(--muted) } .note i { font-style: normal; color: var(--accent) }
.cards { display: grid; grid-template-columns: repeat(auto-fit, minmax(230px, 1fr)); gap: 12px; margin: 16px 0 }
.cards a { display: block; border: 1px solid var(--line); padding: 14px 16px; text-decoration: none } .cards a:hover { border-color: var(--ink) }
.cards b { display: block; color: var(--ink) } .cards span { font-size: 14px; color: var(--muted) }
.nums { display: flex; flex-wrap: wrap; gap: 8px 36px; margin: 20px 0 } .nums b { display: block; font: 28px var(--mono); color: var(--ink); font-variant-numeric: tabular-nums } .nums span { font-size: 13px; color: var(--muted) }
"""

MARK = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="8 2 24 60" aria-hidden="true"><circle cx="20" cy="8" r="4" fill="var(--accent)"/>'
        '<path d="M20 12v21" stroke="currentColor" stroke-width="1.5"/><path d="M18 33h4v3.5h2.5L27 44l-7 17-7-17 2.5-7.5H18z" fill="currentColor"/></svg>')

SEARCH = """
const box = document.getElementById('q'), list = document.getElementById('hits'); let notes, on = -1;
const show = items => { list.hidden = !items.length; on = -1; list.innerHTML = items.map(n => `<li><a href="${BASE}notes/${n.n}.html">${n.t}<small>${n.k}${n.a ? ' · ' + n.a : ''}</small></a></li>`).join('') };
box.addEventListener('input', async () => {
  notes = notes || await (await fetch(BASE + 'search.json')).json();
  const words = box.value.toLowerCase().split(/\\s+/).filter(Boolean);
  show(words.length ? notes.filter(n => words.every(w => n.s.includes(w))).slice(0, 14) : []);
});
box.addEventListener('keydown', e => {
  const rows = [...list.children]; if (!rows.length) return;
  if (e.key === 'ArrowDown' || e.key === 'ArrowUp') { e.preventDefault(); on = (on + (e.key === 'ArrowDown' ? 1 : -1) + rows.length) % rows.length; rows.forEach((r, i) => r.classList.toggle('on', i === on)) }
  if (e.key === 'Enter') (rows[Math.max(on, 0)].firstChild).click();
  if (e.key === 'Escape') show([]);
});
document.addEventListener('keydown', e => { if (e.key === '/' && document.activeElement !== box) { e.preventDefault(); box.focus() } });
document.addEventListener('click', e => { if (!e.target.closest('.find')) show([]) });
"""


def page(title, body, base, description=""):
    nav = [("Standards", "index.html"), ("Read", "notes/home.html"), ("Flow", "notes/flow.html"), ("Rules", "notes/rules.html"),
           ("Tiers", "notes/maturity-matrix.html"), ("Rule browser", "rule-browser.html"), ("About", "about.html"), ("GitHub", REPO)]
    links = "".join(f'<a href="{href if href.startswith("http") else base + href}">{name}</a>' for name, href in nav)
    return f"""<!doctype html>
<html lang="en">
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)}</title>
<meta name="description" content="{html.escape(description or 'Plumb: an opinionated way to build, test and verify software (SDLC) using agents.')}">
<link rel="icon" href="{base}plumb-mark.svg">
<link rel="stylesheet" href="{base}plumb.css">
<header class="top"><div class="bar">
  <a class="brand" href="{base}index.html">{MARK}Plumb</a>
  <nav class="nav">{links}</nav>
  <div class="find"><input id="q" type="search" placeholder="Search rules and notes   /" aria-label="Search" autocomplete="off"><ul id="hits" hidden></ul></div>
</div></header>
<main>
{body}
</main>
<script>const BASE = {json.dumps(base)};{SEARCH}</script>
</html>
"""


def load():
    """Every note under docs/: its properties, its Markdown, its title and what kind of note it is."""
    notes = {}
    for path in sorted(DOCS.rglob("*.md")):
        text = path.read_text()
        props = {}
        if text.startswith("---\n"):
            head, text = text[4:].split("\n---\n", 1)
            props = yaml.safe_load(head) or {}
        folder = path.parent.relative_to(DOCS).as_posix().replace(".", "")
        kind = KINDS.get(folder) or KINDS[folder.split("/")[0]]
        title = re.search(r"^# (.+)$", text, re.M)
        notes[path.stem] = {"path": path, "props": props, "text": text, "title": title[1].strip() if title else path.stem, "kind": kind[0], "up": kind[1]}
    return notes


def to_markdown(text, note, notes, links):
    """Turn each [[link]] into a Markdown link to that note's page, and point other relative links at the repository."""
    def wiki(m):
        target, heading, words = m[1].strip(), m[2] or "", m[3]
        if target not in notes:
            return words or target
        links.add(target)
        return f"[{words or notes[target]['title']}]({target}.html{heading.replace(' ', '-').lower()})"

    def other(m):
        href = m[2]
        if re.match(r"[a-z]+:|#", href):
            return m[0]
        target = os.path.normpath(os.path.join(note["path"].parent, href))
        inside = os.path.relpath(target, ROOT)
        return m[0] if inside.startswith("..") else f"[{m[1]}]({REPO}/blob/{BRANCH}/{inside})"

    out, fenced = [], False
    for line in text.split("\n"):
        if line.lstrip().startswith("```"):
            fenced = not fenced
        elif not fenced:
            parts = re.split(r"(`[^`\n]*`)", line)      # leave code spans as they are written
            line = "".join(p if p.startswith("`") else re.sub(r"\[([^\]\[]+)\]\(([^)\s]+)\)", other, LINK.sub(wiki, p)) for p in parts)
        out.append(line)
    return "\n".join(out)


def landing(notes, rules, tree):
    count = lambda kind: sum(n["kind"] == kind for n in notes.values())
    active = sum(r["status"] == "active" for r in rules)
    stages = [("Ask", "request", 0), ("Define", "spec, PRD", 1), ("Design", "mocks, design doc, ADR", 1), ("Build", "code, tests", 0),
              ("Review", "PR, check record", 0), ("Release", "changelog", 1), ("Operate", "runbook, postmortem", 1)]
    cards = [("Start with a question", "20 chapters, each a decision a reviewer faces.", "notes/home.html"),
             ("See what a change must produce", "Every document, who writes it, who checks it.", "notes/flow.html"),
             ("Find your app's tier", "Four questions place an app from T0 to T3.", "notes/maturity-matrix.html"),
             ("Read every rule", "All the rules on one page, by pillar and area.", "notes/rules.html"),
             ("Filter rules in a browser", "By tier, pillar, how it is checked and more.", "rule-browser.html"),
             ("Compose a standard", "Pick a tier, tags and autonomy level; see the flow.", "index.html"),
             ("How a rule is written", "The constitution, the record format, intake.", "notes/constitution.html"),
             ("Lint a spec", "spec-lint: EARS requirements, glossary as types.", REPO + "/tree/" + BRANCH + "/tools/spec-lint")]
    return f"""
<section class="hero">
  {MARK}
  <h1>Plumb</h1>
  <p class="tag">An opinionated way to build, test and verify software (SDLC) using agents.</p>
  <p>A written standard you can check, for software built by one owner directing AI agents: what has to be written, what good looks like,
  and who checks it. A plumb line shows whether a wall is true without anyone's opinion; the rules here are written to do the same for a change.</p>
</section>
<div class="three">
  <div><b>What has to be written?</b><span>The documents a change produces, from a one-line request to a postmortem, and who writes and checks each.</span></div>
  <div><b>What does good look like?</b><span>{len(rules)} rules, each a pass condition two reviewers would judge the same way, sorted into four tiers.</span></div>
  <div><b>Who checks it?</b><span>A tool where a tool can decide, an agent where judgment is needed, a person only where nothing else works.</span></div>
</div>
<h2>How a change moves</h2>
<ol class="stages">{"".join(f'<li class="{"gate" if gate else ""}"><b>{name}</b>{what}</li>' for name, what, gate in stages)}</ol>
<p class="note">Each stage produces a document, and each document is held to rules before the next stage starts. <i>Red</i> marks the stages whose documents the owner checks in person; the rest are checked by an agent.
What goes wrong in production comes back as a proposed rule.</p>
<h2>What is in it</h2>
<div class="nums">
  <div><b>{len(rules)}</b><span>rules, {active} active</span></div><div><b>{len(tree)}</b><span>pillars</span></div><div><b>{count('Area')}</b><span>areas</span></div>
  <div><b>4</b><span>tiers</span></div><div><b>{count('Document')}</b><span>flow documents</span></div><div><b>{count('Reading')}</b><span>reading chapters</span></div>
</div>
<h2>Where to start</h2>
<div class="cards">{"".join(f'<a href="{href}"><b>{name}</b><span>{what}</span></a>' for name, what, href in cards)}</div>
<p class="note">Version {(ROOT / 'standard' / 'VERSION').read_text().strip()}. A draft: tiers, rules and the flow can still change in any release.
The source is on <a href="{REPO}">GitHub</a>.</p>
"""


def main():
    tree, rules = validate.load()
    notes = load()
    md = MarkdownIt("commonmark").enable("table")
    shutil.rmtree(OUT, ignore_errors=True)
    (OUT / "notes").mkdir(parents=True)
    rendered, back = {}, defaultdict(set)
    for name, note in notes.items():
        links = set()
        body = md.render(to_markdown(note["text"], note, notes, links))
        body = body.replace("<hr />\n<p>Generated by", '<hr />\n<p class="gen">Generated by')
        rendered[name] = re.sub(r"<table>(.*?)</table>", r'<div class="scroll"><table>\1</table></div>', body, flags=re.S)
        for target in links - {name}:
            back[target].add(name)
    for name, note in notes.items():
        up = notes[note["up"]]
        crumb = f'<p class="crumb"><a href="{note["up"]}.html">{html.escape(up["title"] if note["up"] != "home" else "Start")}</a> · {note["kind"]}</p>'
        cited = sorted(back[name], key=lambda n: (notes[n]["kind"] == "Rule", notes[n]["title"]))
        tail = ""
        if cited and note["kind"] not in ("Tier", "Pillar"):      # a tier or pillar is linked from nearly every rule
            tail = '<aside class="back"><h2>Linked from</h2>' + "".join(f'<a href="{n}.html">{html.escape(notes[n]["title"])}</a>' for n in cited[:60]) + "</aside>"
        (OUT / "notes" / f"{name}.html").write_text(page(f'{note["title"]} · Plumb', crumb + rendered[name] + tail, "../", note["title"]))

    index = []
    for name, note in notes.items():
        aliases = [a for a in note["props"].get("aliases") or [] if a != note["title"]]
        quote = re.search(r"^> (.+)$", note["text"], re.M)
        index.append({"n": name, "t": note["title"], "k": note["kind"], "a": aliases[0] if aliases else "",
                      "s": " ".join([note["title"], name, *aliases, quote[1] if quote else ""]).lower()})
    (OUT / "search.json").write_text(json.dumps(index, ensure_ascii=False, separators=(",", ":")))
    (OUT / "plumb.css").write_text(CSS.strip() + "\n")
    (OUT / "about.html").write_text(page("About Plumb", landing(notes, rules, tree), ""))
    shutil.copyfile(DOCS / "brand" / "plumb-mark.svg", OUT / "plumb-mark.svg")
    # The two pages built by build_site.py and build_browser.py keep their own design. The standards page leads the
    # site. Each gets one line above it that names the site and leads to the rest, and loses the comment button,
    # which needs the local server.
    links = [("Read the standard", "notes/home.html"), ("Rule browser", "rule-browser.html"), ("About", "about.html"), ("GitHub", REPO)]
    strip = ('<style>.plumb { display: flex; flex-wrap: wrap; align-items: center; gap: 4px 20px; padding: 9px 32px; border-bottom: 1px solid #e8e8eb; font: 13.5px -apple-system, '
             'BlinkMacSystemFont, "Inter", sans-serif; color: #77777d; --accent: #d4351c } .plumb a { color: #77777d; text-decoration: none } .plumb a:hover { color: #0c0c0d } '
             '.plumb .name { display: inline-flex; align-items: center; gap: 7px; color: #0c0c0d; font-weight: 650; font-size: 15px } .plumb svg { height: 22px } '
             '.plumb nav { display: flex; flex-wrap: wrap; gap: 4px 18px; margin-left: auto } #cmt { display: none }</style>'
             f'<div class="plumb"><a class="name" href="index.html">{MARK}Plumb</a><span class="line">An opinionated way to build, test and verify software (SDLC) using agents.</span>'
             '<nav>' + "".join(f'<a href="{href}">{name}</a>' for name, href in links) + '</nav></div>')
    for source, name in ((ROOT / "site" / "index.html", "index.html"), (ROOT / "site" / "engineering" / "index.html", "rule-browser.html")):
        text = source.read_text().replace("<title>Engineering standards", "<title>Plumb: engineering standards", 1)
        (OUT / name).write_text(text.replace("</style>", "</style>" + strip, 1))
    (OUT / ".nojekyll").write_text("")
    print(f"wrote {OUT.relative_to(ROOT)}/: the standards page in front, {len(notes)} note pages, the rule browser and an About page")


if __name__ == "__main__":
    main()
