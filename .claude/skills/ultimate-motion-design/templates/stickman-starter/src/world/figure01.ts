// figure01.ts — the APPROVED scene-01 golfer (scene01.tsx, untouched) drawn onto a transparent card in rig units,
// so 3D builds (three.js, Blender) can stand the exact same 2D figure in their world as a camera-facing billboard.
// The pose code below is a 1:1 copy of scene01.tsx (faces, IK, hammer keys, colours, line widths). Only the
// projection differs: scene01 maps world points to rig units through the screen (toRig = screen px / scale);
// here a world point is projected along the camera ray onto the card plane (origin HEAD, normal = horizontal
// direction to the camera), which is exactly where it must lie on a 3D billboard to cover it from the camera.
import {Easing} from 'remotion';
import {buildStickman, drawOps, DEFAULT_POSE, type FaceKey, faceAt} from '../rig/stick';
import type {Op} from '../rig/stick_geo';
import {golferTorsoOps, capOps, shoeOps} from './outfit';
import {Cam, type V, add, sub, mul, dot, norm, cross, lerp, lerpV, clamp01} from './world';
import {INK} from './kit';
import {PAL} from '../rig/stick';

// ------------------------------------------------------------------ scene01 constants (copied)
export const IMP = 70;
const HITS = [70];
const lastHit = (f: number) => { let h = -1; for (const x of HITS) if (f >= x) h = x; return h; };
const sinceHit = (f: number) => { const h = lastHit(f); return h < 0 ? 1e9 : f - h; };
const TOP_Y = 0.9;
export const HEAD: V = [0.0, 1.52, -1.12];
export const U = 0.0027; // metres per rig unit
const BALL: V = [-0.085, TOP_Y + 0.0215, -0.62];
const PIVOT: V = [0.25, 2.58, -0.575];
const CORD = 0.55;
const E = Easing.bezier(0.33, 0, 0.67, 1);
type CK = {f: number; pos: V; tg: V; ease?: (t: number) => number};
const WIDE_P: V = [1.25, 1.38, 1.45], WIDE_T: V = [0, 1.15, -0.8];
const CL_T: V = [0.07, 1.02, -0.7];
const CL_DIR = norm(sub(WIDE_P, WIDE_T));
const CAL_T: V = [0.25, 1.86, -1.5], CAL_END: V = [0.235, 1.84, -1.5];
const CAL_DIR = norm([0.7, 0.42, 1]);
const CAMK: CK[] = [
  {f: 0, pos: WIDE_P, tg: WIDE_T},
  {f: 44, pos: lerpV(WIDE_P, add(CL_T, mul(CL_DIR, 1.32)), 0.06), tg: lerpV(WIDE_T, CL_T, 0.06)},
  {f: 54, pos: add(CL_T, mul(CL_DIR, 1.32)), tg: CL_T, ease: Easing.out(Easing.cubic)},
  {f: 96, pos: add(add(CL_T, [0, 0.01, 0]), mul(CL_DIR, 1.22)), tg: add(CL_T, [0, 0.01, 0]), ease: (x) => x},
  {f: 108, pos: add(CAL_T, mul(CAL_DIR, 1.05)), tg: CAL_T, ease: Easing.out(Easing.cubic)},
  {f: 179, pos: add(CAL_END, mul(CAL_DIR, 0.72)), tg: CAL_END, ease: (x) => 1 - (1 - x) * (1 - x) * 0.15 - 0.85 * (1 - x)},
];
/** scene01 camera keys (position + target, vertical fov 50) */
export const camKeyAt = (f: number) => {
  let i = 0;
  while (i < CAMK.length - 2 && f >= CAMK[i + 1].f) i++;
  const a = CAMK[i], b = CAMK[i + 1], tt = clamp01((f - a.f) / (b.f - a.f)), k = (b.ease ?? E)(tt);
  return {pos: lerpV(a.pos, b.pos, k), tg: lerpV(a.tg, b.tg, k)};
};
export const bulbAt = (f: number): V => {
  const sh = sinceHit(f), imp = sh < 1e8 ? Math.exp(-sh / 9) * Math.sin(sh * 1.9) * 0.8 : 0;
  const a = ((3.2 * Math.sin((f / 70) * Math.PI * 2 + 0.6) + imp) * Math.PI) / 180;
  const b = ((1.6 * Math.sin((f / 97) * Math.PI * 2)) * Math.PI) / 180;
  return [PIVOT[0] + CORD * Math.sin(a), PIVOT[1] - CORD * Math.cos(a) * Math.cos(b), PIVOT[2] + CORD * Math.sin(b)];
};
type HK = {f: number; hand: [number, number]; ang: number; k?: 'S' | 'L'};
const HAM: HK[] = [
  {f: 0, hand: [112, -58], ang: -100},
  {f: 34, hand: [114, -62], ang: -98},
  {f: 56, hand: [124, -92], ang: -72},
  {f: 62, hand: [124, -92], ang: -72},
  {f: 67, hand: [138, 36], ang: -90},
  {f: 68, hand: [150, 90], ang: -80},
  {f: 69, hand: [165, 170], ang: -115},
  {f: 70, hand: [0, 0], ang: 0, k: 'S'},
  {f: 76, hand: [0, 0], ang: 0, k: 'S'},
  {f: 88, hand: [72, 176], ang: -70},
  {f: 140, hand: [80, 168], ang: -66},
  {f: 180, hand: [76, 172], ang: -68},
];
const FACES: FaceKey[] = [
  {f: 0, face: 'half'},
  {f: 74, face: 'half'},
  {f: 78, face: 'smirk', dur: 5},
];
const ik = (sh: [number, number], hand: [number, number], l1: number, l2: number, bendSign: number): [number, number] => {
  const dx = hand[0] - sh[0], dy = hand[1] - sh[1];
  const d = Math.min(Math.hypot(dx, dy), l1 + l2 - 0.01);
  const a = Math.atan2(dy, dx), cosB = (l1 * l1 + d * d - l2 * l2) / (2 * l1 * d);
  const b = Math.acos(Math.max(-1, Math.min(1, cosB)));
  return [sh[0] + Math.cos(a + bendSign * b) * l1, sh[1] + Math.sin(a + bendSign * b) * l1];
};
const legOps = (hipL: [number, number], hipR: [number, number], footL: [number, number], footR: [number, number], dip: number): Op[] => {
  const o: Op[] = [];
  for (const [hp, ft, s] of [[hipL, footL, -1], [hipR, footR, 1]] as const) {
    const h: [number, number] = [hp[0], hp[1] + dip];
    const Ll = (Math.hypot(ft[0] - h[0], ft[1] - 14 - h[1]) / 2) * 1.015;
    const kn = ik(h, [ft[0], ft[1] - 14], Ll, Ll, s > 0 ? -1 : 1);
    o.push({d: `M${h[0]} ${h[1]}L${kn[0]} ${kn[1]}L${ft[0]} ${ft[1] - 14}`, stroke: PAL.limb, sw: 11, cap: 'round'});
    o.push(...shoeOps(ft[0], ft[1], s));
  }
  return o;
};
const HL = 112, HW = 10, HHL = 25;
const hammerOps = (hand: [number, number], angDeg: number, shine: number): Op[] => {
  const a = (angDeg * Math.PI) / 180, ca = Math.cos(a), sa = Math.sin(a);
  const Lh = HL, end: [number, number] = [hand[0] + ca * Lh, hand[1] + sa * Lh];
  const tail: [number, number] = [hand[0] - ca * 14, hand[1] - sa * 14];
  const px = sa, py = -ca, hw = HW, hl = HHL;
  const corner = (u: number, v: number): [number, number] => [end[0] + ca * u + px * v, end[1] + sa * u + py * v];
  const head = [corner(-hw, -hl), corner(hw, -hl * 0.9), corner(hw, hl * 0.75), corner(-hw, hl)];
  const P = (pts: [number, number][]) => 'M' + pts.map((p) => p.join(' ')).join('L') + 'Z';
  const ops: Op[] = [
    {d: `M${tail[0]} ${tail[1]}L${end[0]} ${end[1]}`, stroke: INK, sw: 13, cap: 'round'},
    {d: `M${tail[0]} ${tail[1]}L${end[0]} ${end[1]}`, stroke: '#b07a48', sw: 7.5, cap: 'round'},
    {d: `M${tail[0] + px * 1.5} ${tail[1] + py * 1.5}L${end[0] + px * 1.5} ${end[1] + py * 1.5}`, stroke: '#d9a46e', sw: 2, cap: 'round'},
    {d: P(head), fill: '#7d8794', stroke: INK, sw: 4},
    {d: P([corner(-hw, hl), corner(hw, hl * 0.75), corner(hw * 0.7, hl * 0.62), corner(-hw * 0.7, hl * 0.86)]), fill: '#5d6672'},
    {d: `M${corner(-hw + 3, -hl + 4).join(' ')}L${corner(-hw + 3, hl - 6).join(' ')}`, stroke: '#c7cfd8', sw: 3.5, cap: 'round'},
  ];
  if (shine > 0) {
    const s = corner(-hw + 2, lerp(-hl, hl, shine));
    ops.push({d: `M${s[0] - 10} ${s[1]}L${s[0] + 10} ${s[1]}M${s[0]} ${s[1] - 10}L${s[0]} ${s[1] + 10}`, stroke: '#fff7e0', sw: 3, cap: 'round', op: Math.sin(shine * Math.PI)});
  }
  return ops;
};
const hammerAt = (f: number, strike: {hand: [number, number]; ang: number}): {hand: [number, number]; ang: number} => {
  const lift = {hand: [strike.hand[0] + 34, strike.hand[1] - 62] as [number, number], ang: -128};
  const ks = HAM.map((k) => (k.k === 'S' ? {...k, ...strike} : k.k === 'L' ? {...k, ...lift} : k));
  let i = 0;
  while (i < ks.length - 2 && f >= ks[i + 1].f) i++;
  const a = ks[i], b = ks[i + 1];
  let t = clamp01((f - a.f) / (b.f - a.f));
  t = a.f >= 67 && a.f < 70 ? t : a.f === 62 || a.k === 'L' ? Math.pow(t, 2) : a.k === 'S' && b.k === 'L' ? Easing.out(Easing.quad)(t) : E(t);
  const sH = sinceHit(f), rec = sH < 4 ? Math.sin((sH / 4) * Math.PI) * 5 : 0;
  return {hand: [lerp(a.hand[0], b.hand[0], t), lerp(a.hand[1], b.hand[1], t) - rec], ang: lerp(a.ang, b.ang, t) - rec * 0.6};
};
// scene01's tint falloff is tuned in screen px at the wide shot's scale -> in rig units it is constant
const SC_WIDE = (() => { const c = new Cam(WIDE_P, WIDE_T, 50); return (c.F * U) / c.proj(HEAD)[2]; })();

// ------------------------------------------------------------------ card geometry
/** card extent in rig units (head centre = 0,0; +y down). Holds cap/raised hammer on top and the shoes on the floor. */
export const CARD = {x0: -360, x1: 360, y0: -420, y1: 640};
export type CardGeo = {
  head: V; // world position of the rig origin (head centre) = card plane anchor
  right: V; up: V; normal: V; // card axes in world (normal points to the camera, horizontal)
  topLeft: V; centre: V; // world position of the card's top-left corner and its centre
  widthM: number; heightM: number; mPerUnit: number;
};
export const cardGeo = (camPos: V): CardGeo => {
  const normal = norm([camPos[0] - HEAD[0], 0, camPos[2] - HEAD[2]] as V);
  const right = norm(cross([0, 1, 0], normal));
  const up: V = [0, 1, 0];
  const at = (x: number, y: number): V => add(add(HEAD, mul(right, x * U)), mul(up, -y * U));
  return {
    head: HEAD, right, up, normal,
    topLeft: at(CARD.x0, CARD.y0), centre: at((CARD.x0 + CARD.x1) / 2, (CARD.y0 + CARD.y1) / 2),
    widthM: (CARD.x1 - CARD.x0) * U, heightM: (CARD.y1 - CARD.y0) * U, mPerUnit: U,
  };
};

// ------------------------------------------------------------------ pose (scene01 logic, card projection)
export const figurePose = (f: number, camPos: V) => {
  const g = cardGeo(camPos);
  // world point -> rig units on the card plane, along the camera ray
  const toRig = (P: V): [number, number] => {
    const d = sub(P, camPos), t = dot(sub(HEAD, camPos), g.normal) / dot(d, g.normal);
    const Q = sub(add(camPos, mul(d, t)), HEAD);
    return [dot(Q, g.right) / U, -dot(Q, g.up) / U];
  };
  const ballR = toRig(BALL);
  const top = toRig(add(BALL, [0, 0.0215, 0]));
  const sa0 = (-172 * Math.PI) / 180, ca = Math.cos(sa0), sn = Math.sin(sa0);
  const contact: [number, number] = [top[0] - sn * HHL * 0.87, top[1] + ca * HHL * 0.87];
  const strike = {hand: [contact[0] - ca * HL, contact[1] - sn * HL] as [number, number], ang: -172};
  const ham = hammerAt(f, strike);
  const shL: [number, number] = [-45, 100], shR: [number, number] = [42, 100];
  const dR = Math.hypot(ham.hand[0] - shR[0], ham.hand[1] - shR[1]), lR = Math.max(70, Math.min(112, (dR / 2) * 1.06));
  const eA = ik(shR, ham.hand, lR, lR, 1), eB = ik(shR, ham.hand, lR, lR, -1);
  const armR = {sh: shR, el: eA[0] + 0.8 * eA[1] >= eB[0] + 0.8 * eB[1] ? eA : eB, hand: ham.hand};
  const holdHand: [number, number] = [ballR[0] - 26, ballR[1] - 8];
  const armL = {sh: shL, el: ik(shL, holdHand, 120, 120, 1), hand: holdHand};
  const bl = toRig(add(BALL, [0, 0.04, 0]));
  const look: [number, number] = [Math.max(-16, Math.min(16, bl[0] * 0.06)), Math.min(14, 6 + bl[1] * 0.02)];
  const face = faceAt(f, FACES);
  const pose = {...DEFAULT_POSE, armL, armR, armTh: 10.5, handR: 18, look,
    rim: {a0: 238, a1: 318, th: 0, x: 4, y: 4, r: 80}};
  const shine = f >= 18 && f <= 32 ? (f - 18) / 14 : 0;
  const bodyOps = [...golferTorsoOps(), ...buildStickman({face, pose, parts: {torso: false, arms: false}}), ...capOps(look)];
  const sD = sinceHit(f), dip = sD < 8 ? Math.sin((sD / 8) * Math.PI) * 5 : 0;
  const legs = legOps([-22, 246], [20, 246], toRig([-0.13, 0, -1.1]), toRig([0.12, 0, -1.09]), dip);
  const armsOps = buildStickman({face, pose, parts: {torso: false, head: false}});
  const hamOps = hammerOps(ham.hand, ham.ang, shine);
  const smear: Op[] = [];
  if (HITS.some((h) => f > h - (h === IMP ? 6 : 3) && f <= h)) for (const [dt, op] of [[0.35, 0.45], [0.7, 0.25], [1.05, 0.12]] as const) {
    const gh = hammerAt(f - dt, strike);
    smear.push(...hammerOps(gh.hand, gh.ang, 0).map((o) => ({...o, op: (o.op ?? 1) * op})));
  }
  // scene01's shadow card: everything except the hand on the ball
  const shadowArms = buildStickman({face, pose: {...pose, hideArm: 'L'}, parts: {torso: false, head: false}});
  return {geo: g, toRig, legs, bodyOps, armsOps, smear, hamOps, shadowArms};
};

// ------------------------------------------------------------------ drawing
/** body = legs + torso/head/cap (behind the bench); arms = both arms, smear, hammer (scene01 draws them over the bench);
 *  all = body then arms; shadow = scene01's shadow card (no holding arm) */
export type FigLayer = 'all' | 'body' | 'arms' | 'shadow';
const BODY_TINT: [number, string][] = [[0, '#fff3e2'], [0.42, '#f2dcc8'], [1, '#8a76a4']];
const ARMS_TINT: [number, string][] = [[0, '#ffffff'], [0.5, '#efe0d6'], [1, '#9a88b0']];
const tmp: {a?: HTMLCanvasElement; b?: HTMLCanvasElement} = {};
const tmpCv = (k: 'a' | 'b', w: number, h: number) => {
  let c = tmp[k];
  if (!c) { c = document.createElement('canvas'); tmp[k] = c; }
  if (c.width !== w || c.height !== h) { c.width = w; c.height = h; }
  return c;
};
export const cardPixelSize = (scale: number) => ({w: Math.round((CARD.x1 - CARD.x0) * scale), h: Math.round((CARD.y1 - CARD.y0) * scale)});

/**
 * Draws the figure for frame f (scene01 camera at camPos) onto cv (resized to the card) in rig units * scale.
 * tint: multiply scene01's bulb gradients (body / arms) over the drawing, masked to it (scene01 withLayer).
 */
export const drawFigureCard = (f: number, camPos: V, cv: HTMLCanvasElement, o: {scale: number; layer: FigLayer; tint?: boolean}) => {
  const P = figurePose(f, camPos);
  const {w, h} = cardPixelSize(o.scale);
  if (cv.width !== w || cv.height !== h) { cv.width = w; cv.height = h; }
  const out = cv.getContext('2d')!;
  out.setTransform(1, 0, 0, 1, 0, 0); out.globalCompositeOperation = 'source-over'; out.clearRect(0, 0, w, h);
  const rigT = (c: CanvasRenderingContext2D) => c.setTransform(o.scale, 0, 0, o.scale, -CARD.x0 * o.scale, -CARD.y0 * o.scale);
  const L = P.toRig(bulbAt(f));
  const layer = (ops: Op[][], stops: [number, string][]) => {
    if (!o.tint) { rigT(out); for (const x of ops) drawOps(out, x); return; }
    const A = tmpCv('a', w, h), B = tmpCv('b', w, h), a = A.getContext('2d')!, b = B.getContext('2d')!;
    a.setTransform(1, 0, 0, 1, 0, 0); a.globalCompositeOperation = 'source-over'; a.clearRect(0, 0, w, h);
    rigT(a); for (const x of ops) drawOps(a, x);
    b.setTransform(1, 0, 0, 1, 0, 0); b.globalCompositeOperation = 'copy'; b.drawImage(A, 0, 0); b.globalCompositeOperation = 'source-over';
    a.globalCompositeOperation = 'multiply';
    const g = a.createRadialGradient(L[0], L[1], 40 / SC_WIDE, L[0], L[1], 1250 / SC_WIDE);
    for (const [s, c] of stops) g.addColorStop(s, c);
    a.fillStyle = g; a.fillRect(CARD.x0, CARD.y0, CARD.x1 - CARD.x0, CARD.y1 - CARD.y0);
    a.setTransform(1, 0, 0, 1, 0, 0); a.globalCompositeOperation = 'destination-in'; a.drawImage(B, 0, 0);
    a.globalCompositeOperation = 'source-over';
    out.setTransform(1, 0, 0, 1, 0, 0); out.drawImage(A, 0, 0);
  };
  if (o.layer === 'shadow') { rigT(out); drawOps(out, P.legs); drawOps(out, P.bodyOps); drawOps(out, P.shadowArms); drawOps(out, P.hamOps); return P.geo; }
  if (o.layer === 'all' || o.layer === 'body') { layer([P.legs], BODY_TINT); layer([P.bodyOps], BODY_TINT); }
  if (o.layer === 'all' || o.layer === 'arms') layer([P.armsOps, P.smear, P.hamOps], ARMS_TINT);
  return P.geo;
};
