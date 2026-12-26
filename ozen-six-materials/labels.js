// node labels.js OUTDIR  -> one transparent PNG per caption, in the brand type (Geist Medium)
const { chromium } = require('playwright'), fs = require('fs'), path = require('path'), out = process.argv[2]; fs.mkdirSync(out, { recursive: true });
const font = fs.readFileSync(path.join(__dirname, '../outtakes-launch-video/public/fonts/geist.woff2')).toString('base64');
const L = { chrome: ['One logo.<br>Six materials.', '#fff'], glass: ['Glass', '#141414'], gold: ['Gold', '#fff'], liquid: ['Liquid', '#141414'], fabric: ['Plush', '#141414'], stone: ['Stone', '#fff'] };
(async () => { const b = await chromium.launch(), p = await b.newPage({ viewport: { width: 1080, height: 260 } });
  for (const [k, [t, c]] of Object.entries(L)) { await p.setContent(`<style>@font-face{font-family:G;font-weight:100 900;src:url(data:font/woff2;base64,${font})}body{margin:0;height:260px;display:grid;place-items:start center;text-align:center;font:500 88px/1.02 G;letter-spacing:-.045em;color:${c};-webkit-font-smoothing:antialiased}</style><div>${t}</div>`); if (!await p.evaluate(async () => (await document.fonts.load('500 76px G'), document.fonts.check('500 76px G')))) throw Error('font'); await p.screenshot({ path: `${out}/${k}.png`, omitBackground: true }) }
  await b.close() })();
