import React from 'react';
import {Img, staticFile} from 'remotion';
import assets from '../../../public/motionbyemile/assets.json';

// ---------- measured-curve helper: monotone cubic (PCHIP / Fritsch–Carlson) through {frame: value}
// Same idea as tab() in the Python 1:1 library: never piecewise-linear, velocity stays continuous.
const cache = new Map<string, {xs: number[]; ys: number[]; ms: number[]}>();
export const tab = (t: number, keys: Record<number, number>): number => {
  const id = JSON.stringify(keys);
  let c = cache.get(id);
  if (!c) {
    const xs = Object.keys(keys).map(Number).sort((a, b) => a - b);
    const ys = xs.map((x) => keys[x]);
    const n = xs.length;
    const d: number[] = [];
    for (let i = 0; i < n - 1; i++) d.push((ys[i + 1] - ys[i]) / (xs[i + 1] - xs[i]));
    const ms: number[] = new Array(n).fill(0);
    if (n > 1) {
      ms[0] = d[0];
      ms[n - 1] = d[n - 2];
      for (let i = 1; i < n - 1; i++) {
        if (d[i - 1] * d[i] <= 0) ms[i] = 0;
        else {
          const w1 = 2 * (xs[i + 1] - xs[i]) + (xs[i] - xs[i - 1]);
          const w2 = (xs[i + 1] - xs[i]) + 2 * (xs[i] - xs[i - 1]);
          ms[i] = (w1 + w2) / (w1 / d[i - 1] + w2 / d[i]);
        }
      }
    }
    c = {xs, ys, ms};
    cache.set(id, c);
  }
  const {xs, ys, ms} = c;
  if (xs.length === 1 || t <= xs[0]) return ys[0];
  if (t >= xs[xs.length - 1]) return ys[ys.length - 1];
  let i = 0;
  while (t > xs[i + 1]) i++;
  const h = xs[i + 1] - xs[i];
  const s = (t - xs[i]) / h;
  const h00 = 2 * s ** 3 - 3 * s ** 2 + 1, h10 = s ** 3 - 2 * s ** 2 + s, h01 = -2 * s ** 3 + 3 * s ** 2, h11 = s ** 3 - s ** 2;
  return h00 * ys[i] + h10 * h * ms[i] + h01 * ys[i + 1] + h11 * h * ms[i + 1];
};

export const clamp = (v: number, a = 0, b = 1) => Math.min(b, Math.max(a, v));
export const easeOut = (u: number, p = 3) => 1 - (1 - clamp(u)) ** p;

// ---------- motion blur as accumulation: K sub-frame renders averaged
export const Accum: React.FC<{t: number; shutter?: number; K?: number; render: (t: number) => React.ReactNode}> = ({
  t, shutter = 0.75, K = 8, render,
}) => {
  if (K <= 1 || shutter <= 0) return <>{render(t)}</>;
  // premultiplied sum of K layers at 1/K each inside an isolated group = true average over the shutter
  return (
    <div style={{position: 'absolute', inset: 0, isolation: 'isolate'}}>
      {Array.from({length: K}, (_, k) => (
        <div key={k} style={{position: 'absolute', inset: 0, opacity: 1 / K, mixBlendMode: 'plus-lighter'}}>
          {render(t - shutter * (k / (K - 1) - 0.5))}
        </div>
      ))}
    </div>
  );
};

type A = {x: number; y: number; w: number; h: number; glyphs?: {file: string; dx: number; w: number}[]};
export const AS = assets as unknown as Record<string, A>;
export const src = (f: string) => staticFile(`motionbyemile/${f}`);

// Asset placed by its CENTRE (cx, cy) — the centre it had in the source frame is its natural position.
export const Sprite: React.FC<{
  name: string; cx?: number; cy?: number; s?: number; rot?: number; o?: number; blur?: number; file?: string;
  w?: number; h?: number; style?: React.CSSProperties;
}> = ({name, cx, cy, s = 1, rot = 0, o = 1, blur = 0, file, w, h, style}) => {
  const a = AS[name];
  const W = w ?? a.w, H = h ?? a.h;
  const X = cx ?? a.x + a.w / 2, Y = cy ?? a.y + a.h / 2;
  if (o <= 0.001) return null;
  return (
    <Img
      src={src(file ?? `${name}.png`)}
      style={{
        position: 'absolute', left: X - W / 2, top: Y - H / 2, width: W, height: H, opacity: o,
        transform: `rotate(${rot}deg) scale(${s})`, filter: blur > 0.2 ? `blur(${blur}px)` : undefined, ...style,
      }}
    />
  );
};

// soft drop shadow used on strokes/objects in this reference (grey, down-right)
export const SHADOW = 'drop-shadow(6px 10px 7px rgba(0,0,0,0.22))';

// path helpers: sample a polyline from an SVG path string (via a hidden SVGPathElement is not available
// in SSR-safe code) -> we build paths from explicit point lists with Catmull-Rom and measure them ourselves.
export type P = [number, number];
export const catmull = (pts: P[], n = 16): P[] => {
  const out: P[] = [];
  for (let i = 0; i < pts.length - 1; i++) {
    const p0 = pts[Math.max(0, i - 1)], p1 = pts[i], p2 = pts[i + 1], p3 = pts[Math.min(pts.length - 1, i + 2)];
    for (let k = 0; k < n; k++) {
      const t = k / n, t2 = t * t, t3 = t2 * t;
      const f = (a: number, b: number, c: number, d: number) =>
        0.5 * (2 * b + (-a + c) * t + (2 * a - 5 * b + 4 * c - d) * t2 + (-a + 3 * b - 3 * c + d) * t3);
      out.push([f(p0[0], p1[0], p2[0], p3[0]), f(p0[1], p1[1], p2[1], p3[1])]);
    }
  }
  out.push(pts[pts.length - 1]);
  return out;
};
export const arcPts = (cx: number, cy: number, r: number, a0: number, a1: number, n = 48): P[] =>
  Array.from({length: n + 1}, (_, i) => {
    const a = a0 + (a1 - a0) * (i / n);
    return [cx + r * Math.cos(a), cy + r * Math.sin(a)] as P;
  });
export const cubicPts = (p0: P, c1: P, c2: P, p3: P, n = 40): P[] =>
  Array.from({length: n + 1}, (_, i) => {
    const t = i / n, u = 1 - t;
    return [
      u ** 3 * p0[0] + 3 * u * u * t * c1[0] + 3 * u * t * t * c2[0] + t ** 3 * p3[0],
      u ** 3 * p0[1] + 3 * u * u * t * c1[1] + 3 * u * t * t * c2[1] + t ** 3 * p3[1],
    ] as P;
  });
// trimmed polyline between arc-length fractions a..b
export const trim = (pts: P[], a: number, b: number): P[] => {
  const L: number[] = [0];
  for (let i = 1; i < pts.length; i++) L.push(L[i - 1] + Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]));
  const tot = L[L.length - 1];
  const at = (u: number): P => {
    const d = clamp(u) * tot;
    let i = 1;
    while (i < L.length - 1 && L[i] < d) i++;
    const s = (d - L[i - 1]) / Math.max(1e-6, L[i] - L[i - 1]);
    return [pts[i - 1][0] + (pts[i][0] - pts[i - 1][0]) * s, pts[i - 1][1] + (pts[i][1] - pts[i - 1][1]) * s];
  };
  if (b <= a) return [];
  const out: P[] = [at(a)];
  for (let i = 0; i < pts.length; i++) if (L[i] / tot > a && L[i] / tot < b) out.push(pts[i]);
  out.push(at(b));
  return out;
};
export const toD = (pts: P[]) => (pts.length ? 'M' + pts.map((p) => `${p[0].toFixed(1)},${p[1].toFixed(1)}`).join(' L') : '');

export const Stroke: React.FC<{pts: P[]; w: number; color: string; shadow?: boolean; o?: number; blur?: number}> = ({
  pts, w, color, shadow = true, o = 1, blur = 0,
}) =>
  pts.length < 2 ? null : (
    <svg width={1920} height={1080} style={{position: 'absolute', inset: 0, overflow: 'visible', opacity: o,
      filter: [shadow ? SHADOW : '', blur > 0.2 ? `blur(${blur}px)` : ''].join(' ').trim() || undefined}}>
      <path d={toD(pts)} stroke={color} strokeWidth={w} strokeLinecap="round" strokeLinejoin="round" fill="none" />
    </svg>
  );

// stroke whose start (the tail) tapers to a point over `taper` px (width ~ (d/taper)^0.75, measured on the original
// line: 20 px at 40 px from the tip, 60 at 200), round cap at the head; filled outline so the width can vary
export const TaperStroke: React.FC<{pts: P[]; w: number; color: string; taper: number; shadow?: boolean}> = ({pts, w, color, taper, shadow = true}) => {
  if (pts.length < 1) return null;
  if (pts.length < 2 || Math.hypot(pts[pts.length - 1][0] - pts[0][0], pts[pts.length - 1][1] - pts[0][1]) < 1) {
    const [cx, cy] = pts[0];   // zero-length stroke = round dot
    return <svg width={1920} height={1080} style={{position: 'absolute', inset: 0, overflow: 'visible', filter: shadow ? SHADOW : undefined}}><circle cx={cx} cy={cy} r={w / 2} fill={color} /></svg>;
  }
  const L = [0];
  for (let i = 1; i < pts.length; i++) L.push(L[i - 1] + Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]));
  const left: P[] = [], right: P[] = [];
  for (let i = 0; i < pts.length; i++) {
    const a = pts[Math.max(0, i - 1)], b = pts[Math.min(pts.length - 1, i + 1)];
    const dx = b[0] - a[0], dy = b[1] - a[1], n = Math.hypot(dx, dy) || 1;
    const hw = (w / 2) * (taper > 1 ? Math.pow(Math.min(1, L[i] / taper), 0.75) : 1);
    left.push([pts[i][0] - (dy / n) * hw, pts[i][1] + (dx / n) * hw]);
    right.push([pts[i][0] + (dy / n) * hw, pts[i][1] - (dx / n) * hw]);
  }
  const e = right[right.length - 1], r = w / 2;
  const s0 = taper > 1 ? '' : `A${r},${r} 0 0 1 ${left[0][0].toFixed(1)},${left[0][1].toFixed(1)}`;
  const d = toD(left) + ` A${r},${r} 0 0 0 ${e[0].toFixed(1)},${e[1].toFixed(1)} L` +
    right.slice().reverse().map((p) => `${p[0].toFixed(1)},${p[1].toFixed(1)}`).join(' L') + ' ' + s0 + ' Z';
  return (
    <svg width={1920} height={1080} style={{position: 'absolute', inset: 0, overflow: 'visible', filter: shadow ? SHADOW : undefined}}>
      <path d={d} fill={color} />
    </svg>
  );
};
