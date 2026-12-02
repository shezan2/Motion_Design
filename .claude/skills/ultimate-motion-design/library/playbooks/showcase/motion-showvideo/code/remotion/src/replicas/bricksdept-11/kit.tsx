import React from 'react';
import {Img, staticFile} from 'remotion';

// ---------------------------------------------------------------- Zeit / Kurven
export const clamp = (x: number, a = 0, b = 1) => Math.min(b, Math.max(a, x));
export const lerp = (a: number, b: number, t: number) => a + (b - a) * t;
export const p01 = (f: number, a: number, b: number) => clamp((f - a) / (b - a));
export const eOutCubic = (t: number) => 1 - Math.pow(1 - t, 3);
export const eOutQuint = (t: number) => 1 - Math.pow(1 - t, 5);
export const eOutExpo = (t: number) => (t >= 1 ? 1 : 1 - Math.pow(2, -10 * t));
export const eInCubic = (t: number) => t * t * t;
export const eInOutCubic = (t: number) => (t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2);
export const eInQuad = (t: number) => t * t;
export const eOutQuad = (t: number) => 1 - (1 - t) * (1 - t);

// Gedaempfte Feder 0→1, Zeit in Frames (30 fps). omega rad/s, zeta Daempfung.
export const spring = (f: number, start: number, omega = 14, zeta = 0.7) => {
  const t = (f - start) / 30;
  if (t <= 0) return 0;
  if (zeta >= 1) return 1 - (1 + omega * t) * Math.exp(-omega * t);
  const wd = omega * Math.sqrt(1 - zeta * zeta);
  return 1 - Math.exp(-zeta * omega * t) * (Math.cos(wd * t) + ((zeta * omega) / wd) * Math.sin(wd * t));
};

// Monotone kubische Interpolation (Fritsch-Carlson / PCHIP) durch Messpunkte [frame, wert].
// Gleiches Prinzip wie tab() der Animations-Bibliothek: Kurven aus Messwerten, nie linear verbunden.
export const tab = (f: number, pts: [number, number][]) => {
  const n = pts.length;
  if (f <= pts[0][0]) return pts[0][1];
  if (f >= pts[n - 1][0]) return pts[n - 1][1];
  const xs = pts.map((p) => p[0]), ys = pts.map((p) => p[1]);
  const d: number[] = [], m: number[] = new Array(n).fill(0);
  for (let i = 0; i < n - 1; i++) d.push((ys[i + 1] - ys[i]) / (xs[i + 1] - xs[i]));
  m[0] = d[0]; m[n - 1] = d[n - 2];
  for (let i = 1; i < n - 1; i++) m[i] = d[i - 1] * d[i] <= 0 ? 0 : (2 * d[i - 1] * d[i]) / (d[i - 1] + d[i]);
  let i = 0;
  while (f > xs[i + 1]) i++;
  const h = xs[i + 1] - xs[i], t = (f - xs[i]) / h, t2 = t * t, t3 = t2 * t;
  return (2 * t3 - 3 * t2 + 1) * ys[i] + (t3 - 2 * t2 + t) * h * m[i] + (-2 * t3 + 3 * t2) * ys[i + 1] + (t3 - t2) * h * m[i + 1];
};

// ---------------------------------------------------------------- Bewegungsunschaerfe
// Echte Unschaerfe durch Unterabtastung: n Kopien zu Zeiten f+δ, Kopie i mit Deckkraft 1/(i+1) ueber die vorigen
// → exakter Mittelwert. Jede Kopie muss deckend sein (Szene inkl. Hintergrund).
export const SubFrames: React.FC<{f: number; n: number; shutter: number; render: (t: number) => React.ReactNode}> = ({f, n, shutter, render}) => {
  if (n <= 1 || shutter <= 0) return <>{render(f)}</>;
  return (
    <>
      {Array.from({length: n}, (_, i) => {
        const t = f + shutter * (i / (n - 1) - 0.5);
        return (
          <div key={i} style={{position: 'absolute', inset: 0, opacity: 1 / (i + 1), overflow: 'hidden'}}>
            {render(t)}
          </div>
        );
      })}
    </>
  );
};

// ---------------------------------------------------------------- Bausteine
export const FONT = '-apple-system, "SF Pro Display", "SF Pro Text", system-ui, "Helvetica Neue", sans-serif';
export const asset = (n: string) => staticFile(`ref-seamless-11/${n}`);
export const A: React.FC<{n: string; style?: React.CSSProperties}> = ({n, style}) => <Img src={asset(n)} style={{position: 'absolute', ...style}} />;

export const abs = (x: number, y: number, w: number, h: number, extra: React.CSSProperties = {}): React.CSSProperties => ({
  position: 'absolute', left: x, top: y, width: w, height: h, ...extra,
});

// Liquid-Glass-Flaeche: heller Milchglas-Koerper, weisse Kante oben, dunklere Kante unten, weicher Schatten.
// Werte nach re/vani glass_backdrop (Backdrop-Blur, 50 % Mischung + Aufhellung) und re/suman bars (Kante 14 % Weiss).
export const glass = (o: {r: number; tint?: string; dark?: boolean; shadow?: number; blur?: number; sat?: number}): React.CSSProperties => ({
  borderRadius: o.r,
  background: o.dark
    ? 'linear-gradient(180deg, rgba(255,255,255,0.16), rgba(255,255,255,0.07))'
    : o.tint ?? 'linear-gradient(180deg, rgba(250,250,253,0.78) 0%, rgba(236,237,244,0.62) 100%)',
  boxShadow: [
    `0 ${18 * (o.shadow ?? 1)}px ${46 * (o.shadow ?? 1)}px rgba(40,40,80,${0.16 * (o.shadow ?? 1)})`,
    o.dark ? 'inset 0 0 0 1.5px rgba(255,255,255,0.22)' : 'inset 0 0 0 1.5px rgba(255,255,255,0.85)',
    o.dark ? 'inset 0 2px 1px rgba(255,255,255,0.18)' : 'inset 0 -3px 8px rgba(120,120,160,0.10)',
  ].join(', '),
  backdropFilter: `blur(${o.blur ?? 22}px) saturate(${o.sat ?? 1.5})`,
  WebkitBackdropFilter: `blur(${o.blur ?? 22}px) saturate(${o.sat ?? 1.5})`,
});

// Wort-Einblendung wie im Original (VO-Wort erscheint klein, unscharf, tiefer → setzt sich in ~5 f).
export const Word: React.FC<{f: number; on: number; children: React.ReactNode; dur?: number; style?: React.CSSProperties}> = ({f, on, children, dur = 6, style}) => {
  const k = clamp((f - on) / dur);
  if (f < on) return <span style={{opacity: 0, ...style}}>{children}</span>;
  const e = eOutCubic(k);
  return (
    <span style={{display: 'inline-block', opacity: lerp(0.25, 1, e), transform: `translateY(${lerp(0.12, 0, e)}em) scale(${lerp(0.78, 1, e)})`, transformOrigin: '0% 100%', filter: `blur(${lerp(5, 0, e)}px)`, ...style}}>
      {children}
    </span>
  );
};

// Satz aus [wort, onset]-Paaren
export const Words: React.FC<{f: number; w: [string, number][]; gap?: string; style?: React.CSSProperties; wordStyle?: (i: number) => React.CSSProperties}> = ({f, w, gap = '0.26em', style, wordStyle}) => (
  <span style={{whiteSpace: 'nowrap', ...style}}>
    {w.map(([t, on], i) => (
      <React.Fragment key={i}>
        <Word f={f} on={on} style={wordStyle?.(i)}>{t}</Word>
        {i < w.length - 1 ? <span style={{display: 'inline-block', width: gap}} /> : null}
      </React.Fragment>
    ))}
  </span>
);

// Zeichenweises Tippen (Suchfelder)
export const typed = (text: string, f: number, start: number, perChar: number) => text.slice(0, clamp(Math.floor((f - start) / perChar) + 1, 0, text.length));

// SF-Symbol-artige Glyphen als SVG (Strichstaerke wie SF Medium)
export const Sym: React.FC<{k: string; s: number; c?: string; sw?: number; style?: React.CSSProperties}> = ({k, s, c = '#1c1c1e', sw = 2, style}) => {
  const p: Record<string, React.ReactNode> = {
    search: <><circle cx="10.5" cy="10.5" r="6.5" /><path d="M15.5 15.5 L21 21" /></>,
    mic: <><rect x="9" y="3" width="6" height="11" rx="3" /><path d="M5.5 11.5a6.5 6.5 0 0 0 13 0M12 18v3" /></>,
    home: <path d="M3.5 11 12 4l8.5 7v9h-5.5v-6h-6v6H3.5z" />,
    grid: <><rect x="4" y="4" width="7" height="7" rx="1.5" /><rect x="13" y="4" width="7" height="7" rx="1.5" /><rect x="4" y="13" width="7" height="7" rx="1.5" /><rect x="13" y="13" width="7" height="7" rx="1.5" /></>,
    radio: <><circle cx="12" cy="12" r="1.6" fill={c} /><path d="M8.5 8.5a5 5 0 0 0 0 7M15.5 8.5a5 5 0 0 1 0 7M5.5 5.5a9.2 9.2 0 0 0 0 13M18.5 5.5a9.2 9.2 0 0 1 0 13" /></>,
    sidebar: <><rect x="3" y="5" width="18" height="14" rx="2.5" /><path d="M3 9h18" /></>,
    chevD: <path d="M6 9l6 6 6-6" />,
    chevR: <path d="M9 6l6 6-6 6" />,
    chevL: <path d="M15 6l-6 6 6 6" />,
    plus: <path d="M12 4v16M4 12h16" />,
    pause: <><rect x="6" y="4.5" width="4" height="15" rx="1" fill={c} stroke="none" /><rect x="14" y="4.5" width="4" height="15" rx="1" fill={c} stroke="none" /></>,
    wave: <path d="M3 10v4M6 7v10M9 9v6M12 5v14M15 8v8M18 10v4M21 11v2" />,
    clock: <><circle cx="12" cy="12" r="8.5" /><path d="M12 7v5l3 2" /></>,
    airdrop: <><circle cx="12" cy="12" r="2" /><path d="M8 16a5.5 5.5 0 1 1 8 0M5.5 18.5a9 9 0 1 1 13 0" /></>,
    app: <><rect x="4" y="5" width="16" height="14" rx="2.5" /><path d="M4 9h16" /></>,
    desktop: <><rect x="3" y="5" width="18" height="12" rx="1.5" /><path d="M9 20h6M12 17v3" /></>,
    download: <><circle cx="12" cy="12" r="8.5" /><path d="M12 7.5v8M8.5 12.5l3.5 3.5 3.5-3.5" /></>,
    doc: <><path d="M6 3h8l4 4v14H6z" /><path d="M14 3v4h4" /></>,
    folder: <path d="M3 6.5h6l2 2h10v10H3z" />,
    list: <path d="M8 6h13M8 12h13M8 18h13M3.5 6h.5M3.5 12h.5M3.5 18h.5" />,
    columns: <><rect x="3" y="5" width="18" height="14" rx="2" /><path d="M9 5v14M15 5v14" /></>,
    gallery: <><rect x="3" y="5" width="18" height="10" rx="2" /><path d="M5 19h3M10 19h4M16 19h3" /></>,
    gridS: <><rect x="4" y="4" width="7" height="7" rx="1" /><rect x="13" y="4" width="7" height="7" rx="1" /><rect x="4" y="13" width="7" height="7" rx="1" /><rect x="13" y="13" width="7" height="7" rx="1" /></>,
    rewind: <path d="M11.5 6v12L3 12zM21 6v12l-8.5-6z" fill={c} stroke="none" />,
    ff: <path d="M12.5 6v12L21 12zM3 6v12l8.5-6z" fill={c} stroke="none" />,
    airplay: <><circle cx="12" cy="11" r="2" /><path d="M8.5 15a5 5 0 1 1 7 0M6 17.5a8.5 8.5 0 1 1 12 0" /></>,
    flash: <><path d="M9 3h6v4l-2 3v11h-2V10L9 7z" /></>,
    camera: <><path d="M4 8h3.5l1.5-2.5h6L16.5 8H20v11H4z" /><circle cx="12" cy="13" r="3.3" /></>,
    flip: <><path d="M5 12a7 7 0 0 1 12-4.9M19 12a7 7 0 0 1-12 4.9" /><path d="M17 3.5v4h-4M7 20.5v-4h4" /></>,
    briefcase: <><rect x="3.5" y="8" width="17" height="11" rx="2" /><path d="M9 8V6h6v2M3.5 12.5h17" /></>,
    bus: <><rect x="5" y="3.5" width="14" height="14" rx="3" /><path d="M5 10h14M8 17.5V20M16 17.5V20" /><circle cx="8.5" cy="14" r=".8" /><circle cx="15.5" cy="14" r=".8" /></>,
    turn: <path d="M6 18v-5a4 4 0 0 1 4-4h8M14 5l4 4-4 4" />,
    dots: <><circle cx="5" cy="12" r="1.6" fill={c} /><circle cx="12" cy="12" r="1.6" fill={c} /><circle cx="19" cy="12" r="1.6" fill={c} /></>,
    arrow: <path d="M12 3 19 20l-7-4-7 4z" fill={c} stroke="none" />,
    phone: <path d="M6.6 3.5 9.5 3l1.5 4.2-2 1.6a12 12 0 0 0 6.2 6.2l1.6-2 4.2 1.5-.5 2.9c-.2 1-1 1.6-2 1.6A15.5 15.5 0 0 1 3 5.5c0-1 .6-1.8 1.6-2z" fill={c} stroke="none" />,
  };
  return (
    <svg width={s} height={s} viewBox="0 0 24 24" fill="none" stroke={c} strokeWidth={sw} strokeLinecap="round" strokeLinejoin="round" style={{display: 'block', ...style}}>
      {p[k]}
    </svg>
  );
};

// Weiche Verlaufs-Hintergruende aus Farbflecken (Positionen in px, Radius in px)
export type Blob = [number, number, number, string];
// soft background = clean plate per frame cut from the original (plate2.py: UI masked via a black/white-bg render of
// this rebuild, gaps filled multi-scale); private material, never into the skill library
export const hasPlate = (F: number) => !(globalThis as any).__NOPLATE && ((F >= 0 && F <= 318) || (F >= 581 && F <= 835));
export const blobBg = (base: string, blobs: Blob[]): React.CSSProperties => (globalThis as any).__BGFLAT ? {position: 'absolute', inset: 0, background: (globalThis as any).__BGFLAT}
  : hasPlate((globalThis as any).__BD11F ?? -1) ? {position: 'absolute', inset: 0, background: 'transparent'} : ({
  position: 'absolute', inset: 0,
  background: [...blobs.map(([x, y, r, c]) => `radial-gradient(${r}px ${r}px at ${x}px ${y}px, ${c}, transparent)`), base].join(', '),
});

// wallpaper pose per frame measured in the original (wtrack.py: affine ECC of the plate, full-res px, plate as 1920x1080)
import WT from './wtracks.json';
export const wallM = (scene: string, f: number): string | null => {
  const d = (WT as any)[scene] as Record<string, number[]> | undefined;
  if (!d) return null;
  const m = interp(d, f);
  return `matrix(${m[0]},${m[3]},${m[1]},${m[4]},${m[2]},${m[5]})`;
};

// UI element pose per frame measured in the original (eltrack.py on the residual original - wallpaper): element-local
// (0,0) = its top-left at base size, matrix in full-res px
export const elM = (key: string, el: string, f: number): string => {
  const m = interp((WT as any)[key][el], f);
  return `matrix(${m[0]},${m[2]},${m[1]},${m[3]},${m[4]},${m[5]})`;
};

// numeric versions (CSS order [a,b,c,d,e,f]: x' = a x + c y + e, y' = b x + d y + f)
export type Aff = [number, number, number, number, number, number];
// generic per-frame track lookup (linear between keys, extrapolates 1 frame past either end) — use for own track files
export const interp = (d: Record<string, number[]>, f: number) => {
  const ks = Object.keys(d).map(Number).sort((a, b) => a - b);
  // up to 1 frame past either end: extrapolate the last segment, so motion-blur sub-frames keep moving
  const n = ks.length;
  if (f > ks[n - 1] && f <= ks[n - 1] + 1 && n > 1) { const A = d[ks[n - 2]], B = d[ks[n - 1]], u = (f - ks[n - 1]) / (ks[n - 1] - ks[n - 2]); return B.map((v, j) => v + (v - A[j]) * u); }
  if (f < ks[0] && f >= ks[0] - 1 && n > 1) { const A = d[ks[0]], B = d[ks[1]], u = (ks[0] - f) / (ks[1] - ks[0]); return A.map((v, j) => v - (B[j] - v) * u); }
  const x = Math.min(Math.max(f, ks[0]), ks[ks.length - 1]);
  const j_ = ks.findIndex((k) => k > x), i0 = j_ < 0 ? ks.length - 1 : Math.max(0, j_ - 1), k0 = ks[i0], k1 = ks[Math.min(i0 + 1, ks.length - 1)];
  const u = k1 > k0 ? (x - k0) / (k1 - k0) : 0, A = d[k0], B = d[k1];
  return A.map((v, j) => v + (B[j] - v) * u);
};
export const wallA = (scene: string, f: number): Aff => { const m = interp((WT as any)[scene], f); return [m[0], m[3], m[1], m[4], m[2], m[5]]; };
export const elA = (key: string, el: string, f: number): Aff => { const m = interp((WT as any)[key][el], f); return [m[0], m[2], m[1], m[3], m[4], m[5]]; };
export const affMul = (P: Aff, Q: Aff): Aff => [ // P∘Q
  P[0] * Q[0] + P[2] * Q[1], P[1] * Q[0] + P[3] * Q[1],
  P[0] * Q[2] + P[2] * Q[3], P[1] * Q[2] + P[3] * Q[3],
  P[0] * Q[4] + P[2] * Q[5] + P[4], P[1] * Q[4] + P[3] * Q[5] + P[5]];
export const affInv = (M: Aff): Aff => {
  const det = M[0] * M[3] - M[1] * M[2], a = M[3] / det, b = -M[1] / det, c = -M[2] / det, d = M[0] / det;
  return [a, b, c, d, -(a * M[4] + c * M[5]), -(b * M[4] + d * M[5])];
};
export const affCss = (M: Aff) => `matrix(${M.join(',')})`;
