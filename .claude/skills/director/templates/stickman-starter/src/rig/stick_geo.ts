// stick_geo.ts — builder CHAR — pure geometry for the stickman rig (no React).
// Everything is in LOCAL units: anchor (0,0) = centre of the head circle, head radius (outer edge of outline) = 100, +y down.
// The rig is a list of draw ops (SVG path strings) so the SAME geometry feeds the SVG renderer and a canvas (Path2D).
export type P = [number, number];
// linear gradient in local units (userSpaceOnUse)
export type Grad = {x1: number; y1: number; x2: number; y2: number; stops: [number, string][]};
export type Op = {
  d: string;
  fill?: string | Grad;
  stroke?: string;
  sw?: number;
  cap?: 'round' | 'butt';
  op?: number;
  clip2?: string; // second clip path (intersection with clip), e.g. HEAD for the blurred face shade
  clip?: string; // path (local units) the op is clipped to
  blur?: number; // gaussian blur radius in local units
  m?: [number, number, number, number, number, number]; // affine (a b c d e f, SVG order) applied to d, clip and gradient
};

const f2 = (v: number) => (Math.round(v * 100) / 100).toString();
export const pts2d = (pts: P[], closed = true) =>
  pts.map((p, i) => `${i ? 'L' : 'M'}${f2(p[0])} ${f2(p[1])}`).join('') + (closed ? 'Z' : '');
export const circleD = (cx: number, cy: number, r: number) =>
  `M${f2(cx - r)} ${f2(cy)}a${f2(r)} ${f2(r)} 0 1 0 ${f2(2 * r)} 0a${f2(r)} ${f2(r)} 0 1 0 ${f2(-2 * r)} 0Z`;
export const ellipsePts = (cx: number, cy: number, rx: number, ry: number, angDeg = 0, n = 72): P[] => {
  const a = (angDeg * Math.PI) / 180, c = Math.cos(a), s = Math.sin(a);
  const out: P[] = [];
  for (let i = 0; i < n; i++) {
    const t = (i / n) * Math.PI * 2, x = Math.cos(t) * rx, y = Math.sin(t) * ry;
    out.push([cx + x * c - y * s, cy + x * s + y * c]);
  }
  return out;
};
export const ellipseD = (cx: number, cy: number, rx: number, ry: number, ang = 0) => pts2d(ellipsePts(cx, cy, rx, ry, ang));
export const ringD = (cx: number, cy: number, r: number, th: number, sy = 1) =>
  pts2d(ellipsePts(cx, cy, r, r * sy)) + pts2d(ellipsePts(cx, cy, r - th, Math.max(0.01, (r - th) * sy)).reverse()); // same model as the fitter (thickness scales with sy)

// quadratic bezier helpers
export const q = (p0: P, c: P, p2: P, t: number): P => {
  const u = 1 - t;
  return [u * u * p0[0] + 2 * u * t * c[0] + t * t * p2[0], u * u * p0[1] + 2 * u * t * c[1] + t * t * p2[1]];
};
const qd = (p0: P, c: P, p2: P, t: number): P => [
  2 * (1 - t) * (c[0] - p0[0]) + 2 * t * (p2[0] - c[0]),
  2 * (1 - t) * (c[1] - p0[1]) + 2 * t * (p2[1] - c[1]),
];
export const qPts = (p0: P, c: P, p2: P, n = 24): P[] => Array.from({length: n + 1}, (_, i) => q(p0, c, p2, i / n));

// a straight-ish stroke defined by centre, length, angle (deg, + = right end lower), arch (+ bulges UP)
export const strokeCurve = (x: number, y: number, len: number, ang: number, arch: number) => {
  const a = (ang * Math.PI) / 180, dx = (Math.cos(a) * len) / 2, dy = (Math.sin(a) * len) / 2;
  const p0: P = [x - dx, y - dy], p2: P = [x + dx, y + dy];
  // normal pointing "up" (screen) for an un-rotated stroke
  const nx = Math.sin(a), ny = -Math.cos(a);
  const c: P = [x + nx * arch * 2, y + ny * arch * 2]; // quad midpoint = mid + arch
  return {p0, c, p2};
};
// band with flat (cut) ends; thickness can taper: th0 at ends, th1 in the middle
export const bandD = (p0: P, c: P, p2: P, th1: number, th0 = th1, n = 24) => {
  const top: P[] = [], bot: P[] = [];
  for (let i = 0; i <= n; i++) {
    const t = i / n, p = q(p0, c, p2, t), d = qd(p0, c, p2, t);
    const L = Math.hypot(d[0], d[1]) || 1, nx = -d[1] / L, ny = d[0] / L;
    const th = (th0 + (th1 - th0) * Math.sin(Math.PI * t)) / 2;
    top.push([p[0] - nx * th, p[1] - ny * th]);
    bot.push([p[0] + nx * th, p[1] + ny * th]);
  }
  return pts2d([...top, ...bot.reverse()]);
};
export const qPathD = (p0: P, c: P, p2: P) => `M${f2(p0[0])} ${f2(p0[1])}Q${f2(c[0])} ${f2(c[1])} ${f2(p2[0])} ${f2(p2[1])}`;
// smooth open polyline through points (Catmull-Rom → cubic)
export const smoothD = (pts: P[]) => {
  if (pts.length < 2) return '';
  let d = `M${f2(pts[0][0])} ${f2(pts[0][1])}`;
  for (let i = 0; i < pts.length - 1; i++) {
    const p0 = pts[Math.max(0, i - 1)], p1 = pts[i], p2 = pts[i + 1], p3 = pts[Math.min(pts.length - 1, i + 2)];
    const c1: P = [p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6];
    const c2: P = [p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6];
    d += `C${f2(c1[0])} ${f2(c1[1])} ${f2(c2[0])} ${f2(c2[1])} ${f2(p2[0])} ${f2(p2[1])}`;
  }
  return d;
};
export const arcPts = (cx: number, cy: number, r: number, a0: number, a1: number, n = 40): P[] =>
  Array.from({length: n + 1}, (_, i) => {
    const a = ((a0 + ((a1 - a0) * i) / n) * Math.PI) / 180;
    return [cx + Math.cos(a) * r, cy + Math.sin(a) * r] as P;
  });
// tapered arc band (for the rim light): thickness th in the middle, 0 at the ends
export const arcBandD = (cx: number, cy: number, r: number, a0: number, a1: number, th: number, taper = 0.6, n = 48) => {
  const o: P[] = [], i2: P[] = [];
  for (let i = 0; i <= n; i++) {
    const t = i / n, a = ((a0 + (a1 - a0) * t) * Math.PI) / 180, w = (th / 2) * Math.pow(Math.sin(Math.PI * t), taper);
    o.push([cx + Math.cos(a) * (r + w), cy + Math.sin(a) * (r + w)]);
    i2.push([cx + Math.cos(a) * (r - w), cy + Math.sin(a) * (r - w)]);
  }
  return pts2d([...o, ...i2.reverse()]);
};
