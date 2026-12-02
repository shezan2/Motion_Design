// stick.tsx — reusable 2D stickman rig (round head, painted face, stick limbs).
//
// API (stable):
//   <Stickman x y scale face pose />      SVG; place inside an AbsoluteFill. (x,y) = screen px of the ANCHOR,
//                                          scale = screen px per local unit (head radius = 100 units).
//   buildStickman({face, pose}) -> Op[]    the rig as draw ops in LOCAL units (pure; same geometry for every renderer)
//   drawStickman(ctx, {face, pose})        draws the ops into a canvas 2D ctx already transformed to local units
//                                          (use for a three.js card: useCanvasTex(W,H) + ctx.setTransform(k,0,0,k,ox,oy)).
//   extraArmOps/drawExtraArm/<ExtraArm>    a second person's arm from off-frame (holds the lens), see ExtraArmProps.
//   STICK.bounds                           local-unit bbox of the whole character (head + body + default arms).
//   face: preset name ('grin'|'smirk'|'smug'|'panic'), a Face object, or FaceLayers from faceAt(frame, keys)/blendFace.
//   pose: {armL, armR: {sh, el, hand} points in local units, handR?, torso?: {...}} — see DEFAULT_POSE.
// ANCHOR (0,0) = centre of the head circle (outer edge of the dark outline, radius 100). +y down.
// Draw order: torso/tie -> head -> face parts -> arms + hands (arms are in front of the head bottom, as in the original).
// The office set draws the desk IN FRONT of the character (torso is drawn down to y≈265 and must be occluded).
import React from 'react';
import {
  type Op, type P, circleD, ellipseD, ringD, strokeCurve, bandD, qPathD, smoothD, pts2d, qPts, arcBandD, q,
} from './stick_geo';
import {EXPR, type Face, type FaceLayers, type Part, faceLayers} from './stick_expr';
export {EXPR, faceAt, blendFace, withFace, type Face, type FaceKey, type FaceLayers} from './stick_expr';

// ---------------------------------------------------------------- palette (measured on flat, un-striped areas)
export const PAL = {
  outline: '#38262b', // head outline / hair rim (58,39,44 bottom … 40,30,37 lower right)
  face: '#e7d9d8', // 231,217,216
  faceShade: '#cbbbc8', // 203,187,200 lower-right inner shade
  feat: '#463735', // 70,55,53 eyes / lids / mouth
  brow: '#433131', // 67,49,49
  tooth: '#fef2ee', // 254,242,238
  hi: '#dfd0cf', // catch-light 223,208,207
  hair: '#2e1c1c', // 46,28,28
  hairHi: '#573a2a', // 87,58,42 strands
  rim: '#eead66', // 238,173,102 warm rim light on the left of the head
  shirt: '#e4a73f',
  shirtDark: '#b3711f',
  shirtLine: '#3a2522',
  tie: '#813d26', // 129,61,38
  tieHi: '#b0705a',
  collar: '#f3ede8',
  pen: '#3a5fb2', // 58,95,178
  limb: '#291f23', // 41,31,35 arms + hands
  sweat: '#8fb5d8', // 143,181,216
  sweatLine: '#433540',
  sweatHi: '#e8eef8',
};

export type Arm = {sh: P; el: P; hand: P};
export type Pose = {armL: Arm; armR: Arm; armTh?: number; handR?: number; hideArms?: boolean; rim?: Partial<Rim>;
  // look = 2.5D head turn/nod: shifts face parts, hairline and rim light inside the fixed head outline (local units).
  // measured: hairline at x=0 is y=-53 at look 0; f26 nod +7, f56 +15, f38 -5.
  look?: P;
  // body = torso offset relative to the head (local units). The original's head bobs on its body: the tie tip sits at
  // local y 187 at f27 but 214 at f34 (RN_BODY in stick_body.ts). Shoulders (arm roots) stay head-relative.
  body?: P;
  // hair = hairline offset when it differs from the face look (close-up f21-23: hairline nods +13..16, features only +2..6)
  hair?: P;
  // roll = head roll in degrees (+ = right side down), rotates the face parts about the head centre (f13-24: 4-8 deg)
  roll?: number;
  // squash = vertical scale of the HEAD silhouette (outline, face, hair, rim) about its bottom (local y=+100).
  // Measured: the original's "nod" is this squash (f21 0.894, f56 0.906, f38 1.03 stretch). Face parts are not squashed
  // (they are placed by look); pass hair as the measured hairline offset, the rig compensates it for the squash.
  squash?: number;
  // ---- 3/4-view options ----
  // hairEdge = lower edge of the hair as y values at HAIR_KX (local units, final positions; replaces the office hairline)
  hairEdge?: number[];
  // hairHi = the light strand band on the hair (arc band), null = none; default = office strands + part line
  hairHi?: Rim | null;
  // torso = 3/4-view torso: sx = x scale of the shirt outline about x=0, tie = tie group x shift, pocket 'R' = pocket+pen on screen-right
  torso?: {sx?: number; tie?: number; pocket?: 'L' | 'R'};
  // pen held in a hand: from (x,y) along ang (deg, 0 = +x, 90 = down) for len units; drawn under the hand dot of `hand`
  pen?: {x: number; y: number; ang: number; len: number; hand?: 'L' | 'R'};
  // hideArm = one arm hidden (behind the torso / below the door), e.g. the bank's screen-left arm
  hideArm?: 'L' | 'R';
};
export const HAIR_KX = [-92, -72, -52, -32, -12, 8, 28, 48, 68, 88];
// Catmull-Rom through the knots, resampled every 4 units, extended flat past the ends
const edgePts = (k: number[]): P[] => {
  const X = [-140, ...HAIR_KX, 140], Y = [k[0], ...k, k[k.length - 1]];
  const out: P[] = [];
  for (let i = 0; i < X.length - 1; i++) {
    const y0 = Y[Math.max(0, i - 1)], y1 = Y[i], y2 = Y[i + 1], y3 = Y[Math.min(Y.length - 1, i + 2)];
    const n = Math.max(1, Math.round((X[i + 1] - X[i]) / 4));
    for (let j = 0; j < n; j++) {
      const t = j / n;
      const y = 0.5 * (2 * y1 + (-y0 + y2) * t + (2 * y0 - 5 * y1 + 4 * y2 - y3) * t * t + (-y0 + 3 * y1 - 3 * y2 + y3) * t * t * t);
      out.push([X[i] + (X[i + 1] - X[i]) * t, y]);
    }
  }
  out.push([140, Y[Y.length - 1]]);
  return out;
};
export const DEFAULT_POSE: Pose = {
  armL: {sh: [-45, 100], el: [-125, 195], hand: [-100, 205]},
  armR: {sh: [42, 100], el: [118, 195], hand: [100, 205]},
  armTh: 9.5,
  handR: 17,
};
export const STICK = {
  bounds: {x0: -150, y0: -105, x1: 150, y1: 270},
  headR: 100,
  faceCircle: {x: -7.2, y: -11.8, r: 99.6},
};

const HEAD = circleD(0, 0, 100);
const FACE_CLIP = circleD(-7.2, -11.8, 99.6);
// hairline: big arc (centre 0,95 r148.5) across the forehead, sideburns down to y≈+18 (L) / +15 (R)
const hairPts = (dx = 0, dy = 0): P[] => {
  const pts: P[] = [[-112, 20], [-86, 20]];
  // left side up the rim, then the forehead arc
  for (let a = 236; a <= 304; a += 2) {
    const r = (a * Math.PI) / 180;
    pts.push([Math.cos(r) * 148.5, 95 + Math.sin(r) * 148.5]);
  }
  pts.push([84.5, -12], [86.5, 4], [88, 13], [96, 16.5], [112, 16.5]);
  return [...pts.map(([x, y]) => [x + dx, y + dy] as P), [140, -140], [-140, -140]];
};

const partOps = (p: Part): Op[] => {
  const op = p.op ?? 1;
  if (op <= 0.001) return [];
  switch (p.kind) {
    case 'brow': {
      const {p0, c, p2} = strokeCurve(p.x, p.y, p.len, p.ang, p.arch);
      return [{d: bandD(p0, c, p2, p.th, p.th0 ?? p.th), fill: PAL.brow, op}];
    }
    case 'lid': {
      const {p0, c, p2} = strokeCurve(p.x, p.y, p.len, p.ang, p.arch);
      return [{d: qPathD(p0, c, p2), stroke: PAL.feat, sw: p.th, cap: 'round', op}];
    }
    case 'eye': {
      const o: Op[] = [];
      const clip = p.clipY !== undefined ? pts2d([[p.x - 40, p.clipY], [p.x + 40, p.clipY], [p.x + 40, p.y + 60], [p.x - 40, p.y + 60]]) : undefined;
      if (p.h > 0.3) o.push({d: ellipseD(p.x, p.y, p.w / 2, p.h / 2), fill: PAL.feat, op, clip});
      if (p.hi && p.h > 8) o.push({d: circleD(p.x + p.hi.dx, p.y + p.hi.dy, p.hi.r), fill: PAL.hi, op, clip});
      return o;
    }
    case 'ring': {
      const sy = p.sy ?? 1;
      return [
        {d: ringD(p.x, p.y, p.r, p.th, sy), fill: PAL.feat, op},
        {d: circleD(p.x + p.pupil.dx, p.y + p.pupil.dy * sy, p.pupil.r), fill: PAL.feat, op},
      ];
    }
    case 'grin': {
      const up = qPts(p.L, p.up, p.R, 32), lo = qPts(p.R, p.lo, p.L, 32);
      const shape = pts2d([...up, ...lo]);
      const o: Op[] = [{d: shape, fill: PAL.feat, stroke: PAL.feat, sw: p.corner ?? 3, cap: 'round', op}];
      if (p.teeth) {
        // tooth blocks: between the upper curve shifted down by top and top+h, spanning xs
        const yAt = (x: number) => {
          // solve upper quadratic for x (monotonic in x) by bisection
          let a = 0, b = 1;
          for (let i = 0; i < 30; i++) {
            const m = (a + b) / 2;
            if (q(p.L, p.up, p.R, m)[0] < x) a = m; else b = m;
          }
          return q(p.L, p.up, p.R, (a + b) / 2)[1];
        };
        for (const [x0, x1] of p.teeth.xs) {
          const t: P[] = [[x0, yAt(x0) + p.teeth.top], [x1, yAt(x1) + p.teeth.top], [x1, yAt(x1) + p.teeth.top + p.teeth.h], [x0, yAt(x0) + p.teeth.top + p.teeth.h]];
          o.push({d: pts2d(t), fill: PAL.tooth, op, clip: shape});
        }
      }
      if (p.low) o.push({d: pts2d([[p.low.x0, p.low.y], [p.low.x1, p.low.y - 0.6]], false), stroke: PAL.tooth, sw: p.low.th, cap: 'round', op: op * 0.8, clip: shape});
      return o;
    }
    case 'o':
      return [{d: ellipseD(p.x, p.y, p.rx, p.ry, p.ang), fill: PAL.feat, op}];
    case 'wave':
      return [{d: smoothD(p.pts), stroke: PAL.feat, sw: p.th, cap: 'round', op}];
    case 'sweat': {
      // teardrop, tip up (rotated by ang): bulb radius 9.1 incl. half outline, tip length tip, outline 2.8.
      // measured fill bbox f80: 15.5 x 23.3 units; it slides down and stretches (sy) until f105.
      const s = p.s, sy = p.sy ?? 1, tip = p.tip ?? 8.6, a = (p.ang * Math.PI) / 180, r = 9.1;
      const tr = (x: number, y: number): P => [p.x + (x * Math.cos(a) - y * sy * Math.sin(a)) * s, p.y + (x * Math.sin(a) + y * sy * Math.cos(a)) * s];
      const drop: P[] = [];
      for (let i = 0; i <= 72; i++) {
        const t = (i / 72) * Math.PI * 2;
        const up = Math.max(0, Math.cos(t)); // 1 at the top
        const x = Math.sin(t) * r * (1 - (p.nar ?? 0.55) * Math.pow(up, p.pw ?? 1.6)); // nar/pw: upper-body narrowing
        const y = -Math.cos(t) * r - Math.pow(up, 2.0) * tip;
        drop.push(tr(x, y));
      }
      return [
        {d: pts2d(drop), fill: PAL.sweat, stroke: PAL.sweatLine, sw: 2.8, op},
        {d: ellipseD(...tr(-3.4, -1.0), 1.6 * s, 3.2 * s * sy, p.ang + 18), fill: PAL.sweatHi, op},
      ];
    }
  }
  return [];
};

const sp = (p: P, d: P): P => [p[0] + d[0], p[1] + d[1]];
const rot = (p: P, c: number, s: number): P => [p[0] * c - p[1] * s, p[0] * s + p[1] * c];
// roll a face part about the head centre (deg). Shapes keep their own orientation except strokes/'o' (ang += roll).
export const rollPart = (p: Part, deg: number): Part => {
  if (!deg) return p;
  const a = (deg * Math.PI) / 180, c = Math.cos(a), s = Math.sin(a), R = (q2: P) => rot(q2, c, s);
  switch (p.kind) {
    case 'grin': {
      const L = R(p.L), Rr = R(p.R), up = R(p.up), lo = R(p.lo), dx = up[0] - p.up[0];
      return {...p, L, R: Rr, up, lo, teeth: p.teeth && {...p.teeth, xs: p.teeth.xs.map(([x0, x1]) => [x0 + dx, x1 + dx] as [number, number])},
        low: p.low && {...p.low, x0: p.low.x0 + dx, x1: p.low.x1 + dx, y: R([(p.low.x0 + p.low.x1) / 2, p.low.y])[1]}};
    }
    case 'wave':
      return {...p, pts: p.pts.map(R)};
    case 'eye': {
      const q2 = R([p.x, p.y]);
      return {...p, x: q2[0], y: q2[1], clipY: p.clipY === undefined ? undefined : p.clipY + q2[1] - p.y};
    }
    case 'brow': case 'lid': case 'o': case 'sweat': {
      const q2 = R([p.x, p.y]);
      return {...p, x: q2[0], y: q2[1], ang: p.ang + deg} as Part;
    }
    default: {
      const q2 = R([p.x, p.y]);
      return {...p, x: q2[0], y: q2[1]} as Part;
    }
  }
};
export const shiftPart = (p: Part, d: P): Part => {
  if (!d[0] && !d[1]) return p;
  switch (p.kind) {
    case 'grin':
      return {...p, L: sp(p.L, d), R: sp(p.R, d), up: sp(p.up, d), lo: sp(p.lo, d), teeth: p.teeth && {...p.teeth, xs: p.teeth.xs.map(([a, b]) => [a + d[0], b + d[0]] as [number, number])}, low: p.low && {...p.low, y: p.low.y + d[1], x0: p.low.x0 + d[0], x1: p.low.x1 + d[0]}};
    case 'wave':
      return {...p, pts: p.pts.map((q2) => sp(q2, d))};
    case 'eye':
      return {...p, x: p.x + d[0], y: p.y + d[1], clipY: p.clipY === undefined ? undefined : p.clipY + d[1]};
    default:
      return {...p, x: p.x + d[0], y: p.y + d[1]} as Part;
  }
};

const torsoOps = (body: P = [0, 0], to: NonNullable<Pose['torso']> = {}, wv?: WomanStyle): Op[] => {
  if (wv) return womanTorsoOps(body, to, wv);
  // measured outer edge (incl. outline) at f44/f89: y94 -47.5/+44, y118 -46/+45, y134 -58.5/+52.5, y150 -61/+55
  const T: P[] = [[-42, 84], [-47, 96], [-53, 118], [-58.5, 136], [-61.5, 158], [-63, 190], [-60, 225], [-48, 252], [-24, 264], [0, 267], [24, 264], [48, 252], [58, 225], [60, 190], [58, 158], [54, 136], [49, 118], [44, 96], [40, 84], [0, 78]];
  const sx = to.sx ?? 1, td = to.tie ?? 0, pk = to.pocket === 'R' ? -1 : 1;
  const T2 = sx === 1 ? T : T.map(([x, y]) => [x * sx, y] as P);
  const closed = smoothD([...T2, T2[0], T2[1]]);
  // lit from the left: 240,177,50 (left) -> 175,112,35 (right half)
  const shirt = {x1: -40, y1: 0, x2: 30, y2: 0, stops: [[0, '#f0b132'], [0.45, '#eaae35'], [0.75, '#c58428'], [1, '#af7023']] as [number, string][]};
  // tie + collar, measured in torso-local units on f34/f77/f89 axis x = TC:
  // a dark neck "funnel" (two collar wings with a V notch on top, edges converging onto the knot), two thin white collar
  // claws inside it, a brown knot, a dark band, then the blade with a ~4-unit dark outline and 4 light stripes falling to the right.
  const TC = -2.25;
  const mir = (pts: P[]): P[] => pts.map(([u, y]) => [TC - u, y] as P);
  const rgt = (pts: P[]): P[] => pts.map(([u, y]) => [TC + u, y] as P);
  const funR: P[] = [[9.75, 100], [16.25, 98], [20, 96.8], [22.6, 97.3], [22.9, 99], [21.3, 102], [19.8, 104.5], [17.8, 108], [15.3, 112], [12.8, 116], [10.3, 120], [9, 122.8]];
  const funnel: P[] = [[TC, 103.3], ...rgt(funR), ...mir(funR).reverse()];
  const clawR: P[] = [[15.7, 102.6], [14.9, 104], [13.8, 106], [12.8, 108], [11.3, 110], [10.3, 112], [10, 113.5], [10.05, 112], [10.4, 110], [10.4, 107.5], [9.4, 104.3]];
  const tie = {x1: -7.5, y1: 0, x2: 2, y2: 0, stops: [[0, '#824334'], [0.474, '#7b3825'], [1, '#713522']] as [number, string][]};
  // blade = outline MIDLINE (stroke 4.2 centred): fill -7.5..2 at y124-140, outer -16.5..8 at y190, tip (-5, 215.5) outer
  const tieBlade: P[] = [[-9.3, 119], [4.8, 119], [4.6, 140], [5, 160], [5.5, 180], [6, 192.5], [-5, 213.4], [-14.5, 191.5], [-13.5, 176], [-12, 158], [-10.5, 140]];
  const tieClip = pts2d(tieBlade);
  const stripes: Op[] = [];
  for (let k = 0; k < 4; k++) {
    // centre at x=-4: y 138.7 + 17.9k, slope +0.72 (falling to the right), 4 units tall vertically, (183,115,83)
    const y = 138.7 + k * 17.9;
    stripes.push({d: `M-18 ${y - 0.72 * 14}L12 ${y + 0.72 * 16}`, stroke: '#b77353', sw: 3.2, cap: 'butt', clip: tieClip});
  }
  const tieM: Op['m'] = td ? [1, 0, 0, 1, td, 0] : undefined;
  const tieOps: Op[] = [
    // neck funnel + collar claws (symmetric about TC)
    {d: pts2d(funnel), fill: PAL.shirtLine},
    {d: pts2d(rgt(clawR)), fill: PAL.collar},
    {d: pts2d(mir(clawR)), fill: PAL.collar},
    // knot fill (its outline is the funnel)
    {d: pts2d([[-7.6, 108.6], [3.1, 108.6], [2.1, 117.6], [-7.1, 117.6]]), fill: tie},
    // blade
    {d: tieClip, fill: tie},
    ...stripes,
    {d: tieClip, stroke: PAL.shirtLine, sw: 4.2},
  ];
  const ops: Op[] = [
    {d: closed + 'Z', fill: shirt, stroke: PAL.shirtLine, sw: 3.2},
    // pocket (mirrored to screen-right in the bank's 3/4 view)
    {d: pts2d([[-48 * pk, 118], [-17 * pk, 118], [-17 * pk, 142], [-48 * pk, 142]]), stroke: '#91612b', sw: 2.6},
    ...tieOps.map((o) => (tieM ? {...o, m: tieM} : o)),
    // pen (measured outer x -28.5..-21 (7.7 wide), blue 4.8 wide, outer y 91.5..125.5), in front of the funnel
    {d: `M${-24.7 * pk} 95.4L${-24.7 * pk} 121.6`, stroke: PAL.shirtLine, sw: 7.7, cap: 'round'},
    {d: `M${-24.7 * pk} 95.4L${-24.7 * pk} 121.6`, stroke: PAL.pen, sw: 4.8, cap: 'round'},
  ];
  if (!body[0] && !body[1]) return ops;
  return ops.map((o) => ({...o, m: mul([1, 0, 0, 1, body[0], body[1]], o.m)}));
};
const mul = (a: NonNullable<Op['m']>, b?: Op['m']): NonNullable<Op['m']> =>
  b ? [a[0] * b[0] + a[2] * b[1], a[1] * b[0] + a[3] * b[1], a[0] * b[2] + a[2] * b[3], a[1] * b[2] + a[3] * b[3], a[0] * b[4] + a[2] * b[5] + a[4], a[1] * b[4] + a[3] * b[5] + a[5]] : a;

// ---------------------------------------------------------------- WOMAN variant 
// Two woman presets: the AUDITOR (f1065-1330: auburn hair with a part line, bun with a
// red pencil, round glasses with grey lenses, purple V-neck top) and the TELLER on the kiosk screen (f104-300: dark-brown
// hair with bun + pencil, no glasses, teal scoop-neck top). Same head/face API; measured on src f1095 (head R 189 px).
export type WomanStyle = {
  hair: Op['fill']; hairLine: string; bun: P; bunR: [number, number]; pencil?: {a: P; b: P; th: number; color: string};
  part?: {a: P; b: P}; edge: number[]; glasses?: {L: P; R: P; r: number; th: number; lens: string; lensOp: number};
  top: Op['fill']; topLine: string; neck: 'V' | 'scoop'; tx: number; sx: number;
  lobe?: {x: number; y: number; rx: number; ry: number; ang: number}; // hair volume overhanging the head circle (left)
};
export const WOMAN: Record<'auditor' | 'teller', WomanStyle> = {
  auditor: {
    hair: {x1: -90, y1: -60, x2: 90, y2: 30, stops: [[0, '#88401f'], [0.55, '#9c4c2a'], [1, '#b25731']]}, hairLine: '#3a2420', // f1095: 136,62,31 left -> 178,87,49 right
    bun: [37, -104], bunR: [30, 25], lobe: {x: -72, y: -55, rx: 36, ry: 22, ang: -42},
    pencil: {a: [-21, -117], b: [17, -106], th: 6.5, color: '#c8553f'},
    part: {a: [-9, -86], b: [-13, -54]},
    edge: [-24, -30, -34, -31, -25, -12, 1, 14, 27, 40],
    glasses: {L: [-45, 5], R: [-6, 5], r: 18, th: 4, lens: '#77737a', lensOp: 0.42},
    top: {x1: -50, y1: 0, x2: 80, y2: 0, stops: [[0, '#9068c0'], [0.5, '#895ab4'], [1, '#6c4aa0']]}, topLine: '#2a1d2e', neck: 'V', tx: 14, sx: 1.15,
  },
  teller: {
    // dark-brown dome of hair, bun high on top
    // with a pink-red pencil, NO glasses, teal scoop-neck top; hair 73,45,30, bun 86,60,44, top 59,158,152
    hair: {x1: -90, y1: -60, x2: 90, y2: 30, stops: [[0, '#55372a'], [0.5, '#492d1e'], [1, '#3a2418']]}, hairLine: '#22140f',
    // the kiosk head is squashed (top -75 / bottom +93 units => pass pose.squash 0.86); bun/pencil are final positions
    bun: [4, -88], bunR: [26, 23],
    pencil: {a: [12, -104], b: [28, -96], th: 6, color: '#d4675c'},
    part: undefined,
    edge: [-2, -12, -24, -33, -39, -41, -41, -38, -30, -15], // column profiles f262 (head 990,1534 R68 px)
    top: {x1: -50, y1: 0, x2: 80, y2: 0, stops: [[0, '#3fa69f'], [0.5, '#3b9e98'], [1, '#2b7f7b']]}, topLine: '#1d2a2c', neck: 'scoop', tx: 0, sx: 1.0,
  },

};
const womanTorsoOps = (body: P, to: NonNullable<Pose['torso']>, w: WomanStyle): Op[] => {
  const T: P[] = [[-42, 84], [-47, 96], [-53, 118], [-58.5, 136], [-61.5, 158], [-63, 190], [-60, 225], [-48, 252], [-24, 264], [0, 267], [24, 264], [48, 252], [58, 225], [60, 190], [58, 158], [54, 136], [49, 118], [44, 96], [40, 84], [0, 78]];
  const sx = (to.sx ?? 1) * w.sx, tx = w.tx;
  const T2 = T.map(([x, y]) => [x * sx + tx, y] as P);
  const ops: Op[] = [{d: smoothD([...T2, T2[0], T2[1]]) + 'Z', fill: w.top, stroke: w.topLine, sw: 3.2}];
  if (w.neck === 'V') {
    // f1095: V lines (-44,106)->(-20,168)<-(2,104), lapel lines on down to y 210
    ops.push({d: 'M-44 106L-20 168L2 104', stroke: w.topLine, sw: 4, cap: 'round'});
    ops.push({d: 'M-30 128L-21 152L-11 127', stroke: '#a68ad6', sw: 3, cap: 'round'});
    ops.push({d: 'M-20 168L-25 212M-20 168L-13 212', stroke: w.topLine, sw: 3.2, cap: 'round'});
  } else {
    ops.push({d: 'M-30 92Q-8 122 16 92', stroke: w.topLine, sw: 3.6, fill: PAL.face});
  }
  if (!body[0] && !body[1]) return ops;
  return ops.map((o) => ({...o, m: [1, 0, 0, 1, body[0], body[1]] as Op['m']}));
};
const womanHeadOps = (w: WomanStyle, front: boolean): Op[] => {
  if (!front) return [];
  const o: Op[] = [];
  if (w.lobe) {
    const l = w.lobe, e = ellipseD(l.x, l.y, l.rx, l.ry, l.ang);
    o.push({d: e, fill: w.hair, clip: pts2d(hairPoly([0, 0], w.edge))});
    o.push({d: e, stroke: w.hairLine, sw: 4.2, clip: 'M-300 -300H300V300H-300Z' + circleD(0, 0, 97)});
  }
  // bun sits on top of the head, in front of the head outline; outline only on its free (upper) side
  o.push({d: ellipseD(w.bun[0], w.bun[1], w.bunR[0], w.bunR[1]), fill: w.hair});
  o.push({d: arcBandD(w.bun[0], w.bun[1], (w.bunR[0] + w.bunR[1]) / 2, 150, 390, 4.2, 0.15), fill: w.hairLine});
  if (w.pencil) {
    const {a, b, th, color} = w.pencil;
    o.push({d: `M${a[0]} ${a[1]}L${b[0]} ${b[1]}`, stroke: w.hairLine, sw: th + 3, cap: 'round'});
    o.push({d: `M${a[0]} ${a[1]}L${b[0]} ${b[1]}`, stroke: color, sw: th, cap: 'round'});
  }
  if (w.part) o.push({d: `M${w.part.a[0]} ${w.part.a[1]}L${w.part.b[0]} ${w.part.b[1]}`, stroke: w.hairLine, sw: 4, cap: 'round', clip: HEAD});
  return o;
};
const glassesOps = (w: WomanStyle, lk: P): Op[] => {
  const g = w.glasses;
  if (!g) return [];
  const L = sp(g.L, lk), R = sp(g.R, lk);
  return [
    {d: circleD(L[0], L[1], g.r) + circleD(R[0], R[1], g.r), fill: g.lens, op: g.lensOp, clip: HEAD},
    {d: ringD(L[0], L[1], g.r + g.th / 2, g.th) + ringD(R[0], R[1], g.r + g.th / 2, g.th), fill: PAL.feat, clip: HEAD},
    {d: `M${L[0] + g.r} ${L[1] - 3}Q${(L[0] + R[0]) / 2} ${L[1] - 7} ${R[0] - g.r} ${R[1] - 3}`, stroke: PAL.feat, sw: 3.4, cap: 'round'},
    {d: `M${R[0] + g.r} ${R[1] - 4}L${R[0] + g.r + 22} ${R[1] - 8}`, stroke: PAL.feat, sw: 3, cap: 'round', clip: HEAD},
  ];
};

export type Rim = {x: number; y: number; r: number; a0: number; a1: number; th: number};
export const RIM_DEFAULT: Rim = {x: -4.9, y: 1.0, r: 76.2, a0: 189, a1: 270, th: 4.6}; // measured f33-105 (rigid to the head)
export type HeadStyle = {edge?: number[]; hi?: Rim | null; hairFill?: Op['fill']; hiFill?: string; face?: string; faceShade?: string; outline?: Op['fill']};
const headOps = (rim: Rim, look: P, hair: P = look, sy = 1, hs: HeadStyle = {}): Op[] => {
  // hair/rim offsets are measured final positions: undo the squash for them (hairline y=-53, rim centre y≈+1)
  const h2: P = sy === 1 ? hair : [hair[0], 153 + (hair[1] - 153) / sy];
  const r2: P = sy === 1 ? look : [look[0], 99 + (look[1] - 99) / sy - (1 - sy) * 0];
  // a measured hairEdge is a final position too: undo the squash for it
  const hs2 = hs.edge && sy !== 1 ? {...hs, edge: hs.edge.map((y) => 100 + (y - 100) / sy)} : hs;
  const ops = headOpsRaw(rim, r2, h2, hs2);
  if (sy === 1) return ops;
  const m: Op['m'] = [1, 0, 0, sy, 0, 100 - 100 * sy];
  return ops.map((o) => ({...o, m}));
};
const hairPoly = (hair: P, edge?: number[]): P[] => (edge ? [...edgePts(edge), [140, -140], [-140, -140]] : hairPts(hair[0], hair[1]));
const headOpsRaw = (rim: Rim, look: P, hair: P, hs: HeadStyle = {}): Op[] => [
  // outline: 58,41,47 lower-left -> 54,35,42 bottom -> 46,31,39 lower-right
  {d: HEAD, fill: hs.outline ?? {x1: -70, y1: 0, x2: 70, y2: 40, stops: [[0, '#3a292f'], [0.5, '#36232a'], [1, '#2e1f27']]}},
  {d: circleD(0, 0, 93), fill: hs.face ?? PAL.face, clip: FACE_CLIP},
  // inner shade, lower right
  {d: circleD(-7.2, -11.8, 99.6) + circleD(-19, -22, 99), fill: hs.faceShade ?? PAL.faceShade, clip: FACE_CLIP, clip2: HEAD, blur: 3, op: 0.9},
  // ^ FACE_CLIP pokes ~13 units past the head at the upper left; its blurred edge painted a pale halo -> also clip to HEAD
  // hair: 58,40,38 left -> 61,39,35 top -> 35,20,22 right
  {d: pts2d(hairPoly(hair, hs.edge)), fill: hs.hairFill ?? {x1: -90, y1: 0, x2: 90, y2: 0, stops: [[0, '#3a2826'], [0.5, '#3a2622'], [1, '#211416']]}, clip: HEAD},
  ...(hs.hi === undefined
    ? [
        {d: arcBandD(0, 12, 86, 238, 292, 6), fill: PAL.hairHi, clip: HEAD} as Op,
        {d: 'M-48 -97L-42 -74', stroke: '#1f1414', sw: 2.4, cap: 'round', clip: HEAD} as Op,
      ]
    : hs.hi === null
      ? []
      : [{d: arcBandD(hs.hi.x, hs.hi.y, hs.hi.r, hs.hi.a0, hs.hi.a1, hs.hi.th, 0.5), fill: hs.hiFill ?? '#a88470', clip: pts2d(hairPoly(hair, hs.edge))} as Op]),
  ...(rim.th > 0 ? [{d: arcBandD(rim.x + look[0], rim.y + look[1], rim.r, rim.a0, rim.a1, rim.th, 0.22), fill: PAL.rim, clip: HEAD, blur: 0.6} as Op] : []),
];

const armOps = (pose: Pose): Op[] => {
  if (pose.hideArms) return [];
  const th = pose.armTh ?? 9.5, hr = pose.handR ?? 17;
  const o: Op[] = [];
  const pen = pose.pen;
  for (const [side, a] of [['L', pose.armL], ['R', pose.armR]] as const) {
    if (pose.hideArm === side) continue;
    o.push({d: pts2d([a.sh, a.el, a.hand], false), stroke: PAL.limb, sw: th, cap: 'round'});
    if (pen && (pen.hand ?? 'R') === side) {
      // held pen: dark outline + blue barrel (office pocket pen colours), under the hand dot
      const r = (pen.ang * Math.PI) / 180, b: P = [pen.x + Math.cos(r) * pen.len, pen.y + Math.sin(r) * pen.len];
      o.push({d: `M${pen.x} ${pen.y}L${b[0]} ${b[1]}`, stroke: PAL.shirtLine, sw: 7.7, cap: 'round'});
      o.push({d: `M${pen.x} ${pen.y}L${b[0]} ${b[1]}`, stroke: PAL.pen, sw: 4.8, cap: 'round'});
    }
    o.push({d: circleD(a.hand[0], a.hand[1], hr), fill: PAL.limb});
  }
  return o;
};

export type StickProps = {face?: string | Face | FaceLayers; expr?: string; pose?: Partial<Pose>; parts?: {torso?: boolean; head?: boolean; arms?: boolean};
  // who: 'man' (default) | 'auditor' | 'teller' (WOMAN presets) | a custom WomanStyle
  who?: 'man' | 'auditor' | 'teller' | WomanStyle;
  // head = bank-scene head colours (face/shade/hair), see BANK_HEAD in stick_bank.ts
  head?: Partial<HeadStyle>};
const toLayers = (face: StickProps['face']): FaceLayers => {
  if (!face) return faceLayers(EXPR.grin);
  if (typeof face === 'string') return faceLayers(EXPR[face]);
  if (Array.isArray(face)) return face;
  return faceLayers(face as Face);
};
export const buildStickman = ({face, expr, pose, parts, who, head}: StickProps): Op[] => {
  const wv: WomanStyle | undefined = !who || who === 'man' ? undefined : typeof who === 'string' ? WOMAN[who] : who;
  const P2: Pose = {...DEFAULT_POSE, ...(pose ?? {})};
  const L = toLayers(face ?? (expr && EXPR[expr] ? expr : undefined));
  const lk: P = P2.look ?? [0, 0];
  // face parts are clipped to the visible face: (squashed) face circle minus the (squashed) hair, even-odd
  const sy = P2.squash ?? 1, hr = P2.hair ?? lk, Y = (y: number) => 100 + (y - 100) * sy;
  const h2y = sy === 1 ? hr[1] : 153 + (hr[1] - 153) / sy;
  const edge = P2.hairEdge ?? wv?.edge;
  const hs: HeadStyle = {...(head ?? {}), ...(edge ? {edge} : {}), ...(P2.hairHi !== undefined ? {hi: P2.hairHi} : wv ? {hi: null} : {}), ...(wv ? {hairFill: wv.hair} : {})};
  const hairFinal = (edge ? hairPoly(hr, edge.map((y) => 100 + (y - 100) / sy)) : hairPts(hr[0], h2y)).map(([x, y]) => [x, Y(y)] as P);
  const partClip = (sy === 1 ? FACE_CLIP : ellipseD(-7.2, Y(-11.8), 99.6, 99.6 * sy)) + pts2d(hairFinal);
  // face parts (incl. sweat) never leave the (squashed) head circle either (FACE_CLIP pokes past it upper left)
  const headClip = sy === 1 ? HEAD : ellipseD(0, Y(0), 100, 100 * sy);
  const sweat = L.filter((l) => l.part.kind === 'sweat');
  const rest = L.filter((l) => l.part.kind !== 'sweat');
  return [
    ...(parts?.torso === false ? [] : torsoOps(P2.body, P2.torso, wv)),
    ...(parts?.head === false ? [] : headOps({...RIM_DEFAULT, ...(wv ? {th: 0} : {}), ...(P2.rim ?? {})}, P2.look ?? [0, 0], P2.hair ?? P2.look ?? [0, 0], P2.squash ?? 1, hs)),
    ...(parts?.head === false || !wv ? [] : womanHeadOps(wv, true)),
    ...(parts?.head === false ? [] : rest.flatMap((l) => partOps(shiftPart(rollPart(l.part, P2.roll ?? 0), lk)).map((o) => ({...o, clip: o.clip ?? partClip, clip2: headClip})))),
    // sweat sits BEHIND the hair (it slides out from under the hair line), so it shares the face/hair clip
    ...(parts?.head === false ? [] : sweat.flatMap((l) => partOps(shiftPart(rollPart(l.part, P2.roll ?? 0), lk)).map((o) => ({...o, clip: o.clip ?? partClip, clip2: headClip})))),
    ...(parts?.head === false || !wv ? [] : glassesOps(wv, lk)),
    ...(parts?.arms === false ? [] : armOps(P2)),
  ];
};

// ---------------------------------------------------------------- SVG renderer
let uid = 0;
export const StickSVG: React.FC<{ops: Op[]; id?: string}> = ({ops, id}) => {
  const base = id ?? `stk${uid++}`;
  return (
    <>
      <defs>
        {ops.map((o, i) => (o.clip ? <clipPath key={'c' + i} id={`${base}c${i}`}><path d={o.clip} clipRule="evenodd" /></clipPath> : null))}
        {ops.map((o, i) => (o.clip2 ? <clipPath key={'k' + i} id={`${base}k${i}`}><path d={o.clip2} clipRule="evenodd" /></clipPath> : null))}
        {ops.map((o, i) =>
          o.fill && typeof o.fill !== 'string' ? (
            <linearGradient key={'g' + i} id={`${base}g${i}`} gradientUnits="userSpaceOnUse" x1={o.fill.x1} y1={o.fill.y1} x2={o.fill.x2} y2={o.fill.y2}>
              {o.fill.stops.map(([t, c], j) => <stop key={j} offset={t} stopColor={c} />)}
            </linearGradient>
          ) : null,
        )}
        {ops.map((o, i) => (o.blur ? <filter key={'f' + i} id={`${base}f${i}`} {...(o.stroke ? {filterUnits: 'userSpaceOnUse', x: -2000, y: -2000, width: 4000, height: 4000} : {x: '-50%', y: '-50%', width: '200%', height: '200%'})}><feGaussianBlur stdDeviation={o.blur} /></filter> : null))}
      </defs>
      {ops.map((o, i) => {
        const el = (
          <path
            d={o.d}
            fill={o.fill === undefined ? 'none' : typeof o.fill === 'string' ? o.fill : `url(#${base}g${i})`}
            fillRule="evenodd"
            stroke={o.stroke ?? 'none'}
            strokeWidth={o.sw}
            strokeLinecap={o.cap ?? 'round'}
            strokeLinejoin="round"
            opacity={o.op ?? 1}
            filter={o.blur ? `url(#${base}f${i})` : undefined}
          />
        );
        const inner1 = o.clip ? <g clipPath={`url(#${base}c${i})`}>{el}</g> : el;
        const inner = o.clip2 ? <g clipPath={`url(#${base}k${i})`}>{inner1}</g> : inner1;
        return o.m ? <g key={i} transform={`matrix(${o.m.join(' ')})`}>{inner}</g> : <React.Fragment key={i}>{inner}</React.Fragment>;
      })}
    </>
  );
};

export const Stickman: React.FC<StickProps & {x?: number; y?: number; scale?: number; rot?: number; w?: number; h?: number; id?: string}> = ({
  x = 540, y = 600, scale = 3, rot = 0, w = 1080, h = 1920, id, ...rest
}) => {
  const ops = buildStickman(rest);
  return (
    <svg width={w} height={h} viewBox={`0 0 ${w} ${h}`} style={{position: 'absolute', left: 0, top: 0, overflow: 'visible'}}>
      <g transform={`translate(${x} ${y}) rotate(${rot}) scale(${scale})`}>
        <StickSVG ops={ops} id={id} />
      </g>
    </svg>
  );
};

// ---------------------------------------------------------------- canvas renderer (three.js card)
// ctx must already map local units -> canvas px, e.g. ctx.setTransform(k,0,0,k, -STICK.bounds.x0*k, -STICK.bounds.y0*k)
export const drawOps = (ctx: CanvasRenderingContext2D, ops: Op[]) => {
  const k = Math.hypot(ctx.getTransform().a, ctx.getTransform().b) || 1;
  for (const o of ops) {
    ctx.save();
    if (o.m) ctx.transform(o.m[0], o.m[1], o.m[2], o.m[3], o.m[4], o.m[5]);
    if (o.clip) ctx.clip(new Path2D(o.clip), 'evenodd');
    if (o.clip2) ctx.clip(new Path2D(o.clip2), 'evenodd');
    ctx.globalAlpha = o.op ?? 1;
    if (o.blur) ctx.filter = `blur(${o.blur * k}px)`;
    const p = new Path2D(o.d);
    if (o.fill) {
      if (typeof o.fill === 'string') ctx.fillStyle = o.fill;
      else {
        const g = ctx.createLinearGradient(o.fill.x1, o.fill.y1, o.fill.x2, o.fill.y2);
        for (const [t, c] of o.fill.stops) g.addColorStop(t, c);
        ctx.fillStyle = g;
      }
      ctx.fill(p, 'evenodd');
    }
    if (o.stroke) {
      ctx.strokeStyle = o.stroke; ctx.lineWidth = o.sw ?? 1; ctx.lineCap = o.cap ?? 'round'; ctx.lineJoin = 'round';
      ctx.stroke(p);
    }
    ctx.restore();
  }
};
export const drawStickman = (ctx: CanvasRenderingContext2D, props: StickProps) => drawOps(ctx, buildStickman(props));

// ---------------------------------------------------------------- ExtraArm: a second person's stick arm entering from off-frame
// Round 4: in the original the magnifier is held by ANOTHER person: dark hand ball on the handle, straight forearm (hidden under
// the handle, reappears past its end), cream cuff with a dark outline, purple sleeve running off-frame. Same ink as the rig's limbs.
// All lengths are in the CALLER's units (screen px for a 2D overlay, or card units); defaults are measured ratios to `th`
// (forearm stroke width) from the original f39-50 (th 31 px): hand r 1.25 th, cuff starts 9.7 th from the hand centre,
// cuff outer width 4.3 th, cuff length to the sleeve 4.45 th, outline 0.32 th, sleeve outer width 4.8 th.
// part: 'arm' = forearm + sleeve + cuff (draw UNDER the lens handle), 'hand' = the ball (draw OVER the handle), 'all' = both.
export type ExtraArmProps = {
  hand: P; to: P; th: number; handR?: number; cuffAt?: number; cuffLen?: number; cuffW?: number; sleeveW?: number; outline?: number;
  colors?: {limb?: string; cuff?: string; sleeve?: string}; part?: 'arm' | 'hand' | 'all';
};
export const EXTRA_ARM_COLORS = {limb: '#291a1e', cuff: '#d4cbbd', sleeve: '#6a52ae'}; // measured medians 41,26,30 / 212,203,189 / 106,82,174
export const extraArmOps = (a: ExtraArmProps): Op[] => {
  const th = a.th, hr = a.handR ?? 1.25 * th, c0 = a.cuffAt ?? 9.7 * th, cl = a.cuffLen ?? 4.45 * th;
  const cw = a.cuffW ?? 4.3 * th, sw = a.sleeveW ?? 4.8 * th, ow = a.outline ?? 0.32 * th;
  const col = {...EXTRA_ARM_COLORS, ...(a.colors ?? {})}, part = a.part ?? 'all';
  const dx = a.to[0] - a.hand[0], dy = a.to[1] - a.hand[1], L = Math.hypot(dx, dy) || 1, u: P = [dx / L, dy / L], n: P = [-u[1], u[0]];
  const at = (t: number, s = 0): P => [a.hand[0] + u[0] * t + n[0] * s, a.hand[1] + u[1] * t + n[1] * s];
  // capsule with a rounded START cap (towards the hand) and a square far end, from t0 to t1, outer width w
  const capsule = (t0: number, t1: number, w: number): string => {
    const r = w / 2, arc: P[] = [];
    for (let i = 0; i <= 24; i++) { const ang = (i / 24) * Math.PI; arc.push(at(t0 + r - Math.sin(ang) * r, -Math.cos(ang) * r)); }
    return pts2d([...arc, at(t1, r), at(t1, -r)]);
  };
  const o: Op[] = [];
  if (part !== 'hand') {
    const tEnd = Math.max(L, c0 + cl + sw);
    o.push({d: pts2d([at(0), at(c0 + cw / 2)], false), stroke: col.limb, sw: th, cap: 'round'}); // forearm (ends inside the cuff)
    o.push({d: capsule(c0 + cl - sw / 2, tEnd, sw), fill: col.sleeve, stroke: col.limb, sw: ow});  // sleeve, runs off-frame
    o.push({d: capsule(c0, c0 + cl + cw / 2, cw), fill: col.cuff, stroke: col.limb, sw: ow});      // cuff, over the sleeve opening
  }
  if (part !== 'arm') o.push({d: circleD(a.hand[0], a.hand[1], hr), fill: col.limb});
  return o;
};
export const drawExtraArm = (ctx: CanvasRenderingContext2D, a: ExtraArmProps) => drawOps(ctx, extraArmOps(a));
export const ExtraArm: React.FC<ExtraArmProps & {w?: number; h?: number; id?: string}> = ({w = 1080, h = 1920, id, ...a}) => (
  <svg width={w} height={h} viewBox={`0 0 ${w} ${h}`} style={{position: 'absolute', left: 0, top: 0, overflow: 'visible'}}>
    <StickSVG ops={extraArmOps(a)} id={id} />
  </svg>
);

// back-compat with the placeholder signature (SET may have used <Stickman expr="..."/>)
export type Expr = 'smirk' | 'grin' | 'smug' | 'panic' | 'neutral';
