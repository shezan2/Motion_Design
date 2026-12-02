// Example scene 3 ("golfball" story): "Everyone knew the smoother the ball, the farther it flies."  (VO 12.0-15.72 s; "But" starts 15.72 s)
// Starts behind the three golfers, then punches right in on the middle ball on its sand tee so you SEE
// that it is smooth (gloss, light sweep, glint), the club comes in, hits it, and the camera FLIES WITH THE BALL down the
// range. Grass + background painted in detail (soft-focus painted backgrounds,
// glow, warm light, grain, many layers):
//   ground = per-pixel texture (mowing stripes, clumps at 5 scales faded by pixel footprint, worn tee, divots, bunkers,
//            drifting cloud shadows, aerial haze) + real grass blades around the tee in the close-up
//   background = layered hills in haze, detailed tree line, Victorian clubhouse with veranda, birds, painterly clouds,
//            bench with canvas bags in the foreground
//   lens = depth of field from the ground depth (focus on the hero ball), bloom, warm grade, light leak, film grain
// Period: around 1900 (no mats: sand tees from a wooden sand box, boards in YARDS, hickory clubs, canvas pencil bags).
// ONE light: the sun (upper left, a little behind the camera). Golfers = back-view billboard cards, their shadows come
// from the same ray cast; balls get a ground shadow along the same sun direction.
// Variant B (one golfer, long-lens punch) uses the same world.
import React, {useLayoutEffect, useMemo, useRef} from 'react';
import {AbsoluteFill, useCurrentFrame, Easing, getRemotionEnvironment} from 'remotion';
import {Captions} from '../rig/office_caption';
import {drawOps, PAL} from '../rig/stick';
import type {Op} from '../rig/stick_geo';
import {backTorsoOps, backHeadOps, backShoeOps, BACK_LOOKS, type BackLook} from '../world/outfit';
import {Cam, type V, type Box, type Card, add, sub, mul, norm, cross, len, lerp, lerpV, lightBuffer, smooth, clamp01} from '../world/world';
import {INK, type C2, path, line3, hash, onPlane} from '../world/kit';

export const GB3 = {fps: 30, w: 1080, h: 1920, frames: 112}; // VO 12.0-15.73 s
const W = 1080, H = 1920;
const PREVIEW = getRemotionEnvironment().isStudio || (typeof window !== 'undefined' && (window as any).__GB_PREVIEW);
export const LW = PREVIEW ? 180 : 360, LH = PREVIEW ? 320 : 640;
export const GW = PREVIEW ? 270 : 540, GH = PREVIEW ? 480 : 960; // per-pixel ground texture buffer
const E = Easing.bezier(0.33, 0, 0.67, 1);
export const U = 0.0025; // metres per rig unit (head radius 100 u = 0.25 m)
export const FEET_Y = 540; // rig y of the soles (head centre 1.35 m above the ground)
export const YD = 0.9144;
export const BR = 0.0214; // ball radius

// ------------------------------------------------------------------ swing (rig units, back view: +x = his right = screen right)
type SK = {r: number; th: number; rad: number; sh: number; dx: number; ease?: (t: number) => number};
// r = frames relative to the impact. th = hand angle about the chest (0 = hands down at the ball, + = backswing to his right)
const SWING: SK[] = [
  {r: -40, th: 0, rad: 180, sh: 90, dx: 0},
  {r: -26, th: 0, rad: 180, sh: 90, dx: 0}, // address (small waggle before this)
  {r: -10, th: 122, rad: 200, sh: -165, dx: 10, ease: Easing.inOut(Easing.quad)}, // top of the backswing
  {r: 0, th: -2, rad: 182, sh: 92, dx: -4, ease: (t) => Math.pow(t, 2.2)}, // accelerate into the ball
  {r: 4, th: -78, rad: 195, sh: 205, dx: -12, ease: Easing.out(Easing.quad)},
  {r: 12, th: -128, rad: 205, sh: 418, dx: -19, ease: Easing.out(Easing.cubic)}, // finish, a little past ...
  {r: 19, th: -124, rad: 203, sh: 405, dx: -18}, // ... and settle
  {r: 999, th: -124, rad: 203, sh: 405, dx: -18},
];
const swingAt = (r: number) => {
  let i = 0;
  while (i < SWING.length - 2 && r >= SWING[i + 1].r) i++;
  const a = SWING[i], b = SWING[i + 1], t = (b.ease ?? E)(clamp01((r - a.r) / (b.r - a.r)));
  const wag = r < -26 ? Math.sin((r + 40) * 0.45) * 4 * (1 - smooth(-30, -26, r)) : 0;
  return {th: lerp(a.th, b.th, t) + wag * 0.4, rad: lerp(a.rad, b.rad, t), sh: lerp(a.sh, b.sh, t) + wag, dx: lerp(a.dx, b.dx, t),
    fin: smooth(2, 12, r)};
};
const CHEST: [number, number] = [0, 130];
const CLUB = 264; // shaft length on the card (0.66 m: the club points forward-down to the ball, so it is foreshortened)
const ik2 = (sh: [number, number], hand: [number, number], l: number, prefer: (e: [number, number]) => number): [number, number] => {
  const dx = hand[0] - sh[0], dy = hand[1] - sh[1], d = Math.min(Math.hypot(dx, dy), 2 * l - 0.01);
  const a = Math.atan2(dy, dx), b = Math.acos(Math.max(-1, Math.min(1, d / (2 * l))));
  const e1: [number, number] = [sh[0] + Math.cos(a + b) * l, sh[1] + Math.sin(a + b) * l];
  const e2: [number, number] = [sh[0] + Math.cos(a - b) * l, sh[1] + Math.sin(a - b) * l];
  return prefer(e1) >= prefer(e2) ? e1 : e2;
};
const clubOps = (hand: [number, number], shDeg: number, op = 1): Op[] => {
  const a = (shDeg * Math.PI) / 180, ca = Math.cos(a), sa = Math.sin(a);
  const end: [number, number] = [hand[0] + ca * CLUB, hand[1] + sa * CLUB];
  const top: [number, number] = [hand[0] - ca * 16, hand[1] - sa * 16];
  const grip: [number, number] = [hand[0] + ca * 46, hand[1] + sa * 46];
  // persimmon head: a small dark block at the end, long axis across the shaft, brass sole plate glint
  const px = -sa, py = ca, hl = 24, hw = 11;
  const hc: [number, number] = [end[0] + px * 8, end[1] + py * 8];
  const hd = `M${hc[0] - px * hl - ca * hw} ${hc[1] - py * hl - sa * hw}L${hc[0] + px * hl - ca * hw} ${hc[1] + py * hl - sa * hw}` +
    `Q${hc[0] + px * (hl + 10)} ${hc[1] + py * (hl + 10)} ${hc[0] + px * hl + ca * hw} ${hc[1] + py * hl + sa * hw}L${hc[0] - px * hl + ca * hw} ${hc[1] - py * hl + sa * hw}Z`;
  return [
    {d: `M${top[0]} ${top[1]}L${end[0]} ${end[1]}`, stroke: INK, sw: 10, cap: 'round', op},
    {d: `M${top[0]} ${top[1]}L${end[0]} ${end[1]}`, stroke: '#a7774a', sw: 5, cap: 'round', op},
    {d: `M${top[0]} ${top[1]}L${grip[0]} ${grip[1]}`, stroke: '#3b2a22', sw: 9, cap: 'round', op}, // leather grip
    {d: hd, fill: '#5a3220', stroke: INK, sw: 3, op},
    {d: `M${hc[0] - px * hl * 0.7 + ca * hw * 0.8} ${hc[1] - py * hl * 0.7 + sa * hw * 0.8}L${hc[0] + px * hl * 0.6 + ca * hw * 0.8} ${hc[1] + py * hl * 0.6 + sa * hw * 0.8}`, stroke: '#d9b45e', sw: 2.4, op},
  ];
};
// the whole back-view golfer for swing frame r; returns ops in draw order (club behind or across the back)
export const golferOps = (r: number, look: BackLook): Op[] => {
  const s = swingAt(r), dx = s.dx;
  const th = (s.th * Math.PI) / 180;
  const hand: [number, number] = [CHEST[0] + dx + Math.sin(th) * s.rad, CHEST[1] + Math.cos(th) * s.rad];
  const shL: [number, number] = [-45 + dx, 100], shR: [number, number] = [42 + dx, 100];
  // left hand on top of the grip, right hand just below it (towards the club head)
  const a = (s.sh * Math.PI) / 180, hR: [number, number] = [hand[0] + Math.cos(a) * 20, hand[1] + Math.sin(a) * 20];
  const elL = ik2(shL, hand, 108, (e) => e[1] - 0.3 * e[0]), elR = ik2(shR, hR, 108, (e) => e[1] + 0.3 * e[0]);
  const arm = (sh: [number, number], el: [number, number], h: [number, number]): Op[] => [
    {d: `M${sh[0]} ${sh[1]}L${el[0]} ${el[1]}L${h[0]} ${h[1]}`, stroke: PAL.limb, sw: 10.5, cap: 'round'},
    {d: `M${h[0] - 18} ${h[1]}a18 18 0 1 0 36 0a18 18 0 1 0 -36 0Z`, fill: PAL.limb},
  ];
  // legs: feet planted shoulder-wide; at the finish the right heel comes up and the right knee folds in towards the target
  const hipL: [number, number] = [-22 + dx * 0.8, 246], hipR: [number, number] = [20 + dx * 0.8, 246];
  const ftL: [number, number] = [-58, FEET_Y], ftR: [number, number] = [56, FEET_Y - s.fin * 16];
  const knL: [number, number] = [lerp(hipL[0], ftL[0], 0.5) - 8, lerp(hipL[1], ftL[1], 0.5)];
  const knR: [number, number] = [lerp(hipR[0], ftR[0], 0.5) + 8 - s.fin * 34, lerp(hipR[1], ftR[1], 0.5) + s.fin * 6];
  const legs: Op[] = [
    {d: `M${hipL[0]} ${hipL[1]}L${knL[0]} ${knL[1]}L${ftL[0]} ${ftL[1] - 12}`, stroke: PAL.limb, sw: 11, cap: 'round'},
    {d: `M${hipR[0]} ${hipR[1]}L${knR[0]} ${knR[1]}L${ftR[0]} ${ftR[1] - 12}`, stroke: PAL.limb, sw: 11, cap: 'round'},
    ...backShoeOps(ftL[0], FEET_Y, 0), ...backShoeOps(ftR[0], FEET_Y, s.fin),
  ];
  // move a whole op list sideways (paths are absolute M/L/Q/C point lists only, no arcs; clips + gradients move along)
  const mv = (d: string, ox: number) => d.replace(/(-?\d+\.?\d*)[ ,](-?\d+\.?\d*)/g, (_m, x, y) => `${+x + ox} ${y}`);
  const shift = (ops: Op[], ox: number): Op[] => ops.map((o) => ({...o, d: mv(o.d, ox), clip: o.clip && mv(o.clip, ox), clip2: o.clip2 && mv(o.clip2, ox),
    fill: o.fill && typeof o.fill === 'object' ? {...o.fill, x1: o.fill.x1 + ox, x2: o.fill.x2 + ox} : o.fill}));
  const body = shift([...backTorsoOps(look)], dx);
  const head = shift(backHeadOps(look, s.fin * -6), dx * 0.5); // head stays quiet over the ball, lifts a little to watch
  const club = clubOps(hand, s.sh);
  // smear on the fast part of the swing: ghost clubs a fraction of a frame back
  const smear: Op[] = [];
  if (r > -4 && r < 4) for (const [dt, op] of [[0.3, 0.4], [0.6, 0.22], [0.9, 0.1]] as const) {
    const g = swingAt(r - dt), gt = (g.th * Math.PI) / 180;
    smear.push(...clubOps([CHEST[0] + g.dx + Math.sin(gt) * g.rad, CHEST[1] + Math.cos(gt) * g.rad], g.sh, op).slice(0, 2));
  }
  const front = s.sh > 270; // finish: the shaft lies across his back/neck -> in front of the torso
  return [
    ...(front ? [] : [...smear, ...club]),
    ...arm(shL, elL, hand), ...arm(shR, elR, hR),
    ...legs, ...body, ...head,
    ...(front ? club : []),
  ];
};
// ------------------------------------------------------------------ ball flight (with drag: the apex sits past the middle, steep descent)
export type Shot = {tee: V; land: V; apex: number; T: number; fi: number; roll: V};
export const ballAt = (s: Shot, f: number): {p: V; air: boolean; done: boolean} => {
  const r = f - s.fi;
  if (r <= 0) return {p: s.tee, air: false, done: false};
  const u = r / s.T;
  if (u <= 1) {
    const k = 1.25, g = (1 - Math.exp(-k * u)) / (1 - Math.exp(-k));
    const p = lerpV(s.tee, s.land, g);
    return {p: [p[0], s.tee[1] + s.apex * 4 * u * (1 - u) * (1 - 0.18 * u), p[2]], air: true, done: false};
  }
  // one low bounce + roll out
  const v = clamp01((r - s.T) / 14), rr = Easing.out(Easing.quad)(clamp01((r - s.T) / 26));
  const p = lerpV(s.land, s.roll, rr);
  return {p: [p[0], 0.021 + Math.sin(v * Math.PI) * 1.1 * (1 - v * 0.3), p[2]], air: false, done: r > s.T + 26};
};

// ------------------------------------------------------------------ scene config
type CK = {f: number; pos: V; tg: V; fov: number; ease?: (t: number) => number};
export type Golfer = {at: V; look: BackLook; fi: number};
type Cfg = {
  sunDir: V; golfers: Golfer[]; shots: Shot[]; hero: number; cam: (f: number) => {pos: V; tg: V; fov: number};
  boards: {yd: number; x: number; flag: boolean}[]; caps: [number, string][]; close?: {from: number; to: number};
  club?: boolean; sfx: {f: number; s: string; v: number; lead?: number; rate?: number}[]; bench: boolean;
};
const keyCam = (K: CK[], follow?: {from: number; to: number; w: number; lag: number; shot: () => Shot}) => (f: number) => {
  let i = 0;
  while (i < K.length - 2 && f >= K[i + 1].f) i++;
  const a = K[i], b = K[i + 1], k = (b.ease ?? E)(clamp01((f - a.f) / (b.f - a.f)));
  let tg = lerpV(a.tg, b.tg, k);
  if (follow) {
    const w = follow.w * smooth(follow.from, follow.from + 10, f) * (1 - smooth(follow.to - 8, follow.to, f));
    if (w > 0) tg = lerpV(tg, ballAt(follow.shot(), f - follow.lag).p, w);
  }
  return {pos: lerpV(a.pos, b.pos, k), tg, fov: lerp(a.fov, b.fov, k)};
};

// ------------------------------------------------------------------ noise (integer hash value noise)
const ih = (x: number, z: number) => {
  let h = (Math.imul(x | 0, 374761393) + Math.imul(z | 0, 668265263)) | 0;
  h = Math.imul(h ^ (h >>> 13), 1274126177); h ^= h >>> 16;
  return (h >>> 0) / 4294967296;
};
export const vn = (x: number, z: number) => {
  const xi = Math.floor(x), zi = Math.floor(z), fx = x - xi, fz = z - zi, u = fx * fx * (3 - 2 * fx), v = fz * fz * (3 - 2 * fz);
  const a = ih(xi, zi), b = ih(xi + 1, zi), c = ih(xi, zi + 1), d = ih(xi + 1, zi + 1);
  return a + (b - a) * u + (c - a) * v + (a - b - c + d) * u * v;
};
const sm = (e0: number, e1: number, x: number) => { const t = Math.min(1, Math.max(0, (x - e0) / (e1 - e0))); return t * t * (3 - 2 * t); };
const BUNKERS = [{x: -11, z: -58, rx: 6, rz: 3.4}, {x: 10, z: -126, rx: 7.5, rz: 3.8}, {x: -6, z: -170, rx: 5, rz: 3}];
const HAZE: [number, number, number] = [200, 214, 196];
// ground colour at world point (x, z) for a pixel footprint fp (m): every octave fades out before it can alias
const groundCol = (x: number, z: number, fp: number, dist: number, f: number, golfers: Golfer[], out: number[]) => {
  const fd = (lam: number) => sm(2 * fp, 4 * fp, lam);
  const n14 = vn(x / 14 + 3.1, z / 14 - 7.7), n3 = vn(x / 3 + 11.3, z / 3 + 5.9);
  const n06 = vn(x / 0.6 - 4.2, z / 0.6 + 8.8), n012 = vn(x / 0.12 + 1.7, z / 0.12 - 3.3);
  const f025 = fd(0.025), f006 = fd(0.006);
  const n0025 = f025 > 0 ? vn(x / 0.025, z / 0.025) : 0.5, n0006 = f006 > 0 ? vn(x / 0.006 + 9.1, z / 0.006) : 0.5;
  const ax = Math.abs(x), rough = sm(30, 34, ax);
  let L = 1 + 0.16 * (n14 - 0.5) + 0.13 * (n3 - 0.5) + 0.13 * (n06 - 0.5) * fd(0.6) + (0.2 + rough * 0.15) * (n012 - 0.5) * fd(0.12)
    + (0.28 + rough * 0.2) * (n0025 - 0.5) * f025 + 0.32 * (n0006 - 0.5) * f006;
  const yel = (vn(x / 2.2 + 40, z / 2.2) - 0.5) + 0.7 * (vn(x / 0.07 + 20, z / 0.07) - 0.5) * fd(0.07);
  // mowing stripes (5 m wide, soft edges), not in the rough
  const sp = (x + 2.5) / 5, e = sp - Math.floor(sp), sb = (Math.floor(sp) & 1 ? 1 : -1) * (1 - rough) * (1 - 2 * sm(0.0, 0.05, Math.min(e, 1 - e)) * 0 - 0);
  const st = sb * sm(0, 0.06, Math.min(e, 1 - e));
  // drifting cloud shadows
  const cs = vn((x + f * 0.09) / 46 + 70, z / 46);
  L *= 1 - 0.17 * sm(0.56, 0.74, cs);
  let r = (98 - rough * 12) * L * (1 + 0.07 * st) + yel * (30 + rough * 14);
  let g = (143 - rough * 22) * L * (1 + 0.07 * st) + yel * 12;
  let b = (60 - rough * 8) * L * (1 + 0.05 * st) - yel * 10;
  // worn, sandy tee strip + divots around each golfer
  for (const gg of golfers) {
    const q = Math.hypot((x - gg.at[0]) / 1.25, (z - gg.at[2] + 0.25) / 0.95);
    if (q > 1.3) continue;
    const w = (1 - sm(0.45, 1.25, q)) * (0.45 + 0.55 * n012);
    const k = 0.85 + 0.3 * (n0025 - 0.5) * 2 * f025;
    r = lerp(r, 152 * k, w * 0.75); g = lerp(g, 138 * k, w * 0.75); b = lerp(b, 88 * k, w * 0.75);
    const dv = vn(x / 0.09 + gg.at[0] * 7, z / 0.05);
    if (dv > 0.8 && q < 1) { const s = sm(0.8, 0.86, dv) * fd(0.05); r = lerp(r, 112, s); g = lerp(g, 86, s); b = lerp(b, 56, s); }
  }
  // bunkers: raked sand with a darker lip
  for (const B of BUNKERS) {
    const q = Math.hypot((x - B.x) / B.rx, (z - B.z) / B.rz) + 0.22 * (n3 - 0.5);
    if (q > 1.12) continue;
    if (q < 1) {
      const rk = 0.94 + 0.08 * Math.sin((z - B.z) * 18 + n06 * 3) * fd(0.06) + 0.06 * (n0025 - 0.5) * f025;
      const sh = 1 - 0.25 * sm(0.55, 1, q) * (z < B.z ? 1 : 0.4); // the far face of the hollow is in shade
      r = 226 * rk * sh; g = 204 * rk * sh; b = 152 * rk * sh;
    } else { const s = 1 - sm(1.0, 1.12, q); r *= 1 - 0.3 * s; g *= 1 - 0.25 * s; b *= 1 - 0.3 * s; }
  }
  const hz = 1 - Math.exp(-dist / 520);
  out[0] = lerp(r, HAZE[0], hz); out[1] = lerp(g, HAZE[1], hz); out[2] = lerp(b, HAZE[2], hz);
};
export const APERTURE = 0.017;
// ground texture + depth-of-field mask in one pass (mask alpha = circle of confusion / R)
export const groundBuffer = (cam: Cam, f: number, golfers: Golfer[], focus: number, R: number) => {
  const img = new ImageData(GW, GH), msk = new ImageData(GW, GH);
  const sx = W / GW, sy = H / GH, col = [0, 0, 0], cInf = (APERTURE * cam.F) / focus;
  for (let j = 0; j < GH; j++) for (let i = 0; i < GW; i++) {
    const d = cam.ray((i + 0.5) * sx, (j + 0.5) * sy), k = (j * GW + i) * 4;
    let coc = cInf;
    if (d[1] < -1e-5) {
      const t = -cam.p[1] / d[1];
      if (t < 4000) {
        const P = add(cam.p, mul(d, t)), fp = (t * sx) / cam.F / Math.sqrt(Math.max(0.03, -d[1]));
        groundCol(P[0], P[2], fp, t, f, golfers, col);
        img.data[k] = col[0]; img.data[k + 1] = col[1]; img.data[k + 2] = col[2]; img.data[k + 3] = 255;
        const zc = t * Math.abs(d[0] * cam.f[0] + d[1] * cam.f[1] + d[2] * cam.f[2]);
        coc = APERTURE * cam.F * Math.abs(1 / zc - 1 / focus);
      }
    }
    msk.data[k + 3] = Math.min(255, (coc / R) * 255);
  }
  return {img, msk};
};

// ------------------------------------------------------------------ background layers
export const mixHex = (a: string, b: string, t: number) => {
  const pa = [1, 3, 5].map((i) => parseInt(a.slice(i, i + 2), 16)), pb = [1, 3, 5].map((i) => parseInt(b.slice(i, i + 2), 16));
  return `rgb(${pa.map((v, i) => Math.round(v + (pb[i] - v) * t)).join(',')})`;
};
export const HZ = '#d8d6c0';
export const drawSky = (cam: Cam, ctx: C2, f: number) => {
  const hz = cam.proj([cam.p[0], 0, cam.p[2] - 4000])[1];
  const g = ctx.createLinearGradient(0, hz - H * 0.75, 0, hz);
  g.addColorStop(0, '#3f86cc'); g.addColorStop(0.5, '#79b3e2'); g.addColorStop(0.85, '#cfe0e6'); g.addColorStop(1, '#f6e4c6');
  ctx.fillStyle = g; ctx.fillRect(0, 0, W, Math.max(0, hz + 6));
  // painterly clouds: lit tops (warm), lavender bellies, soft
  for (let i = 0; i < 12; i++) {
    const P: V = [-420 + i * 75 + hash(i * 3.3) * 50 + f * 0.05, 70 + hash(i * 7.1) * 150, -800 - hash(i) * 400];
    const [x, y, d] = cam.proj(P);
    if (d < 1) continue;
    const s = (cam.F * (30 + hash(i * 2.2) * 26)) / d;
    if (x < -2 * s || x > W + 2 * s || y < -s || y > H + s) continue;
    const n = 6 + Math.floor(hash(i * 5.5) * 4);
    ctx.fillStyle = 'rgba(196,176,206,0.55)';
    for (let k = 0; k < n; k++) { const t = k / (n - 1); ctx.beginPath(); ctx.ellipse(x + (t - 0.5) * s * 2.6, y + s * 0.12, s * (0.34 + 0.2 * hash(i + k)), s * 0.22, 0, 0, Math.PI * 2); ctx.fill(); }
    for (let k = 0; k < n; k++) {
      const t = k / (n - 1), cx = x + (t - 0.5) * s * 2.4, cy = y - Math.sin(t * Math.PI) * s * 0.42 - hash(i * 9 + k) * s * 0.15, rr = s * (0.3 + 0.22 * hash(i * 3 + k));
      const gg = ctx.createRadialGradient(cx - rr * 0.35, cy - rr * 0.4, rr * 0.1, cx, cy, rr);
      gg.addColorStop(0, '#fffaf0'); gg.addColorStop(0.7, '#f6efe6'); gg.addColorStop(1, '#e3dbe6');
      ctx.fillStyle = gg; ctx.beginPath(); ctx.arc(cx, cy, rr, 0, Math.PI * 2); ctx.fill();
    }
  }
  return hz;
};
// rolling hills in three hazy layers (world anchored, so they parallax with the camera)
export const drawHills = (cam: Cam, ctx: C2) => {
  const layers: [number, number, string, number][] = [[-1400, 40, '#9fb4b6', 3], [-950, 28, '#93ad98', 2], [-620, 16, '#87a676', 1]];
  for (const [z, h, col, s] of layers) {
    const pts: [number, number][] = [];
    for (let x = -2600; x <= 2600; x += 40) {
      const hh = h * (0.45 + 0.55 * vn(x / 380 + s * 13, s)) + h * 0.25 * vn(x / 90 + s * 7, 2 * s);
      const p = cam.proj([x, hh, z]);
      if (p[2] > 1) pts.push([p[0], p[1]]);
    }
    if (pts.length < 2) continue;
    const base = cam.proj([0, 0, z])[1] + 40;
    ctx.beginPath(); ctx.moveTo(pts[0][0], base);
    pts.forEach((p) => ctx.lineTo(p[0], p[1]));
    ctx.lineTo(pts[pts.length - 1][0], base); ctx.closePath();
    const g = ctx.createLinearGradient(0, Math.min(...pts.map((p) => p[1])), 0, base);
    g.addColorStop(0, col); g.addColorStop(1, mixHex('#d8d6c0', col.length === 7 ? col : '#999999', 0.4));
    ctx.fillStyle = g; ctx.fill();
    // hedgerows / fields on the nearest hills
    if (s === 1) {
      ctx.strokeStyle = 'rgba(70,100,60,0.35)'; ctx.lineWidth = 2;
      for (let k = 0; k < 14; k++) {
        const x0 = -900 + k * 140, p0 = cam.proj([x0, 2, z + 30]), p1 = cam.proj([x0 + 90, 8 + hash(k) * 8, z]);
        if (p0[2] > 1) { ctx.beginPath(); ctx.moveTo(p0[0], p0[1]); ctx.lineTo(p1[0], p1[1]); ctx.stroke(); }
      }
    }
  }
  // a village church spire on the middle hill (period landmark)
  const sp = cam.proj([-140, 30, -950]), sd = cam.cs([-140, 30, -950])[2];
  if (sd > 1) {
    const s = cam.F / sd;
    ctx.fillStyle = '#8c9e96';
    ctx.fillRect(sp[0] - 3 * s, sp[1] - 9 * s, 6 * s, 9 * s);
    ctx.beginPath(); ctx.moveTo(sp[0] - 3.4 * s, sp[1] - 9 * s); ctx.lineTo(sp[0], sp[1] - 24 * s); ctx.lineTo(sp[0] + 3.4 * s, sp[1] - 9 * s); ctx.fill();
    ctx.fillRect(sp[0] + 3 * s, sp[1] - 5 * s, 12 * s, 5 * s);
  }
};
// one tree: trunk + foliage clusters, each with a warm sunlit top-left and a cool shaded bottom-right, thin ink outline
const tree = (ctx: C2, x: number, y: number, s: number, h: number, seed: number, haze: number) => {
  const trunk = mixHex('#5a4030', HZ, haze), dark = mixHex('#3f6236', HZ, haze), mid = mixHex('#5b8445', HZ, haze), lit = mixHex('#93b55e', HZ, haze);
  ctx.fillStyle = trunk; ctx.fillRect(x - 0.35 * s, y - h * 0.45 * s, 0.7 * s, h * 0.45 * s);
  const n = 7;
  const blobs = Array.from({length: n}, (_, k) => {
    const a = (k / n) * Math.PI * 2 + seed;
    return {cx: x + Math.cos(a) * 2.2 * s * (0.6 + hash(seed + k) * 0.5), cy: y - h * s * 0.68 + Math.sin(a) * 1.8 * s * (0.6 + hash(seed * 2 + k) * 0.5), r: (1.7 + hash(seed + k * 3) * 1.2) * s};
  });
  blobs.push({cx: x, cy: y - h * s * 0.78, r: 2.6 * s});
  ctx.fillStyle = dark; for (const b of blobs) { ctx.beginPath(); ctx.arc(b.cx + 0.25 * s, b.cy + 0.25 * s, b.r, 0, Math.PI * 2); ctx.fill(); }
  ctx.strokeStyle = `rgba(56,38,43,${0.35 * (1 - haze)})`; ctx.lineWidth = Math.max(1, 0.12 * s);
  for (const b of blobs) {
    const g = ctx.createRadialGradient(b.cx - b.r * 0.45, b.cy - b.r * 0.5, b.r * 0.1, b.cx, b.cy, b.r);
    g.addColorStop(0, lit); g.addColorStop(0.55, mid); g.addColorStop(1, dark);
    ctx.fillStyle = g; ctx.beginPath(); ctx.arc(b.cx, b.cy, b.r, 0, Math.PI * 2); ctx.fill();
  }
};
export const drawTrees = (cam: Cam, ctx: C2, z: number) => {
  // hedge along the far end
  for (let x = -320; x < 320; x += 4) {
    const p = cam.proj([x, 0, z + 20]), d = cam.cs([x, 0, z + 20])[2];
    if (d < 1) continue;
    const s = cam.F / d, hz = 0.3;
    ctx.fillStyle = mixHex(x % 8 ? '#4f7a42' : '#5a8548', HZ, hz);
    ctx.beginPath(); ctx.arc(p[0], p[1] - 1.1 * s, 2.4 * s, Math.PI, 0); ctx.fill();
    ctx.fillRect(p[0] - 2.4 * s, p[1] - 1.1 * s, 4.8 * s, 1.1 * s);
  }
  const T = [...Array.from({length: 70}, (_, i) => ({x: -340 + i * 10 + hash(i * 1.9) * 7, z: z - hash(i * 4.4) * 40, h: 10 + hash(i * 2.7) * 10, pop: hash(i * 8.8) > 0.8, i})),
    // tree rows lining both sides of the practice ground (so every direction has something behind it)
    ...Array.from({length: 52}, (_, i) => ({x: (i % 2 ? 1 : -1) * (46 + hash(i * 3.3) * 10), z: 14 - Math.floor(i / 2) * 9.5 - hash(i * 1.1) * 4, h: 9 + hash(i * 6.1) * 9, pop: hash(i * 2.2) > 0.75, i: i + 100}))]
    .sort((a, b) => cam.cs([b.x, 0, b.z])[2] - cam.cs([a.x, 0, a.z])[2]);
  for (const t of T) {
    const [px, py, d] = cam.proj([t.x, 0, t.z]);
    if (d < 1) continue;
    const s = cam.F / d;
    if (px < -12 * s || px > W + 12 * s) continue;
    const haze = 0.32 + hash(t.i) * 0.1;
    if (t.pop) {
      const g = ctx.createLinearGradient(px - 2 * s, 0, px + 2 * s, 0);
      g.addColorStop(0, mixHex('#7ea253', HZ, haze)); g.addColorStop(1, mixHex('#3c5f34', HZ, haze));
      ctx.fillStyle = g; ctx.beginPath(); ctx.ellipse(px, py - t.h * 0.66 * s, 2.3 * s, t.h * 0.7 * s, 0, 0, Math.PI * 2); ctx.fill();
      continue;
    }
    tree(ctx, px, py, s, t.h, t.i * 1.7, haze);
  }
};
// Victorian clubhouse (white render, dark timber framing, red tile roof, veranda, chimneys, pennant)
export const drawClubhouse = (cam: Cam, ctx: C2, at: V, f: number) => {
  const [cx, , cz] = at, w = 16, dpt = 9, h = 5.5, rh = 3.6;
  const F = (pts: V[], fill: string | CanvasGradient, lw = 2) => {
    const p = cam.poly(pts); if (p.length < 3) return;
    path(ctx, p); ctx.fillStyle = fill; ctx.fill(); ctx.strokeStyle = 'rgba(56,38,43,0.8)'; ctx.lineWidth = lw; ctx.lineJoin = 'round'; ctx.stroke();
  };
  const x0 = cx - w / 2, x1 = cx + w / 2, z0 = cz - dpt / 2, z1 = cz + dpt / 2;
  if (cam.cs([cx, h, cz])[2] < 1) return;
  // side wall facing the range (+x) and front (+z)
  F([[x1, 0, z0], [x1, 0, z1], [x1, h, z1], [x1, h, z0]], '#d9cfb8');
  F([[x0, 0, z1], [x1, 0, z1], [x1, h, z1], [x0, h, z1]], '#efe6d0');
  F([[x1, h, z0], [x1, h, z1], [x1, h + rh, cz]], '#d9cfb8'); // gable
  // timber framing + windows on the front
  for (let k = 0; k <= 8; k++) line3(cam, ctx, [[x0 + (k * w) / 8, 0.3, z1 + 0.02], [x0 + (k * w) / 8, h, z1 + 0.02]], 'rgba(80,52,38,0.9)', 1.6);
  line3(cam, ctx, [[x0, h * 0.55, z1 + 0.02], [x1, h * 0.55, z1 + 0.02]], 'rgba(80,52,38,0.9)', 1.6);
  for (let k = 0; k < 6; k++) {
    const wx = x0 + 1.2 + k * 2.6;
    F([[wx, 3.3, z1 + 0.03], [wx + 1.1, 3.3, z1 + 0.03], [wx + 1.1, 4.7, z1 + 0.03], [wx, 4.7, z1 + 0.03]], '#4e6372', 1.2);
    line3(cam, ctx, [[wx + 0.55, 3.3, z1 + 0.04], [wx + 0.55, 4.7, z1 + 0.04]], '#f2ece0', 1);
  }
  // roof (two slopes; the near one is lit)
  const rg = ctx.createLinearGradient(0, cam.proj([cx, h + rh, cz])[1], 0, cam.proj([cx, h, z1 + 1])[1]);
  rg.addColorStop(0, '#b45a3e'); rg.addColorStop(1, '#8c4030');
  F([[x0 - 0.6, h, z1 + 1], [x1 + 0.6, h, z1 + 1], [x1 + 0.6, h + rh, cz], [x0 - 0.6, h + rh, cz]], rg);
  for (let k = 1; k < 6; k++) line3(cam, ctx, [[x0 - 0.6, h + (rh * k) / 6, z1 + 1 - ((dpt / 2 + 1) * k) / 6], [x1 + 0.6, h + (rh * k) / 6, z1 + 1 - ((dpt / 2 + 1) * k) / 6]], 'rgba(90,40,30,0.5)', 1);
  for (const xx of [x0 + 3, x1 - 4]) {
    F([[xx, h + rh * 0.5, cz + 1], [xx + 0.9, h + rh * 0.5, cz + 1], [xx + 0.9, h + rh + 1.4, cz + 1], [xx, h + rh + 1.4, cz + 1]], '#9a5a44', 1.4);
    // a thin curl of smoke
    const p = cam.proj([xx + 0.45, h + rh + 1.6, cz + 1]), d = cam.cs([xx, h, cz])[2], s = cam.F / d;
    ctx.strokeStyle = 'rgba(240,236,230,0.35)'; ctx.lineWidth = 0.5 * s; ctx.beginPath(); ctx.moveTo(p[0], p[1]);
    for (let k = 1; k < 6; k++) ctx.lineTo(p[0] + Math.sin(k * 1.2 + f * 0.08) * 0.6 * s + k * 0.8 * s, p[1] - k * 1.2 * s);
    ctx.stroke();
  }
  // veranda along the front: posts, rail, flat roof, shade underneath
  F([[x0, 2.6, z1 + 2.2], [x1, 2.6, z1 + 2.2], [x1, 2.75, z1], [x0, 2.75, z1]], '#e9dfc8', 1.4);
  F([[x0, 0, z1], [x1, 0, z1], [x1, 2.6, z1 + 0.01], [x0, 2.6, z1 + 0.01]], 'rgba(60,50,60,0.25)', 0);
  for (let k = 0; k <= 8; k++) line3(cam, ctx, [[x0 + (k * w) / 8, 0, z1 + 2.2], [x0 + (k * w) / 8, 2.6, z1 + 2.2]], '#f6f0e4', 1.8);
  line3(cam, ctx, [[x0, 0.9, z1 + 2.2], [x1, 0.9, z1 + 2.2]], '#f6f0e4', 1.4);
  // flag pole with the club pennant
  const fp = cam.proj([x1 + 3, 0, z1 + 3]), ft = cam.proj([x1 + 3, 11, z1 + 3]), d = cam.cs([x1 + 3, 11, z1 + 3])[2], s = cam.F / d;
  ctx.strokeStyle = '#f2ece0'; ctx.lineWidth = Math.max(1, 0.12 * s); ctx.beginPath(); ctx.moveTo(fp[0], fp[1]); ctx.lineTo(ft[0], ft[1]); ctx.stroke();
  ctx.fillStyle = '#1f4e7a'; ctx.beginPath(); ctx.moveTo(ft[0], ft[1]);
  ctx.quadraticCurveTo(ft[0] + 1.5 * s, ft[1] + (0.3 + Math.sin(f * 0.3) * 0.2) * s, ft[0] + 3 * s, ft[1] + (0.7 + Math.sin(f * 0.3 + 1) * 0.3) * s);
  ctx.lineTo(ft[0], ft[1] + 1.4 * s); ctx.fill();
};
export const drawBirds = (cam: Cam, ctx: C2, f: number) => {
  for (let i = 0; i < 6; i++) {
    const P: V = [-60 + f * 0.25 + i * 3 + hash(i) * 4, 34 + hash(i * 3) * 6 - i * 0.5, -150 - i * 2];
    const [x, y, d] = cam.proj(P);
    if (d < 1) continue;
    const s = (cam.F * 0.6) / d, fl = Math.sin(f * 0.7 + i * 1.3) * 0.5;
    ctx.strokeStyle = 'rgba(60,50,60,0.7)'; ctx.lineWidth = Math.max(1.2, s * 0.12); ctx.lineCap = 'round';
    ctx.beginPath(); ctx.moveTo(x - s, y - s * fl); ctx.quadraticCurveTo(x - s * 0.4, y - s * 0.4, x, y); ctx.quadraticCurveTo(x + s * 0.4, y - s * 0.4, x + s, y - s * fl); ctx.stroke();
  }
};
// distance board ("100 YDS") + optional red target flag on the centre line, both with sun shadows
export const drawBoard = (cam: Cam, ctx: C2, yd: number, x: number, flag: boolean, f: number, sunDir: V) => {
  const z = -yd * YD;
  const post = (P: V, h: number, col: string, wdt: number) => {
    const [ax, ay, ad] = cam.proj(P), [bx, by] = cam.proj(add(P, [0, h, 0]));
    if (ad < 0.5) return;
    const sh = add(P, mul([sunDir[0], 0, sunDir[2]], h / -sunDir[1])), [sx, sy] = cam.proj(sh);
    ctx.strokeStyle = 'rgba(40,60,30,0.35)'; ctx.lineWidth = Math.max(1.5, (cam.F * wdt) / ad); ctx.lineCap = 'round';
    ctx.beginPath(); ctx.moveTo(ax, ay); ctx.lineTo(sx, sy); ctx.stroke();
    ctx.strokeStyle = INK; ctx.lineWidth = Math.max(2, (cam.F * wdt * 1.6) / ad);
    ctx.beginPath(); ctx.moveTo(ax, ay); ctx.lineTo(bx, by); ctx.stroke();
    ctx.strokeStyle = col; ctx.lineWidth = Math.max(1, (cam.F * wdt) / ad);
    ctx.beginPath(); ctx.moveTo(ax, ay); ctx.lineTo(bx, by); ctx.stroke();
  };
  post([x, 0, z], 1.6, '#8a6440', 0.06);
  if (cam.cs([x, 1.3, z])[2] > 0.5) onPlane(cam, ctx, [x - 0.55, 1.62, z + 0.04], [1, 0, 0], [0, -1, 0], 1.1 / 300, (c) => {
    c.fillStyle = '#f2ecdc'; c.strokeStyle = INK; c.lineWidth = 8;
    c.beginPath(); c.roundRect(0, 0, 300, 150, 8); c.fill(); c.stroke();
    c.strokeStyle = 'rgba(120,100,80,0.35)'; c.lineWidth = 2; for (let k = 1; k < 4; k++) { c.beginPath(); c.moveTo(8, k * 37); c.lineTo(292, k * 37 + 3); c.stroke(); } // planks
    c.fillStyle = '#2a2224'; c.font = '900 92px Georgia, serif'; c.textAlign = 'center'; c.fillText(String(yd), 150, 92);
    c.font = '700 34px Georgia, serif'; c.fillText('YDS', 150, 134);
  });
  if (flag) {
    post([0, 0, z], 2.4, '#efe9dc', 0.035);
    const [tx, ty, td] = cam.proj([0, 2.4, z]);
    if (td > 0.5) {
      const s = cam.F / td, wv = (k: number) => Math.sin(f * 0.35 + k * 2.2) * 0.07 * k;
      ctx.beginPath(); ctx.moveTo(tx, ty);
      ctx.quadraticCurveTo(tx + 0.3 * s, ty + (0.05 + wv(0.5)) * s, tx + 0.62 * s, ty + (0.16 + wv(1)) * s);
      ctx.quadraticCurveTo(tx + 0.3 * s, ty + (0.3 + wv(0.5)) * s, tx, ty + 0.4 * s); ctx.closePath();
      ctx.fillStyle = '#c9392c'; ctx.fill(); ctx.strokeStyle = INK; ctx.lineWidth = Math.max(1.5, 0.02 * s); ctx.stroke();
    }
  }
};
// wooden sand box (wet sand, they pinch a cone to tee up on) + a scoop
export const drawSandBox = (cam: Cam, ctx: C2, at: V) => {
  const s = 0.32, h = 0.22;
  const face = (pts: V[], fill: string) => {
    const p = cam.poly(pts); if (p.length < 3) return;
    path(ctx, p); ctx.fillStyle = fill; ctx.fill(); ctx.strokeStyle = INK; ctx.lineWidth = 2.4; ctx.lineJoin = 'round'; ctx.stroke();
  };
  const x0 = at[0] - s / 2, x1 = at[0] + s / 2, z0 = at[2] - s / 2, z1 = at[2] + s / 2;
  face([[x0, 0, z1], [x1, 0, z1], [x1, h, z1], [x0, h, z1]], '#9a6a3e');
  if (cam.p[0] > x1) face([[x1, 0, z1], [x1, 0, z0], [x1, h, z0], [x1, h, z1]], '#7d5530');
  if (cam.p[0] < x0) face([[x0, 0, z0], [x0, 0, z1], [x0, h, z1], [x0, h, z0]], '#7d5530');
  face([[x0, h, z0], [x1, h, z0], [x1, h, z1], [x0, h, z1]], '#8a5c34');
  face([[x0 + 0.03, h, z0 + 0.03], [x1 - 0.03, h, z0 + 0.03], [x1 - 0.03, h, z1 - 0.03], [x0 + 0.03, h, z1 - 0.03]], '#cdb27a');
  line3(cam, ctx, [[x0, h * 0.5, z1 + 0.001], [x1, h * 0.5, z1 + 0.001]], 'rgba(60,35,20,0.5)', 1.6);
};
// tilted cylinder (golf bag)
const cyl = (cam: Cam, ctx: C2, a: V, b: V, r: number, fill: string, top: string) => {
  const pa = cam.proj(a), pb = cam.proj(b);
  if (pa[2] < 0.3 || pb[2] < 0.3) return;
  const ra = (cam.F * r) / pa[2], rb = (cam.F * r) / pb[2], ang = Math.atan2(pb[1] - pa[1], pb[0] - pa[0]) + Math.PI / 2;
  const ux = Math.cos(ang), uy = Math.sin(ang);
  ctx.beginPath(); ctx.moveTo(pa[0] - ux * ra, pa[1] - uy * ra); ctx.lineTo(pb[0] - ux * rb, pb[1] - uy * rb); ctx.lineTo(pb[0] + ux * rb, pb[1] + uy * rb); ctx.lineTo(pa[0] + ux * ra, pa[1] + uy * ra); ctx.closePath();
  const g = ctx.createLinearGradient(pa[0] - ux * ra, pa[1] - uy * ra, pa[0] + ux * ra, pa[1] + uy * ra);
  g.addColorStop(0, fill); g.addColorStop(1, mixHex(fill, '#3a2a30', 0.45));
  ctx.fillStyle = g; ctx.fill(); ctx.strokeStyle = INK; ctx.lineWidth = 2.4; ctx.stroke();
  ctx.beginPath(); ctx.ellipse(pb[0], pb[1], rb, rb * 0.45, ang, 0, Math.PI * 2); ctx.fillStyle = top; ctx.fill(); ctx.stroke();
  return {pb, rb, ang};
};
// foreground: a slatted bench with two canvas pencil bags (hickory clubs sticking out), a tweed jacket over the back
export const drawBench = (cam: Cam, ctx: C2, at: V) => {
  const [x, , z] = at, L = 1.6;
  const pl = (y0: number, y1: number, zz0: number, zz1: number, col: string) => {
    const p = cam.poly([[x - L / 2, y1, zz0], [x + L / 2, y1, zz0], [x + L / 2, y1, zz1], [x - L / 2, y1, zz1]]);
    if (p.length > 2) { path(ctx, p); ctx.fillStyle = col; ctx.fill(); ctx.strokeStyle = INK; ctx.lineWidth = 2; ctx.stroke(); }
    const q = cam.poly([[x - L / 2, y0, zz1], [x + L / 2, y0, zz1], [x + L / 2, y1, zz1], [x - L / 2, y1, zz1]]);
    if (q.length > 2) { path(ctx, q); ctx.fillStyle = mixHex(col, '#2a1a1a', 0.3); ctx.fill(); ctx.strokeStyle = INK; ctx.stroke(); }
  };
  for (const lx of [-L / 2 + 0.1, L / 2 - 0.1]) for (const lz of [z - 0.18, z + 0.18]) line3(cam, ctx, [[x + lx, 0, lz], [x + lx, 0.42, lz]], '#4a3020', 5);
  for (let k = 0; k < 3; k++) pl(0.4, 0.44, z - 0.2 + k * 0.14, z - 0.08 + k * 0.14, '#9b6a40');
  for (const lx of [-L / 2 + 0.1, L / 2 - 0.1]) line3(cam, ctx, [[x + lx, 0.44, z - 0.2], [x + lx, 0.9, z - 0.25]], '#4a3020', 5);
  pl(0.7, 0.78, z - 0.27, z - 0.24, '#9b6a40'); pl(0.82, 0.9, z - 0.29, z - 0.26, '#9b6a40');
  // jacket draped over the backrest
  const jp = cam.poly([[x - 0.55, 0.9, z - 0.26], [x - 0.15, 0.92, z - 0.26], [x - 0.12, 0.5, z - 0.22], [x - 0.6, 0.55, z - 0.22]]);
  if (jp.length > 2) { path(ctx, jp); ctx.fillStyle = '#7a6248'; ctx.fill(); ctx.strokeStyle = INK; ctx.lineWidth = 2.2; ctx.stroke(); }
  // two bags leaning on the bench, club heads poking out of the top
  for (const [bx, col] of [[0.25, '#cdb58a'], [0.55, '#b89a6c']] as const) {
    const a: V = [x + bx, 0, z + 0.32], b: V = [x + bx - 0.06, 0.82, z + 0.12];
    const c = cyl(cam, ctx, a, b, 0.09, col, '#3a2a22');
    cyl(cam, ctx, a, add(a, [0, 0.12, -0.03]), 0.092, '#6a4026', '#6a4026'); // leather base
    line3(cam, ctx, [lerpV(a, b, 0.55), add(lerpV(a, b, 0.55), [0.01, 0, 0.09])], '#6a4026', 3); // strap
    if (c) for (let k = 0; k < 4; k++) {
      const t = add(b, [(k - 1.5) * 0.03, 0.12 + hash(k + bx) * 0.08, -0.02]);
      line3(cam, ctx, [b, t], '#a7774a', 2.5);
      const p = cam.proj(t), s = (cam.F * 0.03) / p[2];
      ctx.fillStyle = k % 2 ? '#5a3220' : '#9aa0a6'; ctx.beginPath(); ctx.ellipse(p[0] + s * 0.4, p[1], s, s * 0.45, -0.3, 0, Math.PI * 2); ctx.fill(); ctx.strokeStyle = INK; ctx.lineWidth = 1.6; ctx.stroke();
    }
  }
};

// ------------------------------------------------------------------ balls
export const drawSmallBall = (cam: Cam, ctx: C2, P: V, sunDir: V, trail: V[]) => {
  const tp = trail.map((q) => cam.proj(q)).filter((q) => q[2] > 0.5);
  if (tp.length > 1) {
    ctx.lineCap = 'round';
    for (let i = 1; i < tp.length; i++) {
      const k = i / (tp.length - 1);
      ctx.strokeStyle = `rgba(255,255,255,${0.75 * k * k})`; ctx.lineWidth = Math.max(2, 7 * k);
      ctx.beginPath(); ctx.moveTo(tp[i - 1][0], tp[i - 1][1]); ctx.lineTo(tp[i][0], tp[i][1]); ctx.stroke();
    }
  }
  const [x, y, d] = cam.proj(P);
  if (d < 0.3) return;
  const R = Math.max(7, (cam.F * BR) / d);
  const gl = ctx.createRadialGradient(x, y, 0, x, y, R * 3); gl.addColorStop(0, 'rgba(255,255,255,0.5)'); gl.addColorStop(1, 'rgba(255,255,255,0)');
  ctx.fillStyle = gl; ctx.fillRect(x - R * 3, y - R * 3, R * 6, R * 6);
  ctx.fillStyle = '#fbfbf6'; ctx.beginPath(); ctx.arc(x, y, R, 0, Math.PI * 2); ctx.fill();
  ctx.fillStyle = 'rgba(140,150,160,0.6)'; ctx.beginPath(); ctx.arc(x + R * 0.25, y + R * 0.25, R * 0.7, 0, Math.PI * 2); ctx.fill();
  ctx.fillStyle = '#ffffff'; ctx.beginPath(); ctx.arc(x - R * 0.3, y - R * 0.3, R * 0.45, 0, Math.PI * 2); ctx.fill();
  ctx.strokeStyle = INK; ctx.lineWidth = Math.max(1.5, R * 0.18); ctx.beginPath(); ctx.arc(x, y, R, 0, Math.PI * 2); ctx.stroke();
};
export const ballShadow = (cam: Cam, ctx: C2, P: V, sunDir: V) => {
  const g = P[1] / -sunDir[1], S: V = [P[0] + sunDir[0] * g, 0.001, P[2] + sunDir[2] * g];
  const [sx, sy, sd] = cam.proj(S);
  if (sd < 0.05) return;
  const r = Math.max(2, (cam.F * BR * 1.1) / sd) * (1 + P[1] * 0.08), a = 0.45 * Math.exp(-P[1] / 6);
  const gr = ctx.createRadialGradient(sx, sy, 0, sx, sy, r * 1.4);
  gr.addColorStop(0, `rgba(25,45,20,${a})`); gr.addColorStop(1, 'rgba(25,45,20,0)');
  ctx.save(); ctx.translate(sx, sy); ctx.scale(1.4, 0.55); ctx.translate(-sx, -sy);
  ctx.fillStyle = gr; ctx.beginPath(); ctx.arc(sx, sy, r * 1.4, 0, Math.PI * 2); ctx.fill(); ctx.restore();
};
// the hero ball up close: high-gloss smooth surface mirroring the scene (sky above, grass below, a crisp horizon line),
// crisp sun specular, maker's stamp turning with the spin, optional light sweep + star glint
const drawBallHQ = (cam: Cam, ctx: C2, C: V, sunDir: V, o: {phi: number; sweep: number | null; star: number}) => {
  const [x, y, d] = cam.proj(C);
  if (d < 0.05) return;
  const R = (cam.F * BR) / d, toSun = mul(sunDir, -1);
  const q = cam.proj(add(C, mul(toSun, BR)));
  let ux = q[0] - x, uy = q[1] - y; const ul = Math.hypot(ux, uy) || 1; ux /= ul; uy /= ul;
  ctx.save(); ctx.beginPath(); ctx.arc(x, y, R, 0, Math.PI * 2); ctx.clip();
  const g = ctx.createRadialGradient(x + ux * R * 0.35, y + uy * R * 0.35, R * 0.05, x, y, R * 1.15);
  g.addColorStop(0, '#ffffff'); g.addColorStop(0.5, '#f6f6f1'); g.addColorStop(0.8, '#d5dad6'); g.addColorStop(1, '#a3aba8');
  ctx.fillStyle = g; ctx.fillRect(x - R, y - R, 2 * R, 2 * R);
  // mirrored world: blue sky band at the top, green grass band at the bottom, a crisp horizon (only a polished ball does this)
  const hy = y + R * 0.12;
  const gs = ctx.createLinearGradient(0, y - R, 0, hy);
  gs.addColorStop(0, 'rgba(90,150,210,0.42)'); gs.addColorStop(1, 'rgba(200,220,235,0.12)');
  ctx.fillStyle = gs; ctx.beginPath(); ctx.ellipse(x, hy, R * 1.2, R * 1.2, 0, Math.PI, 0); ctx.fill();
  const gg = ctx.createLinearGradient(0, hy, 0, y + R);
  gg.addColorStop(0, 'rgba(110,150,70,0.45)'); gg.addColorStop(1, 'rgba(80,120,50,0.7)');
  ctx.fillStyle = gg; ctx.beginPath(); ctx.ellipse(x, hy, R * 1.2, R * 0.95, 0, 0, Math.PI); ctx.fill();
  ctx.strokeStyle = 'rgba(70,90,60,0.4)'; ctx.lineWidth = R * 0.012;
  ctx.beginPath(); ctx.ellipse(x, hy, R * 0.98, R * 0.16, 0, 0, Math.PI); ctx.stroke();
  // maker's stamp
  const ph = ((o.phi + Math.PI) % (Math.PI * 2) + Math.PI * 2) % (Math.PI * 2) - Math.PI, cp = Math.cos(ph);
  if (cp > 0.08) {
    ctx.save(); ctx.translate(x + Math.sin(ph) * R * 0.62, y - R * 0.05); ctx.scale(cp, 1);
    ctx.globalAlpha = 0.6 * cp; ctx.fillStyle = '#9b2f27'; ctx.font = `900 ${R * 0.22}px Georgia, serif`; ctx.textAlign = 'center';
    ctx.fillText('No.1', 0, R * 0.08); ctx.restore();
  }
  if (o.sweep !== null) {
    const bx = x - R * 1.6 + o.sweep * R * 3.2;
    const sw = ctx.createLinearGradient(bx - R * 0.25, y - R * 0.7, bx + R * 0.25, y + R * 0.7);
    sw.addColorStop(0, 'rgba(255,255,255,0)'); sw.addColorStop(0.5, 'rgba(255,255,255,0.9)'); sw.addColorStop(1, 'rgba(255,255,255,0)');
    ctx.fillStyle = sw; ctx.fillRect(x - R, y - R, 2 * R, 2 * R);
  }
  // crisp sun specular with a soft halo + a warm bounce from the sand tee at the bottom
  const sxp = x + ux * R * 0.52, syp = y + uy * R * 0.52;
  const halo = ctx.createRadialGradient(sxp, syp, 0, sxp, syp, R * 0.45);
  halo.addColorStop(0, 'rgba(255,255,255,0.9)'); halo.addColorStop(1, 'rgba(255,255,255,0)');
  ctx.fillStyle = halo; ctx.fillRect(x - R, y - R, 2 * R, 2 * R);
  ctx.fillStyle = '#ffffff'; ctx.beginPath(); ctx.ellipse(sxp, syp, R * 0.1, R * 0.065, Math.atan2(uy, ux), 0, Math.PI * 2); ctx.fill();
  const bn = ctx.createRadialGradient(x, y + R, 0, x, y + R, R * 0.6);
  bn.addColorStop(0, 'rgba(240,210,150,0.45)'); bn.addColorStop(1, 'rgba(240,210,150,0)');
  ctx.fillStyle = bn; ctx.fillRect(x - R, y - R, 2 * R, 2 * R);
  ctx.restore();
  ctx.strokeStyle = INK; ctx.lineWidth = Math.max(2.5, R * 0.028); ctx.beginPath(); ctx.arc(x, y, R, 0, Math.PI * 2); ctx.stroke();
  if (o.star > 0) {
    const s = R * 1.4 * o.star;
    ctx.save(); ctx.globalCompositeOperation = 'lighter'; ctx.fillStyle = 'rgba(255,248,225,0.95)'; ctx.beginPath();
    for (let i = 0; i < 8; i++) { const a = (i / 8) * Math.PI * 2 - Math.PI / 2 + o.star * 0.4, rr = i % 2 ? s * 0.1 : s; ctx.lineTo(sxp + Math.cos(a) * rr, syp + Math.sin(a) * rr); }
    ctx.closePath(); ctx.fill(); ctx.restore();
  }
};
// sand tee: a pinched cone of damp sand with grains
export const drawTee = (cam: Cam, ctx: C2, P: V) => {
  const b = cam.proj([P[0], 0, P[2]]), t = cam.proj([P[0], P[1] - BR * 0.75, P[2]]);
  if (b[2] < 0.05) return;
  const r = (cam.F * 0.019) / b[2];
  const g = ctx.createLinearGradient(b[0] - r, 0, b[0] + r, 0);
  g.addColorStop(0, '#e4cc94'); g.addColorStop(1, '#a98c58');
  ctx.fillStyle = g; ctx.strokeStyle = INK; ctx.lineWidth = Math.max(1, r * 0.05);
  ctx.beginPath(); ctx.moveTo(b[0] - r, b[1]); ctx.quadraticCurveTo(b[0] - r * 0.25, t[1] + (b[1] - t[1]) * 0.25, t[0] - r * 0.3, t[1]);
  ctx.lineTo(t[0] + r * 0.3, t[1]); ctx.quadraticCurveTo(b[0] + r * 0.25, t[1] + (b[1] - t[1]) * 0.25, b[0] + r, b[1]);
  ctx.quadraticCurveTo(b[0], b[1] + r * 0.2, b[0] - r, b[1]); ctx.fill(); ctx.stroke();
  if (r > 8) for (let i = 0; i < 40; i++) {
    const gx = b[0] + (hash(i * 1.3) - 0.5) * r * 2.6, gy = b[1] + (hash(i * 2.9) - 0.4) * r * 0.5;
    ctx.fillStyle = i % 3 ? 'rgba(210,180,120,0.9)' : 'rgba(150,120,80,0.9)';
    ctx.beginPath(); ctx.arc(gx, gy, r * 0.03 + hash(i) * r * 0.03, 0, Math.PI * 2); ctx.fill();
  }
};
// grass blades around the hero tee (short fairway grass, 1-3.5 cm), each tapered, lit top-left, swaying a little
export type Blade = {p: V; h: number; lx: number; lz: number; c: number; w: number; dry: boolean};
export const makeBlades = (c: V): Blade[] => Array.from({length: 5200}, (_, i) => {
  const rr = Math.pow(hash(i * 1.17), 0.7) * 1.1, a = hash(i * 2.31) * Math.PI * 2;
  return {p: [c[0] + Math.cos(a) * rr * 0.8, 0, c[2] + Math.sin(a) * rr - 0.15], h: 0.01 + hash(i * 3.7) * 0.025 * (rr < 0.05 ? 0.4 : 1),
    lx: (hash(i * 4.1) - 0.5) * 0.7, lz: (hash(i * 5.3) - 0.5) * 0.7, c: hash(i * 6.7), w: 0.0011 + hash(i * 7.9) * 0.0012, dry: hash(i * 8.3) > 0.9};
});
export const drawBlades = (cam: Cam, ctx: C2, bl: Blade[], f: number, hide: (b: Blade) => boolean) => {
  for (const b of bl) {
    if (hide(b)) continue;
    const sway = Math.sin(f * 0.12 + b.p[0] * 40 + b.p[2] * 30) * 0.12;
    const tip: V = [b.p[0] + (b.lx + sway) * b.h, b.h, b.p[2] + b.lz * b.h];
    const p0 = cam.proj(b.p), p1 = cam.proj(tip);
    if (p0[2] < 0.03 || p1[2] < 0.03) continue;
    const wpx = (cam.F * b.w) / p0[2];
    if (Math.hypot(p1[0] - p0[0], p1[1] - p0[1]) < 1.2) continue;
    const ang = Math.atan2(p1[1] - p0[1], p1[0] - p0[0]) + Math.PI / 2, nx = Math.cos(ang) * wpx, ny = Math.sin(ang) * wpx;
    const mid = [(p0[0] + p1[0]) / 2 + nx * 0.4, (p0[1] + p1[1]) / 2 + ny * 0.4];
    const base = b.dry ? [176, 160, 96] : [lerp(70, 128, b.c), lerp(118, 168, b.c), lerp(44, 70, b.c)];
    const g = ctx.createLinearGradient(p0[0], p0[1], p1[0], p1[1]);
    g.addColorStop(0, `rgb(${base[0] * 0.55},${base[1] * 0.55},${base[2] * 0.55})`); g.addColorStop(1, `rgb(${Math.min(255, base[0] * 1.15)},${Math.min(255, base[1] * 1.12)},${base[2]})`);
    ctx.fillStyle = g;
    ctx.beginPath(); ctx.moveTo(p0[0] - nx, p0[1] - ny); ctx.quadraticCurveTo(mid[0], mid[1], p1[0], p1[1]); ctx.quadraticCurveTo(mid[0] + nx * 0.5, mid[1] + ny * 0.5, p0[0] + nx, p0[1] + ny); ctx.closePath(); ctx.fill();
  }
};
// persimmon driver head coming through in the close-up (3D, along the target line) with a motion smear
const CLUB_K: [number, V][] = [[42, [0, 0.12, 0.42]], [44, [0, 0.035, 0.16]], [45.5, [0, 0.01, 0.045]], [46, [0, 0.008, 0.03]], [47, [0, 0.035, -0.16]], [48.5, [0, 0.13, -0.42]]];
export const clubPos = (f: number, tee: V): V | null => {
  if (f < CLUB_K[0][0] || f > 47.3) return null; // gone once the camera turns with the ball
  let i = 0; while (i < CLUB_K.length - 2 && f >= CLUB_K[i + 1][0]) i++;
  const [fa, a] = CLUB_K[i], [fb, b] = CLUB_K[i + 1], t = (f - fa) / (fb - fa);
  return add(tee, lerpV(a, b, t));
};
export const drawClubHead = (cam: Cam, ctx: C2, P: V, op: number) => {
  const shaftTop = add(P, [0.04, 0.9, 0.32]);
  const p = cam.proj(P), q = cam.proj(add(P, mul(norm(sub(shaftTop, P)), 0.25)));
  if (p[2] < 0.06) return;
  const s = cam.F / p[2], a = cam.proj(add(P, [-0.055, 0, 0])), b = cam.proj(add(P, [0.055, 0, 0]));
  ctx.save(); ctx.globalAlpha = op;
  ctx.strokeStyle = INK; ctx.lineWidth = 0.014 * s; ctx.lineCap = 'round'; ctx.beginPath(); ctx.moveTo(b[0], b[1]); ctx.lineTo(q[0], q[1]); ctx.stroke();
  ctx.strokeStyle = '#a7774a'; ctx.lineWidth = 0.008 * s; ctx.stroke();
  // seen from the toe side: a deep persimmon head (rounded back, flat face towards the ball), brass sole plate, face insert
  const hw = 0.046 * s / 2, hh = 0.036 * s / 2;
  ctx.translate(p[0], p[1]);
  const g = ctx.createLinearGradient(0, -hh, 0, hh); g.addColorStop(0, '#9a6038'); g.addColorStop(0.6, '#5e3420'); g.addColorStop(1, '#3a1e12');
  ctx.fillStyle = g; ctx.strokeStyle = INK; ctx.lineWidth = Math.max(2, 0.003 * s);
  ctx.beginPath(); ctx.moveTo(hw * 0.9, -hh * 0.9); ctx.lineTo(hw, hh * 0.7); ctx.quadraticCurveTo(hw, hh, hw * 0.6, hh);
  ctx.lineTo(-hw * 0.5, hh); ctx.bezierCurveTo(-hw * 1.25, hh, -hw * 1.25, -hh * 1.1, -hw * 0.2, -hh * 1.05); ctx.quadraticCurveTo(hw * 0.5, -hh * 1.1, hw * 0.9, -hh * 0.9);
  ctx.closePath(); ctx.fill(); ctx.stroke();
  ctx.fillStyle = '#d9b45e'; ctx.fillRect(-hw * 0.6, hh * 0.72, hw * 1.4, hh * 0.22); // brass sole plate
  ctx.fillStyle = '#e9dcc0'; ctx.fillRect(hw * 0.78, -hh * 0.5, hw * 0.16, hh * 0.9); // bone face insert
  ctx.strokeStyle = 'rgba(255,230,190,0.55)'; ctx.lineWidth = Math.max(1, 0.002 * s); ctx.beginPath(); ctx.moveTo(-hw * 0.6, -hh * 0.8); ctx.quadraticCurveTo(0, -hh * 0.95, hw * 0.7, -hh * 0.75); ctx.stroke(); // varnish highlight
  ctx.restore();
};

// ------------------------------------------------------------------ variants
const SUN_A = norm([0.6, -0.72, -0.2]), SUN_B = norm([0.45, -0.75, 0.3]);
const GA: Golfer[] = [-1.25, 0, 1.25].map((x, i) => ({at: [x, 0, 0] as V, look: BACK_LOOKS[i], fi: [4, 46, 9][i]}));
const SHOTS_A: Shot[] = GA.map((g, i) => ({tee: add(g.at, [0.02, 0.031, -0.32]) as V, apex: [17, 22, 18][i], T: [64, 60, 64][i],
  land: [[-5.5, 0, -84], [0.6, 0, -121], [6, 0, -88]][i] as V, roll: [[-5.9, 0.021, -90], [0.7, 0.021, -129], [6.4, 0.021, -94]][i] as V, fi: g.fi}));
const HT = SHOTS_A[1].tee;
const CLOSE_P: V = add(HT, [0.2, 0.035, 0.03]), CLOSE_T: V = add(HT, [0, -0.012, 0.016]); // macro from the side: down range = screen right
const W0 = {pos: [0, 3.7, 7.4] as V, tg: [0, -1.0, -14] as V}, W1 = {pos: [0, 3.6, 7.0] as V, tg: [0, -0.75, -14] as V};
const camA = (f: number) => {
  if (f < 15) { const t = f / 15; return {pos: lerpV(W0.pos, W1.pos, t), tg: lerpV(W0.tg, W1.tg, t), fov: 50}; }
  if (f < 24) { // "the smoother": fast punch-in onto the middle ball (curved path: drop down first, then in)
    const k = Easing.out(Easing.cubic)((f - 15) / 9), kd = Easing.out(Easing.quad)((f - 15) / 9);
    const pos: V = [lerp(W1.pos[0], CLOSE_P[0], k), lerp(W1.pos[1], CLOSE_P[1], kd), lerp(W1.pos[2], CLOSE_P[2], k)];
    return {pos, tg: lerpV(W1.tg, CLOSE_T, Easing.out(Easing.cubic)(Math.min(1, (f - 15) / 6))), fov: 50};
  }
  const creepEnd = add(CLOSE_P, [-0.035, -0.006, 0]);
  if (f < 46) { const t = (f - 24) / 22; return {pos: lerpV(CLOSE_P, creepEnd, t), tg: CLOSE_T, fov: 50}; }
  // strike: the camera stays at the tee and TURNS with the ball (follow pan, no chase, no cut).
  // The turn is a critically damped spring on yaw/pitch (measured: max ~12 deg/frame, soft start and settle, ball back
  // in frame at f53, centred from ~f60) instead of snapping onto the ball (that was 65 deg in one frame = the judder).
  const r = f - 46, lens = lerp(50, 9, Easing.inOut(Easing.cubic)(clamp01((r - 4) / 56))); // long lens for the far ball
  const [yaw, pit] = panA(f);
  const d: V = [Math.sin(yaw) * Math.cos(pit), Math.sin(pit), -Math.cos(yaw) * Math.cos(pit)];
  const pos = posA(f);
  return {pos, tg: add(pos, mul(d, 10)), fov: lens};
};
const CREEP_END: V = add(CLOSE_P, [-0.035, -0.006, 0]);
const posA = (f: number): V => add(CREEP_END, mul([0.03, 0.22, 0.3], Easing.out(Easing.cubic)(clamp01((f - 46) / 22))));
const angA = (f: number): [number, number] => { // where the camera WANTS to look: at the ball, ball a bit above centre in flight
  const b = ballAt(SHOTS_A[1], f).p, q = sub(b, posA(f)), D = len(q);
  const d = norm(add(q, [0, -(0.005 + 0.035 * clamp01(b[1] / 4)) * D, 0]));
  return [Math.atan2(d[0], -d[2]), Math.asin(d[1])];
};
const PAN_W = 0.4, PAN_DT = 0.05, PAN_CACHE = new Map<number, [number, number]>();
const panA = (f: number): [number, number] => {
  const key = Math.round(f * 100);
  const hit = PAN_CACHE.get(key); if (hit) return hit;
  const d0 = norm(sub(CLOSE_T, CREEP_END));
  let y = Math.atan2(d0[0], -d0[2]), p = Math.asin(d0[1]), vy = 0, vp = 0;
  for (let t = 46; t < f - 1e-9; t += PAN_DT) {
    const [ty, tp] = angA(t);
    vy += (PAN_W * PAN_W * (ty - y) - 2 * PAN_W * vy) * PAN_DT; vp += (PAN_W * PAN_W * (tp - p) - 2 * PAN_W * vp) * PAN_DT;
    y += vy * PAN_DT; p += vp * PAN_DT;
  }
  const out: [number, number] = [y, p]; PAN_CACHE.set(key, out); return out;
};
const CFG_A: Cfg = {
  sunDir: SUN_A, golfers: GA, shots: SHOTS_A, hero: 1, cam: camA, club: true, bench: true, close: {from: 15, to: 50},
  boards: [{yd: 50, x: 7, flag: false}, {yd: 100, x: 7, flag: true}, {yd: 150, x: 7, flag: false}, {yd: 200, x: 7, flag: true}],
  caps: [[0, 'Everyone'], [9, 'knew'], [18, 'the smoother'], [37, 'the ball,'], [58, 'the farther'], [70, 'it flies.'], [104, '']],
  sfx: [
    {f: 4, s: 'sfx3/tock', v: 0.35, lead: 0, rate: 0.9}, {f: 9, s: 'sfx3/tock', v: 0.3, lead: 0, rate: 0.8},
    {f: 24, s: 'sfx/whoosh_in', v: 0.4, lead: 13}, // punch-in
    {f: 28, s: 'sfx2/shimmer', v: 0.5}, // light sweep: "smoother"
    {f: 36, s: 'sfx2/ding', v: 0.35, lead: 4}, // glint
    {f: 44, s: 'sfx3/swing', v: 0.6, lead: 4}, {f: 46, s: 'sfx3/tock', v: 1.0, lead: 0, rate: 0.78},
    {f: 47, s: 'sfx3/fly', v: 0.45, lead: 2}, {f: 70, s: 'sfx3/fly', v: 0.25, lead: 2, rate: 0.85},
    {f: 106, s: 'sfx3/land', v: 0.4, lead: 0, rate: 1.1},
  ],
};
const SHOT_B: Shot = {tee: [0.02, 0.031, -0.32], apex: 30, T: 84, land: [-1.2, 0, -172], roll: [-1.3, 0.021, -181], fi: 12};
const CFG_B: Cfg = {
  sunDir: SUN_B, golfers: [{at: [0, 0, 0], look: BACK_LOOKS[1], fi: 12}], shots: [SHOT_B], hero: 0, bench: false,
  boards: [{yd: 100, x: 3.5, flag: true}, {yd: 200, x: 3.5, flag: true}],
  cam: keyCam([
    {f: 0, pos: [1.25, 1.3, 3.9], tg: [-2.4, 1.0, -30], fov: 60},
    {f: 14, pos: [1.22, 1.3, 3.7], tg: [-2.4, 1.2, -30], fov: 60, ease: (x) => x},
    {f: 58, pos: [1.2, 1.3, 3.5], tg: [-1.6, 4.5, -45], fov: 58},
    {f: 67, pos: [1.4, 1.5, 3.4], tg: [-0.8, 4, -120], fov: 20, ease: Easing.out(Easing.cubic)},
    {f: 111, pos: [1.35, 1.5, 3.2], tg: [-1.1, 1.2, -170], fov: 15, ease: (x) => x},
  ], {from: 14, to: 112, w: 0.4, lag: 2, shot: () => SHOT_B}),
  caps: [[0, 'Everyone'], [9, 'knew'], [18, 'the smoother'], [37, 'the ball,'], [58, 'the farther'], [70, 'it flies.'], [104, '']],
  sfx: [{f: 9, s: 'sfx3/swing', v: 0.5, lead: 4}, {f: 12, s: 'sfx3/tock', v: 0.9, lead: 0, rate: 0.82}, {f: 52, s: 'sfx3/fly', v: 0.25, lead: 6},
    {f: 58, s: 'sfx/whoosh_in', v: 0.35, lead: 13}, {f: 96, s: 'sfx3/land', v: 0.35, lead: 0, rate: 1.2}],
};

// (Audio stripped from this template: VO + SFX were timed to these frames; `sfx` entries are kept as timing notes.)

// ------------------------------------------------------------------ component
export const MW = 520, MH = 560, MS = 0.5;
export const GRAIN = (() => {
  if (typeof document === 'undefined') return null;
  const c = document.createElement('canvas'); c.width = 512; c.height = 512;
  const x = c.getContext('2d')!, im = x.createImageData(512, 512);
  for (let i = 0; i < im.data.length; i += 4) { const v = 128 + (hash(i * 0.37) - 0.5) * 120; im.data[i] = im.data[i + 1] = im.data[i + 2] = v; im.data[i + 3] = 255; }
  x.putImageData(im, 0, 0); return c;
})();
const makeScene = (C: Cfg, name: string) => {
  const LCACHE = new Map<number, ImageData>(), GCACHE = new Map<number, {img: ImageData; msk: ImageData}>();
  const SUN_D = 400, SUN: V = sub([0, 0, -40], mul(C.sunDir, SUN_D)), toSun = mul(C.sunDir, -1);
  const BOXES: Box[] = [{id: 'ground', min: [-400, -1, -3000], max: [400, 0, 40]}];
  const BLADES = C.club ? makeBlades(C.shots[C.hero].tee) : [];
  const Comp: React.FC = () => {
    const f = useCurrentFrame();
    const ref = useRef<HTMLCanvasElement>(null);
    const bufs = useMemo(() => {
      const mk = (w: number, h: number) => { const c = document.createElement('canvas'); c.width = w; c.height = h; return c; };
      return {light: mk(LW, LH), ground: mk(GW, GH), gmask: mk(GW, GH), blur: mk(W, H), layer: mk(W, H), mask: mk(W, H), cards: C.golfers.map(() => mk(MW, MH))};
    }, []);
    useLayoutEffect(() => {
      const cv = ref.current;
      if (!cv) return;
      const ctx = cv.getContext('2d')!;
      const cc0 = C.cam(f), cam = new Cam(cc0.pos, cc0.tg, cc0.fov);
      const camFlat = (P: V) => norm([cam.p[0] - P[0], 0, cam.p[2] - P[2]] as V);
      const hero = C.shots[C.hero], hb = ballAt(hero, f);
      const focus = Math.max(0.12, len(sub(hb.p, cam.p)));
      const cocMax = APERTURE * cam.F * (1 / focus), R = Math.min(C.club ? lerp(11, 3.5, smooth(46, 56, f)) : 11, Math.max(1.5, cocMax)); // follow pan: keep the world readable, eased (no jump)
      // golfers: billboards; their card masks cast the shadows on the grass
      const G = C.golfers.map((g, i) => {
        const HEAD: V = add(g.at, [0, FEET_Y * U, 0]);
        const ops = golferOps(f - g.fi, g.look);
        const right = norm(cross([0, 1, 0], camFlat(HEAD)));
        const cc = bufs.cards[i].getContext('2d')!;
        cc.setTransform(1, 0, 0, 1, 0, 0); cc.clearRect(0, 0, MW, MH);
        cc.setTransform(MS, 0, 0, MS, MW / 2, 100);
        drawOps(cc, ops);
        const card: Card = {o: HEAD, right, up: [0, 1, 0], k: U / MS, mask: cc.getImageData(0, 0, MW, MH).data, mw: MW, mh: MH, ox: MW / 2, oy: 100};
        return {HEAD, ops, card, d: cam.cs(HEAD)[2]};
      });
      const img = (PREVIEW && LCACHE.get(f)) || lightBuffer(cam, LW, LH, BOXES, [], G.map((g) => g.card), {
        pos: SUN, power: SUN_D * SUN_D * 1.25, warm: [255, 248, 230], amb: [150, 162, 196], bands: [[0.25, 1.0]], soft: 0.05,
      });
      if (PREVIEW) LCACHE.set(f, img);
      bufs.light.getContext('2d')!.putImageData(img, 0, 0);
      const gb = (PREVIEW && GCACHE.get(f)) || groundBuffer(cam, f, C.golfers, focus, R);
      if (PREVIEW) GCACHE.set(f, gb);
      bufs.ground.getContext('2d')!.putImageData(gb.img, 0, 0);
      bufs.gmask.getContext('2d')!.putImageData(gb.msk, 0, 0);

      // ---- background plate (gets the depth of field)
      ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.globalCompositeOperation = 'source-over'; ctx.filter = 'none';
      drawSky(cam, ctx, f);
      drawBirds(cam, ctx, f);
      drawHills(cam, ctx);
      drawTrees(cam, ctx, -230);
      drawClubhouse(cam, ctx, [-30, 0, -118], f);
      ctx.imageSmoothingEnabled = true; ctx.imageSmoothingQuality = 'high';
      ctx.drawImage(bufs.ground, 0, 0, W, H);
      ctx.save(); ctx.globalCompositeOperation = 'multiply'; ctx.filter = 'blur(1.5px)'; ctx.drawImage(bufs.light, 0, 0, W, H); ctx.restore();
      [...C.boards].sort((a, b) => b.yd - a.yd).forEach((b) => drawBoard(cam, ctx, b.yd, b.x, b.flag, f, C.sunDir));
      C.golfers.forEach((g) => drawSandBox(cam, ctx, add(g.at, [-0.62, 0, 0.3])));
      if (C.bench) drawBench(cam, ctx, [2.3, 0, 3.4]);
      C.shots.forEach((s) => { const b = ballAt(s, f); ballShadow(cam, ctx, b.p, C.sunDir); });
      // depth of field: blurred copy of the plate, kept where the circle of confusion is large
      if (R > 1.6) {
        const bl = bufs.blur.getContext('2d')!;
        bl.setTransform(1, 0, 0, 1, 0, 0); bl.globalCompositeOperation = 'copy'; bl.filter = `blur(${R.toFixed(1)}px)`;
        bl.drawImage(cv, 0, 0); bl.filter = 'none';
        bl.globalCompositeOperation = 'destination-in'; bl.imageSmoothingEnabled = true; bl.drawImage(bufs.gmask, 0, 0, W, H);
        bl.globalCompositeOperation = 'source-over';
        ctx.drawImage(bufs.blur, 0, 0);
      }

      // ---- in-focus layer: tees, blades, balls, club, golfers (sorted by depth)
      const lay = bufs.layer.getContext('2d')!, msk = bufs.mask.getContext('2d')!;
      const isClose = !!C.close && f >= C.close.from && f < C.close.to + 30;
      const heroTee = hero.tee;
      const bladeDepth = (b: {p: V}) => cam.cs(b.p)[2];
      const blurBlades = (sel: (b: Blade) => boolean, px: number) => {
        lay.setTransform(1, 0, 0, 1, 0, 0); lay.globalCompositeOperation = 'source-over'; lay.clearRect(0, 0, W, H);
        drawBlades(cam, lay, BLADES, f, (b) => !sel(b));
        ctx.save(); ctx.filter = `blur(${px}px)`; ctx.drawImage(bufs.layer, 0, 0); ctx.restore();
      };
      const coc = (d: number) => APERTURE * cam.F * Math.abs(1 / Math.max(0.02, d) - 1 / focus);
      const nearCam = len(sub(cam.p, heroTee)) < 2.5;
      if (BLADES.length && nearCam) {
        blurBlades((b) => { const d = bladeDepth(b); return d > focus && coc(d) > 6; }, Math.min(12, R * 0.6));
        drawBlades(cam, ctx, BLADES, f, (b) => { const d = bladeDepth(b); return !(d > focus && coc(d) <= 6); });
      }
      const balls = C.shots.map((s, i) => {
        const b = ballAt(s, f), trail: V[] = [];
        if (b.air) for (let k = 12; k >= 0; k--) trail.push(ballAt(s, f - k).p);
        return {s, b, trail, d: cam.cs(b.p)[2], i};
      });
      const order = [...balls.map((b, i) => ({k: 'b' as const, i, d: b.d})), ...G.map((g, i) => ({k: 'g' as const, i, d: g.d}))].sort((a, b) => b.d - a.d);
      for (const o of order) {
        if (o.k === 'b') {
          const B = balls[o.i];
          if (f <= B.s.fi + 1) drawTee(cam, ctx, B.s.tee);
          const Rpx = (cam.F * BR) / Math.max(0.05, B.d);
          if (Rpx > 12) {
            const r = f - B.s.fi;
            drawBallHQ(cam, ctx, B.b.p, C.sunDir, {
              phi: -0.4 + (r > 0 ? r * 0.55 : 0), // backspin after the strike: the stamp rolls round
              sweep: o.i === C.hero && f >= 27 && f < 39 ? (f - 27) / 12 : null,
              star: o.i === C.hero && f >= 33 && f < 43 ? Math.sin(((f - 33) / 10) * Math.PI) : 0,
            });
            // air streaks round the flying ball (chase cam)
            if (B.b.air && r > 2) {
              const v = sub(ballAt(B.s, f + 0.5).p, ballAt(B.s, f - 0.5).p);
              for (let k = 0; k < 7; k++) {
                const a = hash(k * 3.1 + Math.floor(f / 2)) * Math.PI * 2, rr = BR * (2 + hash(k * 7.7) * 2.5);
                const o0 = add(B.b.p, [Math.cos(a) * rr, Math.sin(a) * rr, 0]);
                const p0 = cam.proj(add(o0, mul(v, -0.3))), p1 = cam.proj(add(o0, mul(v, -1.3)));
                if (p0[2] < 0.1 || p1[2] < 0.1) continue;
                ctx.strokeStyle = 'rgba(255,255,255,0.35)'; ctx.lineWidth = 2; ctx.lineCap = 'round';
                ctx.beginPath(); ctx.moveTo(p0[0], p0[1]); ctx.lineTo(p1[0], p1[1]); ctx.stroke();
              }
            }
          } else drawSmallBall(cam, ctx, B.b.p, C.sunDir, B.trail);
          // sand spray + flash at the strike (world-sized)
          const r = f - B.s.fi;
          if (r >= 0 && r < 10) {
            const t = r / 10;
            for (let k = 0; k < 26; k++) {
              const a = -Math.PI * (0.1 + 0.8 * hash(k * 2.3)), v = 0.08 + hash(k * 5.7) * 0.3, side = (hash(k * 9.1) - 0.5) * 0.15;
              const P: V = [B.s.tee[0] + Math.cos(a) * v * t * 0.4 + side * t, Math.max(0, B.s.tee[1] - Math.sin(a) * v * t - 0.6 * t * t * 0.4), B.s.tee[2] - v * t];
              const [x, y, d] = cam.proj(P);
              if (d < 0.05) continue;
              const sz = Math.max(1.5, (cam.F * 0.0018) / d);
              ctx.fillStyle = `rgba(222,196,140,${0.95 * (1 - t)})`; ctx.fillRect(x - sz / 2, y - sz / 2, sz, sz);
            }
            const tp = cam.proj(B.s.tee);
            if (r < 3 && tp[2] > 0.05) {
              const [x, y, d] = tp, s = (cam.F * 0.025) / d;
              const fl = ctx.createRadialGradient(x, y, 0, x, y, s * 2);
              fl.addColorStop(0, `rgba(255,250,230,${0.45 * (1 - r / 3)})`); fl.addColorStop(1, 'rgba(255,250,230,0)');
              ctx.fillStyle = fl; ctx.fillRect(x - s * 2, y - s * 2, s * 4, s * 4);
            }
          }
          continue;
        }
        const g = G[o.i];
        const [hx, hy, hd] = cam.proj(g.HEAD);
        if (hd < 0.4 || cam.cs(C.golfers[o.i].at)[2] < 0.4) continue;
        const sc = (cam.F * U) / hd;
        lay.setTransform(1, 0, 0, 1, 0, 0); lay.globalCompositeOperation = 'source-over'; lay.clearRect(0, 0, W, H);
        msk.setTransform(1, 0, 0, 1, 0, 0); msk.clearRect(0, 0, W, H);
        for (const c of [lay, msk]) { c.setTransform(sc, 0, 0, sc, hx, hy); drawOps(c, g.ops); }
        lay.setTransform(1, 0, 0, 1, 0, 0); lay.globalCompositeOperation = 'multiply';
        const sx = cam.proj(add(g.HEAD, mul(toSun, 0.6)))[0] - hx, front = toSun[2] * (cam.f[2] < 0 ? 1 : -1);
        const k = front > 0 ? 1 : 0.86;
        const gr = lay.createLinearGradient(hx + Math.sign(sx) * 120 * sc, 0, hx - Math.sign(sx) * 120 * sc, 0);
        gr.addColorStop(0, `rgb(${255 * k},${248 * k},${232 * k})`); gr.addColorStop(1, `rgb(${196 * k},${196 * k},${222 * k})`);
        lay.fillStyle = gr; lay.fillRect(0, 0, W, H);
        lay.globalCompositeOperation = 'destination-in'; lay.drawImage(bufs.mask, 0, 0); lay.globalCompositeOperation = 'source-over';
        const gblur = coc(hd);
        if (gblur > 2.5) { ctx.save(); ctx.filter = `blur(${Math.min(14, gblur * 0.5).toFixed(1)}px)`; ctx.drawImage(bufs.layer, 0, 0); ctx.restore(); }
        else ctx.drawImage(bufs.layer, 0, 0);
        if (front <= 0) {
          ctx.save(); ctx.strokeStyle = 'rgba(255,230,180,0.8)'; ctx.lineWidth = Math.max(2, 6 * sc); ctx.lineCap = 'round';
          const s = Math.sign(sx) || -1;
          ctx.beginPath(); ctx.arc(hx, hy, 100 * sc - 3, s < 0 ? Math.PI * 0.85 : Math.PI * 1.65, s < 0 ? Math.PI * 1.35 : Math.PI * 2.15); ctx.stroke(); ctx.restore();
        }
      }
      // the club head coming through in the close-up (+ two ghost heads as the smear)
      if (C.club && nearCam) for (const [dt, op] of [[0.8, 0.18], [0.4, 0.35], [0, 1]] as const) {
        const P = clubPos(f - dt, heroTee);
        if (P) drawClubHead(cam, ctx, P, op);
      }
      // blades in front of the focus plane (out of focus, foreground bokeh)
      if (BLADES.length && nearCam) blurBlades((b) => bladeDepth(b) < focus && coc(bladeDepth(b)) > 3, Math.min(10, R * 0.5));

      // ---- motion blur of the pan (shutter 0.3 frame): where does the image move between f-0.3 and f? smear along that vector
      {
        const cp = C.cam(f - 0.3), camP = new Cam(cp.pos, cp.tg, cp.fov), ahead = add(cam.p, mul(cam.f, 50));
        const a0 = camP.proj(ahead), dx = W / 2 - a0[0], dy = H / 2 - a0[1], mv = Math.hypot(dx, dy);
        if (f > 46 && mv > 6 && a0[2] > 0) {
          const lc = bufs.layer.getContext('2d')!; lc.setTransform(1, 0, 0, 1, 0, 0); lc.clearRect(0, 0, W, H); lc.drawImage(cv, 0, 0);
          const N = Math.min(16, Math.ceil(mv / 4)); // copies <= 4 px apart: a smear, not ghost images
          for (let i = 1; i <= N; i++) { ctx.globalAlpha = 1 / (i + 1); ctx.drawImage(bufs.layer, -dx * i / N, -dy * i / N); }
          ctx.globalAlpha = 1;
        }
      }
      // ---- lens + grade: bloom, warm light leak from the sun side, warm soft-light grade, grain, vignette
      ctx.save();
      ctx.globalCompositeOperation = 'screen'; ctx.globalAlpha = 0.12; ctx.filter = 'blur(28px)';
      ctx.drawImage(cv, 0, 0); ctx.filter = 'none'; ctx.globalAlpha = 1;
      const lk = ctx.createRadialGradient(-W * 0.1, -H * 0.05, 0, -W * 0.1, -H * 0.05, H * 0.75);
      lk.addColorStop(0, 'rgba(255,196,120,0.3)'); lk.addColorStop(0.5, 'rgba(255,170,110,0.06)'); lk.addColorStop(1, 'rgba(255,170,110,0)');
      ctx.fillStyle = lk; ctx.fillRect(0, 0, W, H);
      ctx.globalCompositeOperation = 'soft-light'; ctx.fillStyle = 'rgba(255,190,120,0.14)'; ctx.fillRect(0, 0, W, H);
      if (GRAIN) { ctx.globalCompositeOperation = 'overlay'; ctx.globalAlpha = 0.07; const ox = hash(f) * 512, oy = hash(f * 1.7) * 512;
        for (let x = -ox; x < W; x += 512) for (let y = -oy; y < H; y += 512) ctx.drawImage(GRAIN, x, y); ctx.globalAlpha = 1; }
      ctx.globalCompositeOperation = 'source-over';
      const vg = ctx.createRadialGradient(W * 0.5, H * 0.45, H * 0.35, W * 0.5, H * 0.5, H * 0.8);
      vg.addColorStop(0, 'rgba(40,30,40,0)'); vg.addColorStop(1, 'rgba(40,30,40,0.32)');
      ctx.fillStyle = vg; ctx.fillRect(0, 0, W, H);
      ctx.restore();
    }, [f, bufs]);
    return (
      <AbsoluteFill style={{backgroundColor: '#e6dcc4'}}>
        <canvas ref={ref} width={W} height={H} style={{width: '100%', height: '100%'}} />
        <Captions f={f} caps={C.caps} />
      </AbsoluteFill>
    );
  };
  Comp.displayName = name;
  return Comp;
};
export const GolfScene3A = makeScene(CFG_A, 'GolfScene3A');
export const GolfScene3B = makeScene(CFG_B, 'GolfScene3B');
