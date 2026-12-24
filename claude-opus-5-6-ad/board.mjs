// Screenshots storyboard.html to storyboard.png:  node board.mjs
import { createRequire } from 'module'; import { fileURLToPath } from 'url'; const { chromium } = createRequire('/')('playwright');
const b = await chromium.launch(), p = await b.newPage({ viewport: { width: 1920, height: 1080 }, deviceScaleFactor: 2 });
await p.goto(new URL('storyboard.html', import.meta.url).href); await p.evaluate(() => document.fonts.ready); await p.waitForTimeout(300);
await (await p.$('.board')).screenshot({ path: fileURLToPath(new URL('storyboard.png', import.meta.url)) }); await b.close();
