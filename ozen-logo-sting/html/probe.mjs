// Dump ground-truth element positions for every frame (screen px at scale 1) as JSON lines.
import http from 'node:http'; import fs from 'node:fs'; import path from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';
const ROOT = path.dirname(fileURLToPath(import.meta.url));
const page = process.argv[2] || 'index.html';
const srv = http.createServer((req, res) => { const f = path.join(ROOT, decodeURIComponent(new URL(req.url, 'http://x').pathname)); if (!f.startsWith(ROOT) || !fs.existsSync(f) || !fs.statSync(f).isFile()) { res.writeHead(404); return res.end(); } res.writeHead(200); fs.createReadStream(f).pipe(res); });
await new Promise((r) => srv.listen(0, '127.0.0.1', r));
const { chromium } = await import(pathToFileURL(path.join(ROOT, 'node_modules', 'playwright', 'index.mjs')).href);
const b = await chromium.launch(); const p = await b.newPage();
await p.goto(`http://127.0.0.1:${srv.address().port}/${page}?scale=1`);
const info = await p.evaluate(async () => await window.__director.ready);
const rows = await p.evaluate((n) => { const o = []; for (let i = 0; i < n; i++) o.push(window.__ozenProbe(i / 30)); return o; }, Math.round(info.duration * info.fps));
console.log(JSON.stringify(rows)); await b.close(); srv.close();
