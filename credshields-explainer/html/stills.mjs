// node stills.mjs <outdir> <t1,t2,...> [--fmt land] [--scale 0.5]
// Renders pinned frames of film.html and a labelled contact sheet (sheet.jpg) for review.
import http from 'node:http';
import fs from 'node:fs';
import path from 'node:path';
import { execFileSync } from 'node:child_process';
import { createRequire } from 'node:module';
const require = createRequire(import.meta.url);
const { chromium } = require('playwright');
const ROOT = path.dirname(new URL(import.meta.url).pathname);
const [out, times, ...rest] = process.argv.slice(2);
const opt = { fmt: 'port', scale: '0.5' }; for (let i = 0; i < rest.length; i += 2) opt[rest[i].replace(/^--/, '')] = rest[i + 1];
const TYPES = { '.html': 'text/html', '.js': 'text/javascript', '.svg': 'image/svg+xml', '.woff2': 'font/woff2', '.json': 'application/json' };
const srv = http.createServer((q, r) => { const f = path.join(ROOT, decodeURIComponent(q.url.split('?')[0]));
  if (!f.startsWith(ROOT) || !fs.existsSync(f)) { r.writeHead(404); return r.end(); } r.writeHead(200, { 'content-type': TYPES[path.extname(f)] || 'application/octet-stream' }); fs.createReadStream(f).pipe(r); });
await new Promise((r) => srv.listen(0, '127.0.0.1', r));
fs.mkdirSync(out, { recursive: true });
const b = await chromium.launch();
const p = await b.newPage({ viewport: { width: 64, height: 64 } });
p.on('pageerror', (e) => console.error('pageerror', e.message));
await p.goto(`http://127.0.0.1:${srv.address().port}/film.html?scale=${opt.scale}${opt.fmt === 'land' ? '&fmt=land' : ''}`);
const info = await p.evaluate(() => window.__director.ready);
await p.setViewportSize({ width: info.width, height: info.height });
const files = [];
for (const t of times.split(',').map(Number)) {
  await p.evaluate((tt) => window.__director.renderFrame(tt), t);
  const f = path.join(out, `t${t.toFixed(2).padStart(5, '0')}.png`); await p.screenshot({ path: f }); files.push([f, t]);
}
await b.close(); srv.close();
const cols = Math.min(files.length, opt.fmt === 'land' ? 3 : 6);
const args = []; files.forEach(([f]) => args.push('-i', f));
const lab = files.map(([, t], i) => `[${i}:v]scale=${opt.fmt === 'land' ? 640 : 300}:-2,drawtext=text='${t.toFixed(2)}s':x=8:y=8:fontsize=22:fontcolor=yellow:box=1:boxcolor=black@0.6[v${i}]`).join(';');
const rows = Math.ceil(files.length / cols);
const layout = files.map((_, i) => `${(i % cols) ? Array.from({ length: i % cols }, (_, k) => `w${0}`).join('+') : '0'}_${Math.floor(i / cols) ? Array.from({ length: Math.floor(i / cols) }, () => 'h0').join('+') : '0'}`).join('|');
execFileSync('ffmpeg', ['-v', 'error', '-y', ...args, '-filter_complex', `${lab};${files.map((_, i) => `[v${i}]`).join('')}xstack=inputs=${files.length}:layout=${layout}:fill=gray`, '-frames:v', '1', path.join(out, 'sheet.jpg')]);
console.log('sheet:', path.join(out, 'sheet.jpg'), `${files.length} frames, ${rows} rows`);
