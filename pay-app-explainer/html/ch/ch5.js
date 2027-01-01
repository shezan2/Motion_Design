// Under the hood. One small reader box is carried through the whole chapter: wide machine → downloaded box → tuned box → island in the moat.
export default function({stage,P,dur,K}){
  const {el,svg,put,draw,seg,spring,E,C,clamp,lerp,text}=K;
  const LB='#A9C4F5', MINT='#7FE3D6', STEEL='#16315F', DEEP='#0F2650', AMB='#F5B65A';
  const center={display:'flex',alignItems:'center',justifyContent:'center',whiteSpace:'nowrap'};
  // value (number or array) carried through a list of moves [start, length, target, ease]
  const mv=(t,v,...ks)=>{ for(const [a,d,to,e=E.io] of ks){ if(t<=a) break; const p=e==='spring'?spring(t,a,d):seg(t,a,d,e); v=Array.isArray(v)?v.map((x,i)=>lerp(x,to[i],p)):lerp(v,to,p); } return v; };
  const layer=z=>el(stage,{left:0,top:0,width:1080,height:1920,zIndex:z});
  const obj=(par,w,h,inner='',st={})=>el(par,{left:-w/2,top:-h/2,width:w,height:h,...st},inner);      // placed by its centre with put()
  const sv=(w,h,inner)=>`<svg width="${w}" height="${h}" viewBox="0 0 ${w} ${h}" fill="none" style="display:block;overflow:visible">${inner}</svg>`;
  const bars=(par,x,y,ws,gap=24)=>ws.forEach((w,i)=>el(par,{left:x,top:y+i*gap,width:w,height:10,background:C.hair}));

  // ───── reader box (small and big model share one design) ─────
  const mkBox=(par,label,stroke)=>{ const b=el(par,{background:STEEL,border:`6px solid ${stroke}`});
    const slot=el(b,{left:'14%',top:-6,width:'72%',height:12,background:C.navy});
    const win=el(b,{left:'14%',top:'19%',width:'72%',height:'44%',background:C.navy,overflow:'hidden'}); [70,88,54].forEach((w,i)=>el(win,{left:'8%',top:18+i*26+'%',width:w*.84+'%',height:'9%',background:'#4A689E'}));
    const bar=el(win,{left:0,width:'100%',height:'7%',background:stroke}), lab=el(b,{left:0,width:'100%',top:'67%',height:'30%',fontWeight:600,color:'#fff',...center},label);
    return {b,lab,win,slot,set([x,y,w,h],{s=1,scan=.5,win:wo=1,lab:lo=1,o=1}={}){ K.css(b,{left:x,top:y,width:w,height:h}); put(b,{s,o,origin:'0 0'}); win.style.opacity=wo; slot.style.opacity=wo; lab.style.opacity=lo; lab.style.fontSize=w*.137+'px'; bar.style.top=lerp(4,89,scan)+'%'; }}; };
  const sweep=(t,a,per=1.1)=>{ const x=Math.max(0,t-a)/per, f=x%2; return E.io(f<1?f:2-f); };

  // ───── P0-P2 world: reader on the left, adding machine on the right, one camera ─────
  const A=layer(1), W=el(A,{left:0,top:0,width:0,height:0,transformOrigin:'0 0'}), AX=1060;
  const clipW=el(W,{left:-900,top:-1200,width:2600,height:1870,overflow:'hidden'});      // words vanish at the reader's top edge (y 670)
  const NAMES=['Billed before','This month','Stored parts'], FIG=['45,000','15,000','5,000'];
  const words=obj(clipW,500,570,'',{background:C.paper,color:C.ink}), rowline=(par,i,w)=>i&&el(par,{left:0,top:i*190,width:w,height:3,background:C.hair});
  NAMES.forEach((n,i)=>{ rowline(words,i,500); el(words,{left:44,top:i*190,height:190,fontSize:62,fontWeight:600,letterSpacing:-1,...center},n); });
  const cut=svg(W,`<path d="M0 0V660" stroke="${C.blue}" stroke-width="7"/>`,10,660,{left:1055,top:-665}).querySelector('path');
  const AM=el(W,{left:0,top:0,width:0,height:0}), tapeClip=el(AM,{left:AX+430,top:60,width:370,height:800,overflow:'hidden'}), tape=el(tapeClip,{left:0,top:500,width:370,height:470,background:C.paper,color:C.ink});
  [...FIG,'65,000'].forEach((n,i)=>el(tape,{right:36,top:24+i*92+(i===3?22:0),height:84,lineHeight:'84px',fontFamily:'Mono',fontSize:i===3?64:58,fontWeight:i===3?700:500,color:i===3?C.teal:C.ink},(i&&i<3?'+ ':'')+n));
  el(tape,{left:36,top:308,width:298,height:5,background:C.ink});
  const tick=svg(tape,`<path d="M4 26L20 42L50 6" stroke="${C.teal}" stroke-width="10"/>`,54,50,{left:34,top:340}).querySelector('path');
  const TX=el(W,{left:0,top:0,width:0,height:0}), tix=FIG.map((n,i)=>{ const d=obj(TX,330,190,'',{background:C.paper,color:C.ink,fontFamily:'Mono',fontSize:72,fontWeight:600,...center}); d.textContent=n; if(i) el(d,{left:0,top:0,width:330,height:3,background:C.hair}); return d; });
  const AM2=el(W,{left:0,top:0,width:0,height:0}), lever=el(AM2,{left:AX+800,top:560,width:90,height:260,transformOrigin:'30px 220px'},sv(90,260,`<path d="M30 220V50" stroke="${LB}" stroke-width="18"/><circle cx="30" cy="36" r="30" fill="${MINT}"/>`));
  const mach=el(AM2,{left:AX+10,top:560,width:810,height:410,background:STEEL,border:`6px solid ${LB}`});
  el(mach,{left:36,top:-6,width:330,height:14,background:C.navy}); el(mach,{left:400,top:-6,width:382,height:14,background:C.navy});
  const wheels=[0,1,2,3,4].map(i=>{ const w=el(mach,{left:44+i*136+(i>1?36:0),top:52,width:124,height:170,background:C.paper,color:C.ink,overflow:'hidden'}); return el(w,{left:0,top:0,width:124},[...'01234567890'].map(d=>`<div style="height:170px;line-height:170px;text-align:center;font:600 124px/170px Mono;color:${C.ink}">${d}</div>`).join('')); });
  el(mach,{left:304,top:104,fontSize:120,fontWeight:700,width:48,textAlign:'center',color:LB},',');
  el(mach,{left:0,top:250,width:798,height:130,fontSize:72,fontWeight:600,color:'#fff',...center},'Ordinary code');

  // documents under the reading bar
  const mkDoc=(par,kind,w=250,h=330)=>{ const d=obj(par,w,h,'',{background:C.paper,color:C.ink}), scan=kind==='Scan';
    if(scan){ d.style.clipPath='polygon(3% 1%,28% 0,52% 2%,78% 0,98% 2%,100% 31%,97% 58%,100% 97%,70% 99%,44% 97%,20% 100%,1% 98%,3% 63%,0 34%)'; d.style.background='#F1F0EA';
      d.insertAdjacentHTML('beforeend',`<svg width="${w}" height="${h}" viewBox="0 0 250 330" preserveAspectRatio="none" style="position:absolute;left:0;top:0" fill="none"><path d="M0 92L90 70L170 104L250 66L250 0L160 0Z" fill="#E3E1D8"/><path d="M0 250L72 232L120 330L0 330Z" fill="#E3E1D8"/><path d="M250 66L170 104L90 70L0 92M170 104L198 210L250 236M72 232L120 330M0 250L72 232" stroke="#C6C3B6" stroke-width="3"/></svg>`); }
    el(d,{left:24,top:18,fontSize:36,fontWeight:700},kind);
    const key={Email:['Work','Wiring'],Scan:['Held','6,500'],Invoice:['Stored','5,000']}[kind]; bars(d,24,78,kind==='Email'?[190,160]:kind==='Scan'?[120,170]:[90,90]);
    if(kind==='Invoice') bars(d,150,78,[74,74]);
    el(d,{left:24,top:128,fontSize:30,fontWeight:500,color:C.mute},key[0]);
    const hl=el(d,{left:18,top:170,width:184,height:62,background:MINT}), v=el(d,{left:26,top:170,height:62,lineHeight:'62px',fontSize:50,fontWeight:600,fontFamily:kind==='Email'?'Sans':'Mono'},key[1]);
    if(scan) el(d,{left:0,top:150,width:w,height:100},sv(w,100,`<path d="M52 44C90 8 130 62 226 20C212 52 168 50 150 66C112 84 84 54 40 78C58 62 40 58 52 44Z" fill="#6B7280" opacity=".42"/><path d="M96 74C130 60 160 86 232 66" stroke="#6B7280" stroke-width="9" opacity=".3"/>`));
    const foot=el(d,{left:0,top:0,width:w,height:h}); bars(foot,24,262,h>340?[180,200,140,170]:[180,130]);
    return {d,hl,v,foot,key}; };
  const KIND=['Email','Scan','Invoice'], docs=KIND.map(k=>mkDoc(W,k,260,400));
  const bar=el(W,{left:0,top:10,width:12,height:640,background:MINT}), foot=el(W,{left:0,top:606,width:90,height:40,background:MINT});

  // ───── the small box and things that live behind/in front of it ─────
  const mid=layer(2), up=layer(3), top=layer(4);
  const ghost=svg(mid,`<rect x="3" y="3" width="244" height="204" stroke="${LB}" stroke-width="5" stroke-dasharray="16 12"/>`,250,210,{left:415,top:270});
  const arrow=svg(mid,`<path d="M540 500V616"/><path d="M512 590L540 620L568 590"/>`); arrow.firstChild.setAttribute('stroke',LB); arrow.firstChild.setAttribute('stroke-width','7'); const arr=[...arrow.querySelectorAll('path')];
  const mon=obj(mid,560,470,sv(560,470,`<path d="M230 410L214 464H346L330 410Z" fill="${STEEL}" stroke="${LB}" stroke-width="6"/><path d="M150 466H410" stroke="${LB}" stroke-width="8"/><rect x="3" y="3" width="554" height="404" fill="${DEEP}" stroke="${LB}" stroke-width="6"/><path d="M3 338H557" stroke="${LB}" stroke-width="5"/>`)); el(mon,{left:0,top:338,width:560,height:70,fontSize:38,fontWeight:600,color:'#fff',...center},'Your computer');
  const NP=14, pages=[...Array(NP)].map(()=>{ const d=obj(mid,120,150,'',{background:C.paper,color:C.ink,boxShadow:`0 0 0 2px ${LB}`}); bars(d,16,20,[60,88,74,88,50],23); return d; });
  const small=mkBox(up,'Small model',MINT), reader=el(small.b,{left:0,top:190,width:'100%',height:120,fontSize:72,fontWeight:600,color:'#fff',...center},'AI reader'), island=el(small.b,{left:0,top:0,width:'100%',height:'100%',fontSize:40,lineHeight:1.15,fontWeight:700,color:'#fff',textAlign:'center',display:'flex',alignItems:'center',justifyContent:'center'},'This<br>product');
  const trays=docs.map((o,i)=>{ const d=el(small.b,{left:14+i*300,top:30,width:260,height:148,background:C.navy,border:`4px solid ${LB}`}); el(d,{left:18,top:8,fontSize:32,fontWeight:500,color:LB},o.key[0]); return d; });
  const chips=docs.map((o,i)=>{ const d=obj(up,224,68,'',{background:MINT,color:C.navy,fontSize:50,fontWeight:700,fontFamily:i?'Mono':'Sans',...center}); d.textContent=o.key[1]; return d; });
  const big=mkBox(up,'Big model',LB);
  const tag=el(up,{left:440,top:590,width:200,height:150,transformOrigin:'10px 140px'},sv(200,150,`<path d="M10 140L34 74" stroke="${MINT}" stroke-width="5"/><path d="M0 40L24 8H196V74H24Z" fill="#fff"/><circle cx="24" cy="41" r="8" fill="${C.navy}"/>`)); el(tag,{left:40,top:8,width:150,height:66,fontSize:34,fontWeight:700,color:C.tealDk,...center},'Low cost');

  // ───── P4-P6 scores ─────
  const SC=[98,71,96], CX=[215,540,865], BASE=1130, H=470;
  const cols=SC.map((v,i)=>{ const d=el(mid,{left:CX[i]-100,top:BASE-H,width:200,height:H,border:`5px solid ${LB}`,background:DEEP}), f=el(d,{left:0,bottom:0,width:190,height:0,background:MINT}), n=el(d,{left:0,bottom:26,width:190,height:90,fontSize:80,fontFamily:'Mono',fontWeight:700,color:C.navy,letterSpacing:-3,...center}); return {d,f,n}; });
  const exm=el(mid,{left:90,top:1152,width:900,height:50,fontSize:34,fontWeight:500,color:LB,...center},'Example: how sure it is');
  const d4=[0,2].map(i=>({i,...mkDoc(mid,KIND[i])})); d4.forEach(o=>{ o.hl.style.display='none'; o.ok=svg(o.d,`<path d="M8 40L32 64L80 10" stroke="${C.teal}" stroke-width="14"/>`,90,74,{left:140,top:244}).querySelector('path'); });
  const S=mkDoc(mid,'Scan'); S.hl.style.display='none';
  const fix=svg(S.d,`<path d="M16 208C70 194 140 206 206 188" stroke="${C.red}" stroke-width="8"/>`,250,330).querySelector('path');
  const fixN=el(S.d,{left:26,top:232,height:60,lineHeight:'60px',fontSize:50,fontWeight:700,fontFamily:'Mono',color:C.teal},'3,250');
  const line=svg(up,`<path d="M90 ${BASE-H*.9}H990" stroke="#fff" stroke-width="7"/>`).querySelector('path'), l90=el(up,{left:318,top:BASE-H*.9-62,width:120,height:56,fontSize:46,fontFamily:'Mono',fontWeight:700,color:'#fff',...center},'90%');
  const fork=svg(mid,`<path d="M540 926V866H270V812"/><path d="M540 926V866H780V812"/>`), fk=[...fork.querySelectorAll('path')]; fk.forEach(p=>{p.setAttribute('stroke',LB);p.setAttribute('stroke-width',6);});
  const or=el(up,{left:465,top:500,width:120,height:60,fontSize:48,fontWeight:600,color:LB,...center},'or');
  const SK='#D99B73';
  const person=el(mid,{left:600,top:270,width:360,height:530},sv(360,530,`<path d="M146 190H214V268H146Z" fill="#C4845C"/><path d="M180 524H14V372C14 306 60 276 142 250L180 300L218 250C300 276 346 306 346 372V524Z" fill="${LB}"/><path d="M142 250L180 300L136 330L116 260ZM218 250L180 300L224 330L244 260Z" fill="#fff"/><path d="M104 96C104 44 136 20 180 20C224 20 256 44 256 96V134C256 186 220 222 180 222C140 222 104 186 104 134Z" fill="${SK}"/><path d="M96 124C86 40 130 2 184 2C244 2 278 44 264 124C258 92 236 76 210 70C176 84 130 82 110 86C102 96 100 108 96 124Z" fill="#2B2140"/><path d="M122 122H164V150H122ZM196 122H238V150H196ZM164 132H196" stroke="${C.navy}" stroke-width="6"/><path d="M160 186C172 194 190 194 202 186" stroke="${C.navy}" stroke-width="6"/>`));
  const hands=el(top,{left:600,top:270,width:360,height:530},sv(360,530,`<path d="M14 400V520H110L112 470L84 452L70 470V400Z" fill="${LB}"/><path d="M346 400V520H250L248 470L276 452L290 470V400Z" fill="${LB}"/><path d="M76 428H112C122 428 122 444 112 446C124 448 122 464 110 464C120 468 116 482 106 482H76Z" fill="${SK}"/><path d="M284 428H248C238 428 238 444 248 446C236 448 238 464 250 464C240 468 244 482 254 482H284Z" fill="${SK}"/>`));

  // ───── P6-P8 correction cards, press, cartridges, moat ─────
  const mkCard=(par)=>{ const d=obj(par,400,224,'',{background:C.paper,color:C.ink,boxShadow:`0 0 0 3px ${LB}`}); el(d,{left:40,top:46,width:230,height:40,background:C.hair}); el(d,{left:26,top:60,width:262,height:10,background:C.red}); el(d,{left:40,top:130,width:230,height:40,background:C.teal}); return d; };
  const under=[...Array(5)].map(()=>mkCard(mid)); mid.appendChild(S.d); const over=[0,1].map(()=>mkCard(mid)); const cardY=k=>1060-k*16;
  const beam=el(mid,{left:270,top:262,width:540,height:34,background:LB}), shaft=el(mid,{left:505,top:290,width:70,height:10,background:STEEL,borderLeft:`5px solid ${LB}`,borderRight:`5px solid ${LB}`}), plate=el(mid,{left:300,top:0,width:480,height:54,background:LB});
  const mkCart=n=>{ const d=obj(up,400,84,'',{background:MINT,color:C.navy,fontSize:46,fontWeight:700,...center}); d.textContent=n; [40,340].forEach(x=>el(d,{left:x,top:-14,width:22,height:14,background:MINT})); return d; };
  const cA=mkCart('Customer A'), cB=mkCart('Customer B');
  const water=obj(mid,660,660,'',{background:C.blue});
  { let p=''; for(let s=0;s<4;s++){ let q='M14 17'; for(let x=14;x<640;x+=79) q+='q19.75 -18 39.5 0t39.5 0'; p+=`<path d="${q}" transform="rotate(${s*90} 330 330)" stroke="${LB}" stroke-width="5"/>`; } svg(water,p,660,660); }
  const R=[[142,3],[206,4],[270,5]], tiles=[]; R.forEach(([r,n],ri)=>{ for(let s=0;s<4;s++) for(let j=0;j<n;j++){ const L=2*r/n, u=-r-26+L*(j+.5), a=s*90, c=Math.cos(a*Math.PI/180), q=Math.sin(a*Math.PI/180), x=u*c+r*q, y=u*q-r*c;
    const d=obj(mid,L-9,50,'',{background:C.paper,color:C.ink}); el(d,{left:14,top:13,width:L-50,height:8,background:C.red}); el(d,{left:14,top:29,width:L-38,height:8,background:C.teal}); tiles.push({d,x,y,a}); } });
  const RV=[[147,590,-1],[933,690,1],[147,880,-1],[933,990-20,1]], rivals=RV.map(()=>obj(mid,112,112,'',{background:'#33415C',border:'5px solid #8B9BB8',fontSize:34,fontWeight:600,color:'#fff',...center})); rivals.forEach(r=>r.textContent='Rival');

  // ───── timings ─────
  const [p0,p1,p2,p3,p4,p5,p6,p7,p8]=P, add=[p1+.5,p1+1.05,p1+1.6], tot=p1+2.3;
  const scan0=p2+.45, scan1=p2+1.7, docAt=i=>lerp(scan0,scan1,(.1+i*.3)+.08);        // moment the bar crosses key word i
  const p3b=p3+(p4-p3)*.42, drop=i=>p3b+.55+i*(p4-.5-p3b-.55)/NP, BIGI=8;
  const box3=[415,270,250,210], box3d=[415,705,250,210], box3l=[229.5,722.5,225,189];
  const rivAt=i=>p8+2+i*.28;

  return { frame(t){
    // A: world + camera
    const aOn=t<p3+.5; A.style.display=aOn?'':'none';
    const cam=mv(t,[930,-385,lerp(1,1.04,seg(t,p0-.9,1.2,E.io))],[p0+.22,.75,[960,160,.468]],[p1-.15,.6,[AX+450,490,1]],[p2-.15,.5,[450,490,1]]); const cs=cam[2], ox=540-cam[0]*cs, oy=740-cam[1]*cs;
    if(aOn){ W.style.transform=`translate(${ox}px,${oy}px) scale(${cs})`;
      const come=(1-seg(t,p0+.7,.45))*1500; [AM,AM2].forEach(d=>put(d,{x:come,o:t>p0+.7?1:0}));
      draw(cut,seg(t,p0,.16,E.io)); cut.style.opacity=t>p0+.24?0:1;
      const wp=mv(t,[780,-335],[p0+.2,.35,[730,-335],E.out],[p0+.7,.6,[450,60]],[p0+1.3,.55,[450,970],E.in]); put(words,{x:wp[0]+900,y:wp[1]+1200});
      tix.forEach((d,i)=>{ const q=add.filter((a,j)=>j<i).reduce((n,a)=>n+seg(t,a,.22,E.io),0), g=p0+.7+i*.17, s=mv(t,1,[g,.6,.8]), slotX=AX+211;
        const pos=mv(t,[1195,-525+i*190],[p0+.2,.35,[1265,-525+i*190],E.out],[g,.6,[slotX,478-i*158]]); const bulge=Math.sin(Math.PI*seg(t,g,.6,E.io))*(i===0?190:i===1?70:0);
        put(d,{x:pos[0]+bulge,y:pos[1]+q*158+seg(t,add[i],.24,E.in)*230,s,o:t<add[i]+.26?1:0}); });
      const pull=[...add,tot].reduce((m,a)=>m+seg(t,a+.1,.14,E.out)-seg(t,a+.28,.26,E.io),0); lever.style.transform=`rotate(${pull*38}deg)`;
      const stp=[0,1,2].map(i=>seg(t,add[i]+.16,.34,E.io)); const turn=[[4,2,0],[5,5,5],[10,10,10],[10,10,10],[10,10,10]];
      wheels.forEach((w,i)=>{ const v=stp.reduce((m,p,j)=>m+p*turn[i][j],0)%10; w.style.transform=`translateY(${-(v<.001||v>9.999?0:v)*170}px)`; });
      const h=mv(t,0,[add[0]+.3,.22,114,E.out],[add[1]+.3,.22,206,E.out],[add[2]+.3,.22,300,E.out],[tot+.2,.4,438,'spring']); tape.style.transform=`translateY(${-h}px)`; draw(tick,seg(t,tot+.75,.3,E.out));
      const bx=lerp(14,886,seg(t,scan0,scan1-scan0,x=>x*.5+E.io(x)*.5)), bo=t>p2-.3; put(bar,{x:bx-6,sy:seg(t,p2+.15,.25),o:bo?1:0,origin:'50% 100%'}); put(foot,{x:bx-45,o:bo&&t<p3?1:0}); if(t>p3-.02){ put(bar,{o:0}); }
      docs.forEach((o,i)=>{ const a=p2-.12+(2-i)*.07; put(o.d,{x:lerp(-700,150+i*300,spring(t,a,.5,.85))-seg(t,p3-.12+i*.03,.25,E.in)*1300,y:330,r:[-1.5,2,-1][i],o:t>a?1:0}); o.hl.style.width=184*clamp((bx-(38+i*300))/184)+'px'; }); }
    // word chips → trays
    chips.forEach((d,i)=>{ const a=scan0+(scan1-scan0)*(.28+i*.3), p=seg(t,a,.38,E.io); const x0=90+150+i*300-130+110, x1=90+6+14+i*300+130; put(d,{x:lerp(x0,x1,p),y:lerp(250+330,1034,p)-Math.sin(Math.PI*p)*16,s:lerp(1,1,p),o:t<a?0:1-seg(t,p3-.05,.16,E.lin)}); });
    // small box
    let r=[90,890,900,320], sc=1, inMon=0;
    if(t<p3-.05){ r=[ox-(1-seg(t,p0+.7,.45))*700,oy+640*cs,900,320]; sc=cs; }
    else r=mv(t,r,[p3-.05,.45,box3],[p3+.75,.42,box3d,E.in],[p3b,.55,box3l],[p4-.1,.35,[415,930,250,210]],[p4+.8,.28,[-420,930,250,210],E.in]);
    if(t>p6+1) r=mv(t,[-560,500,460,380],[p7+.75,.5,[310,500,460,380],'spring'],[p8-.08,.42,[440,640,200,200]]);
    const snap=p7+1.62, sB=p7+(p8-p7)*.68, kickY=(a)=>t>a?-14*Math.exp(-(t-a)*14)*Math.sin((t-a)*26):0; r[1]+=kickY(snap)+kickY(sB); if(t<p4-.1) r[1]+=t>p3+1.17?0:0;
    const wide=1-seg(t,p3-.05,.2,E.lin), off8=seg(t,p8-.04,.12,E.lin), isl=seg(t,p8+.14,.14,E.lin);
    small.set(r,{s:sc,o:t>p0+.7?1:0,win:Math.min(seg(t,p3+.12,.2,E.lin),1-off8),lab:Math.min(seg(t,p3+.12,.2,E.lin),1-off8),scan:t<p4?sweep(t,p3+1.3,.8):t<p7+2?.5:sweep(t,snap+.1,.8)});
    reader.style.opacity=wide; trays.forEach(d=>{d.style.opacity=wide;d.style.visibility=wide?'visible':'hidden'}); reader.style.visibility=wide?'visible':'hidden'; island.style.opacity=isl; if(t>=p3-.05&&t<p3+.4) small.b.style.opacity=1;
    // P3
    put(ghost,{o:t>p3+.75&&t<p3b+.3?1:0,y:-0,x:-seg(t,p3b-.05,.28,E.in)*800}); arr.forEach((a,i)=>{draw(a,seg(t,p3+.45+i*.14,.2)); a.style.opacity=t>p3b-.05?0:1;});
    const mp=mv(t,[1500,880,1],[p3+.1,.55,[540,880,1],'spring'],[p3b,.55,[342,880,.9]],[p4-.1,.28,[-400,880,.9],E.in]), dip=t>p3+1.17?10*Math.exp(-(t-p3-1.17)*12)*Math.cos((t-p3-1.17)*20):0;
    put(mon,{x:mp[0],y:mp[1]+dip*0,s:mp[2],o:t>p3&&t<p4+.3?1:0});
    pages.forEach((d,i)=>{ const a=drop(i), nOut=pages.reduce((n,_,j)=>n+(j<i?seg(t,drop(j),.2,E.io):0),0), inn=spring(t,p3b+.2+(NP-1-i)*.015,.45,.85); let x=lerp(-200,342,inn), y=470-(i-nOut)*10, s=1;
      if(i===BIGI){ const q=seg(t,a,.5,E.io); x=lerp(x,810,q); y=mv(t,y,[a,.25,390,E.out],[a+.4,.28,600,E.in]); } else y+=seg(t,a,.3,E.in)*330;
      d.style.zIndex=NP-i; put(d,{x,y,s,o:t>p3b&&t<a+(i===BIGI?.7:.3)&&t<p4+.1?1:0}); });
    const tg=p3b+.75; put(tag,{r:t<tg?0:-22*Math.exp(-(t-tg)*3.2)*Math.cos((t-tg)*9),s:spring(t,tg,.35),o:t>tg&&t<p4-.08?1:0});
    // big box: idle in P3, working in P5
    const b5=p5+.95; let br=t<p4+.6?mv(t,[1120,500,340,600],[p3b+.12,.5,[645,500,340,600],'spring'],[p4-.1,.28,[1150,500,340,600],E.in]):mv(t,[-420,270,360,530],[b5,.45,[90,270,360,530],'spring'],[p6-.08,.25,[-460,270,360,530],E.in]);
    const busy=drop(BIGI)+.6; big.set(br,{o:(t>p3b&&t<p4+.3)||(t>b5&&t<p6+.3)?1:0,scan:t<p4+.6?(t>busy?Math.sin(Math.PI*seg(t,busy,1,E.io)):0):sweep(t,p5+2.15,.55)*(t<p5+3.3?1:0)});
    // P4
    const pop=i=>p4+.22+i*.14, hide=.62;
    d4.forEach((o,k)=>{ const i=o.i, m=mv(t,[540,1035,.6],[pop(k*2),.45,[CX[i],425,1],E.out],[p5+.72,.3,[k?1280:-200,425,1],E.in]); put(o.d,{x:m[0],y:m[1],s:m[2],r:0,o:t>pop(k*2)&&t<p5+1.1?1:0}); draw(o.ok,seg(t,p5+.34+k*.1,.22)); });
    cols.forEach((c,i)=>{ const a=p4+.85+[0,.5,.25][i], g=seg(t,a,i===1?1.1:.7,E.out), out=i===1?0:seg(t,p5+.72,.3,E.in)*(i?420:-420), dn=seg(t,p5+.82,.3,E.in); put(c.d,{x:out,o:t>a-.2&&t<p5+1.2?1:0,sy:Math.min(seg(t,a-.2,.25),i===1?1-dn:1),origin:'50% 100%'}); c.f.style.height=(H-10)*SC[i]/100*g+'px'; c.f.style.background=i===1&&t>p5+.28?AMB:MINT; c.n.style.color=SC[i]*g>27?C.navy:'#fff'; text(c.n,Math.round(SC[i]*g)+'%'); });
    put(exm,{o:seg(t,p4+1,.25,E.lin)*(1-seg(t,p5+.6,.2,E.lin))});
    const lOut=seg(t,p5+.72,.25,E.in); draw(line,seg(t,p5,.32,E.io)); line.parentNode.parentNode.style.transform=`translateX(${lOut*1100}px)`; put(l90,{x:lOut*1100,y:(1-seg(t,p5+.1,.25))*20,o:seg(t,p5+.1,.12,E.lin)});
    // P5
    const toBox=p5+1.55, toPer=p5+Math.max(2.9,(p6-p5)*.68); fk.forEach((p,i)=>{ draw(p,seg(t,i?toPer-.25:p5+1.3,.35,E.io)); p.style.opacity=t>p6-.05?0:1; }); put(or,{o:seg(t,toPer-.3,.2,E.lin)*(t<p6-.05?1:0),y:(1-seg(t,toPer-.3,.25))*16});
    const px=(1-spring(t,b5+.12,.5,.85))*560+seg(t,p6-.02,.28,E.in)*620; put(person,{x:px,o:t>b5&&t<p6+.3?1:0}); put(hands,{x:px,o:t>toPer+.38&&t<p6+.02?1:0});
    // the unsure page: column → big box → person → corrected → trimmed into a card → stack
    const join=p6+Math.min(1.0,(p7-p6)*.47);
    const sm=mv(t,[540,1035,.6],[pop(1),.45,[540,425,1],E.out],[p5+.95,.45,[540,1070,.8]],[toBox,.5,[270,790,.8]],[toPer,.5,[780,630,.78]],[p6-.05,.32,[540,620,2],E.out],[join,.36,[540,0,1.6]]); const jp=seg(t,join,.36,E.io);
    if(t>join) sm[1]=lerp(620,cardY(5)-(226-165)*1.6,jp);
    const press=seg(t,p7+.28,.34,E.in), squash=(y)=>({y:lerp(y,1130,press),sy:lerp(1,.37,press)}), pressed=t>=p7+.62;
    { const q=squash(0); S.d.style.transformOrigin='50% 226px'; const sx=sm[2], dy=t>join+.36?lerp(0,1130-cardY(5),press):0; put(S.d,{x:sm[0],y:sm[1]+dy+(sx-1)*0,sx,sy:sx*(t>join+.36?q.sy:1),r:0,o:t>pop(1)&&!pressed?1:0}); S.d.style.transformOrigin='50% 50%'; if(t>join+.36&&press>0){ S.d.style.transformOrigin='50% 226px'; const c0=sm[1]; S.d.style.transform=`translate(540px,${(1130-61).toFixed(1)}px) scale(${sx},${sx*q.sy})`; const yy=lerp(cardY(5),1130,press)-61; S.d.style.transform=`translate(540px,${yy}px) scale(${sx},${sx*q.sy})`; } }
    S.d.style.clipPath=jp>0?`inset(${156*jp}px 0 ${34*jp}px 0)`:'polygon(3% 1%,28% 0,52% 2%,78% 0,98% 2%,100% 31%,97% 58%,100% 97%,70% 99%,44% 97%,20% 100%,1% 98%,3% 63%,0 34%)'; S.foot.style.opacity=t>p6?0:1;
    draw(fix,seg(t,p6+.24,.2,E.io)); fixN.style.clipPath=`inset(0 ${(1-seg(t,p6+.46,.3,E.io))*100}% 0 0)`;
    under.forEach((d,k)=>{ const q=squash(cardY(k)), a=join-.3+k*.05; put(d,{x:lerp(-260,540+[0,6,-5,4,-3][k],seg(t,a,.4)),y:q.y,sy:q.sy,sx:1,o:t>a&&!pressed?1:0}); });
    over.forEach((d,k)=>{ const q=squash(cardY(6+k)), a=join+.42+k*.2; put(d,{x:lerp(k?1340:-260,540+(k?3:-4),seg(t,a,.32)),y:q.y,sy:q.sy,sx:1,o:t>a&&!pressed?1:0}); });
    // P7 press
    const g0=p7-.15, off=(1-seg(t,g0,.3))*1000+seg(t,p7+.85,.28,E.in)*1000, pt=mv(t,330,[p7+.1,.18,cardY(7)-112-54,E.in],[p7+.28,.34,1088-54,E.in],[p7+.68,.25,330,E.io]); const gOn=t>g0&&t<p7+1.2?1:0;
    put(beam,{x:off,o:gOn}); shaft.style.height=pt-290+'px'; put(shaft,{x:off,o:gOn}); put(plate,{x:off,y:pt,o:gOn});
    const un=sB-.42, am=mv(t,[540,1130],[snap-.24,.24,[540,928],E.in],[un,.35,[295,1160]],[p8-.1,.25,[-300,1160],E.in]); put(cA,{x:am[0],y:am[1]+(t<un?kickY(snap):0),sx:lerp(1,1,press),sy:1,o:pressed&&t<p8+.3?1:0});
    const bm=mv(t,[1300,1160],[p7+2.15,.45,[785,1160],'spring'],[sB-.3,.3,[540,928],E.io],[p8-.08,.25,[1320,928],E.in]); put(cB,{x:bm[0],y:bm[1]+(t<p8-.1?kickY(sB):0),o:t>p7+2.1&&t<p8+.16?1:0});
    // P8 moat
    put(water,{x:540,y:740,s:lerp(.28,1,spring(t,p8+.12,.5,.8)),o:t>p8+.1?1:0});
    tiles.forEach((o,i)=>{ const a=p8+.35+i*.032, p=seg(t,a,.42); put(o.d,{x:540+o.x*p,y:740+o.y*p,r:o.a-(1-p)*70,s:lerp(.3,1,p),o:t>a?1:0}); });
    rivals.forEach((d,i)=>{ const [x,y,s]=RV[i], a=rivAt(i), hit=a+.26, again=rivAt(3)+.75+i*.22; let q=(1-seg(t,a,.26,E.in))*330; if(t>hit) q+=46*Math.exp(-(t-hit)*7)*Math.abs(Math.sin((t-hit)*9)); q+=26*Math.sin(Math.PI*seg(t,again,.34,E.io)); put(d,{x:x+s*q,y,o:t>a?1:0}); });
  },
  cues:[ {t:p0+.05,s:'swish',g:-14},{t:p0+.6,s:'whoosh',g:-16,at:'peak'},{t:p0+1.75,s:'tap',g:-18},
    ...add.map((a,i)=>({t:a+.2,s:'tap',g:-14,n:i*2})),{t:tot+.2,s:'kick',g:-10},{t:tot+.8,s:'pluck',g:-16},
    {t:p2+.08,s:'whoosh2',g:-14,at:'peak'},...[0,1,2].map(i=>({t:scan0+(scan1-scan0)*(.28+i*.3)+.34,s:'pluck',g:-17,n:i*2})),
    {t:p3+.18,s:'swish',g:-15},{t:p3+1.17,s:'kick',g:-9},{t:p3b+.28,s:'whoosh',g:-15,at:'peak'},{t:p3b+.8,s:'tap',g:-16},{t:drop(4)+.25,s:'tap',g:-20},{t:drop(BIGI)+.3,s:'swish',g:-18},{t:drop(12)+.25,s:'tap',g:-20},
    {t:p4+.25,s:'swish',g:-15},{t:p4+1.1,s:'pluck',g:-17},{t:p4+1.9,s:'pluck',g:-17,n:-5},
    {t:p5+.15,s:'swish',g:-14},{t:p5+.95,s:'whoosh',g:-15,at:'peak'},{t:p5+1.8,s:'swish',g:-16},{t:p5+Math.max(2.9,(p6-p5)*.68)+.25,s:'whoosh2',g:-16,at:'peak'},
    {t:p6+.3,s:'swish',g:-14},{t:p6+.55,s:'pluck',g:-16},{t:p6+Math.min(1,(p7-p6)*.47)+.34,s:'tap',g:-14},
    {t:p7+.6,s:'press',g:-8},{t:p7+1.62,s:'kick',g:-9},{t:p7+2.3,s:'swish',g:-17},{t:p7+(p8-p7)*.68,s:'kick',g:-11},
    {t:p8+.2,s:'whoosh',g:-14,at:'peak'},{t:p8+1.1,s:'tap',g:-20},{t:rivAt(0)+.26,s:'impact',g:-10},{t:rivAt(2)+.26,s:'tap',g:-15},{t:rivAt(3)+.95,s:'tap',g:-18} ] };
}
