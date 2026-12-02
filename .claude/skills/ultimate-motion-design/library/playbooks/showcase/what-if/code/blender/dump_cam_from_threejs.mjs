// BIBLIOTHEK (what-if): Kamera-Spur (30 fps x 10 Zwischenschritte) + Bildschirm-Sequenz aus der three.js-Previz für Blender.
// Kopie aus Projekt What If/html. BRAUCHT: playwright-core, Chrome, eine Previz-Seite mit window.__cam(t) und window.__screen2(t).
// Kamera-Spur (30 fps + Zwischenschritte) und Bildschirm-Bildsequenz für Blender aus der abgenommenen three.js-Previz
import { chromium } from 'playwright-core';
import http from 'http'; import fs from 'fs'; import path from 'path';
const ROOT = path.resolve('.'), S2 = process.argv.includes('--x2'), OUT = path.resolve(S2 ? '../blender/seq2' : '../blender/seq'); fs.mkdirSync(OUT, { recursive: true });
const types = { '.html': 'text/html', '.js': 'text/javascript', '.png': 'image/png', '.json': 'application/json' };
const srv = http.createServer((q, r) => { const f = path.join(ROOT, decodeURIComponent(q.url.split('?')[0])); if (!fs.existsSync(f)) { r.writeHead(404); return r.end(); } r.writeHead(200, { 'Content-Type': types[path.extname(f)] || 'application/octet-stream' }); fs.createReadStream(f).pipe(r); }).listen(0);
const port = srv.address().port;
const b = await chromium.launch({ executablePath: '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', args: ['--use-angle=metal'] });
const p = await b.newPage(); await p.goto(`http://127.0.0.1:${port}/index.html`); await p.evaluate(() => window.__director.ready);
const FPS = 30, N = 135, SUB = 10, cam = [];
for (let i = 0; i < N * SUB; i++) cam.push(await p.evaluate((t) => window.__cam(t), i / (FPS * SUB)));
if (!S2) fs.writeFileSync(path.join(OUT, '../cam.json'), JSON.stringify({ fps: FPS, sub: SUB, cam }));
if (!process.argv.includes('--cam-only')) for (let n = 0; n < N; n++) {
  const d = await p.evaluate(([t, x2]) => x2 ? window.__screen2(t) : window.__screen(t), [n / FPS, S2]);
  fs.writeFileSync(path.join(OUT, `s${String(n + 1).padStart(4, '0')}.png`), Buffer.from(d.split(',')[1], 'base64'));
}
await b.close(); srv.close(); console.log('ok');
