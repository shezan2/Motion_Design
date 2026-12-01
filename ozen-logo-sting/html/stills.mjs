#!/usr/bin/env node
// Render chosen frames of the page to PNG stills (one browser, deterministic renderFrame(t)).
//   node stills.mjs --page index.html --frames 0,20,70 --out ../preview/stills [--scale 0.5] [--prefix s]
import http from 'node:http';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';

const ROOT = path.dirname(fileURLToPath(import.meta.url));
const args = Object.fromEntries(process.argv.slice(2).reduce((a, v, i, arr) => (v.startsWith('--') ? a.concat([[v.slice(2), arr[i + 1]]]) : a), []));
const page = args.page || 'index.html', out = path.resolve(args.out || 'stills'), scale = Number(args.scale || 1), prefix = args.prefix || 'f';
const frames = String(args.frames || '0').split(',').map((s) => Number(s.trim()));
fs.mkdirSync(out, { recursive: true });

const MIME = { '.html': 'text/html', '.js': 'text/javascript', '.json': 'application/json', '.png': 'image/png', '.webp': 'image/webp', '.woff2': 'font/woff2' };
const srv = http.createServer((req, res) => {
  const rel = decodeURIComponent(new URL(req.url, 'http://x').pathname);
  const file = path.join(ROOT, rel);
  if (!file.startsWith(ROOT) || !fs.existsSync(file) || !fs.statSync(file).isFile()) { res.writeHead(404); return res.end(); }
  res.writeHead(200, { 'content-type': MIME[path.extname(file)] || 'application/octet-stream' });
  fs.createReadStream(file).pipe(res);
});
await new Promise((r) => srv.listen(0, '127.0.0.1', r));
const { chromium } = await import(pathToFileURL(path.join(ROOT, 'node_modules', 'playwright', 'index.mjs')).href);
const browser = await chromium.launch();
const p = await browser.newPage({ viewport: { width: 64, height: 64 } });
p.on('pageerror', (e) => console.error('pageerror:', e.message));
await p.goto(`http://127.0.0.1:${srv.address().port}/${page}?scale=${scale}${args.query ? "&" + args.query : ""}`);
const info = await p.evaluate(async () => { try { return await window.__director.ready; } catch (e) { return { error: String(e) }; } });
if (info.error) { console.error(info.error); process.exit(2); }
for (const f of frames) {
  const url = await p.evaluate((t) => { window.__director.renderFrame(t); return document.getElementById('stage').toDataURL('image/png'); }, f / info.fps);
  const file = path.join(out, `${prefix}${String(f).padStart(3, '0')}.png`);
  fs.writeFileSync(file, Buffer.from(url.split(',')[1], 'base64'));
  console.log('wrote', file);
}
await browser.close(); srv.close();
