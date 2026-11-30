#!/usr/bin/env node
/* Render a code snippet as an Instagram slide: editor window with file name, line numbers and
 * syntax highlighting, plus an optional one-line explanation above it.
 *
 *   node scripts/code-card.js --out FILE --code SNIPPET_FILE --lang js|python|... --file "game3d.js"
 *        [--note "Only the character is 3D"]  (lines must fit 45 chars at 32px) [--size feed|story|square] [--accent #3b82f6] [--highlight 3-5]
 *
 * --highlight: 1-based line range drawn with an accent bar (the line that matters). */
'use strict';
const fs = require('fs');
const path = require('path');
const { chromium } = require('playwright');
const hljs = require('highlight.js');

const SIZES = { feed: [1080, 1350], story: [1080, 1920], square: [1080, 1080] };
const KEYS = ['out', 'code', 'lang', 'file', 'note', 'size', 'accent', 'highlight'];

function parseArgs(argv) {
  const opts = { size: 'feed', accent: '#3b82f6', note: '', highlight: '' };
  for (let i = 0; i < argv.length; i += 2) {
    const key = argv[i].replace(/^--/, '');
    if (!KEYS.includes(key)) throw new Error(`Unknown argument: ${argv[i]}`);
    opts[key] = argv[i + 1];
  }
  for (const required of ['out', 'code', 'lang', 'file']) if (!opts[required]) throw new Error(`--${required} is required`);
  if (!SIZES[opts.size]) throw new Error(`--size must be one of ${Object.keys(SIZES).join(', ')}`);
  return opts;
}

const esc = (s) => String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');

function render(o, width, height) {
  const source = fs.readFileSync(o.code, 'utf8').replace(/\s+$/, '');
  const highlighted = hljs.highlight(source, { language: o.lang }).value.split('\n');
  const [hFrom, hTo] = o.highlight ? o.highlight.split('-').map(Number) : [0, -1];
  const longest = Math.max(...source.split('\n').map((l) => l.length));
  const fontSize = 32;  // legible on a phone (>= 28px at 1080 wide)
  const maxChars = Math.floor(880 / (fontSize * 0.6));
  if (longest > maxChars) throw new Error(`longest line has ${longest} chars; max ${maxChars} at ${fontSize}px: wrap the snippet`);
  const theme = fs.readFileSync(require.resolve('highlight.js/styles/github-dark.css'), 'utf8');
  const lines = highlighted
    .map((html, i) => `<div class="ln${i + 1 >= hFrom && i + 1 <= (hTo || hFrom) ? ' hl' : ''}"><i>${i + 1}</i><code>${html || ' '}</code></div>`)
    .join('');
  return `<!doctype html><html><head><meta charset="utf-8">
<link href="https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@500;700&family=JetBrains+Mono:wght@400;600&display=swap" rel="stylesheet">
<style>${theme}
*{margin:0;box-sizing:border-box}
body{width:${width}px;height:${height}px;background:radial-gradient(circle at 20% 0%,#13224a,#05070d 60%);font-family:"Space Grotesk",sans-serif;color:#f1f4f9;display:flex;flex-direction:column;justify-content:center;padding:80px 64px;gap:40px}
.note{font-size:48px;line-height:1.15;font-weight:700;letter-spacing:-.02em;max-width:920px}
.win{background:#0d1117;border:1px solid #263049;border-radius:24px;overflow:hidden;box-shadow:0 30px 80px rgba(0,0,0,.5)}
.bar{display:flex;align-items:center;gap:10px;padding:18px 24px;border-bottom:1px solid #1d2638;font:500 22px "JetBrains Mono",monospace;color:#8b97ad}
.bar b{width:14px;height:14px;border-radius:50%;background:#2a3245;display:inline-block}
.bar span{margin-left:12px}
.code{padding:22px 0;font:400 ${fontSize}px/1.55 "JetBrains Mono",monospace}
.ln{display:flex;padding:0 28px 0 0;border-left:5px solid transparent}
.ln i{font-style:normal;color:#3d4a63;width:64px;text-align:right;padding-right:22px;flex:none;user-select:none}
.ln code{white-space:pre;font:inherit;background:none}
.ln.hl{background:rgba(59,130,246,.12);border-left-color:${o.accent}}
.ln.hl i{color:${o.accent}}
</style></head><body>
${o.note ? `<div class="note">${esc(o.note)}</div>` : ''}
<div class="win"><div class="bar"><b></b><b></b><b></b><span>${esc(o.file)}</span></div><div class="code">${lines}</div></div>
</body></html>`;
}

async function main() {
  const o = parseArgs(process.argv.slice(2));
  const [width, height] = SIZES[o.size];
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width, height } });
  await page.setContent(render(o, width, height), { waitUntil: 'networkidle' });
  const overflow = await page.evaluate(() => document.body.scrollHeight > innerHeight + 2);
  if (overflow) throw new Error('snippet too tall for the slide: cut lines or use --size story');
  fs.mkdirSync(path.dirname(path.resolve(o.out)), { recursive: true });
  await page.screenshot({ path: o.out });
  await browser.close();
  console.log(o.out);
}

main().catch((e) => { console.error(e.message); process.exit(1); });
