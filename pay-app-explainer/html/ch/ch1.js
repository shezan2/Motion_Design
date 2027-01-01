// Ch1: wrong digit → frozen cash → 60-day calendar becomes the building → GC → specialists → sub → monthly ask → pay app → G702 + G703
export default function({stage,P,dur,K}){
  const {C,E,seg,spring,lerp,clamp,el,svg,put,draw,paper,form,money,text}=K, NS='http://www.w3.org/2000/svg';
  const g=(p,inner='')=>{const n=document.createElementNS(NS,'g'); n.innerHTML=inner; p.appendChild(n); return n;};
  const tr=(n,x,y,s=1,o=1,r=0)=>{n.setAttribute('transform',`translate(${x.toFixed(2)} ${y.toFixed(2)}) rotate(${r.toFixed(2)}) scale(${Math.max(s,.0001).toFixed(4)})`); n.style.opacity=o; n.style.display=o<=.002||s<=.001?'none':'';};
  const at=(n,o)=>{for(const k in o) n.setAttribute(k,typeof o[k]==='number'?o[k].toFixed(2):o[k]);};
  const show=(n,v)=>{n.style.display=v?'':'none';};
  const L=i=>(P[i+1]??dur)-P[i], [p0,p1,p2,p3,p4,p5,p6,p7,p8]=P;
  const GLASS='#8FB4EA', AM=C.amber;

  // ---------- world svg (calendar cells, building, crane, people) ----------
  const W=svg(stage,'').querySelector('svg');
  const craneW=g(W,`<defs><clipPath id="c1gr"><rect x="0" y="0" width="1500" height="1190"/></clipPath></defs>`), crane=g(craneW), bld=g(W), links=g(W), ppl=g(W);
  const BX=400, GY=1190, FH=100, RF=GY-6*FH;
  // crane (wrapper clips it at ground level while it rises)
  craneW.setAttribute('clip-path','url(#c1gr)');
  let lat=''; for(let y=400;y<GY;y+=50) lat+=`M925 ${y}L965 ${y+50}M965 ${y}L925 ${y+50}`;
  let jl=''; for(let x=420;x<920;x+=50) jl+=`M${x} 380L${x+25} 346L${x+50} 380`;
  crane.innerHTML=`<path d="M925 ${GY}V340M965 ${GY}V340" stroke="${C.ink2}" stroke-width="6"/><path d="${lat}" stroke="${C.ink2}" stroke-width="3"/>`;
  const jib=g(crane,`<path d="M945 290L420 380H985V346H440M945 290L985 346" stroke="${C.ink2}" stroke-width="5" stroke-linejoin="round"/><path d="${jl}" stroke="${C.ink2}" stroke-width="3"/><rect x="905" y="380" width="72" height="62" fill="${C.ink2}"/><rect x="915" y="392" width="30" height="28" fill="${C.blueLt}"/>`);
  const load=g(crane,`<path class=c stroke="${C.ink2}" stroke-width="4"/><path class=s stroke="${C.ink2}" stroke-width="4" fill="none"/><rect class=b width="220" height="20" fill="${C.blue}"/>`);
  const [lc,ls,lb]=load.children;
  // building
  const back=g(bld,`<rect fill="#fff"/>`).firstChild, lit=g(bld), cellsG=g(bld), wireG=g(bld), pipeG=g(bld), frame=g(bld), outline=g(bld);
  const cells=[...Array(60)].map((_,i)=>{const n=document.createElementNS(NS,'rect'); cellsG.appendChild(n); return {n,r:i/10|0,c:i%10};});
  const slabs=[...Array(6)].map(()=>{const n=document.createElementNS(NS,'rect'); at(n,{fill:C.navy}); frame.appendChild(n); return n;});
  const cols=[...Array(36)].map(()=>{const n=document.createElementNS(NS,'rect'); at(n,{fill:C.navy}); frame.appendChild(n); return n;});
  const ground=g(W,`<path d="M90 ${GY+3}H990" stroke="${C.navy}" stroke-width="6"/>`).firstChild;
  outline.innerHTML=`<path d="M${BX-18} ${GY-4}V${RF-20}H${BX+518}V${GY-4}" stroke="${C.blue}" stroke-width="9" stroke-linejoin="miter"/>`; const oPath=outline.firstChild;
  const fl=r=>RF+r*FH; // final floor tops
  const litR=[...Array(6)].map((_,r)=>{const n=document.createElementNS(NS,'rect'); at(n,{x:BX,y:fl(r),width:500,height:FH,fill:C.amberLt}); lit.appendChild(n); return n;});
  wireG.innerHTML=`<path d="M${BX+38} ${GY-8}V${fl(0)+24}" stroke="${AM}" stroke-width="7"/>`+[0,1,2,3,4,5].map(r=>`<path d="M${BX+38} ${fl(r)+24}H${BX+(r===2?500:440)}" stroke="${AM}" stroke-width="6"/>`).join('');
  const wires=[...wireG.children], bulbs=[];
  for(let r=0;r<6;r++) for(let k=0;k<4;k++){const b=g(wireG,`<path d="M0 0V20" stroke="${AM}" stroke-width="5"/><circle cy="32" r="12" fill="#fff" stroke="${AM}" stroke-width="5"/>`); b.r=r;b.k=k;b.x=BX+125+k*100-(k>2?10:0); b.dot=b.lastChild; bulbs.push(b);}
  pipeG.innerHTML=`<path d="M${BX+462} ${fl(0)+80}V${GY-20}" stroke="${C.teal}" stroke-width="15"/>`+[0,1,2,3,4,5].map(r=>`<path d="M${BX+(r===4?500:462)} ${fl(r)+80}H${BX+80+(r%2)*100}v-26" stroke="${C.teal}" stroke-width="13" stroke-linejoin="round"/>`).join('');
  const pipes=[...pipeG.children];
  const roofG=g(bld,`<path d="M${BX-20} ${RF}V${RF-26}H${BX+520}V${RF}Z" fill="${C.ink2}"/>`);
  // links from layers to firms (after the building has slid left by 310)
  const mk=(d,c,t,x,y)=>{const n=g(links,`<path d="${d}" stroke="${c}" stroke-width="6"/><text x="${x}" y="${y}" font-family="Sans" font-weight="650" font-size="36" fill="${C.ink}" text-anchor="middle">${t}</text>`); return {n,p:n.children[0],t:n.children[1],x,y};};
  const firms=[{k:'wire',c:AM,y:880,l:mk('M590 814H790',AM,'Wiring',692,796)},{k:'pipe',c:C.teal,y:1190,l:mk('M590 1070H790',C.teal,'Plumbing',692,1050)},{k:'roof',c:C.ink2,y:566,l:mk('M610 577H650V430H790',C.ink2,'Roof',715,412)}];
  // people: origin at the feet, 332 tall
  const person=(c,skin,tag,tc='#fff')=>{const n=g(ppl), body=g(n,`<rect x="-36" y="-134" width="31" height="122" fill="${C.navy}"/><rect x="5" y="-134" width="31" height="122" fill="${C.navy}"/><path d="M-46 0V-10Q-46 -20 -34 -20H-5V0ZM46 0V-10Q46 -20 34 -20H5V0Z" fill="${C.ink}"/>`);
    const arm=s=>g(n,`<path d="M0 0L${s*14} 84" stroke="${C.ink2}" stroke-width="27" stroke-linecap="round"/><circle cx="${s*16}" cy="98" r="14" fill="${skin}"/>`), a1=arm(-1), a2=arm(1);
    g(n,`<path d="M-60 -230Q-60 -252 -38 -252H38Q60 -252 60 -230V-118H-60Z" fill="${c}"/><path d="M-60 -142H60" stroke="#fff" stroke-width="12"/><rect x="-13" y="-272" width="26" height="28" fill="${skin}"/><ellipse cy="-286" rx="29" ry="32" fill="${skin}"/><path d="M-37 -296A37 37 0 0 1 37 -296Z" fill="${c}"/><path d="M-46 -296H50" stroke="${c}" stroke-width="11" stroke-linecap="round"/><path d="M-8 -331V-306M8 -331V-306" stroke="#fff" stroke-opacity=".55" stroke-width="4"/>`);
    const T=g(n,tag?`<text text-anchor="middle" y="15" font-family="Sans" font-weight="750" font-size="44" letter-spacing="-.5" fill="${tc}">${tag}</text>`:''); 
    return {n,T,set(x,y,s,o=1,r1=0,r2=0,tp=0){tr(n,x,y,s,o); tr(a1,-50,-228,1,1,r1); tr(a2,50,-228,1,1,r2); tr(T,0,-190,tp>0?1+(1-tp)*1.1:0,clamp(tp*3));}};};
  const crewA=person('#F0A63A','#E3AE86'), crewB=person('#F0A63A','#B97A50'), roofer=person(C.ink2,'#C98F65'), plumber=person(C.teal,'#E3AE86'), sub=person(AM,'#8D5A3B','SUB',C.ink), gc=person(C.blue,'#C98F65','GC');

  // ---------- P0 form close-up ----------
  const win=el(stage,{left:90,top:250,width:900,height:980,overflow:'hidden'});
  const f1=form(win,{x:0,y:120,w:900}); f1.root.style.transformOrigin='0 0'; f1.root.style.boxShadow='none';
  const tc=f1.cell(2,5); tc.innerHTML='6<span style="display:inline-block;position:relative;height:1.3em;line-height:1.3em;width:1ch;overflow:hidden;vertical-align:middle"><span class=a style="position:absolute;left:0">5</span><span class=b style="position:absolute;left:0">6</span></span>,000';
  const dA=tc.querySelector('.a'), dB=tc.querySelector('.b');
  const tint=el(f1.root,{left:30,top:130+92*3,width:840,height:92,background:C.redLt,transformOrigin:'100% 50%'}); f1.root.insertBefore(tint,f1.root.firstChild);
  const ring=svg(f1.root,`<path d="M850 419C812 404 756 410 752 446C749 486 802 494 838 486C884 476 892 436 858 419C834 407 800 408 778 420" stroke="${C.red}" stroke-linecap="round"/>`,900,722).querySelector('path');

  // ---------- P1 cash, ice ----------
  const cash=el(stage,{left:0,top:0,width:1080,height:1920}), cs=svg(cash,'').querySelector('svg');
  const bun=[...Array(6)].map((_,i)=>{const y=764-i*74; let ln=''; for(let k=1;k<5;k++) ln+=`M270 ${y+k*14}H810`; return g(cs,`<rect x="270" y="${y}" width="540" height="70" fill="${C.tealLt}" stroke="${C.tealDk}" stroke-width="4"/><path d="${ln}" stroke="${C.teal}" stroke-width="2"/><rect x="420" y="${y-2}" width="240" height="74" fill="#fff" stroke="${C.tealDk}" stroke-width="4"/><text x="540" y="${y+48}" text-anchor="middle" font-family="Mono" font-weight="600" font-size="38" fill="${C.tealDk}">$50,000</text>`);});
  const ICE='M176 852L160 610L196 420L178 300L300 262L560 274L800 258L900 306L886 500L920 690L902 852Z';
  const ice=g(cs,`<defs><clipPath id="c1ice"><rect x="130" width="820"/></clipPath></defs><g clip-path="url(#c1ice)"><path d="${ICE}" fill="#A9CCF7" fill-opacity=".34" stroke="#5E97DD" stroke-width="7" stroke-linejoin="round"/><path d="M178 300L262 356L300 262M262 356L236 560L160 610M236 560L250 780L176 852M900 306L836 372L800 258M836 372L852 560L886 500M852 560L838 776L902 852M250 780L838 776" stroke="#fff" stroke-width="5" stroke-opacity=".85" stroke-linejoin="round"/><path d="M290 420L390 320M320 460L470 310M700 730L790 640" stroke="#fff" stroke-width="12" stroke-opacity=".55" stroke-linecap="round"/></g>`), iceClip=ice.querySelector('rect');
  const amt=el(cash,{left:140,top:282,width:800,textAlign:'center',fontFamily:'Mono',fontWeight:700,fontSize:92,letterSpacing:-4,lineHeight:1.05,color:C.ink},'');
  const day=el(stage,{left:90,top:862,width:900,fontFamily:'Mono',fontSize:46,fontWeight:600,color:C.ink,lineHeight:'56px',textAlign:'right'},'');

  // ---------- P6 calendar + tokens ----------
  const MO=['November','December','January'];
  const cal=el(stage,{left:550,top:440,width:440,height:560});
  const pages=MO.map((m,k)=>{const d=paper(cal,{x:0,y:0,w:440,h:560,transformOrigin:'50% 0%',zIndex:3-k}); el(d,{left:0,top:0,width:440,height:120,background:C.blue,color:'#fff',fontSize:54,fontWeight:700,letterSpacing:-1,textAlign:'center',lineHeight:'120px'},m);
    for(let i=0;i<35;i++) el(d,{left:30+(i%7)*55,top:150+(i/7|0)*78,width:48,height:66,background:'#EDF1F7'}); d.mark=el(d,{left:30+4*55,top:150+3*78,width:48,height:66,background:AM}); return d;});
  const bar=(d,x,y,w,h=12,c=C.hair)=>el(d,{left:x,top:y,width:w,height:h,background:c});
  const ask=paper(stage,{x:375,y:0,w:140,h:180}); bar(ask,18,20,70,14,C.blue); [56,78,100].forEach(y=>bar(ask,18,y,104)); el(ask,{left:0,top:112,width:140,textAlign:'center',fontFamily:'Mono',fontWeight:700,fontSize:48,color:C.ink},'$');
  const okS=el(ask,{left:12,top:54,width:116,height:56,border:`5px solid ${C.teal}`,color:C.teal,background:'#fff',fontWeight:750,fontSize:38,lineHeight:'44px',textAlign:'center'},'OK');
  const pay=el(stage,{left:360,top:0,width:170,height:96,background:C.tealLt,border:`5px solid ${C.tealDk}`,color:C.tealDk,fontFamily:'Mono',fontWeight:700,fontSize:52,textAlign:'center',lineHeight:'84px'},'$');

  // ---------- P7-P8 pay app → G702, with G703 behind ----------
  const f2=form(stage,{x:90,y:604,w:900,rowH:74,sub:''}); f2.root.style.transformOrigin='50% 100%';
  const hl=f2.rows.map((r,i)=>{const h=el(f2.root,{left:30,top:130+74*(i+1),width:840,height:74,background:C.blueLt,transformOrigin:'0 50%'}); f2.root.insertBefore(h,f2.root.firstChild); return h;});
  const sh=paper(stage,{x:90,y:520,w:900,h:600,transformOrigin:'0 0'});
  const mkT=(s,sb)=>{const d=el(sh,{left:44,top:34,width:620,height:110}); el(d,{left:0,top:0,fontSize:84,fontWeight:750,letterSpacing:-3,lineHeight:'100px',whiteSpace:'nowrap'},s); return d;};
  const tA=mkT('Pay app'), tB=mkT('G702'); el(tB,{left:252,top:38,fontSize:42,color:C.mute,lineHeight:'56px'},'Summary');
  el(sh,{right:44,top:44,fontSize:38,lineHeight:1.25,color:C.mute,fontFamily:'Mono',textAlign:'right'},'06<br>JANUARY');
  bar(sh,44,158,812,5,C.ink);
  const row=(y,a,b)=>{el(sh,{left:44,top:y,fontSize:44,color:C.mute,lineHeight:'70px'},a); bar(sh,44,y+78,812,2); return el(sh,{left:190,top:y,width:660,fontSize:48,fontWeight:650,lineHeight:'70px'},b);};
  const r1=row(178,'From','Sub'), r2=row(268,'To','GC');
  const lA=el(sh,{left:44,top:376,fontSize:46,color:C.ink2,lineHeight:'56px'},'This month’s work'), lB=el(sh,{left:44,top:376,fontSize:46,color:C.ink2,lineHeight:'56px'},'Total so far');
  const big=el(sh,{left:40,top:436,fontFamily:'Mono',fontWeight:700,fontSize:128,letterSpacing:-6,lineHeight:'140px',color:C.blue},'');
  const under=bar(sh,44,578,560,8,C.blue); under.style.transformOrigin='0 50%';
  const wipe=(d,p)=>{d.style.clipPath=`inset(-10% ${((1-p)*100).toFixed(1)}% -10% 0)`;};
  const TOT=[20000,60000,65000,8000,0];

  // derived beats
  const tw=i=>p4+L(4)*[.14,.37,.6][i], cyc=(L(6)-.1)/2, r0=p8+L(8)*.13, rs=L(8)*.115;
  return { frame(t){
    // ===== P0
    const push0=seg(t,p1-.1,.42,E.in), Xc=lerp(-1060,0,push0);
    show(win,t<p1+.34); if(t<p1+.34){
      const z=lerp(lerp(4.7,4.35,seg(t,-.35,1.5,E.out)),1,seg(t,p0+L(0)*.36,L(0)*.34,E.io))*(1+.012*clamp(t-p0-L(0)*.7)), k=clamp((z-1)/2.5);
      // keep the wrong total framed, then settle the whole form
      put(f1.root,{x:lerp(900,965,k)-900*z+Xc+1060,y:lerp(569,490,k)-449*z-120,s:z}); 
      const d=spring(t,-.07,.42,.7); dA.style.transform=`translateY(${d*-110}%)`; dB.style.transform=`translateY(${(1-d)*110}%)`;
      tc.style.color=t>.16?C.red:C.ink; tc.style.fontWeight=700;
      put(tint,{sx:seg(t,-.1,.4)}); ring.style.strokeWidth=5.2/Math.pow(z,.25); draw(ring,seg(t,.2,.42,E.io)); }
    // ===== P1
    const th=p1+.32, outC=seg(t,p2-.2,.3,E.in); show(cash,t>p1-.12&&outC<1);
    cash.style.transform=`translate(${(Xc-1100*outC).toFixed(1)}px,0)`;
    const lean=t<th?push0*-26:-26*(1-spring(t,th,.34,.42));
    bun.forEach((b,i)=>{b.setAttribute('transform',`translate(${(lean*i/2).toFixed(2)} 0)`);});
    const ip=seg(t,th,.3,E.out), iy=lerp(870,230,ip); at(iceClip,{y:iy,height:900-iy}); show(ice,ip>0);
    const cp=seg(t,p1+.25,L(1)*.36,E.io), av=Math.round(lerp(1,6,cp)*10)*5000; text(amt,money(av));
    bun.forEach((b,i)=>{b.style.opacity=lerp(.3,1,clamp(lerp(1,6,cp)-i));});
    const dn=clamp((t-th-.2)/(L(1)-.32-.2-.55)), days=Math.round(60*(dn*.35+.65*E.io(dn)));
    text(day,'Day '+days); put(day,{y:(1-seg(t,th,.3))*40,o:seg(t,th,.15,E.lin)*(1-seg(t,p2-.2,.18))});
    // ===== building (cells carry over from the calendar)
    const off=seg(t,p6-.2,.34,E.in), bx=-310*seg(t,p4-.1,.55,E.io)-760*off; show(bld,t>th-.15&&off<1);
    if(t>th-.15&&off<1){ tr(bld,bx,0); 
      const sq=seg(t,p2-.12,.5,E.io), fh=[], ft=[]; for(let r=0;r<6;r++) fh[r]=lerp(50,FH,spring(t,p2+.22+(5-r)*.2,.5,.8));
      let yb=lerp(1228,GY,sq); for(let r=5;r>=0;r--){yb-=fh[r]; ft[r]=yb;}
      const wX=lerp(90,BX,sq), cw=lerp(90.6,50,sq), open=p4+.02;
      at(back,{x:BX,y:ft[0],width:500,height:GY-ft[0]}); show(back,sq>=1);
      cells.forEach(({n,r,c},i)=>{ const ap=spring(t,th-.14+c*.02+r*.025,.35,.8), cl=seg(t,open+c*.03,.3,E.io), fill=i<days;
        const pad=lerp(3,5,sq), h=(fh[r]-pad*2)*ap*(1-cl); at(n,{x:wX+c*cw+pad,y:ft[r]+pad+(1-ap)*40,width:cw-pad*2,height:Math.max(0,h),fill:fill?GLASS:'#fff',stroke:fill?'#6C9BDE':C.hair,'stroke-width':2}); show(n,ap>0.01&&cl<1); });
      slabs.forEach((n,r)=>{const s=seg(t,p2+.3+(5-r)*.2,.4); at(n,{x:BX-8,y:ft[r]-6,width:516*s,height:12}); show(n,s>0);});
      cols.forEach((n,i)=>{const r=i/6|0,c=i%6,s=seg(t,p2+.25+(5-r)*.2+c*.03,.35); at(n,{x:BX+c*100-4,y:ft[r]+fh[r]*(1-s),width:8,height:fh[r]*s}); show(n,s>0);});
      // P3: the GC's outline around the whole job
      draw(oPath,seg(t,p3+.55,.95,E.io)); outline.style.opacity=1-seg(t,p4-.1,.2);
      // P4-P5 layers
      const dim=1-seg(t,p5-.05,.3,E.io)*.82;
      wires.forEach((n,i)=>draw(n,seg(t,tw(0)-.1+(i?.12+(6-i)*.05:0),.4,E.io)));
      pipes.forEach((n,i)=>draw(n,seg(t,tw(1)-.1+(i?.1+i*.04:0),.4,E.io))); pipeG.style.opacity=dim;
      const rf=spring(t,tw(2)-.1,.4,.7); tr(roofG,0,-90*(1-rf),1,clamp(rf*4)*dim);
      const lt=r=>p5+L(5)*.2+(5-r)*L(5)*.07;
      bulbs.forEach(b=>{tr(b,b.x,fl(b.r)+24,spring(t,tw(0)+.25+(5-b.r)*.05+b.k*.03,.3,.7)); b.dot.setAttribute('fill',t>lt(b.r)+b.k*.05?'#FFC94D':'#fff');});
      litR.forEach((n,r)=>{const s=seg(t,lt(r),.35); n.setAttribute('width',(500*s).toFixed(1)); show(n,s>0);});
    }
    const gr=seg(t,p2,.5,E.io)*(1-off); at(ground,{d:`M90 ${GY+3}H${(90+900*gr).toFixed(1)}`}); show(ground,gr>.01);
    // crane: rises with the steel, leaves when the specialists come
    const cu=spring(t,p2+.15,.7,.85), co=seg(t,p4-.18,.3,E.in); show(crane,cu>.01&&co<1); 
    { const dy=(1-cu)*860, a=seg(t,p2+.7,1.1,E.io), b=seg(t,p2+1.9,L(2)-1.9+.9,E.io), lo=seg(t,p3+L(3)*.36,L(3)*.34,E.io);
      crane.setAttribute('transform',`translate(${360*co} ${dy})`);
      const lx=lerp(lerp(840,560,a),650,b), sw=Math.sin((t-p2)*3.2)*5*(1-lo)*(a>0?1:0), ly=lerp(lerp(440,490,a),RF-26-4,lo);
      lc.setAttribute('d',`M${lx} 380V${ly-50}`); ls.setAttribute('d',`M${lx-90+sw} ${ly}L${lx} ${ly-50}L${lx+90+sw} ${ly}`); at(lb,{x:lx-110+sw,y:ly}); }
    // ===== people
    { const e=spring(t,p2+L(2)*.42,.55,.85), big3=spring(t,p3-.02,.45,.7), m=seg(t,p4-.06,.5,E.io), q=seg(t,p6-.12,.5,E.io), z7=seg(t,p7+.02,.45,E.io), dn8=seg(t,p8-.14,.3,E.in);
      let x=lerp(-120,235,e), y=GY, s=1+.35*big3; x=lerp(x,215,m); y=lerp(y,RF-6-20*clamp(spring(t,tw(2)-.05,.4,.7)),m)-Math.sin(Math.PI*m)*60; s=lerp(s,.92,m);
      x=lerp(x,205,q); y=lerp(y,596,q); s=lerp(s,1,q); x=lerp(x,815,z7); y=lerp(y,690,z7); s=lerp(s,1.28,z7); y+=dn8*420;
      const point=spring(t,p3+.45,.5,.75)*(1-m), hand=Math.max(0,...[0,1].map(k=>{const u=(t-p6-k*cyc)/cyc; return u>.2&&u<.62?Math.sin(Math.PI*(u-.2)/.42):0;}));
      gc.set(x,y,s,t>p2&&dn8<1?1:0,0,-118*point-70*hand-26*seg(t,p4+.2,.4)*(1-q),seg(t,p3+.14,.2,E.out)); }
    firms.forEach((f,i)=>{ const a=tw(i), v=spring(t,a+.12,.5,.8), o=seg(t,p5-.12,.28,E.in), lp=seg(t,a+.05,.35,E.io);
      draw(f.l.p,lp*(1-seg(t,p5-.12,.22,E.in))); tr(f.l.t,0,(1-seg(t,a+.14,.3))*16,1,seg(t,a+.14,.15,E.lin)*(1-seg(t,p5-.12,.15)));
      if(i){ (i===1?plumber:roofer).set(lerp(1240,870,v)+380*o,f.y,.9,v>0&&o<1?1:0,0,-20*v); } });
    { const v=spring(t,tw(0)+.12,.5,.8), b=seg(t,p5-.04,.45,E.io), q=seg(t,p6-.12,.5,E.io), z7=seg(t,p7+.02,.45,E.io), dn8=seg(t,p8-.14,.3,E.in);
      let x=lerp(lerp(1240,870,v),775,b), y=lerp(880,GY,b), s=lerp(.9,1.62,b); x=lerp(x,205,q); y=lerp(y,1222,q); s=lerp(s,1,q); x=lerp(x,265,z7); y=lerp(y,690,z7); s=lerp(s,1.28,z7); y+=dn8*420;
      const up=spring(t,p5+L(5)*.17,.5,.75)*(1-q), hand=Math.max(0,...[0,1].map(k=>{const u=(t-p6-k*cyc)/cyc; return u>.08&&u<.4?Math.sin(Math.PI*(u-.08)/.32):u>.6&&u<.96?Math.sin(Math.PI*(u-.6)/.36):0;}));
      sub.set(x,y,s,v>0&&dn8<1?1:0,105*up,-20*v*(1-b)-60*hand,seg(t,p5+.38,.2));
      [crewA,crewB].forEach((c,i)=>{const e=spring(t,p5+L(5)*(.6+i*.07),.5,.8), o=seg(t,p6-.2,.28,E.in); c.set(lerp(1180,[632,912][i],e)+500*o,GY,1.16,e>0&&o<1?1:0);}); }
    // ===== P6 monthly cycle
    { const inn=spring(t,p6-.05,.5,.8), out=seg(t,p7+.02,.3,E.in); put(cal,{x:(1-inn)*560+620*out,o:inn>0&&out<1?1:0});
      pages.forEach((d,k)=>{const f=k<2?seg(t,p6+(k+1)*cyc-.2,.32,E.in):0; d.style.transform=`scaleY(${1-f})`; d.style.visibility=f>=1||inn<=0||out>=1?'hidden':'visible'; const mk=spring(t,k<2?p6+k*cyc+.18+(k?.0:.12):p7-.05,.3,.6); put(d.mark,{s:mk});d.mark.style.visibility=mk<=.01||f>=1||out>=1?'hidden':'inherit';});
      const k=t<p6+cyc?0:1, u=(t-p6-k*cyc)/cyc, a=seg(u,.17,.28,E.io), gone=seg(u,.56,.1,E.in), on=t>=p6&&t<p7+.02;
      put(ask,{x:Math.sin(Math.PI*a)*22-60*gone,y:lerp(960,356,a),s:seg(u,.13,.08)*(1-gone),o:on&&u>.13&&gone<1?1:0,r:lerp(-5,3,a)});
      const st=seg(u,.45,.08,E.in); put(okS,{s:lerp(1.9,1,st),r:-9,o:st>0&&on?1:0});
      const b=seg(u,.58,.34,E.io), e=seg(u,.93,.07,E.in); put(pay,{x:-Math.sin(Math.PI*b)*18-50*e,y:lerp(400,1010,b),s:seg(u,.55,.1)*(1-e),o:on&&u>.55&&e<1?1:0,r:lerp(4,-3,b)}); }
    // ===== P7-P8 sheets
    { const z=seg(t,p7-.04,.5,E.out), m=seg(t,p8-.02,.6,E.io), lp=1+.016*clamp((t-p8-1)/(L(8)-1)); put(sh,{x:lerp((1-z)*230,200-700*(lp-1),m),y:lerp((1-z)*520,-263,m),s:lerp(lerp(.16,1,z),.778,m)*lp,o:z>0?1:0});
      const sw=seg(t,p8,.3,E.io); wipe(tA,1-clamp(sw*2)); wipe(tB,clamp(sw*2-1)); wipe(lA,seg(t,p7+L(7)*.34,.3)*(1-clamp(sw*2))); wipe(lB,clamp(sw*2-1));
      wipe(r1,seg(t,p7+.45,.3)); wipe(r2,seg(t,p7+.45+L(7)*.1,.3));
      let v; if(t<p8+.15) v=23000*seg(t,p7+L(7)*.36,L(7)*.3,E.out); else { v=0; TOT.forEach((a,i)=>v+=a*seg(t,r0+i*rs+.1,.3,E.io)); }
      text(big,money(v)); big.style.visibility=t>p7+L(7)*.34?'visible':'hidden';
      put(under,{sx:t<p8?seg(t,p7+L(7)*.7,.35)*(1-seg(t,p8-.1,.1)):seg(t,r0+5*rs+.3,.4)});
      const fo=seg(t,p8+.08,.7,E.io); f2.root.style.visibility=t>p8+.02?'visible':'hidden'; put(f2.root,{y:lerp(-90,0,fo),s:lerp(.9,1,fo),o:t>p8+.02?1:0});
      hl.forEach((h,i)=>{const a=seg(t,r0+i*rs,.25), o=i===4?0:seg(t,r0+(i+1)*rs+.1,.3,E.lin); put(h,{sx:a,o:a>0?1-o*(1-(i===4?0:0)):0}); if(i===4) h.style.opacity=a>0?1-seg(t,r0+5*rs+.3,.4,E.lin):0;
        f2.rows[i].c5.style.color=a>0?C.blue:C.ink; f2.rows[i].c5.style.fontWeight=a>0?700:500;}); }
  }, cues:[
    {t:0.02,s:'tap',g:-12},{t:.3,s:'swish',g:-15},{t:p0+L(0)*.53,s:'whoosh2',g:-16,at:'peak'},
    {t:p1+.3,s:'impact',g:-7},{t:p1+L(1)*.45,s:'hat',g:-20},{t:p1+L(1)*.85,s:'tap',g:-16},
    {t:p2+.1,s:'whoosh',g:-14,at:'peak'},{t:p2+.75,s:'kick',g:-12},{t:p2+1.25,s:'kick',g:-12,n:2},{t:p2+L(2)*.45,s:'pluck',g:-15},
    {t:p3+.2,s:'press',g:-8},{t:p3+.95,s:'swish',g:-15},{t:p3+L(3)*.7,s:'kick',g:-9},
    {t:p4+.15,s:'whoosh2',g:-15,at:'peak'},{t:tw(0)+.15,s:'pluck',g:-14},{t:tw(1)+.15,s:'pluck',g:-14,n:3},{t:tw(2)+.1,s:'pluck',g:-14,n:5},
    {t:p5+.18,s:'whoosh',g:-16,at:'peak'},{t:p5+.56,s:'press',g:-9},{t:p5+L(5)*.2,s:'tap',g:-16},{t:p5+L(5)*.41,s:'tap',g:-16,n:3},{t:p5+L(5)*.62,s:'swish',g:-16},
    {t:p6+.05,s:'whoosh2',g:-15,at:'peak'},{t:p6+cyc*.5,s:'press',g:-10},{t:p6+cyc*.9,s:'pluck',g:-15},{t:p6+cyc*1.5,s:'press',g:-11},{t:p6+cyc*1.9,s:'pluck',g:-15,n:2},
    {t:p7+.1,s:'whoosh',g:-15,at:'peak'},{t:p7+L(7)*.4,s:'tap',g:-16},{t:p7+L(7)*.72,s:'swish',g:-17},
    {t:p8+.28,s:'whoosh2',g:-14,at:'peak'},...[0,1,2,3].map(i=>({t:r0+i*rs+.05,s:'tap',g:-16,n:i*2})),{t:r0+5*rs+.35,s:'bloom',g:-14},
  ]};
}
