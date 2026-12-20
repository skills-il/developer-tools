#!/usr/bin/env node
// Captures the three listing images at the sizes the Skills IL submit form re-encodes to:
//   screenshot_mobile.png   780x1688  (a 390x844 phone at 2x)
//   screenshot_desktop.png  1440x900
//   logo.png                512x512   (only with --logo-svg, rendered from your SVG)
//
// Run from the App's folder, after `npm install` (it uses the App's own Playwright):
//   node <skill>/scripts/capture_listing_images.mjs --url https://<name>.vercel.app --out ../<name>-listing [--logo-svg logo.svg]
//
// Exit 0 when every requested image was written, 1 on a usage error, 2 when capture failed.
import { createRequire } from 'node:module';
import { mkdirSync, readFileSync, existsSync } from 'node:fs';
import { join, resolve, sep } from 'node:path';

function arg(name) {
  const i = process.argv.indexOf(`--${name}`);
  return i > -1 ? process.argv[i + 1] : undefined;
}

const url = arg('url');
const outArg = arg('out');
const logoSvg = arg('logo-svg');
if (!url || !/^https?:\/\//.test(url) || !outArg) {
  // --out is required: a default inside the App folder would leave untracked files next to the tag.
  console.error('usage: capture_listing_images.mjs --url <demo url> --out <folder outside the App repo> [--logo-svg logo.svg]');
  process.exit(1);
}
const out = resolve(outArg);
// Refuse a folder inside the App repo: untracked images next to the tag fail the clean-tree check.
if (existsSync(resolve('.git')) && (out === resolve('.') || out.startsWith(resolve('.') + sep))) {
  console.error(`--out ${outArg} is inside this repo; use a folder next to it, such as ../<name>-listing`);
  process.exit(1);
}
if (logoSvg && !existsSync(logoSvg)) {
  console.error(`--logo-svg: ${logoSvg} not found`);
  process.exit(1);
}

// Resolve Playwright from the App (cwd), not from this script's folder.
const requireFromApp = createRequire(join(process.cwd(), 'package.json'));
let chromium;
for (const name of ['@playwright/test', 'playwright']) {
  try {
    ({ chromium } = requireFromApp(name));
    break;
  } catch {}
}
if (!chromium) {
  console.error('Playwright not found in this App. Run `npm install`, then `npx playwright install chromium`.');
  process.exit(2);
}

mkdirSync(out, { recursive: true });
const shots = [
  { file: 'screenshot_mobile.png', viewport: { width: 390, height: 844 }, deviceScaleFactor: 2, isMobile: true, hasTouch: true },
  { file: 'screenshot_desktop.png', viewport: { width: 1440, height: 900 }, deviceScaleFactor: 1 },
];

let browser;
try {
  browser = await chromium.launch();
  for (const s of shots) {
    const ctx = await browser.newContext({ viewport: s.viewport, deviceScaleFactor: s.deviceScaleFactor, isMobile: !!s.isMobile, hasTouch: !!s.hasTouch, serviceWorkers: 'block' });
    const page = await ctx.newPage();
    // Load the page the way the weekly demo check does (load, then 2 s, no locale), so the
    // desktop screenshot it compares against matches what it will see.
    const res = await page.goto(url, { waitUntil: 'load', timeout: 45000 });
    await page.waitForTimeout(2000);
    if (!res || res.status() !== 200) throw new Error(`${url} answered ${res ? res.status() : 'nothing'}`);
    // Above the fold only: the form crops anything taller from the top anyway.
    await page.screenshot({ path: join(out, s.file), fullPage: false });
    console.log(`wrote ${join(out, s.file)} (${s.viewport.width * s.deviceScaleFactor}x${s.viewport.height * s.deviceScaleFactor})`);
    await ctx.close();
  }
  if (logoSvg) {
    const svg = readFileSync(logoSvg, 'utf8');
    const ctx = await browser.newContext({ viewport: { width: 512, height: 512 }, deviceScaleFactor: 1 });
    const page = await ctx.newPage();
    await page.setContent(`<!doctype html><html><body style="margin:0;width:512px;height:512px;overflow:hidden">${svg.replace('<svg', '<svg width="512" height="512"')}</body></html>`);
    await page.screenshot({ path: join(out, 'logo.png'), omitBackground: true });
    console.log(`wrote ${join(out, 'logo.png')} (512x512)`);
    await ctx.close();
  }
} catch (e) {
  console.error(`capture failed: ${e.message}`);
  process.exitCode = 2;
} finally {
  await browser?.close();
}
