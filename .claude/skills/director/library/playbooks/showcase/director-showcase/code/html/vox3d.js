/* Scene 2 in 3D (Nutzer 08.11.): "Everyone asks me the same thing. What's the prompt? Wrong question, because there is
 * no magic prompt."  Realistic cork pinboard (ambientCG Cork004, CC0), paper notes curled away from the board, push
 * pins, a red thread from every note to the centre note "?" and between neighbours (conspiracy board).
 *   arrival      camera keeps the megaphone's zoom-in direction (dolly in, exponential catch)
 *   everyone..   notes slap onto the board one after another, pin pushes in, thread runs to the "?"
 *   What's the prompt?  camera leans in, red marker ring is drawn around the "?"
 *   Wrong question      stamp falls onto the board, everything jolts
 *   no magic prompt     pins pop, notes and threads fall away; only the "?" note stays, camera pushes in
 * Pure function of t (geometry is rebuilt from t every frame, nothing is integrated).
 * Units: 1 world unit = 100 px of the 1920x1080 key-frame layout at the board plane.
 */
import * as THREE from 'three';
import { buildRoom, paintScreen, paintSlop, SCREEN, BAR, promptCursorC } from './room.js';
import { setupScene3, drawScene3, scene3Start } from './scene3.js';
import { setupScene4, drawScene4, scene4Start } from './scene4.js';
import { setupScene5, drawScene5, scene5Start, skillDoc } from './scene5.js';
import { setupScene7 } from './scene7.js';
import { setupScene8, scene8, whipY, whipV, drawThread, GAP } from './scene8.js';
import { setupScene6, scene6, pageCam, paintPage, PL } from './scene6.js';
import { drawLayout7 } from './scene7.js';
let room, T = {};
const B6 = {};
let pageCv, pageTex, pageMesh;
const cam6O = {};                                // scene 6 office (pull-back) camera: the video in the player is seen from it                                   // scene 6: "and this video you're watching - made with that exact skill"

const C = window.Curves;
const RED = '#e8333f';
const B = {};
let renderer, scene, camera, board, glCanvas;
const notes = [];          // {mesh, pin, x, y, w, h, rot, land}
const threads = [];        // {a, b, mesh, mat, start}
let center, stamp, ring, ringMat;

// [x, y] = centre in key-frame px, rot deg, handle, text
const LAYOUT = [
  [330, 250, -4, '@lena.edits', "what's the prompt?"],
  [800, 165, 2, '@marco_creates', 'drop the prompt pls'],
  [1300, 195, -2, '@j.kim', 'what prompt did you use??'],
  [1700, 320, 5, '@nora.motion', 'prompt?'],
  [250, 560, 3, '@tobi_vfx', 'share the prompt bro'],
  [470, 395, -6, '@sam.cuts', "ok but what's the PROMPT"],
  [1470, 480, -3, '@felix.reels', 'what did you type in?'],
  [1720, 690, 4, '@lu.frames', 'the prompt plz'],
  [330, 870, -2, '@mia_design', 'need this prompt'],
  [820, 900, 3, '@ben.3d', "what's the prompt for this"],
  [1290, 880, -4, '@kai_studio', 'prompt??'],
  [1680, 935, 2, '@noah.ai', 'how do I prompt this'],
  [40, 90, 6, '@ella.cuts', "what's the prompt"],
  [1890, 70, -5, '@aylin.ai', 'which prompt did you use'],
  [20, 380, -3, '@timo.ai', 'prompt pls'],
];
const PAPER = ['#f7e6d6', '#f3ead9', '#f6dfcf', '#efe4cf', '#f8ebe0'];

const wx = (px) => (px - 960) / 100, wy = (py) => -(py - 540) / 100;

function cardTexture(handle, text, paper) {
  // 2x resolution; card size follows the text (no overflow)
  const k = 2, padX = 30, cv0 = document.createElement('canvas').getContext('2d');
  cv0.font = `600 ${38 * k}px "InterSB"`; const tw = cv0.measureText(text).width / k;
  cv0.font = `400 ${25 * k}px "DepartureMono"`; const hw = cv0.measureText(handle).width / k;
  const w = Math.ceil(Math.max(tw, hw) + 2 * padX + 10), h = 158;
  const cv = document.createElement('canvas'); cv.width = w * k; cv.height = h * k;
  const g = cv.getContext('2d'); g.scale(k, k);
  const gr = g.createLinearGradient(0, 0, w, h); gr.addColorStop(0, paper); gr.addColorStop(1, shade(paper, -0.06));
  g.fillStyle = gr; g.fillRect(0, 0, w, h);
  // paper fibre noise (deterministic)
  for (let i = 0; i < 900; i++) { const a = C.hash(i * 1.37 + w), b = C.hash(i * 2.11 + h);
    g.fillStyle = `rgba(90,60,40,${0.03 * C.hash(i * 3.3)})`; g.fillRect(a * w, b * h, 1.5, 1.5); }
  g.fillStyle = '#6e4e40'; g.font = '400 25px "DepartureMono"'; g.textBaseline = 'alphabetic';
  g.fillText(handle, padX, 62);
  g.fillStyle = '#2e201a'; g.font = '600 38px "InterSB"'; g.fillText(text, padX, 122);
  const tex = new THREE.CanvasTexture(cv); tex.colorSpace = THREE.SRGBColorSpace; tex.anisotropy = 8;
  return { tex, w: w / 100, h: h / 100 };
}
function shade(hex, f) {
  const n = parseInt(hex.slice(1), 16); let r = n >> 16, g = (n >> 8) & 255, b = n & 255;
  r = Math.round(r * (1 + f)); g = Math.round(g * (1 + f)); b = Math.round(b * (1 + f));
  return `rgb(${r},${g},${b})`;
}
function questionTexture() {
  const s = 640, cv = document.createElement('canvas'); cv.width = cv.height = s; const g = cv.getContext('2d');
  const gr = g.createLinearGradient(0, 0, s, s); gr.addColorStop(0, '#f6e7c9'); gr.addColorStop(1, '#ead6b0');
  g.fillStyle = gr; g.fillRect(0, 0, s, s);
  for (let i = 0; i < 2500; i++) { g.fillStyle = `rgba(90,60,40,${0.035 * C.hash(i * 3.1)})`; g.fillRect(C.hash(i * 1.7) * s, C.hash(i * 2.9) * s, 2, 2); }
  g.fillStyle = RED; g.font = '400 470px "Marker"'; g.textAlign = 'center'; g.textBaseline = 'middle';
  g.fillText('?', s / 2 + 10, s / 2 + 40);
  const tex = new THREE.CanvasTexture(cv); tex.colorSpace = THREE.SRGBColorSpace; tex.anisotropy = 8; return tex;
}
function stampTexture() {
  const w = 1260, h = 270, k = 2, cv = document.createElement('canvas'); cv.width = w * k; cv.height = h * k;
  const g = cv.getContext('2d'); g.scale(k, k);
  g.fillStyle = '#f6e3d3'; g.fillRect(0, 0, w, h);
  g.strokeStyle = RED; g.lineWidth = 9; g.strokeRect(18, 18, w - 36, h - 36); g.lineWidth = 3; g.strokeRect(34, 34, w - 68, h - 68);
  g.fillStyle = RED; g.font = '400 140px "Anton"'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText('WRONG QUESTION', w / 2, h / 2 + 6);
  const tex = new THREE.CanvasTexture(cv); tex.colorSpace = THREE.SRGBColorSpace; tex.anisotropy = 8; return tex;
}

// paper curl: pinned at the top, the lower part lifts away from the board a little
function curledPlane(w, h, curl) {
  const geo = new THREE.PlaneGeometry(w, h, 24, 12), p = geo.attributes.position;
  for (let i = 0; i < p.count; i++) {
    const x = p.getX(i) / w * 2, yn = p.getY(i) / h;          // x -1..1, yn -0.5..0.5
    const down = Math.max(0, 0.3 - yn) / 0.8;                  // 0 near the pin, ~1 at the bottom edge
    p.setZ(i, curl * (0.22 * down * down + 0.06 * x * x * down));
  }
  geo.computeVertexNormals(); return geo;
}

function makePin() {
  const grp = new THREE.Group();
  const plastic = new THREE.MeshPhysicalMaterial({ color: 0xd2232c, roughness: 0.28, clearcoat: 0.6, clearcoatRoughness: 0.2 });
  const metal = new THREE.MeshStandardMaterial({ color: 0xcfcfd4, metalness: 1, roughness: 0.25 });
  const needle = new THREE.Mesh(new THREE.CylinderGeometry(0.012, 0.012, 0.32, 8), metal); needle.rotation.x = Math.PI / 2; needle.position.z = 0.0;
  const base = new THREE.Mesh(new THREE.CylinderGeometry(0.16, 0.18, 0.05, 24), plastic); base.rotation.x = Math.PI / 2; base.position.z = 0.17;
  const neck = new THREE.Mesh(new THREE.CylinderGeometry(0.07, 0.09, 0.16, 20), plastic); neck.rotation.x = Math.PI / 2; neck.position.z = 0.27;
  const head = new THREE.Mesh(new THREE.SphereGeometry(0.15, 24, 16), plastic); head.scale.set(1, 1, 0.75); head.position.z = 0.39;
  for (const m of [needle, base, neck, head]) { m.castShadow = true; grp.add(m); }
  return grp;
}

function threadGeometry(a, b, p, slack) {
  // red wool between two pin necks, sagging under gravity; p = drawn fraction from a towards b
  const pts = [], N = 24, len = a.distanceTo(b), sag = 0.05 * len + slack;
  for (let i = 0; i <= N; i++) {
    const s = p * i / N, q = new THREE.Vector3().lerpVectors(a, b, s);
    q.y -= sag * 4 * s * (1 - s); q.z += 0.02 + 0.05 * Math.sin(Math.PI * s); pts.push(q);
  }
  return new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), 40, 0.022, 6, false);
}

function plan() {
  // Nutzer 08.11.: the camera tracks right -> left over the notes first; notes land just ahead of / in the frame,
  // ordered by x (right to left), so every landing is seen. The "?" is already pinned (revealed later).
  const order = LAYOUT.map((_, i) => i).sort((a, b) => (notes[b].x + 0.8 * C.hash(b * 3.7)) - (notes[a].x + 0.8 * C.hash(a * 3.7)));
  const t0 = B.zoomEnd - 0.25, t1 = B.whats - 0.25;
  order.forEach((i, k) => { notes[i].land = t0 + (t1 - t0) * k / (order.length - 1); });
  // the "?" slaps onto the board during the reveal; then every thread shoots to it
  center.land = B.wrong - 0.5;
  // sound design (09.11.): expose event times for the SFX cue list (read-only, no effect on the picture)
  window.__sfx = () => ({ notes: notes.map((n) => n.land).sort((a, b) => a - b), center: center.land,
    threads: threads.map((th) => th.start()).sort((a, b) => a - b), B: { ...B } });
}

async function setup(env) {
  const b = (id) => env.beat(id);
  Object.assign(B, {
    everyone: b('w013_everyone'), same: b('w017_same'), thing: b('w018_thing'), whats: b('w019_whats'),
    wrong: b('w022_wrong'), there: b('w025_there'), is: b('w026_is'), no: b('w027_no'), magic: b('w028_magic'), prompt2: b('w029_prompt'), ask: b('w030_ask'), video: b('w036_video'), and: b('w037_and'), slop: b('w040_slop'),
  });
  B.zoomEnd = 6.90;
  Object.assign(B6, { and: b('w097_and'), video: b('w099_video'), watching: b('w101_watching'), made: b('w102_made'), with: b('w103_with'),
    that: b('w104_that'), exact: b('w105_exact'), skill: b('w106_skill'), it: b('w107_it') });

  glCanvas = document.createElement('canvas');
  renderer = new THREE.WebGLRenderer({ canvas: glCanvas, antialias: true, preserveDrawingBuffer: true });
  renderer.setPixelRatio(1); renderer.setSize(env.width, env.height, false);
  renderer.outputColorSpace = THREE.SRGBColorSpace; renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = 1.15;
  renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap;
  scene = new THREE.Scene(); scene.background = new THREE.Color(0x1a0d08);
  camera = new THREE.PerspectiveCamera(30, 16 / 9, 0.1, 200);

  // light: warm key from the upper left (long pin shadows), soft fill, cool-red rim from the right
  scene.add(new THREE.HemisphereLight(0xffe2c8, 0x2a1208, 0.55));
  const key = new THREE.SpotLight(0xffd2a8, 900, 0, 0.62, 0.55, 2);
  key.position.set(-9, 8, 14); key.target.position.set(0, -0.5, 0); key.castShadow = true;
  key.shadow.mapSize.set(4096, 4096); key.shadow.bias = -0.0004; key.shadow.radius = 6; key.shadow.camera.near = 5; key.shadow.camera.far = 90;
  scene.add(key, key.target);
  const rim = new THREE.PointLight(0xff5a3c, 60, 30, 2); rim.position.set(12, 6, 6); scene.add(rim);

  board = new THREE.Group(); scene.add(board);
  board.rotation.set(0, 0, 0);                                // angle now comes from the camera (room is built around the board)
  const loader = new THREE.TextureLoader();
  const load = (u) => new Promise((ok, bad) => loader.load(u, ok, undefined, bad));
  const [cCol, cNor, cRou] = await Promise.all([load('assets/cork/color.jpg'), load('assets/cork/normal.jpg'), load('assets/cork/rough.jpg')]);
  for (const tx of [cCol, cNor, cRou]) { tx.wrapS = tx.wrapT = THREE.RepeatWrapping; tx.repeat.set(2.7, 1.6); tx.anisotropy = 8; }
  cCol.colorSpace = THREE.SRGBColorSpace;
  const cork = new THREE.Mesh(new THREE.PlaneGeometry(24, 14),
    new THREE.MeshStandardMaterial({ map: cCol, normalMap: cNor, normalScale: new THREE.Vector2(1.4, 1.4), roughnessMap: cRou, roughness: 1, color: 0xd9b48c }));
  cork.receiveShadow = true; board.add(cork);

  // notes
  LAYOUT.forEach(([x, y, rot, handle, text], i) => {
    const { tex, w, h } = cardTexture(handle, text, PAPER[i % PAPER.length]);
    const mat = new THREE.MeshStandardMaterial({ map: tex, roughness: 0.9, side: THREE.DoubleSide });
    const mesh = new THREE.Mesh(curledPlane(w, h, 0.6 + 0.6 * C.hash(i)), mat); mesh.castShadow = mesh.receiveShadow = true;
    const pin = makePin(); board.add(mesh, pin);
    notes.push({ mesh, pin, x: wx(x), y: wy(y), w, h, rot: rot * Math.PI / 180, land: 0 });
  });
  // centre note "?"
  {
    const mat = new THREE.MeshStandardMaterial({ map: questionTexture(), roughness: 0.9, side: THREE.DoubleSide });
    const mesh = new THREE.Mesh(curledPlane(3.0, 3.0, 0.9), mat); mesh.castShadow = mesh.receiveShadow = true;
    const pin = makePin(); board.add(mesh, pin);
    center = { mesh, pin, x: wx(960), y: wy(545), w: 3.0, h: 3.0, rot: 2 * Math.PI / 180, land: 5.9, corners: [] };
    for (let k = 0; k < 4; k++) { const cp = makePin(); board.add(cp); center.corners.push(cp); }
  }
  // threads: every note to the "?", plus a ring between angular neighbours
  const threadMat = new THREE.MeshStandardMaterial({ color: 0xb3121c, roughness: 0.75 });
  const ang = notes.map((n, i) => [Math.atan2(n.y - center.y, n.x - center.x), i]).sort((a, b) => a[0] - b[0]).map((a) => a[1]);
  // spokes end on the corner pin of the "?" note that faces the note (threads never cross the "?")
  const cornerOff = [[-1.22, 1.22], [1.22, 1.22], [1.22, -1.22], [-1.22, -1.22]];
  notes.forEach((n) => { const k = n.y > center.y ? (n.x < center.x ? 0 : 1) : (n.x < center.x ? 3 : 2);
    const pseudo = { corner: k, x: center.x + cornerOff[k][0], y: center.y + cornerOff[k][1] };
    threads.push({ a: n, b: pseudo, start: () => Math.max(n.land, center.land) + 0.08 + 0.025 * Math.hypot(n.x - center.x, n.y - center.y) }); });
  ang.forEach((i, k) => { const j = ang[(k + 1) % ang.length]; const A = notes[i], Bn = notes[j];
    if (Math.hypot(A.x - Bn.x, A.y - Bn.y) < 7.5) threads.push({ a: A, b: Bn, start: () => Math.max(A.land, Bn.land) + 0.14 }); });
  for (const th of threads) { th.mesh = new THREE.Mesh(new THREE.BufferGeometry(), threadMat); th.mesh.castShadow = true; board.add(th.mesh); }

  // marker ring around the "?" (drawn on in "What's the prompt?")
  ringMat = new THREE.MeshStandardMaterial({ color: 0xff2a3a, emissive: 0x7a0010, roughness: 0.6, transparent: true });
  ring = new THREE.Mesh(new THREE.BufferGeometry(), ringMat); board.add(ring);
  // stamp
  stamp = new THREE.Mesh(new THREE.BoxGeometry(12.6, 2.7, 0.05), [
    new THREE.MeshStandardMaterial({ color: 0xe9d3c2 }), new THREE.MeshStandardMaterial({ color: 0xe9d3c2 }),
    new THREE.MeshStandardMaterial({ color: 0xe9d3c2 }), new THREE.MeshStandardMaterial({ color: 0xe9d3c2 }),
    new THREE.MeshStandardMaterial({ map: stampTexture(), roughness: 0.85 }), new THREE.MeshStandardMaterial({ color: 0xe9d3c2 })]);
  stamp.castShadow = true; board.add(stamp);
  room = buildRoom(board);
  // scene 6: the monitor shows a YouTube-style page (own hi-res plane over the screen)
  { const S = SCREEN; pageCv = document.createElement('canvas'); pageCv.width = 5120; pageCv.height = 2880;
    pageTex = new THREE.CanvasTexture(pageCv); pageTex.colorSpace = THREE.SRGBColorSpace; pageTex.anisotropy = 8;
    pageMesh = new THREE.Mesh(new THREE.PlaneGeometry(S.w, S.h), new THREE.MeshBasicMaterial({ map: pageTex, toneMapped: false }));
    pageMesh.position.set(S.x, S.y, S.z + 0.02); pageMesh.visible = false; board.add(pageMesh); }
  // Nutzer 08.11. (2): pull back -> "there is no magic prompt" -> dive done ON "ask" (inside the screen while he types)
  // -> close on the chat bar while it is typed -> fast swipe right (ref-seamless-11 f380-395) into the output
  const TC = B.video + 0.12;                                   // the swipe's cut
  T = { pull0: B.wrong + 0.5, pull1: B.prompt2 - 0.05, dive0: B.prompt2 - 0.05, fill: B.ask - 0.02,
        type0: B.ask + 0.08, type1: B.video - 0.12, swipe0: B.video - 0.12, cut: TC,
        enter: TC, video: TC, vid: TC - 0.35, grow0: B.and, grow1: B.slop - 0.02, slop: B.slop };
  plan();
  setupScene3(env, T.vid, T.cut);
  await setupScene4(env);
  await setupScene5(env);
  setupScene7(env); setupScene6(env); setupScene8(env);
  // warm up the smear buffer (its first use came out black)
  { const g = bufCtx(); g.fillStyle = '#000'; g.fillRect(0, 0, 4, 4); const tmp = document.createElement('canvas'); tmp.width = 4; tmp.height = 4; tmp.getContext('2d').drawImage(buf, 0, 0); }
}

const pinPos = (n) => new THREE.Vector3(n.x + Math.sin(-n.rot) * (n.h / 2 - 0.28), n.y + Math.cos(n.rot) * (n.h / 2 - 0.28), 0);

function placeNote(n, t, i) {
  // slap: comes from in front of the board, fast ease-in, then a short flutter of the paper
  const u = C.prog(t, n.land - 0.2, 0.2), e = C.easeInCubic(u);
  const fl = t > n.land ? Math.exp(-(t - n.land) / 0.07) * Math.sin((t - n.land) * 60) : 0;
  // blow-off (not for the centre note)
  const tb = 1e9, ub = Math.max(0, t - tb);
  const fallY = -0.5 * 30 * ub * ub, fallZ = 2.2 * ub, spin = (C.hash(i * 7.7) - 0.5) * 6 * ub;
  const vis = u > 0;
  n.mesh.visible = vis; n.pin.visible = vis && t > n.land - 0.02;
  if (!vis) return;
  const sx = (C.hash(i * 1.9 + 3) - 0.5) * 3, sy = 1.5 + C.hash(i * 2.3) * 1.5;
  n.mesh.position.set(C.lerp(n.x + sx, n.x, e), C.lerp(n.y + sy, n.y, e) + fallY, C.lerp(2.2, 0.03, e) + fallZ);
  n.mesh.rotation.set(fl * 0.08 - ub * 2.2, (1 - e) * 0.5, n.rot + (1 - e) * 0.6 + spin);
  // pin: pushed in right after the note lands; pops out first in the blow-off
  const pp = pinPos(n), pin = C.easeInQuad(C.prog(t, n.land - 0.02, 0.1));
  const pop = Math.max(0, t - (tb - 0.06));
  n.pin.position.set(pp.x + pop * 1.5, pp.y + 2 * pop - 0.5 * 30 * pop * pop, C.lerp(1.4, 0.0, pin) + 7 * pop);
  n.pin.rotation.set(0.12 + pop * 8, -0.1, 0);
  return pp;
}

function draw(ctx, t) {
  if (B6.and && t >= scene6().cut) { drawEntry7(ctx, t); return; }   // after the whip: scene 7 (2D)
  // ---- camera (Nutzer 08.11.): close on the notes first. Arrives with the megaphone's zoom-in momentum on the top-right
  // notes, tracks right -> left along the board while they land, settles on "@lena.edits: what's the prompt?" (ring),
  // only then pulls back and travels to the "?" in the centre - landing there just before "Wrong question".
  const dClose = 9.5, dWide = 20.15;
  const trk = C.easeInOutSine(C.prog(t, B.zoomEnd - 0.1, B.whats - 0.05 - (B.zoomEnd - 0.1)));
  const L = notes[0];
  let tx = C.lerp(5.4, L.x + 0.5, trk), ty = C.lerp(2.5, L.y - 0.15, trk);
  // Nutzer 08.11.: no still frame inside the opening bell - the board camera is already flying in before zoomEnd
  // (same exponential, C1-continuous at zoomEnd, saturating so it never leaves the room)
  const kz = Math.exp(-(t - B.zoomEnd) / 0.1), kk = t >= B.zoomEnd ? kz : 1 + 2 * (1 - Math.exp(-(kz - 1) / 2));
  let d = dClose * (1 + 0.25 * kk);
  d *= 1 - 0.10 * C.easeInOutSine(C.prog(t, B.whats - 0.1, 0.8));            // slow lean onto the circled note
  const rev = C.easeInOutCubic(C.prog(t, B.wrong - 0.68, 0.62));             // reveal: to the "?" and back out
  tx = C.lerp(tx, center.x, rev); ty = C.lerp(ty, center.y - 0.1, rev); d = C.lerp(d, dWide, rev);
  d *= 1 - 0.02 * C.prog(t, B.wrong, 0.5);
  const ui = t - (B.wrong - 0.10);
  const kick = ui > 0.13 ? Math.exp(-(ui - 0.13) / 0.08) * Math.cos((ui - 0.13) * 55) : 0;
  // board pose: seen slightly from the lower left (yaw -0.2, pitch -0.1)
  let pos = new THREE.Vector3(tx - Math.sin(0.2) * d, ty - Math.sin(0.1) * d + kick * 0.12, Math.cos(0.2) * d);
  let tgt = new THREE.Vector3(tx, ty + kick * 0.05, 0);
  // Nutzer 08.11.: after "Wrong question" pull back (slow) into the office, push slowly towards the PC while he types,
  // then dive into the screen (cubic ease-in, peak speed at the moment the screen fills the frame)
  const S = SCREEN;
  // Nutzer 08.11. (5): the dive flies STRAIGHT onto the prompt field. The camera always looks at the point P on the
  // screen; its sideways offset from P's axis (behind his left shoulder) dies out as (1-s)^2, so at the hand-over
  // there is neither sideways drift nor rotation. Distance follows a cubic ease-in in LOG space (even zoom feel),
  // hand-over at Z = ZH where the view lies inside the screen; the 2D zoom continues with the same log speed.
  const Pc = { x: BAR.x + 106, y: BAR.y + BAR.h / 2 - 3 };                                // canvas px of P
  const Pw = new THREE.Vector3(S.x - S.w / 2 + Pc.x / 1600 * S.w, S.y + S.h / 2 - Pc.y / 900 * S.h, S.z + 0.01);
  const D0 = 37, ZH = 1.8, DH = (S.h / 2 / Math.tan(15 * Math.PI / 180)) / ZH;
  const LAT = new THREE.Vector3(2.2, 4.6, 0);
  const PR = Pw.clone().add(new THREE.Vector3(0, 0, D0)).add(LAT), TR = Pw.clone();
  const u1 = C.easeInOutSine(C.prog(t, T.pull0, T.pull1 - T.pull0));
  pos.lerp(PR, u1); tgt.lerp(TR, u1);
  const s3 = C.prog(t, T.dive0, T.fill - T.dive0) ** 3;
  if (s3 > 0) {
    const d = D0 * Math.exp(-Math.log(D0 / DH) * s3);
    pos.copy(Pw).add(new THREE.Vector3(0, 0, d)).add(LAT.clone().multiplyScalar((1 - s3) ** 2)); tgt.copy(Pw);
  }
  // ---- scene 6 (Nutzer 09.11.): pull back OUT of the player into the office, then (ref-seamless1 14-17 s) swoop down onto
  // the title under the player: blend office camera -> page camera in log distance, perspective dip in the middle
  const s6 = t >= B6.and - 0.02;
  if (s6) {
    const U = S.h / 900, TAN = Math.tan(15 * Math.PI / 180);
    const wp = (u, v) => new THREE.Vector3(S.x - S.w / 2 + u * U, S.y + S.h / 2 - v * U, S.z + 0.02);
    const Sc = new THREE.Vector3(S.x, S.y, S.z + 0.02), A0 = wp(PL.x + PL.w / 2, PL.y + PL.h / 2), DF = PL.h * U / 2 / TAN;
    const p = C.easeInOutCubic(C.prog(t, B6.and - 0.02, 1.35));
    const creep = 1 - 0.05 * C.easeInOutSine(C.prog(t, B6.and + 1.1, 3.3));
    const E6 = window.E6 || { ax: -3, ay: -1, d: 42, lx: -14, ly: 6 };          // end framing: monitor big, figure right of it
    const dd = DF * Math.exp(Math.log(E6.d / DF) * p) * creep;
    const aimO = A0.clone().lerp(Sc.clone().add(new THREE.Vector3(E6.ax, E6.ay, 0)), p);
    const pl = Math.sqrt(p);                                                    // sideways + up early: never through his head/hands
    const posO = aimO.clone().add(new THREE.Vector3(E6.lx * pl, E6.ly * pl, dd));
    const w = C.easeInOutCubic(C.prog(t, scene6().sw0, scene6().land - scene6().sw0));
    if (w > 0) {
      const pc = pageCam(t), aimP = wp(pc.fx, pc.fy), dP = pc.H * U / 2 / TAN;
      const nP = new THREE.Vector3(Math.sin(pc.yaw) * Math.cos(pc.pitch), Math.sin(pc.pitch), Math.cos(pc.yaw) * Math.cos(pc.pitch));
      const vO = posO.clone().sub(aimO), dO = vO.length(), nO = vO.multiplyScalar(1 / dO);
      const n = nO.lerp(nP, w).add(new THREE.Vector3(0.05, 0.4, 0).multiplyScalar(Math.sin(Math.PI * w))).normalize();   // dip from ABOVE (clear of the desk props)
      const d = Math.exp(C.lerp(Math.log(dO), Math.log(dP), w));
      const aim = aimO.clone().lerp(aimP, w);
      pos.copy(aim).add(n.multiplyScalar(d)); tgt.copy(aim);
    } else { pos.copy(posO); tgt.copy(aimO); }
    cam6O.pos = posO; cam6O.aim = aimO;
  }
  if (pageMesh) pageMesh.visible = s6;
  camera.position.copy(pos); camera.lookAt(tgt);
  room.parts.fig.visible = pos.distanceTo(new THREE.Vector3(room.parts.fig.position.x, -9.2, 23)) > 3.8;
  T.r0 = 3 * Math.log(D0 / DH) / (T.fill - T.dive0); T.ZH = ZH; T.P = { x: 1.2 * Pc.x, y: 1.2 * Pc.y };
  // after the dive: the screen IS the frame (2D)
  if (t >= T.fill && !s6) { drawScreen2D(ctx, t); return; }
  if (s6) animateFigure(t); else if (t > T.pull0) { updateScreen(t); animateFigure(t); }

  // ---- centre note + notes
  const cp = placeNote(center, t, -1);
  const pins = notes.map((n, i) => placeNote(n, t, i));
  if (kick) for (const n of notes) n.mesh.position.z += Math.abs(kick) * 0.06;

  // ---- threads
  // corner pins of the "?" note
  const cOff = [[-1.22, 1.22], [1.22, 1.22], [1.22, -1.22], [-1.22, -1.22]];
  center.corners.forEach((cp, k) => { cp.visible = center.pin.visible; cp.position.set(center.x + cOff[k][0], center.y + cOff[k][1], center.pin.position.z); cp.rotation.set(0.1, 0.08 * (k - 1.5), 0); });
  center.pin.visible = false;
  const anchor = (n) => { const q = n.corner != null ? new THREE.Vector3(n.x, n.y, 0) : pinPos(n); q.z = 0.12; return q; };
  for (const th of threads) {
    const st = th.start(), p = C.easeOutCubic(C.prog(t, st, 0.35));
    const ia = notes.indexOf(th.a), ib = notes.indexOf(th.b);
    const tb = 1e9;
    const gone = C.easeInCubic(C.prog(t, tb - 0.05, 0.22));        // reels back towards its anchor and is gone
    const pp = p * (1 - gone);
    th.mesh.geometry.dispose();
    if (pp < 0.01) { th.mesh.geometry = new THREE.BufferGeometry(); continue; }
    th.mesh.geometry = threadGeometry(anchor(th.a), anchor(th.b), pp, 0.04 * gone);
  }

  // ---- marker ring around "@lena.edits: what's the prompt?"
  ring.geometry.dispose();
  const rp = C.easeInOutCubic(C.prog(t, B.whats - 0.02, 0.5)), rf = 1;
  if (rp > 0.01 && rf > 0) {
    const pts = [], N = 80, a0 = 2.4, sw = Math.PI * 2 * 1.08 * rp;
    for (let i = 0; i <= N; i++) { const a = a0 + sw * i / N, wob = 1 + 0.03 * Math.sin(a * 3 + 1) + 0.05 * (a - a0) / (Math.PI * 2);
      const ex = Math.cos(a) * (L.w / 2 + 0.45) * wob, ey = Math.sin(a) * (L.h / 2 + 0.5) * wob, cr = Math.cos(L.rot), sr = Math.sin(L.rot);
      pts.push(new THREE.Vector3(L.x + ex * cr - ey * sr, L.y + ex * sr + ey * cr, 0.45 + 0.03 * Math.sin(a * 2))); }
    ring.geometry = new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), 120, 0.06, 8, false); ringMat.opacity = rf;
  } else ring.geometry = new THREE.BufferGeometry();

  // ---- stamp: falls onto the board in front of the "?", flies off in the blow-off
  const su = t - (B.wrong - 0.10), pin = C.easeInCubic(C.prog(t, B.wrong - 0.10, 0.13));
  const out = 0;
  stamp.visible = su > 0 && out < 1;
  stamp.position.set(center.x + 0.2, center.y - 1.15 + out * 5, C.lerp(3.5, 0.55, pin) + out * 3);
  stamp.rotation.set(-0.05 - out * 0.8, 0.02, -0.02 + (1 - pin) * 0.15 + out * 0.4);

  if (s6) recurse6(ctx, t);
  renderer.render(scene, camera);
  const pc6 = s6 ? pageCam(t) : null;
  if (pc6 && pc6.pw > 0) {                 // whip pan: in-frame smear + scene 7's cream bleeding in from the right
    smeared(ctx, -pc6.vx * 1080 / pc6.H, (g) => g.drawImage(glCanvas, 0, 0, 1920, 1080));
    const a = 0.75 * C.easeInCubic(pc6.pw);
    const bg = ctx.createLinearGradient(1920, 0, 700, 0); bg.addColorStop(0, `rgba(239,230,214,${a})`); bg.addColorStop(1, 'rgba(239,230,214,0)');
    ctx.fillStyle = bg; ctx.fillRect(0, 0, 1920, 1080);
  } else ctx.drawImage(glCanvas, 0, 0, 1920, 1080);
  drawNoMagic(ctx, t);
}

// screen of scene 6 = the video itself: level 0 is the scene-5 frame, then the room is rendered into its own screen
// N times (no frame feedback -> every frame stays a pure function of t)
let buf6 = null;
// scene 7 enters from the right after the whip and brakes (two exponentials, as the earlier ref-seamless swipe)
function drawEntry7(ctx, t) {
  const u = t - scene6().cut, A = 900;
  const off = A * (0.55 * Math.exp(-u / 0.07) + 0.45 * Math.exp(-u / 0.3));
  const vx = -A * (0.55 / 0.07 * Math.exp(-u / 0.07) + 0.45 / 0.3 * Math.exp(-u / 0.3));
  const oy = whipY(t), vy = whipV(t);
  smeared2(ctx, vx, -vy, (g) => {
    g.fillStyle = '#efe6d6'; g.fillRect(0, 0, 1920, 1080);
    if (oy < 1080) { g.save(); g.translate(off, -oy); drawLayout7(g, t); g.restore(); }
    if (oy > GAP - 1080) { g.save(); g.translate(0, GAP - oy); drawThread(g, t); g.restore(); }
    const vg = g.createRadialGradient(960, 540, 400, 960, 540, 1200); vg.addColorStop(0, 'rgba(120,90,60,0)'); vg.addColorStop(1, 'rgba(120,90,60,0.22)');
    g.fillStyle = vg; g.fillRect(0, 0, 1920, 1080);
  });
}
function level0(ctx, t) {      // level 0 of the recursion: the scene-5 frame
  if (!buf6 || buf6.width !== ctx.canvas.width || buf6.height !== ctx.canvas.height) { buf6 = document.createElement('canvas'); buf6.width = ctx.canvas.width; buf6.height = ctx.canvas.height; }
  const g0 = buf6.getContext('2d'); g0.setTransform(1, 0, 0, 1, 0, 0); g0.clearRect(0, 0, buf6.width, buf6.height); g0.setTransform(ctx.getTransform());
  drawScene5(g0, t);
}
function paintPageTex(t, inner) {
  const pg = pageCv.getContext('2d'); pg.setTransform(pageCv.width / 1600, 0, 0, pageCv.width / 1600, 0, 0);
  paintPage(pg, t, inner); pageTex.needsUpdate = true;
}
function renderOffice6() {                 // the office as seen by the pull-back camera -> glCanvas
  const p0 = camera.position.clone(), q0 = camera.quaternion.clone();
  camera.position.copy(cam6O.pos); camera.lookAt(cam6O.aim);
  const fv = room.parts.fig.visible; room.parts.fig.visible = cam6O.pos.distanceTo(new THREE.Vector3(room.parts.fig.position.x, -9.2, 23)) > 3.8;
  renderer.render(scene, camera);
  camera.position.copy(p0); camera.quaternion.copy(q0); room.parts.fig.visible = fv;
}
function recurse6(ctx, t) {
  level0(ctx, t);
  paintPageTex(t, buf6); renderOffice6();
  paintPageTex(t, glCanvas);
}

function updateScreen(t) {
  const g = room.screenCanvas.getContext('2d');
  g.setTransform(1, 0, 0, 1, 0, 0); paintAll(g, t, false);
  room.screenTex.needsUpdate = true;
}
function animateFigure(t) {
  // typing: forearms bob in small alternating hits while the prompt is typed; head nods slightly
  const typing = t > T.type0 && t < T.type1;
  const { armL, armR, head } = room.parts;
  armL.rotation.x = 0.35 + (typing ? 0.06 * Math.max(0, Math.sin(t * 38)) : 0);
  armR.rotation.x = 0.35 + (typing ? 0.06 * Math.max(0, Math.sin(t * 38 + 2)) : 0);
  head.rotation.x = 0.04 * Math.sin(t * 2.1);
}
// ---------------------------------------------------------------- 2D phase inside the screen
// Nutzer 08.11. (4): the hand-over from the 3D dive must be invisible. The 3D camera ends exactly perpendicular in front
// of the screen at full-frame distance, its rotation has already settled (target weight 1-(1-s)^2), and the 2D zoom
// continues with the SAME log-zoom speed (r0) and brakes exponentially; the pan to the chat bar starts at zero
// speed (critically damped). The screen is painted as vectors straight into the frame (sharp at 4x).
// Swipe (ref-seamless-11 f380-395): the camera pans right - exit ease-in, peak at the cut; entry brakes two-exponential.
let buf = null;
function bufCtx() { if (!buf) { buf = document.createElement('canvas'); buf.width = 1920; buf.height = 1080; } const g = buf.getContext('2d'); g.setTransform(1, 0, 0, 1, 0, 0); g.globalAlpha = 1; g.clearRect(0, 0, 1920, 1080); return g; }
function paintAll(g, t, ext) {
  const r = paintScreen(g, t, T, ext);
  if (r) { const k = C.easeInOutCubic(C.prog(t, T.grow0, T.grow1 - T.grow0));
    paintSlop(g, C.lerp(r.x, 0, k), C.lerp(r.y, 0, k), C.lerp(r.w, 1600, k), C.lerp(r.h, 900, k), t - T.vid); }
}
// frame point (fx, fy) of the full-screen view (1920x1080 = whole screen) lands in the frame centre, scaled Z
function view(g, t, Z, fx, fy) {
  g.save(); g.translate(960, 540); g.scale(Z, Z); g.translate(-fx, -fy); g.scale(1.2, 1.2);
  paintAll(g, t, true); g.restore();
}
function smeared(ctx, vx, paint) {          // in-frame horizontal smear over one 240 fps sub-frame
  const len = Math.abs(vx) / 240;
  if (len < 3) { paint(ctx); return; }
  const g = bufCtx(); paint(g);
  const N = Math.max(2, Math.min(18, Math.ceil(len / 5)));
  for (let i = 0; i < N; i++) { ctx.globalAlpha = 1 / (i + 1); ctx.drawImage(buf, vx / 240 * (i / (N - 1) - 0.5), 0); }
  ctx.globalAlpha = 1;
}
function smeared2(ctx, vx, vy, paint) {     // smear along (vx, vy) px/s over one 240 fps sub-frame
  const len = Math.hypot(vx, vy) / 240;
  if (len < 3) { paint(ctx); return; }
  const g = bufCtx(); paint(g);
  const N = Math.max(2, Math.min(18, Math.ceil(len / 5)));
  for (let i = 0; i < N; i++) { const k = i / (N - 1) - 0.5; ctx.globalAlpha = 1 / (i + 1); ctx.drawImage(buf, vx / 240 * k, vy / 240 * k); }
  ctx.globalAlpha = 1;
}
const ZBAR = 4.6;
const slopOff = (t) => { const u = t - T.cut, A = 820; return A * (0.55 * Math.exp(-u / 0.07) + 0.45 * Math.exp(-u / 0.3)); };
const slopZ = (t) => 1.04 + 0.06 * C.easeOutCubic(C.prog(t, T.cut, 1.4));
function drawScreen2D(ctx, t) {
  if (t >= scene5Start()) { drawScene5(ctx, t); return; }
  if (t >= scene4Start()) { drawScene4(ctx, t, { z: slopZ, off: slopOff }); return; }
  if (t >= scene3Start()) { drawScene3(ctx, t, { z: slopZ, off: slopOff }); return; }
  if (t < T.cut) {
    const u = t - T.fill, L = Math.log(ZBAR / T.ZH), tau = L / T.r0, e = Math.exp(-u / tau);
    const creep = 1 + 0.07 * C.easeInOutSine(C.prog(t, T.type0, T.type1 - T.type0));
    const Z = T.ZH * Math.exp(L * (1 - e)) * creep;
    let fx = T.P.x, fy = T.P.y;
    // Nutzer 08.11. (6): the camera travels WITH the typed text. Cursor speed is linear (chars/s), so the follow is
    // linear too, eased in from rest over the first 0.35 s, and NOT stopped at the last char: it keeps the typing
    // speed and the swipe accelerates on top of it (no velocity dip between typing and swipe).
    if (T.cur0 === undefined) { const sg = room.screenCanvas.getContext('2d'); T.cur0 = 1.2 * promptCursorC(sg, 0); T.cur1 = 1.2 * promptCursorC(sg, 27); }
    const tdur = T.type1 - T.type0, vcur = 0.85 * (T.cur1 - T.cur0) / tdur;              // view px / s
    const ut = Math.max(0, t - T.type0), ramp = C.easeInOutSine(C.prog(t, T.type0, 0.35));
    fx += vcur * ut * ramp;
    // swipe exit: the camera pans right, cubic ease-in, peak speed at the cut
    const D = 680, dur = T.cut - T.swipe0, p = C.prog(t, T.swipe0, dur);
    fx += D * p ** 3 / Z; const vx = -3 * D * p * p / dur - (t > T.type0 ? vcur * Z * ramp : 0);
    smeared(ctx, vx, (g) => view(g, t, Z, fx, fy));
  } else {
    // next scene = the slop video, full frame, enters from the right and brakes (ref-seamless two-exponential)
    const u = t - T.cut, A = 820;
    const off = A * (0.55 * Math.exp(-u / 0.07) + 0.45 * Math.exp(-u / 0.3));
    const vx = -A * (0.55 / 0.07 * Math.exp(-u / 0.07) + 0.45 / 0.3 * Math.exp(-u / 0.3));
    const z2 = 1.04 + 0.06 * C.easeOutCubic(C.prog(t, T.cut, 1.4));
    smeared(ctx, vx, (g) => {
      g.save(); g.translate(960 + off, 540); g.scale(z2, z2);
      paintSlop(g, -960, -540, 1920, 1080, t - T.vid);
      const eg = g.createLinearGradient(0, -540, 0, 540); eg.addColorStop(0, '#6a3df0'); eg.addColorStop(1, '#4a7cec'); g.fillStyle = eg; g.fillRect(-960 - 2400, -540, 2401, 1080);   // the clip's colour continues past its left edge
      g.restore();
    });
  }
  const u = t - T.slop;
  if (u > 0) {
    const p = Math.min(1, u / 0.12), s = p < 1 ? C.lerp(1.8, 1, C.easeInCubic(p)) : 1;
    ctx.save(); ctx.translate(960, 850); ctx.rotate(-0.06); ctx.scale(s, s);
    ctx.font = '400 260px "Anton"'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
    ctx.shadowColor = 'rgba(0,0,0,0.5)'; ctx.shadowBlur = 30; ctx.shadowOffsetY = 12;
    ctx.fillStyle = '#ff3b4e'; ctx.globalAlpha = Math.min(1, u / 0.04); ctx.fillText('SLOP.', 0, 0); ctx.restore();
  }
}

// ---------------------------------------------------------------- "there is NO MAGIC prompt" (a 3D-world creator look)
// small white sans words pop in on their beats; NO = teal pixel "00" flash -> red condensed + pixel debris;
// MAGIC = letters drop in staggered, tilted, settle with a small overshoot; PROMPT = glowing teal card;
// the block leaves as a pixel dissolve when the dive starts to pick up speed.
let txt = null;
const NM_RED = '#ff2b3a', NM_TEAL = '#35e6cf';
const NM = { x: 110, y: 250 };                      // layout anchor (top-left of "There is")
function drawNoMagic(ctx, t) {
  const t0 = B.there - 0.04, tOut = B.prompt2 + 0.32, outDur = 0.18;
  if (t < t0 || t > tOut + outDur) return;
  if (!txt) { txt = document.createElement('canvas'); txt.width = 1920; txt.height = 1080; }
  const g = txt.getContext('2d'); g.clearRect(0, 0, 1920, 1080);
  g.textBaseline = 'alphabetic'; g.textAlign = 'left';
  // soft dark scrim behind the block (a 3D-world creator's words sit on dark, defocused ground); fades with the words
  const sa = 0.62 * C.easeOutCubic(C.prog(t, t0, 0.25)) * (1 - C.prog(t, tOut, outDur));
  const sg = ctx.createRadialGradient(NM.x + 230, NM.y + 230, 40, NM.x + 230, NM.y + 230, 620);
  sg.addColorStop(0, `rgba(8,5,4,${sa})`); sg.addColorStop(1, 'rgba(8,5,4,0)');
  ctx.fillStyle = sg; ctx.fillRect(0, 0, 1920, 1080);
  const shadow = () => { g.shadowColor = 'rgba(0,0,0,0.55)'; g.shadowBlur = 18; g.shadowOffsetY = 6; };
  const noShadow = () => { g.shadowColor = 'transparent'; g.shadowBlur = 0; g.shadowOffsetY = 0; };
  // "There is"
  g.font = '600 64px "InterSB"';
  const word = (w, x, y, at) => { const u = t - at; if (u < 0) return; const a = Math.min(1, u / 0.07);
    g.globalAlpha = a; shadow(); g.fillStyle = '#ffffff'; g.fillText(w, x, y + 14 * (1 - C.easeOutCubic(a))); g.globalAlpha = 1; };
  word('There', NM.x, NM.y, B.there - 0.04);
  word('is', NM.x + g.measureText('There ').width, NM.y, B.is - 0.04);
  // "NO"
  const uNo = t - (B.no - 0.04), noX = NM.x - 6, noY = NM.y + 225;
  if (uNo >= 0) {
    // Nutzer 08.11. (6): no teal "00" glitch frame any more - the red NO slams in directly
    { const s = C.lerp(1.14, 1, C.easeOutCubic(C.prog(uNo, 0, 0.12)));
      g.save(); g.translate(noX, noY); g.scale(s, s); shadow(); g.font = '400 250px "Anton"'; g.fillStyle = NM_RED; g.fillText('NO', 0, 0); g.restore(); }
    // pixel debris flying off the word
    noShadow();
    for (let i = 0; i < 16; i++) { const v = C.prog(uNo, 0.03, 0.4); if (v <= 0 || v >= 1) break;
      const a = C.hash(i * 4.1) * 6.283, r = (60 + 220 * C.hash(i * 2.7)) * C.easeOutCubic(v), sz = 8 + 12 * C.hash(i * 9.3);
      g.globalAlpha = 1 - v; g.fillStyle = i % 3 ? NM_TEAL : '#ffffff';
      g.fillRect(noX + 120 + Math.cos(a) * r, noY - 110 + Math.sin(a) * r * 0.7, sz, sz); }
    g.globalAlpha = 1;
  }
  // "MAGIC" - letters drop in one after another, tilted, settle with ~5 % overshoot
  g.font = '400 190px "Anton"';
  let lx = NM.x - 2; const my = NM.y + 420;
  [...'MAGIC'].forEach((ch, i) => {
    const w = g.measureText(ch).width, u = t - (B.magic - 0.04 + i * 0.035);
    if (u >= 0) {
      const p = C.prog(u, 0, 0.13), e = C.easeOutCubic(p), settle = u > 0.13 ? Math.exp(-(u - 0.13) / 0.06) * Math.sin((u - 0.13) * 40) : 0;
      const rot0 = (C.hash(i * 3.9) - 0.5) * 0.6;
      g.save(); g.translate(lx + w / 2, my - 70 * (1 - e) + 6 * settle); g.rotate(rot0 * (1 - e) + 0.03 * settle);
      g.globalAlpha = Math.min(1, u / 0.04); shadow(); g.fillStyle = NM_RED; g.fillText(ch, -w / 2, 0); g.restore(); g.globalAlpha = 1;
    }
    lx += w + 2;
  });
  // PROMPT card (teal, glowing) to the left of the block, slams in on "prompt"
  const uP = t - (B.prompt2 - 0.04);
  if (uP >= 0) {
    const e = C.prog(uP, 0, 0.12), s = e < 1 ? C.lerp(1.4, 1, C.easeInCubic(e)) : 1 + 0.04 * Math.exp(-(uP - 0.12) / 0.06) * Math.sin((uP - 0.12) * 45);
    g.save(); g.translate(NM.x + 168, NM.y + 535); g.rotate(-0.05); g.scale(s, s); g.globalAlpha = Math.min(1, uP / 0.04);
    g.shadowColor = NM_TEAL; g.shadowBlur = 40; g.strokeStyle = NM_TEAL; g.lineWidth = 10; g.fillStyle = 'rgba(16,70,66,0.82)';
    g.beginPath(); g.roundRect(-160, -80, 320, 160, 16); g.fill(); g.stroke();
    noShadow(); g.fillStyle = '#bff7ee'; g.font = '400 46px "DepartureMono"'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText('PROMPT', 0, 4);
    g.restore(); g.globalAlpha = 1; g.textAlign = 'left'; g.textBaseline = 'alphabetic';
  }
  noShadow();
  // out: pixel dissolve (cells vanish in random order, the remaining ones drift up a little)
  const po = C.prog(t, tOut, outDur);
  if (po <= 0) { ctx.drawImage(txt, 0, 0); return; }
  const cs = 22;
  for (let y = 0; y < 1080; y += cs) for (let x = 0; x < 1100; x += cs) {
    const h = C.hash(x * 0.37 + y * 1.91);
    if (h < po) continue;
    const near = Math.max(0, 1 - (h - po) / 0.25);
    ctx.drawImage(txt, x, y, cs, cs, x + (C.hash(x + y) - 0.5) * 30 * near, y - 40 * near * po, cs, cs);
  }
}

window.Vox = { setup, draw };
window.dispatchEvent(new Event('vox-ready'));
