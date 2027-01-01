// node tools/seams.mjs <out dir> : 5 frames across each chapter hand-off
import {open} from './lib.mjs'; import fs from 'node:fs'; import {execFileSync} from 'node:child_process'; const o=process.argv[2]; fs.mkdirSync(o,{recursive:true});
const {page,info,close}=await open(); fs.writeFileSync(o+'/info.json',JSON.stringify(info)); let n=0;
for(const c of info.chapters.slice(1)) for(const d of [-.24,-.1,0,.1,.24]){ await page.evaluate(t=>window.__seek(t),c.start+d); await page.screenshot({path:`${o}/s${String(n++).padStart(3,'0')}.jpg`,type:'jpeg',quality:85}); }
await close(); execFileSync('ffmpeg',['-v','error','-y','-i',o+'/s%03d.jpg','-vf','scale=230:-1,tile=10x3:padding=6:color=white','-frames:v','1',o+'/sheet.jpg']); console.log(info.cues.length,'cues',info.dur.toFixed(1)+'s');
