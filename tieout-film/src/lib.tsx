import React, { createContext, useContext, useMemo } from "react";
import { AbsoluteFill, Easing, continueRender, delayRender, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import film from "./film.json";

export const C = {
  paper: "#FFFFFF", wash: "#EDF2F8", ink: "#111827", ink2: "#374151", mute: "#5B6472", hair: "#D9DFE7",
  cobalt: "#0F52BA", deep: "#0A3A8A", night: "#0B1424", teal: "#0D9488", tealText: "#0F766E", tealWash: "#DDF3F0",
  red: "#B91C1C", redWash: "#FBE4E4", ice: "#D6E4F2", iceInk: "#5E7FA3", mark: "#FFD84D",
};
export const SANS = "'GSF', sans-serif";
export const MONO = "'GSC', monospace";

if (typeof document !== "undefined") {
  const h = delayRender("fonts");
  Promise.all([
    new FontFace("GSF", `url(${staticFile("fonts/flex.woff2")})`, { weight: "100 1000" }).load(),
    new FontFace("GSC", `url(${staticFile("fonts/code.woff2")})`, { weight: "300 800" }).load(),
  ]).then((fs) => { fs.forEach((f) => document.fonts.add(f)); continueRender(h); });
}

// ---- time and easing. The film is cut in blocks (film.json). Each block keeps its own clock in
// seconds, and "at" places that clock on the film, so a block can move without retiming what is in it.
const B = film.blocks;
const Clock = createContext(0);
export const Block: React.FC<{ id: keyof typeof B; children: React.ReactNode }> = ({ id, children }) => <Clock.Provider value={B[id].at}>{children}</Clock.Provider>;
export const useT = () => useCurrentFrame() / useVideoConfig().fps - useContext(Clock);
export const S = { ...B.open.scenes, ...B.hook.scenes, ...B.body.scenes, ...B.close.scenes };
export const V = { ...B.open.vo, ...B.hook.vo, ...B.body.vo, ...B.close.vo };
type E = (t: number) => number;
export const land = Easing.bezier(0.16, 1, 0.3, 1); // arrivals: fast start, long settle
export const leave = Easing.bezier(0.7, 0, 0.84, 0); // exits
export const travel = Easing.bezier(0.76, 0, 0.18, 1); // camera and objects going from A to B
export const soft = Easing.bezier(0.4, 0, 0.2, 1);
export const lin: E = (x) => x;
export const pop: E = Easing.bezier(0.3, 1.5, 0.5, 1);
/** 0..1 progress from t0 over d seconds */
export const p = (t: number, t0: number, d: number, e: E = land) => e(Math.min(1, Math.max(0, (t - t0) / d)));
export const mix = (a: number, b: number, k: number) => a + (b - a) * k;
/** keyframes: [time, value, easing into this key] */
export const keys = (t: number, ks: [number, number, E?][]) => {
  if (t <= ks[0][0]) return ks[0][1];
  for (let i = 1; i < ks.length; i++)
    if (t < ks[i][0]) return mix(ks[i - 1][1], ks[i][1], p(t, ks[i - 1][0], ks[i][0] - ks[i - 1][0], ks[i][2] ?? travel));
  return ks[ks.length - 1][1];
};
export const hash = (n: number) => { const x = Math.sin(n * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };
const hex = (h: string) => h.startsWith("rgb") ? h.match(/\d+/g)!.map(Number) : [1, 3, 5].map((i) => parseInt(h.slice(i, i + 2), 16));
export const blend = (a: string, b: string, k: number) => {
  const A = hex(a), B = hex(b); return `rgb(${A.map((v, i) => Math.round(mix(v, B[i], k))).join(",")})`;
};

// ---- camera: world point (x,y) is centred in frame at scale s, with tilt
export type Cam = { t: number; x: number; y: number; s: number; rx?: number; ry?: number; rz?: number; e?: E };
const at = (t: number, c: Cam[]) => {
  const f = (g: (k: Cam) => number) => keys(t, c.map((k) => [k.t, g(k), k.e] as [number, number, E?]));
  return { x: f((k) => k.x), y: f((k) => k.y), ls: f((k) => Math.log(k.s)), rx: f((k) => k.rx ?? 0), ry: f((k) => k.ry ?? 0), rz: f((k) => k.rz ?? 0) };
};
export const Camera: React.FC<{ path: Cam[]; id: string; children: React.ReactNode }> = ({ path, id, children }) => {
  const t = useT();
  const a = at(t, path), b = at(t - 1 / 60, path), s = Math.exp(a.ls);
  // directional blur proportional to how far the frame travelled, so whips read as one move
  const bx = Math.min(26, Math.abs(a.x - b.x) * s * 0.28), by = Math.min(26, Math.abs(a.y - b.y) * s * 0.28);
  const on = bx > 2.5 || by > 2.5;
  return (
    <AbsoluteFill style={{ perspective: 2600, filter: on ? `url(#mb-${id})` : undefined }}>
      <svg width="0" height="0" style={{ position: "absolute" }}>
        <filter id={`mb-${id}`} x="-5%" y="-5%" width="110%" height="110%"><feGaussianBlur stdDeviation={`${bx.toFixed(2)} ${by.toFixed(2)}`} /></filter>
      </svg>
      <div style={{ position: "absolute", left: 960, top: 540, width: 0, height: 0,
        transform: `rotateX(${a.rx}deg) rotateY(${a.ry}deg) rotateZ(${a.rz}deg) scale(${s}) translate(${-a.x}px, ${-a.y}px)` }}>
        {children}
      </div>
    </AbsoluteFill>
  );
};

/** Scene change "through the cell": the incoming scene opens out of a rectangle. */
export const CellWipe: React.FC<{ t0: number; d?: number; from: [number, number, number, number]; bg: string; end?: number; children: React.ReactNode }> = ({ t0, d = 0.7, from, bg, end, children }) => {
  const t = useT();
  if (t < t0 || (end !== undefined && t >= end)) return null;
  const k = p(t, t0, d, travel), [x, y, w, h] = from;
  const i = [y, 1920 - x - w, 1080 - y - h, x].map((v) => `${mix(v, 0, k).toFixed(2)}px`).join(" ");
  return <AbsoluteFill style={{ clipPath: k < 1 ? `inset(${i})` : undefined, background: bg, isolation: "isolate" }}>{children}</AbsoluteFill>;
};

/** Headline whose words rise out of their own line, each at a given time. Wrap is explicit: "/" starts a new line. */
export const Words: React.FC<{ text: string; at: number | number[]; out?: number; x?: number; y?: number; size: number; color?: string; weight?: number; stagger?: number; align?: "left" | "center"; hot?: Record<number, string>; lead?: number }> =
({ text, at: a, out, x, y, size, color = C.ink, weight = 620, stagger = 0.07, align = "left", hot = {}, lead = 1.06 }) => {
  const t = useT();
  const lines = useMemo(() => { let n = 0; return text.split("/").map((l) => l.trim().split(" ").map((w) => ({ w, i: n++ }))); }, [text]);
  const first = Array.isArray(a) ? a[0] : a;
  if (t < first - 0.05 || (out !== undefined && t > out + 0.4)) return null;
  const o = out === undefined ? 0 : p(t, out, 0.28, leave);
  return (
    <div style={{ position: x === undefined ? "relative" : "absolute", left: align === "center" ? 0 : x, width: align === "center" ? 1920 : undefined, top: y, fontFamily: SANS, fontSize: size, fontWeight: weight, color, letterSpacing: "-0.032em", lineHeight: lead, textAlign: align, whiteSpace: "nowrap", opacity: 1 - o, transform: `translateY(${-o * size * 0.35}px)` }}>
      {lines.map((l, li) => (
        <div key={li} style={{ overflow: "hidden", padding: "0.1em 0.06em 0.2em", margin: "-0.1em -0.06em -0.2em" }}>
          {l.map(({ w, i }, wi) => {
            const k = p(t, Array.isArray(a) ? (a[i] ?? a[a.length - 1]) : a + i * stagger, 0.62);
            return <span key={wi} style={{ display: "inline-block", transform: `translateY(${(1 - k) * 118}%)`, color: hot[i], marginRight: wi < l.length - 1 ? "0.235em" : 0 }}>{w}</span>;
          })}
        </div>
      ))}
    </div>
  );
};

/** Odometer: digits roll from one figure to the next. Same character count on both sides. */
export const Roll: React.FC<{ from: string; to: string; t0: number; d?: number }> = ({ from, to, t0, d = 0.7 }) => {
  const t = useT();
  const L = Math.max(from.length, to.length), a = from.padStart(L), b = to.padStart(L);
  return (
    <span style={{ display: "inline-flex" }}>
      {[...a].map((ch, i) => {
        const k = ch === b[i] ? 0 : p(t, t0 + (L - i) * 0.03, d);
        return (
          <span key={i} style={{ display: "inline-block", overflow: "hidden", height: "1.2em", lineHeight: "1.2em", whiteSpace: "pre" }}>
            <span style={{ display: "block", transform: `translateY(${-k * 1.2}em)` }}><span style={{ display: "block" }}>{ch}</span><span style={{ display: "block" }}>{b[i]}</span></span>
          </span>
        );
      })}
    </span>
  );
};

export const Cursor: React.FC<{ path: [number, number, number][]; click?: number; size?: number }> = ({ path, click, size = 46 }) => {
  const t = useT();
  const x = keys(t, path.map(([a, b]) => [a, b, travel])), y = keys(t, path.map(([a, , b]) => [a, b, travel]));
  const d = click === undefined ? 0 : Math.max(0, 1 - Math.abs(t - click) / 0.11);
  return (
    <svg width={size} height={size} viewBox="0 0 24 24" style={{ position: "absolute", left: x, top: y, transform: `scale(${1 - d * 0.18})`, transformOrigin: "4px 3px", filter: "drop-shadow(0 4px 6px rgba(10,20,40,.3))", zIndex: 50 }}>
      <path d="M4 2.5v17l4.6-4.3 2.9 6.6 3-1.3-2.9-6.5h6.3z" fill={C.ink} stroke="#fff" strokeWidth="1.5" strokeLinejoin="round" />
    </svg>
  );
};

// Advance widths (em) of the letters in film.name at weight 700. Unknown letters fall back to 0.58.
const ADV: Record<string, number> = { T: 0.585, i: 0.285, e: 0.5885, o: 0.621, u: 0.6225, t: 0.415 };
/** Wordmark: six ledger cells resolve to letters, then the accountant's double rule closes it. */
export const Wordmark: React.FC<{ t0: number; size: number; color?: string; rule?: string; quick?: boolean }> = ({ t0, size, color = C.ink, rule = C.cobalt, quick }) => {
  const t = useT(), step = quick ? 0.045 : 0.085;
  const r1 = p(t, t0 + (quick ? 0.45 : 0.85), 0.55, travel), r2 = p(t, t0 + (quick ? 0.55 : 0.97), 0.55, travel);
  const box = 1 - p(t, t0 + (quick ? 0.4 : 0.8), 0.5, soft);
  return (
    <div style={{ display: "inline-block", fontFamily: SANS, fontWeight: 700, fontSize: size, lineHeight: 1, color }}>
      <div style={{ display: "flex" }}>
        {[...film.name].map((ch, i) => {
          const s = t0 + i * step, done = t >= s + (quick ? 0.16 : 0.34);
          const k = p(t, s + (quick ? 0.16 : 0.34), 0.35);
          return (
            <span key={i} style={{ position: "relative", display: "inline-block", width: size * mix((ADV[ch] ?? 0.58) - 0.022, 0.6, box), textAlign: "center", padding: `${size * 0.1}px 0 ${size * 0.16}px`, opacity: t < s ? 0 : 1 }}>
              <span style={{ position: "absolute", inset: 0, border: `${Math.max(1.5, size * 0.008)}px solid ${rule}`, marginLeft: i ? -Math.max(1.5, size * 0.008) : 0, opacity: box }} />
              <span style={{ opacity: done ? 1 : 0, display: "inline-block", transform: `translateY(${(1 - k) * 0.12}em)` }}>{ch}</span>
              {!done && <span style={{ position: "absolute", inset: 0, display: "flex", alignItems: "center", justifyContent: "center", fontFamily: MONO, fontWeight: 500, fontSize: size * 0.62, color: rule }}>{Math.floor(hash(i * 17 + Math.floor(t * 22)) * 10)}</span>}
            </span>
          );
        })}
      </div>
      <div style={{ height: size * 0.035, background: rule, transform: `scaleX(${r1})`, transformOrigin: "0 0" }} />
      <div style={{ height: size * 0.035, background: rule, marginTop: size * 0.04, transform: `scaleX(${r2})`, transformOrigin: "0 0" }} />
    </div>
  );
};

export const Example: React.FC<{ light?: boolean; plate?: boolean }> = ({ light, plate }) => (
  <div style={{ position: "absolute", right: plate ? 0 : 64, bottom: plate ? 0 : 38, zIndex: 20, padding: plate ? "12px 64px 38px 22px" : 0, background: plate ? C.wash : undefined, fontFamily: SANS, fontSize: 22, fontWeight: 450, color: light ? "rgba(255,255,255,.72)" : C.mute }}>Concept interface, example data</div>
);
export const box = (x: number, y: number, w: number, h: number): React.CSSProperties => ({ position: "absolute", left: x, top: y, width: w, height: h });
export const shadow = "0 2px 4px rgba(13,30,60,.06), 0 24px 60px -12px rgba(13,30,60,.22)";
