#!/usr/bin/env node
/* Render a text card (cover / hook / CTA slide) from an HTML template to PNG.
 *
 *   node scripts/card.js --out FILE --title "..." [--kicker "..."] [--body "..."]
 *        [--bg IMAGE] [--size feed|story|square] [--theme dark|light] [--accent #hex]
 *
 * --bg: an existing screenshot used as a dimmed, blurred backdrop.
 * Text is HTML-escaped; use "\n" for line breaks in --title. */
'use strict';
const fs = require('fs');
const path = require('path');
const { chromium } = require('playwright');

const SIZES = { feed: [1080, 1350], story: [1080, 1920], square: [1080, 1080] };

function parseArgs(argv) {
  const opts = { size: 'feed', theme: 'dark', accent: '#3b82f6', kicker: '', body: '' };
  for (let i = 0; i < argv.length; i += 2) {
    const key = argv[i].replace(/^--/, '');
    if (!(key in { out: 1, title: 1, kicker: 1, body: 1, bg: 1, size: 1, theme: 1, accent: 1 })) throw new Error(`Unknown argument: ${argv[i]}`);
    opts[key] = argv[i + 1];
  }
  if (!opts.out || !opts.title) throw new Error('--out and --title are required');
  if (!SIZES[opts.size]) throw new Error(`--size must be one of ${Object.keys(SIZES).join(', ')}`);
  return opts;
}

const esc = (s) => String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');

function html(o, width, height, bgDataUrl) {
  const dark = o.theme === 'dark';
  return `<!doctype html><html><head><meta charset="utf-8">
<link href="https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@500;700&family=JetBrains+Mono:wght@500&display=swap" rel="stylesheet">
<style>
*{margin:0;box-sizing:border-box}
body{width:${width}px;height:${height}px;overflow:hidden;font-family:"Space Grotesk",sans-serif;background:${dark ? '#05070d' : '#f5f7fb'};color:${dark ? '#f1f4f9' : '#0f172a'};position:relative}
.bg{position:absolute;inset:-40px;background:url(${bgDataUrl || ''}) center/cover;filter:blur(${bgDataUrl ? 10 : 0}px) brightness(${dark ? .24 : 1.1});opacity:${bgDataUrl ? 1 : 0}}
.wrap{position:absolute;inset:0;padding:96px 88px ${height > 1400 ? 420 : 96}px;display:flex;flex-direction:column;justify-content:flex-end}
.k{font:500 30px "JetBrains Mono",monospace;color:${o.accent};margin-bottom:28px}
h1{font-size:${height > 1400 ? 112 : 96}px;line-height:1.02;letter-spacing:-.035em;font-weight:700;white-space:pre-line}
p{font-size:38px;line-height:1.4;margin-top:32px;color:${dark ? '#c3cad8' : '#334155'};max-width:880px}
.bar{position:absolute;left:88px;top:${height > 1400 ? 300 : 96}px;width:64px;height:64px;background:${o.accent}}
</style></head><body><div class="bg"></div><div class="bar"></div><div class="wrap">
${o.kicker ? `<div class="k">${esc(o.kicker)}</div>` : ''}<h1>${esc(o.title).replace(/\\n/g, '\n')}</h1>${o.body ? `<p>${esc(o.body)}</p>` : ''}
</div></body></html>`;
}

async function main() {
  const o = parseArgs(process.argv.slice(2));
  const [width, height] = SIZES[o.size];
  let bgDataUrl = '';
  if (o.bg) {
    const ext = path.extname(o.bg).slice(1).toLowerCase() === 'png' ? 'png' : 'jpeg';
    bgDataUrl = `data:image/${ext};base64,${fs.readFileSync(o.bg).toString('base64')}`;
  }
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width, height } });
  await page.setContent(html(o, width, height, bgDataUrl), { waitUntil: 'networkidle' });
  fs.mkdirSync(path.dirname(path.resolve(o.out)), { recursive: true });
  await page.screenshot({ path: o.out });
  await browser.close();
  console.log(o.out);
}

main().catch((e) => { console.error(e.message); process.exit(1); });
