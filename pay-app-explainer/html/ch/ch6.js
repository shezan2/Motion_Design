// One calendar carries the chapter. It works like an accordion: the week in question opens a gap in the grid and the scene
// plays inside it, while every other day stays on screen as a thin strip. Done days stay filled, so progress piles up.
export default function({stage,P,dur,K}){
  const {C,E,clamp,lerp,seg,spring,el,svg,put,css,draw,text}=K;
  const X0=90,Y0=250,CW=900/7,G=6,HEAD=44,LIT='#FFFFFF',PAST='#A9C4F5',BASE='#3A74D0',ROAD='#0A3A8A';
  // offsets were tuned on these phrase lengths; if a phrase is retimed they stretch with it
  const BASE_D=[3.45,2.37,5.34,6.4,3.72,5.32,4.78,5];
  const at=(i,o)=>P[i]+o*clamp(((P[i+1]??dur)-P[i])/BASE_D[i],.6,1.5);
  const mix=(a,b,p)=>{const f=h=>[1,3,5].map(i=>parseInt(h.slice(i,i+2),16)),A=f(a),B=f(b);return `rgb(${A.map((v,i)=>Math.round(lerp(v,B[i],clamp(p)))).join(',')})`;};

  // ---------- accordion layouts: pitch of each row, height of the gap after each row, height of the February band
  const SL=32, OP=980-HEAD-2*96-7*SL-40;
  const lay=(big,after)=>({h:Array.from({length:9},(_,r)=>big.includes(r)?96:SL),g:Array.from({length:9},(_,r)=>r===after?OP:0),f:40});
  const WHOLE={h:Array(9).fill(96),g:Array(9).fill(0),f:66};
  const KEYS=[[-9,WHOLE],[P[1]-.3,lay([0,1],1)],[P[2]-.3,lay([1,2],2)],[P[3]-.3,lay([2,3],2)],[P[4]-.3,lay([3,4],4)],[P[5]-.3,lay([5,6],6)],[P[6]-.3,lay([7,8],6)],[at(6,2.15),WHOLE]];
  const resolve=t=>{ let i=0; while(i<KEYS.length-1&&t>=KEYS[i+1][0]) i++; const a=KEYS[Math.max(0,i-1)][1],b=KEYS[i][1],p=i?seg(t,KEYS[i][0],.55,E.io):1, L=(u,v)=>lerp(u,v,p);
    const h=b.h.map((v,r)=>L(a.h[r],v)), g=b.g.map((v,r)=>L(a.g[r],v)), f=L(a.f,b.f), y=[], gy=[]; let c=Y0+HEAD;
    for(let r=0;r<9;r++){ if(r===5) c+=f; y[r]=c; c+=h[r]; gy[r]=c; c+=g[r]; } return {h,g,f,y,gy,fy:y[5]-f}; };

  // ---------- scene drawers, clipped to the gap they live in
  const drawer=()=>el(stage,{left:X0,width:900,overflow:'hidden'});
  const D1=drawer(),D2=drawer(),D3=drawer(),D4=drawer();

  // ---------- calendar
  const cal=el(stage,{left:0,top:0});
  const wd=['Mon','Tue','Wed','Thu','Fri','Sat','Sun'].map((d,i)=>el(cal,{left:X0+i*CW,top:Y0-4,width:CW-G,textAlign:'center',fontSize:30,fontWeight:500,color:PAST},d));
  const jan=el(cal,{left:X0,width:500,fontWeight:700,letterSpacing:'-.03em',whiteSpace:'nowrap'},'January'), feb=el(cal,{left:X0,width:500,fontWeight:700,letterSpacing:'-.03em',whiteSpace:'nowrap'},'February');
  // fill time of every day, and when its stretch of the plan is over
  const gateOpen=at(3,4.25), signT=at(5,2.5);
  const fillAt=d=>d===1?at(1,-.1):d<=8?at(1,0)+(d-2)*.1:d<=17?at(2,0)+(d-9)*.06:d<=19?gateOpen+.75+(d-18)*.15:d<=25?at(4,0)+(d-20)*.06:d<=43?at(5,.1)+(d-26)*(signT-at(5,.1))/17:d<=51?at(6,.05)+(d-44)*.06:d===52?at(6,.55):1e9;
  const pastAt=d=>d<=8?P[2]-.2:d<=17?P[3]+.0:d<=19?P[4]-.2:d<=25?P[5]-.2:d<=43?P[6]-.1:1e9;
  const cells=Array.from({length:53},(_,i)=>{ const d=i+1,k=i+4,c=k%7,r=(k/7)|0, n=d>31?d-31:d;
    const e=el(cal,{overflow:'hidden'}), f=el(e,{left:0,top:0,width:'100%',height:'100%',transformOrigin:'50% 100%'}), tx=el(e,{left:0,top:0,width:'100%',textAlign:'center',fontFamily:'Mono',fontWeight:600},''+n); return {d,c,r,e,f,tx,ft:fillAt(d),pt:pastAt(d)}; });
  const cx=c=>X0+c*CW+(CW-G)/2;
  const deadline=el(cal,{fontSize:64,fontWeight:700,letterSpacing:'-.03em',left:X0+CW+14,whiteSpace:'nowrap'},'Deadline');
  const marks=svg(stage,`<rect id="a" stroke="${C.red}" stroke-width="8"/><path id="b" stroke="${C.red}" stroke-width="9" stroke-linecap="round" d="M58 -50C-10 -66 -84 -44 -82 4C-80 56 62 62 80 8C92 -36 20 -62 -44 -48"/>`);
  const gateRing=marks.querySelector('#a'), circ=marks.querySelector('#b');

  // ---------- P1 the demo window
  const win=el(D1,{left:0,top:14,width:900,height:OP-28,background:C.paper,color:C.ink});
  el(win,{left:0,top:0,width:900,height:64,background:C.blueLt}); [0,1,2].forEach(i=>el(win,{left:26+i*30,top:24,width:16,height:16,background:'#8FB2EA'}));
  el(win,{left:130,top:12,fontSize:32,fontWeight:600,color:C.blue},'Demo');
  const ws=el(win,{left:40,top:96,width:280,height:330,background:C.paper,border:`4px solid ${C.ink}`});
  const wBars=[0,1,2,3,4].map(i=>el(ws,{left:24,top:i?74+i*42:26,width:i?[0,224,170,224,110][i]:120,height:i?16:30,background:i?C.hair:C.blue,transformOrigin:'0 50%'}));
  const scan=el(ws,{left:-16,top:0,width:304,height:8,background:C.teal});
  const wr=['Sums add up','5% held, not 10%','Waiver matches'].map((s,i)=>{ const r=el(win,{left:370,top:104+i*80,width:500,height:70}); el(r,{left:76,top:10,fontSize:38,fontWeight:550,whiteSpace:'nowrap'},s);
    const v=el(r,{left:0,top:4},`<svg width="56" height="56" fill="none"><rect x="3" y="3" width="50" height="50" stroke="${C.hair}" stroke-width="5"/><path d="M12 29L24 41L46 13" stroke="${C.teal}" stroke-width="9"/></svg>`); r.tick=v.querySelector('path'); return r; });
  const wBtn=el(win,{left:370,top:350,width:490,height:76,background:C.teal,color:'#fff',fontSize:38,fontWeight:650,lineHeight:'76px',textAlign:'center'},'Ready to send');

  // ---------- P2 300 envelopes, one per sub
  const cnt=el(D2,{left:0,top:372,fontFamily:'Mono',fontWeight:700,fontSize:104,lineHeight:1,letterSpacing:'-.05em'},'0'), cnt2=el(D2,{left:212,top:372,fontFamily:'Mono',fontWeight:700,fontSize:104,lineHeight:1,letterSpacing:'-.05em',whiteSpace:'pre'},'to 300'), cntL=el(D2,{right:0,top:420,fontSize:38,fontWeight:600,color:PAST},'subs contacted');
  const COLS=25, EW=30, EH=21, envs=svg(stage,Array.from({length:300},(_,i)=>`<g><rect width="30" height="21" ${i<250?`fill="#fff" stroke="${C.blue}" stroke-width="1.5"`:`stroke="#fff" stroke-width="2"`}/><path d="M1 2L15 12L29 2" stroke="${i<250?C.blue:'#fff'}" stroke-width="2"/></g>`).join('')), eg=[...envs.querySelectorAll('g')];
  const offer=el(stage,{left:X0+110,width:680,height:344,background:C.paper,color:C.ink});
  el(offer,{left:44,top:20,fontSize:76,fontWeight:700,letterSpacing:'-.035em'},'Free backtest'); el(offer,{left:46,top:112,fontSize:38,color:C.ink2},'Your old bills, checked');
  const hrs=el(offer,{left:44,top:172,fontFamily:'Mono',fontWeight:700,fontSize:64,color:C.blue,whiteSpace:'pre'},''); const bars=Array.from({length:48},(_,i)=>el(offer,{left:46+i*12.3,top:262,width:8,height:54,transformOrigin:'50% 100%'}));

  // ---------- P3 the kill gate: the road runs from Jan 17 round to Jan 18
  const MAIN='M832 -30V130Q832 220 742 220H151Q61 220 61 310V520', FORK='M742 220Q600 220 600 312Q600 400 690 400H960', DEAD='M832 -30V130Q832 220 742 220Q600 220 600 312Q600 400 690 400H980';
  const arrow=`<path d="M30 0L-22 -25L-10 0L-22 25Z" fill="#fff"/>`;
  const road=svg(D3,`<path id="fk" d="${FORK}" stroke="${ROAD}" stroke-width="104"/><path id="mr" d="${MAIN}" stroke="${ROAD}" stroke-width="104"/><path d="${MAIN}" stroke="#4E82D6" stroke-width="4" stroke-dasharray="22 20" id="ml"/><path id="dd" d="${DEAD}"/><g id="t1">${arrow}</g><g id="t2">${arrow}</g>
    <g id="bm"><g id="br"><rect x="-17" y="-196" width="34" height="196" fill="#fff"/>${[0,1,2].map(i=>`<path d="M-17 ${-16-i*64}L17 ${-34-i*64}V${-66-i*64}L-17 ${-48-i*64}Z" fill="${C.red}"/>`).join('')}</g><rect x="-34" y="-34" width="68" height="68" fill="#fff"/><rect x="-14" y="-14" width="28" height="28" fill="${C.blue}"/></g>
    ${[0,1,2].map(i=>`<rect x="${476+i*96}" y="22" width="80" height="104" stroke="${PAST}" stroke-width="4" stroke-dasharray="12 9"/>`).join('')}`,900,OP);
  const rq=s=>road.querySelector(s), fk=rq('#fk'),mr=rq('#mr'),ml=rq('#ml'),dd=rq('#dd'),t1=rq('#t1'),t2=rq('#t2'),bm=rq('#bm'),br=rq('#br'),slots=[...road.querySelectorAll('svg > rect')];
  const need=el(D3,{left:130,top:34,width:320,textAlign:'right',fontSize:38,lineHeight:1.15,fontWeight:650},'Files from<br>2 to 3 subs');
  const other=el(D3,{left:160,top:364,width:370,textAlign:'right',fontSize:44,lineHeight:1.15,fontWeight:650},'No files?<br>Try another idea');
  const files=[0,1,2].map(i=>el(stage,{left:X0+476+i*96,width:80,height:104,background:C.paper},`<svg width="80" height="104"><rect x="12" y="14" width="34" height="10" fill="${C.blue}"/><path d="M12 42H68M12 58H68M12 74H50" stroke="#B8C4D6" stroke-width="7"/></svg>`));

  // ---------- P4 the billing rush
  const billHTML=`<svg width="260" height="340" fill="none"><rect width="260" height="340" fill="#fff"/><rect x="1.5" y="1.5" width="257" height="337" stroke="#8FA6CC" stroke-width="3"/><rect x="26" y="28" width="104" height="24" fill="${C.blue}"/><path d="M26 92H234M26 128H234M26 164H234M26 200H170" stroke="${C.hair}" stroke-width="14"/><rect x="26" y="264" width="208" height="40" fill="${C.blueLt}"/><path class="tk" d="M62 176L112 228L206 104" stroke="${C.teal}" stroke-width="30"/></svg>`;
  const NB=9, STEP=.3, bills=Array.from({length:NB},(_,j)=>{ const e=el(j===NB-1?stage:D4,{width:260,height:340,zIndex:NB-j},billHTML); e.tk=e.querySelector('.tk'); return e; });
  const lb=el(D4,{left:0,top:418,width:236,textAlign:'center',fontSize:36,fontWeight:650},'Checked'), rb=el(D4,{right:0,top:418,width:236,textAlign:'center',fontSize:36,fontWeight:650,color:PAST},'To check');

  // ---------- P5 the pilot contract (grows out of the last bill)
  const deal=el(stage,{background:C.paper,color:C.ink,overflow:'hidden',transformOrigin:'0 0'}), dIn=el(deal,{left:0,top:0,width:900,height:440}), dOld=el(deal,{left:0,top:0},billHTML);
  el(dIn,{left:44,top:32,fontSize:44,fontWeight:650,color:C.blue},'Pilot agreement'); el(dIn,{left:44,top:96,width:812,height:4,background:C.ink});
  const pr=el(dIn,{left:42,top:120,fontFamily:'Mono',fontWeight:700,fontSize:90,letterSpacing:'-.05em',whiteSpace:'pre'},''), mo=el(dIn,{left:44,top:230,fontSize:48,fontWeight:550,color:C.ink2},'a month');
  const sig=svg(dIn,`<path d="M44 396H480" stroke="${C.mute}" stroke-width="4"/><path id="s" d="M64 384C96 300 130 300 116 352C106 392 86 384 110 356C136 326 150 334 146 360C144 388 176 360 190 338C186 372 200 384 222 350C236 330 250 334 244 358C242 386 282 356 300 330C296 366 316 380 344 352C372 326 400 346 450 334" stroke="${C.blue}" stroke-width="8" stroke-linecap="round"/>`,900,440).querySelector('#s');
  const stamp=el(dIn,{left:560,top:290,width:286,height:112,border:`7px solid ${C.teal}`,color:C.teal,fontSize:54,fontWeight:750,letterSpacing:'-.02em',textAlign:'center',lineHeight:'94px'},'Paid');

  // ---------- P6 the application, folded into a dart
  const appS=svg(stage,`<g id="g"><polygon id="p1" fill="#fff"/><polygon id="p2" fill="${PAST}"/></g>`), ag=appS.querySelector('#g'), p1=appS.querySelector('#p1'), p2=appS.querySelector('#p2');
  const appT=el(stage,{width:560,height:420,color:C.ink}); el(appT,{left:40,top:30,fontSize:58,fontWeight:700,letterSpacing:'-.03em'},'Application');
  const aBars=[440,480,390,480,260].map((w,i)=>el(appT,{left:40,top:134+i*50,width:w,height:20,background:i===4?C.blue:C.hair,transformOrigin:'0 50%'}));

  // ---------- end card
  const FX=90,FY=300, fm=K.form(stage,{x:FX,y:FY,w:900}), FH=fm.h, fk2=[...fm.root.children]; fm.root.style.color=C.ink;
  const endTick=svg(stage,`<g><path d="M0 110L96 210L290 -40" stroke="#fff" stroke-width="84"/><path d="M0 110L96 210L290 -40" stroke="${C.teal}" stroke-width="54"/></g>`), eT=endTick.querySelector('g');
  const mask=(top,h,size,w,html)=>{ const m=el(stage,{left:X0,top,width:900,height:h,overflow:'hidden'}); return el(m,{left:0,top:0,width:900,fontSize:size,fontWeight:w,lineHeight:1.06,letterSpacing:'-.035em',whiteSpace:'nowrap'},html); };
  const l1=mask(1130,124,112,720,'Check the bill'), l2=mask(1250,128,112,720,'before it’s sent.'), l3=mask(1420,80,60,550,'So the money arrives on time.'); l3.style.letterSpacing='-.02em';

  const show=(d,v)=>{ d.style.display=v?'':'none'; return v; };
  const along=(path,l,g)=>{ const L=path._L??(path._L=path.getTotalLength()); l=clamp(l,1,L-1); const a=path.getPointAtLength(l-1),b=path.getPointAtLength(l+1); g.setAttribute('transform',`translate(${b.x} ${b.y}) rotate(${Math.atan2(b.y-a.y,b.x-a.x)*57.2958})`); };
  const END=P[7];

  function frame(t){
    const L=resolve(t), ended=t>=END-.05;
    // --- calendar
    const col=seg(t,END-.05,.1,E.out), covered=t>=END+.86; show(cal,!covered);
    wd.forEach((e,i)=>put(e,{y:(1-seg(t,-.3+i*.03,.4))*-30,o:seg(t,-.3+i*.03,.2)*(1-col)}));
    const mf=(e,y,h,max,a)=>{ const fs=Math.min(max,h*.86); css(e,{top:y,height:h-G,fontSize:fs,lineHeight:(h-G)+'px'}); put(e,{x:(1-seg(t,a,.5,E.expo))*-60,o:seg(t,a,.2)*(1-col)}); };
    mf(jan,L.y[0],L.h[0],80,-.3); mf(feb,L.fy,L.f,54,.85);
    const wave=(t-at(0,1.95))/.9*56;            // light runs from Jan 1 to Feb 22 once the grid is laid
    const allW=seg(t,at(6,2.75),.5,E.io);
    for(const c of cells){ const i=c.d-1, a=-.3+i*.03, p=spring(t,a,.42), h=L.h[c.r]-G, last=c.d===53;
      let x=X0+c.c*CW, y=L.y[c.r], w=CW-G, hh=h;
      if(ended){ const q=seg(t,END-.05+(c.r*.018+Math.abs(c.c-3)*.012),.66,E.io); const n=c.r===0?3:c.r===8?1:7, k=c.r===0?c.c-4:c.r===8?0:c.c, tw=900/n, th=FH/9;
        x=lerp(x,FX+k*tw,q); y=lerp(y,FY+c.r*th,q); w=lerp(w,tw+1,q); hh=lerp(hh,th+1,q); }
      css(c.e,{left:x,top:y,width:w,height:hh}); put(c.e,{y:ended?0:(1-p)*-90,s:lerp(.5,1,p),o:clamp((t-a)/.1)});
      const fp=last?seg(t,at(6,2.6),.3,E.out):seg(t,c.ft,.26,E.out), pst=clamp((t-c.pt)/.3)*(1-allW), wv=clamp(1-Math.abs(wave-i)/5)*(t<P[1]?1:0);
      c.e.style.background=mix(BASE,'#FFFFFF',wv*.75);
      c.f.style.transform=`scaleY(${fp})`; c.f.style.background=last?mix(C.red,LIT,seg(t,END-.05,.25)):mix(LIT,PAST,pst);
      css(c.tx,{fontSize:46,lineHeight:hh+'px'}); c.tx.style.opacity=clamp((h-52)/28)*(1-seg(t,END-.05,.2)); c.tx.style.color=mix('#FFFFFF',last?'#FFFFFF':C.blue,Math.max(fp,wv*.9));
      const firstLast=c.d===1||last; c.e.style.boxShadow=firstLast&&!ended?`inset 0 0 0 ${(c.d===1?seg(t,at(0,1.95),.3)*(1-seg(t,c.ft,.3)):seg(t,at(0,2.75),.3))*6}px #fff`:'none'; c.f.style.zIndex=-1; }
    const dl=spring(t,at(6,2.75),.45), dlo=1-seg(t,END-.15,.2,E.in); css(deadline,{top:L.y[8],lineHeight:(L.h[8]-G)+'px'}); put(deadline,{x:(1-dl)*-70,o:clamp(dl*2)*dlo});
    // marks on the calendar
    const rg=seg(t,at(3,.12),.25)*(1-seg(t,P[4]-.35,.25,E.in)); show(gateRing,rg>0); if(rg>0){ const gw=(1-rg)*26; gateRing.setAttribute('x',X0+6*CW-4-gw);gateRing.setAttribute('y',L.y[2]-4-gw);gateRing.setAttribute('width',CW-G+8+gw*2);gateRing.setAttribute('height',Math.max(0,L.h[2]-G+8+gw*2)); gateRing.style.opacity=rg; }
    draw(circ,seg(t,at(6,.35),.4,E.io)); if(ended) circ.style.visibility='hidden'; circ.setAttribute('transform',`translate(${cx(6)} ${L.y[7]+(L.h[7]-G)/2}) scale(.8 .82)`);
    // drawers
    const dr=(d,r,a,b)=>{ const v=t>a&&t<b&&L.g[r]>1; show(d,v); if(v) css(d,{top:L.gy[r]-3,height:L.g[r]}); return v; };

    if(dr(D1,1,P[1]-.35,P[2]+.3)){ const p=spring(t,P[1]-.2,.5); put(win,{y:(1-p)*220});
      put(ws,{x:(1-seg(t,at(1,0),.4))*-340}); wBars.forEach((b,i)=>put(b,{sx:seg(t,at(1,.1)+i*.05,.35)}));
      const sc=seg(t,at(1,.4),1.1,E.io); css(scan,{top:lerp(10,300,sc)}); put(scan,{o:sc>0&&sc<1?1:0});
      wr.forEach((r,i)=>{ put(r,{x:(1-seg(t,at(1,.12)+i*.07,.45,E.expo))*560}); draw(r.tick,seg(t,at(1,.62)+i*.32,.2)); });
      put(wBtn,{y:(1-spring(t,at(1,1.55),.4))*130}); }

    const e0=at(2,.1), eOut=P[3]-.36, offA=at(2,2.75); 
    if(dr(D2,2,P[2]-.35,P[3]+.02)){ const n=clamp((t-e0-.35)/(250*.0078)); text(cnt,''+Math.round(250*E.out(n)*1)); const s=1-seg(t,eOut,.22,E.in);
      put(cnt,{y:(1-spring(t,P[2]-.1,.45))*120+(1-s)*140}); put(cnt2,{x:(1-seg(t,e0+2.25,.35,E.expo))*-90,y:(1-s)*140,o:seg(t,e0+2.25,.15)}); put(cntL,{x:(1-seg(t,at(2,.15),.45,E.expo))*360,y:(1-s)*140}); }
    if(show(envs,t>e0&&t<P[3]+.05)){ const dim=1-.72*seg(t,offA,.3), top=L.gy[2]-3+16, o3=seg(t,eOut,.25,E.in);
      for(let i=0;i<300;i++){ const a=i<250?e0+i*.0078:e0+2.1+(i-250)*.007, q=clamp((t-a)/.48), d=(i*5)%9, c=d<2?5+d:d-2, r=d<2?1:2, p=E.out(q), sx=cx(c), sy=L.y[r]+L.h[r]/2, tx=X0+(i%COLS)*36.25, ty=top+((i/COLS)|0)*28.4;
        const g=eg[i]; if(q<=0){ g.style.display='none'; continue; } g.style.display=''; const arc=Math.sin(Math.PI*p)*60*(K.hash(i)-.5);
        g.setAttribute('transform',`translate(${(lerp(sx,tx,p)+arc).toFixed(1)} ${(lerp(sy,ty,p*p)+o3*(300+((i/COLS)|0)*6)).toFixed(1)}) scale(${(1+1.1*Math.sin(Math.PI*p)).toFixed(3)})`); g.style.opacity=dim*(1-o3); } }
    if(show(offer,t>offA&&t<P[3]+.05)){ const p=spring(t,offA,.5), o=seg(t,eOut,.26,E.in); css(offer,{top:L.gy[2]+11}); put(offer,{s:lerp(.05,1,p),y:(1-p)*90-o*60,sy:lerp(.05,1,p)*(1-o),origin:'50% 50%'}); 
      const h=seg(t,offA+.35,1.45,E.io)*48; text(hrs,`${Math.round(h)} hours`); bars.forEach((b,i)=>{ b.style.background=i<h?C.blue:C.hair; }); }

    // --- the gate
    if(dr(D3,2,P[3]-.3,P[4]+.3)){ const rin=seg(t,P[3]-.25,.5,E.io); draw(mr,rin); ml.style.opacity=seg(t,P[3]+.1,.3);
      const shut=spring(t,at(3,.02),.36,.55), open=seg(t,gateOpen,.55,E.io); bm.setAttribute('transform',`translate(400 ${316+(1-spring(t,P[3]-.2,.4))*260})`); br.setAttribute('transform',`rotate(${-90*(1-shut)-90*open+(t>gateOpen+.5?5*Math.exp(-(t-gateOpen-.5)*9)*Math.sin((t-gateOpen-.5)*22):0)})`);
      slots.forEach((s,i)=>{ const p=seg(t,at(3,.4)+i*.08,.3); s.style.opacity=p; s.setAttribute('transform',`translate(0 ${(1-p)*-50})`); });
      put(need,{x:(1-seg(t,at(3,.4),.45,E.expo))*-460});
      draw(fk,seg(t,at(3,1.45),.55,E.io));
      const back=seg(t,at(3,3.3),.3); fk.style.opacity=1-.45*back; put(other,{x:(1-seg(t,at(3,1.75),.45,E.expo))*-560,o:1-.5*back});
      const LD=dd.getTotalLength(), LM=mr.getTotalLength();
      const s1=seg(t,at(3,.55),.75,E.io)*265+seg(t,at(3,1.7),1.15,E.io)*(LD-265); along(dd,s1,t1); t1.style.visibility=t<at(3,.55)?'hidden':'visible';
      const s2=seg(t,at(3,3.2),.75,E.io)*265+seg(t,gateOpen+.1,1.05,E.io)*(LM-265); along(mr,s2,t2); t2.style.visibility=t<at(3,3.2)?'hidden':'visible'; }
    files.forEach((f,i)=>{ const a=at(3,3.0)+i*.32, v=t>a&&t<P[4]+.25; if(!show(f,v)) return; const p=spring(t,a,.42), o=seg(t,P[4]-.3,.25,E.in); css(f,{top:L.gy[2]-3+22}); put(f,{x:(1-p)*(-120+i*10),y:(1-p)*-150-o*150,s:lerp(.3,1,p)*(1-.7*o),r:(1-p)*-14,o:1-o}); });

    // --- the billing rush
    const b4=dr(D4,4,P[4]-.35,P[5]+.3), gTop=L.gy[4]-3;
    if(b4){ put(lb,{y:(1-seg(t,at(4,.5),.35))*80}); put(rb,{y:(1-seg(t,at(4,.1),.35))*80}); }
    bills.forEach((e,j)=>{ const last=j===NB-1, v=last?t>P[4]-.15&&t<P[5]-.2:b4; if(!show(e,v)) return; const from=at(4,-.1)+j*.05, c0=at(4,.35)+j*STEP*clamp((P[5]-P[4])/3.72,.6,1.5);
      const inn=spring(t,from,.42), a=seg(t,c0,.24,E.io), b=last?0:seg(t,c0+.3,.24,E.io), jit=K.hash(j*3+1)-.5, jb=K.hash(j*5+2)-.5, S=.72;
      const day=j%6, sx=(day<5?cx(day+2):cx(0))-90-130, rx=640+jit*20-4, ry=36+jit*22, Mx=320, My=28, lx=0+jb*18, ly=36+jb*22;
      let x=lerp(lerp(sx,rx,inn),Mx,a), y=lerp(lerp(-330,ry,inn),My,a), s=lerp(lerp(.3,S,inn),1,a), r=lerp(jit*12,0,a); x=lerp(x,lx,b); y=lerp(y,ly,b); s=lerp(s,S,b); r=lerp(r,jb*12,b);
      e.style.zIndex=b>.5?20+j:a>.02?60:NB-j; draw(e.tk,seg(t,c0+.19,.13)); put(e,{x:x+(last?X0:0),y:y+(last?gTop:0),s,r,o:t<from?0:1,origin:'50% 50%'}); });

    // --- the pilot
    const d0=P[5]-.2; if(show(deal,t>=d0&&t<P[6]+.1)){ const p=seg(t,d0,.5,E.io), o=seg(t,P[6]-.27,.32,E.in), TY=L.gy[6]+14;
      let x=lerp(X0+320,X0,p), y=lerp(gTop+28,TY,p), w=lerp(260,900,p), h=lerp(340,OP-36,p); css(deal,{left:0,top:0,width:w,height:h});
      const fx=X0+4*CW, fy=L.y[6]; put(deal,{x:lerp(x,fx,o),y:lerp(y,fy,o),sx:lerp(1,(CW-G)/900,o),sy:lerp(1,.2,o)});
      dIn.style.opacity=seg(t,d0+.24,.2); put(dOld,{o:1-seg(t,d0+.04,.22,E.lin)}); text(pr,`$500 to ${K.money(500+1000*seg(t,at(5,.45),1.0,E.out))}`); put(mo,{x:(1-seg(t,at(5,.7),.4,E.expo))*-320});
      draw(sig,seg(t,at(5,1.75),.85,E.io)); const q=seg(t,at(5,3.0)-.14,.14,E.in); put(stamp,{s:lerp(1.9,1,q)*(1+.0*q),r:-5,o:q>0?1:0}); }

    // --- the application
    const a0=P[6]-.08, fold=seg(t,at(6,1.4),.3,E.io), fly=seg(t,at(6,1.6),.68,x=>x*x), av=t>a0&&fly<1; show(appS,av); show(appT,av&&fold<.5);
    if(av){ const p=spring(t,a0,.48), cxx=X0+450, cy=KEYS[6][1]?gyS6+OP/2:0, y=cy+(1-p)*420, W=280,H=210, q=fold;
      const pt=(a,b)=>`${lerp(a[0],b[0],q)},${lerp(a[1],b[1],q)}`; p1.setAttribute('points',[pt([-W,-H],[-190,-60]),pt([W,-H],[210,-90]),pt([W,H],[40,30]),pt([-W,H],[-60,10])].join(' '));
      p2.setAttribute('points',[pt([-W,H],[-60,10]),pt([W,-H],[210,-90]),pt([-W,H],[-50,110]) ].join(' ')); p2.style.opacity=clamp(q*3);
      ag.setAttribute('transform',`translate(${cxx-60*Math.sin(Math.PI*clamp(fly*3))*(fly<.34?1:0)+fly*900} ${y-fly*fly*330}) rotate(${-fly*14}) scale(${lerp(1,.9,fly)*lerp(.4,1,p)})`);
      css(appT,{left:cxx-280,top:y-210}); put(appT,{s:lerp(.4,1,p)*(1-fold*.3),o:1-clamp(fold*3)}); aBars.forEach((b,i)=>put(b,{sx:seg(t,at(6,.3)+i*.17,.32,E.io)})); }

    // --- end card
    const u=t-END, hit=1.6, push=1+.012*seg(t,END+hit,Math.max(1,dur-END-hit),E.out);
    if(show(fm.root,covered)){ const kick=u>hit?7*Math.exp(-(u-hit)*7)*Math.cos((u-hit)*13):0; put(fm.root,{s:push,y:kick,origin:'50% 50%'}); fk2.forEach((c,i)=>{ const q=seg(u,.74+i*.05,.45,E.out); c.style.clipPath=`inset(-5px ${(1-q)*100}% -5px 0)`; }); }
    if(show(endTick,u>hit-.16)){ const q=seg(u,hit-.16,.16,E.in), s=(lerp(2,1,q)+(u>hit?.05*Math.exp(-(u-hit)*8)*Math.sin((u-hit)*16):0))*push; eT.setAttribute('transform',`translate(800 925) scale(${s}) translate(-145 -85)`); eT.style.opacity=clamp(q*6); }
    [[l1,.62],[l2,.74],[l3,1.72]].forEach(([e,a],i)=>put(e,{y:(1-seg(u,a,i===2?.9:.6,E.out))*135,o:u>a?1:0}));
  }
  const gyS6=(()=>{ const s=KEYS[6][1]; let c=Y0+HEAD; for(let r=0;r<7;r++){ if(r===5) c+=s.f; c+=s.h[r]; } return c-3; })();

  const bt=j=>at(4,.35)+j*STEP*clamp((P[5]-P[4])/3.72,.6,1.5)+.2;
  return { frame, cues:[
    {t:.15,s:'hat',g:-18},{t:.6,s:'hat',g:-20,n:2},{t:1.05,s:'hat',g:-20,n:4},{t:at(0,1.95),s:'swish',g:-18},{t:at(0,2.8),s:'pluck',g:-15},
    {t:P[1]-.02,s:'whoosh',g:-14,at:'peak'},{t:at(1,.65),s:'tap',g:-15},{t:at(1,.97),s:'tap',g:-15,n:2},{t:at(1,1.29),s:'tap',g:-15,n:4},{t:at(1,1.65),s:'pluck',g:-14},
    {t:at(2,.35),s:'whoosh2',g:-15,at:'peak'},{t:at(2,1.3),s:'swish',g:-20},{t:at(2,2.35),s:'tap',g:-16},{t:at(2,2.85),s:'swish',g:-15},{t:at(2,4.45),s:'pluck',g:-15},
    {t:at(3,.12),s:'kick',g:-8},{t:at(3,1.3),s:'tap',g:-16,n:-3},{t:at(3,2.2),s:'swish',g:-17},{t:at(3,3.15),s:'pluck',g:-16},{t:at(3,3.47),s:'pluck',g:-16,n:2},{t:at(3,3.79),s:'pluck',g:-16,n:4},{t:gateOpen+.28,s:'whoosh',g:-14,at:'peak'},
    ...[0,2,4,6,8].map(j=>({t:bt(j),s:'tap',g:-15,n:j/2})),
    {t:P[5]+.05,s:'whoosh2',g:-15,at:'peak'},{t:at(5,1.35),s:'tap',g:-16},{t:at(5,1.85),s:'swish',g:-19},{t:at(5,3.0),s:'press',g:-8},
    {t:P[6],s:'swish',g:-16},{t:at(6,.5),s:'tap',g:-15},{t:at(6,2.15),s:'whoosh',g:-14,at:'peak'},{t:at(6,2.8),s:'press',g:-11},
    {t:END+1.6,s:'impact',g:-7} ] };
}
