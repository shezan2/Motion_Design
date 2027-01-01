import {THREE,C,X,Y,DIST,clamp,lerp,prog,out3,out5,in3,io3,spring,ring,bump,stage,friend,bubbleTea,straw,paper,dash,bars,printer,phone,tex,tiles,looRoll,disguise} from './kit.js';
const TL=await (await fetch('/src/timeline.json')).json();
await Promise.all(['800 40px Bric','400 40px Mono','700 40px Mono','600 40px Fig'].map(f=>document.fonts.load(f)));
const VO=Object.fromEntries(TL.vo.phrases.map(p=>[p.id,{a:p.at,b:p.at+(p.out-p.in)/p.tempo}]));
const {r,s,cam,wallMat}=stage();
const ui=document.getElementById('ui').getContext('2d');
const V=(x,y,z=0)=>new THREE.Vector3(X(x),Y(y),z);

// Cast
const jun=friend(C.mint,'J'),mei=friend(C.yellow,'M'),sam=friend(C.blue,'S','#fff'),ryan=friend(C.orange,'R');
s.add(jun,mei,sam,ryan);
const tea=bubbleTea(),str=straw();s.add(tea,str);

// Tickets
const ticket=(name,amt,who,wc,inkc)=>paper(930,580,(x,w,h)=>{
  x.fillStyle=C.ink;x.font='600 72px Fig';x.fillText(name,70,132);x.font='800 270px Bric';x.fillText(amt,56,392)});
const tk=[ticket('Airbnb, 4 nights','$480'),ticket('Rooftop lunch','$96'),paper(930,580,(x,w,h)=>{
  x.fillStyle=C.ink;x.font='700 78px Mono';x.fillText('THE BILL',60,128);dash(x,166,w,60);x.font='800 300px Bric';x.fillText('$832',50,430);x.font='400 46px Mono';x.fillText('Bangkok, 5 days, 8 expenses',62,516)})];
tk.forEach(m=>s.add(m));
const stampTex=(txt)=>{const c=document.createElement('canvas');c.width=640;c.height=230;const x=c.getContext('2d');
  x.strokeStyle=x.fillStyle=C.blue;x.lineWidth=14;x.beginPath();x.roundRect(12,12,616,206,26);x.fill();x.fillStyle='#fff';x.font='800 118px Bric';x.textAlign='center';x.textBaseline='middle';x.fillText(txt,320,122);
  const t=new THREE.CanvasTexture(c);t.colorSpace=THREE.SRGBColorSpace;const m=new THREE.Mesh(new THREE.PlaneGeometry(5.2,1.87),new THREE.MeshBasicMaterial({map:t,transparent:true,depthTest:false}));m.renderOrder=6;s.add(m);return m};
const small=paper(560,350,(x,w,h)=>{x.fillStyle=C.ink;x.font='700 52px Mono';x.fillText('THE BILL',42,86);dash(x,112,w,42);x.font='800 170px Bric';x.fillText('$96',36,278)});s.add(small);
const mask=disguise();s.add(mask);
const wall2=tiles(),roll=looRoll();s.add(wall2,roll);
const st=[stampTex('MEI PAID'),stampTex('SAM PAID')];
// where Jun was
const ghost=(()=>{const c=document.createElement('canvas');c.width=c.height=300;const x=c.getContext('2d');x.strokeStyle='#fff';x.lineWidth=9;x.setLineDash([26,20]);x.lineCap='round';x.beginPath();x.arc(150,150,138,0,7);x.fillStyle='rgba(255,255,255,.34)';x.fill();x.stroke();
  const t=new THREE.CanvasTexture(c);const m=new THREE.Mesh(new THREE.PlaneGeometry(2.6,2.6),new THREE.MeshBasicMaterial({map:t,transparent:true}));s.add(m);return m})();

// The bill as friends see it in their browser
const scr=tex(1080,2336,(x,w,h)=>{x.fillStyle='#fff';x.fillRect(0,0,w,h);x.fillStyle=C.grey;x.beginPath();x.roundRect(150,70,780,110,55);x.fill();x.fillStyle=C.ink;x.font='600 52px Fig';x.textAlign='center';x.fillText('RipTab',540,143);x.textAlign='left';
  x.font='600 58px Fig';x.fillStyle='#5b616c';x.fillText('Bangkok, 5 days, 4 people',70,300);x.fillStyle=C.ink;x.font='800 270px Bric';x.fillText('$832',56,530);x.font='800 84px Bric';x.fillText('To clear it',70,710)});
const ph=phone(scr);s.add(ph);
const row=(l,c,ic,txt,amt,hot)=>{const t=tex(1000,hot?250:190,(x,w,h)=>{if(hot){x.fillStyle=C.yellow;x.beginPath();x.roundRect(0,0,w,h,46);x.fill()}x.fillStyle=c;x.beginPath();x.arc(100,h/2,66,0,7);x.fill();x.fillStyle=ic;x.font='800 76px Bric';x.textAlign='center';x.textBaseline='middle';x.fillText(l,100,h/2+6);x.fillStyle=C.ink;x.textAlign='left';x.font=`800 ${hot?80:76}px Bric`;x.fillText(txt,196,h/2+5);x.textAlign='right';x.font=`800 ${hot?104:84}px Bric`;x.fillText(amt,w-34,h/2+5)});
  const m=new THREE.Mesh(new THREE.PlaneGeometry(1000/152,(hot?250:190)/152),new THREE.MeshBasicMaterial({map:t,transparent:true,depthWrite:false}));m.renderOrder=5;ph.add(m);return m};
const rows=[row('S',C.blue,'#fff','Sam pays Mei','$78'),row('R',C.orange,C.ink,'Ryan pays Mei','$75'),row('J',C.mint,C.ink,'Jun pays Mei','$135',true)];
// Printer and the roast
const pr=printer(980);s.add(pr);
const roast=(x,w)=>{
  x.fillStyle=C.ink;x.font='700 50px Mono';x.textAlign='center';x.fillText('THE RECEIPTS',w/2,86);x.textAlign='left';dash(x,122,w,56);
  x.font='700 250px Mono';x.fillText('JUN',46,338);
  x.font='400 92px Mono';x.fillText('paid $58,',56,478);
  x.fillStyle=C.yellow;x.fillRect(478,530,262,104);x.fillStyle=C.ink;x.font='400 92px Mono';x.fillText('enjoyed',56,612);x.font='700 92px Mono';x.fillText('$193',494,612)};
const RH=800,rec=paper(800,RH,roast,{bot:false}),torn=paper(800,690,roast);s.add(rec,torn);
// Sent-message bubble behind the torn receipt: the app shares it as a picture
const bubble=(()=>{const c=document.createElement('canvas');c.width=620;c.height=560;const x=c.getContext('2d');x.fillStyle=C.blue;x.beginPath();x.roundRect(20,20,560,480,62);x.fill();x.beginPath();x.moveTo(470,470);x.quadraticCurveTo(560,540,604,536);x.quadraticCurveTo(566,505,580,410);x.fill();
  const t=new THREE.CanvasTexture(c);t.colorSpace=THREE.SRGBColorSpace;const m=new THREE.Mesh(new THREE.PlaneGeometry(6.2,5.6),new THREE.MeshBasicMaterial({map:t,transparent:true}));s.add(m);return m})();
const clip=new THREE.Plane(new THREE.Vector3(0,1,0),0);rec.material.clippingPlanes=[clip];rec.material.clipShadows=true;
// End lockup
const icon=new Image();icon.src='/assets/icon.webp';await icon.decode();

// ---------- helpers ----------
const hide=()=>{[jun,mei,sam,ryan,tea,str,ph,pr,rec,torn,small,wall2,roll,mask,ghost,bubble,...tk,...st].forEach(o=>o.visible=false)};
const blink=(t,base,...at)=>at.reduce((l,a)=>Math.max(l,bump(t,a,.14)),base);
function words(lines,t,at,{size=112,y=400,lh=1.0,color=C.ink,hl={},gap=.05,x=540,instant=false}={}){
  ui.font=`800 ${size}px Bric`;ui.textBaseline='alphabetic';let n=0;
  lines.forEach((ln,i)=>{
    const ws=ln.split(' '),sp=size*.235,wd=ws.map(w=>ui.measureText(w).width),tot=wd.reduce((a,b)=>a+b,0)+sp*(ws.length-1);let cx=x-tot/2;
    ws.forEach((w,j)=>{const a=at+n*gap;n++;const k=instant?1:spring(t,a,3,9),yy=y+i*size*lh;
      if(k>0){ui.save();ui.translate(cx+wd[j]/2,yy-size*.35);const sc=instant?1+ring(t,a,4,8)*.0:lerp(.4,1,k);ui.scale(sc,sc);ui.globalAlpha=instant?1:clamp((t-a)*22);
        const h=hl[w];if(h){ui.fillStyle=h[0];const p=size*.13;ui.beginPath();ui.roundRect(-wd[j]/2-p,-size*.52,wd[j]+2*p,size*1.06,size*.2);ui.fill();ui.fillStyle=h[1]}else ui.fillStyle=color;
        ui.textAlign='center';ui.fillText(w,0,size*.35);ui.restore()}
      cx+=wd[j]+sp})});
  ui.globalAlpha=1;
}
function chip(t,at,y,col,inkc,l,txt,amt,big){ // owed line popping out of the phone
  const k=spring(t,at,2.6,9);if(k<=0)return;const w=big?900:800,h=big?168:136,sc=lerp(.5,1,k);
  ui.save();ui.translate(540,y);ui.scale(sc,sc);ui.globalAlpha=clamp((t-at)*20);ui.rotate(big?-.025:0);
  ui.shadowColor='rgba(10,20,40,.28)';ui.shadowBlur=40;ui.shadowOffsetY=16;ui.fillStyle=big?C.yellow:'#fff';ui.beginPath();ui.roundRect(-w/2,-h/2,w,h,34);ui.fill();ui.shadowColor='transparent';
  const R=h*.33;ui.fillStyle=col;ui.beginPath();ui.arc(-w/2+h*.5,0,R,0,7);ui.fill();ui.fillStyle=inkc;ui.textAlign='center';ui.textBaseline='middle';ui.font=`800 ${R*1.05}px Bric`;ui.fillText(l,-w/2+h*.5,R*.08);
  ui.fillStyle=C.ink;ui.textAlign='left';ui.font=`800 ${big?66:52}px Bric`;ui.fillText(txt,-w/2+h*.98,4);ui.textAlign='right';ui.font=`800 ${big?88:64}px Bric`;ui.fillText(amt,w/2-38,4);ui.restore();
}
// Jun with his drink. mouth offset follows scale.
function junSip(t,o,cup,flow){
  jun.userData.pose({mw:.17,mh:.13,mc:0,...o});
  tea.visible=str.visible=true;const S=o.s/330;tea.scale.setScalar(1.28*S);tea.position.copy(V(cup.x,cup.y,cup.z??3.4));tea.rotation.set(.1,0,cup.r??-.1);
  const mth=new THREE.Vector3(0,-.13,.25).multiplyScalar(o.s/100).applyEuler(jun.rotation).add(jun.position);
  const foot=new THREE.Vector3(-.15,.1,0).multiplyScalar(1.28*S).add(tea.position);
  str.userData.set(foot,mth,flow);str.scale.setScalar(1);
}

// ---------- scenes ----------
function S1(t){ // the hook: bill lands, Jun clocks it, Jun pushes it away
  wallMat.color.set(C.yellow);
  const land=.34,see=out3(prog(t,.46,.1)),cam1=out3(prog(t,.98,.12)),push=io3(prog(t,1.42,.42)),hit=ring(t,land+.04,5,7);
  const gx=lerp(lerp(.9,-.85,see),0,cam1),gy=lerp(lerp(-.3,-.75,see),.02,cam1);
  junSip(t,{x:545,y:985+hit*-26,z:0,s:lerp(300,316,out3(prog(t,0,2))),r:-.04+hit*.05+bump(t,1.42,.42)*.09,sq:hit*.12+Math.sin(t*9)*.01,gx:lerp(gx,-.6,bump(t,1.42,.5)),gy,lid:blink(t,lerp(lerp(.45,.02,see),.4,cam1),1.2),brow:lerp(lerp(0,.75,see),.25,cam1),browA:lerp(0,-.2,see)},
    {x:835,y:1290},t*1.15+.05);
  const k=prog(t,land-.2,.22);small.visible=k>0&&push<1;small.position.set(X(lerp(-420,300,out3(k))-push*760),Y(1345),2.4);small.rotation.set(-.12,0,lerp(-.5,-.09,out3(k))+hit*.06-push*.2);small.userData.curl(.3);
  words(['This is Jun.'],t,0,{y:380,size:150,instant:true});words(['He forgot his wallet.'],t,0,{y:508,size:96,instant:true});
  const g=spring(t,VO.again.a,3,9);if(g>0){ui.save();ui.translate(800,615);ui.rotate(.07);const c=lerp(1.9,1,clamp(g));ui.scale(c,c);ui.globalAlpha=clamp((t-VO.again.a)*16);ui.font='800 100px Bric';ui.textAlign='center';ui.textBaseline='middle';ui.fillStyle=C.blue;ui.beginPath();ui.roundRect(-185,-68,370,136,30);ui.fill();ui.fillStyle='#fff';ui.fillText('Again.',0,6);ui.restore()}
}
const rowX=[130,338,546],RY=1205,JX=850,JY=1165,JS=168;
function S2(t){ // three bills, three escapes
  wallMat.color.set(C.blue);
  const at=[VO.airbnb.a-.02,VO.lunch.a-.02,VO.bill.a-.02],stampAt=[VO.mei.a+.06,VO.sam.a+.06],gone=at[2]+.2;
  tk.forEach((m,i)=>{const k=prog(t,at[i]-.1,.16);m.visible=k>0&&(i==2||t<at[i+1]+.05);if(!m.visible)return;const z=lerp(16,.4+i*.25,in3(k)),w=ring(t,at[i]+.06,5,8);
    m.position.set(X(540+[-8,10,0][i]),Y(570+w*16),z);m.rotation.set(-w*.1,0,[-.045,.04,-.02][i]+w*.03);m.userData.curl(.35)});
  st.forEach((m,i)=>{const k=prog(t,stampAt[i]-.07,.09);m.visible=k>0&&t<at[i+1]-.1;m.position.set(X([700,690][i]),Y(765),.95+lerp(3,0,k)+i*.25);m.rotation.z=[.13,-.11][i]});
  const hit=at.reduce((h,a)=>h+ring(t,a+.06,7,9),0),stare=out3(prog(t,at[2]+.42,.15));
  [[mei,stampAt[0]],[sam,stampAt[1]],[ryan,-9]].forEach(([g,a],i)=>{const up=t>a-.2&&t<a+.5,side=!up&&(t>at[0]+.42);
    g.userData.pose({x:rowX[i],y:RY-hit*14*(1+i*.15)-bump(t,a-.16,.3)*120,z:1,s:104,sq:hit*.08,lid:blink(t,lerp(.2,.34,stare),3.1+i*.3),gx:up?0:side?.95:lerp(.3,-.2,i/2),gy:up?.8:side?-.05:.7,mw:up?.5:.34,mh:up?.12:0,mc:up?.25:lerp(.02,-.16,stare),brow:lerp(.1,-.05,stare),browA:lerp(0,.28,stare)})});
  // dodge 1: duck behind the boba. dodge 2: disguise. dodge 3: gone.
  const hideK=spring(t,at[0]+.12,3,9)*(1-out3(prog(t,at[1]-.02,.16))),dis=spring(t,at[1]+.16,3.2,8),away=in3(prog(t,gone,.18)),seen=t>at[2]+.02;
  const pa=VO.bathroom.a+.55,peek=out3(prog(t,pa,.14))*(1-in3(prog(t,pa+.42,.13)));
  const jy=JY-hit*18+hideK*34,sneak=Math.sin(t*13)*hideK*5;
  if(t<gone+.2)jun.userData.pose({x:JX+sneak+away*520,y:jy,z:1,s:JS,r:-away*.6-.04*dis*(seen?0:1)+ring(t,at[2]+.05,8,7)*.1,sq:hit*.08-away*.3,
      gx:seen?-.1:hideK>.3?Math.sign(Math.sin(t*9))*.8:dis>.3?-.85:.8,gy:seen?.1:dis>.3?.75:0,lid:seen?0:hideK>.3?.05:dis>.3?.3:.42,brow:seen?.8:hideK>.3?.35:dis>.3?.4:0,browA:seen?-.3:0,mw:seen?.36:.16,mh:seen?.34:.12,mc:0});
  else if(peek>0)jun.userData.pose({x:1190-peek*135,y:800,s:190,z:2.4,r:.22,gx:-.85,gy:-.35,lid:blink(t,.12,pa+.2),brow:.4,browA:-.3,mw:.22,mh:0,mc:-.08});
  ghost.visible=t>gone+.1;ghost.position.copy(V(JX,JY,.6));ghost.rotation.z=-t*.5;ghost.scale.setScalar(1.36*spring(t,gone+.1,3,8));
  if(dis>0){const fall=out3(prog(t,gone+.1,.3));mask.visible=true;mask.scale.setScalar(JS/100*lerp(.2,1,dis));mask.position.copy(V(JX,jy-(1-dis)*160,1+(1-dis)*2));mask.rotation.set(0,0,ring(t,at[1]+.2,5,7)*.16-.04+ring(t,gone+.05,3,3)*.3+fall*.1)}
  tea.visible=true;const wob=ring(t,gone+.02,3,2.6)*.3,cs=lerp(.62,1.05,hideK);tea.scale.setScalar(cs);
  tea.position.copy(V(lerp(JX+118,JX+sneak,hideK),lerp(JY+128,JY+150,hideK),3));tea.rotation.set(.1,0,wob+sneak*.006);
  if(t<at[0]+.1){str.visible=true;str.userData.set(new THREE.Vector3(-.05,.3,0).multiplyScalar(cs).add(tea.position),V(JX+6,JY+22,1.6),0)}
  const ca=VO.bathroom.a,cb=ca+.5;if(t>ca-.03){const full=t>cb,k=spring(t,ca-.03,3,9),sc=lerp(.5,1,k)*(1+ring(t,cb,4,9)*.08);ui.save();ui.translate(540,950);ui.rotate(-.025);ui.scale(sc,sc);ui.globalAlpha=clamp((t-ca+.03)*20);ui.font='800 78px Bric';ui.textAlign='center';const tx=full?'Jun’s in the bathroom.':'Jun’s in the…',w=ui.measureText(tx).width+68;
    ui.fillStyle=C.yellow;ui.beginPath();ui.roundRect(-w/2,-60,w,120,30);ui.fill();ui.fillStyle=C.ink;ui.textBaseline='middle';ui.fillText(tx,0,5);ui.restore()}
}
const tag=(t,a)=>words(['RipTab'],t,a,{y:318,size:116,hl:{RipTab:[C.blue,'#fff']}});
function S3(t){ // caught in the bathroom by his own phone
  const a=VO.maths.a;wall2.visible=true;wallMat.color.set(C.grey);
  const k=spring(t,a-.3,2.4,8),ra=[a+.42,a+.68,a+1.0],hot=ra[2];
  const bz=(at)=>t>at&&t<at+.34?Math.sin((t-at)*170)*(1-(t-at)/.34):0,buzz=bz(a+.02)+bz(hot)*1.6;
  const shock=out3(prog(t,hot+.06,.1));
  jun.userData.pose({x:775+ring(t,hot+.05,8,6)*14,y:lerp(1200,790,k)-ring(t,hot+.04,4,6)*36,z:-.5,s:268,r:.06-shock*.1,gx:lerp(-.55,lerp(-.62,0,out3(prog(t,hot+.34,.1))),shock),gy:lerp(-.75,lerp(-.8,0,out3(prog(t,hot+.34,.1))),shock),lid:blink(t,lerp(.34,0,shock),a+.36),brow:lerp(.05,.8,shock),browA:lerp(.05,-.5,shock),mw:lerp(.34,.4,shock),mh:lerp(0,.36,shock),mc:lerp(-.03,-.08,shock)});
  ph.visible=true;ph.scale.setScalar(.86);ph.position.set(X(405+buzz*9),Y(lerp(2700,1400,k)),2.1);ph.rotation.set(-.04,.1,lerp(.5,.055,k)+buzz*.012);
  rows.forEach((m,i)=>{const r=spring(t,ra[i],2.8,8);m.visible=r>0;m.position.set(i==2?.12:0,[2.05,.82,-.72][i],i==2?.5:.14);m.scale.setScalar(lerp(.4,i==2?1.1:1,r));m.rotation.z=i==2?-.03:0});
  roll.visible=true;roll.position.copy(V(925,1200,-.9));roll.scale.setScalar(.78);roll.rotation.z=ring(t,hot,3,3)*.05;
  tag(t,a-.02);words(['does the maths.'],t,a+.12,{y:438,size:116,gap:.1});
}
function S4(t){
  wallMat.color.set(C.yellow);
  const a=VO.prints.a,k=spring(t,a-.26,2.4,9),slot=1150,r0=VO.send.a-.42;
  const py=lerp(2300,slot,k);
  const steps=[[a+.1,.26,175],[a+.62,.3,390],[VO.paid.a-.24,.2,510],[VO.enjoyed.a-.05,.28,668]]; // each line lands with its word
  let hgt=0;steps.forEach(([at,d,h])=>{hgt=lerp(hgt,h,prog(t,at,d))});
  const moving=steps.some(([at,d])=>t>at&&t<at+d),jit=moving?Math.sin(t*190)*3:0;
  pr.visible=true;pr.position.set(X(540+jit),Y(py),0);pr.userData.led.material.color.set(moving&&Math.floor(t*14)%2?'#fff':C.mint);
  rec.visible=hgt>0&&t<r0;rec.position.set(X(540+jit*.5),Y(py-hgt+RH/2+10),.12);rec.userData.curl(-.25,t*2);clip.constant=-(Y(py)-.12);
  const topY=py-hgt,peak=VO.enjoyed.a+.95,l1=t>VO.paid.a+.6?1:0,rk=out3(prog(t,r0,.42)),sl=out3(prog(t,peak+.45,.15));
  // friends ride the paper, then all turn to Jun
  const turn=out3(prog(t,peak+.12,.12));
  [[mei,300,0],[sam,540,1],[ryan,780,2]].forEach(([g,x,i])=>{const drop=spring(t,a-.2+i*.05,2.6,9);
    g.userData.pose({x:x+jit,y:lerp(300,topY-104,drop)-rk*(900+i*260),z:.3,s:104,r:(i-1)*-.04,sq:moving?Math.sin(t*60)*.02+.05:0,gx:lerp((1-i)*.3,(800-x)/620,turn),gy:-.85,lid:blink(t,lerp(l1?.05:.2,.34,turn),9.9+i*.1),brow:lerp(l1?.45:.1,-.02,turn),browA:lerp(0,.26,turn),mw:l1?.3:.34,mh:l1?lerp(.24,0,turn):0,mc:lerp(0,-.14,turn)})});
  // Jun, rumbled. He keeps slurping.
  const jp=spring(t,VO.paid.a+.4,2.6,8),cau=t>peak;
  if(jp>0)junSip(t,{x:lerp(1400,745,jp),y:1300,z:3.1,s:172,r:lerp(-.4,.03,jp)+ring(t,peak,7,5)*.12,gx:cau?lerp(0,.02,sl):-.8,gy:cau?.02:.35,lid:blink(t,cau?lerp(0,.4,sl):.1,11.95),brow:cau?lerp(.75,.3,sl):.2,browA:cau?-.3:-.2},{x:lerp(1560,900,jp),y:1425,z:5},sl>0?(t-peak)*1.2:0);
  if(t>=r0){const p=prog(t,r0,.34),e=in3(p);torn.visible=true;torn.position.set(X(540-90*e),Y(py-hgt+345-e*260),.3+e*24);torn.rotation.set(-.5*Math.sin(p*3.1),0,-.16*out3(p));torn.scale.setScalar(1);torn.userData.curl(-.4*(1-p))}
  const o=1-out3(prog(t,VO.paid.a-.3,.18));if(o>0){ui.save();ui.translate(0,-(1-o)*420);tag(t,0);words(['prints the receipt.'],t,a-.02,{y:438,size:108,gap:.1});ui.restore()}
}
function S5(t){ // the torn receipt is the thing to send
  wallMat.color.set(C.yellow);
  const a=VO.send.a-.08,lp=io3(prog(t,TL.duration-.34,.34)),k=spring(t,a,2.4,8);
  const fl=out3(prog(t,a,.26));torn.visible=true;const bb=spring(t,a+.34,3,9);bubble.visible=bb>0;bubble.scale.setScalar(Math.max(.01,bb)*.94);bubble.position.copy(V(345-lp*900,792,.03));
  torn.scale.setScalar(.565);torn.position.set(X(lerp(450,340,fl)-lp*900),Y(lerp(700,778,fl)),lerp(23,lerp(.35,.1,clamp(bb)),fl));torn.rotation.set(0,0,lerp(-.16,-.025,fl)+ring(t,a+.26,4,6)*.05-lp*.4);torn.userData.curl(.25);
  const ss=lerp(165,300,lp),seen=t>a+1.12,look=out3(prog(t,a+1.16,.12))*(1-lp);
  junSip(t,{x:lerp(752,545,lp),y:lerp(lerp(1900,780,k),985,lp),z:lerp(.9,0,lp),s:ss,r:-.04,sq:ring(t,a+.3,4,7)*.1,gx:lerp(lerp(-.9,.9,look),.9,lp),gy:lerp(lerp(0,-.3,look),-.3,lp),lid:blink(t,lerp(lerp(.08,.45,look),.45,lp),14.14),brow:lerp(lerp(.5,.25,look),0,lp),browA:lerp(lerp(-.35,-.15,look),0,lp)},
    {x:lerp(905,835,lp),y:lerp(lerp(2050,930,k),1290,lp),z:lerp(2.4,3.4,lp)},t*1.15+.05);
  words(['Send this to','your Jun.'],t,a+.1,{y:322,size:128,gap:.09,hl:{'Jun.':[C.blue,'#fff']}});
  const dl=clamp((t-a-.62)*8)*(1-clamp(lp*4));if(dl>0){ui.save();ui.globalAlpha=dl*.75;ui.fillStyle=C.ink;const sp=1+ring(t,a+1.12,4,8)*.25*(seen?1:0);ui.translate(590,1078);ui.scale(sp,sp);ui.font='600 46px Fig';ui.textAlign='right';ui.textBaseline='alphabetic';ui.fillText(seen?'Seen':'Delivered',0,0);ui.restore()}
  const b=spring(t,a+.5,2.4,9);if(b>0&&lp<1){ui.save();ui.translate(540,1194+lp*900);ui.scale(lerp(.6,1,b),lerp(.6,1,b));ui.globalAlpha=clamp((t-a-.5)*18);
    ui.drawImage(icon,-252,-66,132,134);ui.fillStyle=C.ink;ui.textAlign='left';ui.textBaseline='alphabetic';ui.font='800 114px Bric';ui.fillText('RipTab',-102,28);ui.textAlign='center';ui.font='800 66px Bric';ui.fillText('Free. No sign-up.',0,142);ui.font='600 46px Fig';ui.fillText('Coming soon to iPhone',0,208);ui.restore()}
}
window.renderAt=(t)=>{
  ui.clearRect(0,0,1080,1920);hide();cam.position.set(0,0,DIST);cam.rotation.set(0,0,0);
  const c2=VO.airbnb.a-.1,c3=VO.maths.a-.1,c4=VO.prints.a-.04,c5=VO.send.a-.08;
  if(t<c2)S1(t);else if(t<c3)S2(t);else if(t<c4)S3(t);else if(t<c5)S4(t);else S5(t);
  // impacts shake the camera
  let sh=0;[.38,VO.airbnb.a+.04,VO.lunch.a+.04,VO.bill.a+.04].forEach((a,i)=>sh+=ring(t,a,9,11)*(i==3?.3:i==0?.1:.17));sh+=ring(t,VO.mei.a+.06,10,14)*.1+ring(t,VO.sam.a+.06,10,14)*.1+ring(t,VO.send.a+.06,8,10)*.15;
  cam.position.y+=sh;cam.position.x+=sh*.4;cam.rotation.z=sh*.02;
  const inS4=t>=c4&&t<c5;if(inS4){const z=io3(prog(t,VO.enjoyed.a,.9))*.08;cam.position.z=DIST*(1-z);cam.position.y+=z*3}
  r.render(s,cam);
};
window.DUR=TL.duration;window.renderAt(0);window.ready=true;
