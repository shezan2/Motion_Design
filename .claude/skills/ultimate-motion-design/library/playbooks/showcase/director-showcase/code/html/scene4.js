/* Scene 4 (24.2-33.0 s): "So I wrote my directing down as a skill. Script, storyboard, animation, captions, sound.
 * A whole crew in one file."
 *   So        the clapperboard turns about its vertical axis; edge-on it IS the 3D cartridge (same studio, same size),
 *             which keeps turning and faces us: SKILL.md / director (readable on "directing")
 *   down..    the cartridge falls into the Gameboy while the camera orbits from behind to the front (slow-fast-slow)
 *   skill     CLICK: impact dip + settle, power LED, the screen boots
 *   script    the camera dives straight into the LCD (log zoom, s^3, peak speed at the hand-over) -> 2D world
 *   crew      one card morphs per word: script page -> storyboard grid -> graph editor -> caption -> waveform
 *   whole crew  slow zoom-out: five crew cards in a row
 *   one file  the cards fly into a SKILL.md file; it punches on "file"
 * Pure function of t.
 */
import * as THREE from 'three';
import { buildGameboy } from './gameboy.js';
import { drawScene3, applyCam3, studioBg, flipEdge, FLIP_D } from './scene3.js';
import { RoomEnvironment } from './lib/addons/environments/RoomEnvironment.js';
const C = window.Curves;
const cl = (x) => Math.max(0, Math.min(1, x)), lerp = (a, b, k) => a + (b - a) * k;
const sine = (u) => C.easeInOutSine(cl(u)), ocub = (u) => C.easeOutCubic(cl(u)), ecub = (u) => C.easeInOutCubic(cl(u));
const settle = (u, tau = 0.06, w = 34) => (u <= 0 ? 0 : Math.exp(-u / tau) * Math.sin(u * w));
const W = 1920, H = 1080;
const CREAM = '#efe6d6', INK = '#2a211c', CORAL = '#e4474f', TEAL = '#3fd3c0', MUST = '#e8b04a', DARK = '#1b1512';

let R, S, CAM, G, gl, B = {}, T4 = {}, env3 = null;
const tmpV = new THREE.Vector3();

export async function setupScene4(env) {
  const b = (id) => env.beat(id);
  B = { so: b('w060_so'), directing: b('w064_directing'), down: b('w065_down'), skill: b('w068_skill'), script: b('w069_script'),
        board: b('w070_storyboard'), anim: b('w071_animation'), capt: b('w072_captions'), sound: b('w073_sound'),
        a: b('w074_a'), whole: b('w075_whole'), crew: b('w076_crew'), in: b('w077_in'), one: b('w078_one'), file: b('w079_file') };
  T4 = { edge: flipEdge(), orbit0: B.down - 0.1, orbit1: B.skill + 0.24, dive0: B.skill + 0.04, hand: B.script + 0.53 };
  gl = document.createElement('canvas');
  R = new THREE.WebGLRenderer({ canvas: gl, antialias: true, alpha: true, preserveDrawingBuffer: true });
  R.setPixelRatio(1); R.setSize(env.width, env.height, false); R.setClearColor(0x000000, 0);
  R.outputColorSpace = THREE.SRGBColorSpace; R.toneMapping = THREE.ACESFilmicToneMapping; R.toneMappingExposure = 1.05;
  S = new THREE.Scene(); CAM = new THREE.PerspectiveCamera(30, W / H, 0.01, 100);
  const pm = new THREE.PMREMGenerator(R); S.environment = pm.fromScene(new RoomEnvironment(), 0.04).texture; S.environmentIntensity = 0.55;
  const key = new THREE.DirectionalLight(0xffd2a8, 2.4); key.position.set(-1.5, 3, 2.5); S.add(key);           // warm top-front
  const back = new THREE.DirectionalLight(0xffc89a, 2.0); back.position.set(0.8, 2.5, -3); S.add(back);          // the label side
  const rim = new THREE.DirectionalLight(0xbfd6ff, 1.2); rim.position.set(3, 1.2, -1); S.add(rim);
  S.add(new THREE.HemisphereLight(0xffe2c4, 0x2a140a, 0.5));
  G = await buildGameboy(); S.add(G.root); S.add(G.cartG);
  G.root.updateMatrixWorld(true);
  T4.cartRestW = new THREE.Matrix4().multiplyMatrices(G.root.matrixWorld, G.cartRest);
  T4.cartPos = new THREE.Vector3().setFromMatrixPosition(T4.cartRestW);
  T4.cartH = G.cartSize.y;
  T4.RAISE = 0.95;
  // camera numbers
  const tanV = Math.tan(15 * Math.PI / 180), tanH = tanV * W / H;
  T4.DH = (G.lcdW / 2) / tanH;                        // inner LCD exactly frame-wide
  T4.D0 = 2.75;                                      // whole Gameboy in frame at the end of the orbit
  T4.dB = T4.cartH * H / 640 / (2 * tanV);  // cartridge as tall as the slate was
  T4.r0 = 3 * Math.log(T4.D0 / T4.DH) / (T4.hand - T4.dive0);
  env3 = env;
}
export const scene4Start = () => B.so;
export const S4 = () => ({ R, S, CAM, G, B, T4, W, H });

// ================================================================ 2D crew world (1920 x G.WH), painted into the LCD AND full frame
const rr = (g, x, y, w, h, r) => { g.beginPath(); g.roundRect(x, y, w, h, Math.max(0, Math.min(r, w / 2, h / 2))); };
const KINDS = ['script', 'board', 'anim', 'capt', 'sound'];
const TITLES = { script: 'SCRIPT', board: 'STORYBOARD', anim: 'ANIMATION', capt: 'CAPTIONS', sound: 'SOUND' };
const SIZE = { script: [540, 660], board: [880, 540], anim: [900, 540], capt: [1040, 300], sound: [1040, 360] };
const LIGHT = { script: true, board: true, anim: false, capt: false, sound: false };
const SCRIPT_LINES = [['INT. STUDIO - NIGHT', 1], ['', 0], ['A blank prompt blinks.', 0], ['Nobody knows what', 0], ['"good" means.', 0], ['', 0], ['DIRECTOR (V.O.)', 1], ['Cut on the beat.', 0]];

export function art(g, kind, x, y, w, h, u, t, mini) {
  // u = seconds since this station appeared (drives its entry); mini = small crew card (static, complete)
  const k = mini ? 1e3 : u;
  const light = LIGHT[kind];
  g.save(); rr(g, x, y, w, h, 18); g.fillStyle = light ? CREAM : DARK; g.fill(); g.clip();
  if (kind === 'script') {
    const s = Math.min(w / 540, h / 660);
    g.translate(x + 46 * s, y + 70 * s); g.scale(s, s);
    g.fillStyle = CORAL; g.font = '400 30px "DepartureMono"'; g.fillText('SCRIPT.md', 0, 0); g.fillRect(0, 14, 180, 4);
    let chars = k * 38;                                                         // typing speed
    SCRIPT_LINES.forEach(([ln, bold], i) => { const y0 = 80 + i * 56; if (!ln) return; const n = Math.max(0, Math.min(ln.length, Math.floor(chars))); chars -= ln.length + 4;
      g.fillStyle = bold ? INK : '#5a4c42'; g.font = `${bold ? 700 : 400} 30px "DepartureMono"`; g.fillText(ln.slice(0, n), bold ? 0 : 40, y0);
      if (n > 0 && n < ln.length && !mini) { g.fillStyle = CORAL; g.fillRect((bold ? 0 : 40) + g.measureText(ln.slice(0, n)).width + 4, y0 - 24, 14, 30); } });
  } else if (kind === 'board') {
    const cols = 3, rows = 2, pad = w * 0.045, gw = (w - pad * (cols + 1)) / cols, gh = (h - pad * (rows + 1)) / rows;
    for (let i = 0; i < 6; i++) { const c = i % cols, r = Math.floor(i / cols), px = x + pad + c * (gw + pad), py = y + pad + r * (gh + pad);
      const e = mini ? 1 : ocub((k - i * 0.06) / 0.22), sc = 0.7 + 0.3 * e + 0.04 * settle(k - i * 0.06 - 0.22); if (e <= 0) continue;
      g.save(); g.globalAlpha = e; g.translate(px + gw / 2, py + gh / 2); g.scale(sc, sc); g.translate(-gw / 2, -gh / 2);
      g.fillStyle = '#fbf6ec'; rr(g, 0, 0, gw, gh, 8); g.fill(); g.strokeStyle = INK; g.lineWidth = Math.max(1.5, w / 300); rr(g, 0, 0, gw, gh, 8); g.stroke();
      // sketch: a different simple shot per panel
      g.strokeStyle = INK; g.fillStyle = [CORAL, TEAL, MUST, CORAL, TEAL, MUST][i]; g.lineWidth = Math.max(1.5, w / 260); g.lineCap = 'round';
      const cx = gw / 2, cy = gh / 2, q = Math.min(gw, gh);
      if (i === 0) { g.beginPath(); g.arc(cx, cy - q * 0.1, q * 0.16, 0, 7); g.fill(); g.beginPath(); g.moveTo(cx - q * 0.3, cy + q * 0.4); g.quadraticCurveTo(cx, cy, cx + q * 0.3, cy + q * 0.4); g.stroke(); }
      if (i === 1) { g.fillRect(cx - q * 0.38, cy - q * 0.22, q * 0.76, q * 0.42); g.strokeRect(cx - q * 0.38, cy - q * 0.22, q * 0.76, q * 0.42); }
      if (i === 2) { g.beginPath(); g.moveTo(cx - q * 0.35, cy); g.lineTo(cx + q * 0.3, cy); g.moveTo(cx + q * 0.15, cy - q * 0.14); g.lineTo(cx + q * 0.3, cy); g.lineTo(cx + q * 0.15, cy + q * 0.14); g.stroke(); }
      if (i === 3) { g.beginPath(); g.arc(cx, cy, q * 0.28, 0, 7); g.stroke(); g.beginPath(); g.arc(cx, cy, q * 0.1, 0, 7); g.fill(); }
      if (i === 4) { for (let j = 0; j < 3; j++) { g.fillRect(cx - q * 0.36 + j * q * 0.26, cy + q * 0.2 - j * q * 0.14, q * 0.2, q * 0.14 + j * q * 0.14); } }
      if (i === 5) { g.font = `400 ${q * 0.3}px "Marker"`; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillStyle = INK; g.fillText('CUT!', cx, cy); g.textAlign = 'left'; g.textBaseline = 'alphabetic'; }
      g.fillStyle = INK; g.font = `400 ${Math.max(10, q * 0.1)}px "DepartureMono"`; g.fillText(`0${i + 1}`, q * 0.06, q * 0.14);
      g.restore(); }
  } else if (kind === 'anim') {
    g.strokeStyle = 'rgba(255,255,255,0.06)'; g.lineWidth = 1; for (let gx = x; gx < x + w; gx += w / 12) { g.beginPath(); g.moveTo(gx, y); g.lineTo(gx, y + h); g.stroke(); }
    for (let gy = y; gy < y + h; gy += h / 7) { g.beginPath(); g.moveTo(x, gy); g.lineTo(x + w, gy); g.stroke(); }
    const P = [[0.08, 0.8], [0.3, 0.75], [0.48, 0.22], [0.7, 0.3], [0.92, 0.26]].map(([a, bb]) => [x + a * w, y + bb * h]);
    const drawP = mini ? 1 : ocub(k / 0.45);
    g.save(); g.beginPath(); g.rect(x, y, w * (0.04 + 0.96 * drawP), h); g.clip();
    g.strokeStyle = CORAL; g.lineWidth = Math.max(2, w / 160); g.beginPath(); g.moveTo(P[0][0], P[0][1]);
    for (let i = 1; i < P.length; i++) { const [x0, y0] = P[i - 1], [x1, y1] = P[i], mx = (x1 - x0) * 0.45; g.bezierCurveTo(x0 + mx, y0, x1 - mx, y1, x1, y1); }
    g.stroke(); g.restore();
    P.forEach(([px, py], i) => { const e = mini ? 1 : ocub((k - i * 0.07) / 0.18); if (e <= 0) return; const s = Math.max(6, w / 70) * (e + 0.25 * settle(k - i * 0.07 - 0.18));
      g.save(); g.translate(px, py); g.rotate(Math.PI / 4); g.fillStyle = i === 2 ? TEAL : '#f4efe6'; g.fillRect(-s / 2, -s / 2, s, s); g.restore();
      if (!mini && i > 0 && i < 4) { g.strokeStyle = 'rgba(244,239,230,0.45)'; g.lineWidth = 1.5; g.beginPath(); g.moveTo(px - w * 0.07, py); g.lineTo(px + w * 0.07, py); g.stroke(); } });
    if (!mini) { const p = ((t * 0.55) % 1), seg = Math.min(3, Math.floor(p * 4)), f = p * 4 - seg; const [x0, y0] = P[seg], [x1, y1] = P[seg + 1], mx = (x1 - x0) * 0.45;
      const bz = (a, b2, c2, d, s2) => (1 - s2) ** 3 * a + 3 * (1 - s2) ** 2 * s2 * b2 + 3 * (1 - s2) * s2 * s2 * c2 + s2 ** 3 * d;
      const dx = bz(x0, x0 + mx, x1 - mx, x1, f), dy = bz(y0, y0, y1, y1, f);
      g.fillStyle = TEAL; g.globalAlpha = cl((k - 0.4) / 0.15); g.beginPath(); g.arc(dx, dy, w / 70, 0, 7); g.fill(); g.globalAlpha = 1;
      g.fillStyle = 'rgba(63,211,192,0.6)'; g.fillRect(dx - 1, y, 2, h); }
  } else if (kind === 'capt') {
    const words = ['LIKE', 'A', 'DIRECTOR.'], fs = h * 0.36;
    g.font = `800 ${fs}px "HelveticaNow"`; const sp = fs * 0.28, ws = words.map((s2) => g.measureText(s2).width), tot = ws.reduce((a, c) => a + c, 0) + sp * 2;
    let cx = x + (w - tot) / 2; g.textBaseline = 'middle';
    words.forEach((wd, i) => { const at = i * 0.16, e = mini ? 1 : ocub((k - at) / 0.1), active = mini ? i === 2 : (k >= at && (i === 2 || k < at + 0.16));
      if (e > 0) { const s2 = (0.6 + 0.4 * e) + 0.08 * settle(k - at - 0.1); g.save(); g.translate(cx + ws[i] / 2, y + h / 2); g.scale(s2, s2); g.globalAlpha = e;
        if (active) { g.fillStyle = CORAL; rr(g, -ws[i] / 2 - fs * 0.12, -fs * 0.62, ws[i] + fs * 0.24, fs * 1.24, fs * 0.16); g.fill(); }
        g.fillStyle = '#fff'; g.textAlign = 'center'; g.fillText(wd, 0, fs * 0.04); g.restore(); }
      cx += ws[i] + sp; });
    g.textAlign = 'left'; g.textBaseline = 'alphabetic';
  } else if (kind === 'sound') {
    const n = 46, bw = w / n, mid = y + h / 2;
    for (let i = 0; i < n; i++) { const e = mini ? 1 : ocub((k - Math.abs(i - n / 2) * 0.008) / 0.2);
      const amp = (0.12 + 0.75 * Math.abs(Math.sin(i * 0.61 + 1.3) * Math.sin(i * 0.23))) * (mini ? 1 : 0.75 + 0.25 * Math.sin(t * 9 + i * 0.7)) * e;
      g.fillStyle = i / n < (mini ? 0.6 : cl(k / 1.2)) ? TEAL : 'rgba(63,211,192,0.35)'; rr(g, x + i * bw + bw * 0.22, mid - amp * h * 0.42, bw * 0.56, Math.max(bw * 0.56, amp * h * 0.84), bw * 0.28); g.fill(); }
    if (!mini) { const ph = x + w * cl(k / 1.2); g.fillStyle = CORAL; g.fillRect(ph - 1.5, y + 10, 3, h - 20); }
  }
  g.restore();
}

// station schedule: which card is the big one, and its morph
function stationAt(t) {
  const at = [B.script - 0.04, B.board - 0.04, B.anim - 0.04, B.capt - 0.04, B.sound - 0.04];
  let i = 0; for (let j = 0; j < 5; j++) if (t >= at[j]) i = j;
  return { i, at };
}
const CREW_X = (i) => 960 + (i - 2) * 352, CREW_W = 300, CREW_H = 370;
export function paintWorld(g, t, under) {
  const WH = G.WH;
  // background: warm dark LCD with a soft pixel grid
  g.fillStyle = '#16110e'; g.fillRect(-4000, -4000, 9920, WH + 8000);
  const vg = g.createRadialGradient(960, WH / 2, 100, 960, WH / 2, 1400); vg.addColorStop(0, 'rgba(255,170,110,0.13)'); vg.addColorStop(1, 'rgba(0,0,0,0)');
  g.fillStyle = vg; g.fillRect(-4000, -4000, 9920, WH + 8000);
  g.fillStyle = 'rgba(255,230,210,0.06)'; for (let gx = -1920; gx < 3840; gx += 32) for (let gy = -800; gy < WH + 800; gy += 32) g.fillRect(gx, gy, 3, 3);
  if (under) under(g);
  if (t < B.script - 0.06) return;
  const cy = WH / 2;
  const { i, at } = stationAt(t);
  const kind = KINDS[i], prev = KINDS[Math.max(0, i - 1)];
  // big station card: the rect springs from the previous station's size
  const um = t - at[i], m = i === 0 ? 1 : ecub(um / 0.3) + 0.05 * settle(um - 0.3, 0.07, 30);
  const [w0, h0] = i === 0 ? [0, 0] : SIZE[prev], [w1, h1] = SIZE[kind];
  let w = lerp(w0, w1, m), h = lerp(h0, h1, m);
  if (i === 0) { const e = ocub(um / 0.22); w = w1 * (0.55 + 0.45 * e) * (1 + 0.04 * settle(um - 0.22)); h = h1 * (0.55 + 0.45 * e) * (1 + 0.04 * settle(um - 0.22)); }
  // crew: from "whole" the big card becomes card #5 of a row; the others pop in; on "one" they all fly into the file
  const kc = ecub((t - (B.a - 0.05)) / 0.5);
  let bx = lerp(960, CREW_X(4), kc); w = lerp(w, CREW_W, kc); h = lerp(h, CREW_H, kc);
  const fileT = B.one - 0.1;
  const fly = (j) => { const u = (t - (B.in + j * 0.05)) / 0.36; return u <= 0 ? 0 : u >= 1 ? 1 : C.easeInCubic(u); };
  const card = (j, x, y, cw, ch, kd, u, mini, a = 1) => {
    const f = fly(j); if (f >= 1) return;
    const fx = lerp(x, 960, f), fy = lerp(y, cy - 60, f) - Math.sin(f * Math.PI) * 180, s = 1 - 0.85 * f;
    g.save(); g.globalAlpha = a * (1 - cl((f - 0.85) / 0.15)); g.translate(fx, fy); g.scale(s, s); g.rotate((j - 2) * 0.04 * f);
    g.save(); g.shadowColor = 'rgba(0,0,0,0.5)'; g.shadowBlur = 40; g.shadowOffsetY = 16; g.fillStyle = '#000'; rr(g, -cw / 2, -ch / 2, cw, ch, 18); g.fill(); g.restore();
    if (mini) { art(g, kd, -cw / 2, -ch / 2, cw, ch * 0.7, 9, t, true);
      g.fillStyle = LIGHT[kd] ? CREAM : DARK; rr(g, -cw / 2, -ch / 2 + ch * 0.66, cw, ch * 0.34, 18); g.fill();
      g.fillStyle = LIGHT[kd] ? INK : '#f4efe6'; g.font = '400 22px "DepartureMono"'; g.fillText(`0${j + 1}`, -cw / 2 + 22, ch / 2 - 66); g.font = '700 30px "InterSB"'; g.fillText(TITLES[kd], -cw / 2 + 22, ch / 2 - 28);
      if (!LIGHT[kd]) { g.strokeStyle = 'rgba(255,255,255,0.12)'; g.lineWidth = 2; rr(g, -cw / 2, -ch / 2, cw, ch, 18); g.stroke(); }
    } else {
      // morph content crossfade: previous kind under the new one during the first 0.14 s
      const xf = i === 0 ? 1 : cl(um / 0.22);
      if (xf < 1) art(g, prev, -cw / 2, -ch / 2, cw, ch, 9, t, false);
      g.globalAlpha *= xf; art(g, kd, -cw / 2, -ch / 2, cw, ch, u, t, kc > 0.5);
      g.globalAlpha = a;
      if (!LIGHT[kd]) { g.strokeStyle = 'rgba(255,255,255,0.12)'; g.lineWidth = 2; rr(g, -cw / 2, -ch / 2, cw, ch, 18); g.stroke(); }
    }
    g.restore();
  };
  // the other four crew cards
  for (let j = 0; j < 4; j++) { const e = ocub((t - (B.whole - 0.04 + j * 0.06)) / 0.25); if (e <= 0) continue;
    const s = 0.6 + 0.4 * e + 0.05 * settle(t - (B.whole - 0.04 + j * 0.06) - 0.25);
    card(j, CREW_X(j), cy + 60 * (1 - e), CREW_W * s, CREW_H * s, KINDS[j], 9, true, e); }
  // the big card (#5 when in the row)
  if (kc < 0.5) card(4, bx, cy, w, h, kind, um, false);
  else card(4, bx, cy, w, h, 'sound', 9, true);
  // station label above the big card
  if (kc < 1) { const la = (1 - kc) * cl((t - (B.script - 0.04)) / 0.1), lx = bx - w / 2, ly = cy - h / 2 - 34;
    g.save(); g.globalAlpha = la; g.fillStyle = CORAL; g.font = '400 30px "DepartureMono"';
    const yo = 16 * (1 - ocub(um / 0.2)); g.fillText(`0${i + 1} / ${TITLES[kind]}`, lx, ly + yo); g.restore(); }
  // "A whole crew" label
  { const e = ocub((t - (B.crew - 0.04)) / 0.2) * (1 - cl((t - B.in) / 0.15)); if (e > 0) { g.save(); g.globalAlpha = e; g.fillStyle = '#f4efe6'; g.font = '700 56px "InterSB"'; g.textAlign = 'center';
    g.fillText('a whole crew', 960, cy - CREW_H / 2 - 70 + 20 * (1 - e)); g.restore(); } }
  // the file
  const uf = t - fileT;
  if (uf > 0) {
    const e = ocub(uf / 0.22), punch = t > B.file ? 0.09 * Math.exp(-(t - B.file) / 0.08) * Math.cos((t - B.file) * 30) : 0;
    const s = (0.5 + 0.5 * e) * (1 + punch), fw = 520, fh = 640;
    g.save(); g.translate(960, cy - 60); g.scale(s, s); g.globalAlpha = e;
    g.save(); g.shadowColor = 'rgba(0,0,0,0.55)'; g.shadowBlur = 60; g.shadowOffsetY = 24; g.fillStyle = CREAM; g.beginPath();
    g.moveTo(-fw / 2, -fh / 2); g.lineTo(fw / 2 - 90, -fh / 2); g.lineTo(fw / 2, -fh / 2 + 90); g.lineTo(fw / 2, fh / 2); g.lineTo(-fw / 2, fh / 2); g.closePath(); g.fill(); g.restore();
    g.fillStyle = '#d6c9b4'; g.beginPath(); g.moveTo(fw / 2 - 90, -fh / 2); g.lineTo(fw / 2 - 90, -fh / 2 + 90); g.lineTo(fw / 2, -fh / 2 + 90); g.closePath(); g.fill();
    g.fillStyle = INK; g.font = '400 44px "DepartureMono"'; g.fillText('SKILL.md', -fw / 2 + 44, -fh / 2 + 84); g.fillStyle = CORAL; g.fillRect(-fw / 2 + 44, -fh / 2 + 104, 214, 6);
    g.fillStyle = INK; g.font = '800 104px "HelveticaNow"'; g.fillText('director', -fw / 2 + 40, -fh / 2 + 240);
    // one line per crew member, lit as each card lands
    KINDS.forEach((kd, j) => { const l = cl((t - (B.in + j * 0.05 + 0.36)) / 0.08), y0 = -fh / 2 + 320 + j * 56;
      g.fillStyle = 'rgba(42,33,28,0.14)'; rr(g, -fw / 2 + 44, y0, fw - 120, 18, 9); g.fill();
      g.fillStyle = [CORAL, MUST, TEAL, CORAL, TEAL][j]; g.globalAlpha = e * l; rr(g, -fw / 2 + 44, y0, (fw - 120) * (0.55 + 0.35 * C.hash(j * 3.3)), 18, 9); g.fill(); g.globalAlpha = e;
      g.fillStyle = 'rgba(42,33,28,0.7)'; g.font = '400 20px "DepartureMono"'; g.globalAlpha = e * l; g.fillText(kd, fw / 2 - 66, y0 + 16); g.globalAlpha = e; });
    g.restore();
  }
}

// 2D camera over the world (frame px): Z and focus
const ZST = [1.3, 1.59, 1.59, 1.49, 1.49];                          // framing per station (card ~80 % of the frame)
function zStation(t) {
  const at = [B.script, B.board, B.anim, B.capt, B.sound].map((x) => x - 0.04);
  let z = Math.log(ZST[0]);
  for (let j = 1; j < 5; j++) z += (Math.log(ZST[j]) - Math.log(ZST[j - 1])) * ecub((t - at[j]) / 0.4);
  return z;
}
export function cam2(t) {
  // dive hand-over: Z = 1 with the dive's log speed r0, braking exponentially onto the station framing
  const u = Math.max(0, t - T4.hand), tau = Math.log(ZST[0]) / T4.r0;
  let lz = zStation(t) * (1 - Math.exp(-u / tau));
  lz += Math.log(0.78 / ZST[4]) * sine((t - (B.a - 0.08)) / 0.9);         // slow zoom-out: the whole crew
  lz += Math.log(1.12 / 0.78) * sine((t - (B.in - 0.05)) / 0.75);         // push onto the file
  lz += Math.log(1.03) * sine((t - B.file) / 1.0);
  lz += 0.03 * u;                                                            // never still: a slow continuous push
  const kick = t > B.file ? 0.03 * Math.exp(-(t - B.file) / 0.1) : 0;
  return { Z: Math.exp(lz) * (1 + kick), fx: 960, fy: G.WH / 2 - 60 * sine((t - (B.in - 0.05)) / 0.75) };
}

// ================================================================ the LCD texture
export function paintScreen(t, GB = G, painter = null, onT = B.skill + 0.03) {
  const g = GB.screenCanvas.getContext('2d'), U = GB.uvR, L = GB.lcdUV;
  g.setTransform(1, 0, 0, 1, 0, 0);
  g.fillStyle = '#1a1b1f'; g.fillRect(0, 0, 2048, 2048);                                   // lens border
  g.save(); g.beginPath(); g.rect(L.x, L.y, L.w, L.h); g.clip();
  const on = t - onT;
  if (on < 0) { g.fillStyle = '#0e110f'; g.fillRect(L.x, L.y, L.w, L.h); }
  else {
    g.save(); g.translate(L.x, L.y); g.scale(L.w / 1920, L.h / GB.WH);
    // what the 2D camera will see at the hand-over (Z = 1, centred) - the world itself
    if (painter) painter(g, t); else paintWorld(g, t); g.restore();
    const fl = Math.exp(-on / 0.07); if (fl > 0.01) { g.fillStyle = `rgba(255,248,236,${0.9 * fl})`; g.fillRect(L.x, L.y, L.w, L.h); }
  }
  // glass reflection
  const rg = g.createLinearGradient(L.x, L.y, L.x + L.w, L.y + L.h); rg.addColorStop(0, 'rgba(255,255,255,0.07)'); rg.addColorStop(0.45, 'rgba(255,255,255,0)'); rg.addColorStop(1, 'rgba(255,255,255,0.02)');
  g.fillStyle = rg; g.fillRect(L.x, L.y, L.w, L.h);
  g.restore();
  // small "SKILL BOY" print under the LCD on the lens
  g.fillStyle = 'rgba(220,220,230,0.5)'; g.font = `400 ${U.h * 0.045}px "DepartureMono"`; g.textAlign = 'center';
  g.fillText(GB.lensText || 'DIRECTOR  SKILL', L.x + L.w / 2, L.y + L.h + (U.y + U.h - (L.y + L.h)) * 0.55); g.textAlign = 'left';
  GB.screenTex.needsUpdate = true;
}

// ================================================================ 3D pose + camera
function sph(T, az, el, d) { return new THREE.Vector3(T.x + d * Math.sin(az) * Math.cos(el), T.y + d * Math.sin(el), T.z + d * Math.cos(az) * Math.cos(el)); }
export function pose3(t) {
  // cartridge: turn (continues the slate's flip), hold, fall into the slot (gravity), click
  const ue = t - T4.edge, w0 = (Math.PI / 2) * 2 / FLIP_D;                // angular speed of the slate at edge-on
  const tauF = (Math.PI / 2) / w0;
  const phi = (Math.PI / 2) * Math.exp(-Math.max(0, ue) / tauF);
  const fall = C.easeInCubic(cl((t - (B.down + 0.04)) / (B.skill - (B.down + 0.04))));
  const raise = T4.RAISE * (1 - fall);
  // Nutzer 08.11. (8): the Gameboy SPRINGS when the cartridge clicks in - squash from the bottom (8 %), pushed down,
  // rebounds with a small overshoot and settles (~0.5 s); the cartridge rides along (it hangs off the root matrix)
  const ui = t - B.skill;
  const env = (tau) => (ui > 0 ? Math.exp(-ui / tau) : 0);
  const sq = 0.08 * env(0.12) * Math.sin(Math.max(0, ui) * 24);              // + = squashed
  const sy = 1 - sq, sxz = 1 / Math.sqrt(sy);
  const dip = -0.05 * env(0.14) * Math.sin(Math.max(0, ui) * 19);
  const tilt = 0.035 * env(0.15) * Math.sin(Math.max(0, ui) * 17);
  if (T4.s0 === undefined) T4.s0 = G.root.scale.x;
  G.root.scale.set(T4.s0 * sxz, T4.s0 * sy, T4.s0 * sxz);
  G.root.position.set(0, dip - 0.5 * (1 - sy), 0); G.root.rotation.set(tilt, 0, 0); G.root.updateMatrixWorld(true);
  const cw = new THREE.Matrix4().multiplyMatrices(G.root.matrixWorld, G.cartRest);
  cw.decompose(G.cartG.position, G.cartG.quaternion, G.cartG.scale);
  G.cartG.position.y += raise;
  // a slight drift while it floats (no dead hold)
  G.cartG.position.x += 0.02 * sine((t - T4.edge) / 1.2) * (1 - fall);
  G.cartG.quaternion.premultiply(new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(0, 1, 0), phi + 0.2 * (1 - fall) * sine((t - T4.edge) / 1.1)));
  G.mats.led.color.set(ui > 0 ? 0xff3030 : 0x3a0606);
  // camera: behind the cartridge (label side), orbit to the front 3/4, then the dive onto the LCD
  const Tc = G.cartG.position.clone();
  const P = G.lcdC.clone(); P.y += dip;
  const a = sine((t - T4.orbit0) / (T4.orbit1 - T4.orbit0));
  // no dead hold while the label reads: push in and arc a little around the cartridge
  const creep = 1 - 0.14 * sine((t - T4.edge) / 1.1);
  const az = lerp(Math.PI - 0.22 * sine((t - T4.edge) / 1.1), 0.32, a), el = lerp(0.04, 0.13, a), d = lerp(T4.dB * creep, T4.D0, a);
  const tgt = new THREE.Vector3().lerpVectors(Tc, P, a);
  const pos = sph(tgt, az, el, d);
  // dive (added on top, starts while the orbit lands): straight at P, lateral offset dies as (1-s)^2
  const s3 = Math.pow(cl((t - T4.dive0) / (T4.hand - T4.dive0)), 3);
  if (s3 > 0) {
    const end = sph(P, 0.32, 0.13, T4.D0), LAT = end.clone().sub(P).sub(new THREE.Vector3(0, 0, T4.D0));
    const dive = (s) => { const dd = T4.D0 * Math.exp(-Math.log(T4.D0 / T4.DH) * s); return P.clone().add(new THREE.Vector3(0, 0, dd)).add(LAT.clone().multiplyScalar((1 - s) ** 2)); };
    pos.add(dive(s3).sub(dive(0)));
  }
  CAM.position.copy(pos); CAM.up.set(0, 1, 0); CAM.lookAt(tgt);
}

// ================================================================ draw
export function drawScene4(ctx, t, enter) {
  if (t < T4.edge) { drawScene3(ctx, t, enter); return; }
  if (t >= T4.hand) { drawWorld2D(ctx, t); return; }
  ctx.save(); applyCam3(ctx, Math.min(t, T4.edge + 2)); studioBg(ctx, t); ctx.restore();
  // the studio light dims as we dive into the screen
  paintScreen(t);
  pose3(t);
  R.render(S, CAM);
  ctx.drawImage(gl, 0, 0, W, H);
}
function drawWorld2D(ctx, t) {
  const { Z, fx, fy } = cam2(t);
  ctx.save(); ctx.translate(960, 540); ctx.scale(Z, Z); ctx.translate(-fx, -fy);
  paintWorld(ctx, t);
  ctx.restore();
}
