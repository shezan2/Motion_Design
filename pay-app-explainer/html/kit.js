// Shared kit. Everything is a pure function of time: no CSS transitions, timers or Math.random.
export const C = { ink:'#111827', ink2:'#374151', mute:'#64748B', hair:'#D5DCE6', paper:'#FFFFFF', blue:'#0F52BA', blueDk:'#0A3A8A', blueLt:'#DCE8FB',
  teal:'#0D9488', tealDk:'#0F766E', tealLt:'#CFEFEA', red:'#B91C1C', redLt:'#FBDDDA', amber:'#D97706', amberLt:'#FDECC8', navy:'#0B1B3A' };
export const clamp = (v,a=0,b=1)=>Math.min(b,Math.max(a,v));
export const lerp = (a,b,p)=>a+(b-a)*p;
export const E = { lin:x=>x, out:x=>1-Math.pow(1-x,4), expo:x=>x>=1?1:1-Math.pow(2,-10*x), in:x=>x*x*x, io:x=>x<.5?4*x*x*x:1-Math.pow(-2*x+2,3)/2 };
// progress 0..1 of a move starting at `a` lasting `d`
export const seg = (t,a,d,e=E.out)=>e(clamp((t-a)/d));
// damped spring 0→1, ~2% overshoot by default. `r` = response in s (bigger = slower)
export function spring(t,a,r=.45,z=.78){ const x=t-a; if(x<=0) return 0; const w=2*Math.PI/r, wd=w*Math.sqrt(1-z*z); return 1-Math.exp(-z*w*x)*(Math.cos(wd*x)+z*w/wd*Math.sin(wd*x)); }
export const hash = n=>{const s=Math.sin(n*127.1+311.7)*43758.5453; return s-Math.floor(s);};
export const money = n=>'$'+Math.round(n).toLocaleString('en-US');
// absolutely positioned div. style = object of css props (numbers → px)
export function el(parent, style={}, html=''){ const d=document.createElement('div'); d.style.position='absolute'; css(d,style); d.innerHTML=html; parent.appendChild(d); return d; }
const UNITLESS=new Set(['opacity','zIndex','fontWeight','lineHeight','flex','flexGrow']);
export function css(d,s){ for(const k in s) d.style[k]=(typeof s[k]==='number'&&!UNITLESS.has(k))?s[k]+'px':s[k]; return d; }
// svg in frame coordinates (1080x1920 viewBox by default)
export function svg(parent, inner, w=1080, h=1920, style={}){ const d=el(parent,{left:0,top:0,width:w,height:h,...style}); d.innerHTML=`<svg width="${w}" height="${h}" viewBox="0 0 ${w} ${h}" style="overflow:visible;display:block" fill="none">${inner}</svg>`; return d; }
// transform + opacity. x,y = offset px from the element's css position
export function put(d,{x=0,y=0,s=1,sx,sy,r=0,o=1,blur=0,origin}={}){ d.style.transform=`translate(${x.toFixed(2)}px,${y.toFixed(2)}px) rotate(${r}deg) scale(${sx??s},${sy??s})`; d.style.opacity=o; d.style.visibility=o<=.002?'hidden':'visible'; d.style.filter=blur>.1?`blur(${blur.toFixed(2)}px)`:'none'; if(origin) d.style.transformOrigin=origin; }
// draw an svg path/line on: p 0..1
export function draw(path,p){ const L=path._L??(path._L=path.getTotalLength()); path.style.strokeDasharray=L; path.style.strokeDashoffset=L*(1-clamp(p)); path.style.visibility=p<=0?'hidden':'visible'; }
export const text = (d,s)=>{ if(d._s!==s){ d._s=s; d.textContent=s; } };
// sheet of paper: white, square corners, blue-tinted shadow
export function paper(parent,{x,y,w,h,...rest}){ return el(parent,{left:x,top:y,width:w,height:h,background:C.paper,boxShadow:'0 2px 4px rgba(11,27,58,.08), 0 24px 60px rgba(11,27,58,.14)',...rest}); }
// THE form, same in every chapter. Returns {root, rows[], cell(row,col)}. cols: item, value(C), prev(D), now(E), stored(F), total(G), held(I)
export const ROWS = [ ['01 Temporary power',20000,20000,0,0], ['02 Underground pipe',60000,60000,0,0], ['03 Wiring',100000,45000,15000,5000], ['04 Light fittings',80000,0,8000,0], ['05 Fire alarm',40000,0,0,0] ];
export function form(parent,{x=90,y=300,w=900,rowH=92,title='G703',sub='Continuation sheet'}={}){
  const H=150+rowH*(ROWS.length+1)+20, root=paper(parent,{x,y,w,h:H});
  el(root,{left:36,top:30,fontSize:52,fontWeight:700,letterSpacing:-1},title);
  el(root,{left:36+title.length*34+20,top:50,fontSize:26,color:C.mute},sub);
  el(root,{right:36,top:36,fontSize:24,color:C.mute,fontFamily:'Mono',textAlign:'right',lineHeight:1.35},'PAY APP 06<br>JANUARY');
  const cw=[.30,.17,.15,.13,.10,.15].map(f=>f*(w-60)), heads=['Line','Price','Before','Now','Stored','Total'], cells={};
  const row=(vals,top,head)=>{ const r=el(root,{left:30,top,width:w-60,height:rowH,borderBottom:`${head?3:1.5}px solid ${head?C.ink:C.hair}`}); let cx=0;
    vals.forEach((v,i)=>{ r['c'+i]=el(r,{left:cx,top:0,width:cw[i]-8,height:rowH,lineHeight:rowH+'px',fontSize:head?22:(i?23:25),fontWeight:head?600:(i?500:500),color:head?C.mute:C.ink,fontFamily:i&&!head?'Mono':'Sans',textAlign:i?'right':'left',whiteSpace:'nowrap'},v); cx+=cw[i]; }); return r; };
  row(heads,130,true);
  const f=n=>n?n.toLocaleString('en-US'):'–';
  const rows=ROWS.map((a,i)=>row([a[0],f(a[1]),f(a[2]),f(a[3]),f(a[4]),f(a[2]+a[3]+a[4])],130+rowH*(i+1)));
  return { root, rows, h:H, cell:(r,c)=>rows[r]['c'+c] };
}
