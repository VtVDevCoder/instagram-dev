#!/usr/bin/env node
/* Capture Instagram-ready screenshots and Reel frames from a live page.
 *
 *   node scripts/capture.js --url URL --out DIR [--size feed|story|square]
 *        [--shot name=TARGET ...] [--reel name=TARGET:FROM-TO --seconds 12 --fps 30]
 *        [--wait 1500] [--desktop] [--hide "#nav,.credit"] [--scheme light|dark]
 *        [--storage '{"key": value}']  (localStorage set before the page loads; values are JSON-encoded unless strings)
 *
 * TARGET is a CSS selector, optionally with @fraction for sticky/scroll sections:
 *   "#hero"        -> scroll to the element's top
 *   "#game@0.42"   -> offsetTop + (offsetHeight - innerHeight) * 0.42
 * Reel: "#game:0.30-0.60[:SECONDS]" scrolls through that range and writes numbered JPEG frames
 * (SECONDS overrides --seconds for that clip; FROM == TO records a still moment).
 * Reels run on a virtual clock (Playwright page.clock): every frame advances exactly 1/fps of page time,
 * so time-based animations play at real speed no matter how slow screenshots are.
 * Rendering is mobile by default (CSS width 432px, DPR 2.5 -> 1080px wide);
 * --desktop renders at 1440px CSS width and scales down to the target size. */
'use strict';
const fs = require('fs');
const path = require('path');
const { chromium } = require('playwright');

const SIZES = { feed: [1080, 1350], story: [1080, 1920], square: [1080, 1080] };

function parseArgs(argv) {
  const opts = { size: 'feed', shots: [], reels: [], wait: 1500, seconds: 10, fps: 30, desktop: false, hide: '' };
  for (let i = 0; i < argv.length; i++) {
    const key = argv[i], value = argv[i + 1];
    switch (key) {
      case '--url': opts.url = value; i++; break;
      case '--out': opts.out = value; i++; break;
      case '--size': opts.size = value; i++; break;
      case '--shot': opts.shots.push(value); i++; break;
      case '--reel': opts.reels.push(value); i++; break;
      case '--wait': opts.wait = Number(value); i++; break;
      case '--scheme': opts.scheme = value; i++; break;
      case '--seconds': opts.seconds = Number(value); i++; break;
      case '--fps': opts.fps = Number(value); i++; break;
      case '--desktop': opts.desktop = true; break;
      case '--hide': opts.hide = value; i++; break;
      case '--storage': opts.storage = JSON.parse(value); i++; break;
      default: throw new Error(`Unknown argument: ${key}`);
    }
  }
  if (!opts.url || !opts.out) throw new Error('--url and --out are required');
  if (!SIZES[opts.size]) throw new Error(`--size must be one of ${Object.keys(SIZES).join(', ')}`);
  return opts;
}

function splitNamed(spec) {
  const eq = spec.indexOf('=');
  if (eq < 1) throw new Error(`Expected name=TARGET, got "${spec}"`);
  return [spec.slice(0, eq), spec.slice(eq + 1)];
}

async function scrollTo(page, selector, fraction) {
  const found = await page.evaluate(([sel, f]) => {
    const el = document.querySelector(sel);
    if (!el) return false;
    const top = el.getBoundingClientRect().top + window.scrollY;
    const y = f === null ? top : top + Math.max(0, el.offsetHeight - innerHeight) * f;
    window.scrollTo({ top: y, behavior: 'instant' });
    return true;
  }, [selector, fraction]);
  if (!found) throw new Error(`Selector not found: ${selector}`);
}

async function main() {
  const opts = parseArgs(process.argv.slice(2));
  const [width, height] = SIZES[opts.size];
  const cssWidth = opts.desktop ? 1440 : 432;
  const scale = width / cssWidth;
  const viewport = { width: cssWidth, height: Math.round(height / scale) };
  fs.mkdirSync(opts.out, { recursive: true });

  const browser = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
  const context = await browser.newContext({ viewport, deviceScaleFactor: scale, isMobile: !opts.desktop, hasTouch: !opts.desktop, ...(opts.scheme ? { colorScheme: opts.scheme } : {}) });
  if (opts.storage) {
    await context.addInitScript((entries) => {
      for (const [k, v] of Object.entries(entries)) localStorage.setItem(k, typeof v === 'string' ? v : JSON.stringify(v));
    }, opts.storage);
  }
  const page = await context.newPage();
  const errors = [];
  page.on('pageerror', (e) => errors.push(e.message));
  const virtualClock = opts.reels.length > 0;
  if (virtualClock) await page.clock.install();
  const advance = (ms) => (virtualClock ? page.clock.runFor(Math.round(ms)) : page.waitForTimeout(ms));
  // Tag our own visits so the site's analytics count them as tests (any src starting with "teste").
  const target = new URL(opts.url);
  if (!target.searchParams.has('src')) target.searchParams.set('src', 'teste-claude');
  await page.goto(target.toString(), { waitUntil: 'load' });
  if (opts.hide) await page.addStyleTag({ content: `${opts.hide}{visibility:hidden!important}` });
  await advance(opts.wait);

  for (const spec of opts.shots) {
    const [name, target] = splitNamed(spec);
    const [selector, frac] = target.split('@');
    await scrollTo(page, selector, frac === undefined ? null : Number(frac));
    await advance(opts.wait);
    const file = path.join(opts.out, `${name}.png`);
    await page.screenshot({ path: file });
    console.log(file);
  }

  for (const spec of opts.reels) {
    const [name, target] = splitNamed(spec);
    const [selector, range, clipSeconds] = target.split(':');
    const [from, to] = range.split('-').map(Number);
    const dir = path.join(opts.out, `${name}-frames`);
    fs.mkdirSync(dir, { recursive: true });
    const total = Math.max(2, Math.round((clipSeconds ? Number(clipSeconds) : opts.seconds) * opts.fps));
    await scrollTo(page, selector, from);
    await advance(opts.wait);
    for (let i = 0; i < total; i++) {
      const t = i / (total - 1);
      const eased = t * t * (3 - 2 * t);
      await scrollTo(page, selector, from + (to - from) * eased);
      await advance(1000 / opts.fps);
      await page.screenshot({ path: path.join(dir, `${String(i).padStart(5, '0')}.jpg`), type: 'jpeg', quality: 90 });
    }
    console.log(`${dir} (${total} frames @ ${opts.fps}fps)`);
  }

  if (errors.length) console.error(`page errors: ${errors.join(' | ')}`);
  await browser.close();
}

main().catch((e) => { console.error(e.message); process.exit(1); });
