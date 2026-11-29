// Bibliotheks-Kopie aus Skill Showreel (Stand 27.10.2026), Playbook playbooks/showcase/skill-showreel.
// TEILBAR. Kurven LAND/INOUT/EXIT/WHIP/DIVE/MORPH/SWIPE, settle(os), arc, wobble. Gleiche Namen wie runtime/curves.* der Bibliothek.
// Weiche Kurven fuer 60 fps. ref-keynote-ui-Messwerte sind 24-fps-Frames: Dauer × 2.5.
import {clamp, prog} from './ease';

// Cubic-Bezier wie CSS (x1, y1, x2, y2), per Newton geloest
export const bezier = (x1: number, y1: number, x2: number, y2: number) => {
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
      t -= (sx(t) - x) / d;
      t = clamp(t);
    }
    return sy(t);
  };
};

// Landen: weicher Anlauf, Spitze frueh, langer Auslauf (expo-out ohne Sprung im ersten Frame)
export const LAND = bezier(0.22, 0.08, 0.0, 1.0);
// Ein-Aus fuer Kamerafahrten und Morphs (stetige Geschwindigkeit an beiden Enden)
export const INOUT = bezier(0.45, 0.0, 0.15, 1.0);
// Ausgang in den Schnitt
export const EXIT = bezier(0.55, 0.0, 0.85, 0.4);
// Whip: schneller Start, langer Auslauf
export const WHIP = bezier(0.5, 0.0, 0.08, 1.0);
// Zoom-through: beschleunigt bis zum Schluss
export const DIVE = bezier(0.7, 0.0, 0.95, 0.6);
// Swipe: ganzes Bild schiebt sich weiter, harter Mittelteil, weiche Enden
// Material-Standard: ruhiger Morph ohne steile Mitte
export const MORPH = bezier(0.4, 0.0, 0.2, 1.0);
export const SWIPE = bezier(0.75, 0.0, 0.15, 1.0);

export const run = (g: number, a: number, dur: number, curve = LAND) => curve(prog(g, a, a + dur));

// Geschwindigkeit einer Groesse (px pro Frame) aus zwei Auswertungen
export const vel = (fn: (g: number) => number, g: number) => fn(g) - fn(g - 1);

// Quadratischer Bogen fuer Cursorpfade (Bauch senkrecht zur Strecke)
export const arc = (x0: number, y0: number, x1: number, y1: number, bow: number, t: number) => {
  const mx = (x0 + x1) / 2, my = (y0 + y1) / 2;
  const len = Math.hypot(x1 - x0, y1 - y0) || 1;
  const cx = mx + (-(y1 - y0) / len) * bow, cy = my + ((x1 - x0) / len) * bow;
  const u = 1 - t;
  return {x: u * u * x0 + 2 * u * t * cx + t * t * x1, y: u * u * y0 + 2 * u * t * cy + t * t * y1};
};

// gedaempfte Schwingung (Shake/Squash), sinus-gestartet: keine Positionsspruenge
export const wobble = (dt: number, amp: number, tau: number, period: number) =>
  dt <= 0 ? 0 : amp * Math.exp(-dt / tau) * Math.sin((dt / period) * Math.PI * 2);

// Nachfedern (ref-keynote-ui: Objekte schwingen nach Morph/Landung einmal ueber und setzen sich; die Kamera nie).
// Gedaempfte Feder aus der Ruhe, os = Ueberschwinger (0.08 = 8 %), bei t = 1 ausgeschwungen.
// Spitze liegt bei ~45 % der Dauer → Dauern ~1,5× laenger waehlen als bei LAND.
export const settle = (os: number) => {
  const l = Math.log(os);
  const z = -l / Math.sqrt(Math.PI * Math.PI + l * l);
  const wn = 5.5 / z, wd = wn * Math.sqrt(1 - z * z), c = z / Math.sqrt(1 - z * z);
  return (t: number) => (t <= 0 ? 0 : t >= 1 ? 1 : 1 - Math.exp(-z * wn * t) * (Math.cos(wd * t) + c * Math.sin(wd * t)));
};
export const SETTLE = settle(0.08);
export const SETTLE_SOFT = settle(0.035);
