// node stills.mjs out_dir scale f1 f2 ...   -> out_dir/fNNNN.png (frames at 30 fps)
import http from 'node:http'; import fs from 'node:fs'; import path from 'node:path'; import { createRequire } from 'node:module';
const require = createRequire(import.meta.url); const { chromium } = require('playwright');
const [out, scale, ...frames] = process.argv.slice(2); fs.mkdirSync(out, { recursive: true });
const root = process.cwd(), types = { '.html': 'text/html', '.js': 'text/javascript', '.json': 'application/json', '.ttf': 'font/ttf', '.jpg': 'image/jpeg', '.png': 'image/png' };
const srv = http.createServer((q, r) => { const p = path.join(root, decodeURIComponent(q.url.split('?')[0])); if (!p.startsWith(root) || !fs.existsSync(p)) { r.writeHead(404); return r.end(); } r.writeHead(200, { 'content-type': types[path.extname(p)] || 'application/octet-stream' }); fs.createReadStream(p).pipe(r); });
await new Promise((res) => srv.listen(0, '127.0.0.1', res));
const b = await chromium.launch(); const pg = await b.newPage();
pg.on('console', (m) => { if (m.type() === 'error') console.log('console:', m.text()); });
await pg.goto(`http://127.0.0.1:${srv.address().port}/index.html?scale=${scale}${process.env.STILLS_QUERY || ''}`);
const info = await pg.evaluate(async () => { try { return await window.__director.ready; } catch (e) { return { error: String(e) }; } });
if (info.error || !info.width) { console.log('not ready', info, await pg.evaluate(() => window.__directorError)); process.exit(2); }
for (const fr of frames) {
  const t0 = Date.now();
  const url = await pg.evaluate(async (t) => { await window.__director.renderFrame(t); return document.getElementById('stage').toDataURL('image/png'); }, Number(fr) / 30);
  fs.writeFileSync(path.join(out, `f${String(fr).padStart(4, '0')}.png`), Buffer.from(url.split(',')[1], 'base64'));
  console.log('frame', fr, Date.now() - t0, 'ms');
}
await b.close(); srv.close();
