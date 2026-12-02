// Render pinned frames of the film page to PNGs, plus a contact sheet.
// usage: node tools/stills.cjs <outDir> <frame,frame,...> [scale]
const http = require('http'), fs = require('fs'), path = require('path');
const { chromium } = require('playwright');
const ROOT = path.resolve(__dirname, '..', 'html');
const TYPES = { '.html': 'text/html', '.woff2': 'font/woff2', '.svg': 'image/svg+xml', '.js': 'text/javascript' };
(async () => {
  const [out, list, scaleArg] = process.argv.slice(2);
  const frames = list.split(',').map(Number); const scale = +(scaleArg || 0.5);
  fs.mkdirSync(out, { recursive: true });
  const srv = http.createServer((q, r) => {
    const p = path.join(ROOT, decodeURIComponent(q.url.split('?')[0]) === '/' ? 'index.html' : decodeURIComponent(q.url.split('?')[0]));
    if (!p.startsWith(ROOT) || !fs.existsSync(p)) { r.writeHead(404); return r.end(); }
    r.writeHead(200, { 'content-type': TYPES[path.extname(p)] || 'application/octet-stream' }); fs.createReadStream(p).pipe(r);
  });
  await new Promise(r => srv.listen(0, '127.0.0.1', r));
  const port = srv.address().port;
  const b = await chromium.launch(); const pg = await b.newPage({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: scale });
  pg.on('pageerror', e => console.error('PAGE ERROR', e.message));
  await pg.goto(`http://127.0.0.1:${port}/index.html`); await pg.evaluate(() => window.__director.ready);
  for (const f of frames) {
    await pg.evaluate(fr => window.__director.seek(fr / 30), f);
    await pg.screenshot({ path: path.join(out, `f${String(f).padStart(4, '0')}.png`) });
  }
  await b.close(); srv.close();
})().catch(e => { console.error(e); process.exit(1); });
