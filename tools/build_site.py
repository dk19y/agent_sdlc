#!/usr/bin/env python3
"""Build site/index.html, the standards page: for a tier and a kind of app, the things that
are produced, the flow that produces them, who owns what, and the rules.

Reads standard/flow/documents.yaml, standard/flow/tags.yaml and site/engineering (run build_catalog.py, then build_browser.py, first;
the rules view is the catalog browser, carried inside this page). The instructions on
the page are assembled by plain string templates from the tier, the kind of change, the autonomy
level, the prescription level and the agent; no model is involved.

Run from the repo root: python3 tools/build_site.py
"""
import json
import re
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
CATALOG = ROOT / "site" / "engineering"
OUT = ROOT / "site" / "index.html"

# The flow has code for exactly these four autonomy levels; their wording is in documents.yaml.
LEVELS = ["investigate", "draft", "merge_on_green", "unattended"]

# Rules quoted on the page, by their former identifier.
QUOTED = ["AI_AUTONOMY_005", "AI_AUTONOMY_002", "AI_AUTONOMY_003", "AI_REVIEW_001", "AI_REVIEW_002", "AI_WORKFLOW_001",
          "AI_ROLES_001", "AI_ROLES_002", "COLLABORATION_HANDOFFS_001", "DESIGN_MOCKS_001", "DOCS_TRACEABILITY_004",
          "RELEASE_BRANCHING_001", "RELEASE_BRANCHING_002", "RELEASE_BRANCHING_003", "RELEASE_BRANCHING_004",
          "RELEASE_BRANCHING_008", "RELEASE_BRANCHING_009", "RELEASE_TAGGING_001", "RELEASE_TAGGING_004",
          "RELEASE_TAGGING_005", "RELEASE_TAGGING_006", "RELEASE_TAGGING_003", "RELEASE_DEPLOYMENT_001", "RELEASE_DEPLOYMENT_003"]

PAGE = r"""<!doctype html>
<html lang="en">
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Engineering standards</title>
<style>
  /* Design language: white paper, near-black ink, hairlines, one accent. The accent means
     one thing only: a person decides here. Numbers and codes are set in mono. 8px rhythm. */
  :root { --ink: #0c0c0d; --text: #2b2b30; --muted: #77777d; --faint: #a9a9ae; --line: #e8e8eb; --wash: #f6f6f7; --accent: #d4351c;
    --sans: -apple-system, BlinkMacSystemFont, "Inter", "Helvetica Neue", Arial, sans-serif; --mono: "SF Mono", ui-monospace, Menlo, Consolas, monospace }
  * { box-sizing: border-box }
  body { margin: 0; background: #fff; color: var(--text); font: 15px/1.6 var(--sans); -webkit-font-smoothing: antialiased }
  button, select, input { font: inherit; color: inherit }
  :focus-visible { outline: 2px solid var(--ink); outline-offset: 2px }
  .muted { color: var(--muted) }
  .label { font-size: 11px; letter-spacing: .09em; text-transform: uppercase; color: var(--muted) }
  .num { font-family: var(--mono); font-size: 12.5px; font-variant-numeric: tabular-nums }

  .top { position: sticky; top: 0; z-index: 5; background: rgba(255, 255, 255, .94); backdrop-filter: blur(8px); border-bottom: 1px solid var(--line) }
  .bar { display: flex; flex-wrap: wrap; align-items: center; gap: 12px 32px; max-width: 1440px; margin: 0 auto; padding: 14px 32px }
  .brand { color: var(--ink); font-size: 15px; font-weight: 650; letter-spacing: -.005em; white-space: nowrap }
  .brand span { font-family: var(--mono); font-size: 11.5px; font-weight: 400; color: var(--muted); margin-left: 8px }
  .tiers { display: inline-flex; border: 1px solid var(--ink) }
  .tiers button { background: #fff; border: 0; border-left: 1px solid var(--ink); padding: 6px 14px; cursor: pointer; color: var(--ink); white-space: nowrap; transition: background .12s }
  .tiers button:first-child { border-left: 0 }
  .tiers button i { font: 12px var(--mono); font-style: normal; margin-right: 7px; color: var(--muted) }
  .tiers button:hover { background: var(--wash) }
  .tiers button[aria-pressed=true] { background: var(--ink); color: #fff }
  .tiers button[aria-pressed=true] i { color: #fff; opacity: .7 }
  .bar.req .has { margin-left: 0; gap: 6px }
  .has button[disabled] { opacity: .5; cursor: default; background: #fff; color: var(--ink); border-style: dashed }
  .bar.req { position: relative; gap: 8px 12px; align-items: center }
  .has button .x { margin-left: 7px; opacity: .55 }
  .has button:hover .x { opacity: 1 }
  .has .none { color: var(--muted); font-size: 13.5px }
  .picker summary { list-style: none; cursor: pointer; color: var(--muted); font-size: 13.5px; border: 1px dashed var(--faint); border-radius: 999px; padding: 3px 12px }
  .picker summary::-webkit-details-marker { display: none }
  .picker summary::before { content: "+ " }
  .picker summary:hover, .picker[open] summary { color: var(--ink); border-color: var(--ink) }
  .panel { position: absolute; left: 32px; right: 32px; top: calc(100% + 1px); max-width: 980px; background: #fff; border: 1px solid var(--ink); padding: 22px 24px 18px; display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 8px 32px; z-index: 10 }
  .panel h3 { margin: 0 0 2px; font-size: 13.5px; color: var(--ink) }
  .panel h3 + p { margin: 0 0 10px; font-size: 12.5px; color: var(--muted) }
  .panel button { display: grid; grid-template-columns: 22px minmax(0, 1fr) 14px; align-items: start; width: 100%; text-align: left; background: none; border: 0; border-top: 1px solid var(--line); padding: 8px 0; cursor: pointer; color: var(--text) }
  .panel button b { display: block; font-weight: 500; color: var(--ink) }
  .panel button small { display: block; color: var(--muted); font-size: 12.5px; line-height: 1.4 }
  .panel button svg.ic { margin-top: 3px }
  .panel button::after { content: ""; width: 9px; height: 9px; border: 1px solid var(--faint); border-radius: 50%; margin-top: 6px }
  .panel button[aria-pressed=true]::after { background: var(--ink); border-color: var(--ink) }
  .panel button[aria-pressed=true] b { font-weight: 650 }
  .panel button[disabled] { cursor: default } .panel button[disabled]::after { background: var(--faint); border-color: var(--faint) }
  .panel button:hover:not([disabled]) b { text-decoration: underline }
  @media (max-width: 760px) { .panel { grid-template-columns: 1fr; left: 16px; right: 16px; max-height: 70vh; overflow: auto } }
  .warn { margin-left: auto; color: var(--ink); font-weight: 600; font-size: 13px }
  .reg { display: grid; grid-template-columns: 190px minmax(0, 1fr) minmax(0, 1.2fr); gap: 0 24px; padding: 12px 0; border-bottom: 1px solid var(--line) }
  .reg b { color: var(--ink); font-weight: 600 } .reg ul { margin: 0; max-width: none } .reg .num { color: var(--muted) }
  @media (max-width: 900px) { .reg { grid-template-columns: 1fr } }
  .mx { display: grid; grid-template-columns: 210px repeat(4, minmax(0, 1fr)); gap: 3px; margin-bottom: 3px }
  .mx.head { margin: 0 0 6px } .mx.head span { padding: 0 8px } .mx.head .now { color: var(--ink); font-weight: 600 }
  .mx .tg { display: grid; grid-template-columns: 22px minmax(0, 1fr); align-items: start; text-align: left; background: none; border: 0; border-left: 2px solid transparent; padding: 8px 8px 8px 10px; cursor: pointer; color: var(--muted) }
  .mx .tg b { display: block; font-weight: 500 } .mx .tg small { display: block; font-size: 12px; line-height: 1.4 }
  .mx .tg svg.ic { margin-top: 3px }
  .mx.on .tg { border-left-color: var(--ink); color: var(--ink) } .mx.on .tg b { font-weight: 650 }
  .mx .tg:hover:not([disabled]) b { text-decoration: underline } .mx .tg[disabled] { cursor: default }
  .cell { min-height: 58px; padding: 7px 8px; background: var(--wash); display: flex; flex-wrap: wrap; align-content: flex-start; gap: 4px 5px; outline: 1px solid var(--line); outline-offset: -1px }
  .cell.now { outline: 1.5px solid var(--ink); outline-offset: -1.5px }
  .cell .num { flex-basis: 100%; color: var(--ink); font-weight: 400 }
  .cell.dark .num { color: #fff }
  .cell i { font-style: normal; font-size: 12px; line-height: 1.35; background: #fff; border: 1px solid var(--ink); padding: 0 6px; color: var(--ink) }
  .cell i.g { border-style: dashed }
  .cell.no { background: repeating-linear-gradient(135deg, #fff 0 6px, var(--wash) 6px 12px); color: var(--muted); font-size: 12px; align-content: center; justify-content: center }
  .mx:not(.on) .cell { opacity: .55 }
  .mxkey { display: flex; flex-wrap: wrap; gap: 6px 22px; color: var(--muted); font-size: 13px; margin: 0 0 8px; max-width: none }
  .mxkey i { font-style: normal; border: 1px solid var(--ink); padding: 0 6px; color: var(--ink); font-size: 12px; margin-right: 6px } .mxkey i.g { border-style: dashed }
  .mxkey b { display: inline-block; width: 28px; height: 12px; vertical-align: -1px; margin-right: 6px; background: linear-gradient(90deg, var(--wash), var(--ink)) }
  @media (max-width: 900px) { .mx { grid-template-columns: 1fr 1fr 1fr 1fr } .mx .mxl, .mx.head span:first-child { grid-column: 1 / -1 } }
  svg .watch { fill: none; stroke: var(--ink); stroke-width: 1; stroke-dasharray: 4 3 }
  .auto { margin-left: auto; display: flex; align-items: baseline; gap: 10px; white-space: nowrap }
  .has { margin-left: auto; display: flex; flex-wrap: wrap; align-items: center; gap: 6px }
  .has .label { margin-right: 6px }
  .has button { background: #fff; border: 1px solid var(--line); border-radius: 999px; padding: 3px 11px 3px 9px; cursor: pointer; color: var(--muted); font-size: 13.5px; transition: border-color .12s, color .12s }
  .has button:hover { border-color: var(--faint) }
  .has button[aria-pressed=true] { border-color: var(--ink); background: var(--ink); color: #fff }

  /* The first row is the project; the second is one request made of it. */
  .bar.req { border-top: 1px solid var(--line); padding-top: 9px; padding-bottom: 9px; gap: 8px 28px }
  .bar.req input { flex: 1; min-width: 120px; max-width: none; font-size: 15px; border-bottom-color: transparent }
  .bar.req input:hover, .bar.req input:focus { border-bottom-color: var(--ink) }
  .bar.req label { display: flex; align-items: baseline; gap: 10px; white-space: nowrap }
  .bar.req select { font-weight: 600 }
  @media (max-width: 860px) { .bar.req { flex-wrap: wrap } .bar.req input { flex-basis: 100% } }
  svg.ic { display: inline-block; min-width: 0; margin: 0 6px 0 0; width: 15px; height: 15px; fill: none; stroke: currentColor; stroke-width: 1.6; stroke-linecap: round; stroke-linejoin: round; vertical-align: -2.5px }
  .seg { display: inline-flex; border: 1px solid var(--line); border-radius: 999px; padding: 2px }
  .seg button { background: none; border: 0; border-radius: 999px; padding: 4px 9px; cursor: pointer; color: var(--muted); font-size: 13.5px; white-space: nowrap; transition: color .12s }
  .seg button svg.ic { margin: 0 }
  .seg button span { display: none; margin-left: 6px }
  .seg button:hover { color: var(--ink) }
  .seg button[aria-pressed=true] { background: var(--ink); color: #fff; padding: 4px 12px }
  .seg button[aria-pressed=true] span { display: inline }
  /* Studio: editing needs the site server; without it the edit links are hidden. */
  .live { display: none } body.studio .live { display: revert } body.studio span.live, body.studio button.live { display: inline }
  .lnk { background: none; border: 0; padding: 0; font: inherit; font-size: 12.5px; color: var(--muted); text-decoration: underline; text-underline-offset: 2px; cursor: pointer }
  .lnk:hover { color: var(--ink) }
  .mxl { position: relative } .mxl > .lnk { position: absolute; right: 8px; top: 9px; z-index: 1; opacity: 0 } .mx:hover .mxl > .lnk, .mxl > .lnk:focus { opacity: 1 }
  .fn { display: inline-block; margin: 0 18px 6px 0; color: var(--ink) } .fn .lnk { margin-left: 6px }
  .drawer { position: fixed; top: 0; right: 0; bottom: 0; width: min(480px, 100vw); background: #fff; border-left: 1px solid var(--ink); z-index: 30; display: flex; flex-direction: column }
  .drawer header { display: flex; align-items: center; justify-content: space-between; padding: 16px 22px; border-bottom: 1px solid var(--line) } .drawer header b { color: var(--ink); font-size: 15px }
  .drawer form { flex: 1; overflow: auto; padding: 18px 22px; display: flex; flex-direction: column; gap: 14px }
  .drawer label { display: flex; flex-direction: column; gap: 4px } .drawer label > span { font-size: 11px; letter-spacing: .09em; text-transform: uppercase; color: var(--muted) }
  .drawer label.check { flex-direction: row; align-items: center; gap: 8px } .drawer label.check > span { text-transform: none; letter-spacing: 0; font-size: 14px; color: var(--text) }
  .drawer input[type=text], .drawer textarea, .drawer select { font: inherit; font-weight: 400; max-width: none; width: 100%; border: 1px solid var(--line); border-radius: 0; padding: 6px 8px; background: #fff; field-sizing: fixed }
  .drawer textarea { min-height: 64px; resize: vertical; line-height: 1.45 } .drawer textarea.code { font: 12.5px/1.5 var(--mono); min-height: 120px }
  .drawer input:focus, .drawer textarea:focus, .drawer select:focus { outline: none; border-color: var(--ink) }
  .drawer .many { display: flex; flex-wrap: wrap; gap: 4px 14px } .drawer .many label { flex-direction: row; align-items: center; gap: 5px } .drawer .many span { text-transform: none; letter-spacing: 0; font-size: 13.5px; color: var(--text) }
  .drawer .rowset { display: flex; flex-direction: column; gap: 8px } .drawer .r { display: grid; grid-template-columns: 62px 96px minmax(0, 1fr) 22px; gap: 6px; padding-bottom: 8px; border-bottom: 1px solid var(--line) }
  .drawer .r input[type=text]:nth-of-type(n) { grid-column: 1 / -1 } .drawer .r .v { grid-column: 3 / 4 !important }
  .drawer .r button { background: none; border: 0; cursor: pointer; color: var(--muted); padding: 0 }
  .drawer footer { display: flex; align-items: center; gap: 10px; padding: 14px 22px; border-top: 1px solid var(--line) } .drawer footer .sp { flex: 1 }
  .drawer footer button, .drawer header button { font: inherit; background: #fff; border: 1px solid var(--line); border-radius: 4px; padding: 4px 14px; cursor: pointer }
  .drawer footer .go { background: var(--ink); border-color: var(--ink); color: #fff } .drawer footer .del { color: var(--muted) }
  .drawer .err { color: var(--ink); font-weight: 600; font-size: 13.5px; margin: 0; padding: 0 22px 12px; max-width: none }
  /* Comments: point at a place, say something. */
  .cmt { background: #fff; border: 1px solid var(--line); border-radius: 999px; padding: 4px 12px; cursor: pointer; color: var(--muted); font-size: 13.5px; white-space: nowrap }
  .cmt svg.ic { margin-right: 6px } .cmt .num { margin-left: 6px; color: var(--ink) } .cmt .num:empty { display: none }
  .cmt:hover { color: var(--ink); border-color: var(--faint) }
  .cmt[aria-pressed=true] { background: var(--ink); border-color: var(--ink); color: #fff } .cmt[aria-pressed=true] .num { color: #fff }
  body.commenting, body.commenting * { cursor: crosshair !important }
  body.commenting iframe { pointer-events: none }
  #hl { position: absolute; z-index: 20; pointer-events: none; outline: 2px solid var(--ink); outline-offset: 2px; background: rgba(12, 12, 13, .04) }
  #pins { position: absolute; left: 0; top: 0; z-index: 21 }
  .pin { position: absolute; transform: translate(-50%, -50%); width: 22px; height: 22px; border-radius: 50%; border: 2px solid #fff; background: var(--ink); color: #fff; font: 11px var(--mono); padding: 0; cursor: pointer !important }
  .cform { position: absolute; z-index: 22; width: 320px; background: #fff; border: 1px solid var(--ink); padding: 12px; font-size: 13.5px }
  .cform, .cform * { cursor: auto !important } .cform button { cursor: pointer !important }
  .cform p { margin: 0 0 8px; max-width: none } .cform .on { color: var(--muted); font-size: 12.5px; overflow: hidden; text-overflow: ellipsis; white-space: nowrap }
  .cform textarea { width: 100%; min-height: 84px; font: inherit; border: 1px solid var(--line); padding: 8px; resize: vertical } .cform textarea:focus { outline: none; border-color: var(--ink) }
  .cform .acts { display: flex; gap: 8px; margin-top: 8px; justify-content: flex-end }
  .cform .acts button { font: inherit; background: #fff; border: 1px solid var(--line); border-radius: 4px; padding: 3px 12px } .cform .acts button.go { background: var(--ink); color: #fff; border-color: var(--ink) }
  .shell { display: grid; grid-template-columns: 216px minmax(0, 1fr); max-width: 1440px; margin: 0 auto }
  nav { position: sticky; top: 100px; align-self: start; padding: 40px 0 0 32px }
  nav button { display: flex; align-items: baseline; width: 100%; background: none; border: 0; border-left: 2px solid transparent; padding: 7px 16px 7px 12px; margin-left: -14px; cursor: pointer; color: var(--muted); text-align: left; transition: color .12s }
  nav button:hover { color: var(--ink) }
  nav button[aria-pressed=true] { color: var(--ink); font-weight: 600; border-left-color: var(--ink) }
  nav button .n { font: 11.5px var(--mono); color: var(--faint); width: 26px; font-weight: 400 }
  nav button .c { margin-left: auto; font: 12px var(--mono); color: var(--muted); font-weight: 400 }
  main { padding: 40px 32px 120px 24px; min-width: 0 }
  .lede { font-size: 26px; line-height: 1.3; letter-spacing: -.015em; color: var(--ink); font-weight: 600; margin: 0 0 6px; max-width: 30em; text-wrap: balance }
  .sub { color: var(--muted); margin: 0 0 32px; max-width: 46em }
  h2 { font-size: 17px; color: var(--ink); margin: 56px 0 10px; letter-spacing: -.005em }
  p { margin: 0 0 12px; max-width: 46em }
  @media (max-width: 860px) {
    .bar { padding: 12px 16px } .has { margin-left: 0 } .shell { grid-template-columns: 1fr }
    nav { position: static; display: flex; gap: 4px; padding: 12px 16px 0; overflow-x: auto; border-bottom: 1px solid var(--line) }
    nav button { width: auto; margin: 0; border-left: 0; border-bottom: 2px solid transparent; padding: 6px 10px; white-space: nowrap }
    nav button[aria-pressed=true] { border-bottom-color: var(--ink) } nav button .n { display: none } nav button .c { margin-left: 8px }
    main { padding: 28px 16px 96px } .lede { font-size: 21px }
  }

  select, input[type=text] { font-weight: 600; color: var(--ink); border: 0; border-bottom: 1px solid var(--ink); background: none; border-radius: 0; padding: 1px 2px }
  select { field-sizing: content; cursor: pointer }
  input[type=text] { width: 100%; max-width: 30em; font-size: 17px }

  .row { display: grid; grid-template-columns: 168px minmax(0, 1fr) 176px 176px 56px 16px; gap: 0 20px; align-items: baseline; padding: 11px 0; border-bottom: 1px solid var(--line) }
  .row.head { padding: 0 0 8px; border-bottom-color: var(--ink) }
  .row.head span:nth-child(5) { text-align: right }
  summary.row { cursor: pointer; list-style: none; transition: background .12s }
  summary.row::-webkit-details-marker { display: none }
  summary.row:hover { background: var(--wash); box-shadow: -12px 0 0 var(--wash), 12px 0 0 var(--wash) }
  summary.row b { color: var(--ink); font-weight: 600 }
  summary.row .num { text-align: right; color: var(--ink) }
  summary.row .tag { justify-self: end; font-size: 11px; letter-spacing: .06em; text-transform: uppercase; color: var(--muted); border: 1px solid var(--line); border-radius: 3px; padding: 0 5px }
  summary.row::after { content: "+"; color: var(--faint); font-family: var(--mono) }
  details[open] > summary.row::after { content: "\2212" }
  details[open] > summary.row { border-bottom-color: transparent }
  .thing > div { display: grid; grid-template-columns: minmax(0, 1fr) minmax(0, 1fr); gap: 8px 40px; padding: 6px 0 28px 188px; border-bottom: 1px solid var(--line) }
  .thing dl { margin: 0; display: grid; grid-template-columns: 76px minmax(0, 1fr); gap: 6px 12px; align-content: start }
  .thing dt { color: var(--muted) } .thing dd { margin: 0 }
  .thing ul { margin: 6px 0 0; padding-left: 18px; columns: 1 } .thing li { margin-bottom: 3px }
  @media (max-width: 1000px) { .row { grid-template-columns: minmax(0, 1fr) 56px 16px } .row > span:nth-child(2), .row > span:nth-child(3), .row > span:nth-child(4) { display: none } .thing > div { grid-template-columns: 1fr; padding-left: 0 } }

  .scroll { overflow-x: auto }
  .scroll svg { display: block; min-width: 900px; width: 100%; height: auto; margin: 16px 0 8px; font-family: var(--sans) }
  svg text { fill: var(--ink); font-size: 11px }
  svg .lane { fill: var(--ink); font-size: 11.5px; font-weight: 600 }
  svg .kind, svg .small { fill: var(--muted); font-size: 9.5px }
  svg .rule { stroke: var(--line); stroke-width: 1 }
  svg .box { fill: #fff; stroke: var(--ink); stroke-width: 1 }
  svg text.on { fill: #fff; font-weight: 600 }
  svg .edge { fill: none; stroke: var(--ink); stroke-width: 1 }
  svg path.no { fill: none; stroke: var(--ink); stroke-width: 1; stroke-dasharray: 3 3 }
  svg path.no.human { stroke: var(--accent) } svg text.no.human { fill: var(--accent) }
  svg .gate.script { fill: var(--ink) } svg .gate.judge { fill: #66666d } svg .gate.human { fill: var(--accent) }
  .key i.s { background: var(--ink) } .key i.j { background: #66666d; border-color: #66666d }
  .key i.d { border-style: dashed; height: 0; border-width: 1px 0 0; vertical-align: 3px }
  svg .back { fill: none; stroke: var(--muted); stroke-width: 1; stroke-dasharray: 3 3 }
  svg .git { fill: none; stroke: var(--ink); stroke-width: 1.5 }
  .key { display: flex; flex-wrap: wrap; gap: 6px 22px; color: var(--muted); font-size: 13px; margin: 0 0 4px; max-width: none }
  .key i { display: inline-block; width: 14px; height: 10px; margin-right: 6px; border: 1px solid var(--ink); vertical-align: -1px }
  .key i.p { background: var(--accent); border-color: var(--accent) }

  table { border-collapse: collapse; width: 100%; margin: 14px 0 6px }
  th, td { text-align: left; vertical-align: top; padding: 10px 20px 10px 0; border-bottom: 1px solid var(--line) }
  th { font-size: 11px; letter-spacing: .09em; text-transform: uppercase; color: var(--muted); font-weight: 400; border-bottom-color: var(--ink); padding-top: 0 }
  td:first-child { color: var(--ink); font-weight: 600; white-space: nowrap }
  .codebox { position: relative; margin: 12px 0 8px }
  pre { background: var(--wash); border-radius: 4px; padding: 20px 22px; margin: 0; white-space: pre-wrap; font: 12.5px/1.6 var(--mono); color: var(--ink) }
  .codebox button { position: absolute; top: 10px; right: 10px; background: #fff; border: 1px solid var(--line); border-radius: 4px; padding: 3px 10px; font-size: 12.5px; cursor: pointer; color: var(--muted) }
  .codebox button:hover { color: var(--ink); border-color: var(--faint) }
  ul { margin: 0 0 12px; padding-left: 20px; max-width: 46em }
  li { margin-bottom: 5px }
  code { font: 12.5px var(--mono); background: var(--wash); padding: 1px 4px; border-radius: 3px }
  iframe { width: 100%; height: 80vh; border: 0; display: block }
</style>
<div class="top">
  <div class="bar">
    <span class="brand">Engineering standards<span id="version"></span></span>
    <div class="tiers" id="tiers" role="group" aria-label="Tier"></div>
    <div class="auto"><span class="label">Autonomy</span><div class="seg" id="auto" role="group" aria-label="Autonomy"></div></div>
    <button type="button" class="cmt" id="cmt" aria-pressed="false" title="Point at something on the page and comment on it">Comment<span class="num" id="cmtn"></span></button>
  </div>
  <div class="bar req">
    <span class="label">Tags</span>
    <div class="has" id="has" role="group" aria-label="Tags that are on"></div>
    <details class="picker" id="picker"><summary>Add</summary><div class="panel" id="panel"></div></details>
    <span class="warn" id="warn" hidden></span>
  </div>
</div>
<div class="shell">
  <nav id="nav" aria-label="Views"></nav>
  <main>
    <section id="v-things">
      <p class="lede" data-say></p>
      <p class="sub" id="thingslegend"></p>
      <div id="things"></div>
      <p class="muted" id="later" style="margin-top:16px;max-width:none"></p>
      <p class="live"><button type="button" class="lnk" data-new="documents">New thing</button></p>
      <div id="gates"></div>
    </section>

    <section id="v-flow" hidden>
      <p class="lede" data-say></p>
      <p class="sub" id="note"></p>
      <p><span class="label">Request</span><br><input type="text" id="line" value="Build a markdown editor." aria-label="Your one line"></p>
      <p class="muted" id="specify"></p>
      <h2>Development: from one line to main</h2>
      <p class="key" id="legend"></p>
      <div class="scroll" id="dev"></div>
      <ul id="devrules"></ul>

      <h2>Release: from main to a version</h2>
      <div class="scroll" id="rel"></div>
      <ul id="relrules"></ul>

      <h2>Instructions sent to the <select id="agent" aria-label="Agent"></select></h2>
      <p class="muted">Assembled by a script from the tier, the autonomy level, the tags and the catalog. No model writes this.</p>
      <div class="codebox"><button id="copy" type="button">Copy</button><pre id="prompt"></pre></div>
    </section>

    <section id="v-roles" hidden>
      <p class="lede" data-say></p>
      <p class="sub">One owner for each part, and no agent checks its own work.</p>
      <h2>Who owns what</h2>
      <div class="scroll"><table id="roles"></table></div>
      <p class="live"><button type="button" class="lnk" data-new="roles">New role</button></p>
      <h2>Functions</h2>
      <p class="sub">An agent is a role in a function.</p>
      <p id="functions" style="max-width:none"></p>
      <p class="live"><button type="button" class="lnk" data-new="functions">New function</button></p>
      <h2>Autonomy levels</h2>
      <div class="scroll"><table id="levels"></table></div>
      <h2 id="agentshead"></h2>
      <div class="scroll"><table id="agents"></table></div>
      <h2>The rules behind this</h2>
      <ul id="rolerules"></ul>
    </section>

    <section id="v-tags" hidden>
      <p class="lede">Everything else that is true of the system.</p>
      <p class="live"><button type="button" class="lnk" data-new="groups">New group</button></p>
      <p class="sub">Tier and autonomy are fixed. Tags are the open dimension: each is defined before it is used, and says what it brings at each tier. A row is a tag; a column is a tier; a cell shows what starts there.</p>
      <p class="mxkey"><span><b></b>The tag's own rules that start at this tier</span><span><i>Thing</i>A thing to produce</span><span><i class="g">Gate</i>A gate or an observer</span><span>Hover for the source. Click a tag to turn it on.</span></p>
      <div id="registry"></div>
    </section>

    <section id="v-rules" hidden><iframe id="rules" title="Rules"></iframe></section>
  </main>
</div>
<div id="hl" hidden></div>
<div id="pins"></div>
<script type="application/json" id="browser">__BROWSER__</script>
<script type="application/json" id="data">__DATA__</script>
<script>
const D = JSON.parse(document.getElementById('data').textContent);
const $ = id => document.getElementById(id);
const esc = s => String(s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
const Q = D.quoted, ISSUE = 42;
const state = { tier: 1, tags: new Set(['web-app']), view: 'things', auto: 1, rx: 4, agent: 'builder|development' };
const TAGS = D.tags;
// The tags that are on: those chosen, and every tag one of them implies.
function active() {
  const on = new Set(), add = k => { if (!on.has(k)) { on.add(k); (TAGS[k].implies || []).forEach(add); } };
  state.tags.forEach(add);
  return on;
}
const implied = k => !state.tags.has(k) && active().has(k);
// Agents always build it, so the rules about working with agents always apply.
const rulePacks = () => ['ai'].concat(...[...active()].map(k => TAGS[k].packs || []));
const has = r => r.pack === 'base' || rulePacks().includes(r.pack);
// What the tags that are on bring at this tier: things, declared gates, observers.
const brought = kind => [...active()].flatMap(k => (TAGS[k].brings || []).filter(b => kind in b && b.from <= state.tier).map(b => ({ ...b, tag: k })));
const everBrought = k => Object.values(TAGS).some(t => (t.brings || []).some(b => b.thing === k));
const observers = () => [...new Set(brought('observer').map(b => b.observer))];
// Icons are Lucide's, inlined at build time from tools/icons.
const icon = name => `<svg class="ic" viewBox="0 0 24 24" aria-hidden="true">${D.icons[name]}</svg>`;
const level = () => D.autonomy[state.auto].key;
const checks = method => D.gate.filter(r => r.tier <= state.tier && has(r) && (r.method === 'test') === (method === 'script'));
const branch = () => ISSUE + '-' + $('line').value.trim().toLowerCase().replace(/^(build|make|add|fix|write)\s+(an?\s+|the\s+)?/, '').replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '').slice(0, 24);
// "Unattended merging is limited by the app's tier": at T2 and above a person merges.
const capped = () => state.tier >= 2 && state.auto >= 2;
// "Agents may draft design docs and ADRs; humans own the decision and approval" is a T2 rule.
const planGate = () => level() === 'draft' || state.tier >= 2;
const mergeGate = () => level() === 'draft' || capped();
const actor = s => D.roles[s.role].name + (s.fn ? ' (' + D.functions[s.fn].name + ')' : '');

// Which things the tags call for, and on what condition. A thing asked for outright beats
// one asked for on a condition. At T1 the maturity matrix also asks for design docs and ADRs
// for significant decisions.
function needs() {
  const need = {};
  for (const b of brought('thing')) need[b.thing] = b.thing in need && need[b.thing] === '' ? '' : (b.when || '');
  if (state.tier === 1) for (const k of ['design_doc', 'adr']) if (!(k in need)) need[k] = 'for any significant decision';
  return need;
}
// Things made at a later step than the plan: before the merge, or before a release.
const late = step => Object.keys(needs()).filter(k => D.docs[k].step === step);

// The flow as an ordered list of stages. A stage has an owner's row, two short lines for the
// chart, and the documents it produces. `same` stacks it in the previous stage's column.
function stages() {
  const T = state.tier, inv = level() === 'investigate', quiet = level() === 'unattended' && !capped(), need = needs(), s = [];
  const S = (role, a, b, o = {}) => s.push({ role, a, b, docs: [], ...o });
  const W = (role, fn, docs, o = {}) => S(role, D.docs[docs[0]].short, docs[1] ? D.docs[docs[1]].short : '', { fn, docs, ...o });
  // The Owner's decision has two exits: on, or back to whoever made the thing (`back` names the mark).
  const ask = (what, back) => { S('communicator', 'Asks', '', { docs: ['approval_request'] }); S('owner', 'Decides on', what, { kind: 'gate', gate: 'human', same: true, back }); };
  S('owner', 'One line', '', { kind: 'start', docs: ['request'] });
  if (!T) {
    S('builder', 'One paragraph', '', { docs: ['one_pager'], mark: 'plan' });
    if (inv) { S('owner', 'Reads', 'the report', { kind: 'start' }); return s; }
    if (planGate()) S('owner', 'Decides on', 'the paragraph', { kind: 'gate', gate: 'human', back: 'plan' });
    S('builder', 'Code', 'that runs', { docs: ['code'], mark: 'code' });
    S('builder', checks('script').length + ' checks', 'by script', { kind: 'gate', gate: 'script', back: 'code' });
    if (mergeGate()) S('owner', 'Decides on', 'the change', { kind: 'gate', gate: 'human', back: 'code' });
    S('builder', 'Commit', 'to main', { id: 'merge' });
    return s;
  }
  S('communicator', 'Takes', 'the request', { same: true });
  S('bookkeeper', 'Issue #' + ISSUE, 'branch');
  W('builder', 'product', ['prd' in need ? 'prd' : 'one_pager'], { mark: 'plan' });
  if ('mocks' in need) W('builder', 'ui_design', ['mocks']);
  const arch = ['design_doc', 'adr'].filter(k => k in need);
  if (arch.length) W('builder', 'architecture', arch, { mark: 'design' });
  if ('threat_model' in need) W('builder', 'security', ['threat_model']);
  if ('api_review' in need) W('reviewer', 'architecture', ['api_review'], { kind: 'gate', gate: 'judge', back: arch.length ? 'design' : 'plan' });
  if (inv) { S('communicator', 'Reports', 'the plan', { docs: ['report'] }); S('owner', 'Reads', 'the report', { kind: 'start', same: true }); return s; }
  if (planGate()) ask('the plan', 'plan');
  S('builder', 'Code, tests', 'PR description', { fn: 'development', docs: ['code', 'pr_description'], id: 'build', mark: 'code' });
  S('bookkeeper', checks('script').length + ' checks', 'by script', { docs: ['check_record'], id: 'verify', kind: 'gate', gate: 'script', back: 'code' });
  S('reviewer', checks('read').length + ' points', 'in the diff', { fn: 'development', docs: ['review_verdict'], kind: 'gate', gate: 'judge', back: 'code' });
  for (const k of late('merge')) { W('builder', D.docs[k].written_by.function, [k], { mark: k }); S('reviewer', 'Checks', 'the ' + D.docs[k].short.toLowerCase(), { fn: D.docs[k].checked_by.function, kind: 'gate', gate: 'judge', back: k }); }
  if (mergeGate()) ask('the merge', 'code');
  S('bookkeeper', T >= 2 ? 'Squash merge' : 'Merge', 'to main', { id: 'merge' });
  S('communicator', quiet ? 'Silent' : 'Reports', quiet ? 'unless it fails' : 'the merge', { docs: ['report'] });
  return s;
}

// The owner, 2026-11-23: below T2 there is no release discipline.
function relStages() {
  const t = state.tier, s = [];
  if (t < 2) return s;
  const S = (role, a, b, o = {}) => s.push({ role, a, b, docs: [], ...o });
  S('owner', 'Release', '', { kind: 'start' }); S('communicator', 'Takes', 'the request', { same: true });
  S('bookkeeper', 'Qualification', 'suite', { kind: 'gate', gate: 'script' }); S('bookkeeper', 'Rollback', 'rehearsed', { kind: 'gate', gate: 'script' });
  for (const k of late('release')) { S('builder', D.docs[k].short, 'report', { fn: D.docs[k].written_by.function, docs: [k], mark: k }); S('reviewer', 'Checks', 'the report', { fn: D.docs[k].checked_by.function, kind: 'gate', gate: 'judge', back: k }); }
  const gates = brought('gate').filter(g => g.at === 'release');
  if (gates.length) S('bookkeeper', gates.length + (gates.length === 1 ? ' declared' : ' declared'), gates.length === 1 ? 'gate' : 'gates', { kind: 'gate', gate: 'script' });
  S('bookkeeper', t >= 3 ? 'Signed tag' : 'Tag v0.2.0', 'changelog', { id: 'tag', fn: 'release' });
  if (rulePacks().includes('service')) { S('communicator', 'Asks', ''); S('owner', 'Decides on', 'the deploy', { kind: 'gate', gate: 'human', same: true }); S('bookkeeper', 'Canary,', 'then full'); S('bookkeeper', 'Health', 'gates', { kind: 'gate', gate: 'script' }); }
  S('communicator', 'Reports', 'the release');
  return s;
}

function chart(nodes, git, empty) {
  if (!nodes.length) return `<p>${empty}</p>`;
  const watch = observers(), lanes = Object.keys(D.roles).filter(r => nodes.some(n => n.role === r) || (r === 'observer' && watch.length));
  const X0 = 112, CW = 94, W = 84, H = 38, LH = 64, top = 4;
  let col = -1;
  const at = nodes.map(n => ({ x: X0 + (n.same ? col : ++col) * CW + CW / 2, y: top + lanes.indexOf(n.role) * LH + LH / 2 - 4, n }));
  const width = X0 + Math.max(col + 1, 10) * CW + 8, foot = top + lanes.length * LH;
  let s = `<svg viewBox="0 0 ${width} ${foot + 78}" role="img" aria-label="Flow chart"><defs><marker id="a" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0L8 4L0 8z" fill="#111"/></marker><marker id="r" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0L8 4L0 8z" fill="#d4351c"/></marker></defs>`;
  lanes.forEach((l, i) => {
    const y = top + i * LH;
    s += `<line class="rule" x1="0" x2="${width}" y1="${y + LH}" y2="${y + LH}"/><text class="lane" x="0" y="${y + LH / 2 - 5}">${esc(D.roles[l].name)}</text><text class="kind" x="0" y="${y + LH / 2 + 8}">${esc(D.roles[l].kind)}</text>`;
  });
  at.slice(1).forEach((b, i) => {
    const a = at[i], x1 = a.x + W / 2, x2 = b.x - W / 2 - 1, mid = (x1 + x2) / 2, down = b.y > a.y;
    s += a.x === b.x ? `<path class="edge" marker-end="url(#a)" d="M${a.x} ${a.y + (down ? H : -H) / 2}V${b.y + (down ? -H / 2 - 1 : H / 2 + 1)}"/>`
      : `<path class="edge" marker-end="url(#a)" d="M${x1} ${a.y}H${mid}V${b.y}H${x2}"/>`;
  });
  const find = id => at.find(p => p.n.id === id);
  // Every gate has the same two exits: on, or back to whoever made what it judged.
  at.filter(p => p.n.back).forEach(g => {
    const to = at.find(p => p.n.mark === g.n.back); if (!to) return;
    const kind = g.n.gate, word = kind === 'script' ? 'fail' : 'changes', end = kind === 'human' ? 'r' : 'a';
    let d, tx, ty;
    if (g.y < to.y && kind === 'human') { d = `M${g.x - W / 2} ${g.y}H${to.x}V${to.y - H / 2 - 1}`; tx = g.x - W / 2 - 6; ty = g.y - 5; }
    else if (g.y < to.y) { d = `M${g.x - 14} ${g.y + H / 2}V${to.y + 11}H${to.x + W / 2 + 1}`; tx = g.x - 8; ty = to.y + 23; }
    else if (g.y === to.y) { d = `M${g.x} ${g.y - H / 2}V${g.y - H / 2 - 9}H${to.x}V${to.y - H / 2 - 1}`; tx = g.x - 6; ty = g.y - H / 2 - 13; }
    else { d = `M${g.x - W / 2} ${g.y + 11}H${to.x + W / 2 - 6}V${to.y + H / 2 + 1}`; tx = g.x - W / 2 - 6; ty = g.y + 22; }
    s += `<path class="no ${kind}" marker-end="url(#${end})" d="${d}"/><text class="small no ${kind}" text-anchor="end" x="${tx}" y="${ty}">${word}</text>`;
  });
  at.forEach(p => {
    const { a, b, kind, fn } = p.n, gate = kind === 'gate';
    s += `<rect class="${gate ? 'gate ' + p.n.gate : 'box'}" x="${p.x - W / 2}" y="${p.y - H / 2}" width="${W}" height="${H}" ${kind === 'start' ? 'rx="19"' : ''}/>`;
    s += `<text class="${gate ? 'on' : ''}" text-anchor="middle" x="${p.x}" y="${p.y + (b ? -2 : 4)}">${esc(a)}${b ? `<tspan x="${p.x}" dy="13">${esc(b)}</tspan>` : ''}</text>`;
    if (fn) s += `<text class="small" text-anchor="middle" x="${p.x}" y="${p.y + H / 2 + 11}">${esc(D.functions[fn].name)}</text>`;
  });
  if (watch.length) {
    const y = top + lanes.indexOf('observer') * LH + LH / 2 - 4;
    s += `<rect class="watch" x="${X0 + 5}" y="${y - H / 2}" width="${width - X0 - 18}" height="${H}" rx="19"/><text text-anchor="middle" x="${(X0 + width) / 2}" y="${y + 4}">${esc(watch.map(f => D.functions[f].name).join(', '))}: watches every step, and can stop the flow</text>`;
  }
  return s + git(at, find, foot + 26, width) + '</svg>';
}

function devGit(at, find, y, width) {
  const build = find('build'), merge = find('merge');
  let s = `<text class="lane" x="0" y="${y + 4}">main</text><line class="git" x1="112" x2="${width - 8}" y1="${y}" y2="${y}"/>`;
  if (!merge) return s + `<text class="small" x="112" y="${y + 20}">Nothing is merged.</text>`;
  if (!build) return s + `<circle cx="${merge.x}" cy="${y}" r="4"/><text class="small" text-anchor="middle" x="${merge.x}" y="${y + 20}">commit</text>`;
  const x1 = build.x - 40, x2 = merge.x, by = y + 24;
  s += `<path class="git" d="M${x1 - 14} ${y}L${x1} ${by}H${x2 - 14}L${x2} ${y}"/><circle cx="${build.x - 12}" cy="${by}" r="3.5"/><circle cx="${build.x + 12}" cy="${by}" r="3.5"/><circle cx="${x2}" cy="${y}" r="4"/>`;
  return s + `<text class="small" x="${x1 + 2}" y="${by + 16}">branch ${esc(branch())}</text><text class="small" text-anchor="middle" x="${(find('verify').x + x2 - 40) / 2}" y="${by - 6}">pull request</text>`;
}

function relGit(at, find, y, width) {
  const tag = find('tag');
  return `<text class="lane" x="0" y="${y + 4}">main</text><line class="git" x1="112" x2="${width - 8}" y1="${y}" y2="${y}"/><circle cx="${tag.x}" cy="${y}" r="4"/><path class="git" d="M${tag.x} ${y}V${y + 16}"/><text class="small" text-anchor="middle" x="${tag.x}" y="${y + 30}">tag v0.2.0</text>`;
}

// One document as the agent is told to write it: its form at this tier, sections, place, rules.
function docLines(k) {
  const d = D.docs[k], T = state.tier, form = d.by_tier ? d.by_tier[T] : d, cond = needs()[k], out = [];
  out.push(`- ${d.name}${cond ? ' (' + cond + ')' : ''}. ${form.what || d.what}`);
  if (form.sections && form.sections.length) out.push('  Sections: ' + form.sections.join('; ') + '.');
  if (form.location || d.location) out.push('  Where: ' + (form.location || d.location) + '.');
  const rules = d.rules.filter(r => r.tier <= T);
  if (state.rx >= 2 && rules.length) { out.push(`  It must meet (${rules.length}):`); rules.forEach(r => out.push('  - ' + r.title)); }
  return out;
}

// One set of instructions per agent: what it owns, what it receives, what it hands on.
function prompt() {
  const t = D.tiers[state.tier], rx = state.rx, T = state.tier, solo = !T, out = [], st = stages();
  const [role, fn] = state.agent.split('|'), me = { role, fn };
  const line = $('line').value.trim(), inv = level() === 'investigate', quiet = level() === 'unattended' && !capped();
  const mine = st.filter(x => x.role === role && (x.fn || '') === fn), first = st.indexOf(mine[0]), last = st.indexOf(mine[mine.length - 1]);
  const made = mine.flatMap(x => x.docs), script = checks('script'), read = checks('read');
  const plan = st.filter(x => x.docs.length && st.indexOf(x) < st.findIndex(y => y.id === 'build' || y.a === 'Reports') && x.role !== 'owner' && x.role !== 'communicator').flatMap(x => x.docs.map(k => D.docs[k].name));
  const names = made.map(k => D.docs[k].name).join(', ');
  const fixed = {
    bookkeeper: { owns: 'The record: the issue, who holds the work, the result of every check, and the merge.', not: 'Any document, the code, the review, and any word to the Owner.',
      doing: [`Open issue #${ISSUE} and the branch ${branch()}. Hand the work to each agent in the order of the flow.`].concat(inv ? ['When the plan is written, hand it to the Communicator. Merge nothing.'] : [
        `When the Builder (Development) hands back, run the ${script.length} checks below and write the check record.`,
        'On a fail, return it to the Builder. On a second fail of the same check, tell the Communicator.',
        'On a pass, hand the pull request to the Reviewer.',
        'When the Owner or the Reviewer asks for changes, record what was asked and return the work to whoever made it. Count the returns.',
        mergeGate() ? "Merge only after the Reviewer passes it and the Communicator brings the Owner's approval." : 'Merge when the Reviewer passes it.'].concat(T >= 2 ? ['Squash or rebase. Never a merge commit.'] : [])) },
    communicator: { owns: 'Every word to and from the Owner. No other agent speaks to the Owner.', not: 'Any other document, the code, the record, the review.',
      doing: ["Pass the Owner's request to the Bookkeeper word for word."].concat(inv ? [`Bring the Owner the plan as written: ${plan.join(', ')}.`] : [].concat(
        planGate() ? [`Ask the Owner to decide on the plan. Show ${plan.join(', ')} as written, not your summary.`] : [],
        mergeGate() ? ['Ask the Owner to decide on the merge. Show the pull request and the check record.'] : [],
        planGate() || mergeGate() ? ['The Owner may approve, or ask for changes. Bring changes to the Bookkeeper word for word; the Bookkeeper returns the work to whoever made it.'] : [],
        [quiet ? 'After the merge, say nothing. Speak only if the work fails twice.' : 'When it is merged, tell the Owner what merged and what was verified.']), ["Bring the Owner's answers back word for word."]) },
  }[role];
  out.push(`You are the ${actor(me)} for issue #${ISSUE}: ${line}`, '', `This project is ${t.code} ${t.name}: ${t.means}`, '');
  out.push('You own: ' + (fixed ? fixed.owns : names + '.'));
  out.push('You do not own: ' + (fixed ? fixed.not : solo ? 'Nothing is owned by another agent. You are the only one.' : 'Any other document, the record, the merge, and any word to the Owner.'), '');
  if (!fixed && !solo) {
    out.push('You receive:', `- Issue #${ISSUE}, from the Bookkeeper.`);
    st.slice(0, first).filter(x => x.docs.length && !['owner', 'communicator'].includes(x.role)).forEach(x => x.docs.forEach(k => out.push(`- ${D.docs[k].name}${needs()[k] ? ' (' + needs()[k] + ')' : ''}, from the ${actor(x)}.`)));
    if (role === 'reviewer' && fn === 'development') out.push('- The pull request, from the Builder (Development).');
    out.push('');
  }
  if (rx >= 3) {
    if (fixed) { out.push('Do:'); fixed.doing.forEach(d => out.push('- ' + d)); }
    else {
      out.push('You hand on:');
      made.forEach(k => docLines(k).forEach(l => out.push(l)));
      if (role === 'builder' && fn === 'development') out.push(`  Work on the branch ${branch()}. Do not push to main. A test for each requirement in the ${'prd' in needs() ? 'PRD' : 'one-pager'}.`);
      if (role === 'reviewer') out.push('  ' + Q.AI_REVIEW_002, '  You are a gate. Pass it on, or send it back to its maker with what must change.');
      if (solo) out.push(mergeGate() ? '- Show the change and wait for approval. Then commit to main.' : '- Commit to main when every check passes. Run it and attach a screenshot.');
    }
    if (fixed) made.filter((k, i) => made.indexOf(k) === i).forEach(k => docLines(k).forEach(l => out.push(l)));
    out.push('');
  }
  if (rx >= 4 && !fixed && !solo) {
    const prev = st[first - 1], next = st[last + 1];
    out.push(`You start when ${prev.kind === 'gate' ? 'the Owner approves the plan, or sends it back with changes' : 'the ' + actor(prev) + ' hands over'}.`, `You hand to ${next ? 'the ' + actor(next.role === 'owner' ? st[last + 2] || next : next) : 'the Bookkeeper'}, through the Bookkeeper.`, '');
  }
  if (rx >= 5) out.push('Method: nothing is written for this yet.', '');
  out.push(`Stop and tell ${solo || role === 'communicator' ? 'the Owner' : 'the Bookkeeper'} when:`, '- You have made two failed attempts at the same approach.', '- The work needs something you do not own.', '- ' + Q.AI_AUTONOMY_002, '');
  if (role === 'bookkeeper' && brought('gate').length) { out.push('Hold the step until each declared gate is true:'); brought('gate').forEach(g => out.push(`- Before ${g.at}: ${g.gate}`)); out.push(''); }
  if (observers().length && !solo) out.push(`An Observer (${observers().map(f => D.functions[f].name).join(', ')}) watches this work and can stop it.`, '');
  const list = (head, rules) => { if (rules.length) { out.push(head); rules.forEach(r => out.push('- ' + r.title)); } };
  if (role === 'builder' && made.includes('code') && rx >= 2 && !inv) {
    out.push(`The code will be verified on ${script.length + read.length} points.${solo ? '' : ' The Bookkeeper runs the checks and the Reviewer reads. You do neither.'}`);
    list(`Checked by a script (${script.length}):`, script); list(`Read by a reviewer (${read.length}):`, read); out.push('');
  }
  if (role === 'bookkeeper' && !inv) { list(`The checks you run (${script.length}):`, script); out.push(''); }
  if (role === 'reviewer' && fn === 'development') { list(`The points you read (${read.length}):`, read); out.push(''); }
  out.push(solo ? 'When you stop, tell the Owner: current state, what is done, what is next, and known problems.' : 'When you hand on: ' + Q.COLLABORATION_HANDOFFS_001);
  return out.join('\n');
}

const who = w => w.role === 'any' ? 'Every agent' : actor({ role: w.role, fn: w.function });

// Why a thing is on the list: always, or because of the tags that bring it.
function when(k) {
  const by = brought('thing').filter(b => b.thing === k);
  if (by.length) return 'Brought by ' + by.map(b => TAGS[b.tag].name + (b.when ? ' (' + b.when + ')' : '')).join(', ') + '.';
  return needs()[k] ? needs()[k].replace(/^./, c => c.toUpperCase()) + '.' : 'Always.';
}

// At T0 there is nobody to hand work to, and no separate record of checks.
const allThings = () => Object.entries(D.docs).filter(([k, d]) => (!d.needs_pack || rulePacks().includes(d.needs_pack)) && (state.tier || !['handoff', 'check_record'].includes(k)));
// A thing that only a tag brings is listed only when a tag that is on brings it at this tier.
const called = ([k, d]) => (everBrought(k) || k === 'adr') ? k in needs() : d.from_tier <= state.tier;

function renderThings() {
  const T = state.tier, t = D.tiers[T];
  const all = allThings();
  const now = all.filter(called), spared = all.filter(x => !called(x) && everBrought(x[0])), later = all.filter(x => !called(x) && !everBrought(x[0]) && x[0] !== 'adr');
  $('thingslegend').textContent = `${now.length} things at ${t.code} ${t.name}. Each has one maker, one checker, and rules that say what a good one looks like.` + (T ? '' : ' At T0 the maker is the single Builder and the checker is you.');
  $('things').innerHTML = '<div class="row head label"><span>Thing</span><span>The question it answers</span><span>Made by</span><span>Checked by</span><span>Rules</span><span></span></div>' + now.map(([k, d]) => {
    const form = d.by_tier ? d.by_tier[T] : d, rules = k === 'code' ? checks('script').concat(checks('read')) : d.rules.filter(r => r.tier <= T);
    const maker = !T && d.written_by.role !== 'owner' ? 'Builder' : who(d.written_by), checker = T ? who(d.checked_by) : d.checked_by.role === 'communicator' ? 'Builder' : 'Owner';
    const count = rules.length ? `<span class="num">${rules.length}</span>` : d.proposed ? '<span class="tag">draft</span>' : '<span class="num">0</span>';
    return `<details class="thing"><summary class="row"><b>${esc(d.name)}</b><span>${esc(d.answers)}</span><span>${esc(maker)}</span><span>${esc(checker)}</span>${count}</summary><div>
      <dl>
        <dt>What</dt><dd>${esc(form.what || d.what)}</dd>
        ${form.sections && form.sections.length ? `<dt>Sections</dt><dd>${esc(form.sections.join('; '))}.</dd>` : ''}
        ${form.location || d.location ? `<dt>Where</dt><dd><code>${esc(form.location || d.location)}</code></dd>` : ''}
        <dt>Needed</dt><dd>${esc(when(k))}</dd>
        ${d.proposed ? '<dt>Status</dt><dd class="muted">No rule defines this yet. Its form here is a draft.</dd>' : ''}
        <dt class="live"></dt><dd class="live"><button type="button" class="lnk" data-edit="documents:${k}">Edit</button></dd>
      </dl>
      <div>${rules.length ? `<span class="label">${k === 'code' ? 'Verified before merge' : 'It must meet'}</span><ul>${rules.map(r => `<li>${esc(r.title)}</li>`).join('')}</ul>` : ''}</div>
    </div></details>`;
  }).join('');
  const gates = brought('gate'), watch = brought('observer');
  $('gates').innerHTML = (gates.length ? `<h2>Declared gates</h2><p class="sub">Each must be true before the step it guards. The Bookkeeper holds the step until it is.</p>` + gates.map(g => `<div class="reg"><b>Before ${esc(g.at)}</b><span>${esc(g.gate)}</span><span class="muted">${esc(TAGS[g.tag].name)} · ${esc(g.source)}</span></div>`).join('') : '') +
    (watch.length ? `<h2>Observers</h2>` + watch.map(o => `<div class="reg"><b>Observer (${esc(D.functions[o.observer].name)})</b><span>Watches every step, makes nothing, and can stop the flow.</span><span class="muted">${esc(TAGS[o.tag].name)} · ${esc(o.source)}</span></div>`).join('') : '');
  $('later').textContent = (spared.length ? 'Not brought by these tags at this tier: ' + spared.map(([, d]) => d.name).join(', ') + '. ' : '') + (later.length ? 'Not needed at this tier: ' + later.map(([, d]) => `${d.name} (from T${d.from_tier})`).join(', ') + '.' : '');
}

function renderFlow() {
  const t = D.tiers[state.tier], T = state.tier, st = stages();
  let note = D.autonomy[state.auto].means;
  if (capped()) note += ` At ${t.code} your rule holds: "${Q.AI_AUTONOMY_003}" So a person merges.`;
  else if (T === 1 && state.auto >= 2) note += ` Two of your rules disagree here: this level merges without you, and "${Q.AI_REVIEW_001}" The chart follows the autonomy level.`;
  if (T >= 2 && state.auto >= 2) note += ` You still approve the plan: "${Q.AI_WORKFLOW_001}"`;
  if (!T && checks('read').length) note += ` At T0 there is no Reviewer, and ${checks('read').length} verification needs a reader ("${checks('read')[0].title}").`;
  $('note').textContent = note;
  $('specify').textContent = 'At this autonomy level you specify before it starts: ' + D.autonomy[state.auto].specify.map(x => x.replace(/\.$/, '')).join('; ').replace(/; ([A-Z])/g, (m, c) => '; ' + c.toLowerCase()) + '.';
  $('legend').innerHTML = (T ? '<span><i></i>Work</span><span><i class="s"></i>Gate: a script decides</span><span><i class="j"></i>Gate: a judge decides (an agent reading)</span><span><i class="p"></i>Gate: the Owner decides</span><span><i class="d"></i>Back to its maker</span><span>Every gate has two exits: on, or back. An agent sent back twice on the same approach stops and reports. A row is one owner; only the Communicator speaks to the Owner.</span>'
    : '<span><i></i>Work</span><span><i class="s"></i>Gate: a script decides</span><span><i class="p"></i>Gate: the Owner decides</span><span><i class="d"></i>Back to its maker</span><span>At T0 there is one agent, and it speaks to you directly.</span>');
  $('dev').innerHTML = chart(st, devGit);
  $('rel').innerHTML = chart(relStages(), relGit, `Nothing is required at ${t.code}. Versions, tags and a changelog start at T2, when customers depend on it.`);
  const pick = ids => ids.filter(([, m]) => T >= m).map(([id]) => `<li>${esc(Q[id]).replace(/`([^`]+)`/g, '<code>$1</code>')}</li>`).join('');
  $('devrules').innerHTML = pick([['RELEASE_BRANCHING_001', 1], ['RELEASE_BRANCHING_002', 1], ['RELEASE_BRANCHING_009', 1], ['RELEASE_BRANCHING_004', 2], ['RELEASE_BRANCHING_003', 2], ['RELEASE_BRANCHING_008', 2]]);
  $('relrules').innerHTML = pick([['RELEASE_TAGGING_001', 2], ['RELEASE_TAGGING_004', 2], ['RELEASE_TAGGING_006', 2], ['RELEASE_TAGGING_005', 2], ['RELEASE_DEPLOYMENT_003', 2], ['RELEASE_DEPLOYMENT_001', 2], ['RELEASE_TAGGING_003', 3]]);
  const agents = agentKeys(st);
  if (!agents.includes(state.agent)) state.agent = agents.find(a => a === 'builder|development') || agents[0];
  $('agent').innerHTML = agents.map(a => { const [role, fn] = a.split('|'); return `<option value="${a}"${a === state.agent ? ' selected' : ''}>${esc(actor({ role, fn }))}</option>`; }).join('');
  $('prompt').textContent = prompt();
}

// Tags against maturity: one row per tag, one column per tier. A cell shows what starts
// there: how many of the tag's own rules (the darker, the more) and the things, gates and
// observers it brings. Tiers below a tag's floor are struck out.
function renderTags() {
  const on = active(), own = (t, tier) => D.rules.filter(r => (t.packs || []).includes(r.pack) && r.tier === tier).length;
  const most = Math.max(1, ...Object.values(TAGS).flatMap(t => [0, 1, 2, 3].map(i => own(t, i))));
  const head = '<div class="mx head label"><span></span>' + D.tiers.map((t, i) => `<span class="${i === state.tier ? 'now' : ''}">${esc(t.code)} ${esc(t.name)}</span>`).join('') + '</div>';
  $('registry').innerHTML = Object.entries(D.groups).map(([g, group]) => `<h2>${esc(group.name)} <span class="muted" style="font-weight:400">${esc(group.asks)}</span> <span class="live"><button type="button" class="lnk" data-edit="groups:${g}">Edit</button> <button type="button" class="lnk" data-new="tags" data-group="${g}">New tag</button></span></h2>` + head +
    Object.entries(TAGS).filter(([, t]) => t.group === g).map(([k, t]) => {
      const empty = !(t.brings || []).length && !(t.packs || []).length && t.min_tier === undefined;
      const cells = [0, 1, 2, 3].map(i => {
        if (t.min_tier > i) return `<span class="cell no${i === state.tier ? ' now' : ''}" title="${esc(t.name)} means T${t.min_tier} or above">not below T${t.min_tier}</span>`;
        const n = own(t, i), shade = n ? 0.08 + 0.82 * n / most : 0;
        const marks = (t.brings || []).filter(b => Math.max(b.from, t.min_tier || 0) === i).map(b => b.thing ? `<i title="${esc(b.source)}">${esc(D.docs[b.thing].name)}</i>` : b.gate ? `<i class="g" title="${esc(b.gate)} · ${esc(b.source)}">Gate before ${esc(b.at)}</i>` : `<i class="g" title="${esc(b.source)}">Observer: ${esc(D.functions[b.observer].name)}</i>`).join('');
        return `<span class="cell${i === state.tier ? ' now' : ''}${shade > 0.5 ? ' dark' : ''}" style="background:rgba(12,12,13,${shade.toFixed(2)})">${n ? `<b class="num">${n}</b>` : ''}${marks}</span>`;
      }).join('');
      return `<div class="mx${on.has(k) ? ' on' : ''}"><div class="mxl"><button type="button" class="lnk live" data-edit="tags:${k}">Edit</button><button type="button" class="tg" data-tag="${k}" ${implied(k) ? 'disabled' : ''} aria-pressed="${on.has(k)}" title="${esc(t.means)}">${icon(t.icon)}<span><b>${esc(t.name)}</b><small>${t.standard ? esc(t.standard) + ' applies. ' : ''}${empty ? 'Nothing written yet.' : (t.implies || []).map(x => 'Turns on ' + esc(TAGS[x].name) + '.').join(' ')}</small></span></button></div>${cells}</div>`;
    }).join('')).join('');
}

function agentKeys(st) {
  const order = ['builder', 'reviewer', 'bookkeeper', 'communicator'], keys = [];
  st.forEach(x => { const k = x.role + '|' + (x.fn || ''); if (x.role !== 'owner' && !keys.includes(k)) keys.push(k); });
  return keys.sort((a, b) => order.indexOf(a.split('|')[0]) - order.indexOf(b.split('|')[0]));
}

function renderRoles() {
  const t = D.tiers[state.tier], st = stages(), keys = agentKeys(st);
  $('agentshead').textContent = `The ${keys.length === 1 ? 'one agent' : keys.length + ' agents'} at ${t.code} ${t.name}`;
  $('agents').innerHTML = '<tr><th>Agent</th><th>Makes</th><th>Receives</th></tr>' + keys.map(a => {
    const [role, fn] = a.split('|'), mine = st.filter(x => x.role === role && (x.fn || '') === fn), first = st.indexOf(mine[0]);
    const makes = [...new Set(mine.flatMap(x => x.docs))].map(k => D.docs[k].name).join(', ') || (role === 'bookkeeper' ? 'The record' : '');
    const gets = [...new Set(st.slice(0, first).filter(x => x.role !== 'communicator').flatMap(x => x.docs))].map(k => D.docs[k].name).join(', ');
    return `<tr><td>${esc(actor({ role, fn }))}</td><td>${esc(makes)}</td><td>${esc(gets)}</td></tr>`;
  }).join('');
}

// The rules view is the catalog browser, carried whole and told the tier and the kind of app.
let rulesReady = false;
function pushRules() {
  const frame = $('rules');
  if (state.view === 'rules' && !frame.srcdoc) { frame.onload = () => { rulesReady = true; pushRules(); }; frame.srcdoc = JSON.parse($('browser').textContent); return; }
  if (rulesReady) frame.contentWindow.postMessage({ tier: state.tier, packs: rulePacks() }, '*');
}

function render() {
  const t = D.tiers[state.tier], inScope = D.rules.filter(r => r.tier <= state.tier && has(r)).length;
  $('tiers').innerHTML = D.tiers.map((x, i) => `<button aria-pressed="${i === state.tier}" data-tier="${i}"><i>${esc(x.code)}</i>${esc(x.name)}</button>`).join('');
  const on = active();
  // The bar shows only the tags that are on; the rest are one click away under Add.
  $('has').innerHTML = [...on].sort((a, b) => Object.keys(TAGS).indexOf(a) - Object.keys(TAGS).indexOf(b)).map(k => implied(k)
    ? `<button type="button" disabled aria-pressed="true" title="On because another tag implies it. ${esc(TAGS[k].means)}">${icon(TAGS[k].icon)}${esc(TAGS[k].name)}</button>`
    : `<button type="button" aria-pressed="true" data-tag="${k}" title="${esc(TAGS[k].means)} Click to remove.">${icon(TAGS[k].icon)}${esc(TAGS[k].name)}<span class="x">×</span></button>`).join('') || '<span class="none">None. The base rules apply.</span>';
  $('panel').querySelectorAll('button').forEach(b => { b.setAttribute('aria-pressed', on.has(b.dataset.tag)); b.disabled = implied(b.dataset.tag); });
  const low = [...on].filter(k => TAGS[k].min_tier > state.tier);
  $('warn').hidden = !low.length;
  $('warn').textContent = low.map(k => `${TAGS[k].name} means T${TAGS[k].min_tier} or above`).join(' · ');
  $('auto').innerHTML = D.autonomy.map((a, i) => `<button type="button" data-auto="${i}" aria-pressed="${i === state.auto}" title="${esc(a.name)}: ${esc(a.means)}">${icon(a.icon)}<span>${esc(a.name)}</span></button>`).join('');
  document.querySelectorAll('[data-say]').forEach(el => { el.textContent = t.means; });
  save();
  const things = allThings().filter(called).length;
  $('nav').innerHTML = [['things', 'Things', things], ['flow', 'Flow', ''], ['roles', 'Roles', agentKeys(stages()).length], ['rules', 'Rules', inScope], ['tags', 'Tags', on.size + '/' + Object.keys(TAGS).length]]
    .map(([k, name, n], i) => `<button data-view="${k}" aria-pressed="${k === state.view}"><span class="n">0${i + 1}</span>${name}<span class="c">${n}</span></button>`).join('');
  for (const v of VIEWS) $('v-' + v).hidden = v !== state.view;
  renderThings(); renderFlow(); renderRoles(); renderTags(); pushRules(); drawPins();
}

const VIEWS = ['things', 'flow', 'roles', 'rules', 'tags'];
// What was chosen is kept for the next visit, and the view is in the address.
function save() {
  try { localStorage.setItem('standards2', JSON.stringify({ tier: state.tier, tags: [...state.tags], auto: state.auto })); } catch (e) { /* private window */ }
  if (location.hash.slice(1) !== state.view) history.replaceState(null, '', '#' + state.view);
}
try { const kept = JSON.parse(localStorage.getItem('standards2') || '{}'); if (kept.tags) Object.assign(state, { tier: kept.tier, auto: kept.auto, tags: new Set(kept.tags.filter(k => k in TAGS)) }); } catch (e) { /* start fresh */ }
if (VIEWS.includes(location.hash.slice(1))) state.view = location.hash.slice(1);
window.addEventListener('hashchange', () => { const v = location.hash.slice(1); if (VIEWS.includes(v) && v !== state.view) { state.view = v; render(); } });

$('version').textContent = D.version;
$('panel').innerHTML = Object.entries(D.groups).map(([g, group]) => `<div><h3>${esc(group.name)}</h3><p>${esc(group.asks)}</p>` +
  Object.entries(TAGS).filter(([, t]) => t.group === g).map(([k, t]) => `<button type="button" data-tag="${k}">${icon(t.icon)}<span><b>${esc(t.name)}</b><small>${esc(t.means)}</small></span></button>`).join('') + '</div>').join('');
const toggle = e => {
  const b = e.target.closest('button'); if (!b || b.disabled || !b.dataset.tag) return;
  state.tags.has(b.dataset.tag) ? state.tags.delete(b.dataset.tag) : state.tags.add(b.dataset.tag);
  render();
};
$('has').onclick = toggle; $('panel').onclick = toggle; $('registry').onclick = toggle;
document.addEventListener('click', e => { if (!$('picker').contains(e.target)) $('picker').open = false; });
document.addEventListener('keydown', e => { if (e.key === 'Escape') $('picker').open = false; });
$('copy').onclick = () => {
  const done = () => { $('copy').textContent = 'Copied'; setTimeout(() => { $('copy').textContent = 'Copy'; }, 1200); };
  const pick = () => { const r = document.createRange(); r.selectNodeContents($('prompt')); const sel = getSelection(); sel.removeAllRanges(); sel.addRange(r); };
  try { navigator.clipboard.writeText($('prompt').textContent).then(done, pick); } catch (e) { pick(); }
};
window.addEventListener('message', e => { if (e.source === $('rules').contentWindow && e.data && e.data.height) $('rules').style.height = e.data.height + 'px'; });
$('tiers').onclick = e => { const b = e.target.closest('button'); if (b) { state.tier = +b.dataset.tier; render(); } };
$('nav').onclick = e => { const b = e.target.closest('button'); if (b) { state.view = b.dataset.view; render(); window.scrollTo(0, 0); } };
$('auto').onclick = e => { const b = e.target.closest('button'); if (b) { state.auto = +b.dataset.auto; render(); } };
$('roles').innerHTML = '<tr><th>Role</th><th>Is a</th><th>Owns</th><th></th></tr>' + Object.entries(D.roles).map(([k, r]) => `<tr><td>${esc(r.name)}</td><td>${esc(r.kind)}</td><td>${esc(D.owns[k])}</td><td class="live"><button type="button" class="lnk" data-edit="roles:${k}">Edit</button></td></tr>`).join('');
$('functions').innerHTML = Object.entries(D.functions).map(([k, f]) => `<span class="fn">${esc(f.name)}<button type="button" class="lnk live" data-edit="functions:${k}">Edit</button></span>`).join('');
$('levels').innerHTML = '<tr><th>Level</th><th>Means</th><th>Specify before it starts</th><th></th></tr>' + D.autonomy.map(a => `<tr><td>${icon(a.icon)}${esc(a.name)}</td><td>${esc(a.means)}</td><td>${a.specify.map(esc).join(' ')}</td><td class="live"><button type="button" class="lnk" data-edit="autonomy:${a.key}">Edit</button></td></tr>`).join('');
$('rolerules').innerHTML = [Q.AI_ROLES_002, Q.AI_ROLES_001, Q.AI_AUTONOMY_005, Q.AI_AUTONOMY_002, Q.AI_AUTONOMY_003, Q.DOCS_TRACEABILITY_004].map(x => `<li>${esc(x)}</li>`).join('');
$('agent').onchange = e => { state.agent = e.target.value; render(); };

// ---- Comments. Point at a place on the page and say something about it. The comment keeps
// what was on screen (view, tier, tags, autonomy, the element, the point), so the same screen
// can be drawn again and the area cut out. Saved by tools/site_server.py.
const C = { on: false, list: [], ok: false };
const call = (path, body) => fetch(path, body ? { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body) } : undefined).then(r => r.ok ? r.json() : Promise.reject(r));
const ours = el => el.closest && el.closest('#pins, #cmt, .cform');
function cssPath(el) {
  const parts = [];
  for (; el && el !== document.body && el.nodeType === 1; el = el.parentElement) {
    if (el.id) { parts.unshift('#' + CSS.escape(el.id)); break; }
    const same = [...el.parentElement.children].filter(x => x.tagName === el.tagName);
    parts.unshift(el.tagName.toLowerCase() + (same.length > 1 ? `:nth-of-type(${same.indexOf(el) + 1})` : ''));
  }
  return parts.join(' > ');
}
const box = el => { const r = el.getBoundingClientRect(); return { x: Math.round(r.left + scrollX), y: Math.round(r.top + scrollY), w: Math.round(r.width), h: Math.round(r.height) }; };
function drawPins() {
  const open = C.list.filter(c => c.status === 'open');
  $('cmtn').textContent = open.length || '';
  $('cmt').setAttribute('aria-pressed', C.on);
  document.body.classList.toggle('commenting', C.on);
  $('pins').innerHTML = open.filter(c => c.view === state.view).map(c => `<button type="button" class="pin" data-id="${c.id}" style="left:${c.point.x}px;top:${c.point.y}px" title="${esc(c.text)}">${c.id.slice(1)}</button>`).join('');
}
function closeForm() { const f = document.querySelector('.cform'); if (f) f.remove(); $('hl').hidden = true; }
function openForm(x, y, html) {
  closeForm();
  const f = document.createElement('div'); f.className = 'cform';
  f.style.left = Math.max(8, Math.min(x, document.documentElement.clientWidth - 336)) + 'px'; f.style.top = (y + 16) + 'px';
  f.innerHTML = html; document.body.appendChild(f);
  return f;
}
$('cmt').insertAdjacentHTML('afterbegin', icon('message-square'));
$('cmt').onclick = e => {
  if (!C.ok) { const r = box($('cmt')); openForm(r.x - 200, r.y + r.h, '<p>Comments are saved by the site server. Start it and open the page from there:</p><p><code>python3 tools/site_server.py</code></p><p><code>http://127.0.0.1:8767</code></p>'); return; }
  C.on = !C.on; closeForm(); drawPins();
};
document.addEventListener('mousemove', e => {
  if (!C.on || document.querySelector('.cform') || ours(e.target)) return;
  const r = box(e.target), hl = $('hl');
  Object.assign(hl.style, { left: r.x + 'px', top: r.y + 'px', width: r.w + 'px', height: r.h + 'px' }); hl.hidden = false;
});
// In comment mode a click anywhere on the page points at that place instead of doing what it would do.
document.addEventListener('click', e => {
  if (!C.on || ours(e.target)) return;
  e.preventDefault(); e.stopPropagation();
  const el = e.target, point = { x: Math.round(e.pageX), y: Math.round(e.pageY) };
  const snippet = (el.innerText || el.textContent || el.tagName).trim().replace(/\s+/g, ' ').slice(0, 120);
  const f = openForm(point.x, point.y, `<p class="on">On: ${esc(snippet)}</p><textarea placeholder="What is wrong, or what should change?"></textarea><div class="acts"><button type="button" data-do="cancel">Cancel</button><button type="button" class="go" data-do="save">Save</button></div>`);
  const text = f.querySelector('textarea'); text.focus();
  f.onclick = ev => {
    const act = ev.target.dataset && ev.target.dataset.do;
    if (act === 'cancel') closeForm();
    if (act === 'save' && text.value.trim()) call('comments', { text: text.value, view: state.view, tier: state.tier, tags: [...state.tags], auto: state.auto, agent: state.agent,
      selector: cssPath(el), snippet, rect: box(el), point, scroll: Math.round(scrollY), viewport: { w: innerWidth, h: innerHeight } })
      .then(c => { C.list.push(c); closeForm(); drawPins(); }, () => { f.querySelector('.on').textContent = 'Could not save. Is the site server running?'; });
  };
  text.onkeydown = ev => { if (ev.key === 'Enter' && (ev.metaKey || ev.ctrlKey)) f.querySelector('.go').click(); };
}, true);
$('pins').onclick = e => {
  const pin = e.target.closest('.pin'); if (!pin) return;
  const c = C.list.find(x => x.id === pin.dataset.id);
  const f = openForm(c.point.x, c.point.y, `<p class="on">On: ${esc(c.snippet || '')}</p><p>${esc(c.text)}</p><div class="acts"><button type="button" data-do="cancel">Close</button><button type="button" class="go" data-do="resolve">Resolve</button></div>`);
  f.onclick = ev => {
    const act = ev.target.dataset && ev.target.dataset.do;
    if (act === 'cancel') closeForm();
    if (act === 'resolve') call('comments/' + c.id, { status: 'resolved' }).then(done => { Object.assign(c, done); closeForm(); drawPins(); });
  };
};
document.addEventListener('keydown', e => { if (e.key !== 'Escape') return; if (document.querySelector('.cform')) closeForm(); else if (C.on) { C.on = false; drawPins(); } });
call('comments').then(list => { C.list = list; C.ok = true; document.body.classList.add('studio'); drawPins(); }, () => { C.ok = false; });

// ---- Studio: create, change and delete what the page shows. Each kind lists its fields:
// [path in the entry, label, kind of field]. The server writes the YAML, rebuilds the page
// and refuses a save that would break it; the page then reloads.
const SCHEMA = {
  tags: { one: 'tag', fields: [['name', 'Name', 'text'], ['group', 'Group', 'pick:groups'], ['icon', 'Icon', 'pick:icons'], ['means', 'Means', 'area'], ['implies', 'Turns on', 'many:tags'], ['min_tier', 'Lowest tier allowed', 'tier'], ['standard', 'Outside standard', 'text'], ['brings', 'Brings', 'rows'], ['packs', 'Rule packs it switches on (one per line)', 'lines'], ['facts', 'Facts it makes true (one per line)', 'lines']] },
  documents: { one: 'thing', fields: [['name', 'Name', 'text'], ['short', 'Short name, for the chart', 'text'], ['answers', 'The question it answers', 'text'], ['what', 'What it is', 'area'], ['written_by.role', 'Made by', 'pick:roles+any'], ['written_by.function', 'In function', 'opt:functions'], ['checked_by.role', 'Checked by', 'pick:roles'], ['checked_by.function', 'In function', 'opt:functions'], ['goes_to', 'Goes to', 'many:roles'], ['from_tier', 'From tier', 'tier'], ['step', 'Made before', 'opt:merge|release'], ['location', 'Where it lives', 'text'], ['sections', 'Sections (one per line)', 'lines'], ['sections_from', 'Sections taken from', 'text'], ['rules', 'Rule id prefixes (one per line)', 'lines'], ['needs_pack', 'Only when this rule pack is on', 'text'], ['proposed', 'Draft: no rule defines it yet', 'bool'], ['by_tier', 'Form per tier, as JSON (optional)', 'json']] },
  roles: { one: 'role', fields: [['name', 'Name', 'text'], ['kind', 'Is a', 'text'], ['owns', 'Owns', 'area']] },
  functions: { one: 'function', fields: [['name', 'Name', 'text']] },
  groups: { one: 'group', fields: [['name', 'Name', 'text'], ['asks', 'The question it asks', 'text']] },
  autonomy: { one: 'autonomy level', fixed: true, fields: [['name', 'Name', 'text'], ['icon', 'Icon', 'pick:icons'], ['means', 'Means', 'area'], ['specify', 'Specified before it starts (one per line)', 'lines']] },
};
const at = (o, path) => path.split('.').reduce((v, k) => (v == null ? v : v[k]), o);
const put = (o, path, v) => { const ks = path.split('.'), last = ks.pop(); const t = ks.reduce((x, k) => (x[k] = x[k] || {}), o); if (v === '' || v == null || v === false || (Array.isArray(v) && !v.length)) delete t[last]; else t[last] = v; };
const TIERSEL = v => '<option value=""></option>' + D.tiers.map((t, i) => `<option value="${i}"${v === i ? ' selected' : ''}>${t.code}</option>`).join('');
function bringRow(b = {}) {
  const kind = 'gate' in b ? 'gate' : 'observer' in b ? 'observer' : 'thing';
  return `<div class="r"><select data-c="from">${TIERSEL(b.from)}</select><select data-c="kind">${['thing', 'gate', 'observer'].map(k => `<option${k === kind ? ' selected' : ''}>${k}</option>`).join('')}</select><input type="text" class="v" data-c="value" value="${esc(b[kind] || '')}" placeholder="thing key, gate sentence, or function key"><button type="button" data-do="unrow" title="Remove">×</button><input type="text" data-c="extra" value="${esc(b.when || b.at || '')}" placeholder="thing: condition (optional) · gate: merge or release"><input type="text" data-c="source" value="${esc(b.source || '')}" placeholder="source: a rule id, or who said it and when"></div>`;
}
function field([path, label, type], entry, raw) {
  const v = at(entry, path), [t, src] = type.split(':'), id = `data-f="${path}" data-t="${t}"`;
  const keys = !src ? [] : src.includes('|') ? src.split('|') : src === 'icons' ? Object.keys(D.icons) : Object.keys(raw[src.replace('+any', '')]).concat(src.endsWith('+any') ? ['any'] : []);
  const opts = keys.map(k => `<option${k === v ? ' selected' : ''}>${esc(k)}</option>`).join('');
  if (t === 'bool') return `<label class="check"><input type="checkbox" ${id}${v ? ' checked' : ''}><span>${label}</span></label>`;
  const body = t === 'text' ? `<input type="text" ${id} value="${esc(v == null ? '' : v)}">`
    : t === 'area' ? `<textarea ${id}>${esc(v || '')}</textarea>`
    : t === 'lines' ? `<textarea ${id}>${esc((v || []).join('\n'))}</textarea>`
    : t === 'json' ? `<textarea class="code" ${id}>${v ? esc(JSON.stringify(v, null, 2)) : ''}</textarea>`
    : t === 'tier' ? `<select ${id}>${TIERSEL(v)}</select>`
    : t === 'pick' ? `<select ${id}>${opts}</select>`
    : t === 'opt' ? `<select ${id}><option value=""></option>${opts}</select>`
    : t === 'many' ? `<div class="many" ${id}>${keys.map(k => `<label><input type="checkbox" value="${esc(k)}"${(v || []).includes(k) ? ' checked' : ''}><span>${esc(k)}</span></label>`).join('')}</div>`
    : `<div class="rowset" ${id}>${(v || []).map(bringRow).join('')}</div><button type="button" class="lnk" data-do="row">Add a line</button>`;
  return t === 'many' || t === 'rows' ? `<div><label><span>${label}</span></label>${body}</div>` : `<label><span>${label}</span>${body}</label>`;
}
function readField(el) {
  const t = el.dataset.t;
  if (t === 'bool') return el.checked;
  if (t === 'lines') return el.value.split('\n').map(x => x.trim()).filter(Boolean);
  if (t === 'json') return el.value.trim() ? JSON.parse(el.value) : null;
  if (t === 'tier') return el.value === '' ? null : +el.value;
  if (t === 'many') return [...el.querySelectorAll('input:checked')].map(i => i.value);
  if (t === 'rows') return [...el.querySelectorAll('.r')].map(r => {
    const g = c => r.querySelector(`[data-c="${c}"]`).value.trim(), kind = g('kind'), b = { from: +g('from') || 0, [kind]: g('value') };
    if (g('extra')) b[kind === 'gate' ? 'at' : 'when'] = g('extra');
    if (g('source')) b.source = g('source');
    return b;
  }).filter(b => b.thing || b.gate || b.observer);
  return el.value.trim();
}
function closeEditor() { const d = document.querySelector('.drawer'); if (d) d.remove(); }
async function openEditor(kind, key, preset = {}) {
  const raw = await call('data'), schema = SCHEMA[kind], entry = key ? JSON.parse(JSON.stringify(raw[kind][key])) : preset;
  closeEditor();
  const d = document.createElement('aside'); d.className = 'drawer';
  d.innerHTML = `<header><b>${key ? 'Edit' : 'New'} ${schema.one}</b><button type="button" data-do="close">Close</button></header><form>
    <label><span>Key</span><input type="text" id="ekey" value="${esc(key || '')}"${schema.fixed ? ' disabled' : ''} placeholder="lower-case, hyphens"></label>
    ${schema.fields.map(f => field(f, entry, raw)).join('')}</form><p class="err" hidden></p>
    <footer>${key && !schema.fixed ? '<button type="button" class="del" data-do="delete">Delete</button>' : ''}<span class="sp"></span><button type="button" data-do="close">Cancel</button><button type="button" class="go" data-do="save">Save</button></footer>`;
  document.body.appendChild(d);
  const fail = m => { const e = d.querySelector('.err'); e.textContent = m; e.hidden = false; };
  const sent = p => p.then(() => location.reload(), r => (r.json ? r.json().then(j => fail(j.error), () => fail('The save failed.')) : fail('The site server is not answering.')));
  d.onclick = e => {
    const act = e.target.dataset && e.target.dataset.do; if (!act) return;
    if (act === 'close') closeEditor();
    if (act === 'row') e.target.previousElementSibling.insertAdjacentHTML('beforeend', bringRow());
    if (act === 'unrow') e.target.closest('.r').remove();
    if (act === 'delete') { if (e.target.dataset.sure) sent(call(`entity/${kind}/${key}/delete`, {})); else { e.target.dataset.sure = 1; e.target.textContent = `Really delete ${key}?`; } }
    if (act === 'save') {
      const out = JSON.parse(JSON.stringify(entry));
      try { d.querySelectorAll('[data-f]').forEach(el => put(out, el.dataset.f, readField(el))); } catch (err) { return fail('The JSON field does not parse: ' + err.message); }
      if ('from_tier' in entry || kind === 'documents') out.from_tier = out.from_tier || 0;
      const newKey = $('ekey').value.trim();
      sent(call(`entity/${kind}/${key || newKey}`, { key: newKey, entry: out }));
    }
  };
}
document.addEventListener('click', e => {
  const b = e.target.closest && e.target.closest('[data-edit], [data-new]'); if (!b || C.on) return;
  if (b.dataset.edit) { const [kind, key] = b.dataset.edit.split(':'); openEditor(kind, key); }
  else openEditor(b.dataset.new, null, b.dataset.new === 'tags' ? { group: b.dataset.group, icon: 'tag' } : b.dataset.new === 'documents' ? { written_by: { role: 'builder' }, checked_by: { role: 'reviewer' }, goes_to: ['reviewer'], from_tier: 2, proposed: true, rules: [] } : {});
});
document.addEventListener('keydown', e => { if (e.key === 'Escape') closeEditor(); });
$('line').oninput = renderFlow;
render();
</script>
</html>
"""


def main():
    facets = yaml.safe_load((CATALOG / "facets.yaml").read_text())["facets"]
    source = yaml.safe_load((ROOT / "standard" / "flow" / "documents.yaml").read_text())
    registry = yaml.safe_load((ROOT / "standard" / "flow" / "tags.yaml").read_text())
    icons = {path.stem: re.search(r"<svg[^>]*>(.*)</svg>", path.read_text(), re.S).group(1).strip() for path in sorted((ROOT / "tools" / "icons").glob("*.svg"))}
    # A tag is used only if it is defined, and it may only point at things that exist.
    for key, tag in registry["tags"].items():
        problems = [f"implies {t}" for t in tag.get("implies", []) if t not in registry["tags"]]
        problems += [f"thing {b['thing']}" for b in tag.get("brings", []) if "thing" in b and b["thing"] not in source["documents"]]
        problems += [f"observer {b['observer']}" for b in tag.get("brings", []) if "observer" in b and b["observer"] not in source["functions"]]
        problems += [f"icon {tag['icon']}"] if tag["icon"] not in icons else []
        problems += [f"step {b.get('at')} (merge or release)" for b in tag.get("brings", []) if "gate" in b and b.get("at") not in ("merge", "release")]
        problems += ["a line under brings with no thing, gate or observer" for b in tag.get("brings", []) if not any(k in b for k in ("thing", "gate", "observer"))]
        problems += [f"group {tag['group']}"] if tag["group"] not in registry["groups"] else []
        if problems:
            raise SystemExit(f"tags.yaml, {key}: not defined: {problems}")
    for key, doc in source["documents"].items():
        people = [doc["written_by"], doc["checked_by"]]
        problems = [f"role {w['role']}" for w in people if w["role"] not in source["roles"] and w["role"] != "any"]
        problems += [f"function {w['function']}" for w in people if w.get("function") and w["function"] not in source["functions"]]
        problems += [f"role {r}" for r in doc["goes_to"] if r not in source["roles"]]
        if problems:
            raise SystemExit(f"documents.yaml, {key}: not defined: {problems}")
    missing = [k for k in LEVELS if k not in source["autonomy"]] + [k for k in ("owner", "communicator", "bookkeeper", "builder", "reviewer", "observer") if k not in source["roles"]]
    missing += [f"icon {a['icon']}" for a in source["autonomy"].values() if a["icon"] not in icons]
    if missing:
        raise SystemExit(f"documents.yaml: the flow needs these and they are not defined: {missing}")
    rules = []
    for path in sorted((CATALOG / "rules").glob("*.yaml")):
        rules += yaml.safe_load(path.read_text())["rules"]
    tier = lambda r: int(r["maturity_tier"][1])
    former = {}
    for rule in rules:
        old = rule.get("former_identifiers") or []
        for name in [old] if isinstance(old, str) else old:
            former[name] = rule
    missing = [name for name in QUOTED if name not in former]
    if missing:
        raise SystemExit(f"rules quoted on the page are not in the catalog: {missing}")
    docs = {}
    for key, doc in source["documents"].items():
        prefixes = doc.get("rules") or []
        found = sorted((name for name in former if any(name.startswith(p) for p in prefixes)))
        unmatched = [p for p in prefixes if not any(name.startswith(p) for name in former)]
        if unmatched:
            raise SystemExit(f"documents.yaml, {key}: no rule matches {unmatched}")
        docs[key] = {**doc, "rules": [{"title": former[n]["title"], "tier": tier(former[n])} for n in found]}
    rules = [r for r in rules if r["applicability"] != "meta"]
    at_gate = lambda r: r["verification_frequency"] in ("commit", "pr")
    data = {
        "tiers": [{"code": code, "name": v["name"], "means": v["means"]} for code, v in facets["maturity_tier"]["values"].items()],
        "roles": source["roles"], "functions": source["functions"], "docs": docs, "tags": registry["tags"], "groups": registry["groups"],
        "owns": {k: r.get("owns", "") for k, r in source["roles"].items()},
        "autonomy": [{"key": k, **source["autonomy"][k]} for k in LEVELS],
        "quoted": {name: former[name]["requirement"] for name in QUOTED},
        "gate": [{"title": r["title"], "tier": tier(r), "method": r["verification_method"], "pack": r["applicability"]} for r in rules if at_gate(r)],
        "rules": [{"tier": tier(r), "pack": r["applicability"]} for r in rules],
        "version": (ROOT / "standard" / "VERSION").read_text().strip(),
        "icons": icons,
    }
    browser = (CATALOG / "index.html").read_text()
    embed = lambda text: text.replace("</", "<\\/")
    OUT.write_text(PAGE.replace("__DATA__", embed(json.dumps(data))).replace("__BROWSER__", embed(json.dumps(browser))))
    print(f"wrote {OUT}: {len(docs)} documents, {sum(len(d['rules']) for d in docs.values())} rules behind them, {len(data['gate'])} verifications before merge")


if __name__ == "__main__":
    main()
