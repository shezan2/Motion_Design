/* BIBLIOTHEK (what-if): Pixel-/Voxel-Welt mit Pinnwand, Datei aus dem Bildschirm, Wörter um die Datei (Kopie aus
 * Projekt What If/html_px/px.js, Stand v61, unverändert bis auf diesen Kopf).
 * BRAUCHT (nicht mitgeliefert):
 *   lib/three.module.js + lib/addons/ (three.js r170, MIT: loaders/TTFLoader.js, loaders/FontLoader.js,
 *     geometries/TextGeometry.js, libs/opentype.module.js) – von npm three@0.170.0 kopieren
 *   fonts/<Bold>.ttf und project.json "fonts" (Projekt: Helvetica Now Display Bold = kommerziell; Ersatz z. B. Inter Bold)
 *   assets/cork/color.jpg + normal.jpg (Kork-Textur, Herkunft im Projekt nicht dokumentiert -> eigene/CC0 nehmen)
 *   frames/e####.jpg = Bilder des Videos, das auf dem Monitor weiterläuft (T.F0..T.F1, 30 fps-Bildnummern)
 * Zeiten: window.PX = {T:{...}, E:{...}} überschreibt die Defaults unten (Video-Sekunden).
 * Rendern: siehe ../render/capture_120_tmix.sh (120 fps + tmix=4 -> 30 fps). */
/* What If – F67 (Nutzer 26.11.): bei „came from that one file." raus aus dem Bild in eine Voxel-Welt (Büro aus dem
 * Director-Video, room.js). Auf dem Monitor läuft DIESES Video weiter (frames/e####.jpg = scene3_end-Frames).
 * Aus dem Bildschirm kommt die SKILL-Datei als Voxel-Pixelart, dazu 3D-Text (extrudiert) „came from" / „one file."
 * wie a 3D-world creator 56–62 s. Danach Dive zurück in den Bildschirm (Übergabe an 2D mit Restgeschwindigkeit).
 * Reine Funktion von t.
 */
import * as THREE from 'three';
import { buildRoom, SCREEN } from './room.js';
import { TTFLoader } from './lib/addons/loaders/TTFLoader.js';
import { Font } from './lib/addons/loaders/FontLoader.js';
import { TextGeometry } from './lib/addons/geometries/TextGeometry.js';
const C = window.Curves;
const P = window.PX || {};
export const T = Object.assign({ p0: 31.30, came: 31.58, from: 31.78, that: 32.00, one: 32.32, file: 32.58, and: 33.38, think: 34.02, no: 34.96, way: 35.32, b0: 33.00, b1: 33.40, d0: 99, d1: 99.5, want: 36.10, F0: 937, F1: 1097 }, P.T || {});
const S = SCREEN, TAN = Math.tan(15 * Math.PI / 180);
const DF = S.h / 2 / TAN;                                  // camera distance at which the screen fills the frame
const Sc = new THREE.Vector3(S.x, S.y, S.z + 0.01);
const FILE_P1 = new THREE.Vector3(S.x + 10.8, S.y + 3.4, S.z + 9);
const E = Object.assign({ ax: 3.0, ay: 1.0, d: 66, lx: -14, ly: 7 }, P.E || {});
let renderer, scene, camera, room, glCanvas, imgs = {}, fileG, wordsG, words = [], sparks = [], board = [], thread, ringCv, ringTex, ringMesh;
const cl = (x) => Math.max(0, Math.min(1, x));
const spring = (u, z = 0.78, w = 15) => { if (u <= 0) return 0; const wd = w * Math.sqrt(1 - z * z); return 1 - Math.exp(-z * w * u) * (Math.cos(wd * u) + z * w / wd * Math.sin(wd * u)); };

function loadImg(src) { return new Promise((ok) => { const i = new Image(); i.onload = () => ok(i); i.onerror = () => ok(null); i.src = src; }); }
const ttf = (u) => new Promise((ok, bad) => new TTFLoader().load(u, (j) => ok(new Font(j)), undefined, bad));

// ---- pixel-art SKILL file: 14 x 18 voxels, folded corner, red band, text lines (a 3D-world creator's cork file in pixels)
function buildFile() {
  const g = new THREE.Group(), V = 0.6, NX = 14, NY = 18;
  const mats = {}; const m = (c) => mats[c] || (mats[c] = new THREE.MeshStandardMaterial({ color: c, roughness: 0.82 }));
  const geo = new THREE.BoxGeometry(V, V, V);
  for (let y = 0; y < NY; y++) for (let x = 0; x < NX; x++) {
    const fx = NX - 1 - x, fy = y;                             // fold: top-right triangle
    if (fx + fy < 4) continue;
    let c = (C.hash(x * 13 + y * 7) > 0.5) ? 0xf1e2c2 : 0xe9d7b2;
    if (fx + fy === 4 || (fx + fy < 6 && fx < 5 && fy < 5 && fx + fy === 5)) c = 0xcbb58c;   // fold edge shade
    if (x === 0 || y === NY - 1 || x === NX - 1 || y === 0) c = 0xd6c29a;
    if (y >= 4 && y <= 6 && x >= 2 && x <= NX - 3) c = (y === 6) ? 0xa3161f : 0xd42230;          // red band
    if ([9, 11, 13, 15].includes(y) && x >= 2 && x <= (y === 15 ? 8 : NX - 3)) c = 0x3a2a20;       // text lines
    const b = new THREE.Mesh(geo, m(c)); b.castShadow = true; b.receiveShadow = true;
    b.position.set((x - (NX - 1) / 2) * V, ((NY - 1) / 2 - y) * V, (C.hash(x * 3.1 + y * 5.7) - 0.5) * 0.05);
    g.add(b);
  }
  // folded flap (one voxel in front)
  for (let k = 0; k < 4; k++) for (let j = 0; j <= k; j++) {
    const b = new THREE.Mesh(geo, m(0xdcc8a0)); b.position.set(((NX - 1) / 2 - 3 + k) * V, ((NY - 1) / 2 - j) * V, V); g.add(b);
  }
  return g;
}

function textPlane(txt, col, hU) {        // flat word on a plane in the 3D world (canvas texture, baked soft shadow)
  const k = 4, fs = 120, cv0 = document.createElement('canvas').getContext('2d');
  cv0.font = `700 ${fs * k}px "HelveticaNow"`; const tw = cv0.measureText(txt).width;
  const pad = 40 * k, cv = document.createElement('canvas'); cv.width = Math.ceil(tw + pad * 2); cv.height = Math.ceil(fs * k * 1.25 + pad * 2);
  const g = cv.getContext('2d'); g.font = `700 ${fs * k}px "HelveticaNow"`; g.textBaseline = 'alphabetic';
  g.shadowColor = 'rgba(0,0,0,0.55)'; g.shadowBlur = 18 * k; g.shadowOffsetY = 6 * k;
  g.fillStyle = col; g.fillText(txt, pad, pad + fs * k);
  const tex = new THREE.CanvasTexture(cv); tex.colorSpace = THREE.SRGBColorSpace; tex.anisotropy = 8;
  const u = hU / (fs * k * 1.25 + pad * 2) * cv.height / cv.height;
  const w = cv.width / cv.height * hU * (cv.height / (fs * k));
  const geo = new THREE.PlaneGeometry(cv.width * hU / (fs * k), cv.height * hU / (fs * k));
  geo.translate(geo.parameters.width / 2 - pad * hU / (fs * k), geo.parameters.height / 2 - (cv.height - pad - fs * k) * hU / (fs * k), 0);   // pivot = left end of the baseline
  const me = new THREE.Mesh(geo, new THREE.MeshBasicMaterial({ map: tex, transparent: true, toneMapped: false, depthWrite: false, side: THREE.DoubleSide }));
  me.userData.w = tw * hU / (fs * k); me.renderOrder = 5; return me;
}
function textMesh(txt, font, size, col, emi) {
  const geo = new TextGeometry(txt, { font, size, depth: size * 0.32, curveSegments: 6, bevelEnabled: true, bevelThickness: size * 0.03, bevelSize: size * 0.015, bevelSegments: 2 });
  geo.computeBoundingBox(); const bb = geo.boundingBox; geo.translate(-bb.min.x, 0, -size * 0.16);
  const front = new THREE.MeshStandardMaterial({ color: col, emissive: emi, emissiveIntensity: 0.55, roughness: 0.4, transparent: true });
  const side = new THREE.MeshStandardMaterial({ color: new THREE.Color(col).multiplyScalar(0.45), roughness: 0.7, transparent: true });
  const me = new THREE.Mesh(geo, [front, side]); me.castShadow = true; me.userData.w = bb.max.x - bb.min.x; return me;
}

async function setup(env) {
  glCanvas = document.createElement('canvas');
  renderer = new THREE.WebGLRenderer({ canvas: glCanvas, antialias: true, preserveDrawingBuffer: true });
  renderer.setPixelRatio(1); renderer.setSize(env.width, env.height, false);
  renderer.outputColorSpace = THREE.SRGBColorSpace; renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = 1.15;
  renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap;
  scene = new THREE.Scene(); scene.background = new THREE.Color(0x1a0d08);
  camera = new THREE.PerspectiveCamera(30, 16 / 9, 0.1, 300);
  scene.add(new THREE.HemisphereLight(0xffe2c8, 0x2a1208, 0.55));
  const key = new THREE.SpotLight(0xffd2a8, 900, 0, 0.62, 0.55, 2);
  key.position.set(-9, 8, 14); key.target.position.set(0, -0.5, 0); key.castShadow = true; key.shadow.mapSize.set(2048, 2048); key.shadow.bias = -0.0004;
  scene.add(key, key.target);
  const rim = new THREE.PointLight(0xff5a3c, 60, 30, 2); rim.position.set(12, 6, 6); scene.add(rim);
  // cork in the pinboard frame
  const ld = new THREE.TextureLoader(); const L = (u) => new Promise((ok, bad) => ld.load(u, ok, undefined, bad));
  const [cc, cn] = await Promise.all([L('assets/cork/color.jpg'), L('assets/cork/normal.jpg')]);
  for (const x of [cc, cn]) { x.wrapS = x.wrapT = THREE.RepeatWrapping; x.repeat.set(2.7, 1.6); }
  cc.colorSpace = THREE.SRGBColorSpace;
  const cork = new THREE.Mesh(new THREE.PlaneGeometry(24, 14), new THREE.MeshStandardMaterial({ map: cc, normalMap: cn, roughness: 0.9 }));
  cork.receiveShadow = true; scene.add(cork);
  room = buildRoom(scene);
  room.parts.fig.visible = false;                                                // F73: figure hid the words
  // file + sparks
  fileG = buildFile(); scene.add(fileG);
  const sg = new THREE.BoxGeometry(0.3, 0.3, 0.3);
  for (let i = 0; i < 18; i++) { const mm = new THREE.Mesh(sg, new THREE.MeshStandardMaterial({ color: i % 3 ? 0xf1e2c2 : 0xd97757, emissive: i % 3 ? 0x6a5a40 : 0x803010, emissiveIntensity: 0.6 })); scene.add(mm); sparks.push(mm); }
  // 3D words
  const WH = '#ffffff', OR = '#d97757';
  // F73 (Nutzer 27.11.): words written AROUND the skill file (like "Claude could make this" around the monitor),
  // anchored in the file's own frame: left-top, right, left-bottom, big orange over the bottom-right corner
  wordsG = new THREE.Group(); wordsG.position.copy(FILE_P1); wordsG.rotation.y = -0.38; scene.add(wordsG);
  const defs = [   // text, t, colour, cap height, local x, y, z, align, roll(deg)
    ['came', T.came, WH, 2.9, -2.4, 2.8, 1.4, 'right', -6],
    ['from', T.from, WH, 2.9, 3.3, 0.4, 1.6, 'left', 4],
    ['that', T.that, WH, 2.1, -3.2, -2.6, 1.4, 'right', 3],
    ['one file.', T.one, OR, 3.9, -3.0, -7.4, 2.0, 'left', -5],
  ];
  for (const [txt, t0, col, sz, x, y, z, al, roll] of defs) {
    const me = textPlane(txt, col, sz); wordsG.add(me); me.rotation.order = 'YXZ';
    const px = al === 'right' ? x - me.userData.w : x;
    words.push({ me, t0, pos: new THREE.Vector3(px, y, z), yaw: 0, pitch: 0, roll: roll * Math.PI / 180, sz });
  }
  // F74 (Nutzer 27.11.): pinboard – notes "And right now" / "you're thinking", red thread, stamp "NO WAY."
  const mkNote = (lines, w, h, ink, paper, border, font) => {
    const k = 120, cv = document.createElement('canvas'); cv.width = w * k; cv.height = h * k; const g = cv.getContext('2d');
    g.fillStyle = paper; g.fillRect(0, 0, cv.width, cv.height);
    for (let i = 0; i < 900; i++) { g.fillStyle = `rgba(120,90,50,${0.05 * C.hash(i * 1.7)})`; g.fillRect(C.hash(i * 2.3) * cv.width, C.hash(i * 3.1) * cv.height, 3, 3); }
    if (border) { g.strokeStyle = border; g.lineWidth = 0.09 * k; g.strokeRect(0.22 * k, 0.22 * k, cv.width - 0.44 * k, cv.height - 0.44 * k); g.lineWidth = 0.035 * k; g.strokeRect(0.38 * k, 0.38 * k, cv.width - 0.76 * k, cv.height - 0.76 * k); }
    g.fillStyle = ink; g.textAlign = 'center'; g.textBaseline = 'middle';
    lines.forEach(([txt, sz, dy]) => { g.font = font.replace('%s', Math.round(sz * k)); g.fillText(txt, cv.width / 2, cv.height / 2 + dy * k); });
    const tex = new THREE.CanvasTexture(cv); tex.colorSpace = THREE.SRGBColorSpace; tex.anisotropy = 8;
    const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshStandardMaterial({ map: tex, roughness: 0.85 })); m.castShadow = true; m.receiveShadow = true;
    const g0 = new THREE.Group(); g0.add(m); scene.add(g0); return g0;
  };
  const pin = () => { const p = new THREE.Group(); p.add(new THREE.Mesh(new THREE.SphereGeometry(0.22, 16, 12), new THREE.MeshStandardMaterial({ color: 0xd8232f, roughness: 0.35 })));
    const n = new THREE.Mesh(new THREE.CylinderGeometry(0.035, 0.035, 0.4, 8), new THREE.MeshStandardMaterial({ color: 0xbbbbbb, metalness: 0.8, roughness: 0.3 })); n.rotation.x = Math.PI / 2; n.position.z = -0.3; p.add(n); p.children[0].castShadow = true; scene.add(p); return p; };
  const INKC = '#2a211b', PAP = '#f4ead9';
  board.push({ g: mkNote([['And right now', 0.78, 0]], 6.2, 1.85, INKC, PAP, null, '600 %spx "HelveticaNow"'), pin: pin(), x: -3.4, y: 2.2, rot: -0.07, t0: T.and - 0.12 });
  board.push({ g: mkNote([["you're thinking", 0.78, 0]], 6.7, 1.85, INKC, '#f7e6d6', null, '600 %spx "HelveticaNow"'), pin: pin(), x: 3.4, y: 0.6, rot: 0.05, t0: T.think - 0.12 });
  board.push({ g: mkNote([['NO WAY.', 1.56, 0.06]], 7.6, 2.5, '#d8232f', '#f6efe4', '#d8232f', '800 %spx "HelveticaNow"'), pin: null, x: 1.2, y: -2.2, rot: -0.04, t0: T.no - 0.10, stamp: true });
  const tapeM = new THREE.MeshStandardMaterial({ color: 0xe8dcc0, transparent: true, opacity: 0.78, roughness: 0.9 });
  board.forEach((n, i) => { if (n.stamp) return; const tp = new THREE.Mesh(new THREE.PlaneGeometry(1.45, 0.5), tapeM); tp.position.set(i ? 2.2 : -2.35, 0.66, 0.02); tp.rotation.z = i ? -0.5 : 0.45; n.g.add(tp); });
  ringCv = document.createElement('canvas'); ringCv.width = 1600; ringCv.height = 640;
  ringTex = new THREE.CanvasTexture(ringCv); ringTex.colorSpace = THREE.SRGBColorSpace;
  ringMesh = new THREE.Mesh(new THREE.PlaneGeometry(10.9, 4.4), new THREE.MeshBasicMaterial({ map: ringTex, transparent: true, toneMapped: false, depthWrite: false }));
  ringMesh.position.set(1.2, -2.2, 0.5); ringMesh.rotation.z = -0.03; ringMesh.renderOrder = 6; scene.add(ringMesh);
  thread = new THREE.Mesh(new THREE.CylinderGeometry(0.04, 0.04, 1, 6), new THREE.MeshStandardMaterial({ color: 0xc8102e, roughness: 0.6 })); thread.castShadow = true; scene.add(thread);
  // inner video frames
  const ids = []; for (let f = T.F0; f <= T.F1; f++) ids.push(f);
  const got = await Promise.all(ids.map((f) => loadImg(`frames/e${String(f).padStart(4, '0')}.jpg`)));
  ids.forEach((f, i) => { if (got[i]) imgs[f] = got[i]; });
}

function camAt(t) {
  let roll = null;
  const aimW = Sc.clone().add(new THREE.Vector3(E.ax, E.ay, 0));
  const u = Math.max(0, t - T.p0);
  const kk = 1 - Math.exp(-u / 0.30);
  // shot A: pull-back out of the screen into the room, then sweep left -> right (a 3D-world creator: camera never stops)
  let logd = Math.log(DF) + (Math.log(E.d) - Math.log(DF)) * kk - 0.035 * Math.max(0, u - 0.3);
  let aim = Sc.clone().lerp(aimW, kk);
  const pl = Math.sqrt(kk);
  const sw = (t - T.p0) / (T.b1 - T.p0);
  const lx = E.lx + 34 * C.easeInOutSine(cl(sw)), ly = E.ly - 3.5 * C.easeInOutSine(cl(sw));
  logd -= 0.06 * Math.max(0, u - 0.25);
  let pos = aim.clone().add(new THREE.Vector3(lx * pl, ly * pl, Math.exp(logd)));
  // shot B (F75, Nutzer 27.11.: näher an die Pinnwand, Vox-Stil): close on note 1, track along the red thread to note 2,
  // pull back for the stamp, then keep drifting across the board (never stops, never dives back into the screen)
  const wb = C.easeInOutCubic(cl((t - T.b0) / (T.b1 - T.b0)));
  if (wb > 0) {
    const seg = (t0, t1) => C.easeInOutCubic(cl((t - t0) / (t1 - t0)));
    const k1 = seg(T.think - 0.35, T.think + 0.15), k2 = seg(T.no - 0.40, T.no + 0.02);
    const ub = Math.max(0, t - T.b1);
    const kick = (() => { const ui = t - (T.no + 0.05); return ui > 0 ? Math.exp(-ui / 0.08) * Math.cos(ui * 55) : 0; })();
    const aB = new THREE.Vector3(-3.0, 2.0, 0).lerp(new THREE.Vector3(3.1, 0.5, 0), k1).lerp(new THREE.Vector3(1.1, -1.3, 0), k2)
      .add(new THREE.Vector3(0.18 * ub, -0.03 * ub + kick * 0.05, 0));
    const ld = Math.log(11.0) + (Math.log(10.6) - Math.log(11.0)) * k1 + (Math.log(14.5) - Math.log(10.6)) * k2 - 0.035 * Math.max(0, t - T.no) - 0.004 * ub;
    const yaw = 0.42 - 0.62 * k1 + 0.30 * k2 - 0.04 * ub, pitch = -0.16 + 0.05 * k1;
    const dB = Math.exp(ld);
    const posB = aB.clone().add(new THREE.Vector3(Math.sin(yaw) * Math.cos(pitch) * dB, Math.sin(pitch) * dB + kick * 0.2, Math.cos(yaw) * Math.cos(pitch) * dB));
    const vA = pos.clone().sub(aim), dA = vA.length(), vB = posB.clone().sub(aB), dBb = vB.length();
    const dir = vA.normalize().lerp(vB.normalize(), wb).normalize();
    aim = aim.clone().lerp(aB, wb);
    pos = aim.clone().add(dir.multiplyScalar(Math.exp(Math.log(dA) + (Math.log(dBb) - Math.log(dA)) * wb)));
    if (t > T.b1) roll = 0.012 * Math.sin(1.1 * (t - T.b1));
  }
  // dive back into the screen: Hermite in log distance (f'(0)=0, f'(1)=KD -> hand-over keeps a little speed)
  const s = cl((t - T.d0) / (T.d1 - T.d0));
  if (s > 0) {
    const KD = 0.84, f = (KD - 2) * s ** 3 + (3 - KD) * s ** 2, wR = s * s * (3 - 2 * s);   // aim/rotation: zero speed at both ends
    const v = pos.clone().sub(aim), d0 = v.length();
    const dir = v.normalize().lerp(new THREE.Vector3(0, 0, 1), wR).normalize();
    aim = aim.clone().lerp(Sc, wR);
    pos = aim.clone().add(dir.multiplyScalar(Math.exp(Math.log(d0) + (Math.log(DF) - Math.log(d0)) * f)));
  }
  return { pos, aim, k: kk * (1 - s) ** 2, roll };
}

function frameImg(t) {
  const f = Math.max(T.F0, Math.min(T.F1, Math.round(t * 30)));
  return imgs[f] || null;
}

function draw(ctx, t, env) {
  // screen = this video
  const g = room.screenCanvas.getContext('2d'); const im = frameImg(t);
  g.fillStyle = '#000'; g.fillRect(0, 0, 1600, 900); if (im) g.drawImage(im, 0, 0, 1600, 900);
  room.screenTex.needsUpdate = true;
  // figure types
  const { armL, armR, head } = room.parts;
  armL.rotation.x = 0.35 + 0.06 * Math.max(0, Math.sin(t * 38)); armR.rotation.x = 0.35 + 0.06 * Math.max(0, Math.sin(t * 38 + 2));
  head.rotation.x = 0.04 * Math.sin(t * 2.1);
  // file comes out of the screen (starts flat in the screen plane, small) and lands right of the monitor
  const tf = T.came - 0.10, uf = t - tf;
  const pf = spring(uf, 0.8, 9.5), pz = cl(pf);
  const P0 = new THREE.Vector3(S.x + 0.6, S.y + 0.2, S.z + 0.3), P1 = FILE_P1;
  fileG.visible = uf > 0;
  if (uf > 0) {
    const arc = Math.sin(Math.PI * cl(pf)) * 2.2;                                   // arc out towards the camera
    fileG.position.copy(P0.clone().lerp(P1, pf)).add(new THREE.Vector3(0, 0, arc));
    fileG.scale.setScalar(0.18 + 0.82 * pf);
    const bob = Math.max(0, t - tf - 0.7);
    fileG.rotation.set(0.06 * Math.sin(1.7 * t), -0.38 * pf + 0.5 * (1 - pz) * Math.sin(Math.PI * pz) + 0.06 * Math.sin(1.3 * t), 0.08 * pf - 0.04);
    fileG.position.y += 0.18 * Math.sin(2.2 * bob) * cl(bob / 0.4);
    const ub = t - (T.b0 - 0.05);
    if (ub > 0) {                                                          // F74: onto the pinboard
      const pb = spring(ub, 0.78, 10), q = cl(pb);
      const FB = new THREE.Vector3(-5.2, -1.6, 0.45);
      fileG.position.lerp(FB, pb).add(new THREE.Vector3(0, 2.5 * Math.sin(Math.PI * q), 3 * Math.sin(Math.PI * q)));
      fileG.scale.setScalar(1 - 0.74 * pb);
      fileG.rotation.set(fileG.rotation.x * (1 - q), fileG.rotation.y * (1 - q), fileG.rotation.z * (1 - q) + 0.07 * pb);
    }
  }
  sparks.forEach((m, i) => {
    const us = t - tf - 0.02 * (i % 6); m.visible = us > 0 && us < 0.9;
    if (!m.visible) return;
    const a = C.hash(i * 4.7) * 6.283, sp = 3 + 5 * C.hash(i * 2.3), q = 1 - Math.exp(-us / 0.25);
    m.position.set(S.x + 0.6 + Math.cos(a) * sp * q * 1.2, S.y + Math.sin(a) * sp * q * 0.8, S.z + 0.4 + 6 * q);
    m.rotation.set(us * 5 + i, us * 4, 0); m.scale.setScalar(Math.max(0.01, 1 - us / 0.9));
  });
  // 3D words pop in on their word (0.12 s early), rise + scale spring, then live (slow drift)
  for (const w of words) {
    const u = t - (w.t0 - 0.12), p = spring(u, 0.76, 16);
    w.me.visible = u > 0;
    if (u <= 0) continue;
    const a = cl(u / 0.12);
    const ox = C.easeInCubic(cl((t - (T.b0 - 0.05)) / 0.22)); w.me.visible = ox < 1;
    (Array.isArray(w.me.material) ? w.me.material : [w.me.material]).forEach((m) => { m.opacity = a * (1 - ox); });
    w.me.position.copy(w.pos).add(new THREE.Vector3(0, -w.sz * 0.6 * (1 - p) + 0.12 * Math.sin(1.6 * t + w.pos.x), 0.6 * (1 - p)));
    w.me.rotation.set(w.pitch - 0.9 * (1 - p) + 0.04 * Math.sin(1.1 * t + w.pos.x), w.yaw + 0.05 * Math.sin(0.9 * t + w.pos.y), w.roll + 0.12 * (1 - p));
    w.me.scale.setScalar((0.7 + 0.3 * p) * (1 - 0.3 * ox));
  }
  // pinboard notes slap on (from the camera side), pin pushes in; stamp falls and settles
  board.forEach((n, i) => {
    const u = t - n.t0; n.g.visible = u > 0; if (n.pin) n.pin.visible = u > 0.12;
    if (u <= 0) return;
    const p = spring(u, n.stamp ? 0.62 : 0.72, n.stamp ? 22 : 17);
    const z0 = n.stamp ? 7 : 4.5;
    n.g.position.set(n.x + 0.6 * (1 - p), n.y + 0.4 * (1 - p), 0.12 + z0 * (1 - cl(p)));
    n.g.rotation.set(0.35 * (1 - p), -0.25 * (1 - p), n.rot + (n.stamp ? 0.25 : 0.15) * (1 - p));
    const sc = n.stamp ? 1 + 0.6 * (1 - cl(p)) : 1; n.g.scale.setScalar(sc);
    if (n.pin) { const up = t - n.t0 - 0.12, pp = cl(up / 0.15); n.pin.position.set(n.x, n.y + 0.52, 0.34 + 0.5 * (1 - pp)); }
  });
  { const a = board[0], b = board[1], u = t - b.t0 - 0.2; thread.visible = u > 0;
    if (u > 0) { const pa = new THREE.Vector3(a.x, a.y + 0.52, 0.3), pb = new THREE.Vector3(b.x, b.y + 0.52, 0.3), q = cl(u / 0.3);
      const pe = pa.clone().lerp(pb, C.easeOutCubic(q)), mid = pa.clone().add(pe).multiplyScalar(0.5); mid.y -= 0.4 * q;
      const len = pa.distanceTo(pe); thread.position.copy(mid); thread.scale.set(1, Math.max(0.01, len), 1);
      thread.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), pe.clone().sub(pa).normalize()); } }
  { // red marker ring around NO WAY. – drawn on in 0.42 s from "way", slightly over-shot like a hand stroke
    const q = cl((t - (T.way - 0.05)) / 0.42), e = 1 - (1 - q) ** 2; ringMesh.visible = q > 0;
    if (q > 0) { const g = ringCv.getContext('2d'); g.clearRect(0, 0, 1600, 640);
      g.strokeStyle = '#e0202e'; g.lineCap = 'round'; g.lineWidth = 22; g.beginPath();
      const N = 120, a0 = -2.6, span = 2 * Math.PI * 1.12 * e;
      for (let i = 0; i <= N; i++) { const a = a0 + span * i / N, rr = 1 + 0.035 * Math.sin(3 * a + 1) + 0.05 * (i / N);
        const x = 800 + 740 * rr * Math.cos(a), y = 320 + 270 * rr * Math.sin(a); i ? g.lineTo(x, y) : g.moveTo(x, y); }
      g.stroke(); ringTex.needsUpdate = true; } }
  const c = camAt(t);
  camera.position.copy(c.pos); camera.lookAt(c.aim);
  camera.rotateZ(c.roll !== null ? c.roll : 0.025 * Math.sin(1.3 * (t - T.p0)) * c.k);   // a little roll, alive
  renderer.render(scene, camera);
  ctx.drawImage(glCanvas, 0, 0, env.width, env.height);
}

window.Director.scene({ setup, draw });
