"""Build rules-browser.html: one self-contained white page to browse the rule catalog by tier.

Reads catalog/engineering (written by tools/build_catalog.py): the rules and facets.yaml.
Every word shown comes from those files. Run build_catalog.py first.

Usage: python3 tools/build_browser.py   (run from the repository root)
"""
import json
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent

TEMPLATE = r"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Engineering standards</title>
<style>
/* One white page, no dependencies. Tier first, then a map of where the rules are, then the rules, each with its reason. */
:root { --ink: #111; --text: #333; --muted: #777; --line: #e6e6e6; --wash: #f6f6f6; --red: #b3261e;
  --sans: -apple-system, BlinkMacSystemFont, "Segoe UI", Helvetica, Arial, sans-serif; --mono: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace; color-scheme: light }
* { box-sizing: border-box }
html { background: #fff }
body { margin: 0; background: #fff; color: var(--text); font: 15px/1.55 var(--sans); -webkit-font-smoothing: antialiased }
.wrap { max-width: 1080px; margin: 0 auto; padding: 56px 24px 96px; display: flex; flex-direction: column; gap: 40px }
h1 { margin: 0; font-size: 28px; line-height: 1.2; font-weight: 600; color: var(--ink); letter-spacing: -0.02em }
h2 { margin: 0 0 14px; font-size: 11px; font-weight: 600; letter-spacing: 0.1em; text-transform: uppercase; color: var(--muted) }
p { margin: 0 }
button, input { font: inherit; color: inherit }
button { cursor: pointer; background: none; border: 0; padding: 0 }
:focus-visible { outline: 2px solid var(--ink); outline-offset: 2px }
code { font: 0.9em var(--mono); background: var(--wash); padding: 1px 4px; border-radius: 3px }
.muted { color: var(--muted) }
header { display: flex; flex-wrap: wrap; align-items: baseline; gap: 6px 16px }
header p { color: var(--muted) }

.tiers { display: flex; flex-wrap: wrap; border-bottom: 1px solid var(--line) }
.tiers button { padding: 10px 18px 12px 0; margin-right: 22px; color: var(--muted); border-bottom: 2px solid transparent; margin-bottom: -1px; text-align: left }
.tiers button b { display: block; font-weight: 600; font-size: 16px; color: inherit }
.tiers button span { font-size: 12.5px }
.tiers button[aria-pressed="true"] { color: var(--ink); border-bottom-color: var(--ink) }
.say { margin: 22px 0 18px; font-size: 22px; line-height: 1.35; color: var(--ink); letter-spacing: -0.01em; max-width: 30em }
.plain { max-width: 46em; color: var(--text) }
.plain p { margin: 0 0 10px }
.plain strong { color: var(--ink); font-weight: 600 }
select { field-sizing: content; border: 0; border-bottom: 1px solid var(--ink); background: none; padding: 0 2px 1px; color: var(--ink); font-weight: 600; cursor: pointer; border-radius: 0 }
details.more { margin-top: 16px }
details.more > summary { cursor: pointer; color: var(--muted); font-size: 13.5px; list-style: none; text-decoration: underline; margin-bottom: 14px }
details.more > summary::-webkit-details-marker { display: none }
.facets dt, .why dt { font-size: 11px; letter-spacing: 0.08em; text-transform: uppercase; color: var(--muted) }
.facets dd, .why dd { margin: 2px 0 0; color: var(--ink) }
.why { display: grid; grid-template-columns: repeat(auto-fit, minmax(300px, 1fr)); gap: 18px 40px; margin: 22px 0 0; padding-top: 20px; border-top: 1px solid var(--line) }
.why dd { color: var(--text) }
.qa span { color: var(--muted) }
.seen { margin: 0; display: grid; grid-template-columns: 190px minmax(0, 1fr); gap: 10px 24px; max-width: 62em }
.seen dt { color: var(--ink); font-weight: 600 }
.seen dd { margin: 0 }
.seen .off { opacity: .35 }
.refs { margin: 0; padding: 0; list-style: none }
.refs li { margin-bottom: 2px }

.bar { display: flex; flex-wrap: wrap; align-items: baseline; gap: 8px 22px }
.bar strong { font-size: 16px; font-weight: 600; color: var(--ink) }
.bar label { margin-left: auto; color: var(--muted); display: inline-flex; gap: 6px; align-items: center; cursor: pointer }
.by { display: flex; flex-wrap: wrap; gap: 4px 16px; align-items: baseline; margin-top: 14px; font-size: 13.5px }
.by.then { margin-top: 4px }
.by span { font-size: 11px; letter-spacing: 0.08em; text-transform: uppercase; color: var(--muted); min-width: 84px }
.by button { color: var(--muted); padding: 1px 0; border-bottom: 1px solid transparent }
.by button[aria-pressed="true"] { color: var(--ink); border-bottom-color: var(--ink) }
.asks { color: var(--muted); font-size: 13.5px; margin-top: 10px }
.map { position: relative; width: 100%; height: 440px }
.pill { position: absolute; overflow: hidden }
.pill > .name { position: absolute; left: 0; top: 0; right: 0; height: 20px; text-align: left; font-size: 11px; font-weight: 600; letter-spacing: 0.06em; text-transform: uppercase; color: var(--ink); white-space: nowrap; overflow: hidden; text-overflow: ellipsis }
.pill > .name:hover { text-decoration: underline }
.cell { position: absolute; border: 1px solid #fff; padding: 5px 7px; overflow: hidden; text-align: left; font-size: 11.5px; line-height: 1.25; overflow-wrap: break-word; hyphens: auto; color: var(--ink); transition: outline-color .1s }
.cell i { font-style: normal; display: block; font: 11px var(--mono); opacity: .7; margin-top: 1px }
.cell.dark { color: #fff }
.cell:hover { outline: 1px solid var(--ink); outline-offset: -1px; z-index: 1 }
.cell[aria-pressed="true"] { box-shadow: inset 0 0 0 2px #fff, inset 0 0 0 4px var(--ink); z-index: 2 }
.legend { display: flex; align-items: center; gap: 8px; margin-top: 10px; font-size: 12px; color: var(--muted) }
.legend b { display: inline-block; width: 90px; height: 8px; background: linear-gradient(90deg, #f5f5f5, #373737) }

details.vocab > summary { cursor: pointer; font-size: 11px; font-weight: 600; letter-spacing: 0.1em; text-transform: uppercase; color: var(--muted); list-style: none }
details.vocab > summary::-webkit-details-marker { display: none }
details.vocab > summary::after { content: " +" }
details.vocab[open] > summary::after { content: " \2212" }
.enums { display: grid; grid-template-columns: repeat(auto-fit, minmax(300px, 1fr)); gap: 26px 40px; margin-top: 18px }
.enums h3 { margin: 0 0 2px; font-size: 14px; font-weight: 600; color: var(--ink) }
.enums p { color: var(--muted); font-size: 13px; margin-bottom: 8px }
.enums dl { margin: 0; display: grid; grid-template-columns: auto 1fr; gap: 4px 12px; font-size: 13.5px }
.enums dt { font-family: var(--mono); font-size: 12.5px; color: var(--ink) }
.enums dd { margin: 0 }

.find { display: flex; flex-wrap: wrap; gap: 10px 18px; align-items: center }
.find input[type="search"] { flex: 1 1 260px; border: 0; border-bottom: 1px solid var(--line); padding: 8px 0; background: none; outline: none }
.find input[type="search"]:focus { border-bottom-color: var(--ink) }
.chip { font-size: 13px; color: var(--muted); padding: 2px 0; border-bottom: 1px solid transparent }
.chip[aria-pressed="true"] { color: var(--ink); border-bottom-color: var(--ink) }
.crumb { color: var(--muted) }
.crumb button { text-decoration: underline }

.group { margin-top: 34px }
.group:first-child { margin-top: 0 }
.group h3 { margin: 0; font-size: 17px; font-weight: 600; color: var(--ink) }
.group > p { color: var(--muted); margin: 2px 0 6px; max-width: 46em }
.rule { border-top: 1px solid var(--line) }
.rule > summary { list-style: none; cursor: pointer; padding: 14px 0; display: grid; grid-template-columns: minmax(0, 1fr) auto; gap: 4px 24px }
.rule > summary::-webkit-details-marker { display: none }
.rule .t { font-weight: 600; color: var(--ink) }
.rule .s { grid-column: 1 }
.rule .y { grid-column: 1; color: var(--muted) }
.rule .y::before { content: "Rationale  "; font-size: 11px; letter-spacing: 0.08em; text-transform: uppercase; white-space: pre }
.rule .m { grid-column: 2; grid-row: 1 / span 3; text-align: right; font: 12px/1.7 var(--mono); color: var(--muted); white-space: nowrap }
.rule .m b { font-weight: 500; color: var(--ink) }
.rule .m .critical { color: var(--red) }
.rule .new::before { content: "\25CF  "; font-size: 9px; vertical-align: 1px }
.rule dl { margin: 0 0 18px; display: grid; grid-template-columns: 170px minmax(0, 1fr); gap: 8px 16px; max-width: 54em }
.rule dt { font-size: 11px; letter-spacing: 0.08em; text-transform: uppercase; color: var(--muted); padding-top: 3px }
.rule dd { margin: 0 }
.empty { padding: 40px 0; color: var(--muted) }
@media (max-width: 700px) {
  .wrap { padding: 32px 16px 64px; gap: 32px } .map { height: 520px }
  .rule > summary { grid-template-columns: minmax(0, 1fr) } .rule .m { grid-column: 1; grid-row: auto; text-align: left }
  .rule dl { grid-template-columns: minmax(0, 1fr); gap: 2px } .rule dd { margin-bottom: 8px } .bar label { margin-left: 0 }
}
.embedded header, .embedded #tiers, .embedded #say { display: none }
.embedded .wrap { padding: 0 0 40px; max-width: none }
html.embedded, .embedded body { overflow: hidden }
</style>
</head>
<body>
<div class="wrap">
  <header><h1>Engineering standards</h1><p id="totals"></p></header>

  <section aria-label="Tier">
    <div class="tiers" id="tiers" role="group" aria-label="What are you building"></div>
    <p class="say" id="say"></p>
    <p class="plain" id="facets"></p>
    <details class="more"><summary>More about this tier</summary>
      <div class="plain" id="why"></div>
      <h2 id="seenhead" style="margin-top:22px"></h2>
      <dl class="seen" id="seen"></dl>
    </details>
  </section>

  <section aria-label="Where the rules are">
    <p class="plain"><strong id="count"></strong> <span id="split"></span>
      Grouped by <select id="by" aria-label="Group by"></select> and <select id="then" aria-label="And by"></select>.</p>
    <div class="map" id="map" style="margin-top:16px"></div>
    <div class="legend"><span>none required at this tier</span><b></b><span>all required</span></div>
  </section>

  <details class="vocab" id="vocab"><summary>Controlled vocabulary</summary><div class="enums" id="enums"></div></details>

  <section aria-label="Rules">
    <div class="find"><input type="search" id="q" placeholder="Search" aria-label="Search rules"></div>
    <p class="crumb" id="crumb" style="margin:14px 0 22px"></p>
    <div id="list"></div>
  </section>

  <p class="muted" style="font-size:13px"><label style="cursor:pointer"><input type="checkbox" id="meta"> Include the rules that govern the rule set itself</label></p>
</div>

<script type="application/json" id="data">__DATA__</script>
<script>
const DATA = JSON.parse(document.getElementById('data').textContent);
const RULES = DATA.rules, F = DATA.facets, TIERS = Object.entries(F.maturity_tier.values).map(([code, t]) => ({ code, ...t }));
const SEVS = Object.keys(F.severity.values);
const $ = id => document.getElementById(id);
const esc = s => String(s ?? '').replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
const rich = s => esc(s).replace(/`([^`]+)`/g, '<code>$1</code>');
const say = v => String(v).replace(/_/g, ' ');
const DISCIPLINES = Object.entries(F.discipline.values);
const areaOf = r => F.discipline.values[r.discipline].areas[r.area];

// Every classification of the rules: where a rule's value comes from, the order of the values, and what each is called.
const pathTo = (tree, want, trail = []) => { for (const [k, kids] of Object.entries(tree)) { if (k === want) return [...trail, k]; const hit = pathTo(kids, want, [...trail, k]); if (hit) return hit; } return null; };
const one = key => r => [r[key]];
const VIEWS = {
  discipline: { of: one('discipline'), order: DISCIPLINES.map(([k]) => k), name: v => F.discipline.values[v].name, means: v => F.discipline.values[v].means },
  area: { label: 'Area', of: one('area'), order: DISCIPLINES.flatMap(([, d]) => Object.keys(d.areas)), name: (v, r) => (r ? areaOf(r).name : v), means: (v, r) => (r ? areaOf(r).means : '') },
  applicability: { of: one('applicability'), order: ['base', 'service', 'ui', 'web', 'ai', 'meta'], name: v => (pathTo(F.applicability.tree, v) || [v]).join(' › ') },
  maturity_tier: { of: one('maturity_tier'), order: TIERS.map(t => t.code), name: v => `${v} ${F.maturity_tier.values[v].name}` },
  severity: { of: one('severity'), order: SEVS },
  verification_method: { of: one('verification_method'), order: Object.keys(F.verification_method.values) },
  determinism: { of: one('determinism'), order: Object.keys(F.determinism.values) },
  evidence_source: { of: one('evidence_source'), order: Object.keys(F.evidence_source.values) },
  verification_frequency: { of: one('verification_frequency'), order: Object.keys(F.verification_frequency.values) },
  conditions: { of: r => (r.conditions.length ? r.conditions : ['always']), order: ['always', ...F.conditions.in_use] },
  status: { of: one('status'), order: Object.keys(F.status.values) },
};
Object.entries(VIEWS).forEach(([key, v]) => { v.key = key; v.label = v.label || F[key].label; v.name = v.name || say; v.means = v.means || (x => (F[key] && F[key].values[x] && F[key].values[x].means) || ''); });
// The five classifications offered on the map. Every other field is still on each rule and in the vocabulary.
const CLASSIFIERS = ['discipline', 'applicability', 'verification_method', 'severity', 'verification_frequency'];
const state = { tier: 0, by: 'discipline', then: 'area', pick: {}, q: '', sevs: new Set(), methods: new Set(), meta: false, open: new Set(), packs: null };
RULES.forEach(r => { r._text = [r.identifier, r.title, r.requirement, r.rationale, r.verification.procedure, r.corrective_action, ...r.former_identifiers].join(' ').toLowerCase(); r._tier = Number(r.maturity_tier.slice(1)); });

const inScope = r => (state.meta || r.applicability !== 'meta') && (!state.packs || ['base', 'meta'].includes(r.applicability) || state.packs.includes(r.applicability));
const required = r => r._tier <= state.tier;
function matches(r) {
  if (!inScope(r) || !required(r)) return false;
  for (const [key, value] of Object.entries(state.pick)) if (!VIEWS[key].of(r).includes(value)) return false;
  if (state.sevs.size && !state.sevs.has(r.severity)) return false;
  if (state.methods.size && !state.methods.has(r.verification_method)) return false;
  if (state.q && !state.q.split(/\s+/).every(w => r._text.includes(w))) return false;
  return true;
}

// Squarified treemap (Bruls, Huizing, van Wijk): rows are filled while the worst aspect ratio improves.
function squarify(items, x, y, w, h) {
  const total = items.reduce((n, it) => n + it.value, 0), out = [];
  let rest = items.filter(it => it.value > 0).sort((a, b) => b.value - a.value);
  const scale = total ? (w * h) / total : 0;
  const worst = (row, side) => { const sum = row.reduce((n, it) => n + it.value * scale, 0); const max = Math.max(...row.map(it => it.value * scale)), min = Math.min(...row.map(it => it.value * scale)); return Math.max((side * side * max) / (sum * sum), (sum * sum) / (side * side * min)); };
  while (rest.length) {
    const side = Math.min(w, h); let row = [rest[0]], i = 1;
    while (i < rest.length && worst([...row, rest[i]], side) <= worst(row, side)) row.push(rest[i++]);
    const sum = row.reduce((n, it) => n + it.value * scale, 0), thick = sum / side; let at = 0;
    row.forEach(it => { const len = (it.value * scale) / thick;
      out.push(w >= h ? { it, x, y: y + at, w: thick, h: len } : { it, x: x + at, y, w: len, h: thick }); at += len; });
    if (w >= h) { x += thick; w -= thick; } else { y += thick; h -= thick; }
    rest = rest.slice(row.length);
  }
  return out;
}

function renderTier() {
  const t = TIERS[state.tier], lower = x => x.replace(/^./, c => c.toLowerCase());
  $('tiers').innerHTML = TIERS.map((x, i) => `<button aria-pressed="${i === state.tier}" data-tier="${i}"><b>${esc(x.code)} ${esc(x.name)}</b><span>${RULES.filter(r => inScope(r) && r._tier <= i).length} rules</span></button>`).join('');
  $('say').textContent = t.means;
  // The matrix's own lines, set as running text: its label, then its words.
  $('facets').innerHTML = Object.entries(t.profile).map(([k, v]) => `${esc(k)}: ${esc(lower(v))}`).join(' ');
  $('why').innerHTML = `<p><strong>A rule belongs at ${esc(t.code)} when</strong> ${rich(lower(t.placement_criterion))}</p>` +
    `<p><strong>An application is ${esc(t.code)} when</strong> ${Object.entries(t.classification_questions).map(([q, a]) => `${esc(q)} ${esc(a)}`).join(' ')}</p>`;
  renderSeen();
}

// What the maturity matrix says you would observe at this tier, discipline by discipline.
function renderSeen() {
  const t = TIERS[state.tier], picked = state.pick.discipline;
  $('seenhead').textContent = `What you would observe at ${t.code} ${t.name}`;
  $('seen').innerHTML = DISCIPLINES.filter(([, d]) => d.observable && d.observable[t.code]).map(([key, d]) =>
    `<dt class="${picked && picked !== key ? 'off' : ''}">${esc(d.name)}</dt><dd class="${picked && picked !== key ? 'off' : ''}">${rich(d.observable[t.code])}</dd>`).join('');
}

function groups(pool, view) {
  const seen = new Map();
  pool.forEach(r => view.of(r).forEach(v => { if (!seen.has(v)) seen.set(v, []); seen.get(v).push(r); }));
  return [...seen.entries()].sort((a, b) => view.order.indexOf(a[0]) - view.order.indexOf(b[0]));
}

function renderMap() {
  const host = $('map'), W = host.clientWidth, H = host.clientHeight, by = VIEWS[state.by], then = state.then ? VIEWS[state.then] : null;
  const pool = RULES.filter(inScope);
  $('by').innerHTML = Object.values(VIEWS).filter(v => CLASSIFIERS.includes(v.key)).map(v => `<option value="${v.key}"${v.key === state.by ? ' selected' : ''}>${esc(v.label.toLowerCase())}</option>`).join('');
  const seconds = Object.values(VIEWS).filter(v => v.key !== state.by && (CLASSIFIERS.includes(v.key) || (v.key === 'area' && state.by === 'discipline')));
  $('then').innerHTML = seconds.map(v => `<option value="${v.key}"${v.key === state.then ? ' selected' : ''}>${esc(v.label.toLowerCase())}</option>`).join('') + `<option value=""${state.then ? '' : ' selected'}>nothing else</option>`;
  const cell = (rs, key, value, label, x, y, w, h, tip) => {
    const need = rs.filter(required).length, f = rs.length ? need / rs.length : 0, shade = Math.round(245 - f * 190);
    return `<button class="cell${f > 0.55 ? ' dark' : ''}" data-key="${key}" data-value="${esc(value)}" title="${esc(label)}${tip ? ': ' + esc(tip) : ''} — ${need} of ${rs.length} required" style="left:${x}px;top:${y}px;width:${w}px;height:${h}px;background:rgb(${shade},${shade},${shade})">` +
      (w > 92 && h > 40 ? `${esc(label)}<i>${need} of ${rs.length}</i>` : w > 26 && h > 16 ? `<i>${need}</i>` : '') + '</button>';
  };
  let html = '';
  const outer = groups(pool, by).map(([key, rs]) => ({ key, rs }));
  squarify(outer.map(g => ({ g, value: g.rs.length })), 0, 0, W, H).forEach(({ it, x, y, w, h }) => {
    const g = it.g, pad = 3, head = 20, label = by.name(g.key, g.rs[0]);
    if (!then) { html += `<div class="pill" style="left:${x + pad}px;top:${y + pad}px;width:${w - 2 * pad}px;height:${h - 2 * pad}px">${cell(g.rs, by.key, g.key, label, 0, 0, w - 2 * pad, h - 2 * pad, by.means(g.key, g.rs[0]))}</div>`; return; }
    html += `<div class="pill" style="left:${x + pad}px;top:${y + pad}px;width:${w - 2 * pad}px;height:${h - 2 * pad}px"><button class="name" data-key="${by.key}" data-value="${esc(g.key)}" title="${esc(by.means(g.key, g.rs[0]))}">${esc(label)}</button>`;
    const inner = groups(g.rs, then).map(([key, rs]) => ({ key, rs, value: rs.length }));
    squarify(inner, 0, head, w - 2 * pad, h - 2 * pad - head).forEach(c => { html += cell(c.it.rs, then.key, c.it.key, then.name(c.it.key, c.it.rs[0]), c.x, c.y, c.w, c.h, then.means(c.it.key, c.it.rs[0])).replace('<button class="cell', `<button data-outer="${esc(g.key)}" class="cell`); });
    html += '</div>';
  });
  host.innerHTML = html;
  host.querySelectorAll('.cell').forEach(b => { const o = b.dataset.outer; b.setAttribute('aria-pressed', state.pick[b.dataset.key] === b.dataset.value && (o === undefined || state.pick[state.by] === o)); });
}

function renderEnums() {
  const block = key => { const f = F[key]; return `<div><h3>${esc(f.label)}</h3><p>${esc(f.asks)}</p><dl>${Object.entries(f.values).map(([name, v]) => `<dt>${esc(say(name))}</dt><dd>${v.means ? rich(v.means) : '<span class="muted">No meaning written yet.</span>'}${v.examples ? `<br><span class="muted">${rich(v.examples)}</span>` : ''}${v.assigned_when ? `<br><span class="muted">Assigned when ${rich(v.assigned_when)}.</span>` : ''}</dd>`).join('')}</dl></div>`; };
  $('enums').innerHTML = ['severity', 'verification_method', 'determinism', 'evidence_source', 'verification_frequency', 'applicability', 'status', 'conditions'].map(block).join('');
}

function ruleRow(r) {
  const conditions = r.conditions.length ? r.conditions.map(a => `<code>${esc(a)}</code>`).join(' ') : 'None';
  return `<details class="rule" data-id="${r.identifier}"${state.open.has(r.identifier) ? ' open' : ''}>
    <summary>
      <span class="t${r._tier === state.tier ? ' new' : ''}">${rich(r.title)}</span>
      <span class="m"><b>${r.maturity_tier}</b> · <span class="${r.severity}">${r.severity}</span><br>${esc(r.verification_method)} · ${esc(r.verification_frequency)}<br>${esc(say(r.determinism))}${r.status === 'active' ? '' : `<br>${esc(r.status)}`}</span>
      <span class="s">${rich(r.requirement)}</span>
      <span class="y">${rich(r.rationale)}</span>
    </summary>
    <dl>
      <dt>Verification procedure</dt><dd>${rich(r.verification.procedure)}${r.verification.tooling ? `<br><span class="muted">${rich(r.verification.tooling)}</span>` : ''}</dd>
      <dt>Corrective action</dt><dd>${rich(r.corrective_action)}</dd>
      <dt>Applicability</dt><dd><code>${esc(r.applicability)}</code> · conditions: ${conditions}</dd>
      <dt>Evidence source</dt><dd>${esc(r.evidence_source)}</dd>
      <dt>Waiver policy</dt><dd>${esc(say(r.waiver_policy))}</dd>
      <dt>References</dt><dd>${r.references.length ? `<ul class="refs">${r.references.map(x => `<li><i>${esc(x.work)}</i>, ${esc(x.author)}: ${esc(x.idea)} <span class="muted">(${esc(x.basis)})</span></li>`).join('')}</ul>` : '<span class="muted">No reference recorded.</span>'}</dd>
      <dt>Source</dt><dd>${esc(r.source.doc)} ${esc(r.source.section)} · introduced in ${esc(r.introduced_in)}</dd>
      <dt>Identifier</dt><dd><code>${esc(r.identifier)}</code> <span class="muted">formerly ${esc(r.former_identifiers.join(', '))}</span></dd>
    </dl>
  </details>`;
}

function renderList() {
  const t = TIERS[state.tier], scope = RULES.filter(r => inScope(r) && required(r)), shown = RULES.filter(matches);
  $('count').textContent = `${scope.length} rules apply at ${t.code} ${t.name}.`;
  $('split').textContent = state.tier ? `${scope.filter(r => r._tier === state.tier).length} are new at this tier, marked ●.` : '';
  const picked = Object.entries(state.pick).map(([key, value]) => `${esc(VIEWS[key].label)}: ${esc(VIEWS[key].name(value, shown[0] || RULES.find(r => VIEWS[key].of(r).includes(value))))}`);
  $('crumb').innerHTML = `${shown.length} shown` + (picked.length ? ` · ${picked.join(' · ')} · <button id="all">show all</button>` : '');
  let html = '';
  DISCIPLINES.forEach(([dk, d]) => Object.entries(d.areas).forEach(([ak, area]) => {
    const rows = shown.filter(r => r.discipline === dk && r.area === ak);
    if (rows.length) html += `<section class="group"><h3>${esc(area.name)} <span class="muted" style="font-weight:400">· ${esc(d.name)}</span></h3><p>${esc(area.means)}</p>${rows.map(ruleRow).join('')}</section>`;
  }));
  $('list').innerHTML = html || '<p class="empty">No rule matches. Clear the search or select another group.</p>';
}

function render() { renderTier(); renderMap(); renderList(); }
$('totals').textContent = `${RULES.filter(r => r.applicability !== 'meta').length} rules for an application, ${RULES.filter(r => r.applicability === 'meta').length} governing the rule set · rule set ${DATA.version}`;
$('tiers').onclick = e => { const b = e.target.closest('button'); if (b) { state.tier = Number(b.dataset.tier); render(); } };
$('meta').onchange = e => { state.meta = e.target.checked; state.pick = {}; render(); };
$('q').oninput = e => { state.q = e.target.value.trim().toLowerCase(); renderList(); };
$('by').onchange = e => { state.by = e.target.value; state.then = state.by === 'discipline' ? 'area' : (state.then === state.by || state.then === 'area' ? '' : state.then); state.pick = {}; renderMap(); renderList(); renderSeen(); };
$('then').onchange = e => { state.then = e.target.value; state.pick = {}; renderMap(); renderList(); renderSeen(); };
$('map').onclick = e => {
  const b = e.target.closest('button'); if (!b) return;
  const pick = {}; if (b.dataset.outer !== undefined) pick[state.by] = b.dataset.outer; pick[b.dataset.key] = b.dataset.value;
  state.pick = JSON.stringify(pick) === JSON.stringify(state.pick) ? {} : pick; renderMap(); renderList(); renderSeen();
};
$('crumb').onclick = e => { if (e.target.id === 'all') { state.pick = {}; renderMap(); renderList(); renderSeen(); } };
$('list').addEventListener('toggle', e => { const id = e.target.dataset && e.target.dataset.id; if (id) e.target.open ? state.open.add(id) : state.open.delete(id); }, true);
window.addEventListener('resize', renderMap);
// Inside the standards page the tier and the kind of app are chosen there, and sent here.
window.addEventListener('message', e => {
  if (!e.data || typeof e.data.tier !== 'number') return;
  document.documentElement.classList.add('embedded');
  state.tier = e.data.tier; state.packs = e.data.packs; state.pick = {}; render();
});
if (window.parent !== window) new ResizeObserver(() => parent.postMessage({ height: document.documentElement.scrollHeight }, '*')).observe(document.body);
renderEnums(); render();
</script>
</body>
</html>
"""


def table(text, heading, nth=0):
    """The rows of the nth table under the heading that starts with `heading`, each row as its cells."""
    lines = text.split("\n")
    start = next(i for i, line in enumerate(lines) if line.startswith(heading))
    tables, rows = [], []
    for line in lines[start + 1:]:
        if line.startswith("## "):
            break
        if line.startswith("|"):
            cells = [c.strip().replace("**", "").strip("`") for c in line.split("|")[1:-1]]
            if not all(set(c) <= {"-"} for c in cells):
                rows.append(cells)
        elif rows:
            tables.append(rows)
            rows = []
    if rows:
        tables.append(rows)
    return tables[nth]


def tiers(matrix):
    """Sections 1 to 3 of the maturity matrix: what each tier is, which rules belong to it, which apps are it."""
    facets, tests, questions = table(matrix, "## 1."), table(matrix, "## 2."), table(matrix, "## 3.")
    out = []
    for i, column in enumerate(facets[0][1:], start=1):
        code, name = column.split(" ", 1)
        out.append({
            "code": code, "name": name,
            "facets": [[row[0], row[i]] for row in facets[1:]],
            "test": next(row[1] for row in tests[1:] if row[0] == code),
            "answers": [[row[0], row[i]] for row in questions[1:]],
        })
    return out


def main():
    """Reads the catalog that tools/build_catalog.py wrote, and writes the browser beside it."""
    catalog = ROOT / "catalog" / "engineering"
    spec = yaml.safe_load((catalog / "facets.yaml").read_text())
    rules = []
    for discipline in spec["facets"]["discipline"]["values"]:
        rules += yaml.safe_load((catalog / "rules" / f"{discipline}.yaml").read_text())["rules"]
    data = json.dumps({"version": spec["version"], "facets": spec["facets"], "rules": rules}, ensure_ascii=False, separators=(",", ":"))
    page = TEMPLATE.replace("__DATA__", data.replace("</", "<\\/"))
    for out in (catalog / "index.html", ROOT / "rules-browser.html"):
        out.write_text(page)
    print(f"wrote {catalog / 'index.html'} with {len(rules)} rules ({len(page) // 1024} KB), and the same page to rules-browser.html")


if __name__ == "__main__":
    main()
