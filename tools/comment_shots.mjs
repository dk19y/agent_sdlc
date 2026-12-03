// Redraw the screen each open comment was made on, and save a picture of the area it points at.
//
// Usage: node tools/comment_shots.mjs <output folder> [--all]
//
// Needs the site server running (python3 tools/site_server.py) and a Chromium to drive.
// PUPPETEER_FROM names a package.json whose node_modules has puppeteer-core; CHROME names
// the browser binary. Both default to what is on the owner's machine.
import { createRequire } from 'node:module';
import { mkdirSync } from 'node:fs';
import { homedir } from 'node:os';
import { join } from 'node:path';

const SITE = process.env.SITE || 'http://127.0.0.1:8767';
const from = process.env.PUPPETEER_FROM || join(homedir(), 'editor_ap/v6/package.json');
const chrome = process.env.CHROME || join(homedir(), 'Library/Caches/ms-playwright/chromium_headless_shell-1217/chrome-headless-shell-mac-arm64/chrome-headless-shell');
const puppeteer = createRequire(from)('puppeteer-core');

const out = process.argv[2];
if (!out) { console.error('usage: node tools/comment_shots.mjs <output folder> [--all]'); process.exit(2); }
mkdirSync(out, { recursive: true });
const all = process.argv.includes('--all');
const comments = (await (await fetch(SITE + '/comments')).json()).filter(c => all || c.status === 'open');

const browser = await puppeteer.launch({ executablePath: chrome, headless: true });
for (const c of comments) {
  const page = await browser.newPage();
  const view = c.viewport || { w: 1440, h: 900 };
  await page.setViewport({ width: view.w, height: view.h, deviceScaleFactor: 2 });
  // The page restores its tier, tags and autonomy level from local storage.
  await page.evaluateOnNewDocument((kept) => { localStorage.setItem('standards2', kept); }, JSON.stringify({ tier: c.tier, tags: c.tags, auto: c.auto }));
  await page.goto(`${SITE}/#${c.view}`);
  await page.evaluate((c) => {
    const agent = document.getElementById('agent');
    if (c.agent && agent && [...agent.options].some(o => o.value === c.agent)) { agent.value = c.agent; agent.onchange({ target: agent }); }
    document.getElementById('pins').hidden = true;
    // Mark the exact point the comment was made on.
    const ring = document.createElement('div');
    ring.style.cssText = `position:absolute;left:${c.point.x - 12}px;top:${c.point.y - 12}px;width:24px;height:24px;border:2px solid #0c0c0d;box-shadow:0 0 0 2px #fff, inset 0 0 0 2px #fff;border-radius:50%;z-index:99;pointer-events:none`;
    document.body.appendChild(ring);
  }, c);
  await new Promise(r => setTimeout(r, 400));
  // The element pointed at, with room around it; never less than a readable area.
  const pad = 220, r = c.rect || { x: c.point.x, y: c.point.y, w: 0, h: 0 };
  const x = Math.max(0, Math.min(r.x, c.point.x) - pad), y = Math.max(0, Math.min(r.y, c.point.y) - pad);
  const width = Math.min(view.w - x, Math.max(r.w, 0) + 2 * pad + 400), height = Math.min(1400, Math.max(r.h, 0) + 2 * pad);
  const file = join(out, `${c.id}.png`);
  await page.screenshot({ path: file, clip: { x, y, width, height }, captureBeyondViewport: true });
  console.log(`${c.id}  [${c.view}, T${c.tier}]  ${file}\n    on: ${c.snippet || c.selector}\n    "${c.text}"`);
  await page.close();
}
await browser.close();
if (!comments.length) console.log('No open comments.');
