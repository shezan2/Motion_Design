// node render.js --look metal|flat --size 1920x1080 --out seg.mp4 [--from 0 --to 1230] [--fps 30] [--still 90,300 (writes PNGs next to --out)]
const { chromium } = require('playwright'), http = require('http'), fs = require('fs'), path = require('path'), { spawn } = require('child_process');
const arg = (k, d) => { const i = process.argv.indexOf('--' + k); return i < 0 ? d : process.argv[i + 1] };
const ROOT = path.join(__dirname, '..'), [w, h] = arg('size', '1920x1080').split('x').map(Number), fps = +arg('fps', 30), out = arg('out'), still = arg('still'), a = +arg('from', 0), b = +arg('to', 41 * fps);
(async () => {
  let ff, sink;
  const enc = file => spawn('ffmpeg', ['-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', `${w}x${h}`, '-r', fps, '-i', '-', ...(file.endsWith('.png') ? ['-frames:v', '1'] : ['-vf', 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p', '-c:v', 'libx264', '-preset', 'medium', '-crf', '14', '-g', '30', '-threads', '2', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-color_range', 'tv']), file], { stdio: ['pipe', 'inherit', 'inherit'] });
  const srv = http.createServer((q, r) => {
    if (q.method === 'POST') { const c = []; q.on('data', d => c.push(d)); q.on('end', () => { const go = () => r.end('ok'); ff.stdin.write(Buffer.concat(c)) ? go() : ff.stdin.once('drain', go) }); return }
    const f = path.join(ROOT, q.url.split('?')[0]); if (!f.startsWith(ROOT) || !fs.existsSync(f) || !fs.statSync(f).isFile()) { r.statusCode = 404; return r.end() }
    r.setHeader('content-type', f.endsWith('.js') ? 'text/javascript' : 'text/html; charset=utf-8'); r.end(fs.readFileSync(f));
  }).listen(0);
  const br = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--disable-gpu-watchdog'] }), p = await br.newPage(); p.on('pageerror', e => { console.error('PAGE', e.message); process.exit(1) });
  await p.goto(`http://localhost:${srv.address().port}/film/render.html`); const ok = await p.evaluate(([w, h, m]) => setup(w, h, m), [w, h, arg('look', 'metal') === 'metal']);
  if (!ok[0] || !ok[1]) { console.error('font or metal missing', ok); process.exit(1) }
  const list = still ? still.split(',').map(Number) : null, end = f => new Promise(r => { f.on('close', c => { if (c) { console.error('ffmpeg', c); process.exit(1) } r() }); f.stdin.end() });
  if (list) for (const f of list) { ff = enc(`${out}_${f}.png`); const t = Date.now(); await p.evaluate(([f, n]) => frame(f, n), [f, fps]); await end(ff); console.log(f, Date.now() - t, 'ms') }
  else { ff = enc(out + '.part.mp4'); for (let f = a; f < b; f++) { await p.evaluate(([f, n]) => frame(f, n), [f, fps]); if (f % 15 === 0) fs.writeFileSync(out + '.log', `${f - a}/${b - a}`) } await end(ff); fs.renameSync(out + '.part.mp4', out); fs.writeFileSync(out + '.log', 'done') }
  await br.close(); srv.close();
})();
