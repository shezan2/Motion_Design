import { timeline } from './script.js'; import * as K from './kit.js';
const q=new URLSearchParams(location.search), only=q.get('only')?+q.get('only'):null, F=document.getElementById('f'), TL=timeline(), S=[];
window.__ready=(async()=>{ await Promise.all(['500 20px Sans','700 20px Sans','500 20px Mono'].map(f=>document.fonts.load(f)));
  for(const c of TL){ if(only&&c.i+1!==only) continue;
    const root=document.createElement('div'); root.className='ch'; root.style.background=c.bg; root.style.color=c.dark?'#fff':K.C.ink; F.appendChild(root);
    const stage=K.el(root,{left:0,top:0,width:1080,height:1920});
    const mod=(await import(`./ch/ch${c.i+1}.js`)).default; const api=mod({stage,root,P:c.P.map(x=>x.a),dur:c.dur,K,chapter:c});
    const title=K.el(root,{left:90,top:140,fontSize:38,fontWeight:600,color:c.dark?'#A9C4F5':K.C.blue},c.title);
    const caps=c.P.map(({p})=>{ if(p.end) return null; const d=document.createElement('div'); d.className='cap'; root.appendChild(d);
      if(typeof p==='string') d.innerHTML=`<div class=s></div>`,d.firstChild.textContent=p; else { d.innerHTML='<div class=t></div><div class=d></div>'; d.children[0].textContent=p.t; d.children[1].textContent=p.d; d.children[0].style.color=c.dark?'#7FE3D6':K.C.blue; } return d; });
    S.push({c,root,api,title,caps}); }
  return {dur:TL.at(-1).start+TL.at(-1).dur,chapters:TL.map(c=>({start:c.start,dur:c.dur,P:c.P.map(x=>+x.a.toFixed(2))})),cues:S.map(s=>(s.api.cues||[]).map(u=>({...u,t:+(u.t+s.c.start).toFixed(3)}))).flat()}; })();
const X=.5; // chapter hand-off: old frame accelerates up, new one decelerates in behind it; fastest at the seam
window.__seek=t=>{ for(const {c,root,api,title,caps} of S){ const u=t-c.start, last=c.i===TL.length-1, first=c.i===0||only;
    const vis=u>=(first?-1e-6:-X/2)&&(last||only||u<c.dur+X/2); root.style.visibility=vis?'visible':'hidden'; root.style.display=vis?'':'none'; if(!vis) continue;
    const io=p=>p<.5?4*p*p*p:1-Math.pow(-2*p+2,3)/2; let y=0;
    if(!first&&u<X/2) y=1920*(1-io((u+X/2)/X)); if(!last&&!only&&u>c.dur-X/2) y=-1920*io((u-c.dur+X/2)/X);
    root.style.transform=`translate3d(0,${y.toFixed(2)}px,0)`; api.frame(u);
    const endP=c.P.find(x=>x.p.end); title.style.opacity=endP?1-K.seg(u,endP.a-.25,.25,K.E.lin):1;
    caps.forEach((d,i)=>{ if(!d) return; const {a,b,p}=c.P[i], term=typeof p!=='string', In=K.seg(u,a,.38,K.E.expo), lastCap=i===c.P.length-1, out=lastCap?0:K.seg(u,b-.16,.16,K.E.in);
      if(u<a||(!lastCap&&u>=b)){ d.style.visibility='hidden'; return; } d.style.visibility='visible'; d.style.opacity=1-out; d.style.transform=`translateY(${(1-In)*36-out*16}px)`;
      if(term){ d.children[0].style.clipPath=`inset(-10% ${(1-K.seg(u,a,.42,K.E.out))*100}% -20% 0)`; d.children[1].style.opacity=K.seg(u,a+.18,.3,K.E.lin); } else d.style.opacity=Math.min(1-out,K.seg(u,a,.16,K.E.lin)); }); } };
