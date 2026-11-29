// world.ts — 3D layout helpers for our own stickman scenes (simple pinhole camera).
// Units: metres, y up. One camera, one light per scene. Light + shadows are ray-cast per pixel (low res) so every
// surface is lit from the SAME source and every cast shadow falls where that source says.
export type V = [number, number, number];
export const add = (a: V, b: V): V => [a[0] + b[0], a[1] + b[1], a[2] + b[2]];
export const sub = (a: V, b: V): V => [a[0] - b[0], a[1] - b[1], a[2] - b[2]];
export const mul = (a: V, k: number): V => [a[0] * k, a[1] * k, a[2] * k];
export const dot = (a: V, b: V) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
export const cross = (a: V, b: V): V => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
export const len = (a: V) => Math.hypot(a[0], a[1], a[2]);
export const norm = (a: V): V => mul(a, 1 / (len(a) || 1));
export const lerp = (a: number, b: number, t: number) => a + (b - a) * t;
export const lerpV = (a: V, b: V, t: number): V => [lerp(a[0], b[0], t), lerp(a[1], b[1], t), lerp(a[2], b[2], t)];
export const clamp01 = (x: number) => Math.min(1, Math.max(0, x));
export const smooth = (e0: number, e1: number, x: number) => {
  const t = clamp01((x - e0) / (e1 - e0));
  return t * t * (3 - 2 * t);
};

export class Cam {
  p: V; r: V; u: V; f: V; F: number; W: number; H: number;
  constructor(pos: V, target: V, fovDeg: number, W = 1080, H = 1920) {
    this.p = pos; this.W = W; this.H = H;
    this.f = norm(sub(target, pos));
    this.r = norm(cross(this.f, [0, 1, 0]));
    this.u = cross(this.r, this.f);
    this.F = H / 2 / Math.tan((fovDeg * Math.PI) / 360);
  }
  cs(P: V): V {
    const d = sub(P, this.p);
    return [dot(d, this.r), dot(d, this.u), dot(d, this.f)];
  }
  // screen x, y and depth (camera z)
  proj(P: V): [number, number, number] {
    const c = this.cs(P);
    const z = Math.max(c[2], 1e-4);
    return [this.W / 2 + (this.F * c[0]) / z, this.H / 2 - (this.F * c[1]) / z, c[2]];
  }
  ray(px: number, py: number): V {
    return norm(add(add(mul(this.r, (px - this.W / 2) / this.F), mul(this.u, -(py - this.H / 2) / this.F)), this.f));
  }
  // polygon clipped to the near plane, projected
  poly(pts: V[], near = 0.05): [number, number][] {
    const cs = pts.map((p) => this.cs(p));
    const out: V[] = [];
    for (let i = 0; i < cs.length; i++) {
      const a = cs[i], b = cs[(i + 1) % cs.length];
      const ia = a[2] >= near, ib = b[2] >= near;
      if (ia) out.push(a);
      if (ia !== ib) {
        const t = (near - a[2]) / (b[2] - a[2]);
        out.push(lerpV(a, b, t));
      }
    }
    return out.map((c) => [this.W / 2 + (this.F * c[0]) / c[2], this.H / 2 - (this.F * c[1]) / c[2]]);
  }
}

// ------------------------------------------------------------------ ray-cast scene
export type Box = {id: string; min: V; max: V; vis?: boolean; occ?: boolean};
export type Sphere = {id: string; c: V; r: number};
// flat card (the 2D stickman + hammer): world = o + right*x*k + up*(-y)*k for card-local (x,y); mask sampled for shadows
export type Card = {o: V; right: V; up: V; k: number; mask: Uint8ClampedArray; mw: number; mh: number; ox: number; oy: number};

const boxHit = (o: V, d: V, b: Box): {t: number; n: V} | null => {
  let t0 = -Infinity, t1 = Infinity, axis = 0, sgn = 1;
  for (let i = 0; i < 3; i++) {
    if (Math.abs(d[i]) < 1e-9) {
      if (o[i] < b.min[i] || o[i] > b.max[i]) return null;
      continue;
    }
    let ta = (b.min[i] - o[i]) / d[i], tb = (b.max[i] - o[i]) / d[i];
    let s = -1;
    if (ta > tb) { const x = ta; ta = tb; tb = x; s = 1; }
    if (ta > t0) { t0 = ta; axis = i; sgn = s; }
    if (tb < t1) t1 = tb;
    if (t0 > t1) return null;
  }
  if (t1 < 1e-5) return null;
  const n: V = [0, 0, 0];
  n[axis] = sgn;
  return {t: t0 > 1e-5 ? t0 : t1, n};
};
const sphHit = (o: V, d: V, s: Sphere) => {
  const oc = sub(o, s.c), b = dot(oc, d), c = dot(oc, oc) - s.r * s.r, h = b * b - c;
  if (h < 0) return -1;
  const t = -b - Math.sqrt(h);
  return t;
};
const cardHit = (o: V, d: V, c: Card, tmax: number) => {
  const n = cross(c.right, c.up), den = dot(n, d);
  if (Math.abs(den) < 1e-6) return false;
  const t = dot(sub(c.o, o), n) / den;
  if (t < 1e-4 || t > tmax) return false;
  const q = sub(add(o, mul(d, t)), c.o);
  const x = dot(q, c.right) / c.k + c.ox, y = -dot(q, c.up) / c.k + c.oy;
  const ix = Math.floor(x), iy = Math.floor(y);
  if (ix < 0 || iy < 0 || ix >= c.mw || iy >= c.mh) return false;
  return c.mask[(iy * c.mw + ix) * 4 + 3] > 110;
};

export type LightRig = {
  pos: V; power: number; // intensity at 1 m
  warm: [number, number, number]; amb: [number, number, number];
  bands: [number, number][]; // [threshold, level] toon steps, ascending
  soft: number; // band edge softness (in light units)
};

// low-res light buffer: RGB multiply colour per pixel (ambient night colour .. warm bulb colour)
export const lightBuffer = (
  cam: Cam, lw: number, lh: number, boxes: Box[], spheres: Sphere[], cards: Card[], L: LightRig,
  ao?: (P: V, n: V, id: string) => number,
): ImageData => {
  const img = new ImageData(lw, lh);
  const sx = cam.W / lw, sy = cam.H / lh;
  const vis = boxes.filter((b) => b.vis !== false), occ = boxes.filter((b) => b.occ !== false);
  for (let j = 0; j < lh; j++) {
    for (let i = 0; i < lw; i++) {
      const d = cam.ray((i + 0.5) * sx, (j + 0.5) * sy);
      let best = Infinity, n: V = [0, 1, 0], hid = '';
      for (const b of vis) {
        const h = boxHit(cam.p, d, b);
        if (h && h.t < best) { best = h.t; n = h.n; hid = b.id; }
      }
      for (const s of spheres) {
        const t = sphHit(cam.p, d, s);
        if (t > 0 && t < best) { best = t; n = norm(sub(add(cam.p, mul(d, t)), s.c)); hid = s.id; }
      }
      const k = (j * lw + i) * 4;
      if (!isFinite(best)) { img.data[k] = L.amb[0]; img.data[k + 1] = L.amb[1]; img.data[k + 2] = L.amb[2]; img.data[k + 3] = 255; continue; }
      const P = add(cam.p, mul(d, best));
      const toL = sub(L.pos, P), dl = len(toL), l = mul(toL, 1 / dl);
      const lam = Math.max(0, dot(n, l));
      let I = (L.power * lam) / (dl * dl);
      if (I > 0.02) {
        const o = add(P, mul(n, 2e-3));
        let sh = false;
        for (const b of occ) {
          if (b.id === hid) continue;
          const h = boxHit(o, l, b);
          if (h && h.t < dl) { sh = true; break; }
        }
        if (!sh) for (const s of spheres) {
          if (s.id === hid) continue;
          const t = sphHit(o, l, s);
          if (t > 0 && t < dl) { sh = true; break; }
        }
        if (!sh) for (const c of cards) if (cardHit(o, l, c, dl)) { sh = true; break; }
        if (sh) I = 0;
      }
      // toon steps with soft edges + a little of the continuous falloff so big walls don't look flat
      let q = 0;
      for (const [th, lev] of L.bands) q = Math.max(q, lev * smooth(th - L.soft, th + L.soft, I));
      q = 0.82 * q + 0.18 * clamp01(I);
      const a = ao ? ao(P, n, hid) : 1;
      for (let c = 0; c < 3; c++) img.data[k + c] = (L.amb[c] + (L.warm[c] - L.amb[c]) * q) * a;
      img.data[k + 3] = 255;
    }
  }
  return img;
};

// is P in the shadow of any occluding box/sphere as seen from the light at Lpos? (for things drawn after the light buffer)
export const occluded = (P: V, Lpos: V, boxes: Box[], spheres: Sphere[] = [], skip = ''): boolean => {
  const toL = sub(Lpos, P), dl = len(toL), l = mul(toL, 1 / dl), o = add(P, mul(l, 2e-3));
  for (const b of boxes) {
    if (b.occ === false || b.id === skip) continue;
    const h = boxHit(o, l, b);
    if (h && h.t < dl) return true;
  }
  for (const s of spheres) {
    if (s.id === skip) continue;
    const t = sphHit(o, l, s);
    if (t > 0 && t < dl) return true;
  }
  return false;
};
