// kit.ts — shared 2D-on-3D drawing helpers for the golfball scenes (projected polygons, boxes, flat items on planes).
import {Cam, type V, add, sub, mul, dot} from './world';
export const INK = '#38262b';
export type C2 = CanvasRenderingContext2D;
export const path = (ctx: C2, pts: [number, number][], close = true) => {
  ctx.beginPath();
  pts.forEach(([x, y], i) => (i ? ctx.lineTo(x, y) : ctx.moveTo(x, y)));
  if (close) ctx.closePath();
};
export const quad = (cam: Cam, ctx: C2, pts: V[], fill: string | CanvasGradient | null, stroke: string | null = INK, lw = 3) => {
  const p = cam.poly(pts);
  if (p.length < 3) return;
  path(ctx, p);
  if (fill) { ctx.fillStyle = fill; ctx.fill(); }
  if (stroke) { ctx.strokeStyle = stroke; ctx.lineWidth = lw; ctx.lineJoin = 'round'; ctx.stroke(); }
};
export const line3 = (cam: Cam, ctx: C2, pts: V[], col: string, lw: number, close = false) => {
  const cs = pts.map((p) => cam.proj(p));
  ctx.beginPath();
  cs.forEach(([x, y], i) => (i ? ctx.lineTo(x, y) : ctx.moveTo(x, y)));
  if (close) ctx.closePath();
  ctx.strokeStyle = col; ctx.lineWidth = lw; ctx.lineCap = 'round'; ctx.lineJoin = 'round'; ctx.stroke();
};
export const boxFaces = (cam: Cam, ctx: C2, b: {min: V; max: V}, cols: {top: string; front: string; side: string; back?: string}, lw = 3) => {
  const [x0, y0, z0] = b.min, [x1, y1, z1] = b.max;
  const faces: [V[], V, string][] = [
    [[[x0, y1, z0], [x1, y1, z0], [x1, y1, z1], [x0, y1, z1]], [0, 1, 0], cols.top],
    [[[x0, y0, z1], [x1, y0, z1], [x1, y1, z1], [x0, y1, z1]], [0, 0, 1], cols.front],
    [[[x1, y0, z0], [x1, y0, z1], [x1, y1, z1], [x1, y1, z0]], [1, 0, 0], cols.side],
    [[[x0, y0, z0], [x0, y0, z1], [x0, y1, z1], [x0, y1, z0]], [-1, 0, 0], cols.side],
    [[[x0, y0, z0], [x1, y0, z0], [x1, y1, z0], [x0, y1, z0]], [0, 0, -1], cols.back ?? cols.front],
  ];
  for (const [pts, n, c] of faces) {
    const cen = mul(pts.reduce((a, p) => add(a, p), [0, 0, 0] as V), 0.25);
    if (dot(n, sub(cam.p, cen)) > 0) quad(cam, ctx, pts, c, INK, lw);
  }
};
// affine frame for flat items on a plane: local (u,v) px -> world o + ex*u*s + ey*v*s  (s = metres per local px)
export const onPlane = (cam: Cam, ctx: C2, o: V, ex: V, ey: V, s: number, draw: (c: C2) => void) => {
  const p0 = cam.proj(o), px = cam.proj(add(o, mul(ex, s * 100))), py = cam.proj(add(o, mul(ey, s * 100)));
  ctx.save();
  ctx.setTransform((px[0] - p0[0]) / 100, (px[1] - p0[1]) / 100, (py[0] - p0[0]) / 100, (py[1] - p0[1]) / 100, p0[0], p0[1]);
  draw(ctx);
  ctx.restore();
};
// hash noise for wood
export const hash = (n: number) => {
  const s = Math.sin(n * 127.1 + 311.7) * 43758.5453;
  return s - Math.floor(s);
};
export const shade = (hex: string, k: number) => {
  const n = parseInt(hex.slice(1), 16), r = (n >> 16) & 255, g = (n >> 8) & 255, b = n & 255;
  const c = (v: number) => Math.max(0, Math.min(255, Math.round(v * k)));
  return `rgb(${c(r)},${c(g)},${c(b)})`;
};

