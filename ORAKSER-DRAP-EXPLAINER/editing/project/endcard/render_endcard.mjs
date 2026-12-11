// Renders each endcard_*.html to a PNG at its native size (deviceScaleFactor 1 = exact delivery pixels).
// Usage: node render_endcard.mjs <out_dir>
import { createRequire } from 'module';
const { chromium } = createRequire(import.meta.url)(process.env.PW_PATH || 'playwright');
import { readdirSync } from 'fs';
import { join, dirname } from 'path';
import { fileURLToPath } from 'url';

const here = dirname(fileURLToPath(import.meta.url));
const out = process.argv[2] || here;
const sizes = { '16x9': [1920, 1080], '9x16': [1080, 1920], '1x1': [1080, 1080] };
const browser = await chromium.launch();
for (const f of readdirSync(here).filter(f => /^endcard_.*\.html$/.test(f))) {
  const key = f.match(/endcard_(.*)\.html/)[1];
  const [width, height] = sizes[key];
  const page = await browser.newPage({ viewport: { width, height }, deviceScaleFactor: 1 });
  await page.goto('file://' + join(here, f));
  await page.evaluate(() => document.fonts.ready);
  const file = join(out, `endcard_${key}.png`);
  await page.screenshot({ path: file });
  console.log('rendered', file);
  await page.close();
}
await browser.close();
