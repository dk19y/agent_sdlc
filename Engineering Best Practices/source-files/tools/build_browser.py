"""Build rules-browser.html from DIMENSIONS.yaml and rules/*.yaml.

Usage: python3 tools/build_browser.py   (run from the repository root)
"""
import json
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent

TEMPLATE = r"""<title>SDE Rule Browser</title>
<meta name="claude:viewport-fit-sides" content="cover">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;500&family=IBM+Plex+Sans:wght@400;500;600&display=swap">
<style>
/* Layout: a reference tool. Dimension tree on the left, filters on top, rules as expandable rows grouped by sub-dimension. */
:root {
  --bg: #f4f7f7; --surface: #ffffff; --ink: #17222a; --muted: #586973; --line: #d6dfe2; --accent: #0a6c6c; --accent-soft: #dcefee;
  --sev-critical: #b3261e; --sev-high: #a85200; --sev-medium: #6d5f00; --sev-low: #586973;
  --sans: "IBM Plex Sans", system-ui, -apple-system, "Segoe UI", sans-serif;
  --mono: "IBM Plex Mono", ui-monospace, SFMono-Regular, Menlo, monospace;
}
@media (prefers-color-scheme: dark) { :root:not([data-theme="light"]) {
  --bg: #0f1518; --surface: #161e22; --ink: #e3eaed; --muted: #93a4ae; --line: #2a363d; --accent: #56c7c0; --accent-soft: #16312f;
  --sev-critical: #ff8a80; --sev-high: #ffb066; --sev-medium: #e2cf5c; --sev-low: #93a4ae; color-scheme: dark } }
:root[data-theme="dark"] {
  --bg: #0f1518; --surface: #161e22; --ink: #e3eaed; --muted: #93a4ae; --line: #2a363d; --accent: #56c7c0; --accent-soft: #16312f;
  --sev-critical: #ff8a80; --sev-high: #ffb066; --sev-medium: #e2cf5c; --sev-low: #93a4ae; color-scheme: dark }

* { box-sizing: border-box }
body { background: var(--bg); color: var(--ink); font: 14px/1.5 var(--sans);
  padding-left: max(16px, env(safe-area-inset-left, 0px)); padding-right: max(16px, env(safe-area-inset-right, 0px)); padding-block: 24px 48px }
.wrap { max-width: 1240px; margin: 0 auto; display: flex; flex-direction: column; gap: 20px }
h1 { font-size: 22px; font-weight: 600; margin: 0; letter-spacing: -0.01em }
.sub { color: var(--muted); margin: 2px 0 0 }
code { font-family: var(--mono); font-size: 0.92em; background: var(--accent-soft); padding: 0 4px; border-radius: 3px }
button, select, input { font: inherit; color: inherit }
:focus-visible { outline: 2px solid var(--accent); outline-offset: 2px }

.filters { display: flex; flex-direction: column; gap: 10px; background: var(--surface); border: 1px solid var(--line); border-radius: 6px; padding: 14px }
.filters input[type="search"] { width: 100%; padding: 8px 10px; border: 1px solid var(--line); border-radius: 4px; background: var(--bg) }
.row { display: flex; flex-wrap: wrap; gap: 6px 8px; align-items: center }
.label { font-size: 11px; text-transform: uppercase; letter-spacing: 0.07em; color: var(--muted); min-width: 64px }
.chip { border: 1px solid var(--line); background: transparent; border-radius: 999px; padding: 3px 11px; cursor: pointer }
.chip:hover { border-color: var(--accent) }
.chip[aria-pressed="true"] { background: var(--accent); border-color: var(--accent); color: var(--surface) }
.filters select { padding: 4px 8px; border: 1px solid var(--line); border-radius: 4px; background: var(--bg); max-width: 100% }
.link { border: 0; background: none; color: var(--accent); cursor: pointer; padding: 0; text-decoration: underline }

.app { display: grid; grid-template-columns: 270px minmax(0, 1fr); gap: 24px; align-items: start }
.tree { position: sticky; top: calc(env(safe-area-inset-top, 0px) + 12px); max-height: calc(100vh - 24px); overflow-y: auto; padding-right: 4px }
.tree summary.treehead { font-size: 11px; text-transform: uppercase; letter-spacing: 0.07em; color: var(--muted); cursor: pointer; padding: 4px 0 }
.tree ul { list-style: none; margin: 0; padding: 0 }
.tree .subs { margin: 0 0 6px 10px; border-left: 1px solid var(--line); padding-left: 6px }
.node { display: flex; justify-content: space-between; gap: 8px; width: 100%; text-align: left; border: 0; background: none; padding: 3px 8px; border-radius: 4px; cursor: pointer }
.node:hover { background: var(--accent-soft) }
.node[aria-current="true"] { background: var(--accent-soft); color: var(--accent); font-weight: 600 }
.node.dim { font-weight: 600 }
.node .n { color: var(--muted); font-variant-numeric: tabular-nums; font-weight: 400 }
.node.zero { color: var(--muted) }

.main { min-width: 0; display: flex; flex-direction: column; gap: 18px }
.summary { display: flex; flex-wrap: wrap; gap: 4px 14px; align-items: baseline; color: var(--muted) }
.summary strong { color: var(--ink); font-size: 16px; font-weight: 600 }
.group { display: flex; flex-direction: column; gap: 6px }
.group h2 { font: 500 13px var(--mono); margin: 0; color: var(--accent) }
.group h2 span { font-family: var(--sans); color: var(--ink); font-weight: 600; margin-left: 8px }
.group p.def { margin: 0 0 2px; color: var(--muted); max-width: 70ch }
.rules { border: 1px solid var(--line); border-radius: 6px; background: var(--surface); overflow: hidden }
.rule + .rule { border-top: 1px solid var(--line) }
.rule > summary { display: grid; grid-template-columns: minmax(0, 1fr) auto auto; gap: 4px 12px; align-items: center; padding: 9px 12px; cursor: pointer; list-style: none }
.rule > summary::-webkit-details-marker { display: none }
.rule > summary:hover, .rule[open] > summary { background: var(--accent-soft) }
.rid { font: 400 11.5px var(--mono); color: var(--muted); overflow-wrap: anywhere }
.rtitle { font-weight: 500; overflow-wrap: anywhere }
.tier { display: inline-flex; align-items: center; gap: 5px; font: 500 12px var(--mono); white-space: nowrap }
.bars { display: inline-flex; gap: 2px }
.bars i { width: 4px; height: 12px; border-radius: 1px; background: var(--line) }
.bars i.on { background: var(--accent) }
.sev { font-size: 12px; white-space: nowrap; min-width: 62px; display: inline-flex; align-items: center; gap: 5px }
.sev::before { content: ""; width: 8px; height: 8px; border-radius: 50%; background: currentColor }
.sev.critical { color: var(--sev-critical); font-weight: 600 } .sev.high { color: var(--sev-high) }
.sev.medium { color: var(--sev-medium) } .sev.low { color: var(--sev-low) }
.body { padding: 4px 12px 14px; display: grid; grid-template-columns: 120px minmax(0, 1fr); gap: 8px 16px; border-top: 1px dashed var(--line) }
.body dt { font-size: 11px; text-transform: uppercase; letter-spacing: 0.07em; color: var(--muted); padding-top: 2px }
.body dd { margin: 0; max-width: 72ch; overflow-wrap: anywhere }
.tag { display: inline-block; font: 400 12px var(--mono); border: 1px solid var(--line); border-radius: 3px; padding: 0 6px; margin: 0 4px 2px 0 }
.gap { color: var(--sev-high); border-color: currentColor }
.empty { padding: 32px; text-align: center; color: var(--muted); border: 1px dashed var(--line); border-radius: 6px }

@media (max-width: 860px) {
  .app { grid-template-columns: minmax(0, 1fr) }
  .tree { position: static; max-height: none; background: var(--surface); border: 1px solid var(--line); border-radius: 6px; padding: 8px 12px }
  .body { grid-template-columns: minmax(0, 1fr); gap: 2px } .body dd { margin-bottom: 8px }
  .sev { min-width: 0 } .sev span { display: none }
}
</style>

<div class="wrap">
  <header>
    <h1>SDE Rule Browser</h1>
    <p class="sub" id="totals"></p>
  </header>

  <section class="filters" aria-label="Filters">
    <input type="search" id="q" placeholder="Search IDs, titles, statements, rationale" aria-label="Search rules">
    <div class="row" id="tiers"><span class="label">Tier</span></div>
    <div class="row" id="sevs"><span class="label">Severity</span></div>
    <div class="row" id="methods"><span class="label">Checked by</span></div>
    <div class="row" id="packs"><span class="label">Pack</span></div>
    <div class="row">
      <span class="label">Applies</span>
      <select id="fact" aria-label="Applies when"></select>
      <button class="chip" id="gap" aria-pressed="false">Gap rules only</button>
      <button class="link" id="clear">Clear all filters</button>
    </div>
  </section>

  <div class="app">
    <details class="tree" id="treewrap" open>
      <summary class="treehead">Dimensions</summary>
      <ul id="tree"></ul>
    </details>
    <div class="main">
      <div class="summary" id="summary" aria-live="polite"></div>
      <div id="list" class="main"></div>
    </div>
  </div>
</div>

<script type="application/json" id="data">__DATA__</script>
<script>
const DATA = JSON.parse(document.getElementById('data').textContent);
const RULES = DATA.rules, DIMS = DATA.dimensions;
const TIERS = ['Prototype', 'Team', 'Production', 'Critical'];
const SEVS = ['critical', 'high', 'medium', 'low'];
const METHODS = [['tool|repo', 'Tool'], ['agent|repo', 'Agent, repo only'], ['platform', 'Needs platform access'], ['attestation', 'Human attestation']];
const state = { q: '', dim: null, sub: null, tiers: new Set(), sevs: new Set(), methods: new Set(), packs: new Set(), fact: '', gap: false, open: new Set() };
const $ = id => document.getElementById(id);
const esc = s => String(s ?? '').replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
const rich = s => esc(s).replace(/`([^`]+)`/g, '<code>$1</code>');

function methodKey(r) {
  if (r.check.method === 'attestation') return 'attestation';
  if (r.check.evidence !== 'repo') return 'platform';
  return r.check.method + '|repo';
}
RULES.forEach(r => { r._text = [r.id, r.title, r.statement, r.rationale, r.check.how, r.remediation].join(' ').toLowerCase(); r._m = methodKey(r); });

function matches(r, scoped) {
  if (scoped && state.dim && r.dimension !== state.dim) return false;
  if (scoped && state.sub && r.sub_dimension !== state.sub) return false;
  if (state.tiers.size && !state.tiers.has(r.maturity_level)) return false;
  if (state.sevs.size && !state.sevs.has(r.severity)) return false;
  if (state.methods.size && !state.methods.has(r._m)) return false;
  if (state.packs.size && !state.packs.has(r.pack)) return false;
  if (state.gap && !r.gap) return false;
  if (state.fact === '(always)' && r.applies_when.length) return false;
  if (state.fact && state.fact !== '(always)' && !r.applies_when.includes(state.fact)) return false;
  if (state.q && !state.q.split(/\s+/).every(w => r._text.includes(w))) return false;
  return true;
}

function chips(hostId, items, set) {
  const host = $(hostId);
  items.forEach(([value, label]) => {
    const b = document.createElement('button');
    b.className = 'chip'; b.textContent = label; b.setAttribute('aria-pressed', 'false');
    b.onclick = () => { set.has(value) ? set.delete(value) : set.add(value); b.setAttribute('aria-pressed', set.has(value)); render(); };
    host.appendChild(b);
  });
}

function renderTree(pool) {
  const count = {};
  pool.forEach(r => { count[r.dimension] = (count[r.dimension] || 0) + 1; const k = r.dimension + '/' + r.sub_dimension; count[k] = (count[k] || 0) + 1; });
  const node = (cls, dim, sub, label, n) =>
    `<button class="node ${cls}${n ? '' : ' zero'}" data-dim="${dim || ''}" data-sub="${sub || ''}" aria-current="${state.dim === dim && state.sub === sub}">` +
    `<span>${esc(label)}</span><span class="n">${n}</span></button>`;
  let html = `<li>${node('dim', null, null, 'All dimensions', pool.length)}</li>`;
  DIMS.forEach(d => {
    html += `<li>${node('dim', d.code, null, d.name, count[d.code] || 0)}`;
    if (state.dim === d.code) html += '<ul class="subs">' + d.subs.map(s => `<li>${node('', d.code, s.code, s.name, count[d.code + '/' + s.code] || 0)}</li>`).join('') + '</ul>';
    html += '</li>';
  });
  $('tree').innerHTML = html;
}

function ruleRow(r) {
  const bars = [0, 1, 2, 3].map(i => `<i class="${i <= r.maturity_level ? 'on' : ''}"></i>`).join('');
  const applies = r.applies_when.length ? r.applies_when.map(a => `<span class="tag">${esc(a)}</span>`).join('') : 'Always';
  return `<details class="rule" data-id="${r.id}"${state.open.has(r.id) ? ' open' : ''}>
    <summary>
      <span><span class="rid">${r.id}</span><br><span class="rtitle">${rich(r.title)}</span>${r.status === 'active' ? '' : ` <span class="tag gap">${esc(r.status)}</span>`}</span>
      <span class="tier" title="Required from tier ${r.maturity_level}: ${TIERS[r.maturity_level]}">T${r.maturity_level}<span class="bars">${bars}</span></span>
      <span class="sev ${r.severity}" title="Severity: ${r.severity}"><span>${r.severity}</span></span>
    </summary>
    <dl class="body">
      <dt>Rule</dt><dd>${rich(r.statement)}${r.gap ? ' <span class="tag gap">gap: not yet in a discipline doc</span>' : ''}</dd>
      <dt>Why</dt><dd>${rich(r.rationale)}</dd>
      <dt>How to check</dt><dd>${rich(r.check.how)}</dd>
      <dt>Checked by</dt><dd><span class="tag">${esc(r.check.method)}</span><span class="tag">evidence: ${esc(r.check.evidence)}</span>${r.check.tool_hint ? ' ' + rich(r.check.tool_hint) : ''}</dd>
      <dt>Usual fix</dt><dd>${rich(r.remediation)}</dd>
      <dt>Pack</dt><dd><span class="tag">${esc(r.pack)}</span></dd>
      <dt>Applies when</dt><dd>${applies}</dd>
      <dt>Required from</dt><dd>Tier ${r.maturity_level}, ${TIERS[r.maturity_level]}</dd>
      <dt>Waivable</dt><dd>${r.exception_policy === 'none' ? 'No, can never be waived' : 'Yes, with a justified allowlist entry'}</dd>
      <dt>Source</dt><dd>${esc(r.source.doc)} ${esc(r.source.section)}</dd>
    </dl>
  </details>`;
}

function render() {
  const pool = RULES.filter(r => matches(r, false));
  const shown = pool.filter(r => matches(r, true));
  renderTree(pool);
  const bySev = SEVS.map(s => [s, shown.filter(r => r.severity === s).length]).filter(x => x[1]);
  $('summary').innerHTML = `<span><strong>${shown.length}</strong> of ${RULES.length} rules</span>` +
    bySev.map(([s, n]) => `<span class="sev ${s}"><span>${n} ${s}</span></span>`).join('');
  let html = '';
  DIMS.forEach(d => d.subs.forEach(s => {
    const rows = shown.filter(r => r.dimension === d.code && r.sub_dimension === s.code);
    if (!rows.length) return;
    html += `<section class="group"><h2>${d.code}_${s.code}<span>${esc(s.name)}</span></h2><p class="def">${esc(s.definition)}</p>` +
      `<div class="rules">${rows.map(ruleRow).join('')}</div></section>`;
  }));
  $('list').innerHTML = html || '<div class="empty">No rules match these filters. Clear a filter or widen the search.</div>';
}

$('totals').textContent = `${RULES.length} rules in ${DIMS.length} dimensions and ${DIMS.reduce((n, d) => n + d.subs.length, 0)} sub-dimensions, each required from one of four maturity tiers.`;
chips('tiers', TIERS.map((t, i) => [i, `T${i} ${t}`]), state.tiers);
chips('sevs', SEVS.map(s => [s, s[0].toUpperCase() + s.slice(1)]), state.sevs);
chips('methods', METHODS, state.methods);
chips('packs', ['base', 'service', 'ui', 'web', 'ai', 'meta'].map(p => [p, p]), state.packs);
const facts = [...new Set(RULES.flatMap(r => r.applies_when))].sort();
$('fact').innerHTML = '<option value="">Any applicability</option><option value="(always)">Always applies</option>' + facts.map(f => `<option>${esc(f)}</option>`).join('');
$('fact').onchange = e => { state.fact = e.target.value; render(); };
$('q').oninput = e => { state.q = e.target.value.trim().toLowerCase(); render(); };
$('gap').onclick = e => { state.gap = !state.gap; e.target.setAttribute('aria-pressed', state.gap); render(); };
$('clear').onclick = () => {
  Object.assign(state, { q: '', dim: null, sub: null, fact: '', gap: false });
  [state.tiers, state.sevs, state.methods, state.packs].forEach(s => s.clear());
  $('q').value = ''; $('fact').value = '';
  document.querySelectorAll('.chip').forEach(c => c.setAttribute('aria-pressed', 'false'));
  render();
};
$('tree').onclick = e => {
  const b = e.target.closest('.node'); if (!b) return;
  state.dim = b.dataset.dim || null; state.sub = b.dataset.sub || null; render();
};
$('list').addEventListener('toggle', e => {
  const id = e.target.dataset && e.target.dataset.id; if (!id) return;
  e.target.open ? state.open.add(id) : state.open.delete(id);
}, true);
if (window.matchMedia('(max-width: 860px)').matches) $('treewrap').open = false;
render();
</script>
"""


def main():
    tree = yaml.safe_load((ROOT / "DIMENSIONS.yaml").read_text())["dimensions"]
    dimensions = [
        {"code": code, "name": d["name"], "definition": d["definition"],
         "subs": [{"code": s, "name": v["name"], "definition": v["definition"]} for s, v in d["sub_dimensions"].items()]}
        for code, d in tree.items()
    ]
    rules = []
    for code in tree:
        rules += yaml.safe_load((ROOT / "rules" / f"{code}.yaml").read_text())["rules"]
    data = json.dumps({"dimensions": dimensions, "rules": rules}, ensure_ascii=False, separators=(",", ":"))
    out = ROOT / "rules-browser.html"
    out.write_text(TEMPLATE.replace("__DATA__", data.replace("</", "<\\/")))
    print(f"wrote {out} with {len(rules)} rules ({out.stat().st_size // 1024} KB)")


if __name__ == "__main__":
    main()
