// Renders the carousel: one PNG per slide (1080x1350) and the PDF LinkedIn takes as a document post.
// Usage: node render.mjs [outDir]
import { createRequire } from 'module';
import path from 'path';
import { fileURLToPath } from 'url';

const require = createRequire(import.meta.url);
const { chromium } = require('playwright');
const here = path.dirname(fileURLToPath(import.meta.url));
const out = path.resolve(process.argv[2] || path.join(here, '..', 'out'));
const url = 'file://' + path.join(here, 'carousel.html');

const browser = await chromium.launch();
const page = await browser.newPage({ viewport: { width: 1080, height: 1350 }, deviceScaleFactor: 1 });
await page.goto(url);
await page.evaluate(() => document.fonts.ready);
await page.waitForFunction(() => [...document.images].every((i) => i.complete && i.naturalWidth > 0));

const slides = await page.$$('section.slide');
for (let i = 0; i < slides.length; i++) {
  await slides[i].screenshot({ path: path.join(out, `outtakes-14-days-${String(i + 1).padStart(2, '0')}.png`) });
}
await page.pdf({ path: path.join(out, 'outtakes-14-days.pdf'), width: '1080px', height: '1350px',
                 printBackground: true, preferCSSPageSize: true });
await browser.close();
console.log(`${slides.length} slides -> ${out}`);
