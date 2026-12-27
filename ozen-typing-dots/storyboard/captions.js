// node captions.js STILLS_DIR OUT_DIR -> storyboard frames with their on-screen words, as JPEG
const { chromium } = require('playwright'), fs = require('fs'), path = require('path'), [, , src, out] = process.argv; fs.mkdirSync(out, { recursive: true });
const font = fs.readFileSync(path.join(__dirname, '../../outtakes-launch-video/public/fonts/geist.woff2')).toString('base64');
const T = { 1: ['If we made<br>typing dots.', '#141414'], 4: ['Typing for<br>11 minutes.', '#fff'], 7: ['Here it comes.', '#fff'], 9: ['If we made<br>typing dots.', '#141414', .45] };
(async () => { const b = await chromium.launch(), p = await b.newPage({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: .6 });
  for (let i = 1; i <= 9; i++) { const [t, c, o] = T[i] || ['']; await p.setContent(`<style>@font-face{font-family:G;font-weight:100 900;src:url(data:font/woff2;base64,${font})}body{margin:0;width:1080px;height:1920px;background:url(data:image/png;base64,${fs.readFileSync(`${src}/${i}.png`).toString('base64')}) 0 0/100% 100%}div{position:absolute;top:290px;width:100%;text-align:center;font:500 98px/1 G;letter-spacing:-.05em;color:${c};opacity:${o || 1}}</style><div>${t}</div>`); await p.evaluate(() => document.fonts.load('500 98px G')); await p.screenshot({ path: `${out}/${i}.jpg`, type: 'jpeg', quality: 86 }) }
  await b.close() })();
