"""Rule Manager: a local workbench for the rule set.

Usage: python3 tools/server.py [--port 8765]

Browse the tree, read a rule, see every problem found with it, decide each problem, and comment.
Each page load reads the current files. Comments, finding decisions, and rule reviews
are saved in comments.yaml, decisions.yaml, and rule-reviews.yaml under reviews/.
"""
import argparse
import json
import os
import re
import secrets
import sys
import threading
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
import validate  # noqa: E402

ROOT = validate.ROOT
MAX_TEXT = 4000
DECISIONS = ("open", "accepted", "dismissed")

PAGE = r"""<!doctype html>
<html lang="en">
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Rule Manager</title>
<link rel="stylesheet" href="/review-mode.css">
<style>
:root { color-scheme: light; --bg: #fbfaf7; --fg: #1d2126; --muted: color-mix(in srgb, var(--fg) 55%, var(--bg)); --line: color-mix(in srgb, var(--fg) 14%, var(--bg));
  --soft: color-mix(in srgb, var(--fg) 6%, var(--bg)); --mono: ui-monospace, SFMono-Regular, Menlo, monospace }
:root[data-theme=dark] { color-scheme: dark; --bg: #17191c; --fg: #e4e6e8 }
* { box-sizing: border-box }
html, body { height: 100%; margin: 0 }
body { font: 14px/1.45 system-ui, sans-serif; background: var(--bg); color: var(--fg); display: flex; flex-direction: column }
header { display: flex; gap: 16px; align-items: center; padding: 8px 14px; border-bottom: 1px solid var(--line) }
header h1 { font-size: 14px; margin: 0; white-space: nowrap }
header .meta { color: var(--muted); font-size: 12px; white-space: nowrap; overflow: hidden; text-overflow: ellipsis }
header #q { margin-left: auto; width: min(340px, 40vw) }
header #author { width: 110px }
input, select, textarea, button { font: inherit; color: inherit; background: var(--bg); border: 1px solid var(--line); border-radius: 4px; padding: 4px 8px }
button { cursor: pointer }
#app { flex: 1; min-height: 0; display: grid; grid-template-columns: 250px minmax(300px, 420px) minmax(0, 1fr) }
#app.wide { grid-template-columns: 250px minmax(0, 1fr) }
#app.wide #detail { display: none }
#explorer, #list, #detail { overflow-y: auto; min-width: 0 }
#explorer, #list { border-right: 1px solid var(--line) }
.views { display: flex; border-bottom: 1px solid var(--line) }
.views button { flex: 1; border: 0; border-radius: 0; padding: 7px 4px; font-size: 12px; color: var(--muted); border-bottom: 2px solid transparent }
.views button[aria-pressed=true] { color: var(--fg); border-bottom-color: var(--fg) }
.node { display: flex; gap: 6px; width: 100%; text-align: left; border: 0; border-radius: 0; padding: 3px 12px; align-items: baseline }
.node:hover, .item:hover { background: var(--soft) }
.node[aria-current=true], .item[aria-current=true] { background: var(--soft); font-weight: 600 }
.node.sub { padding-left: 26px; font-size: 13px }
.node span:first-child { flex: 1; min-width: 0; overflow: hidden; text-overflow: ellipsis; white-space: nowrap }
.n { color: var(--muted); font: 11px var(--mono); font-weight: 400 }
.badge { font: 11px var(--mono); border: 1px solid var(--fg); border-radius: 999px; padding: 0 6px; font-weight: 400; white-space: nowrap }
.bar { display: flex; flex-wrap: wrap; gap: 6px; padding: 8px 10px; border-bottom: 1px solid var(--line); position: sticky; top: 0; background: var(--bg); z-index: 1; align-items: center; font-size: 12px }
.bar select { font-size: 12px; padding: 2px 4px; max-width: 100% }
.group { font: 600 11px var(--mono); color: var(--muted); padding: 10px 10px 3px }
.item { display: block; width: 100%; text-align: left; border: 0; border-top: 1px solid var(--line); border-radius: 0; padding: 6px 10px }
.item .id { display: block; font: 11px var(--mono); color: var(--muted); overflow-wrap: anywhere }
.item .row { display: flex; gap: 8px; align-items: baseline }
.item .row > span:first-child { flex: 1; min-width: 0; overflow-wrap: anywhere }
.tag { font: 11px var(--mono); color: var(--muted); white-space: nowrap }
.strong { color: var(--fg); font-weight: 600 }
.empty { color: var(--muted); padding: 24px 14px }
#detail { padding: 18px 26px 60px; font-size: 15px; line-height: 1.55 }
#detail h2 { font-size: 17px; margin: 2px 0 6px }
#detail h3 { font: 600 11px var(--mono); color: var(--muted); text-transform: uppercase; letter-spacing: .05em; margin: 22px 0 6px }
.did { font: 12px var(--mono); color: var(--muted); overflow-wrap: anywhere }
.tags { display: flex; flex-wrap: wrap; gap: 4px 12px; margin-bottom: 12px }
dl { display: grid; grid-template-columns: 96px minmax(0, 1fr); gap: 6px 14px; margin: 0; max-width: 78ch }
dt { font: 11px var(--mono); color: var(--muted); text-transform: uppercase; letter-spacing: .05em; padding-top: 3px }
dd { margin: 0; overflow-wrap: anywhere }
code { font-family: var(--mono); font-size: .92em }
.review { display: flex; flex-wrap: wrap; gap: 6px 12px; align-items: center; border: 1px solid var(--line); border-radius: 4px; padding: 7px 10px; margin-bottom: 14px; max-width: 78ch; font-size: 13px }
.review .acts { display: flex; gap: 6px; flex: 1; justify-content: flex-end; min-width: 240px }
.review .acts input { flex: 1; min-width: 0; font-size: 12px }
.review button { font-size: 12px }
.finding { border: 1px solid var(--line); border-radius: 4px; padding: 8px 10px; margin-bottom: 8px; max-width: 78ch }
.finding.decided { color: var(--muted) }
.finding p { margin: 2px 0 }
.finding .acts { display: flex; flex-wrap: wrap; gap: 6px; margin-top: 6px; align-items: center }
.finding .acts input { flex: 1; min-width: 120px; font-size: 12px }
.finding .acts button { font-size: 12px }
.comment { margin-bottom: 8px; max-width: 78ch }
.comment p { margin: 0; white-space: pre-wrap; overflow-wrap: anywhere }
.comment.resolved { color: var(--muted) }
.by { font-size: 12px; color: var(--muted) }
.linkish { border: 0; padding: 0; background: none; color: var(--muted); text-decoration: underline; font-size: 12px }
form.add { display: flex; gap: 8px; align-items: flex-end; max-width: 78ch }
form.add textarea { flex: 1; min-width: 0; min-height: 34px; resize: vertical }
table.matrix { border-collapse: collapse; width: 100%; table-layout: fixed }
table.matrix th, table.matrix td { border: 1px solid var(--line); padding: 8px; vertical-align: top; text-align: left; font-weight: 400 }
table.matrix th { font: 600 11px var(--mono); color: var(--muted) }
table.matrix td button { border: 0; padding: 0; background: none; text-align: left; width: 100% }
table.matrix .count { font: 600 13px var(--mono); display: block; margin-bottom: 4px }
table.matrix .desc { font-size: 12px; color: var(--muted) }
table.matrix td.wall { outline: 2px solid var(--fg); outline-offset: -2px }
.err { border: 1px solid var(--fg); padding: 6px 10px; margin: 8px 14px; border-radius: 4px }
[hidden] { display: none !important }
footer { border-top: 1px solid var(--line); padding: 4px 14px; font: 11px var(--mono); color: var(--muted); white-space: nowrap; overflow: hidden; text-overflow: ellipsis }
kbd { font: 11px var(--mono); border: 1px solid var(--line); border-bottom-width: 2px; border-radius: 3px; padding: 0 4px; color: var(--fg); white-space: nowrap }
.finding.focus { border-color: var(--fg) }
#overlay { position: fixed; inset: 0; background: color-mix(in srgb, var(--fg) 22%, transparent); display: flex; justify-content: center; align-items: flex-start; padding-top: 11vh; z-index: 10 }
.palette, .help { background: var(--bg); border: 1px solid var(--line); border-radius: 6px; width: min(660px, 92vw); max-height: 72vh; overflow: auto; box-shadow: 0 12px 40px color-mix(in srgb, var(--fg) 22%, transparent) }
.palette input { width: 100%; border: 0; border-bottom: 1px solid var(--line); border-radius: 0; padding: 11px 14px; font-size: 15px; outline: none }
.pitem { display: flex; gap: 14px; padding: 6px 14px; justify-content: space-between; align-items: baseline; cursor: pointer }
.pitem[aria-selected=true] { background: var(--soft) }
.pitem .hint { font: 11px var(--mono); color: var(--muted); white-space: nowrap }
.help { padding: 6px 20px 18px; width: min(820px, 94vw) }
.help h3 { font: 600 11px var(--mono); color: var(--muted); text-transform: uppercase; letter-spacing: .05em; margin: 16px 0 6px }
.help .cols { display: grid; grid-template-columns: repeat(auto-fit, minmax(230px, 1fr)); gap: 0 32px }
.help .k { display: flex; justify-content: space-between; gap: 12px; padding: 3px 0; border-bottom: 1px solid var(--line) }
@media (max-width: 900px) { body { height: auto } #app, #app.wide { display: block } #explorer, #list { border-right: 0; border-bottom: 1px solid var(--line); max-height: 45vh } }
</style>
<header>
  <h1>Rule Manager</h1>
  <button id="start-review" disabled>Review mode</button>
  <span class="meta" id="meta">Loading…</span>
  <input type="search" id="q" placeholder="Search rules and problems  ( / )" aria-label="Search">
  <input id="author" placeholder="Your name" aria-label="Your name" size="10">
  <button id="theme" title="Switch between light and dark">Dark</button>
</header>
<div id="err" class="err" hidden></div>
<div id="app">
  <nav id="explorer" aria-label="Explorer"></nav>
  <section id="list" aria-label="List"></section>
  <section id="detail" aria-label="Detail"></section>
</div>
<footer id="hints"></footer>
<div id="overlay" hidden></div>
<dialog id="review-mode" aria-label="Review mode">
  <div class="rm-frame">
    <div class="rm-top">
      <button id="rm-back"></button>
      <span id="rm-score" role="status"></span>
    </div>
    <progress id="rm-progress" aria-label="Rules blessed across all queues"></progress>
    <section id="rm-card" tabindex="-1" aria-labelledby="rm-title"></section>
    <div id="rm-message" role="status"></div>
    <div id="rm-actions"></div>
  </div>
</dialog>
<script>
const $ = id => document.getElementById(id);
const esc = s => String(s ?? '').replace(/[&<>"]/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const rich = s => esc(s).replace(/`([^`]+)`/g, '<code>$1</code>');
const TIERS = ['Prototype', 'Team', 'Production', 'Critical'];
let D = { dimensions: [], rules: [], comments: [], findings: [], meta: {}, matrix: {} };
let byId = {}, groups = {};
const S = { view: 'rules', dim: null, sub: null, sel: null, q: '', tier: '', status: '', pack: '', withProblems: false, review: '',
            source: '', decision: 'open', confidence: '', meta: '' };
let visible = [];   // targets in the list as currently shown, for next / previous
S.order = 'tree';   // 'tree' or 'priority'

// Review priority: which rule deserves your attention first. Every point has a stated reason.
// A rule that is blessed with nothing open scores 0 and sinks to the bottom.
function priority(r) {
  const reasons = []; let score = 0;
  const add = (points, why) => { if (points) { score += points; reasons.push(why); } };
  const v = r.review, comments = commentsFor(r.id).filter(c => c.status === 'open').length, problems = openCountFor(r.id);
  add({ changed: 40, due: 30, never: 20, current: 0 }[v.state], { changed: 'changed since you blessed it', due: 'review overdue', never: 'never reviewed' }[v.state]);
  add(v.flagged ? 25 : 0, 'you flagged it');
  add(Math.min(comments, 2) * 15, `${comments} open comment${comments > 1 ? 's' : ''}`);
  add(Math.min(problems, 4) * 8, `${problems} open problem${problems > 1 ? 's' : ''}`);
  if (!score) return { score: 0, reasons: ['blessed, nothing open'] };
  add({ critical: 30, high: 20, medium: 10, low: 0 }[r.severity], r.severity + ' severity');
  add(r.status === 'active' ? 15 : 5, r.status === 'active' ? 'enforced today' : 'proposed');
  add([12, 9, 6, 3][r.maturity_level], `required from T${r.maturity_level}`);
  add(r.exception_policy === 'none' ? 5 : 0, 'cannot be waived');
  return { score, reasons };
}
function rank() {
  D.rules.map(r => [priority(r), r]).sort((a, b) => b[0].score - a[0].score || a[1].id.localeCompare(b[1].id))
    .forEach(([p, r], i) => { r._rank = i + 1; r._priority = p; });
}
const needsReview = r => r.review.state !== 'current';
const REVIEW_FILTER = { needs: needsReview, flagged: r => r.review.flagged, current: r => !needsReview(r) };
function reviewLabel(v) {
  return { never: 'Never reviewed', current: `Reviewed ${v.reviewed_on} by ${v.reviewed_by}`,
           changed: `Changed since it was reviewed on ${v.reviewed_on}`, due: `Review overdue; last reviewed ${v.reviewed_on}` }[v.state];
}

function fail(msg) { $('err').textContent = msg; $('err').hidden = !msg; }
async function api(path, body) {
  const res = await fetch(path, body ? { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body) } : undefined);
  const data = await res.json().catch(() => ({}));
  if (!res.ok) throw new Error(data.error || `Request failed (${res.status})`);
  return data;
}

// A finding's target is a rule, a sub-dimension group, a pillar, or the whole rule set.
function pillarOf(target) { return byId[target] ? byId[target].dimension : groups[target] ? groups[target].dim : D.dimensions.some(d => d.code === target) ? target : null; }
function subOf(target) { return byId[target] ? byId[target].sub_dimension : groups[target] ? groups[target].sub : null; }
const inScope = target => (!S.dim || pillarOf(target) === S.dim) && (!S.sub || subOf(target) === S.sub);
const openFindings = () => D.findings.filter(f => f.decision === 'open');
const findingsFor = target => D.findings.filter(f => f.target === target);
const openCountFor = target => findingsFor(target).filter(f => f.decision === 'open').length;
const commentsFor = target => D.comments.filter(c => c.target === target);
const words = () => S.q.split(/\s+/).filter(Boolean);

function renderExplorer() {
  const open = openFindings();
  const per = {}; open.forEach(f => { const p = pillarOf(f.target), s = subOf(f.target); if (p) { per[p] = (per[p] || 0) + 1; if (s) per[p + '/' + s] = (per[p + '/' + s] || 0) + 1; } });
  const badge = n => n ? `<span class="badge">${n}</span>` : '';
  const node = (cls, dim, sub, label, count, problems) =>
    `<button class="node ${cls}" data-dim="${dim || ''}" data-sub="${sub || ''}" aria-current="${S.dim === dim && S.sub === sub}"><span>${esc(label)}</span>${badge(problems)}<span class="n">${count}</span></button>`;
  let html = `<div class="views">${[['rules', 'Rules'], ['problems', `Problems ${open.length}`], ['matrix', 'Matrix']].map(([v, l]) =>
    `<button data-view="${v}" aria-pressed="${S.view === v}">${l}</button>`).join('')}</div>`;
  html += node('', null, null, 'All pillars', D.rules.length, 0);
  D.dimensions.forEach(d => {
    html += node('', d.code, null, d.name, D.rules.filter(r => r.dimension === d.code).length, per[d.code]);
    if (S.dim === d.code) d.subs.forEach(s => {
      html += node('sub', d.code, s.code, s.name, D.rules.filter(r => r.dimension === d.code && r.sub_dimension === s.code).length, per[d.code + '/' + s.code]);
    });
  });
  $('explorer').innerHTML = html;
}

function select(options, value, label) {
  return `<select data-filter="${label}">${options.map(([v, l]) => `<option value="${esc(v)}"${String(value) === String(v) ? ' selected' : ''}>${esc(l)}</option>`).join('')}</select>`;
}

function renderRules() {
  const q = words();
  const rows = D.rules.filter(r => inScope(r.id) && (S.tier === '' || r.maturity_level === +S.tier) && (!S.status || r.status === S.status)
    && (!S.pack || r.pack === S.pack) && (!S.withProblems || openCountFor(r.id)) && (!S.review || REVIEW_FILTER[S.review](r))
    && q.every(w => r._text.includes(w)));
  if (S.order === 'priority') rows.sort((a, b) => a._rank - b._rank);
  visible = rows.map(r => r.id);
  let html = `<div class="bar">${select([['tree', 'Tree order'], ['priority', 'Review priority']], S.order, 'order')}
    ${select([['', 'Any review'], ['needs', 'Needs review'], ['flagged', 'Flagged for later'], ['current', 'Blessed']], S.review, 'review')}
    ${select([['', 'Any tier'], ...TIERS.map((t, i) => [i, `T${i} ${t}`])], S.tier, 'tier')}
    ${select([['', 'Any status'], ['active', 'Active'], ['proposed', 'Proposed']], S.status, 'status')}
    ${select([['', 'Any pack'], ...[...new Set(D.rules.map(r => r.pack))].sort().map(p => [p, p])], S.pack, 'pack')}
    <label><input type="checkbox" data-filter="withProblems"${S.withProblems ? ' checked' : ''}> with problems</label>
    <span class="n">${rows.length} rules</span></div>`;
  let last = '';
  rows.forEach(r => {
    const key = r.dimension + '_' + r.sub_dimension;
    if (S.order !== 'priority' && key !== last) { html += `<div class="group">${key}</div>`; last = key; }
    const p = openCountFor(r.id), c = commentsFor(r.id).filter(x => x.status === 'open').length;
    html += `<button class="item" data-target="${r.id}" aria-current="${S.sel === r.id}"><span class="id">${S.order === 'priority' ? `#${r._rank} · ` : ''}${r.id}</span>
      <span class="row"><span>${rich(r.title)}</span>${p ? `<span class="badge">${p}</span>` : ''}${c ? `<span class="tag">${c} comment${c > 1 ? 's' : ''}</span>` : ''}
      ${r.review.flagged ? '<span class="tag strong">flagged</span>' : ''}${{ current: '<span class="tag" title="Blessed">✓</span>', changed: '<span class="tag">changed</span>', due: '<span class="tag">due</span>', never: '' }[r.review.state]}
      ${r.status === 'active' ? '' : `<span class="tag">${esc(r.status)}</span>`}<span class="tag">T${r.maturity_level}</span>
      <span class="tag${/critical|high/.test(r.severity) ? ' strong' : ''}">${r.severity}</span></span></button>`;
  });
  $('list').innerHTML = html + (rows.length ? '' : '<div class="empty">No rules match. Clear the search or a filter.</div>');
}

function renderProblems() {
  const q = words();
  const metas = [...new Set(D.findings.map(f => f.meta_rule))].sort();
  const rows = D.findings.filter(f => inScope(f.target) || (!S.dim && !pillarOf(f.target)))
    .filter(f => (!S.source || f.source === S.source) && (!S.decision || f.decision === S.decision) && (!S.confidence || f.confidence === S.confidence)
      && (!S.meta || f.meta_rule === S.meta) && q.every(w => (f.target + ' ' + f.message + ' ' + (f.suggestion || '')).toLowerCase().includes(w)));
  let html = `<div class="bar">${select([['open', 'Open'], ['accepted', 'Accepted'], ['dismissed', 'Dismissed'], ['', 'Any decision']], S.decision, 'decision')}
    ${select([['', 'Any source'], ...[...new Set(D.findings.map(f => f.source))].sort().map(s => [s, s])], S.source, 'source')}
    ${select([['', 'Any constitution rule'], ...metas.map(m => [m, m.replace('META_', '')])], S.meta, 'meta')}
    ${select([['', 'Any confidence'], ['high', 'High'], ['medium', 'Medium'], ['low', 'Low']], S.confidence, 'confidence')}
    <span class="n">${rows.length} problems</span></div>`;
  visible = [...new Set(rows.map(f => f.target))]; visibleFindings = rows;
  metas.forEach(m => {
    const mine = rows.filter(f => f.meta_rule === m);
    if (!mine.length) return;
    html += `<div class="group">${m} · ${esc(D.meta[m] || '')} · ${mine.length}</div>`;
    mine.forEach(f => {
      html += `<button class="item" data-target="${esc(f.target)}" aria-current="${S.sel === f.target}"><span class="id">${esc(f.target)}</span>
        <span class="row"><span>${esc(f.message)}</span><span class="tag">${esc(f.source.replace('review:', ''))}</span>${f.confidence ? `<span class="tag">${f.confidence}</span>` : ''}</span></button>`;
    });
  });
  $('list').innerHTML = html + (rows.length ? '' : '<div class="empty">No problems match. Change the decision filter to see accepted or dismissed ones.</div>');
}

function renderMatrix() {
  const dims = D.dimensions.filter(d => D.matrix[d.code]);
  let html = `<div class="bar"><span>What an app looks like at each tier. A boxed cell holds more than 70% of its pillar's rules. Click a cell to list its rules.</span></div>
    <div style="padding:12px"><table class="matrix"><tr><th style="width:130px">Pillar</th>${TIERS.map((t, i) => `<th>T${i} ${t}</th>`).join('')}</tr>`;
  dims.forEach(d => {
    const mine = D.rules.filter(r => r.dimension === d.code);
    html += `<tr><th>${esc(d.name)}<br><span class="n">${mine.length} rules</span></th>`;
    for (let t = 0; t < 4; t++) {
      const n = mine.filter(r => r.maturity_level === t).length;
      html += `<td class="${mine.length && n / mine.length > 0.7 ? 'wall' : ''}"><button data-cell="${d.code}|${t}"><span class="count">${n}</span><span class="desc">${rich(D.matrix[d.code][t] || '')}</span></button></td>`;
    }
    html += '</tr>';
  });
  $('list').innerHTML = html + '</table></div>';
}

function findingCard(f, focused) {
  return `<div class="finding${f.decision === 'open' ? '' : ' decided'}${focused ? ' focus' : ''}" data-key="${esc(f.key)}">
    <div class="by">${esc(f.meta_rule)} · ${esc(D.meta[f.meta_rule] || '')} · ${esc(f.source)}${f.confidence ? ' · ' + f.confidence + ' confidence' : ''} · <b>${f.decision}</b></div>
    <p>${esc(f.message)}</p>${f.suggestion ? `<p><span class="tag">fix</span> ${esc(f.suggestion)}${f.suggested_tier != null ? ` (T${f.suggested_tier})` : ''}</p>` : ''}
    ${f.note ? `<p class="by">Note: ${esc(f.note)}</p>` : ''}
    <div class="acts">${f.decision === 'open'
      ? `<input placeholder="Note (optional)" aria-label="Note"><button data-decide="accepted">Accept</button><button data-decide="dismissed">Dismiss</button>`
      : `<button data-decide="open">Reopen</button>`}</div></div>`;
}

// The address bar tracks where you are, so a rule or a view can be bookmarked or pasted to someone.
const LINKED = ['view', 'dim', 'sub', 'sel', 'order', 'review'];
function readHash() { new URLSearchParams(location.hash.slice(1)).forEach((v, k) => { if (LINKED.includes(k)) S[k] = v; }); }
function writeHash() {
  const p = new URLSearchParams();
  LINKED.forEach(k => { if (S[k] && !(k === 'view' && S[k] === 'rules') && !(k === 'order' && S[k] === 'tree')) p.set(k, S[k]); });
  history.replaceState(null, '', '#' + p);
}

function renderDetail() {
  writeHash();
  const t = S.sel, r = byId[t];
  if (!t) { $('detail').innerHTML = '<div class="empty">Select a rule or a problem.</div>'; return; }
  let html = '';
  if (r) {
    html += `<div class="did">${r.id}${r.formerly ? ` · formerly ${esc(r.formerly)}` : ''}</div><h2>${rich(r.title)}</h2>
      <div class="tags"><span class="tag strong">T${r.maturity_level} ${TIERS[r.maturity_level]}</span><span class="tag${/critical|high/.test(r.severity) ? ' strong' : ''}">${r.severity}</span>
        <span class="tag">${esc(r.status)}</span><span class="tag">pack ${esc(r.pack)}</span><span class="tag">checked at ${esc(r.cadence)}</span>
        <span class="tag">${r.exception_policy === 'none' ? 'cannot be waived' : 'waivable'}</span>${(r.tags || []).map(x => `<span class="tag">#${esc(x)}</span>`).join('')}</div>
      <div class="review"><span class="${r.review.state === 'current' ? '' : 'strong'}">${esc(reviewLabel(r.review))}</span>
        ${r.review.flagged ? `<span class="strong">Flagged for later${r.review.flag_note ? ': ' + esc(r.review.flag_note) : ''}</span>` : ''}
        <span class="acts"><button data-review="bless" title="b">Bless</button>${r.review.flagged ? '<button data-review="unflag">Unflag</button>'
          : '<input placeholder="Why later (optional)" aria-label="Why later"><button data-review="flag" title="f">Flag for later</button>'}</span>
        <span class="by" style="flex-basis:100%">Review priority #${r._rank} of ${D.rules.length}: ${esc(r._priority.reasons.join(', '))}.</span></div>
      <dl><dt>Statement</dt><dd>${rich(r.statement)}</dd><dt>Rationale</dt><dd>${rich(r.rationale)}</dd>
        <dt>Check</dt><dd>${rich(r.check.how)} <span class="tag">${esc(r.check.method)}, ${esc(r.check.evidence)}</span>${r.check.tool_hint ? `<br><span class="tag">tool</span> ${rich(r.check.tool_hint)}` : ''}</dd>
        <dt>Fix</dt><dd>${rich(r.remediation)}</dd>
        <dt>Applies</dt><dd>${r.applies_when.length ? esc(r.applies_when.join(', ')) : 'always, within its pack'}</dd>
        <dt>Source</dt><dd>${esc(r.source.doc)} ${esc(r.source.section)} · since ${esc(r.since)}</dd></dl>`;
  } else {
    const g = groups[t], d = D.dimensions.find(x => x.code === t);
    html += `<div class="did">${esc(t)}</div><h2>${esc(g ? g.name : d ? d.name : 'The rule set as a whole')}</h2>${g || d ? `<p class="by">${esc((g || d).definition)}</p>` : ''}`;
  }
  const fs = findingsFor(t);
  html += `<h3>Problems (${fs.filter(f => f.decision === 'open').length} open of ${fs.length})</h3>` + (fs.length ? fs.map(f => findingCard(f, f === focusedFinding())).join('') : '<div class="by">None found.</div>');
  if (r || groups[t]) {
    html += `<h3>Comments</h3>` + commentsFor(t).map(c => `<div class="comment${c.status === 'resolved' ? ' resolved' : ''}">${c.finding_key ? `<div class="by">On finding · ${esc(D.findings.find(f => f.key === c.finding_key)?.message || c.finding_key)}</div>` : ''}<p>${esc(c.text)}</p>
      <div class="by">${esc(c.author)} · ${esc(c.created.slice(0, 16).replace('T', ' '))} · ${c.status} · <button class="linkish" data-comment="${c.id}" data-to="${c.status === 'open' ? 'resolved' : 'open'}">${c.status === 'open' ? 'Resolve' : 'Reopen'}</button></div></div>`).join('')
      + `<form class="add"><textarea placeholder="Add a comment" aria-label="Add a comment"></textarea><button>Comment</button></form>`;
  }
  $('detail').innerHTML = html;
}

function renderList() { rank(); ({ rules: renderRules, problems: renderProblems, matrix: renderMatrix })[S.view](); $('app').classList.toggle('wide', S.view === 'matrix'); }
function render() {
  const open = openFindings().length, proposed = D.rules.filter(r => r.status === 'proposed').length;
  const blessed = D.rules.filter(r => !needsReview(r)).length, flagged = D.rules.filter(r => r.review.flagged).length;
  $('meta').textContent = `v${D.version} · ${D.rules.length} rules (${proposed} proposed) · ${blessed} blessed, ${flagged} flagged · ${open} open problem${open === 1 ? '' : 's'} · ${D.comments.filter(c => c.status === 'open').length} open comments`;
  renderExplorer(); renderList(); renderDetail();
}

$('explorer').onclick = e => {
  const v = e.target.closest('[data-view]'), n = e.target.closest('.node');
  if (v) S.view = v.dataset.view;
  else if (n) { S.dim = n.dataset.dim || null; S.sub = n.dataset.sub || null; if (S.view === 'matrix') S.view = 'rules'; }
  else return;
  render();
};
$('list').onclick = e => {
  const item = e.target.closest('.item'), cell = e.target.closest('[data-cell]');
  if (item) { S.sel = item.dataset.target; S.fi = 0; renderList(); renderDetail(); }
  else if (cell) { const [d, t] = cell.dataset.cell.split('|'); Object.assign(S, { view: 'rules', dim: d, sub: null, tier: t }); render(); }
};
$('list').onchange = e => {
  const f = e.target.dataset.filter; if (!f) return;
  S[f] = e.target.type === 'checkbox' ? e.target.checked : e.target.value; renderList();
};
// Bless or flag the selected rule, then move to the next one in the list so a review pass is one key per rule.
async function reviewSelected(action, note) {
  const rule = byId[S.sel]; if (!rule) return;
  const at = visible.indexOf(S.sel), next = visible[at + 1] || visible[at - 1] || S.sel;
  try {
    rule.review = await api('/api/reviews', { rule_id: rule.id, action, note: note || '', by: $('author').value.trim() });
    if (action !== 'unflag' && at >= 0) S.sel = next;
    fail(''); render();
  } catch (err) { fail(err.message); }
}
function step(by) {
  const at = visible.indexOf(S.sel), next = visible[Math.max(0, Math.min(visible.length - 1, at + by))];
  if (!next) return;
  S.sel = next; S.fi = 0; renderList(); renderDetail();
  const row = document.querySelector('.item[aria-current=true]'); if (row) row.scrollIntoView({ block: 'nearest' });
}

$('detail').onclick = async e => {
  const decide = e.target.closest('[data-decide]'), comment = e.target.closest('[data-comment]'), review = e.target.closest('[data-review]');
  if (review) { const note = review.parentElement.querySelector('input'); return reviewSelected(review.dataset.review, note ? note.value.trim() : ''); }
  try {
    if (decide) {
      const card = decide.closest('.finding'), note = card.querySelector('input');
      const saved = await api('/api/decisions', { key: card.dataset.key, decision: decide.dataset.decide, note: note ? note.value.trim() : '', by: $('author').value.trim() });
      Object.assign(D.findings.find(f => f.key === card.dataset.key), { decision: saved.decision, note: saved.note });
    } else if (comment) {
      Object.assign(D.comments.find(c => c.id === comment.dataset.comment), await api(`/api/comments/${comment.dataset.comment}`, { status: comment.dataset.to }));
    } else return;
    fail(''); render();
  } catch (err) { fail(err.message); }
};
$('detail').addEventListener('submit', async e => {
  e.preventDefault();
  const text = e.target.querySelector('textarea').value.trim(); if (!text) return;
  try { D.comments.push(await api('/api/comments', { target: S.sel, text, author: $('author').value.trim() })); fail(''); render(); }
  catch (err) { fail(err.message); }
});
$('q').oninput = e => { S.q = e.target.value.trim().toLowerCase(); renderList(); };
// ---- Keyboard ------------------------------------------------------------------------------
// One table drives the key handler, the help sheet ( ? ), and the command palette ( Cmd/Ctrl K ).
let visibleFindings = [];
S.fi = 0;   // which open finding of the selected target has focus
const openFor = t => findingsFor(t).filter(f => f.decision === 'open');
function focusedFinding() { const o = openFor(S.sel); return o[Math.min(S.fi, o.length - 1)]; }
const who = () => $('author').value.trim();

async function decide(keys, decision, note) {
  if (!keys.length) return;
  try {
    await api('/api/decisions', { keys, decision, note: note || '', by: who() });
    D.findings.forEach(f => { if (keys.includes(f.key)) { f.decision = decision; f.note = note || ''; } });
    if (S.view === 'problems' && S.sel && !openFor(S.sel).length) {   // nothing left here: move on
      const at = visible.indexOf(S.sel); S.sel = visible[at + 1] || visible[at - 1] || S.sel; S.fi = 0;
    }
    fail(''); render();
  } catch (err) { fail(err.message); }
}
function decideFocused(decision) {
  const f = focusedFinding(); if (!f) return;
  const note = document.querySelector('.finding.focus input');
  decide([f.key], decision, note ? note.value.trim() : '');
}
async function reviewMany(ids, action) {
  if (!ids.length) return;
  try {
    const saved = await api('/api/reviews', { rule_ids: ids, action, by: who() });
    Object.entries(saved.reviews).forEach(([id, view]) => { byId[id].review = view; });
    fail(''); render();
  } catch (err) { fail(err.message); }
}
function go(dim, sub) { S.dim = dim; S.sub = sub; if (S.view === 'matrix') S.view = 'rules'; render(); }
function openRule(id) {
  const r = byId[id]; if (!r) return;
  Object.assign(S, { view: 'rules', dim: r.dimension, sub: r.sub_dimension, sel: id, fi: 0, tier: '', status: '', pack: '', review: '', withProblems: false, q: '' });
  $('q').value = ''; render();
  const row = document.querySelector('.item[aria-current=true]'); if (row) row.scrollIntoView({ block: 'center' });
}
function clearFilters() {
  Object.assign(S, { tier: '', status: '', pack: '', review: '', withProblems: false, q: '', source: '', decision: 'open', confidence: '', meta: '' });
  $('q').value = ''; render();
}
function cycle(key, values) { S[key] = values[(values.indexOf(String(S[key])) + 1) % values.length]; renderList(); }
function moveScope(by) {
  const nodes = [[null, null]];
  D.dimensions.forEach(d => { nodes.push([d.code, null]); if (S.dim === d.code) d.subs.forEach(s => nodes.push([d.code, s.code])); });
  const at = nodes.findIndex(([d, s]) => d === S.dim && s === S.sub), next = nodes[Math.max(0, Math.min(nodes.length - 1, at + by))];
  go(next[0], next[1]);
}
function jump(to) { const t = to === 'top' ? visible[0] : visible[visible.length - 1]; if (t) { S.sel = t; step(0); } }
function nextGroup(by) {   // first item of the next or previous sub-dimension
  const key = t => byId[t] ? byId[t].dimension + '_' + byId[t].sub_dimension : t;
  let at = visible.indexOf(S.sel); if (at < 0) return step(1);
  const here = key(visible[at]);
  while (visible[at + by] !== undefined && key(visible[at + by]) === here) at += by;
  if (visible[at + by] === undefined) return;
  at += by;
  if (by < 0) { const k = key(visible[at]); while (at > 0 && key(visible[at - 1]) === k) at--; }
  S.sel = visible[at]; step(0);
}
function nextNeedingReview() {
  const at = visible.indexOf(S.sel);
  const t = visible.slice(at + 1).concat(visible.slice(0, Math.max(at, 0))).find(x => byId[x] && needsReview(byId[x]));
  if (t) { S.sel = t; step(0); } else fail('Every rule shown is blessed.');
}
function copyId() { if (S.sel && navigator.clipboard) navigator.clipboard.writeText(S.sel).catch(() => {}); }
function focusIn(selector) { const el = document.querySelector(selector); if (el) el.focus(); }
const shownRuleIds = () => S.view === 'rules' ? visible.filter(t => byId[t]) : [];
const shownOpenKeys = () => (S.view === 'problems' ? visibleFindings : D.findings.filter(f => visible.includes(f.target))).filter(f => f.decision === 'open').map(f => f.key);

const KEYMAP = [
  ['Move', ['j', 'ArrowDown'], 'j  ↓', 'Next item', () => step(1)],
  ['Move', ['k', 'ArrowUp'], 'k  ↑', 'Previous item', () => step(-1)],
  ['Move', ['J'], 'J', 'Next sub-dimension', () => nextGroup(1)],
  ['Move', ['K'], 'K', 'Previous sub-dimension', () => nextGroup(-1)],
  ['Move', ['g'], 'g', 'First item', () => jump('top')],
  ['Move', ['G'], 'G', 'Last item', () => jump('end')],
  ['Move', [']'], ']', 'Next pillar or sub-dimension in the tree', () => moveScope(1)],
  ['Move', ['['], '[', 'Previous pillar or sub-dimension in the tree', () => moveScope(-1)],
  ['Move', ['n'], 'n', 'Next rule that needs review', nextNeedingReview],
  ['Views', ['1'], '1', 'Rules', () => { S.view = 'rules'; render(); }],
  ['Views', ['2'], '2', 'Problems', () => { S.view = 'problems'; render(); }],
  ['Views', ['3'], '3', 'Matrix', () => { S.view = 'matrix'; render(); }],
  ['Views', ['/'], '/', 'Search', () => focusIn('#q')],
  ['Views', ['?'], '?', 'This help', showHelp],
  ['Views', ['T'], 'T', 'Light or dark', () => $('theme').click()],
  ['Review', ['b'], 'b', 'Bless and move on', () => reviewSelected('bless')],
  ['Review', ['f'], 'f', 'Flag for later and move on', () => reviewSelected('flag')],
  ['Review', ['F'], 'F', 'Flag with a reason (type it, then Enter)', () => focusIn('.review input')],
  ['Review', ['u'], 'u', 'Remove the flag', () => reviewSelected('unflag')],
  ['Review', ['c'], 'c', 'Comment (Cmd/Ctrl Enter to send)', () => focusIn('form.add textarea')],
  ['Review', ['y'], 'y', 'Copy the rule ID', copyId],
  ['Problems', ['a'], 'a', 'Accept the highlighted problem', () => decideFocused('accepted')],
  ['Problems', ['d'], 'd', 'Dismiss the highlighted problem', () => decideFocused('dismissed')],
  ['Problems', ['s'], 's', 'Skip to the next problem on this rule', () => { S.fi = (S.fi + 1) % Math.max(openFor(S.sel).length, 1); renderDetail(); }],
  ['Problems', ['A'], 'A', 'Accept every open problem on this rule', () => decide(openFor(S.sel).map(f => f.key), 'accepted')],
  ['Problems', ['D'], 'D', 'Dismiss every open problem on this rule', () => decide(openFor(S.sel).map(f => f.key), 'dismissed')],
  ['Filter', ['r'], 'r', 'Cycle review filter: any, needs review, flagged, blessed', () => { S.view = 'rules'; cycle('review', ['', 'needs', 'flagged', 'current']); render(); }],
  ['Filter', ['p'], 'p', 'Only rules with problems, on or off', () => { S.withProblems = !S.withProblems; renderList(); }],
  ['Filter', ['t'], 't', 'Cycle tier', () => cycle('tier', ['', '0', '1', '2', '3'])],
  ['Filter', ['o'], 'o', 'Order by tree or by review priority', () => { S.view = 'rules'; cycle('order', ['tree', 'priority']); render(); }],
  ['Filter', ['x'], 'x', 'Clear every filter and the search', clearFilters],
  ['Review', ['R'], 'R', 'Start the review queue: everything needing review, most urgent first', () => {
    Object.assign(S, { view: 'rules', dim: null, sub: null, review: 'needs', order: 'priority', tier: '', status: '', pack: '', withProblems: false, q: '' });
    $('q').value = ''; render(); jump('top'); }],
  ['Review', ['v'], 'v', 'Open full-screen review mode', () => $('start-review').click()],
];
const BULK = [
  ['Bless every rule shown', () => `Bless ${shownRuleIds().length} rules`, () => reviewMany(shownRuleIds(), 'bless')],
  ['Accept every open problem shown', () => `Accept ${shownOpenKeys().length} problems`, () => decide(shownOpenKeys(), 'accepted', 'bulk')],
  ['Dismiss every open problem shown', () => `Dismiss ${shownOpenKeys().length} problems`, () => decide(shownOpenKeys(), 'dismissed', 'bulk')],
];
const BY_KEY = {}; KEYMAP.forEach(([, keys, , , run]) => keys.forEach(k => { BY_KEY[k] = run; }));

const overlay = $('overlay');
let pal = { items: [], at: 0, pending: null };
function closeOverlay() { overlay.hidden = true; overlay.innerHTML = ''; pal.pending = null; }
function showHelp() {
  const groups = [...new Set(KEYMAP.map(k => k[0]))];
  overlay.innerHTML = `<div class="help"><div class="cols">${groups.map(g => `<div><h3>${g}</h3>${KEYMAP.filter(k => k[0] === g).map(k =>
    `<div class="k"><span>${esc(k[3])}</span><span>${k[2].split('  ').map(x => `<kbd>${esc(x)}</kbd>`).join(' ')}</span></div>`).join('')}</div>`).join('')}
    <div><h3>Everything else</h3><div class="k"><span>Command palette: go to any rule or pillar, bulk actions</span><span><kbd>Cmd K</kbd> <kbd>:</kbd></span></div>
    <div class="k"><span>Leave a box, close this</span><span><kbd>Esc</kbd></span></div></div></div></div>`;
  overlay.hidden = false;
}
function paletteItems(text) {
  const w = text.toLowerCase().split(/\s+/).filter(Boolean), hit = s => w.every(x => s.toLowerCase().includes(x));
  const items = [];
  BULK.forEach(([label, confirm, run]) => { if (hit(label)) items.push({ label, hint: 'asks first', confirm, run }); });
  KEYMAP.forEach(([group, , show, label, run]) => { if (hit(group + ' ' + label)) items.push({ label, hint: show.split('  ')[0], run }); });
  if (w.length) {
    D.dimensions.forEach(d => {
      if (hit(d.name + ' ' + d.code)) items.unshift({ label: 'Go to ' + d.name, hint: 'pillar', run: () => go(d.code, null) });
      d.subs.forEach(s => { if (hit(s.name + ' ' + d.code + '_' + s.code)) items.unshift({ label: `Go to ${d.name} › ${s.name}`, hint: 'sub-dimension', run: () => go(d.code, s.code) }); });
    });
    D.rules.filter(r => hit(r.id + ' ' + r.title)).slice(0, 8).reverse().forEach(r => items.unshift({ label: r.title, hint: r.id, run: () => openRule(r.id) }));
  }
  return items.slice(0, 14);
}
function drawPalette() {
  $('pr').innerHTML = pal.items.map((it, i) => `<div class="pitem" data-i="${i}" aria-selected="${i === pal.at}"><span>${
    pal.pending === i ? '<b>Press Enter again: ' + esc(it.confirm()) + '</b>' : esc(it.label)}</span><span class="hint">${esc(it.hint)}</span></div>`).join('')
    || '<div class="pitem"><span class="hint">Nothing matches.</span></div>';
}
function runPalette(i) {
  const it = pal.items[i]; if (!it) return;
  if (it.confirm && pal.pending !== i) { pal.pending = i; pal.at = i; return drawPalette(); }
  closeOverlay(); it.run();
}
function openPalette() {
  overlay.innerHTML = '<div class="palette"><input id="pq" placeholder="Go to a rule or pillar, or run a command" aria-label="Command palette"><div id="pr"></div></div>';
  overlay.hidden = false;
  const refresh = () => { pal = { items: paletteItems($('pq').value), at: 0, pending: null }; drawPalette(); };
  $('pq').oninput = refresh; $('pq').focus(); refresh();
}
overlay.onclick = e => { const it = e.target.closest('.pitem'); if (it && it.dataset.i) runPalette(+it.dataset.i); else if (e.target === overlay) closeOverlay(); };

function hints() {
  const k = (key, label) => `<kbd>${key}</kbd> ${label}`;
  $('hints').innerHTML = [k('j', 'k move'), k('b', 'bless'), k('f', 'flag'), k('R', 'review queue'), k('n', 'next to review'), k('a', 'accept'), k('d', 'dismiss'),
    k('c', 'comment'), k('1', '2 3 views'), k('/', 'search'), k('Cmd K', 'go to or run'), k('?', 'all keys')].join(' &nbsp;·&nbsp; ');
}
hints();

document.addEventListener('keydown', e => {
  if ($('review-mode').open) return;
  const el = document.activeElement, typing = /INPUT|TEXTAREA|SELECT/.test(el.tagName);
  if ((e.metaKey || e.ctrlKey) && e.key.toLowerCase() === 'k') { e.preventDefault(); return overlay.hidden ? openPalette() : closeOverlay(); }
  if (el.id === 'pq') {   // inside the palette
    if (e.key === 'Escape') return closeOverlay();
    if (e.key === 'ArrowDown' || e.key === 'ArrowUp') { e.preventDefault(); pal.pending = null; pal.at = Math.max(0, Math.min(pal.items.length - 1, pal.at + (e.key === 'ArrowDown' ? 1 : -1))); return drawPalette(); }
    if (e.key === 'Enter') { e.preventDefault(); return runPalette(pal.at); }
    return;
  }
  if (e.key === 'Escape') { if (!overlay.hidden) return closeOverlay(); if (typing) return el.blur(); if (S.q) return clearFilters(); return; }
  if (typing) {
    if (e.key === 'Enter' && (e.metaKey || e.ctrlKey) && el.tagName === 'TEXTAREA') { e.preventDefault(); el.form.requestSubmit(); }
    else if (e.key === 'Enter' && el.closest('.review')) { e.preventDefault(); reviewSelected('flag', el.value.trim()); }
    return;
  }
  if (e.metaKey || e.ctrlKey || e.altKey) return;
  if (!overlay.hidden) return;
  if (e.key === ':') { e.preventDefault(); return openPalette(); }
  if (BY_KEY[e.key]) { e.preventDefault(); BY_KEY[e.key](); }
});
try { $('author').value = localStorage.getItem('author') || ''; } catch (e) {}
function setTheme(dark) { document.documentElement.dataset.theme = dark ? 'dark' : 'light'; $('theme').textContent = dark ? 'Light' : 'Dark'; }
try { setTheme(localStorage.getItem('theme') === 'dark'); } catch (e) { setTheme(false); }
$('theme').onclick = () => { const dark = document.documentElement.dataset.theme !== 'dark'; setTheme(dark); try { localStorage.setItem('theme', dark ? 'dark' : 'light'); } catch (e) {} };
$('author').onchange = () => { try { localStorage.setItem('author', $('author').value.trim()); } catch (e) {} };

(async () => {
  try {
    D = await api('/api/data');
    D.rules.forEach(r => { byId[r.id] = r; r._text = [r.id, r.title, r.statement, r.rationale, r.check.how, r.remediation].join(' ').toLowerCase(); });
    D.dimensions.forEach(d => d.subs.forEach(s => { groups[d.code + '_' + s.code] = { dim: d.code, sub: s.code, name: s.name, definition: s.definition }; }));
    if (!$('author').value) $('author').value = D.default_author || '';
    readHash(); render(); $('start-review').disabled = false;
  } catch (e) { $('meta').textContent = ''; fail('Could not load the rule set: ' + e.message); }
})();
</script>
<script src="/review-mode.js"></script>
</html>
"""


def now():
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def default_author():
    return os.environ.get("USER") or os.environ.get("USERNAME") or "anonymous"


class Store:
    """Reads the rule set on demand and saves review decisions and comments."""

    def __init__(self, root=ROOT, comments_path=None, decisions_path=None, reviews_path=None):
        self.root = Path(root)
        self.comments_path = Path(comments_path) if comments_path else self.root / "standard" / "reviews" / "comments.yaml"
        self.decisions_path = Path(decisions_path) if decisions_path else self.root / "standard" / "reviews" / "decisions.yaml"
        self.reviews_path = Path(reviews_path) if reviews_path else self.root / "standard" / "reviews" / "rule-reviews.yaml"
        self.lock = threading.Lock()
        self.undo_entries = {}

    # -- reading ---------------------------------------------------------------------------------
    def tree(self):
        tree, rules = validate.load()
        dimensions = [
            {"code": code, "name": d["name"], "definition": d["definition"], "scope": d.get("scope", "app"),
             "subs": [{"code": s, "name": v["name"], "definition": v["definition"]} for s, v in d["sub_dimensions"].items()]}
            for code, d in tree.items()
        ]
        return tree, rules, dimensions

    def targets(self):
        tree, rules, _ = self.tree()
        return {r["id"] for r in rules} | {f"{d}_{s}" for d in tree for s in tree[d]["sub_dimensions"]}

    def matrix(self):
        """Parse maturity-matrix.md into {pillar: [T0, T1, T2, T3]} cell descriptions."""
        text, cells = next((self.root / "docs").rglob("maturity-matrix.md")).read_text(), {}
        for section in re.split(r"^### ", text, flags=re.M)[1:]:
            head = re.match(r"([A-Z_]+): ", section)
            rows = dict(re.findall(r"^\| \*\*T(\d)\*\* \| (.*) \|$", section.split("\n## ")[0], re.M))
            if head and len(rows) == 4:
                cells[head[1]] = [rows[str(t)] for t in range(4)]
        return cells

    def findings(self, tree, rules):
        """Validator findings plus every review file under reviews/, each with its recorded decision."""
        found = validate.all_findings(tree, rules)
        for path in sorted((self.root / "standard" / "reviews").glob("*/*.yaml")):
            review = yaml.safe_load(path.read_text()) or {}
            for item in review.get("findings") or []:
                found.append({"source": f"review:{path.parent.name}", "meta_rule": item.get("meta_rule", ""),
                              "target": item.get("rule_id", ""), "message": item.get("explanation", ""),
                              "suggestion": item.get("suggestion"), "suggested_tier": item.get("suggested_tier"),
                              "confidence": item.get("confidence")})
        decisions = {d["key"]: d for d in self._load(self.decisions_path, "decisions")}
        for f in found:
            f["key"] = f"{f['source']}|{f['meta_rule']}|{f['target']}|{f['message'][:60]}"
            decided = decisions.get(f["key"], {})
            f["decision"], f["note"] = decided.get("decision", "open"), decided.get("note", "")
        return found

    def comments(self):
        return self._load(self.comments_path, "comments")

    @staticmethod
    def review_view(rule, review):
        """What the page shows for a rule's review: its state, who blessed it and when, and any flag."""
        review = review or {}
        return {"state": validate.review_state(rule, review), "fingerprint": validate.fingerprint(rule), "reviewed_on": review.get("reviewed_on"),
                "reviewed_by": review.get("reviewed_by"), "flagged": bool(review.get("flagged")),
                "flag_note": review.get("flag_note", ""), "flagged_on": review.get("flagged_on")}

    def review(self, rule, action, note, by, undoable=False):
        """Bless the rule's current text, flag it for a later look, or clear the flag."""
        with self.lock:
            reviews = validate.load_reviews(self.reviews_path)
            previous = reviews.get(rule["id"])
            item = dict(previous or {"rule_id": rule["id"]})
            reviews[rule["id"]] = item
            today = datetime.now().strftime("%Y-%m-%d")
            if action == "bless":
                item.update(reviewed_on=today, reviewed_by=by, fingerprint=validate.fingerprint(rule), flagged=False, flag_note="")
            elif action == "flag":
                if not (undoable and item.get("flagged") and not note):
                    item.update(flagged=True, flag_note=note, flagged_on=today, flagged_by=by)
            else:
                item.update(flagged=False, flag_note="")
            self._save(self.reviews_path, "reviews", sorted(reviews.values(), key=lambda r: r["rule_id"]))
            token = self._remember("reviews", rule["id"], previous, item, undoable)
            view = self.review_view(rule, item)
            return {"review": view, "undo": token} if undoable else view

    @staticmethod
    def _load(path, key):
        return ((yaml.safe_load(path.read_text()) or {}).get(key) or []) if path.exists() else []

    @staticmethod
    def _save(path, key, items):
        tmp = path.with_suffix(".yaml.tmp")
        tmp.write_text(yaml.safe_dump({key: items}, sort_keys=False, allow_unicode=True, width=100))
        os.replace(tmp, path)

    # -- writing ---------------------------------------------------------------------------------
    def add_comment(self, target, text, author, finding_key=None):
        with self.lock:
            comments = self.comments()
            number = 1 + max([int(c["id"][1:]) for c in comments], default=0)
            comment = {"id": f"c{number:04d}", "target": target, "author": author, "created": now(), "status": "open", "text": text}
            if finding_key:
                comment["finding_key"] = finding_key
            self._save(self.comments_path, "comments", comments + [comment])
            return comment

    def set_comment_status(self, comment_id, status):
        with self.lock:
            comments = self.comments()
            for comment in comments:
                if comment["id"] == comment_id:
                    comment["status"] = status
                    self._save(self.comments_path, "comments", comments)
                    return comment
            return None

    def decide(self, key, decision, note, by, undoable=False):
        with self.lock:
            rows = self._load(self.decisions_path, "decisions")
            previous = next((d for d in rows if d["key"] == key), None)
            decisions = [d for d in rows if d["key"] != key]
            record = {"key": key, "decision": decision, "note": note, "by": by, "at": now()}
            if decision != "open":
                decisions.append(record)
            self._save(self.decisions_path, "decisions", decisions)
            token = self._remember("decisions", key, previous, record if decision != "open" else None, undoable)
            return {"finding": record, "undo": token} if undoable else record

    def _remember(self, collection, key, previous, saved, undoable):
        slot = (collection, key)
        self.undo_entries.pop(slot, None)
        if undoable:
            token = secrets.token_urlsafe(20)
            self.undo_entries[slot] = (token, previous, saved)
            return token

    def undo(self, collection, key, token, rule=None):
        """Restore exactly one record, provided it still matches the decision being undone."""
        with self.lock:
            slot = (collection, key)
            entry = self.undo_entries.get(slot)
            if not entry or token != entry[0]:
                return None
            _, previous, saved = entry
            path, field = (self.reviews_path, "rule_id") if collection == "reviews" else (self.decisions_path, "key")
            rows = self._load(path, collection)
            if next((row for row in rows if row[field] == key), None) != saved:
                return None
            rows = [row for row in rows if row[field] != key]
            if previous is not None:
                rows.append(previous)
            if collection == "reviews":
                rows.sort(key=lambda row: row[field])
            self._save(path, collection, rows)
            del self.undo_entries[slot]
            if collection == "reviews":
                return {"review": self.review_view(rule, previous)}
            return {"finding": previous or {"key": key, "decision": "open", "note": ""}}


def make_handler(store):
    class Handler(BaseHTTPRequestHandler):
        def _send(self, status, body, content_type="application/json"):
            data = body.encode() if isinstance(body, str) else json.dumps(body).encode()
            self.send_response(status)
            self.send_header("Content-Type", f"{content_type}; charset=utf-8")
            self.send_header("Content-Length", str(len(data)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(data)

        def do_GET(self):
            if self.path in ("/review-mode.css", "/review-mode.js"):
                asset = Path(__file__).with_name(self.path[1:])
                return self._send(200, asset.read_text(), "text/css" if asset.suffix == ".css" else "text/javascript")
            if self.path in ("/", "/index.html"):
                return self._send(200, PAGE, "text/html")
            if self.path == "/api/data":
                try:
                    tree, rules, dimensions = store.tree()
                    reviews = validate.load_reviews(store.reviews_path)
                    for rule in rules:
                        rule["review"] = store.review_view(rule, reviews.get(rule["id"]))
                    meta ={r["id"]: r["title"] for r in rules if r["dimension"] == "META"} | {"STRUCTURE": "Record structure"}
                    return self._send(200, {
                        "version": (store.root / "standard" / "VERSION").read_text().strip(), "dimensions": dimensions, "rules": rules,
                        "comments": store.comments(), "findings": store.findings(tree, rules), "meta": meta,
                        "matrix": store.matrix(), "default_author": default_author(),
                        "review_interval_days": validate.REVIEW_INTERVAL_DAYS})
                except (OSError, yaml.YAMLError, KeyError) as exc:
                    return self._send(500, {"error": f"Could not read the rule files: {exc}"})
            self._send(404, {"error": "Not found"})

        def do_POST(self):
            # Only accept JSON sent by the page itself; blocks cross-site form posts to localhost.
            if self.headers.get("Content-Type", "").split(";")[0] != "application/json":
                return self._send(415, {"error": "Send JSON"})
            try:
                length = int(self.headers.get("Content-Length", 0))
                body = json.loads(self.rfile.read(min(length, 65536)) or b"{}")
            except (ValueError, json.JSONDecodeError):
                return self._send(400, {"error": "Invalid JSON"})
            if not isinstance(body, dict):
                return self._send(400, {"error": "Invalid JSON"})
            author = str(body.get("author") or body.get("by") or "").strip()[:80] or default_author()
            undoable = body.get("undoable") is True

            if self.path == "/api/undo":
                collection, key = body.get("collection"), body.get("key")
                if collection not in ("reviews", "decisions") or not isinstance(key, str):
                    return self._send(400, {"error": "Unknown decision"})
                rule = None
                if collection == "reviews":
                    rule = next((r for r in store.tree()[1] if r["id"] == key), None)
                    if not rule:
                        return self._send(404, {"error": "No such rule"})
                restored = store.undo(collection, key, body.get("token"), rule)
                return self._send(200, restored) if restored else self._send(409, {"error": "This decision has changed or its undo has expired. Reopen the Rule Manager to refresh."})

            if self.path == "/api/comments":
                target, text = str(body.get("target", "")), str(body.get("text", "")).strip()
                if not text or len(text) > MAX_TEXT:
                    return self._send(400, {"error": f"A comment needs 1 to {MAX_TEXT} characters"})
                if target not in store.targets():
                    return self._send(400, {"error": f"Unknown rule or group: {target}"})
                finding_key = body.get("finding_key")
                if finding_key is not None:
                    tree, rules, _ = store.tree()
                    if not any(f["key"] == finding_key and f["target"] == target for f in store.findings(tree, rules)):
                        return self._send(400, {"error": "No such finding on this rule"})
                return self._send(201, store.add_comment(target, text, author, finding_key))

            match = re.fullmatch(r"/api/comments/(c\d+)", self.path)
            if match:
                if body.get("status") not in ("open", "resolved"):
                    return self._send(400, {"error": "Status must be open or resolved"})
                comment = store.set_comment_status(match[1], body["status"])
                return self._send(200, comment) if comment else self._send(404, {"error": "No such comment"})

            if self.path == "/api/reviews":
                action, note = body.get("action"), str(body.get("note", "")).strip()[:MAX_TEXT]
                if action not in ("bless", "flag", "unflag"):
                    return self._send(400, {"error": "Action must be bless, flag, or unflag"})
                by_id = {r["id"]: r for r in store.tree()[1]}
                ids = body.get("rule_ids")
                if isinstance(ids, list):   # bulk: bless or flag several rules in one request
                    if not ids or any(i not in by_id for i in ids):
                        return self._send(400, {"error": "Unknown rule in the list"})
                    return self._send(200, {"reviews": {i: store.review(by_id[i], action, note, author) for i in ids}})
                rule = by_id.get(body.get("rule_id"))
                if not rule:
                    return self._send(400, {"error": "No such rule"})
                if action == "bless" and "fingerprint" in body and body["fingerprint"] != validate.fingerprint(rule):
                    return self._send(409, {"error": "This rule was edited. Reload to review its current text."})
                return self._send(200, store.review(rule, action, note, author, undoable))

            if self.path == "/api/decisions":
                key, decision, note = str(body.get("key", "")), body.get("decision"), str(body.get("note", "")).strip()[:MAX_TEXT]
                if decision not in DECISIONS:
                    return self._send(400, {"error": "Decision must be open, accepted, or dismissed"})
                tree, rules, _ = store.tree()
                known = {f["key"] for f in store.findings(tree, rules)}
                keys = body.get("keys")
                if isinstance(keys, list):   # bulk: one decision for several findings
                    if not keys or any(k not in known for k in keys):
                        return self._send(400, {"error": "Unknown finding in the list; reload the page"})
                    return self._send(200, {"decided": [store.decide(k, decision, note, author) for k in keys]})
                if key not in known:
                    return self._send(400, {"error": "No such finding; reload the page"})
                return self._send(200, store.decide(key, decision, note, author, undoable))
            self._send(404, {"error": "Not found"})

        def log_message(self, *args):
            pass

    return Handler


def make_server(port=8765, store=None):
    return ThreadingHTTPServer(("127.0.0.1", port), make_handler(store or Store()))


def main():
    parser = argparse.ArgumentParser(description="Rule Manager: browse rules, review problems, comment.")
    parser.add_argument("--port", type=int, default=8765)
    args = parser.parse_args()
    server = make_server(args.port)
    print(f"Rule Manager at http://127.0.0.1:{args.port}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print()


if __name__ == "__main__":
    main()
