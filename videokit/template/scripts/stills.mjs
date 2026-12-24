// Render single frames as PNGs for checking the look (vk.py stills / vk.py qa call this).
// Usage: node scripts/stills.mjs [--comp=Main] [--gl=angle] 30 120 455 ...   -> out/stills/<comp>_<frame>.png
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import {bundle} from '@remotion/bundler';
import {openBrowser, renderStill, selectComposition} from '@remotion/renderer';

const args = process.argv.slice(2);
const id = args.find((a) => a.startsWith('--comp='))?.slice(7) ?? 'Main';
const gl = args.find((a) => a.startsWith('--gl='))?.slice(5) ?? null; // 'angle' = draw on the GPU
const frames = args.filter((a) => !a.startsWith('--')).map(Number);
// The bundle goes in out/.bundles/<pid> and is deleted when this run ends (see render.mjs for why); first clear
// what ended runs left: their bundles, and Chrome profiles over a day old in %TEMP%.
const bundles = path.resolve('out', '.bundles');
const bundleDir = path.join(bundles, String(process.pid));
const rm = (p) => {
  try {
    fs.rmSync(p, {recursive: true, force: true, maxRetries: 3});
  } catch {} // still in use
};
const running = (pid) => {
  try {
    return process.kill(pid, 0);
  } catch (e) {
    return e.code === 'EPERM';
  }
};
for (const d of fs.existsSync(bundles) ? fs.readdirSync(bundles) : []) if (!running(Number(d))) rm(path.join(bundles, d));
for (const d of fs.readdirSync(os.tmpdir()).filter((d) => d.startsWith('puppeteer_dev_chrome_profile-'))) {
  try {
    if (Date.now() - fs.statSync(path.join(os.tmpdir(), d)).mtimeMs > 864e5) rm(path.join(os.tmpdir(), d));
  } catch {}
}
process.on('exit', () => rm(bundleDir));
for (const s of ['SIGINT', 'SIGTERM', 'SIGBREAK']) process.on(s, () => process.exit(130));
const serveUrl = await bundle({entryPoint: path.resolve('src/index.ts'), outDir: bundleDir});
const browser = await openBrowser('chrome', {chromiumOptions: {gl}});
const composition = await selectComposition({serveUrl, id, puppeteerInstance: browser});
for (const frame of frames) {
  const f = Math.min(frame, composition.durationInFrames - 1);
  const output = path.resolve(`out/stills/${id}_${String(frame).padStart(5, '0')}.png`);
  await renderStill({composition, serveUrl, frame: f, output, puppeteerInstance: browser, imageFormat: 'png', timeoutInMilliseconds: 300000});
  console.log('rendered', frame);
}
await browser.close({silent: true});
