// Einheitliche Zeitkurven der Video-Bibliothek. Rein deterministisch: f(t) -> Wert, kein Zustand.
// Zusammengefuehrt aus remotion/src/lib/curves.ts, Skill Showreel/remotion/src/{motion,ease}.ts
// und Animations-Bibliothek/code/re/*/common.py. Gleiche Namen wie runtime/curves.py.
// Konvention: Kurven nehmen u in [0,1] und geben Fortschritt zurueck (darf bei Federn >1 werden).

export type Curve = (u: number) => number;

export const clamp = (x: number, a = 0, b = 1) => Math.min(b, Math.max(a, x));
export const lerp = (a: number, b: number, t: number) => a + (b - a) * t;
// Fortschritt einer Phase: Start + Dauer (gleiche Einheit wie t, Frames oder Sekunden)
export const prog = (t: number, start: number, dur: number) => (dur <= 0 ? (t >= start ? 1 : 0) : clamp((t - start) / dur));

// ---- Grundformen ----
export const linear: Curve = (u) => clamp(u);
export const easeInQuad: Curve = (u) => clamp(u) ** 2;
export const easeInCubic: Curve = (u) => clamp(u) ** 3;
export const easeOutQuad: Curve = (u) => 1 - (1 - clamp(u)) ** 2;
export const easeOutCubic: Curve = (u) => 1 - (1 - clamp(u)) ** 3;
export const easeOutQuart: Curve = (u) => 1 - (1 - clamp(u)) ** 4;
export const easeOutQuint: Curve = (u) => 1 - (1 - clamp(u)) ** 5;
export const easeOutExpo: Curve = (u) => (u >= 1 ? 1 : 1 - Math.pow(2, -10 * clamp(u)));
export const easeInExpo: Curve = (u) => (u <= 0 ? 0 : Math.pow(2, 10 * clamp(u) - 10));
export const easeInOutQuad: Curve = (u) => { u = clamp(u); return u < 0.5 ? 2 * u * u : 1 - (-2 * u + 2) ** 2 / 2; };
export const easeInOutCubic: Curve = (u) => { u = clamp(u); return u < 0.5 ? 4 * u ** 3 : 1 - (-2 * u + 2) ** 3 / 2; };
export const easeInOutSine: Curve = (u) => -(Math.cos(Math.PI * clamp(u)) - 1) / 2;
export const smoothstep: Curve = (u) => { u = clamp(u); return u * u * (3 - 2 * u); };
// back.out(s): Eintritt mit Ueberschwinger, nur fuer UI-Pops (s=1.5 ~ +10 %)
export const backOut = (s = 1.5): Curve => (u) => { u = clamp(u); return 1 + (s + 1) * (u - 1) ** 3 + s * (u - 1) ** 2; };
// Schwerkraft (Drop-in)
export const fall: Curve = (u) => clamp(u) ** 2;

// ---- CSS cubic-bezier (x1,y1,x2,y2), Newton geloest ----
export const bezier = (x1: number, y1: number, x2: number, y2: number): Curve => {
  const cx = 3 * x1, bx = 3 * (x2 - x1) - cx, ax = 1 - cx - bx;
  const cy = 3 * y1, by = 3 * (y2 - y1) - cy, ay = 1 - cy - by;
  const sx = (t: number) => ((ax * t + bx) * t + cx) * t;
  const sy = (t: number) => ((ay * t + by) * t + cy) * t;
  const dx = (t: number) => (3 * ax * t + 2 * bx) * t + cx;
  return (x: number) => {
    x = clamp(x);
    let t = x;
    for (let i = 0; i < 8; i++) {
      const d = dx(t);
      if (Math.abs(d) < 1e-6) break;
      t = clamp(t - (sx(t) - x) / d);
    }
    return sy(t);
  };
};

// ---- Benannte Kurven (Skill Showreel, ref-keynote-ui-gemessen, 60 fps abgenommen) ----
export const LAND = bezier(0.22, 0.08, 0.0, 1.0);   // Landen: weicher Anlauf, Spitze frueh, langer Auslauf
export const INOUT = bezier(0.45, 0.0, 0.15, 1.0);  // Kamerafahrten/Morphs, stetig an beiden Enden
export const EXIT = bezier(0.55, 0.0, 0.85, 0.4);   // Ausgang in den Schnitt (endet mit Tempo)
export const WHIP = bezier(0.5, 0.0, 0.08, 1.0);    // schneller Start, langer Auslauf
export const DIVE = bezier(0.7, 0.0, 0.95, 0.6);    // Zoom-through, beschleunigt bis zum Schluss
export const MORPH = bezier(0.4, 0.0, 0.2, 1.0);    // ruhiger Morph ohne steile Mitte
export const SWIPE = bezier(0.75, 0.0, 0.15, 1.0);  // ganzes Bild schiebt weiter, harte Mitte

// ---- Federn ----
// Nachfedern aus der Ruhe mit exakt os Ueberschwinger (0.08 = 8 %), bei u=1 ausgeschwungen.
// Spitze bei ~45 % der Dauer -> Dauer ~1,5x laenger als bei LAND. Nur Objekte, nie Kamera.
export const settle = (os: number): Curve => {
  const l = Math.log(os);
  const z = -l / Math.sqrt(Math.PI * Math.PI + l * l);
  const wn = 5.5 / z, wd = wn * Math.sqrt(1 - z * z), c = z / Math.sqrt(1 - z * z);
  return (u) => (u <= 0 ? 0 : u >= 1 ? 1 : 1 - Math.exp(-z * wn * u) * (Math.cos(wd * u) + c * Math.sin(wd * u)));
};
export const SETTLE = settle(0.08);
export const SETTLE_SOFT = settle(0.035);

// Physikalische Feder 0->1, t in SEKUNDEN. omega rad/s (12-18 Pops, 7-10 schwere Objekte), zeta 0.35-0.55 sichtbar, 1 kritisch.
export const spring = (t: number, omega = 14, zeta = 0.45) => {
  if (t <= 0) return 0;
  if (zeta >= 1) return 1 - (1 + omega * t) * Math.exp(-omega * t);
  const wd = omega * Math.sqrt(1 - zeta * zeta);
  return 1 - Math.exp(-zeta * omega * t) * (Math.cos(wd * t) + ((zeta * omega) / wd) * Math.sin(wd * t));
};
// Alte Python-Feder (Animations-Bibliothek common.spring): u normiert, freq Schwingungen, damp Abklingen
export const springLegacy = (u: number, freq = 1.6, damp = 5.0) => (u <= 0 ? 0 : 1 - Math.exp(-damp * u) * Math.cos(2 * Math.PI * freq * u));

// Aufprall-Impuls ab 0 (Rotation/Position NACH einer Landung), t in Sekunden
export const wobble = (t: number, amp: number, omega = 12, zeta = 0.4) => {
  if (t <= 0) return 0;
  const wd = omega * Math.sqrt(1 - zeta * zeta);
  return amp * Math.exp(-zeta * omega * t) * Math.sin(wd * t);
};

// Fall + kleiner Huepfer. Gibt Hoehe ueber Boden (1 -> 0) und Stauchung zurueck.
export const dropLand = (t: number, start: number, fallDur: number, bounce = 0.06, bounceDur = 8 / 60) => {
  const u = (t - start) / fallDur;
  if (u <= 0) return {h: 1, squash: 0, landed: false};
  if (u < 1) return {h: 1 - fall(u), squash: 0, landed: false};
  const b = (t - start - fallDur) / bounceDur;
  if (b >= 1) return {h: 0, squash: 0, landed: true};
  return {h: bounce * Math.sin(Math.PI * b) * (1 - b), squash: Math.max(0, 1 - b * 3) * 0.12, landed: true};
};

// ---- Gemessene Spuren ----
// Monotone kubische Interpolation (PCHIP, Fritsch-Carlson) durch Messpunkte [[t, v], ...].
// IMMER fuer gemessene Kurven verwenden, nie stueckweise linear: sonst springt die Geschwindigkeit an jedem Messpunkt.
export const pchip = (pts: number[][]): ((t: number) => number) => {
  const n = pts.length;
  const xs = pts.map((p) => p[0]), ys = pts.map((p) => p[1]);
  if (n === 1) return () => ys[0];
  const h = xs.slice(1).map((x, i) => x - xs[i]);
  const d = h.map((hi, i) => (ys[i + 1] - ys[i]) / hi);
  const m = new Array(n).fill(0);
  m[0] = d[0]; m[n - 1] = d[n - 2];
  for (let i = 1; i < n - 1; i++) {
    if (d[i - 1] * d[i] <= 0) m[i] = 0;
    else { const w1 = 2 * h[i] + h[i - 1], w2 = h[i] + 2 * h[i - 1]; m[i] = (w1 + w2) / (w1 / d[i - 1] + w2 / d[i]); }
  }
  return (t: number) => {
    if (t <= xs[0]) return ys[0];
    if (t >= xs[n - 1]) return ys[n - 1];
    let i = 0; while (t > xs[i + 1]) i++;
    const s = (t - xs[i]) / h[i], s2 = s * s, s3 = s2 * s;
    return (2 * s3 - 3 * s2 + 1) * ys[i] + (s3 - 2 * s2 + s) * h[i] * m[i] + (-2 * s3 + 3 * s2) * ys[i + 1] + (s3 - s2) * h[i] * m[i + 1];
  };
};

// Keyframe-Spur mit Kurve pro Segment: [[t, wert, kurve?], ...]
export type Key = [number, number, Curve?];
export const track = (t: number, keys: Key[]) => {
  if (t <= keys[0][0]) return keys[0][1];
  for (let i = 1; i < keys.length; i++) {
    const [t1, v1, c] = keys[i];
    const [t0, v0] = keys[i - 1];
    if (t <= t1) return lerp(v0, v1, (c ?? easeInOutCubic)((t - t0) / (t1 - t0)));
  }
  return keys[keys.length - 1][1];
};

// Geschwindigkeit (Einheiten pro Zeiteinheit von dt) — treibt Motion-Blur
export const vel = (fn: (t: number) => number, t: number, dt = 1) => (fn(t + dt / 2) - fn(t - dt / 2)) / dt;

// Quadratischer Bogen (Cursorpfade), Bauch senkrecht zur Strecke
export const arc = (x0: number, y0: number, x1: number, y1: number, bow: number, u: number) => {
  const mx = (x0 + x1) / 2, my = (y0 + y1) / 2, len = Math.hypot(x1 - x0, y1 - y0) || 1;
  const cx = mx + (-(y1 - y0) / len) * bow, cy = my + ((x1 - x0) / len) * bow, w = 1 - u;
  return {x: w * w * x0 + 2 * w * u * cx + u * u * x1, y: w * w * y0 + 2 * w * u * cy + u * u * y1};
};

// Deterministisches Rauschen (Handheld, Flackern)
export const hash = (n: number) => { const s = Math.sin(n * 127.1 + 311.7) * 43758.5453; return s - Math.floor(s); };
export const noise1 = (x: number, seed = 0) => {
  const i = Math.floor(x), f = x - i, u = f * f * (3 - 2 * f);
  return lerp(hash(i + seed * 57), hash(i + 1 + seed * 57), u) * 2 - 1;
};

// ---- Aufloesen einer Kurve aus schema/transition.schema.json ----
const NAMED: Record<string, Curve> = {
  LAND, INOUT, EXIT, WHIP, DIVE, MORPH, SWIPE, SETTLE, SETTLE_SOFT, linear, smoothstep, fall,
  easeInQuad, easeInCubic, easeOutQuad, easeOutCubic, easeOutQuart, easeOutQuint, easeOutExpo, easeInExpo,
  easeInOutQuad, easeInOutCubic, easeInOutSine,
};
export type CurveSpec = {type: string; name?: string; params?: number[]; points?: number[][]};
export const curveFrom = (spec: CurveSpec, durS = 1): Curve => {
  const p = spec.params ?? [];
  switch (spec.type) {
    case 'named': { const c = NAMED[spec.name ?? '']; if (!c) throw new Error(`unbekannte Kurve ${spec.name}`); return c; }
    case 'bezier': return bezier(p[0], p[1], p[2], p[3]);
    case 'settle': return settle(p[0] ?? 0.08);
    case 'spring': return (u) => spring(u * durS, p[0] ?? 14, p[1] ?? 0.45);
    case 'wobble': return (u) => wobble(u * durS, p[0] ?? 1, p[1] ?? 12, p[2] ?? 0.4);
    case 'linear': return linear;
    case 'expo-out': return easeOutExpo;
    case 'pchip': return pchip(spec.points ?? [[0, 0], [1, 1]]);
    case 'hold': return () => 0;
    default: throw new Error(`unbekannter Kurventyp ${spec.type}`);
  }
};
// rev 3725e6371a47d0ba
