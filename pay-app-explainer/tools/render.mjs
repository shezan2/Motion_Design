// node tools/render.mjs <out.mp4> [fps=30] [workers=4] [from] [to]  : parallel, every frame is a pure function of time
import {open} from './lib.mjs'; import {spawn,execFileSync} from 'node:child_process'; import fs from 'node:fs'; import {fork} from 'node:child_process'; import {fileURLToPath} from 'node:url';
const a=process.argv.slice(2);
if(a[0]==='--part'){ const [,out,fps,f0,f1]=a; const {page,close}=await open(); const cdp=await page.context().newCDPSession(page);
  const ff=spawn('ffmpeg',['-v','error','-y','-f','image2pipe','-c:v','mjpeg','-framerate',fps,'-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-preset','veryfast','-crf','14','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',out],{stdio:['pipe','inherit','inherit']});
  for(let f=+f0;f<+f1;f++){ await page.evaluate(t=>window.__seek(t),f/fps); const {data}=await cdp.send('Page.captureScreenshot',{format:'jpeg',quality:95,optimizeForSpeed:true}); if(!ff.stdin.write(Buffer.from(data,'base64'))) await new Promise(r=>ff.stdin.once('drain',r)); }
  ff.stdin.end(); await new Promise((r,j)=>ff.on('close',c=>c?j(new Error('ffmpeg '+c)):r())); await close(); process.exit(0); }
const [out,fps='30',w='4',from='0',to]=a; const {info,close}=await open(); await close(); fs.writeFileSync(out.replace(/\.mp4$/,'.json'),JSON.stringify(info));
const A=Math.round(from*fps),B=Math.round((to??info.dur)*fps),n=+w*3,t0=Date.now(),parts=[...Array(n)].map((_,i)=>[A+Math.floor((B-A)*i/n),A+Math.floor((B-A)*(i+1)/n),`${out}.p${i}.mp4`]); let k=0;
await Promise.all([...Array(+w)].map(async()=>{ while(k<n){ const [x,y,p]=parts[k++]; await new Promise((r,j)=>fork(fileURLToPath(import.meta.url),['--part',p,fps,x,y]).on('exit',c=>c?j(new Error('part '+p)):r())); } }));
fs.writeFileSync(out+'.txt',parts.map(p=>`file '${fs.realpathSync(p[2])}'`).join('\n')); execFileSync('ffmpeg',['-v','error','-y','-f','concat','-safe','0','-i',out+'.txt','-c','copy',out]); parts.forEach(p=>fs.unlinkSync(p[2])); fs.unlinkSync(out+'.txt'); console.log(out,B-A,'frames in',((Date.now()-t0)/1000).toFixed(0)+'s');
