"""Build the public site into _site/: one scrolling front page that opens on a screenshot of the
flow, the studio (the standards page from site/, opened on its Flow view), and every note of
the vault as a page with working links, backlinks and search.

Usage: python3 tools/build_pages.py             (needs PyYAML and markdown-it-py)
       python3 tools/build_pages.py --capture   (also retake site/flow.png and site/prompt.txt; needs Chrome and Pillow)

The screenshot and the sample instructions on the front page are taken from the studio by a
browser, so they are kept in site/ and retaken by hand with --capture when the flow changes.
.github/workflows/pages.yml runs the plain build on every push and publishes the result.
"""
import html
import json
import os
import re
import shutil
import subprocess
import sys
from collections import defaultdict

import yaml
from markdown_it import MarkdownIt

import validate
from build_vault import tiers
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
main.wide { max-width: 1120px; padding-top: 0 }
.l-hero { padding: 88px 0 0 } .l-hero h1 { font-size: clamp(38px, 5.4vw, 66px); line-height: 1.04; letter-spacing: -.03em; max-width: 17ch; margin: 0 0 24px }
.l-say { font-size: 21px; line-height: 1.5; max-width: 34em; margin: 0 }
.l-cta { display: flex; flex-wrap: wrap; gap: 12px; margin: 32px 0 0 }
.btn { display: inline-block; padding: 11px 20px; background: var(--ink); color: #fff; border: 1px solid var(--ink); border-radius: 6px; font-weight: 600; text-decoration: none }
.btn.ghost { background: none; color: var(--ink) } .btn:hover { opacity: .85 }
.l-shot { display: block; margin: 64px 0 0; border: 1px solid var(--line); border-radius: 10px; overflow: hidden; box-shadow: 0 30px 70px -40px rgba(0, 0, 0, .35) }
.l-shot img { display: block; width: 100%; height: auto }
.l-cap { font-size: 13.5px; color: var(--muted); margin: 14px 0 0 }
.l { padding: 112px 0 0 } .l .n { font: 12px var(--mono); color: var(--faint); letter-spacing: .04em }
.l h2 { font-size: clamp(28px, 3.6vw, 42px); line-height: 1.1; letter-spacing: -.025em; margin: 10px 0 16px; padding: 0; border: 0; max-width: 22ch; text-wrap: balance }
.l .lead { font-size: 19px; line-height: 1.55; max-width: 36em; margin: 0 }
.l-rows { margin: 36px 0 0; border-top: 1px solid var(--ink) }
.l-row { display: grid; grid-template-columns: minmax(0, 260px) minmax(0, 1fr) auto; gap: 4px 40px; align-items: baseline; padding: 18px 0; border-bottom: 1px solid var(--line); color: var(--text); text-decoration: none }
.l-row b { color: var(--ink); font-size: 17px; font-weight: 600 } .l-row i { font: 12.5px var(--mono); font-style: normal; color: var(--muted); white-space: nowrap }
.l-row.you b::before { content: ""; display: inline-block; width: 9px; height: 9px; border-radius: 50%; background: var(--accent); margin-right: 9px }
a.l-row:hover b { text-decoration: underline; text-underline-offset: 3px }
.l-code { position: relative; margin: 36px 0 0 } .l-code pre { max-height: 440px; overflow: hidden; margin: 0; font-size: 13px; white-space: pre-wrap; -webkit-mask-image: linear-gradient(#000 60%, transparent); mask-image: linear-gradient(#000 60%, transparent) }
.l-more { margin: 18px 0 0; font-size: 15px }
.l-end { padding: 128px 0 24px } .l-end h2 { font-size: clamp(34px, 4.6vw, 56px); max-width: none }
@media (max-width: 720px) { .l-row { grid-template-columns: 1fr } .l-hero { padding-top: 48px } .l { padding-top: 80px } }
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


def page(title, body, base, description="", wide=False):
    nav = [("Overview", "index.html"), ("Studio", "studio.html"), ("Docs", "notes/home.html"), ("GitHub", REPO)]
    links = "".join(f'<a href="{href if href.startswith("http") else base + href}">{name}</a>' for name, href in nav)
    width = ' class="wide"' if wide else ""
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
<main{width}>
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


def rows(items):
    """Rows of a name and what it means, with an optional figure, link and class."""
    out = []
    for item in items:
        name, what, figure, href, cls = (*item, "", "", "")[:5]
        tag, link = ("a", f' href="{href}"') if href else ("div", "")
        out.append(f'<{tag} class="l-row {cls}"{link}><b>{html.escape(name)}</b><span>{html.escape(what)}</span><i>{figure}</i></{tag}>')
    return '<div class="l-rows">' + "".join(out) + "</div>"


def landing(rules, tree):
    """The front page: what this is, one screenshot of the flow, then one idea per screen, top to bottom."""
    flow = yaml.safe_load((ROOT / "standard" / "flow" / "documents.yaml").read_text())
    applied = [r for r in rules if r["status"] == "active" and r["dimension"] != "META"]
    gate = [r for r in applied if r["cadence"] in ("commit", "pr")]
    by_tool = sum(r["check"]["method"] == "tool" for r in gate)
    upto = lambda n: sum(r["maturity_level"] <= n for r in applied)
    prompt = (ROOT / "site" / "prompt.txt").read_text()
    sections = [
        ("Three opinions.", "Most of what goes wrong with agents is a missing rule about who does what. Plumb takes a position on each.",
         rows([("Agents do the work.", "One writes, another reviews, a third keeps the record, a fourth talks to you. No agent checks its own work."),
               ("Scripts check what a script can.", f"{by_tool} of the {len(gate)} rules that gate a merge are decided by a tool, before anyone spends attention on the change."),
               ("You decide at the red boxes.", "A person approves where judgment is owed, and nowhere else. How often that is, you choose.", "", "", "you")])),
        ("Say how much is at stake.", "A weekend prototype and a payments service should not be held to the same bar. Pick a tier, and the rules that apply are settled.",
         rows([(f"{t['code']} {t['name']}", t["sentence"], f"{upto(n)} rules", f"notes/{t['code'].lower()}.html") for n, t in enumerate(tiers())])),
        ("Say how much you watch.", "Autonomy is a setting, not a leap of faith. The more you hand over, the more you have to write down before work starts.",
         rows([(a["name"], a["means"]) for a in flow["autonomy"].values()])),
        ("Every job has one owner.", "Six roles. Each owns one thing, and only one of them speaks to you.",
         rows([(r["name"], r["owns"], "you" if r["kind"] == "person" else "agent") for r in flow["roles"].values()])),
        ("Each agent gets its orders in writing.", "The studio assembles them from the tier, the autonomy level and the rules. No model writes this, so it says the same thing every time.",
         f'<div class="l-code"><pre><code>{html.escape(prompt)}</code></pre></div><p class="l-more"><a href="studio.html">See the full instructions for every agent in the studio</a></p>'),
        ("Every rule is a pass condition.", f"{len(rules)} rules, each written so two reviewers would judge it the same way, and each traced to the book or practice it came from.",
         rows([(d["name"], d["definition"], f"{sum(r['dimension'] == dim for r in rules)}", f"notes/{dim.lower()}.html") for dim, d in tree.items()])),
    ]
    body = "".join(f'<section class="l"><span class="n">{i:02d}</span><h2>{title}</h2><p class="lead">{lead}</p>{content}</section>'
                   for i, (title, lead, content) in enumerate(sections, 1))
    return f"""
<section class="l-hero">
  <h1>An opinionated way to build, test and verify software using agents.</h1>
  <p class="l-say">Give it one line. Plumb lays out the whole life cycle: every document that gets written, every gate it has to pass, and the exact instructions each agent receives.</p>
  <p class="l-cta"><a class="btn" href="studio.html">Open the studio</a><a class="btn ghost" href="notes/home.html">Read the standard</a></p>
  <a class="l-shot" href="studio.html"><img src="flow.png" width="1400" height="900" alt="The studio showing the flow for the request 'Build a markdown editor' at tier T1: the owner gives one line, agents write and review, a script runs 38 checks, and the owner decides at two red gates."></a>
  <p class="l-cap">One request at tier T1, with the owner approving the plan and the merge. Red is where a person decides.</p>
</section>
{body}
<section class="l l-end">
  <h2>Start with one line.</h2>
  <p class="l-cta"><a class="btn" href="studio.html">Open the studio</a><a class="btn ghost" href="notes/home.html">Read the standard</a><a class="btn ghost" href="{REPO}">Source on GitHub</a></p>
  <p class="l-cap">Plumb {(ROOT / 'standard' / 'VERSION').read_text().strip()}, a draft: tiers, rules and the flow can still change.</p>
</section>
"""


def studio():
    """The standards page built by build_site.py, under the site's name: it opens on its Flow view and loses the
    comment button, which needs the local server. Its design is its own."""
    strip = ('<style>.plumb { display: flex; flex-wrap: wrap; align-items: center; gap: 4px 22px; height: 41px; padding: 0 32px; border-bottom: 1px solid #e8e8eb; font-size: 13.5px; --accent: #d4351c } '
             '.plumb a { color: #77777d; text-decoration: none } .plumb a:hover { color: #0c0c0d } .plumb .name { display: inline-flex; align-items: center; gap: 7px; color: #0c0c0d; '
             'font-weight: 650; font-size: 15px; margin-right: auto } .plumb svg { height: 22px; width: auto } #cmt { display: none }</style>'
             "<script>if (!location.hash) history.replaceState(null, '', '#flow')</script>"
             f'<div class="plumb"><a class="name" href="index.html">{MARK}Plumb</a><a href="index.html">Overview</a><a href="notes/home.html">Docs</a><a href="{REPO}">GitHub</a></div>')
    text = (ROOT / "site" / "index.html").read_text()
    for old, new in (("<title>Engineering standards", "<title>Plumb studio"), ('<span class="brand">Engineering standards', '<span class="brand">Studio'), ("</style>", "</style>" + strip)):
        if old not in text:
            raise SystemExit(f"site/index.html no longer contains {old!r}; build_pages.py needs to follow build_site.py")
        text = text.replace(old, new, 1)
    return text


def capture():
    """Retake the front page's screenshot and sample instructions from the studio just built."""
    from PIL import Image
    chrome = os.environ.get("CHROME") or next((c for c in ("/Applications/Google Chrome.app/Contents/MacOS/Google Chrome", shutil.which("google-chrome"), shutil.which("chromium")) if c and os.path.exists(c)), None)
    if not chrome:
        raise SystemExit("--capture needs Chrome; set CHROME to its path")
    url, shot = (OUT / "studio.html").as_uri() + "#flow", OUT / "capture.png"
    base = [chrome, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--virtual-time-budget=5000"]
    subprocess.run([*base, "--force-device-scale-factor=2", "--window-size=1400,2400", f"--screenshot={shot}", url], check=True, capture_output=True)
    dom = subprocess.run([*base, "--window-size=1400,2400", "--dump-dom", url], check=True, capture_output=True, text=True).stdout
    image = Image.open(shot).convert("RGB").crop((0, 2 * 42, 2800, 2 * (42 + 900)))        # below the site's own line, down to the main branch
    image.quantize(64, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE).save(ROOT / "site" / "flow.png", optimize=True)
    shot.unlink()
    (ROOT / "site" / "prompt.txt").write_text(html.unescape(re.search(r'<pre id="prompt">(.*?)</pre>', dom, re.S)[1]).strip() + "\n")
    print("retook site/flow.png and site/prompt.txt")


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
    (OUT / "studio.html").write_text(studio())
    if "--capture" in sys.argv:
        capture()
    shutil.copyfile(ROOT / "site" / "flow.png", OUT / "flow.png")
    (OUT / "index.html").write_text(page("Plumb: an opinionated way to build, test and verify software using agents", landing(rules, tree), "", wide=True))
    (OUT / ".nojekyll").write_text("")
    print(f"wrote {OUT.relative_to(ROOT)}/: the front page, the studio and {len(notes)} note pages")


if __name__ == "__main__":
    main()
