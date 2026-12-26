// Lists every piece of metal the film draws, frame by frame (position, size, tilt, light), for the ray tracer.
// node calls.js 1920x1080 OUT.json [fps]    each frame holds the calls at shutter open and shutter close
const { chromium } = require('playwright'), http = require('http'), fs = require('fs'), path = require('path');
const ROOT = path.join(__dirname, '../..'), [w, h] = process.argv[2].split('x').map(Number), fps = +(process.argv[4] || 30);
(async () => {
  const srv = http.createServer((q, r) => { const f = path.join(ROOT, q.url.split('?')[0]); if (!f.startsWith(ROOT) || !fs.existsSync(f)) { r.statusCode = 404; return r.end() } r.setHeader('content-type', f.endsWith('.js') ? 'text/javascript' : 'text/html; charset=utf-8'); r.end(fs.readFileSync(f)) }).listen(0);
  const br = await chromium.launch(), p = await br.newPage(); await p.goto(`http://localhost:${srv.address().port}/film/render.html`);
  const out = await p.evaluate(async ([w, h, fps]) => {
    await document.fonts.load('500 40px Geist', 'Aa'); OPT.grain = false; OPT.metal = true; const cv = document.createElement('canvas'); cv.width = w; cv.height = h; const x = cv.getContext('2d'); let rec;
    CHROME.draw = (c, parts, o = {}) => { const M = c.getTransform(); rec.push({ parts: parts.map(p => ({ s: p.s, x: p.x, y: p.y, m: p.m, sx: p.sx ?? 1, sy: p.sy ?? 1, r: p.r || 0, pivot: p.pivot })), o: { ...o }, k: M.a, e: M.e, f: M.f, W: c.canvas.width, H: c.canvas.height }); return true };
    const at = t => { rec = []; draw(x, w, h, Math.min(LEN - 1e-4, t)); return rec }; const all = []; for (let f = 0; f < 41 * fps; f++) all.push([at(f / fps + 1e-6), at((f + .5) / fps - 1e-6)]); return all;
  }, [w, h, fps]);
  fs.writeFileSync(process.argv[3], JSON.stringify(out)); await br.close(); srv.close();
  let n = 0, last = ''; out.forEach(([a], f) => { n += a.length; const s = a.map(c => c.parts.map(p => p.s).join('') + (c.o.dark ? '*' : '')).join(' '); if (s !== last) { console.log(f, s || '-'); last = s } }); console.log('pieces', n);
})();
