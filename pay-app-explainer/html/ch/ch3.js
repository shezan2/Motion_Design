// Ch3: the other traps. One pile → two months → a plan that grows a building → a lien → two waivers in one packet → portals → a person at a desk.
export default function({stage,P,dur,K}){
  const {C,E,el,svg,put,seg,lerp,clamp,draw,text,css,paper,hash}=K, sp=K.spring, NS='http://www.w3.org/2000/svg';
  const $=(d,s)=>d.querySelector(s), $$=(d,s)=>[...d.querySelectorAll(s)];
  const bar=(p,x,y,w,h=14)=>el(p,{left:x,top:y,width:w,height:h,background:C.hair});
  const head=(p,s,size=54,x=36,y=28)=>el(p,{left:x,top:y,fontSize:size,fontWeight:700,letterSpacing:-1.2,lineHeight:1.15,whiteSpace:'nowrap'},s);
  const GREY='#94A3B8', tset=(e,s)=>e.setAttribute('transform',s);
  const SIG='M6 62 C22 8 46 -6 42 30 C38 66 18 84 26 60 C36 34 62 30 60 50 C58 70 76 62 84 46 C90 32 98 40 94 54 C92 70 112 58 122 40 C130 26 140 34 132 52 C126 68 152 62 164 44 C176 28 184 40 178 54 C174 68 206 56 250 34';
  // pen that rides the tip of a path; p = drawn fraction
  const PEN=`<g class="pen"><path d="M0 0 L10 -34 L26 -26 Z" fill="${C.ink}"/><path d="M10 -34 L64 -150 L84 -141 L26 -26 Z" fill="${C.blue}"/><path d="M64 -150 L72 -167 L92 -158 L84 -141 Z" fill="${C.blueDk}"/></g>`;
  const sign=(path,pen,t,a,d)=>{ const p=clamp((t-a)/d), q=E.io(p)*.6+p*.4; draw(path,q); const L=path._L, pt=path.getPointAtLength(L*q);
    const i=seg(t,a-.3,.3,E.out), o=seg(t,a+d+.05,.25,E.in); pen.style.opacity=t<a-.3?0:i*(1-o); tset(pen,`translate(${pt.x+(1-i)*120+o*160} ${pt.y-(1-i)*120-o*160})`); };

  /* ---------- P3 building (behind everything) ---------- */
  const bld=svg(stage,(()=>{ let s=`<g class="rise"><rect x="330" y="340" width="120" height="50" fill="${C.blueDk}"/><path d="M700 380V290" stroke="${C.blueDk}" stroke-width="8"/><rect x="280" y="380" width="520" height="810" fill="${C.blue}"/><rect x="262" y="372" width="556" height="26" fill="${C.blueDk}"/>`;
    for(let r=0;r<6;r++)for(let c=0;c<4;c++) s+=`<rect class="win" x="${322+c*116}" y="${436+r*104}" width="88" height="66" fill="${C.blueLt}"/>`;
    return s+`<rect x="470" y="1066" width="140" height="124" fill="#fff"/><path d="M540 1066V1190" stroke="${C.blue}" stroke-width="6"/></g>`; })(),1080,1920,{transformOrigin:'540px 1190px',clipPath:'polygon(-900px -900px,2400px -900px,2400px 1196px,-900px 1196px)'});
  const rise=$(bld,'.rise'), chains=[-1,1].map(d=>{ const g=document.createElementNS(NS,'g'); let s='';
    for(let i=-6;i<=6;i++) s+= i%2 ? `<path d="M${i*52-32} 0H${i*52+32}" stroke="${C.ink}" stroke-width="18" stroke-linecap="round"/>` : `<rect x="${i*52-38}" y="-21" width="76" height="42" rx="21" stroke="${C.ink}" stroke-width="13"/>`;
    g.innerHTML=s; $(bld,'svg').appendChild(g); return g; });
  const lock=document.createElementNS(NS,'g');
  lock.innerHTML=`<path class="shk" d="M-44 -40V-82a44 44 0 0 1 88 0V-40" stroke="${C.ink}" stroke-width="20"/><rect x="-74" y="-46" width="148" height="116" fill="${C.red}"/><circle cx="0" cy="2" r="14" fill="#fff"/><path d="M0 6V38" stroke="#fff" stroke-width="11"/>
    <g class="tag"><path d="M0 70V104" stroke="${C.ink}" stroke-width="6"/><path d="M-180 128L-150 98H150L180 128V272H-180Z" fill="#fff" stroke="${C.red}" stroke-width="7"/><text x="0" y="186" text-anchor="middle" font-family="Sans" font-weight="700" font-size="74" letter-spacing="-2" fill="${C.red}">Not paid</text><text x="0" y="242" text-anchor="middle" font-family="Sans" font-weight="600" font-size="50" fill="${C.ink}">Wiring sub</text></g>`;
  $(bld,'svg').appendChild(lock); const shk=$(lock,'.shk'), tag=$(lock,'.tag'), wins=$$(bld,'.win');

  /* ---------- P0/P1 pile, December, January ---------- */
  const pile=[['Retainage',150,260,-2.5],['December totals',190,375,1.6],['Change orders',140,490,-1.4],['Lien waivers',200,605,2.2],['GC rules',160,720,-1.2]].map(([s,x,y,r],i)=>{
    const d=paper(stage,{x,y,w:740,h:i===1?430:500}); head(d,s,58,36,26); if(i!==1){ [150,200,250,320,370,420].forEach((yy,k)=>bar(d,36,yy,[560,640,420,600,500,320][k])); } return {d,x,y,r}; });
  const x0=svg(pile[0].d,`<path d="M0 0L46 46" stroke="${C.red}" stroke-width="11"/><path d="M46 0L0 46" stroke="${C.red}" stroke-width="11"/>`,46,46,{left:650,top:36}), x0p=$$(x0,'path');
  const dec=pile[1].d; const decL=el(dec,{left:36,top:150,fontSize:40,fontWeight:600,lineHeight:1.3},'Wiring<br><span style="color:#64748B;font-weight:500">Billed so far</span>');
  const big=(p,x,y,w,s,size=84,o={})=>el(p,{left:x,top:y,width:w,height:120,lineHeight:'120px',fontFamily:'Mono',fontWeight:600,fontSize:size,textAlign:'center',letterSpacing:-2,...o},s);
  const decN=big(dec,504,140,360,'45,000'); bar(dec,36,310,660); bar(dec,36,350,560);
  const jan=paper(stage,{x:90,y:760,w:900,h:460}); head(jan,'January bill',58,36,26);
  [['Before',36],['Now',440],['Stored',690]].forEach(([s,x])=>el(jan,{left:x,top:116,fontSize:36,fontWeight:600,color:C.mute},s));
  const box=el(jan,{left:36,top:170,width:360,height:120,border:`5px dashed ${GREY}`});
  big(jan,440,170,210,'15,000',54,{textAlign:'left'}); big(jan,690,170,180,'5,000',54,{textAlign:'left'});
  el(jan,{left:36,top:318,width:828,height:4,background:C.ink}); el(jan,{left:36,top:358,fontSize:44,fontWeight:700},'Total');
  const tot=big(jan,464,328,400,'–',84,{textAlign:'right'});
  const chipA=big(stage,126,930,360,'45,000',84,{background:'#fff',color:C.blue,border:`5px solid ${C.blue}`,lineHeight:'110px'}), chipB=big(stage,126,930,360,'45,000',84,{background:'#fff',color:C.blue,border:`5px solid ${C.blue}`,lineHeight:'110px'});

  /* ---------- P2 plan + change order ---------- */
  const plan=paper(stage,{x:90,y:250,w:900,h:430}), sock=(x,y)=>`<g transform="translate(${x} ${y})"><path d="M-17 0a17 17 0 0 1 34 0Z" fill="currentColor"/><path d="M-8 -14V-30M8 -14V-30" stroke="currentColor" stroke-width="5"/></g>`;
  const planS=svg(plan,`<g stroke="${C.blue}" stroke-width="9" class="w"><path d="M70 60H600V370H70Z"/><path d="M290 60V160M290 230V370"/><path d="M290 250H430M500 250H600"/></g><g stroke="${C.blue}" stroke-width="4" class="w"><path d="M290 230a70 70 0 0 1 -70 -70H290"/><path d="M430 250a70 70 0 0 1 70 -70V250"/></g><g class="sk" style="color:${C.blue}">${sock(180,366)}${sock(390,366)}${sock(400,245)}</g>
    <g class="xr"><rect x="605" y="130" width="232" height="240" class="fill"/><path class="xw" d="M600 130H837V370H600" stroke-width="9"/><g class="xs">${sock(718,364)}</g></g>`,900,430);
  const walls=$$(planS,'.w path'), sk=$(planS,'.sk'), xr=$(planS,'.xr'), xw=$(planS,'.xw'), xf=$(planS,'.fill'), xs=$(planS,'.xs');
  const xl=el(plan,{left:610,top:180,width:222,textAlign:'center',fontSize:38,fontWeight:700,lineHeight:1.15},'Extra<br>room');
  const co=paper(stage,{x:90,y:710,w:900,h:510}); head(co,'Change order',58);
  const pA=el(co,{left:36,top:130,width:560,height:110,background:C.blue,color:'#fff',fontSize:42,fontWeight:600,lineHeight:'110px',paddingLeft:28},'Agreed price');
  const pB=el(co,{left:596,top:130,width:236,height:110,fontSize:42,fontWeight:600,lineHeight:'110px',textAlign:'center'},'Extra');
  const coS=svg(co,`<path d="M36 430H640" stroke="${C.ink}" stroke-width="4"/><path d="M44 386l26 26M70 386l-26 26" stroke="${GREY}" stroke-width="6"/><g transform="translate(110 318) scale(1.55)"><path class="sig" d="${SIG}" stroke="${C.blueDk}" stroke-width="4.4" stroke-linecap="round"/></g><g transform="translate(110 318)">${PEN}</g>`,900,510);
  el(co,{left:36,top:444,fontSize:32,color:C.mute},'Signature'); const coSig=$(coS,'.sig'), coPen=$(coS,'.pen');
  const signed=el(co,{left:680,top:350,width:184,height:82,border:`6px solid ${C.teal}`,color:C.teal,fontSize:42,fontWeight:700,lineHeight:'68px',textAlign:'center'},'Signed');

  /* ---------- P4-P7 packet with the two waivers ---------- */
  const pack=el(stage,{left:0,top:0,width:1080,height:1920,transformOrigin:'540px 760px'});
  const fold=el(pack,{left:90,top:290,width:900,height:900}); el(fold,{left:0,top:0,width:900,height:900,background:C.blue,boxShadow:'0 24px 60px rgba(11,27,58,.2)'});
  const W=430,H=620, waiver=()=>{ const d=el(pack,{left:0,top:0,width:W,height:H,background:'#fff',boxShadow:'0 2px 4px rgba(11,27,58,.1),0 20px 50px rgba(11,27,58,.18)',transformOrigin:'0 0'}); [[178,360],[206,300],[234,340]].forEach(([y,w])=>bar(d,32,y,w,12));
    const s=svg(d,`<path d="M32 356H398" stroke="${C.ink}" stroke-width="3.5"/><g transform="translate(60 272) scale(1.1)"><path class="sig" d="${SIG}" stroke="${C.blueDk}" stroke-width="5" stroke-linecap="round"/></g><g transform="translate(60 272) scale(1.1)">${PEN}</g>`,W,H); return {d,sig:$(s,'.sig'),pen:$(s,'.pen')}; };
  const c1=waiver(), u1=waiver();   // c1 conditional, u1 unconditional
  const clipT=el(c1.d,{left:32,top:22,width:392,height:66,overflow:'hidden'}), tL=head(clipT,'Lien waiver',54,0,2), tC=head(clipT,'Conditional',54,0,2), tW=head(c1.d,'waiver',54,32,82);
  head(u1.d,'Unconditional',54,32,24); head(u1.d,'waiver',54,32,82);
  const give=el(c1.d,{left:32,top:410,fontSize:42,fontWeight:600,lineHeight:1.25},'We give up<br>our claim.');
  const cond=el(c1.d,{left:24,top:386,width:382,height:210,background:C.blueLt}); el(cond,{left:20,top:20,fontSize:40,fontWeight:700,letterSpacing:-.8,whiteSpace:'nowrap'},'Only if paid');
  const sw=el(cond,{left:264,top:18,width:98,height:54,borderRadius:'27px'}), knob=el(sw,{left:6,top:6,width:42,height:42,borderRadius:'50%',background:'#fff'});
  const coin=`<circle cx="45" cy="45" r="43" fill="${C.amber}"/><circle cx="45" cy="45" r="32" stroke="#fff" stroke-width="4"/><text x="45" y="61" text-anchor="middle" font-family="Mono" font-weight="700" font-size="45" fill="#fff">$</text>`;
  const coins=[0,1,2].map(i=>{ const L=24+i*122; svg(cond,`<circle cx="45" cy="45" r="42" stroke="${GREY}" stroke-width="4" stroke-dasharray="10 9"/>`,90,90,{left:L,top:96}); return svg(cond,coin,90,90,{left:L,top:96}); });
  const paid=el(u1.d,{left:62,top:420,width:306,height:140,border:`10px solid ${C.teal}`,color:C.teal,fontSize:96,fontWeight:800,letterSpacing:-2,lineHeight:'116px',textAlign:'center'},'Paid');
  const lab=s=>{ const d=el(pack,{left:0,top:0,width:400,height:80,background:C.ink,color:'#fff',fontSize:44,fontWeight:700,lineHeight:'80px',paddingLeft:24}); el(d,{left:24,top:0},s);
    const m=svg(d,`<path class="ok" d="M6 26L22 42L50 8" stroke="#fff" stroke-width="9"/><path class="no" d="M8 6L46 44M46 6L8 44" stroke="#fff" stroke-width="9"/>`,54,50,{left:326,top:15}); return {d,ok:$(m,'.ok'),no:$(m,'.no')}; };
  const lT=lab('This month'), lL=lab('Last month');
  const pocket=el(pack,{left:90,top:1060,width:900,height:130,background:C.blueDk,color:'#fff',fontSize:46,fontWeight:700,lineHeight:'130px',paddingLeft:36},'January bill packet');
  const rej=el(pack,{left:170,top:640,width:740,height:200,border:`16px solid ${C.red}`,color:C.red,background:'#fff',fontSize:148,fontWeight:800,letterSpacing:-5,lineHeight:'160px',textAlign:'center'},'Rejected');

  /* ---------- P9 person (under the portals, which fall into the pile) ---------- */
  const SK='#C68A63', SKd='#AE7450', N=27, rowsY=[0,1,2,3,4,5].map(i=>868+i*44), TX=588;
  let slabs=''; for(let i=0;i<N;i++){ const o=(hash(i)-.5)*34; slabs+=`<g class="slab"><rect x="${700+o}" y="${1066-i*17}" width="244" height="15" fill="${i%5===2?C.blueLt:'#fff'}"/><path d="M${700+o} ${1082-i*17}h244" stroke="#B6C2D4" stroke-width="2.5"/></g>`; }
  const man=svg(stage,`<g class="body"><path d="M210 900C196 690 230 610 330 588L470 588C570 610 604 690 590 900Z" fill="${C.blue}"/><path d="M350 500H450V590C450 640 350 640 350 590Z" fill="${SKd}"/><path d="M334 590L400 662L466 590L484 604L400 716L316 604Z" fill="#fff"/>
      <g class="hd"><path d="M296 420C280 300 340 252 408 254C486 256 522 314 506 420L500 440H300Z" fill="${C.navy}"/><ellipse cx="302" cy="440" rx="20" ry="28" fill="${SK}"/><ellipse cx="498" cy="440" rx="20" ry="28" fill="${SK}"/><path d="M312 380C312 340 488 340 488 380V450C488 520 446 552 400 552C354 552 312 520 312 450Z" fill="${SK}"/><path d="M304 404C312 330 390 372 432 340C456 366 492 360 497 404C506 300 470 282 400 282C326 282 296 320 304 404Z" fill="${C.navy}"/>
      <g class="fc"><path d="M334 412L378 418M466 412L422 418" stroke="${C.navy}" stroke-width="8"/><path d="M338 440a21 14 0 0 0 42 0M420 440a21 14 0 0 0 42 0" stroke="${C.navy}" stroke-width="6"/><path d="M400 440L392 476H408" stroke="${SKd}" stroke-width="6"/><path d="M376 510Q400 498 424 510" stroke="${C.navy}" stroke-width="6"/></g></g></g>
    <path d="M150 800H930L990 1130H90Z" fill="#BFD0EC"/><rect x="90" y="1130" width="900" height="96" fill="${C.blueDk}"/>
    <g class="calc"><rect x="136" y="900" width="150" height="206" fill="${C.ink}"/><rect x="152" y="916" width="118" height="44" fill="${C.tealLt}"/>${[0,1,2,3,4,5,6,7,8].map(i=>`<rect class="key" x="${152+i%3*42}" y="${974+(i/3|0)*42}" width="34" height="32" fill="#fff"/>`).join('')}</g>
    <g class="sh"><path d="M322 822H640V1118H322Z" fill="#8FA8CF"/><path d="M314 814H634V1112H314Z" fill="#fff"/><path d="M336 838H480" stroke="${C.ink}" stroke-width="12"/>${rowsY.map((y,i)=>`<path d="M336 ${y+8}H${[510,470,525,490,450,500][i]}" stroke="${GREY}" stroke-width="10"/><path class="tk" d="M${TX-22} ${y+4}L${TX-10} ${y+18}L${TX+14} ${y-12}" stroke="${C.blue}" stroke-width="8"/>`).join('')}</g>
    ${slabs}<path class="armL" stroke="${C.blueDk}" stroke-width="74" stroke-linejoin="round" stroke-linecap="round"/><g class="hL"><ellipse cx="0" cy="0" rx="36" ry="30" fill="${SK}"/><path d="M10 14L22 42" stroke="${SK}" stroke-width="18" stroke-linecap="round"/></g>
    <path class="armR" stroke="${C.blueDk}" stroke-width="74" stroke-linejoin="round" stroke-linecap="round"/><g class="hR"><path d="M0 0L8 -24L20 -14Z" fill="${C.ink}"/><path d="M8 -24L74 -122L90 -111L20 -14Z" fill="${C.amber}"/><ellipse cx="52" cy="-44" rx="36" ry="30" fill="${SK}"/><path d="M40 -34L24 -32" stroke="${SK}" stroke-width="18" stroke-linecap="round"/></g>`);
  const m={body:$(man,'.body'),hd:$(man,'.hd'),fc:$(man,'.fc'),armL:$(man,'.armL'),armR:$(man,'.armR'),hL:$(man,'.hL'),hR:$(man,'.hR'),tk:$$(man,'.tk'),slab:$$(man,'.slab'),key:$$(man,'.key')};

  /* ---------- P8 portals ---------- */
  const ports=[['A',C.blueDk,['PDF only','Signed by hand','All in one file']],['B',C.ink2,['Spreadsheet only','Signed online','One file per form']],['C','#0E5A73',['Scans accepted','Notary stamp','Waivers first']]].map(([n,col,rules],i)=>{
    const d=paper(stage,{x:90,y:250+i*328,w:900,h:308}); el(d,{left:0,top:0,width:900,height:74,background:col}); [0,1,2].forEach(k=>el(d,{left:26+k*30,top:28,width:18,height:18,borderRadius:'50%',background:'rgba(255,255,255,.55)'}));
    el(d,{left:136,top:0,lineHeight:'74px',fontSize:38,fontWeight:700,color:'#fff'},'GC portal '+n);
    const rl=rules.map((s,k)=>{ const r=el(d,{left:36,top:92+k*68,width:560,height:60,fontSize:42,fontWeight:600,lineHeight:'60px',paddingLeft:58},s); el(r,{left:0,top:14,width:32,height:32,border:`5px solid ${col}`}); return r; });
    const up=el(d,{left:640,top:100,width:224,height:182,border:`5px dashed ${GREY}`}); const ar=svg(up,`<path d="M107 118V30M70 64L107 28L144 64" stroke="${GREY}" stroke-width="11"/>`,214,172); el(up,{left:0,top:122,width:214,textAlign:'center',fontSize:32,fontWeight:600,color:C.mute},'Upload');
    const pk=el(d,{left:640,top:100,width:224,height:182,background:C.blue}); el(pk,{left:22,top:16,width:84,height:120,background:'#fff'}); el(pk,{left:118,top:16,width:84,height:120,background:'#fff'}); el(pk,{left:0,top:116,width:224,height:66,background:C.blueDk,color:'#fff',fontSize:34,fontWeight:700,lineHeight:'66px',textAlign:'center'},'Packet');
    return {d,rl,pk,up}; });

  /* ---------- timing ---------- */
  const [p0,p1,p2,p3,p4,p5,p6,p7,p8,p9]=P, land=i=>i?p0+.25+i*.3:-9;
  const r1={go:p1+.38,hit:p1+.86,go2:p1+1.4,in:p1+1.92}, c2={xr:p2+.75,sh:p2+1.35,sig:p2+2.55,sd:.8}; c2.ok=c2.sig+c2.sd+.1;
  const l3={ch:p3+.55,lk:p3+1.05}, w4={sig:p4+.75,sd:.7}; w4.open=w4.sig+w4.sd+.08;
  const c5=[0,1,2].map(i=>p5+1.25+i*.28), on5=c5[2]+.45, lab5=Math.min(on5+.5,p6-.9);
  const u6=p6+.5, ok6=p6+1.35, j7={sw:p7-.06,bad:p7+.5,st:p7+.9};
  const up8=[0,1,2].map(i=>p8+2.1+i*.5), t9=p9+.95, step=(dur-.9-t9)/5.4, tk9=rowsY.map((_,i)=>t9+i*step);
  const mix=(a,b,p)=>a.map((v,i)=>lerp(v,b[i],p));

  function frame(t){
    /* P0-P1 */
    const sweep=i=>seg(t,p1-.26+i*.02,.28,E.in);
    pile.forEach((o,i)=>{ if(i===1){ const a=sp(t,land(1),.5), m1=sp(t,p1-.14,.5), ex=seg(t,p2-.26,.26,E.in); css(o.d,{width:lerp(740,900,m1)});
        put(o.d,{x:lerp(0,90-o.x,m1)-ex*1100,y:(1-a)*-1000+lerp(0,250-o.y,m1),r:lerp(o.r,0,m1)+(1-a)*9,o:t<land(1)||t>p2?0:1}); return; }
      const a=i?sp(t,land(i),.5):1, press=[2,3,4].filter(k=>k>i).reduce((s,k)=>s+(t>land(k)?Math.exp(-(t-land(k))*9)*Math.sin((t-land(k))*22)*5:0),0);
      const ex=sweep(4-i); put(o.d,{x:ex*(i%2?1000:-1000),y:(1-a)*(i?-1300:0)+press,r:o.r+(1-a)*(i%2?14:-14)+ex*12,o:t<land(i)||ex>=1?0:1}); });
    draw(x0p[0],seg(t,p0-.15,.2)); draw(x0p[1],seg(t,p0+.02,.2));
    { const s=seg(t,p1,.2); [decL,decN].forEach(e=>e.style.opacity=s); }
    const j=sp(t,p1-.08,.5), jx=seg(t,p2-.24,.26,E.in), kick=t>r1.hit?Math.exp(-(t-r1.hit)*9)*Math.sin((t-r1.hit)*40)*16:0, okIn=t>=r1.in;
    put(jan,{x:kick+jx*1100+(1-j)*1050,y:(okIn?8*Math.exp(-(t-r1.in)*10):0),o:t<p1-.08||t>p2+.03?0:1});
    const bad=t>=r1.hit&&t<r1.go2+.1; css(box,{borderColor:okIn?C.teal:bad?C.red:GREY,borderStyle:okIn||bad?'solid':'dashed',background:okIn?C.tealLt:bad?C.redLt:'#fff'});
    const fly=(d,a,b,stop)=>{ const q=seg(t,a,b-a,E.io), X0=90+504-126, Y0=250+140-930; return {x:lerp(X0,0,q)+Math.sin(q*Math.PI)*-40,y:lerp(Y0,stop,q)}; };
    { const f=fly(chipA,r1.go,r1.hit,-6), u=t-r1.hit; text(chipA,t<lerp(r1.go,r1.hit,.5)?'45,000':'54,000'); const red=u>=0; css(chipA,{color:red?C.red:C.blue,borderColor:red?C.red:C.blue,background:red?C.redLt:'#fff'});
      const v=u>0?{x:f.x+u*900+u*u*1100,y:f.y-620*u+1000*u*u,r:u*30}:{x:f.x,y:f.y,r:0}; put(chipA,{...v,o:t<r1.go||u>.85?0:1}); }
    { const f=fly(chipB,r1.go2,r1.in,0); css(chipB,{color:okIn?C.tealDk:C.blue,borderColor:okIn?C.teal:C.blue,background:okIn?C.tealLt:'#fff'}); put(chipB,{x:f.x+jx*1100,y:f.y,s:1+Math.sin(seg(t,r1.in,.3)*Math.PI)*.06,o:t<r1.go2||t>p2+.03?0:1}); }
    { const q=seg(t,r1.in+.15,.6); text(tot,q<=0?'–':Math.round(65000*q).toLocaleString('en-US')); tot.style.color=q<=0?GREY:C.ink; }

    /* P2 */
    const pl=sp(t,p2-.12,.48), g=seg(t,p3-.24,.34,E.io), ok=seg(t,c2.ok,.25), col=t>=c2.ok?C.teal:C.amber;
    put(plan,{x:(1-pl)*1050,y:g*727,sx:lerp(1,.72,g),sy:lerp(1,.03,g),origin:'50% 50%',o:t<p2-.12||t>p4-.02?0:1});
    if(t>p3-.1){ const q=seg(t,p4-.16,.14,E.in); plan.style.opacity=1-q; }
    walls.forEach((w,i)=>draw(w,seg(t,p2-.14+i*.04,.45,E.out))); sk.style.opacity=seg(t,p2+.3,.2);
    xw.setAttribute('stroke',col); draw(xw,seg(t,c2.xr,.5,E.io)); xf.setAttribute('fill',t>=c2.ok?C.tealLt:C.amberLt); xf.style.opacity=seg(t,c2.xr+.25,.25); xs.style.color=col; xs.style.opacity=seg(t,c2.xr+.5,.15);
    { const s=sp(t,c2.xr+.35,.4); put(xl,{s:lerp(.6,1,s),o:clamp(s*3)}); xl.style.color=t>=c2.ok?C.tealDk:'#9A5200'; }
    { const s=sp(t,c2.sh,.5), ex=seg(t,p3-.28,.26,E.in); put(co,{x:(1-s)*1050-ex*1100,r:(1-s)*4+ex*-4,o:t<c2.sh||ex>=1?0:1}); }
    { const s=sp(t,c2.ok,.35,.6); put(pB,{x:lerp(32,0,s)}); css(pB,t>=c2.ok?{background:C.teal,color:'#fff',border:'none',lineHeight:'110px'}:{background:'#EEF2F7',color:GREY,border:`5px dashed ${GREY}`,lineHeight:'100px'}); put(pA,{x:t>c2.ok+.06?-7*Math.exp(-(t-c2.ok-.06)*12):0}); }
    sign(coSig,coPen,t,c2.sig,c2.sd); { const s=seg(t,c2.ok+.35,.14,E.in); put(signed,{s:lerp(1.9,1,s),r:-5,o:s?clamp(s*2):0}); }

    /* P3-P4 building */
    const up=sp(t,p3-.02,.6,.85), mv=seg(t,p4-.16,.42,E.io), bx=seg(t,p5-.28,.28,E.in), sq=t>l3.ch+.32?Math.exp(-(t-l3.ch-.32)*8)*Math.cos((t-l3.ch-.32)*26)*.022:0, push=seg(t,l3.lk+.3,2.5,E.out)*.015*(1-mv);
    tset(rise,`translate(0 ${1190}) scale(${1-sq} ${Math.max(.001,up)}) translate(0 -1190)`.replace('scale(','translate('+540+' 0) scale(').replace('translate(0 -1190)','translate(-540 -1190)'));
    put(bld,{x:mv*-289-bx*520,s:lerp(1,.62,mv)+push,o:t<p3-.02||bx>=1?0:1});
    const fall=Math.max(0,t-w4.open-.1);
    chains.forEach((c,i)=>{ const d=i?1:-1, q=seg(t,l3.ch+i*.05,.32,E.expo), f=fall; tset(c,`translate(${540+d*(1-q)*900+d*f*260} ${740+(1-q)*-500+f*f*2600}) rotate(${(i?-44:44)+f*d*50})`); c.style.opacity=t<l3.ch||f>1?0:1; });
    { const q=seg(t,l3.lk,.18,E.in), u=Math.max(0,t-l3.lk-.18), f=Math.max(0,fall-.1), o=seg(t,w4.open,.14); tset(lock,`translate(540 ${lerp(560,740,q)+f*f*2600}) rotate(${f*-70}) scale(${lerp(1.7,1,q)})`); lock.style.opacity=t<l3.lk||f>1?0:clamp(q*4+.1);
      shk.setAttribute('transform',`translate(0 ${-34*o}) rotate(${o*24} 44 -40)`); tset(tag,`rotate(${Math.exp(-u*3.2)*Math.sin(u*10)*9} 0 70)`); }
    wins.forEach((w,i)=>{ const q=seg(t,w4.open+.35+(23-i)*.018,.05); w.setAttribute('fill',q>0?'#fff':C.blueLt); });

    /* P4-P7 waivers. positions: [x,y,scale] */
    const A4=[452,330,1.25], A5=[250,368,1.35], R6=[555,480,.93], L6=[125,480,.93];
    const in4=sp(t,p4-.1,.5), m5=sp(t,p5-.14,.5,.9), m6=sp(t,p6-.12,.5,.85), sW=seg(t,j7.sw,.5,E.io), arc=Math.sin(sW*Math.PI);
    let q=mix(mix(A4,A5,m5),R6,m6); q=mix(q,L6,sW); put(c1.d,{x:q[0]+(1-in4)*760,y:q[1]+arc*60,s:q[2]*(1-arc*.06),r:(1-in4)*8+arc*-5,o:t<p4-.1?0:1});
    const uIn=sp(t,p6-.04,.5); q=mix(L6,R6,sW); put(u1.d,{x:q[0]-(1-uIn)*760,y:q[1]-arc*70,s:q[2]*(1+arc*.07),r:(1-uIn)*-8+arc*6,o:t<p6-.04?0:1}); c1.d.style.zIndex=1; u1.d.style.zIndex=2; pocket.style.zIndex=3; rej.style.zIndex=4; lT.d.style.zIndex=lL.d.style.zIndex=0;
    sign(c1.sig,c1.pen,t,w4.sig,w4.sd); draw(u1.sig,1); u1.pen.style.opacity=0;
    // that demonstrated how it works; in January's packet the payment hasn't arrived yet, so the switch goes back to open
    const back=seg(t,p6-.3,.28,E.in), on=t>=on5&&t<p6-.1; c1.sig.setAttribute('stroke',t<p5||t>=on5?C.blueDk:'#B4C0D0');
    { const s=seg(t,p5-.08,.3); put(tL,{y:-74*s}); put(tC,{y:74*(1-s)}); put(tW,{x:(1-s)*-30,o:s}); put(give,{x:s*-60,o:1-clamp(s*2)}); const cIn=sp(t,p5+.1,.45); put(cond,{s:lerp(.86,1,cIn),o:clamp(cIn*3)}); }
    coins.forEach((c,i)=>{ const s=sp(t,c5[i]-.3,.42,.72); put(c,{x:(1-s)*(420-i*50)+back*420,y:(1-s)*-760-back*760,r:(1-s)*200,o:t<c5[i]-.3||back>=1?0:1}); });
    { const s=sp(t,on5,.28,.7); put(knob,{x:s*44*(1-back)}); sw.style.background=on?C.teal:GREY; cond.style.background=on?C.tealLt:C.blueLt; }
    const fIn=sp(t,p6-.14,.5,.9); put(fold,{x:(1-fIn)*1050,o:t<p6-.14?0:1}); put(pocket,{x:(1-fIn)*1050,o:t<p6-.14?0:1});
    const wrong=t>=j7.bad, lbl=(l,x,y,s,o,tk)=>{ put(l.d,{x:x+(wrong?Math.exp(-(t-j7.bad)*9)*Math.sin((t-j7.bad)*42)*10:0),y,s,o,origin:'0 0'}); l.d.style.background=wrong?C.red:C.ink; draw(l.ok,wrong?0:seg(t,tk,.22)); draw(l.no,wrong?seg(t,j7.bad,.2):0); };
    { const s=sp(t,lab5,.42), z=mix([250,262,1.18],[555,366,1],m6); lbl(lT,z[0],z[1]+(1-s)*110,z[2],t<lab5?0:1,ok6+.3); }
    { const s=sp(t,p6+.1,.45); lbl(lL,125-(1-s)*640,366,1,t<p6+.1?0:1,ok6); }
    { const s=seg(t,u6-.14,.14,E.in); put(paid,{s:lerp(2,1,s),r:-7,o:clamp(s*2)}); }
    { const s=seg(t,j7.st-.13,.13,E.in), u=Math.max(0,t-j7.st), b=sp(t,j7.st,.5,.5), ex=seg(t,p8-.24,.28,E.in); put(rej,{s:lerp(1.9,1,s),r:-9,o:clamp(s*2)});
      put(pack,{y:b*26,x:b*-6-ex*1150,r:b*3.2-ex*8,s:1-b*.07,o:ex>=1?0:1}); }

    /* P8 portals, which drop onto the pile at P9 */
    ports.forEach((o,i)=>{ const s=sp(t,p8-.12+i*.1,.5), e=seg(t,p9-.3+i*.05,.34,E.io); const y0=250+i*328;
      put(o.d,{x:(1-s)*(i%2?-1000:1000)+e*(822-540),y:e*(606-i*-14-(y0+154)),sx:lerp(1,.27,e),sy:lerp(1,.05,e),o:t<p8-.12+i*.1||e>=1?0:1});
      o.rl.forEach((r,k)=>{ const q=seg(t,p8+.35+i*.22+k*.16,.3); r.style.clipPath=`inset(0 ${(1-q)*100}% 0 0)`; r.style.transform=`translateX(${(1-q)*-24}px)`; });
      const f=sp(t,up8[i]-.3,.4); put(o.pk,{x:(1-f)*420,y:0,r:(1-f)*10,o:t<up8[i]-.3?0:1}); o.d.style.overflow=e>0||s<.98?'visible':'hidden'; });

    /* P9 */
    const mi=sp(t,p9-.16,.55,.9); put(man,{x:(1-mi)*-1080,o:t<p9-.16?0:1});
    m.slab.forEach((s,i)=>{ const q=sp(t,p9-.1+i*.018,.35); tset(s,`translate(0 ${(1-q)*-420})`); s.style.opacity=clamp(q*5); });
    let hx=TX+30,hy=rowsY[0]-60; rowsY.forEach((y,i)=>{ const a=tk9[i]; draw(m.tk[i],seg(t,a,.2,E.io)); });
    { const k=rowsY.reduce((s,_,i)=>i?s+seg(t,tk9[i]-.34,.3,E.io):s,0), y=lerp(rowsY[0],rowsY[5],k/5); let d=seg(t,tk9[0]-.35,.3,E.io); hx=TX+lerp(50,18,d); hy=y-lerp(70,10,d);
      tk9.forEach(a=>{ const w=clamp((t-a)/.2); if(w>0&&w<1){ const r=E.io(w); hx=TX+(r<.35?lerp(-22,-10,r/.35):lerp(-10,14,(r-.35)/.65)); hy=y+(r<.35?lerp(4,18,r/.35):lerp(18,-12,(r-.35)/.65)); } else if(t>=a+.2&&t<a+.45) { const r=seg(t,a+.2,.25); hx=lerp(TX+14,TX+18,r); } });
      { const z=seg(t,tk9[5]+.25,.45,E.io); hx+=z*44; hy+=z*6; } tset(m.hR,`translate(${hx} ${hy})`); m.armR.setAttribute('d',`M548 664L${640} ${790+k*6}L${hx+80} ${hy-46}`); tset(m.hd,`translate(0 ${k*3}) rotate(${2+k*.7} 400 560)`); tset(m.fc,`translate(6 ${8+k*2})`); }
    { const n=Math.floor((t-p9-.6)/(step/2)), u=((t-p9-.6)/(step/2))%1, press=t>p9+.6&&t<dur-.3?Math.sin(clamp(u/.35)*Math.PI)*10:0, k=t>p9+.6?[4,1,8,3,5,0,7,2][Math.min(n,11)%8]:4, kp=t>p9+.6?[4,4,1,8,3,5,0,7,2][Math.min(n,11)%8]:4;
      const gx=i=>152+i%3*42+17, gy=i=>974+(i/3|0)*42+16, e=E.io(clamp(u/.25)), x=lerp(gx(kp),gx(k),e)-22, y=lerp(gy(kp),gy(k),e)-52+press; tset(m.hL,`translate(${x} ${y})`); m.armL.setAttribute('d',`M252 664L176 800L${x-4} ${y-26}`); m.key.forEach((r,i)=>r.setAttribute('fill',press>4&&i===k?C.amber:'#fff')); }
  }
  const cues=[ ...[1,2,3,4].map(i=>({t:land(i)+.16,s:'tap',g:-15,n:-i})),
    {t:p1-.02,s:'whoosh',g:-16,at:'peak'},{t:r1.hit,s:'reverse',g:-18,at:'peak'},{t:r1.hit+.02,s:'kick',g:-11},{t:r1.in,s:'press',g:-9},
    {t:p2+.02,s:'whoosh2',g:-15,at:'peak'},{t:c2.xr+.1,s:'pluck',g:-16},{t:c2.sh+.14,s:'swish',g:-16,at:'peak'},{t:c2.sig+.1,s:'swish',g:-20},{t:c2.ok+.08,s:'press',g:-9},
    {t:p3+.1,s:'whoosh',g:-14,at:'peak'},{t:l3.ch+.2,s:'whoosh2',g:-16,at:'peak'},{t:l3.lk+.18,s:'kick',g:-8},
    {t:p4+.04,s:'whoosh',g:-16,at:'peak'},{t:w4.sig+.1,s:'swish',g:-20},{t:w4.open,s:'tap',g:-14},{t:w4.open+.5,s:'whoosh2',g:-16,at:'peak'},
    {t:p5,s:'swish',g:-15,at:'peak'},...c5.map((a,i)=>({t:a-.02,s:'pluck',g:-17,n:i*2})),{t:on5+.06,s:'press',g:-9},{t:lab5+.14,s:'tap',g:-16},
    {t:p6+.04,s:'whoosh',g:-14,at:'peak'},{t:u6,s:'kick',g:-9},{t:ok6+.05,s:'tap',g:-17},{t:ok6+.35,s:'tap',g:-17,n:2},
    {t:j7.sw+.25,s:'whoosh2',g:-14,at:'peak'},{t:j7.st,s:'impact',g:-8},
    {t:p8+.05,s:'whoosh',g:-14,at:'peak'},...up8.map((a,i)=>({t:a,s:'tap',g:-15,n:i})),
    {t:p9-.02,s:'whoosh2',g:-14,at:'peak'},...tk9.map((a,i)=>({t:a+.08,s:'tap',g:-18,n:i%2})) ];
  return {frame,cues};
}
