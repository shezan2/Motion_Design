// node tools/stills.mjs <chapter 1-6> <outdir> <t1,t2,... chapter-local seconds | every:0.5[:from:to]> [cols]   → outdir/sheet.jpg (frames 360px wide) ; one time only → full-size outdir/full.jpg
import {open} from './lib.mjs'; import fs from 'node:fs'; import {execFileSync} from 'node:child_process';
const [ch,out,spec,cols='6']=process.argv.slice(2); fs.mkdirSync(out,{recursive:true}); for(const f of fs.readdirSync(out)) if(/^s\d+\.jpg$/.test(f)) fs.unlinkSync(out+'/'+f);
const {page,info,close}=await open({only:ch}); const c=info.chapters[ch-1]; console.log('dur',c.dur.toFixed(2),'phrase starts',c.P.join(' '));
let ts; if(spec.startsWith('every:')){const [,d,a=0,b=c.dur]=spec.split(':').map(Number);ts=[];for(let t=a;t<Math.min(b,c.dur);t+=d)ts.push(t)} else ts=spec.split(',').map(Number);
for(let i=0;i<ts.length;i++){await page.evaluate(t=>window.__seek(t),c.start+ts[i]); await page.screenshot({path:`${out}/s${String(i).padStart(3,'0')}.jpg`,type:'jpeg',quality:88});}
await close(); if(ts.length===1) fs.renameSync(out+'/s000.jpg',out+'/full.jpg'); else {const n=+cols; execFileSync('ffmpeg',['-v','error','-y','-start_number','0','-i',`${out}/s%03d.jpg`,'-vf',`scale=360:-1,tile=${n}x${Math.ceil(ts.length/n)}:padding=8:color=white`,'-frames:v','1','-q:v','3',`${out}/sheet.jpg`]);} console.log('frames at',ts.map(t=>t.toFixed(2)).join(' '));
