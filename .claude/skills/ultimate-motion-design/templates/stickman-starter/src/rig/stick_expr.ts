// stick_expr.ts — face parts, measured expression presets, blending + timeline helpers.
// Units: local (head radius 100, anchor = head centre, +y down). Presets were fitted by measurement
// on a 1080x1920 cartoon reference (not shipped).
import type {P} from './stick_geo';
import {FITTED} from './stick_presets';

export type Brow = {kind: 'brow'; x: number; y: number; len: number; ang: number; arch: number; th: number; th0?: number; op?: number};
export type Lid = {kind: 'lid'; x: number; y: number; len: number; ang: number; arch: number; th: number; op?: number};
// solid oval eye; clipY = local y above which the oval is hidden (under the lid); hi = catch-light
export type Eye = {kind: 'eye'; x: number; y: number; w: number; h: number; clipY?: number; hi?: {dx: number; dy: number; r: number}; op?: number};
// "panic" ring eye with pupil; sy squashes it vertically (f75 in-between)
export type Ring = {kind: 'ring'; x: number; y: number; r: number; th: number; sy?: number; pupil: {dx: number; dy: number; r: number}; op?: number};
// grin = dark crescent between an upper and a lower quadratic, teeth = white blocks under the upper lip
export type Grin = {
  kind: 'grin'; L: P; R: P; up: P; lo: P; corner?: number;
  teeth?: {top: number; h: number; xs: [number, number][]}; // top/h measured down from the upper curve; xs = tooth spans (x0,x1)
  low?: {y: number; x0: number; x1: number; th: number}; // faint lower-teeth line
  op?: number;
};
export type OMouth = {kind: 'o'; x: number; y: number; rx: number; ry: number; ang: number; op?: number};
export type Wave = {kind: 'wave'; pts: P[]; th: number; op?: number};
export type Sweat = {kind: 'sweat'; x: number; y: number; s: number; ang: number; sy?: number; tip?: number; op?: number; nar?: number; pw?: number};
export type Part = Brow | Lid | Eye | Ring | Grin | OMouth | Wave | Sweat;
export type Face = {[slot: string]: Part | undefined};
// slots used: browL browR lidL lidR eyeL eyeR mouth sweat   (L = character's screen-left)

// ---------------------------------------------------------------- presets (measured)
const EYE_W = 17.9, EYE_H = 26.2;
export const EXPR: Record<string, Face> = {
  // f34-52: open grin, left brow raised, both lids sitting on the eyes, catch-lights
  grin: {
    browL: {kind: 'brow', x: -24.6, y: -41.0, len: 32.2, ang: -4.5, arch: 4.3, th: 5.7, th0: 4.0},
    lidL: {kind: 'lid', x: -27.0, y: -11.0, len: 31.8, ang: -2.0, arch: 2.0, th: 4.6},
    lidR: {kind: 'lid', x: 25.1, y: -11.3, len: 32.0, ang: 0, arch: 2.2, th: 4.6},
    eyeL: {kind: 'eye', x: -26.7, y: 0.5, w: EYE_W, h: EYE_H, clipY: -11, hi: {dx: -3.2, dy: -4.0, r: 2.45}},
    eyeR: {kind: 'eye', x: 25.1, y: 0.5, w: EYE_W, h: EYE_H, clipY: -11.3, hi: {dx: -3.0, dy: -3.6, r: 2.45}},
    mouth: {
      kind: 'grin', L: [-43.5, 27.6], R: [41.0, 29.0], up: [-1, 36.3], lo: [-1, 74.0], corner: 3.0,
      teeth: {top: 4.0, h: 6.8, xs: [[-31, -18.6], [-15.2, -3.0], [0.8, 12.6], [16.4, 29]]},
      low: {y: 47.4, x0: -3.5, x1: 11.5, th: 0.9},
    },
  },
  // f25-28: half-lidded "hmm" — lids low over the eyes, small closed smile / 'o'
  smirk: {
    browL: {kind: 'brow', x: -24.0, y: -42.5, len: 32.5, ang: -1.0, arch: 4.6, th: 5.5, th0: 3.8},
    lidL: {kind: 'lid', x: -27.5, y: -7.0, len: 32.0, ang: 0, arch: 1.0, th: 4.6},
    lidR: {kind: 'lid', x: 25.2, y: -5.6, len: 32.0, ang: 0, arch: 1.0, th: 4.6},
    eyeL: {kind: 'eye', x: -27.6, y: -2.6, w: EYE_W, h: EYE_H, clipY: -7.0},
    eyeR: {kind: 'eye', x: 25.9, y: -1.2, w: EYE_W, h: EYE_H, clipY: -5.6},
    mouth: {
      kind: 'grin', L: [-32, 31], R: [26, 33], up: [-3, 38.5], lo: [-3, 59], corner: 2.6,
      teeth: {top: 3.6, h: 4.6, xs: [[-17, -10], [-8, -1], [1, 8], [10, 16]]},
    },
  },
  // f62-72: "smug" — both brows up (right one tilted), lids above the eyes, eyes a bit lower, smaller tilted grin
  smug: {
    browL: {kind: 'brow', x: -24.7, y: -34.4, len: 31.5, ang: -4.5, arch: 3.6, th: 5.4, th0: 3.8},
    browR: {kind: 'brow', x: 22.3, y: -23.5, len: 31.5, ang: 7.7, arch: 3.4, th: 5.4, th0: 3.8},
    lidL: {kind: 'lid', x: -27.4, y: -10.4, len: 31.6, ang: 0.4, arch: 1.6, th: 4.6},
    lidR: {kind: 'lid', x: 23.9, y: -9.0, len: 31.6, ang: 0.5, arch: 1.6, th: 4.6},
    eyeL: {kind: 'eye', x: -25.7, y: 5.0, w: EYE_W, h: 25.6},
    eyeR: {kind: 'eye', x: 25.6, y: 6.5, w: EYE_W, h: 25.6},
    mouth: {
      kind: 'grin', L: [-36, 35], R: [31, 31], up: [-3, 42], lo: [-3, 64], corner: 2.8,
      teeth: {top: 3.6, h: 5.0, xs: [[-21, -12], [-9.5, -1], [1.5, 10], [12.5, 21]]},
    },
  },
  // f56-57: half-lidded after the blink — flat lids cut the top of the eyes, small grin (fit start values, f56-57)
  half: {
    lidL: {kind: 'lid', x: -27.1, y: -15.7, len: 32, ang: 0, arch: 1.5, th: 4.6},
    lidR: {kind: 'lid', x: 25.1, y: -15.7, len: 32, ang: 0, arch: 1.5, th: 4.6},
    eyeL: {kind: 'eye', x: -27.1, y: -6.7, w: EYE_W, h: 22, clipY: -15.7},
    eyeR: {kind: 'eye', x: 25.1, y: -6.7, w: EYE_W, h: 22, clipY: -15.7},
    mouth: {
      kind: 'grin', L: [-34.05, 23.05], R: [32.65, 19.05], up: [-0.7, 28.05], lo: [-0.7, 53.7], corner: 3,
      teeth: {top: 3.8, h: 4.7, xs: [[-20.05, -11.9], [-9.9, -1.7], [0.3, 8.5], [10.5, 18.65]]},
    },
  },
  // f76-111: panic — ring eyes with small pupils, worried brows, wavy mouth, sweat drop (top right)
  panic: {
    browL: {kind: 'brow', x: -25.0, y: -42.4, len: 32.6, ang: -11, arch: 2.3, th: 5.5, th0: 4.6},
    browR: {kind: 'brow', x: 21.8, y: -36.0, len: 34.0, ang: 10.2, arch: 3.5, th: 5.0, th0: 4.4},
    eyeL: {kind: 'ring', x: -26.5, y: 1.0, r: 22.05, th: 5.0, pupil: {dx: 0.8, dy: 2.0, r: 3.75}},
    eyeR: {kind: 'ring', x: 25.0, y: -1.2, r: 22.05, th: 5.0, pupil: {dx: 0.8, dy: 2.0, r: 3.75}},
    mouth: {kind: 'wave', pts: [[-24, 41], [-18.5, 40.4], [-6, 32.6], [6, 40], [17, 34], [29, 44.6]], th: 5.5},
    sweat: {kind: 'sweat', x: 54, y: -23, s: 1, ang: -8},
  },
};

// measured fits override the hand-set starting values (see stick_presets.ts)
for (const k of Object.keys(FITTED)) EXPR[k] = {...(EXPR[k] ?? {}), ...FITTED[k]};
// f75: brows already worried (same as panic), eyes pop as flat rings
if (EXPR.ringflat && EXPR.panic) EXPR.ringflat = {browL: EXPR.panic.browL, browR: EXPR.panic.browR, ...EXPR.ringflat};
// blink: keep the oval eyes in 'closed'/'squint' but clipped away under the lowered lid, so the change morphs
for (const [k, src] of [['closed', 'grin'], ['squint', 'smug']] as const) {
  const e = EXPR[k], s = EXPR[src];
  if (!e || !s) continue;
  for (const side of ['L', 'R']) {
    const ey = s['eye' + side], lid = e['lid' + side];
    if (ey && ey.kind === 'eye' && lid && lid.kind === 'lid' && !e['eye' + side]) e['eye' + side] = {...ey, clipY: ey.y + ey.h / 2 + 1, hi: undefined};
  }
  if (k === 'squint' && !e.mouth) e.mouth = s.mouth;
}

// f0-19 (close-up): mouth 0.92x about its centroid (-1.2, 39) — width 78.7 vs 84.5 units.
// Blink f17-19: the eyes SQUASH (h 26 -> 7.5 at f17, 8 at f19, centre stays ~+1.5) while the lids come down to -7.5 / -9.5
// (feature blobs f17-19, roll 8, look removed). Brows lower ~6, right brow appears.
const scaleGrin = (m: Grin, k: number, c: P = [-1.2, 39]): Grin => {
  const S = (p: P): P => [c[0] + (p[0] - c[0]) * k, c[1] + (p[1] - c[1]) * k];
  return {...m, L: S(m.L), R: S(m.R), up: S(m.up), lo: S(m.lo), corner: (m.corner ?? 3) * k,
    teeth: m.teeth && {...m.teeth, top: m.teeth.top * k, h: m.teeth.h * k, xs: m.teeth.xs.map(([x0, x1]) => [c[0] + (x0 - c[0]) * k, c[0] + (x1 - c[0]) * k] as [number, number])},
    low: m.low && {...m.low, y: c[1] + (m.low.y - c[1]) * k, x0: c[0] + (m.low.x0 - c[0]) * k, x1: c[0] + (m.low.x1 - c[0]) * k}};
};
if (EXPR.grin) {
  const g = EXPR.grin as Record<string, Part>;
  const m0 = scaleGrin(g.mouth as Grin, 0.92);
  EXPR.grin0 = {...EXPR.grin, mouth: m0};
  const browR: Brow = {kind: 'brow', x: 22.0, y: -41.5, len: 31.8, ang: 3.0, arch: 3.4, th: 5.2, th0: 3.8};
  EXPR.blink = {
    ...EXPR.grin, mouth: m0, browL: {...(g.browL as Brow), y: (g.browL as Brow).y + 6}, browR,
    lidL: {...(g.lidL as Lid), y: -7.5}, lidR: {...(g.lidR as Lid), y: -7.8},
    eyeL: {...(g.eyeL as Eye), y: 1.5, h: 7.5, clipY: undefined, hi: undefined},
    eyeR: {...(g.eyeR as Eye), y: 1.5, h: 7.5, clipY: undefined, hi: undefined},
  };
  EXPR.blink2 = {
    ...EXPR.blink,
    lidL: {...(g.lidL as Lid), y: -3.0}, lidR: {...(g.lidR as Lid), y: -3.3},
    eyeL: {...(g.eyeL as Eye), y: 3.4, h: 8.5, clipY: undefined, hi: {dx: -2.5, dy: -1.2, r: 1.8}},
    eyeR: {...(g.eyeR as Eye), y: 3.4, h: 8.5, clipY: undefined, hi: {dx: -2.5, dy: -1.2, r: 1.8}},
  };
}

// f53 / f55 blink in- and out-betweens (feature blobs, look removed): the lids stay put, the eyes SQUASH to 18x7 slits.
if (EXPR.grin && EXPR.closed && EXPR.half) {
  const g = EXPR.grin as Record<string, Part>, c = EXPR.closed as Record<string, Part>, h = EXPR.half as Record<string, Part>;
  EXPR.closing = {
    ...EXPR.grin, browR: c.browR,
    eyeL: {...(g.eyeL as Eye), y: 1.0, h: 7.0, clipY: undefined, hi: undefined},
    eyeR: {...(g.eyeR as Eye), y: 1.0, h: 7.0, clipY: undefined, hi: undefined},
  };
  EXPR.opening = {
    ...EXPR.half,
    lidL: {...(h.lidL as Lid), x: -27.6, y: -13.7}, lidR: {...(h.lidR as Lid), x: 24.7, y: -13.8},
    eyeL: {...(h.eyeL as Eye), x: -27.3, y: -3.6, h: 7.0, clipY: undefined, hi: undefined},
    eyeR: {...(h.eyeR as Eye), x: 25.0, y: -3.6, h: 7.0, clipY: undefined, hi: undefined},
  };
}

// ---------------------------------------------------------------- blending
const lerp = (a: number, b: number, t: number) => a + (b - a) * t;
const mixAny = (a: unknown, b: unknown, t: number): unknown => {
  if (typeof a === 'number' && typeof b === 'number') return lerp(a, b, t);
  if (Array.isArray(a) && Array.isArray(b) && a.length === b.length) return a.map((v, i) => mixAny(v, b[i], t));
  if (a && b && typeof a === 'object' && typeof b === 'object') {
    const o: Record<string, unknown> = {};
    for (const k of Object.keys(a as object)) {
      const av = (a as Record<string, unknown>)[k], bv = (b as Record<string, unknown>)[k];
      o[k] = bv === undefined ? av : mixAny(av, bv, t);
    }
    for (const k of Object.keys(b as object)) if (o[k] === undefined) o[k] = (b as Record<string, unknown>)[k];
    return o;
  }
  return t < 0.5 ? a : b;
};
const sameShape = (a: Part, b: Part) => {
  if (a.kind !== b.kind) return false;
  if (a.kind === 'wave' && b.kind === 'wave') return a.pts.length === b.pts.length;
  if (a.kind === 'grin' && b.kind === 'grin') return (a.teeth?.xs.length ?? 0) === (b.teeth?.xs.length ?? 0) && !!a.low === !!b.low;
  return true;
};
// A face in the middle of a change. Parts of the same kind morph; parts of different kind cross-fade
// (both drawn, opacities 1-t / t) — that is what the original does at f74 (mouth) and f75-76 (eyes).
export type FaceLayers = {slot: string; part: Part}[];
export const blendFace = (a: Face, b: Face, t: number): FaceLayers => {
  const out: FaceLayers = [];
  const slots = Array.from(new Set([...Object.keys(a), ...Object.keys(b)]));
  for (const s of slots) {
    const pa = a[s], pb = b[s];
    if (pa && pb && sameShape(pa, pb)) out.push({slot: s, part: mixAny(pa, pb, t) as Part});
    else {
      if (pa && t < 1) out.push({slot: s, part: {...pa, op: (pa.op ?? 1) * (1 - t)} as Part});
      if (pb && t > 0) out.push({slot: s, part: {...pb, op: (pb.op ?? 1) * t} as Part});
    }
  }
  return out;
};
export const faceLayers = (f: Face): FaceLayers =>
  Object.keys(f).filter((s) => f[s]).map((s) => ({slot: s, part: f[s] as Part}));

// Partial overrides on top of a preset: withFace('grin', {mouth: undefined, browR: {...}})
export const withFace = (base: string | Face, over: Face = {}): Face => {
  const b = typeof base === 'string' ? EXPR[base] : base;
  const o: Face = {...b};
  for (const k of Object.keys(over)) {
    const v = over[k];
    o[k] = v === undefined ? undefined : b[k] && v.kind === b[k]!.kind ? ({...b[k], ...v} as Part) : v;
  }
  return o;
};

// ---------------------------------------------------------------- timeline
// keys: [{f, face}] — the face is HELD from key f; the change to the next key runs over `dur` frames
// before that key (default 1 = hard switch on that frame). Mirrors how the original animates: holds + 1-2 frame changes.
export type FaceKey = {f: number; face: string | Face; dur?: number; ease?: (t: number) => number};
export const faceAt = (frame: number, keys: FaceKey[]): FaceLayers => {
  const get = (k: FaceKey) => (typeof k.face === 'string' ? EXPR[k.face] : k.face);
  if (frame < keys[0].f) return faceLayers(get(keys[0]));
  for (let i = keys.length - 1; i >= 0; i--) {
    const k = keys[i];
    const d = k.dur ?? 1;
    if (frame >= k.f) return faceLayers(get(k));
    if (i > 0 && frame >= k.f - d + 1 && d > 1) {
      // in transition from keys[i-1] to k
      const t0 = (frame - (k.f - d)) / d;
      return blendFace(get(keys[i - 1]), get(k), (k.ease ?? ((x) => x))(t0));
    }
  }
  return faceLayers(get(keys[0]));
};
