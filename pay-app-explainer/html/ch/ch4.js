// Ch 4: one app window stays on stage; its tabs (Teach, Test, Review, Export) change what it holds.
export default function({stage,P,dur,K}){
  const {C,E,el,svg,put,css,seg,spring,draw,text,lerp,clamp,hash}=K, TAU=Math.PI*2;
  const WX=90, WW=900, WY=270, WH=950, NAV=84, BX=WX, BY=WY+NAV, BH=WH-NAV, D=i=>(P[i+1]??dur)-P[i];
  const n=v=>Math.round(v).toLocaleString('en-US');
  const TICK=(w,c=C.teal,sw=9)=>`<path d="M${w*.12} ${w*.55}L${w*.4} ${w*.82}L${w*.9} ${w*.2}" stroke="${c}" stroke-width="${sw}" stroke-linecap="square"/>`;
  const tick=(p,x,y,w,c,sw)=>{ const d=svg(p,TICK(w,c,sw),w,w,{left:x,top:y}); d.path=d.querySelector('path'); return d; };
  const bars=(p,x,y,ws,gap=30,h=10,c=C.hair)=>ws.map((w,i)=>el(p,{left:x,top:y+i*gap,width:w,height:h,background:c}));
  const wipe=(d,p)=>{ d.style.clipPath=`inset(-10% ${(1-p)*100}% -10% 0)`; d.style.visibility=p<=0?'hidden':'visible'; };
  const cues=[], cue=(t,s,g,x={})=>cues.push({t,s,g,...x});

  // ---------- layers, back to front
  const portal=el(stage,{left:WX,top:812,width:WW,height:412,background:C.paper,border:`4px solid ${C.blue}`});
  const back=el(stage,{left:WX,width:WW,background:'#F4F7FB',boxShadow:'0 2px 4px rgba(11,27,58,.08), 0 24px 60px rgba(11,27,58,.14)'});
  const pile=el(stage,{isolation:'isolate',left:0,top:0,width:1080,height:1300});
  const body=el(stage,{left:BX,top:BY,width:WW,overflow:'hidden',background:'#F4F7FB'});
  const pack=el(stage,{isolation:'isolate',left:WX,top:0,width:WW,height:1300,overflow:'hidden'});
  const nav=el(stage,{left:WX,width:WW,height:NAV,background:C.navy,overflow:'hidden'});
  const foot=el(stage,{left:WX,width:WW,background:C.navy});
  const top=el(stage,{left:0,top:0,width:1080,height:1300});

  // ---------- nav
  const name=el(nav,{left:34,top:0,width:832,height:NAV,lineHeight:NAV+'px',fontSize:38,fontWeight:650,color:'#fff'},'AI apprentice');
  const count=el(name,{right:0,top:0,fontSize:34,fontFamily:'Mono',color:'#9FE5DB',whiteSpace:'nowrap'});
  const tabs=el(nav,{left:0,top:0,width:WW,height:NAV});
  const pill=el(tabs,{left:0,top:0,width:225,height:NAV,background:C.blue});
  const tabT=['Teach','Test','Review','Export'].map((s,i)=>el(tabs,{left:i*225,top:0,width:225,height:NAV,lineHeight:NAV-2+'px',fontSize:36,fontWeight:650,textAlign:'center',color:'#fff'},s));
  const SW=[P[3],P[5],P[8]], swap=(t,a)=>seg(t,a-.28,.42,E.io); // tab swipe, landed by a+.14

  // ---------- P0 pile of sheets through the window
  const N=6, SWd=410, SHt=212, W0={y:560,h:400}, mid=BY-WY+W0.y+(W0.h-NAV-36)/2, cyc=D(0)/7.05;
  const sheets=['Pay app','Invoice','Waiver','Change order','Email','Receipt'].map((s,i)=>{
    const d=K.paper(pile,{x:540-SWd/2,y:-SHt/2,w:SWd,h:SHt}); el(d,{left:26,top:18,fontSize:38,fontWeight:700},s);
    bars(d,26,84,[230-hash(i)*50,180+hash(i+9)*70,120+hash(i+5)*60],34,11);
    d.tk=tick(d,284,84,100,C.teal,14); d.a=P[0]-.3+i*cyc; d.sx=[-60,130,-190,60,-120,20][i]+hash(i)*40; d.sr=(i%2?1:-1)*(5+hash(i+2)*8); d.sy=404+(hash(i+21)-.5)*34;
    cue(d.a+cyc*.95,i%2?'tap':'swish',-18,{n:i}); return d; });

  // ---------- P1 recording → P2 rulebook (the same four rows)
  const teach=el(body,{left:0,top:0,width:WW,height:BH});
  const bill=K.paper(teach,{x:30,y:26,w:840,h:560});
  const head=el(bill,{left:36,top:28,fontSize:52,fontWeight:700,letterSpacing:-1},'Rulebook');
  const headR=el(bill,{right:36,top:44,fontSize:32,color:C.mute},'GC portal A');
  const val=s=>`<div style="position:absolute;inset:0;line-height:100px;text-align:center;font:500 62px/100px Mono">${s}</div>`;
  const art=[val('3,250'),
    `<svg width=280 height=100 fill=none><path d="M50 62C70 20 88 22 80 55S98 74 112 48s18-8 14 12 20 6 30-12 12 14 26 8 20-8 46-10" stroke="${C.blue}" stroke-width=6 stroke-linecap=round /><path d="M44 82H236" stroke="${C.ink}" stroke-width=3 /></svg>`,
    `<svg width=280 height=100 fill=none><circle cx=140 cy=50 r=37 stroke="${C.ink}" stroke-width=5 /><circle cx=140 cy=50 r=27 stroke="${C.ink}" stroke-width=3 stroke-dasharray="5 5"/><path d="M128 50l9 10 17-20" stroke="${C.ink}" stroke-width=5 /></svg>`,
    val('Jan 20')];
  const names=['Money held','Change order','Lien waiver','Due date'];
  const rules=['Hold back 10%, then 5% after halfway','Change orders need<br><span class=ed></span>','Waivers must be notarized','Bills due by the 20th'];
  let ell=''; for(let k=0;k<=60;k++){ const a=-2.5+(TAU+.4)*k/60, g=1+.05*k/60; ell+=(k?'L':'M')+(140+132*g*Math.cos(a)).toFixed(1)+' '+(50+52*g*Math.sin(a)).toFixed(1); }
  const H1=140, H2=172;
  const R=rules.map((r,i)=>{ const row=el(bill,{left:0,top:0,width:840,height:1}), line=el(row,{left:36,top:0,width:768,height:2,background:C.hair});
    const lab=el(row,{left:36,top:0,height:H1,lineHeight:H1+'px',fontSize:50,fontWeight:600,whiteSpace:'nowrap'},names[i]);
    const rule=el(row,{left:244,top:0,width:570,height:H2,display:'flex',alignItems:'center',fontSize:46,fontWeight:600,lineHeight:1.18,letterSpacing:-.5},`<div>${r}</div>`);
    const g=el(row,{left:0,top:0,width:280,height:100},art[i]), ring=svg(g,`<path d="${ell}" stroke="${C.blue}" stroke-width="7" stroke-linecap="round"/>`,280,100).querySelector('path');
    return {row,line,lab,rule,g,ring,m:P[1]+D(1)*(.15+.195*i)}; });
  const ed=R[1].rule.querySelector('.ed'); css(ed,{whiteSpace:'nowrap'});
  const MD=D(1)*.115; R.forEach((r,i)=>cue(r.m,'pluck',-17,{n:i*2}));
  const voice=el(teach,{left:30,top:612,width:840,height:240});
  const NB=60, wave=[...Array(NB)].map((_,i)=>{ const h=14+96*Math.pow(hash(i+40),1.3)*(.45+.55*Math.abs(Math.sin(i*.42))); return el(voice,{left:i*14,top:64-h/2,width:8,height:h,background:'#B9C6D8'}); });
  const tl=el(voice,{left:0,top:146,width:840,height:8,background:'#CBD5E1'}), tlp=el(tl,{left:0,top:0,width:840,height:8,background:C.blue,transformOrigin:'0 0'});
  const pins=R.map(()=>el(voice,{left:0,top:134,width:10,height:32,background:C.navy}));
  const headL=el(voice,{left:-3,top:0,width:6,height:166,background:C.navy});
  const clock=el(voice,{left:0,top:174,fontSize:44,fontWeight:600,fontFamily:'Mono'}); el(voice,{right:0,top:174,fontSize:44,fontFamily:'Mono',color:C.mute},'5:00');
  const play=t=>lerp(0,1,E.io(clamp((t-P[1]-.1)/(D(1)-.35)))*.35+clamp((t-P[1]-.1)/(D(1)-.35))*.65);
  const a2=P[2]-.12;
  cue(P[1]-.02,'whoosh',-14,{at:'peak'}); cue(P[2]+.1,'whoosh2',-15,{at:'peak'});
  const e2=P[2]+Math.min(2.5,D(2)*.48); // edit click
  cue(e2,'tap',-14); cue(e2+.55,'tap',-19,{n:3});

  // ---------- P3 backtest table → P4 score
  const test=el(body,{left:0,top:0,width:WW,height:BH});
  const tHead=el(test,{left:30,top:0,width:840,height:100}); [['Old bill',30],['AI’s answer',292],['Right answer',520]].forEach(([s,x])=>el(tHead,{left:x,top:34,fontSize:34,fontWeight:600,color:C.mute,whiteSpace:'nowrap'},s));
  const ANS=[20000,60000,65000,8000,3250], rH=148, t3=i=>P[3]+.55+i*(D(3)-1.35)/4.4;
  const T=ANS.map((v,i)=>{ const r=K.paper(test,{zIndex:2,x:30,y:96+i*rH,w:840,h:rH-16}); const L={height:rH-16,lineHeight:rH-16+'px',top:0,whiteSpace:'nowrap'};
    el(r,{...L,left:30,fontSize:42,fontWeight:600},'Bill '+(i+1));
    const ai=el(r,{...L,left:262,width:200,textAlign:'right',fontFamily:'Mono',fontSize:48}), box=el(r,{left:508,top:22,width:204,height:rH-60,overflow:'hidden'});
    el(box,{left:0,top:0,width:192,height:rH-60,lineHeight:rH-60+'px',textAlign:'right',fontFamily:'Mono',fontSize:48},n(v));
    const cov=el(box,{left:0,top:0,width:204,height:rH-60,background:C.blue}); cue(t3(i)+.36,'tap',-16,{n:i*2}); return {r,ai,cov,v}; });
  cue(P[3]-.07,'whoosh',-15,{at:'peak'});
  const score=el(test,{left:0,top:0,width:WW,height:BH});
  const big=el(score,{left:26,top:14,fontSize:208,lineHeight:'210px',fontWeight:600,fontFamily:'Mono',letterSpacing:-12});
  const exm=el(score,{right:34,top:44,fontSize:36,color:C.mute,fontWeight:600},'Example run');
  const pass=el(score,{right:34,top:106,width:210,height:92,lineHeight:'80px',border:`6px solid ${C.teal}`,color:C.tealDk,fontSize:58,fontWeight:750,textAlign:'center'},'Pass');
  const GX=i=>32+(i%10)*84, GY=i=>252+Math.floor(i/10)*53;
  const cells=[...Array(100)].map((_,i)=>{ const d=el(score,{left:GX(i),top:GY(i),width:76,height:45,background:'#DCE4EE'}); d.f=el(d,{left:0,top:0,width:76,height:45,background:i<99?C.teal:C.redLt,border:i<99?'none':`4px solid ${C.red}`}); return d; });
  const markL=el(score,{left:GX(99)-7,top:GY(99)-10,width:6,height:84,background:C.navy}), mark=el(score,{right:WW-GX(99)+12,top:788,fontSize:42,fontWeight:650,whiteSpace:'nowrap'},'Pass mark 99%');
  const tks=ANS.map((_,i)=>css(tick(test,0,0,80,C.teal,12),{zIndex:3}));
  const c4=P[4]+.35, d4=Math.min(1.9,D(4)*.46), cnt=t=>lerp(5,99,seg(t,c4,d4,x=>1-Math.pow(1-x,2.6)));
  cue(P[4]+.05,'whoosh2',-16,{at:'peak'}); cue(c4+d4*.3,'bloom',-17); cue(c4+d4,'kick',-8);

  // ---------- P5 review → P6 flag → P7 fix
  const rev=el(body,{left:0,top:0,width:WW,height:BH});
  const srcs=[['Last month','Billed so far','45,000',0],['Invoice','Parts total','5,000',2]].map(([h,l,v,row],i)=>{
    const d=K.paper(rev,{x:30,y:40+i*400,w:360,h:380}); el(d,{left:28,top:24,fontSize:46,fontWeight:700,whiteSpace:'nowrap'},h); bars(d,28,104,[300,250,280],32,11);
    el(d,{left:28,top:216,fontSize:32,color:C.mute,fontWeight:600},l); const hl=el(d,{left:14,top:262,width:332,height:88,background:C.blueLt});
    el(d,{left:28,top:262,width:300,lineHeight:'88px',fontSize:58,fontFamily:'Mono'},v);
    return {d,hl,row,a:P[5]+.45+i*D(5)*.34}; });
  const pan=K.paper(rev,{x:480,y:40,w:390,h:780}); const pT=el(pan,{left:28,top:22,fontSize:46,fontWeight:700},'03 Wiring');
  const L5=[['Before','45,000'],['Now','15,000'],['Stored','5,000'],['Total','65,000'],['Held','6,500']];
  const Q=L5.map(([a,b],i)=>{ const r=el(pan,{left:0,top:0,width:'100%'}), bg=el(r,{left:14,top:4,right:14,bottom:4}), ln=el(r,{left:28,right:28,bottom:0,height:2,background:C.hair});
    return {r,bg,ln,l:el(r,{left:28,top:0,fontSize:33,fontWeight:600,whiteSpace:'nowrap'},a),v:el(r,{right:28,top:0,fontSize:46,fontFamily:'Mono',whiteSpace:'nowrap'},b)}; });
  const rowY5=i=>110+i*130; // in panel
  const wires=svg(rev,srcs.map((s,i)=>{ const y0=40+i*400+306,y1=40+rowY5(s.row)+65; return `<path d="M376 ${y0}H410C440 ${y0} 430 ${y1} 460 ${y1}H494" stroke="${C.blue}" stroke-width="7"/><rect x="368" y="${y0-9}" width="18" height="18" fill="${C.blue}"/><rect x="485" y="${y1-9}" width="18" height="18" fill="${C.blue}"/>`; }).join(''),WW,BH);
  const wp=[...wires.querySelectorAll('path')], wr=[...wires.querySelectorAll('rect')];
  srcs.forEach((s,i)=>cue(s.a+.3,'pluck',-15,{n:i*4})); cue(P[5]-.07,'whoosh',-15,{at:'peak'});
  const why=el(pan,{left:28,top:598,width:784,fontSize:48,fontWeight:650,lineHeight:1.2,color:C.red},'Past 50% done, so hold 5%,<br>not 10%');
  const btn=el(pan,{left:552,top:712,width:260,height:92,lineHeight:'90px',background:C.blue,color:'#fff',fontSize:42,fontWeight:650,textAlign:'center'},'Approve');
  cue(P[6]+.14,'press',-9); cue(P[6]+.62,'swish',-17);
  const d7=Math.min(1.15,D(7)/4.9), c7=P[7]+.5*d7, ty=c7+.12, ap=P[7]+1.62*d7, rb=ap+.42, dr=rb+.38;
  cue(c7,'tap',-14); cue(ty+.2,'tap',-19,{n:3}); cue(ap,'press',-8); cue(rb+.2,'whoosh2',-16,{at:'peak'}); cue(dr+.42,'bloom',-14);
  const book=K.paper(rev,{x:30,y:330,w:840,h:510}); el(book,{left:28,top:20,fontSize:46,fontWeight:700},'Rulebook');
  rules.map((r,i)=>{ const d=el(book,{left:28,top:88+i*68,width:784,height:68,lineHeight:'66px',fontSize:36,fontWeight:550,color:C.ink2,borderBottom:`2px solid ${C.hair}`,whiteSpace:'nowrap'},r.replace('<br><span class=ed></span>',' 2 signatures')); return d; });
  const slot=el(book,{left:14,top:372,width:812,height:122,background:C.tealLt}), slotT=el(book,{left:270,top:372,width:550,height:122,display:'flex',alignItems:'center',fontSize:40,lineHeight:1.15,fontWeight:650,color:C.tealDk},'<div>Learned: check the halfway mark on every line</div>');
  const slip=el(rev,{left:0,top:0,width:220,height:84,background:C.teal,color:'#fff',fontFamily:'Mono',fontSize:38,fontWeight:600,lineHeight:'82px',textAlign:'center',whiteSpace:'nowrap'},'10% → 5%');

  // ---------- P8 packet → portal
  const SX=262, SY=326, cy8=354+214;
  const docs=['G703','Waivers','Checks'].map((s,i)=>{ const d=K.paper(pack,{x:-SX/2,y:-SY/2,w:SX,h:SY,border:`2px solid ${C.hair}`}); el(d,{left:24,top:36,fontSize:44,fontWeight:700},s);
    if(i===0) for(let k=0;k<5;k++){ bars(d,24,116+k*36,[90],0,10); bars(d,134,116+k*36,[44],0,10); bars(d,194,116+k*36,[42],0,10,k===2?C.teal:C.hair); }
    if(i===1){ bars(d,24,116,[210,190,205],32,10); svg(d,`<path d="M30 60C48 20 62 22 56 52S72 70 84 46s16-6 12 10 18 6 28-10 18 12 52 0" stroke="${C.blue}" stroke-width=5 stroke-linecap=round /><path d="M24 78H220" stroke="${C.ink}" stroke-width=3 />`,240,90,{top:212}); }
    if(i===2) for(let k=0;k<4;k++){ tick(d,24,106+k*48,34,C.teal,6); bars(d,76,120+k*48,[150-k%2*30],0,10); }
    return d; });
  const left=['Pay app form','Lien waivers','Check report'].map((s,i)=>{ const d=el(pack,{left:60,top:386+i*110,width:780,height:110,lineHeight:'108px',fontSize:48,fontWeight:600,borderBottom:i<2?`2px solid ${C.hair}`:'none',zIndex:0},s); d.tk=tick(d,700,24,62,C.teal,10); return d; });
  const clip=svg(pack,`<path d="M-26 -14V-34A26 20 0 0 1 26 -34V-14" stroke="${C.mute}" stroke-width="6"/><path d="M-50 22L-38 -18H38L50 22Z" fill="${C.navy}"/>`,2,2);
  el(portal,{left:30,top:18,fontSize:44,fontWeight:700},'GC portal A'); const up=el(portal,{right:30,top:26,fontSize:34,color:C.mute,fontWeight:600},'Upload');
  const drop=svg(portal,`<rect x="30" y="88" width="832" height="290" stroke="${C.blue}" stroke-width="5" stroke-dasharray="18 13"/><path d="M446 300V176M396 226L446 176L496 226" stroke="${C.blue}" stroke-width="10"/>`,892,404), dRect=drop.querySelector('rect'), dArr=drop.querySelectorAll('path')[0];
  const okT=tick(portal,672,158,140,C.teal,20);
  const e8=D(8), st=P[8]+e8*.25, go=P[8]+e8*.45, ld=go+.5;
  cue(P[8]-.05,'whoosh',-14,{at:'peak'}); cue(st+.3,'press',-10); cue(go+.27,'whoosh2',-15,{at:'peak'}); cue(ld+.02,'impact',-10); cue(ld+.45,'pluck',-14,{n:7});

  // ---------- cursor
  const cur=svg(top,`<path d="M0 0V58L14 45L24 68L36 63L26 41H45Z" fill="${C.ink}" stroke="#fff" stroke-width="5" stroke-linejoin="round"/>`,50,72);
  const ease=x=>{ const a=.34; return x<a?(x/a)**2*.38:1-.62*Math.pow(1-(x-a)/(1-a),3.2); }; // quick start, long slow-in
  const go2=(t,a,d,A,B,bend)=>{ const p=ease(clamp((t-a)/d)), dx=B[0]-A[0], dy=B[1]-A[1], k=Math.sin(Math.PI*p)*bend; return [A[0]+dx*p-dy*k, A[1]+dy*p+dx*k]; };
  const gx=i=>[BX+30+530, BY+26+H1*i+20];
  const ringPt=(i,p)=>{ const L=R[i].ring._L??(R[i].ring._L=R[i].ring.getTotalLength()), q=R[i].ring.getPointAtLength(L*p), g=gx(i); return [g[0]+q.x,g[1]+q.y]; };
  const press=(t,a)=>Math.max(0,seg(t,a-.07,.07,E.io)-seg(t,a+.05,.2,E.out));
  const edAt=[BX+30+244+250,BY+26+110+H2+112], heldAt=[BX+30+720,BY+24+500], apAt=[BX+30+700,BY+24+768];
  function cursor(t){
    let q=null,s=1;
    if(t>P[1]+.1&&t<P[2]+.3){ let A=[1000,1010]; const a0=P[1]+.15;
      q=A; for(let i=0;i<4;i++){ const B=ringPt(i,0), s0=i?R[i-1].m+MD:a0; if(t>=s0) q=go2(t,s0,R[i].m-s0,A,B,i?-.25:.2); if(t>=R[i].m) q=ringPt(i,E.io(clamp((t-R[i].m)/MD))); A=ringPt(i,1); }
      if(t>P[2]-.25) q=go2(t,P[2]-.25,.5,A,[1130,1120],.2); }
    const arr=e2-.75; if(t>arr&&t<P[3]-.1){ q=go2(t,arr,.72,[1120,1160],edAt,.22); s=1-.14*press(t,e2); if(t>e2+1.25) q=go2(t,e2+1.25,.8,edAt,[BX+800,BY+820],-.2); }
    if(t>P[7]-.25&&t<rb+.55){ q=go2(t,P[7]-.25,c7-P[7]+.2,[1120,1130],heldAt,.22); s=1-.14*press(t,c7); const l=ty+.42; if(t>l) q=go2(t,l,ap-l-.07,heldAt,apAt,-.3); if(t>c7+.1) s=1-.14*press(t,ap); if(t>rb) q=go2(t,rb,.5,apAt,[1130,1180],.2); }
    put(cur,q?{x:q[0],y:q[1],s,origin:'0 0'}:{o:0});
  }

  return { cues, frame(t){
    // window geometry
    const grow=seg(t,P[1]-.26,.42,E.io), shr=seg(t,P[8]-.26,.42,E.io);
    const y=lerp(W0.y,WY,grow), h=lerp(lerp(W0.h,WH,grow),510,shr), fh=36*(1-grow)+30*shr;
    css(back,{top:y,height:h}); css(nav,{top:y}); css(foot,{top:y+h-fh,height:fh}); css(body,{top:y+NAV,height:Math.max(0,h-NAV)}); body.style.display=(t>P[1]-.27)?'block':'none';
    portal.style.display=(t>P[8]-.3)?'block':'none';
    const nm=seg(t,P[1]-.26,.24,E.in); put(name,{y:-NAV*nm}); put(tabs,{y:NAV*(1-seg(t,P[1]-.1,.35,E.out))});
    const s3=swap(t,SW[0]), s5=swap(t,SW[1]), s8=swap(t,SW[2]), sel=s3+s5+s8; put(pill,{x:225*sel}); tabT.forEach((d,i)=>d.style.opacity=lerp(.62,1,clamp(1-Math.abs(sel-i))));
    // P0
    let done=0; pile.style.display=(t<P[1]+.25)?'block':'none';
    sheets.forEach((d,i)=>{ const a=d.a, p=seg(t,a,cyc*.95,E.io), o=seg(t,a+cyc*1.05,cyc*.95,E.io), out=1092-i*7;
      const yy=p<1?lerp(d.sy,mid,p):lerp(mid,out,o); d.style.zIndex=p<.5?N-i:10+i; draw(d.tk.path,seg(t,a+cyc*.72,.2)); if(t>a+cyc*.9) done++;
      put(d,{x:lerp(d.sx,0,p)+(hash(i+60)-.5)*14*o,y:yy,r:lerp(d.sr,0,p)}); });
    text(count,`${done} of ${N} checked`);
    // P1 + P2
    teach.style.display=(s3<1)?'block':'none'; put(teach,{x:-WW*s3,y:620*(1-seg(t,P[1]-.24,.5))});
    const m=seg(t,a2,.5,E.io); css(bill,{height:lerp(560,814,m)}); const hd=seg(t,P[2]+.02,.4); put(head,{x:-40*(1-hd),o:hd}); put(headR,{x:40*(1-hd),o:hd});
    R.forEach((r,i)=>{ const mi=seg(t,a2+i*.05,.48,E.io); css(r.row,{top:lerp(H1*i,110+H2*i,mi)}); r.line.style.opacity=i?1:mi;
      const ex=seg(t,a2+i*.03,.2,E.in); put(r.lab,{x:-60*ex,o:1-ex}); wipe(r.rule,seg(t,P[2]+.22+i*.16,.5));
      draw(r.ring,E.io(clamp((t-r.m)/MD))*(1-0)); const arc=-26*Math.sin(Math.PI*mi);
      put(r.g,{x:lerp(530,-14,mi),y:lerp(20,36,mi)+arc,s:lerp(1,.68,mi),origin:'50% 50%'});
      const pr=play(r.m+MD*.5), pn=spring(t,r.m+MD*.6,.35); css(pins[i],{left:pr*840-5}); put(pins[i],{sy:pn,s:1,sx:1,o:pn>0?1:0}); });
    const typ='2 signatures', e=t-e2; let eh='a signature', hi=e>0&&e<1.5;
    if(e>.3) eh=typ.slice(0,Math.floor(clamp((e-.3)/.62)*typ.length+.001))||''; const caret=e>0&&e<1.7;
    text(ed,eh||'\u200b'); css(ed,{background:hi?C.blueLt:'transparent',boxShadow:caret?`5px 0 0 ${C.blue}`:'none',color:e>.3?C.blue:C.ink});
    const vo=seg(t,a2-.05,.28,E.in); put(voice,{y:280*vo,o:vo<1?1:0}); const pl=clamp(play(t)); tlp.style.transform=`scaleX(${pl})`; css(headL,{left:pl*840-3}); wave.forEach((b,i)=>b.style.background=i/NB<pl?C.blue:'#B9C6D8');
    const sec=Math.floor(pl*300); text(clock,`${Math.floor(sec/60)}:${String(sec%60).padStart(2,'0')}`);
    // P3
    const tv=s3>0&&s5<1; test.style.display=(tv)?'block':'none'; put(test,{x:WW*(1-s3)-WW*s5});
    const o4=P[4]-.24; put(tHead,{o:1-seg(t,o4,.2,E.in),y:-60*seg(t,o4,.2,E.in)});
    T.forEach((r,i)=>{ const a=t3(i), ent=seg(t,P[3]-.1+i*.05,.5), ex=seg(t,o4+i*.025,.24,E.in); put(r.r,{x:420*(1-ent)-980*ex});
      const c=seg(t,a,.3); text(r.ai,c>0?n(r.v*c):''); r.cov.style.transform=`translateX(${-206*seg(t,a+.16,.26,E.io)}px)`;
      const k=seg(t,a+.34,.22), g=seg(t,o4+.06+i*.04,.42,E.io); draw(tks[i].path,k*(1)); tks[i].path.style.stroke=g>.93?'#fff':C.teal;
      const x0=30+738,y0=96+i*rH+28; put(tks[i],{x:lerp(x0,GX(i)-2,g),y:lerp(y0,GY(i)-18,g)-50*Math.sin(Math.PI*g),s:lerp(1,.42,g),o:1}); });
    // P4
    score.style.display=(tv&&t>P[4]-.2)?'block':'none'; const c=cnt(t), ar=seg(t,P[4]-.1,.45), win=spring(t,c4+d4,.4);
    text(big,Math.floor(c+.001)+'%'); big.style.color=c>=98.99?C.tealDk:C.ink; put(big,{y:-240*(1-ar)}); put(exm,{y:-240*(1-ar)});
    cells.forEach((d,i)=>{ const rw=Math.floor(i/10), q=seg(t,P[4]-.1+rw*.025,.4); put(d,{y:640*(1-q)}); const f=i<5?seg(t,o4+.3+i*.04,.16):i<99?clamp(c-i+.0):seg(t,c4+d4+.45,.25); put(d.f,{s:f<=0?0:lerp(.3,1,f),o:f>0?1:0}); });
    const mk=seg(t,P[4]+.3,.4); put(markL,{sy:mk,sx:1,origin:'50% 100%'}); wipe(mark,mk); put(pass,{s:lerp(1.7,1,win),r:-4,o:clamp(win*3)});
    // P5-7
    const rv=s5>0&&s8<1; rev.style.display=(rv)?'block':'none'; put(rev,{x:WW*(1-s5)-WW*s8});
    const z=seg(t,P[6]-.27,.42,E.io), fl=seg(t,P[6]+.08,.22), fixd=t>ty, okp=seg(t,ap+.02,.25), upw=seg(t,rb,.45,E.io);
    srcs.forEach((s,i)=>{ put(s.d,{x:-480*seg(t,P[6]-.3+i*.03,.28,E.in)}); const q=seg(t,s.a,.25); wipe(s.hl,q); const pr=seg(t,s.a+.12,.45,E.io), gone=seg(t,P[6]-.33,.12,E.in); draw(wp[i],pr*(1-gone)); wr[i*2].style.opacity=q>0&&!gone?1:0; wr[i*2+1].style.opacity=pr>.97&&!gone?1:0; });
    css(pan,{left:lerp(480,30,z),top:lerp(40,24,z),width:lerp(390,840,z),height:lerp(780,824,z)}); put(pan,{y:-356*upw}); 
    Q.forEach((q,i)=>{ const held=i===4, hh=held?lerp(130,172,z):lerp(130,76,z), yy=held?lerp(rowY5(4),410,z):lerp(rowY5(i),96+76*i,z), fs=held?lerp(46,118,z):lerp(46,44,z), ls=held?lerp(33,52,z):lerp(33,38,z);
      css(q.r,{top:yy,height:hh}); css(q.l,{lineHeight:hh+'px',fontSize:ls}); css(q.v,{lineHeight:hh+'px',fontSize:fs,letterSpacing:held?-4*z:0});
      const s=srcs.find(s=>s.row===i); if(s){ const w=seg(t,s.a+.5,.25)*(1-z); css(q.bg,{background:C.blueLt}); wipe(q.bg,w); }
      if(i===3){ css(q.bg,{background:C.amberLt}); wipe(q.bg,seg(t,P[6]+1.25,.35)*(1-seg(t,c7,.2))); text(q.l,t>P[6]+1.25?'Total, 65% done':'Total'); }
      if(held){ q.ln.style.opacity=1-fl; css(q.l,{left:lerp(28,40,z)}); css(q.v,{right:lerp(28,40,z)});
        css(q.bg,{background:okp>0?C.teal:fixd?C.blueLt:C.red}); wipe(q.bg,okp>0?1:fl);
        const col=okp>0?'#fff':fixd?C.blue:fl>.9?'#fff':C.ink; q.v.style.color=col; q.l.style.color=!fixd&&fl>.2?'#fff':col;
        const s='3,250', k=Math.floor(clamp((t-ty)/.34)*5+.001); text(q.v,fixd?s.slice(0,k)||'\u200b':'6,500'); text(q.l,fixd&&k>=5?'Held 5%':'Held 10%'); const ca=t>c7&&t<ty+.5; q.v.style.boxShadow=ca&&z===1?`10px 0 0 -3px ${fixd?C.blue:'#fff'}`:'none'; } });
    wipe(why,seg(t,P[6]+.5,.6)*(z>.9?1:0)); why.style.color=okp>0?C.tealDk:C.red; why.style.opacity=1-upw;
    const bi=spring(t,P[6]+1.75,.45), pb=press(t,ap); put(btn,{y:130*(1-bi)+6*pb,s:1-.06*pb,o:bi>0?1:0}); btn.style.background=t>ap-.02?C.teal:pb>0?C.blueDk:C.blue; text(btn,t>ap?'Approved':'Approve');
    put(book,{y:560*(1-seg(t,rb+.02,.5,E.out))}); book.style.display=(t>rb)?'block':'none';
    const f=seg(t,dr,.42,E.io), land=spring(t,dr+.38,.35); wipe(slot,seg(t,dr+.36,.35)); wipe(slotT,seg(t,dr+.46,.5));
    put(slip,{x:lerp(590,58,f)+60*Math.sin(Math.PI*f),y:lerp(246,720,f),s:t>dr+.3?lerp(1.12,1,land):lerp(.4,1.12,seg(t,dr-.2,.28)),o:t>dr-.2?1:0});
    // P8
    pack.style.display=(t>P[8]-.25)?'block':'none'; const stk=seg(t,st,.34,E.io), mv=seg(t,go,.5,E.io), Y=lerp(cy8,1057,mv), S=lerp(1,.84,mv), hit=ld<=t?Math.sin(clamp((t-ld)/.28)*Math.PI)*.04:0;
    const PX=lerp(450,480,mv), ord=[2,1,0];
    docs.forEach((d,i)=>{ const en=seg(t,P[8]-.1+i*.06,.45), fx=170+i*280; d.style.zIndex=1+ord[i]; put(d,{x:lerp(fx,PX+i*11*S,stk)+900*(1-en),y:Y+(i*-9)*stk*S,s:1*S,sx:S*(1+hit),sy:S*(1-hit),r:lerp([-3,2,-2][i],0,stk)}); });
    const ck=seg(t,st+.22,.16,E.in); clip.style.zIndex=9; put(clip,{x:PX,y:Y-SY/2*S-70*(1-ck)+4,s:S,o:ck>0?1:0,origin:'0 0'});
    left.forEach((d,i)=>{ const q=seg(t,go+.3+i*.09,.45); put(d,{x:-70*(1-q),o:q}); draw(d.tk.path,seg(t,go+.55+i*.12,.25)); });
    const la=seg(t,ld,.25); dRect.style.stroke=la>0?C.teal:C.blue; dRect.style.strokeDasharray=la>0?'none':'18 13'; dRect.setAttribute('fill',la>0?C.tealLt:'none'); dArr.style.opacity=1-seg(t,go+.1,.2);
    draw(okT.path,seg(t,ld+.2,.35)); text(up,la>0?'1 packet':'Upload');
    cursor(t);
  } };
}
