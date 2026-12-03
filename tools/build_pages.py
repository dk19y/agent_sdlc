"""Build the public site into _site/. The front page is the standards page from site/, opened on
its Flow view under a short statement of what this is. Behind it sits every note of the vault as
a page with working links, backlinks and search.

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
    nav = [("Flow", "index.html"), ("Rules", "index.html#rules"), ("Docs", "notes/home.html"), ("GitHub", REPO)]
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


FRONT_CSS = """
.ph { max-width: 1440px; margin: 0 auto; padding: 0 32px 8px }
.ph a { color: var(--muted); text-decoration: none } .ph a:hover { color: var(--ink) }
.ph-top { display: flex; flex-wrap: wrap; align-items: center; gap: 8px 26px; padding: 14px 0; font-size: 14px }
.ph-top .name { display: inline-flex; align-items: center; gap: 8px; color: var(--ink); font-weight: 650; font-size: 17px; margin-right: auto }
.ph-top svg { height: 26px; width: auto; color: var(--ink) }
.ph h1 { font-size: clamp(32px, 3.9vw, 52px); line-height: 1.06; letter-spacing: -.028em; color: var(--ink); font-weight: 650; max-width: 22ch; margin: 30px 0 16px; text-wrap: balance }
.ph .say { font-size: 19px; line-height: 1.5; color: var(--text); max-width: 34em; margin: 0 }
.ph-how { display: grid; grid-template-columns: repeat(auto-fit, minmax(240px, 1fr)); gap: 0 40px; margin: 34px 0 0 }
.ph-how div { border-top: 1px solid var(--ink); padding: 12px 0 14px } .ph-how div.you { border-top-color: var(--accent) }
.ph-how b { display: block; color: var(--ink); font-size: 16px; margin-bottom: 2px } .ph-how span { color: var(--text) }
.ph .try { margin: 14px 0 16px; max-width: none; color: var(--muted); font-size: 14px } .ph .try b { color: var(--ink); font-weight: 600 }
.pf { max-width: 1440px; margin: 0 auto; padding: 0 32px 72px 248px }
.pf h2 { margin: 0 0 4px; padding-top: 28px; border-top: 1px solid var(--line) } .pf > p { color: var(--muted) }
.pf-links { display: grid; grid-template-columns: repeat(auto-fit, minmax(180px, 1fr)); gap: 12px; margin: 18px 0 28px }
.pf-links a { display: block; border: 1px solid var(--line); padding: 14px 16px; text-decoration: none; color: var(--muted); font-size: 14px } .pf-links a:hover { border-color: var(--ink) }
.pf-links b { display: block; color: var(--ink); font-size: 15px }
@media (max-width: 900px) { .pf { padding-left: 32px } }
#cmt { display: none }
"""


def front(rules, tree, notes):
    """What goes above and below the standards page: what this is, how to read the flow, where to go next."""
    gate = [r for r in rules if r["status"] == "active" and r["dimension"] != "META" and r["cadence"] in ("commit", "pr")]
    by_tool = sum(r["check"]["method"] == "tool" for r in gate)
    count = lambda kind: sum(n["kind"] == kind for n in notes.values())
    version = (ROOT / "standard" / "VERSION").read_text().strip()
    above = f"""<style>{FRONT_CSS}</style>
<script>if (!location.hash) history.replaceState(null, '', '#flow')</script>
<div class="ph">
  <div class="ph-top"><a class="name" href="index.html">{MARK}Plumb</a><a href="#flow">Flow</a><a href="#rules">Rules</a><a href="notes/home.html">Docs</a><a href="{REPO}">GitHub</a></div>
  <h1>An opinionated way to build, test and verify software using agents.</h1>
  <p class="say">Give it one line. Plumb lays out the whole life cycle: every document that gets written, every gate it has to pass, and the exact instructions each agent receives.</p>
  <div class="ph-how">
    <div><b>Agents do the work.</b><span>One writes, another reviews, a third keeps the record. No agent checks its own work.</span></div>
    <div><b>Scripts check what a script can.</b><span>{by_tool} of the {len(gate)} rules that gate a merge are decided by a tool, before anyone spends attention on the change.</span></div>
    <div class="you"><b>You decide at the red boxes.</b><span>How many there are is up to you: approve every plan, or hear only when something fails.</span></div>
  </div>
  <p class="try"><b>Try it.</b> Change the request, the tier or the autonomy level, and the flow below redraws.</p>
</div>"""
    links = [("Start with a question", f"{count('Reading')} short chapters, each a decision a reviewer faces.", "notes/home.html"),
             ("Read the rules", f"{len(rules)} rules in {len(tree)} pillars, each a pass condition.", "notes/rules.html"),
             ("Find your tier", "Four questions place an app from prototype to critical.", "notes/maturity-matrix.html"),
             ("See how a rule is made", "The constitution, the record format and intake.", "notes/constitution.html"),
             ("Lint a spec", "Requirements a test can be written against, checked by a tool.", f"{REPO}/tree/{BRANCH}/tools/spec-lint")]
    below = f"""<div class="pf">
  <h2>Behind the flow</h2>
  <p>Everything above is assembled from written rules. They are all here to read.</p>
  <div class="pf-links">{"".join(f'<a href="{href}"><b>{name}</b>{what}</a>' for name, what, href in links)}</div>
  <p>Plumb {version}, a draft. Source on <a href="{REPO}">GitHub</a>.</p>
</div>"""
    return above, below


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
    shutil.copyfile(DOCS / "brand" / "plumb-mark.svg", OUT / "plumb-mark.svg")
    # The standards page built by build_site.py keeps its own design and leads the site. It opens on its Flow view,
    # takes the site's name, and loses the comment button, which needs the local server.
    above, below = front(rules, tree, notes)
    text = (ROOT / "site" / "index.html").read_text()
    for old, new in (("<title>Engineering standards", "<title>Plumb: an opinionated way to build, test and verify software using agents"),
                     ('<span class="brand">Engineering standards', '<span class="brand">Plumb'), ("</style>", "</style>" + above), ("</html>", below + "</html>")):
        if text.count(old) < 1:
            raise SystemExit(f"site/index.html no longer contains {old!r}; build_pages.py needs to follow build_site.py")
        text = text.replace(old, new, 1)
    (OUT / "index.html").write_text(text)
    (OUT / ".nojekyll").write_text("")
    print(f"wrote {OUT.relative_to(ROOT)}/: the flow in front and {len(notes)} note pages behind it")


if __name__ == "__main__":
    main()
