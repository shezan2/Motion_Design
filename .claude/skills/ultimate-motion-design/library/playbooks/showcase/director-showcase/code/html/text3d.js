/* "There is NO MAGIC prompt" as real 3D text in the office (Nutzer 08.11. (4): left side, not cleanly stacked, 3D).
 * Extruded words (Inter SemiBold / Anton / DepartureMono via TTFLoader) float left of the desk, staggered in depth
 * and turned towards the camera so the extrusion shows. a 3D-world creator's beats: words pop in on the VO, NO flashes as a
 * teal pixel "00" then turns red and throws voxel debris, MAGIC drops in letter by letter and settles, PROMPT is a
 * glowing teal card. The block does not fade out: the dive flies past it (it sits left of the camera path).
 */
import * as THREE from 'three';
import { TTFLoader } from './lib/addons/loaders/TTFLoader.js';
import { Font } from './lib/addons/loaders/FontLoader.js';
import { TextGeometry } from './lib/addons/geometries/TextGeometry.js';

const load = (url) => new Promise((res, rej) => new TTFLoader().load(url, (j) => res(new Font(j)), undefined, rej));
let G = null, P = {};
const mat = (c, e, ei, rough = 0.45) => new THREE.MeshStandardMaterial({ color: c, emissive: e, emissiveIntensity: ei, roughness: rough, metalness: 0.05 });

function word(txt, font, size, depth, front, side, pivot = 'left') {
  const g = new TextGeometry(txt, { font, size, depth, curveSegments: 8, bevelEnabled: true, bevelThickness: depth * 0.1, bevelSize: size * 0.012, bevelSegments: 2 });
  g.computeBoundingBox(); const bb = g.boundingBox;
  // pivot at the baseline: left end or centre (letters rotate about their own centre)
  g.translate(pivot === 'center' ? -(bb.min.x + bb.max.x) / 2 : -bb.min.x, 0, -depth / 2);
  const m = new THREE.Mesh(g, [front, side]); m.castShadow = true;
  m.userData.w = bb.max.x - bb.min.x;
  return m;
}

export async function buildNoMagic(scene) {
  const [inter, anton, mono] = await Promise.all([load('fonts/Inter-SemiBold.ttf'), load('fonts/Anton-Regular.ttf'), load('fonts/DepartureMono-Regular.otf')]);
  G = new THREE.Group(); scene.add(G);
  const whiteF = mat(0xffffff, 0xffffff, 0.6), whiteS = mat(0x8d8d96, 0x000000, 0, 0.7);
  const redF = mat(0xe8101f, 0xff0018, 0.7), redS = mat(0x6e0a12, 0x2a0004, 0.4, 0.7);
  const tealF = mat(0x5ff5e0, 0x35e6cf, 1.2), tealS = mat(0x0e5b54, 0x0a3a36, 0.5, 0.7);
  // layout (group local units; group sits left of the desk, turned to the camera)
  P.there = word('There', inter, 0.62, 0.16, whiteF, whiteS); P.there.position.set(0.1, 3.25, -0.3);
  P.is = word('is', inter, 0.62, 0.16, whiteF, whiteS); P.is.position.set(P.there.userData.w + 0.32, 3.25, -0.3);
  P.no = word('NO', anton, 2.35, 0.55, redF, redS); P.no.position.set(-0.15, 0.15, 0.35);
  P.zero = word('00', mono, 2.0, 0.3, tealF, tealS); P.zero.position.set(-0.1, 0.25, 0.35);
  P.letters = []; let lx = 0.05;
  for (const ch of 'MAGIC') { const m = word(ch, anton, 1.8, 0.5, redF, redS, 'center'); const w = m.userData.w;
    m.userData.x = lx + w / 2; lx += w + 0.06; P.letters.push(m); }
  P.letters.forEach((m) => { m.position.set(m.userData.x + 0.35, -2.05, 0.9); });
  // PROMPT card (right of the words, a step back, tilted)
  const card = new THREE.Group();
  card.add(new THREE.Mesh(new THREE.BoxGeometry(3.5, 1.55, 0.22), mat(0x0d3a36, 0x06302c, 0.6, 0.6)));
  const edge = mat(0x7ffbe9, 0x35e6cf, 2.2);
  for (const [w, h, x, y] of [[3.62, 0.12, 0, 0.78], [3.62, 0.12, 0, -0.78], [0.12, 1.66, -1.75, 0], [0.12, 1.66, 1.75, 0]]) {
    const b = new THREE.Mesh(new THREE.BoxGeometry(w, h, 0.3), edge); b.position.set(x, y, 0.02); card.add(b); }
  const pt = word('PROMPT', mono, 0.46, 0.06, mat(0xd8fff8, 0x9ff7ea, 1.0), tealS, 'center'); pt.position.set(0, -0.2, 0.14); card.add(pt);
  const glow = new THREE.PointLight(0x35e6cf, 18, 9, 2); glow.position.set(0, 0, 1.2); card.add(glow);
  card.position.set(4.7, 0.9, -0.9); card.rotation.set(0.05, -0.22, -0.07); P.card = card; P.cardGlow = glow;
  // voxel debris for NO
  P.debris = [];
  for (let i = 0; i < 14; i++) { const c = new THREE.Mesh(new THREE.BoxGeometry(0.16, 0.16, 0.16), i % 3 ? tealF : whiteF); P.debris.push(c); G.add(c); }
  G.add(P.there, P.is, P.no, P.zero, card, ...P.letters);
  // a little warm key so the extrusion reads in the dark room
  const key = new THREE.PointLight(0xffe6d6, 35, 16, 2); key.position.set(2.5, 2.5, 5); G.add(key);
  // placement: left of the desk, between the camera's pull-back pose and the screen, turned to the camera
  G.position.set(-8.3, -7.4, 27.5); G.rotation.set(0.04, 0.5, 0.03); G.scale.setScalar(0.85);
  G.visible = false;
}

const hash = (n) => { const s = Math.sin(n * 127.1) * 43758.5453; return s - Math.floor(s); };
const spring = (u, tau = 0.05, w = 26) => (u <= 0 ? 0 : 1 - Math.exp(-u / tau) * Math.cos(u * w));     // ~6 % overshoot, settles
const clamp01 = (x) => Math.max(0, Math.min(1, x));

export function updateNoMagic(t, B, tEnd) {
  if (!G) return;
  G.visible = t > B.there - 0.06 && t < tEnd;
  if (!G.visible) return;
  const pop = (m, at, base = 1) => { const u = t - at; m.visible = u > 0; const s = spring(u); m.scale.setScalar(Math.max(0.001, s) * base);
    m.userData.y0 ??= m.position.y; m.position.y = m.userData.y0 - 0.35 * (1 - clamp01(u / 0.12)); };
  pop(P.there, B.there - 0.04); pop(P.is, B.is - 0.04);
  // NO: teal pixel "00" for 2 frames, then red NO slams (scale from 1.25) + debris
  const uNo = t - (B.no - 0.04);
  P.zero.visible = uNo > 0 && uNo < 0.07;
  P.no.visible = uNo >= 0.07;
  if (P.no.visible) { const e = clamp01((uNo - 0.07) / 0.1); P.no.scale.setScalar(1 + 0.25 * (1 - e) ** 3 + 0.04 * Math.exp(-(uNo - 0.17) / 0.05) * Math.sin(Math.max(0, uNo - 0.17) * 40)); }
  P.debris.forEach((c, i) => { const v = clamp01((uNo - 0.03) / 0.45); c.visible = v > 0 && v < 1;
    if (!c.visible) return; const a = hash(i * 4.1) * 6.283, r = (0.6 + 2.4 * hash(i * 2.7)) * (1 - (1 - v) ** 3);
    c.position.set(1.4 + Math.cos(a) * r, 1.1 + Math.sin(a) * r * 0.8 - 1.2 * v * v, 0.4 + (hash(i * 8.3) - 0.3) * 1.6 * v);
    c.rotation.set(v * 6 * hash(i), v * 5, 0); c.scale.setScalar(1 - v * 0.8); });
  // MAGIC: letters drop in one after another, tilted, land straight with a small settle
  P.letters.forEach((m, i) => { const u = t - (B.magic - 0.04 + i * 0.035); m.visible = u > 0; if (!m.visible) return;
    const e = 1 - (1 - clamp01(u / 0.13)) ** 3, st = u > 0.13 ? Math.exp(-(u - 0.13) / 0.06) * Math.sin((u - 0.13) * 40) : 0;
    m.position.y = -2.05 + 1.6 * (1 - e) - 0.08 * st; m.rotation.set(-0.9 * (1 - e), 0, (hash(i * 3.9) - 0.5) * 0.7 * (1 - e) + 0.03 * st); });
  // PROMPT card slams in from 1.4x, settles
  const uP = t - (B.prompt2 - 0.04); P.card.visible = uP > 0;
  if (P.card.visible) { const e = clamp01(uP / 0.12); P.card.scale.setScalar(e < 1 ? 1 + 0.4 * (1 - e) ** 3 : 1 + 0.04 * Math.exp(-(uP - 0.12) / 0.06) * Math.sin((uP - 0.12) * 45));
    P.cardGlow.intensity = 18 * Math.min(1, uP / 0.08); }
  // the whole block breathes forward a touch while it stands (keeps it alive, no idle wobble)
  G.position.z = 27.5 + 0.6 * clamp01((t - B.there) / 1.6);
}
