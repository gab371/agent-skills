#!/usr/bin/env node
import { lstat, mkdir, readdir, writeFile } from 'node:fs/promises';
import { createRequire } from 'node:module';
import { join } from 'node:path';
import { pathToFileURL } from 'node:url';
import { parseArgs } from 'node:util';

const usage = 'node scripts/check.mjs <url> --out <dir> [--frames 120] [--budget 150]';

// SECURITY-REVIEW: Only local entry points; the demo itself may load external resources.
function localURL(input) {
  const url = /^[a-z][\w+.-]*:/i.test(input) ? new URL(input) : pathToFileURL(input);
  const local = url.protocol === 'file:' ? !url.host :
    ['http:', 'https:'].includes(url.protocol) && ['localhost', '127.0.0.1', '[::1]'].includes(url.hostname);
  if (!local || url.username || url.password) throw Error('Use a local file or loopback HTTP(S) URL');
  return url.href;
}

function options() {
  const { values, positionals } = parseArgs({
    allowPositionals: true,
    options: {
      out: { type: 'string' },
      frames: { type: 'string', default: '120' },
      budget: { type: 'string', default: '150' },
    },
  });
  if (positionals.length !== 1 || !positionals[0].trim() || !values.out?.trim()) throw Error(usage);
  for (const [key, max] of [['frames', 3600], ['budget', Number.MAX_SAFE_INTEGER]]) {
    if (!/^[1-9]\d*$/.test(values[key]) || Number(values[key]) > max) {
      throw Error(`--${key} must be an integer from 1 to ${max}`);
    }
  }
  return { url: localURL(positionals[0]), out: values.out, frames: +values.frames, budget: +values.budget };
}

// Runs in the demo. Measure complete animation intervals, not screenshot overhead.
async function sample({ frames, budget }) {
  const next = () => new Promise(resolve => requestAnimationFrame(resolve));
  const intervals = [];
  const peaks = { drawCalls: null, triangles: null };
  const missing = { drawCalls: 0, triangles: 0 };
  let overBudget = 0;
  let last = await next();
  for (let i = 0; i < frames; i++) {
    const now = await next();
    intervals.push(now - last);
    last = now;
    const metrics = window.__gameDebug__?.getMetrics?.();
    for (const key of Object.keys(peaks)) {
      const value = metrics?.[key];
      if (!Number.isSafeInteger(value) || value < 0) missing[key]++;
      else {
        peaks[key] = Math.max(peaks[key] ?? 0, value);
        if (key === 'drawCalls' && value > budget) overBudget++;
      }
    }
  }
  intervals.sort((a, b) => a - b);
  const root = document.scrollingElement ?? document.documentElement;
  return {
    avgFPS: 1000 * frames / intervals.reduce((sum, ms) => sum + ms, 0),
    p99Ms: intervals[Math.ceil(frames * 0.99) - 1],
    worstMs: intervals.at(-1),
    over16_67Ms: intervals.filter(ms => ms > 16.67).length,
    over33_33Ms: intervals.filter(ms => ms > 33.33).length,
    peaks, missing, overBudget,
    overflowPx: {
      x: root.scrollWidth - root.clientWidth,
      y: root.scrollHeight - root.clientHeight,
    },
  };
}

// Decode the composited PNG in a separate, clean page; never read the game's GL buffer.
async function inspectPNG(base64) {
  const image = new Image();
  image.src = `data:image/png;base64,${base64}`;
  await image.decode();
  const canvas = document.createElement('canvas');
  canvas.width = 128;
  canvas.height = 72;
  const ctx = canvas.getContext('2d');
  ctx.drawImage(image, 0, 0, canvas.width, canvas.height);
  const { data } = ctx.getImageData(0, 0, canvas.width, canvas.height);
  const range = [0, 1, 2].map(channel => {
    let min = 255, max = 0;
    for (let i = channel; i < data.length; i += 4) {
      min = Math.min(min, data[i]);
      max = Math.max(max, data[i]);
    }
    return max - min;
  });
  return { rgbRange: range, blank: Math.max(...range) < 5 };
}

function hardware() {
  const gl = document.createElement('canvas').getContext('webgl2');
  const ext = gl?.getExtension('WEBGL_debug_renderer_info');
  return {
    logicalCPUs: navigator.hardwareConcurrency ?? null,
    memoryGB: navigator.deviceMemory ?? null,
    gpu: ext ? gl.getParameter(ext.UNMASKED_RENDERER_WEBGL) : null,
    vendor: ext ? gl.getParameter(ext.UNMASKED_VENDOR_WEBGL) : null,
  };
}

async function check(browser, inspector, { url, out, frames, budget }, name, viewport) {
  const mobile = name === 'mobile';
  const page = await browser.newPage({ viewport, isMobile: mobile, hasTouch: mobile, deviceScaleFactor: 1 });
  const result = { name, viewport, errors: [], warnings: [] };
  const fail = message => {
    if (result.errors.length < 20) result.errors.push(message.slice(0, 1500));
  };
  page.on('pageerror', error => fail(`Page exception: ${error.message}`));
  page.on('console', message => {
    const text = message.text();
    if (/validatestatus\s+false|(?:shader|webgl|glsl).*(?:error|fail)|(?:error|fail).*(?:shader|webgl|glsl)|ERROR:\s*\d+:\d+:/i.test(text)) {
      fail(`Shader: ${text}`);
    }
  });
  let timer;
  try {
    const response = await page.goto(url, { waitUntil: 'load', timeout: 30000 });
    localURL(page.url());
    if (response && !response.ok()) fail(`HTTP ${response.status()}`);
    await page.waitForTimeout(1000);
    const stats = await Promise.race([
      page.evaluate(sample, { frames, budget }),
      new Promise((_, reject) => {
        timer = setTimeout(() => reject(Error('Frame sampling timed out')), 15000 + frames * 200);
      }),
    ]);
    Object.assign(result, stats);
    for (const [key, count] of Object.entries(stats.missing)) {
      if (count) result.warnings.push(`Missing ${key} in ${count}/${frames} samples`);
    }
    if (stats.overBudget) fail(`Peak ${stats.peaks.drawCalls} draw calls exceeds ${budget}`);
    if (Math.max(stats.overflowPx.x, stats.overflowPx.y) > 1) fail('Viewport overflow');
    const png = await page.screenshot({ type: 'png', timeout: 15000 });
    const filename = `${name}.png`;
    await writeFile(join(out, filename), png, { flag: 'wx' });
    result.screenshot = filename;
    result.image = await inspector.evaluate(inspectPNG, png.toString('base64'));
    if (result.image.blank) fail('Blank or near-uniform screenshot');
  } catch (error) {
    fail(error.message);
  } finally {
    clearTimeout(timer);
    await page.close();
  }
  return result;
}

async function main() {
  const config = options();
  const { out, budget, frames } = config;
  const require = createRequire(join(process.cwd(), 'package.json'));
  const { chromium } = require('playwright');
  // SECURITY-REVIEW: Require an empty output directory and create each file exclusively.
  await mkdir(out, { recursive: true });
  if (!(await lstat(out)).isDirectory() || (await readdir(out)).length) {
    throw Error('--out must be a new or empty directory, not a symlink');
  }
  const browser = await chromium.launch({ channel: 'chrome' });
  try {
    const inspector = await browser.newPage();
    const report = {
      browser: browser.version(), hardware: await inspector.evaluate(hardware),
      frames, budget, runs: [],
    };
    for (const [name, width, height] of [['desktop', 1280, 720], ['mobile', 844, 390]]) {
      const run = await check(browser, inspector, config, name, { width, height });
      report.runs.push(run);
      for (const warning of run.warnings) console.warn(`${name}: ${warning}`);
      for (const error of run.errors) console.error(`${name}: ${error}`);
    }
    report.passed = report.runs.every(run => !run.errors.length);
    const path = join(out, 'report.json');
    await writeFile(path, JSON.stringify(report, null, 2) + '\n', { flag: 'wx' });
    console.log(`Report: ${path}`);
    if (!report.passed) process.exitCode = 1;
  } finally {
    await browser.close();
  }
}

main().catch(error => {
  console.error(error.message);
  process.exitCode = 2;
});
