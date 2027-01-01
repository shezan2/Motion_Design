import * as THREE from 'three';
import {RoundedBoxGeometry} from 'three/addons/geometries/RoundedBoxGeometry.js';
import {RoomEnvironment} from 'three/addons/environments/RoomEnvironment.js';

export const C={ink:'#15181E',yellow:'#FFD84A',blue:'#2B3FF2',orange:'#FF8A3D',mint:'#8FD9C4',grey:'#EEF1F3',white:'#FFFFFF'};
export const clamp=(x,a=0,b=1)=>Math.min(b,Math.max(a,x));
export const lerp=(a,b,k)=>a+(b-a)*k;
export const prog=(t,a,d)=>clamp((t-a)/d);
export const out3=k=>1-Math.pow(1-k,3);
export const out5=k=>1-Math.pow(1-k,5);
export const in3=k=>k*k*k;
export const io3=k=>k<.5?4*k*k*k:1-Math.pow(-2*k+2,3)/2;
// damped spring from 0 to 1, starting at a
export const spring=(t,a,f=3.2,z=5.5)=>t<a?0:1-Math.exp(-z*(t-a))*Math.cos(2*Math.PI*f*(t-a)*.5);
// decaying wobble, 0 outside
export const ring=(t,a,f=6,z=7)=>t<a?0:Math.exp(-z*(t-a))*Math.sin(2*Math.PI*f*(t-a));
export const bump=(t,a,d)=>{const k=(t-a)/d;return k<=0||k>=1?0:Math.sin(Math.PI*k)};

// Pixel space (1080x1920, origin top left) to world. 100 px = 1 unit at z=0.
export const X=x=>(x-540)/100, Y=y=>(960-y)/100;
export const FOV=26, DIST=9.6/Math.tan(THREE.MathUtils.degToRad(FOV/2));

export function stage(){
  const r=new THREE.WebGLRenderer({canvas:document.getElementById('gl'),antialias:true,preserveDrawingBuffer:true});
  r.setPixelRatio(1);r.setSize(1080,1920,false);
  r.shadowMap.enabled=true;r.shadowMap.type=THREE.PCFSoftShadowMap;
  r.toneMapping=THREE.NoToneMapping;
  r.localClippingEnabled=true;
  const s=new THREE.Scene();
  const pm=new THREE.PMREMGenerator(r);
  s.environment=pm.fromScene(new RoomEnvironment(),.04).texture;s.environmentIntensity=.34;
  const cam=new THREE.PerspectiveCamera(FOV,1080/1920,1,120);cam.position.set(0,0,DIST);
  const sun=new THREE.DirectionalLight('#fff6ea',1.75);sun.position.set(-5,11,24);sun.castShadow=true;
  sun.shadow.mapSize.set(2048,2048);Object.assign(sun.shadow.camera,{left:-11,right:11,top:14,bottom:-14,near:1,far:60});
  sun.shadow.radius=7;sun.shadow.bias=-.0006;sun.shadow.normalBias=.03;
  s.add(sun,new THREE.HemisphereLight('#ffffff','#c9c4d6',.95));
  const wallMat=new THREE.MeshBasicMaterial({color:C.yellow});
  const wall=new THREE.Mesh(new THREE.PlaneGeometry(60,60),wallMat);wall.position.z=-1.95;s.add(wall);
  const catcher=new THREE.Mesh(new THREE.PlaneGeometry(60,60),new THREE.ShadowMaterial({opacity:.17}));
  catcher.position.z=-1.9;catcher.receiveShadow=true;s.add(catcher);
  return {r,s,cam,sun,wallMat,wall};
}

export function tex(w,h,draw){
  const c=document.createElement('canvas');c.width=w;c.height=h;draw(c.getContext('2d'),w,h);
  const t=new THREE.CanvasTexture(c);t.colorSpace=THREE.SRGBColorSpace;t.anisotropy=8;return t;
}
const phys=(color,o={})=>new THREE.MeshPhysicalMaterial({color,roughness:.38,clearcoat:.35,clearcoatRoughness:.3,...o});

function coin(R,D,b){ // rounded-edge disc facing +z
  const p=[new THREE.Vector2(0,-D/2)];
  for(let i=0;i<=8;i++){const a=-Math.PI/2+i/8*Math.PI/2;p.push(new THREE.Vector2(R-b+Math.cos(a)*b,-D/2+b+Math.sin(a)*b))}
  for(let i=0;i<=8;i++){const a=i/8*Math.PI/2;p.push(new THREE.Vector2(R-b+Math.cos(a)*b,D/2-b+Math.sin(a)*b))}
  p.push(new THREE.Vector2(0,D/2));
  const g=new THREE.LatheGeometry(p,72);g.rotateX(Math.PI/2);return g;
}

/* A friend: the brand's letter disc, given eyes, brows and a mouth. Unit radius; scale with pose.s. */
export function friend(color,letter,ink=C.ink){
  const g=new THREE.Group(),body=new THREE.Group();g.add(body);
  const mat=phys(color);
  const disc=new THREE.Mesh(coin(1,.42,.13),mat);disc.castShadow=disc.receiveShadow=true;body.add(disc);
  const ringM=new THREE.Mesh(new THREE.CylinderGeometry(1.075,1.075,.12,72),new THREE.MeshBasicMaterial({color:'#fff'}));ringM.rotation.x=Math.PI/2;ringM.position.z=-.17;body.add(ringM);g.userData.ring=ringM;
  const lt=tex(256,256,(x)=>{x.fillStyle=ink;x.font='800 210px Bric';x.textAlign='center';x.textBaseline='middle';x.fillText(letter,128,140)});
  const l=new THREE.Mesh(new THREE.PlaneGeometry(.66,.66),new THREE.MeshBasicMaterial({map:lt,transparent:true}));
  l.position.set(0,-.56,.222);body.add(l);
  const eyes=[-1,1].map(sd=>{
    const e=new THREE.Group();e.position.set(sd*.34,.36,.2);body.add(e);
    const w=new THREE.Mesh(new THREE.SphereGeometry(.31,40,28),phys('#ffffff',{roughness:.2}));w.scale.z=.62;w.castShadow=true;e.add(w);
    const pv=new THREE.Group();pv.scale.z=.62;e.add(pv);
    const p=new THREE.Mesh(new THREE.SphereGeometry(.318,32,20,0,Math.PI*2,0,.5),new THREE.MeshPhysicalMaterial({color:C.ink,roughness:.12,clearcoat:1}));
    p.geometry.rotateX(Math.PI/2);pv.add(p);
    const hl=new THREE.Mesh(new THREE.SphereGeometry(.05,12,12),new THREE.MeshBasicMaterial({color:'#fff'}));hl.position.set(-.07,.09,.315);pv.add(hl);
    const lidG=new THREE.SphereGeometry(.335,40,20,0,Math.PI*2,0,Math.PI/2);
    const lid=new THREE.Group();lid.scale.z=.66;e.add(lid);
    const top=new THREE.Mesh(lidG,phys(new THREE.Color(color).multiplyScalar(.9)));top.castShadow=true;lid.add(top);
    return {e,pv,p,hl,top};
  });
  const brows=[-1,1].map(sd=>{const b=new THREE.Mesh(new THREE.CapsuleGeometry(.045,.3,6,12),phys(C.ink));b.rotation.z=Math.PI/2;b.castShadow=true;body.add(b);return b});
  const mouth=new THREE.Mesh(new THREE.BufferGeometry(),new THREE.MeshBasicMaterial({color:'#2a0f18'}));mouth.position.set(0,-.1,.224);body.add(mouth);
  const tongue=new THREE.Mesh(new THREE.BufferGeometry(),new THREE.MeshBasicMaterial({color:'#ff6b7d'}));tongue.position.set(0,-.1,.227);body.add(tongue);
  const N=28;
  function mouthGeo(w,h,c){ // w width, h opening, c curve (+ smile)
    const up=[],dn=[];
    for(let i=0;i<=N;i++){const u=i/N*2-1,x=u*w/2,base=c*(u*u-1)*.5,e=Math.sqrt(Math.max(0,1-Math.pow(Math.abs(u),2.4)));
      up.push(new THREE.Vector2(x,base+Math.max(.02,h*.25)*e+c*.22*(1-u*u)));dn.push(new THREE.Vector2(x,base-Math.max(.02,h*.75)*e))}
    return {m:new THREE.ShapeGeometry(new THREE.Shape([...up,...dn.reverse()])),};
  }
  const sh=new THREE.Group();
  g.userData.pose=(o)=>{
    const q={x:540,y:960,z:0,s:100,r:0,ry:0,rx:0,sq:0,gx:0,gy:0,lid:.25,brow:0,browA:0,mw:.3,mh:0,mc:.1,...o};
    g.visible=q.vis!==false;
    g.position.set(X(q.x),Y(q.y),q.z);g.scale.setScalar(q.s/100);
    g.rotation.set(q.rx,q.ry,q.r);
    body.scale.set(1+q.sq*.5,1-q.sq,1);body.position.y=-q.sq;
    eyes.forEach(({pv,top})=>{pv.rotation.set(-q.gy*.5,q.gx*.56,0);top.rotation.x=lerp(-1.25,Math.PI/2*.98,q.lid)});
    brows.forEach((b,i)=>{const sd=i?1:-1;b.position.set(sd*.35,.79+q.brow*.2,.26);b.rotation.z=Math.PI/2+sd*q.browA});
    mouth.geometry.dispose();mouth.geometry=mouthGeo(q.mw,q.mh,q.mc).m;
    tongue.visible=q.mh>.22;
    if(tongue.visible){tongue.geometry.dispose();tongue.geometry=new THREE.CircleGeometry(q.mw*.24,24);tongue.scale.y=.55;tongue.position.y=-.1-q.mc*.5-q.mh*.5}
  };
  return g;
}

/* Bubble tea with a straw you can see pearls climb. */
export function bubbleTea(){
  const g=new THREE.Group();
  const cup=new THREE.Mesh(new THREE.CylinderGeometry(.92,.68,2.3,48,1,true),new THREE.MeshPhysicalMaterial({color:'#ffffff',transparent:true,opacity:.28,roughness:.08,clearcoat:1,side:THREE.DoubleSide,depthWrite:false}));
  cup.renderOrder=3;g.add(cup);
  const tea=new THREE.Mesh(new THREE.CylinderGeometry(.84,.575,1.85,48),phys('#d9a273',{roughness:.3}));tea.position.y=-.2;tea.castShadow=true;0;g.add(tea);
  const pearl=phys('#2b1712',{roughness:.15,clearcoat:1});
  for(let i=0;i<26;i++){const a=i*2.399,r=.52,m=new THREE.Mesh(new THREE.SphereGeometry(.135,18,14),pearl);
    const row=Math.floor(i/9);m.position.set(Math.cos(a+row)*(r+row*.055),-1.0+row*.24+.05*(i%2),Math.sin(a+row)*(r+row*.055));g.add(m)}
  const lid=new THREE.Mesh(new THREE.CylinderGeometry(.97,.97,.13,48),phys('#ffffff'));lid.position.y=1.17;lid.castShadow=true;g.add(lid);
  const band=new THREE.Mesh(new THREE.CylinderGeometry(.845,.795,.5,48,1,true),phys(C.blue));band.position.y=.02;g.add(band);
  return g;
}
export function straw(){ // straight straw between two world points, pearls inside
  const g=new THREE.Group(),tube=new THREE.Mesh(new THREE.CylinderGeometry(.16,.16,1,24),new THREE.MeshPhysicalMaterial({color:C.orange,transparent:true,opacity:.62,roughness:.2,clearcoat:1}));
  tube.castShadow=true;tube.renderOrder=4;g.add(tube);
  const pm=phys('#2b1712',{roughness:.15}),ps=[0,1,2,3].map(()=>{const m=new THREE.Mesh(new THREE.SphereGeometry(.13,16,12),pm);g.add(m);return m});
  g.userData.set=(a,b,flow)=>{
    const d=b.clone().sub(a),L=d.length();tube.scale.y=L;tube.position.copy(a).addScaledVector(d,.5);
    tube.quaternion.setFromUnitVectors(new THREE.Vector3(0,1,0),d.clone().normalize());
    ps.forEach((m,i)=>{const k=(flow+i/ps.length)%1;m.position.copy(a).addScaledVector(d,k);m.visible=flow>0&&k>.03&&k<.95});
  };
  return g;
}

const teeth=(x,w,y,dir,tw,th)=>{const n=Math.round(w/tw);for(let i=0;i<n;i++){x.lineTo(dir>0?(i+.5)*w/n:w-(i+.5)*w/n,y+(dir>0?-th:th));x.lineTo(dir>0?(i+1)*w/n:w-(i+1)*w/n,y)}};
/* Paper with torn edges. Size in px on screen at z=0. */
export function paper(w,h,draw,{top=true,bot=true,ss=1.5}={}){
  const T=14;
  const t=tex(Math.round(w*ss),Math.round(h*ss),(x)=>{x.scale(ss,ss);x.beginPath();x.moveTo(0,top?T:0);if(top)teeth(x,w,T,1,24,T);else x.lineTo(w,0);
    x.lineTo(w,bot?h-T:h);if(bot)teeth(x,w,h-T,-1,24,T);else x.lineTo(0,h);x.closePath();x.fillStyle='#fff';x.fill();x.clip();draw(x,w,h)});
  const geo=new THREE.PlaneGeometry(w/100,h/100,1,40);
  const m=new THREE.Mesh(geo,new THREE.MeshLambertMaterial({map:t,alphaTest:.5,side:THREE.DoubleSide,emissive:'#ffffff',emissiveMap:t,emissiveIntensity:.22}));
  m.castShadow=m.receiveShadow=true;m.userData={w,h,base:geo.attributes.position.array.slice()};
  m.userData.curl=(k,ph=0)=>{const p=geo.attributes.position,b=m.userData.base,H=h/100;for(let i=0;i<p.count;i++){const v=(b[i*3+1]+H/2)/H;p.array[i*3+2]=k*Math.pow(v,2)*1.0+Math.sin(v*3+ph)*k*.15}p.needsUpdate=true;geo.computeVertexNormals()};
  return m;
}
export const dash=(x,y,w,pad)=>{x.strokeStyle=C.ink;x.lineWidth=4;x.setLineDash([12,9]);x.beginPath();x.moveTo(pad,y);x.lineTo(w-pad,y);x.stroke();x.setLineDash([])};
export const bars=(x,px,y,w,h)=>{x.fillStyle=C.ink;let i=0,s=7;while(i<w){s=(s*73+41)%97;const b=3+s%7;x.fillRect(px+i,y,Math.min(b,w-i),h);i+=b+3+s%5}};

export function printer(w=1000){
  const g=new THREE.Group(),W=w/100,m=phys('#1b1d22',{roughness:.42});
  const back=new THREE.Mesh(new RoundedBoxGeometry(W,3.1,1.2,6,.42),m),front=new THREE.Mesh(new RoundedBoxGeometry(W,3,1.7,6,.42),m);
  back.position.set(0,-1.35,-.95);front.position.set(0,-1.55,1.05);[back,front].forEach(o=>{o.castShadow=o.receiveShadow=true;g.add(o)});
  const slot=new THREE.Mesh(new THREE.BoxGeometry(W*.9,.5,.6),new THREE.MeshBasicMaterial({color:'#050506'}));slot.position.set(0,-.42,.05);g.add(slot);
  const led=new THREE.Mesh(new THREE.SphereGeometry(.13,20,14),new THREE.MeshBasicMaterial({color:'#8FD9C4'}));led.position.set(W*.4,-.75,1.9);g.add(led);g.userData.led=led;
  return g;
}
export function phone(img){
  const g=new THREE.Group(),b=new THREE.Mesh(new RoundedBoxGeometry(7.5,15.9,.62,8,.3),phys('#17191f',{roughness:.3}));
  // rounded corners in the face plane
  const s=new THREE.Shape(),W=7.5,H=15.9,R=1.05;s.moveTo(-W/2+R,-H/2);s.lineTo(W/2-R,-H/2);s.absarc(W/2-R,-H/2+R,R,-Math.PI/2,0);s.lineTo(W/2,H/2-R);s.absarc(W/2-R,H/2-R,R,0,Math.PI/2);s.lineTo(-W/2+R,H/2);s.absarc(-W/2+R,H/2-R,R,Math.PI/2,Math.PI);s.lineTo(-W/2,-H/2+R);s.absarc(-W/2+R,-H/2+R,R,Math.PI,Math.PI*1.5);
  b.geometry=new THREE.ExtrudeGeometry(s,{depth:.45,bevelEnabled:true,bevelSize:.07,bevelThickness:.07,bevelSegments:4,curveSegments:20});b.position.z=-.45;
  b.castShadow=true;g.add(b);
  const im=img;
  const c=tex(64,64,()=>{});
  const scr=new THREE.Mesh(new THREE.PlaneGeometry(7.1,15.36),new THREE.MeshBasicMaterial({map:im,transparent:true}));
  const al=tex(355,768,(x,w,h)=>{x.fillStyle='#000';x.fillRect(0,0,w,h);x.fillStyle='#fff';x.beginPath();x.roundRect(0,0,w,h,44);x.fill()});al.colorSpace=THREE.NoColorSpace;scr.material.alphaMap=al;
  scr.position.z=.09;g.add(scr);return g;
}
/* Joke-shop disguise, in the same unit space as a friend's face. */
export function disguise(){
  const g=new THREE.Group(),m=phys(C.ink,{roughness:.25});
  [-1,1].forEach(sd=>{const r=new THREE.Mesh(new THREE.TorusGeometry(.37,.06,14,48),m);r.position.set(sd*.42,.36,.48);r.castShadow=true;g.add(r)});
  const b=new THREE.Mesh(new THREE.CapsuleGeometry(.05,.12,6,10),m);b.rotation.z=Math.PI/2;b.position.set(0,.42,.5);g.add(b);
  const s=new THREE.Shape();s.moveTo(0,.1);s.bezierCurveTo(.2,.24,.46,.16,.72,.3);s.bezierCurveTo(.66,-.06,.3,-.2,0,-.06);s.bezierCurveTo(-.3,-.2,-.66,-.06,-.72,.3);s.bezierCurveTo(-.46,.16,-.2,.24,0,.1);
  const t=new THREE.Mesh(new THREE.ExtrudeGeometry(s,{depth:.1,bevelEnabled:true,bevelSize:.03,bevelThickness:.04,bevelSegments:4,curveSegments:16}),phys('#3a2118',{roughness:.7,clearcoat:0}));t.position.set(0,-.14,.28);t.castShadow=true;g.add(t);
  return g;
}
export function tiles(){ // bathroom wall
  const t=tex(216,216,(x)=>{x.fillStyle='#FFA566';x.fillRect(0,0,216,216);x.fillStyle='#FF8A3D';x.beginPath();x.roundRect(4,4,208,208,10);x.fill()});
  t.wrapS=t.wrapT=THREE.RepeatWrapping;t.repeat.set(16,16);
  const m=new THREE.Mesh(new THREE.PlaneGeometry(34.56,34.56),new THREE.MeshBasicMaterial({map:t}));m.position.z=-1.93;return m;
}
export function looRoll(){
  const g=new THREE.Group(),w=phys('#ffffff',{roughness:.9,clearcoat:0});
  const r=new THREE.Mesh(new THREE.CylinderGeometry(.95,.95,1.9,48),w);r.rotation.z=Math.PI/2;r.castShadow=true;g.add(r);
  const c=new THREE.Mesh(new THREE.CylinderGeometry(.3,.3,2.5,24),phys(C.ink));c.rotation.z=Math.PI/2;g.add(c);
  const sh=new THREE.Mesh(new THREE.PlaneGeometry(1.9,3.2),new THREE.MeshLambertMaterial({color:'#fff',side:THREE.DoubleSide,emissive:'#fff',emissiveIntensity:.2}));sh.position.set(0,-1.6,.95);sh.castShadow=true;g.add(sh);
  return g;
}
export {THREE};
