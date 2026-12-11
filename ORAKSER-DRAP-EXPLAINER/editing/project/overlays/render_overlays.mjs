// Renders each cue in cues.json to a transparent 1920x1080 PNG. Usage: node render_overlays.mjs <out_dir>
import { createRequire } from 'module';
const { chromium } = createRequire(import.meta.url)(process.env.PW_PATH || 'playwright');
import { readFileSync, mkdirSync } from 'fs';
import { join, dirname } from 'path';
import { fileURLToPath } from 'url';

const here = dirname(fileURLToPath(import.meta.url));
const out = process.argv[2] || join(here, 'png');
mkdirSync(out, { recursive: true });
const cues = JSON.parse(readFileSync(join(here, 'cues.json'), 'utf8'));
const browser = await chromium.launch();
const page = await browser.newPage({ viewport: { width: 1920, height: 1080 }, deviceScaleFactor: 1 });
await page.goto('file://' + join(here, 'overlays.html'));
for (const c of cues) {
  await page.evaluate(h => { document.getElementById('b').innerHTML = h; }, c.html);
  await page.evaluate(async () => { await document.fonts.ready; await Promise.all([...document.images].map(i => i.decode())); });
  await page.screenshot({ path: join(out, c.id + '.png'), omitBackground: true });
}
console.log('rendered', cues.length);
await browser.close();
