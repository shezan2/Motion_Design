// What is on stage in a frame: a flat list of cards (characters, the seagull, props, screens, effects) that the
// world turns into lit or unlit billboards. Characters are drawn with the cast pen (toon.ts) in the 600 x 1000
// design space; everything else with art.ts.
import { Pen, bodyFront, bodySide, Outfit, FrontOpts, SideOpts, fxContact } from "../bridge/toon";
import { seagull, Gull } from "./art";

export type V3 = [number, number, number];
export type Face = "cam" | "full" | "flat" | number; // yaw-only billboard, full billboard, lying on the floor, fixed yaw
export type Card = {
  key: string; cw: number; ch: number; draw: (p: Pen) => void;
  x: number; y: number; z: number; w: number; h: number;
  lit?: boolean;        // lit by the scene like a character (cardShade), else unlit
  glow?: boolean;       // unlit and not dimmed by the set's card tint (screens)
  anchor?: "bottom" | "center";
  face?: Face; rot?: number; mirror?: boolean; soft?: boolean; blob?: boolean; order?: number; yOff?: number;
};

const q = (v: number, n = 60) => Math.round(v * n) / n;
const fkey = (o: object) => JSON.stringify(o, (_k, v) => (typeof v === "number" ? q(v) : v));

// ---------------- cast ----------------
/** Han, the series lead */
export const HAN: Outfit = { jacket: "#3d7fd6", pants: "#3a3f55", boots: "#5a3b2a", hat: "hair", hair: "#6b4a2b", lanyard: "#5a55d3", buttons: "#2f5fa8" };
export const CAPTAIN: Outfit = { jacket: "#d23b3b", pants: "#f4f1ea", boots: "#2b2d36", hat: "hair", hair: "#2b2016", skin: "#f5c9a0", sash: "#f2c94c", buttons: "#a82a2a", build: "stout" };
export const MUM: Outfit = { jacket: "#c25a7a", pants: "#3b3f52", boots: "#5a3b2a", hat: "hair", hair: "#c9ccd2", dress: "#c25a7a", skin: "#ecd0b6" };
export const KEEPER: Outfit = { jacket: "#f2d23c", pants: "#2b2d36", boots: "#2b2d36", hat: "cap", cap: "#2b2d36", skin: "#c99067" };
export const RED = (v: number): Outfit => ({ jacket: "#d23b3b", pants: "#f4f1ea", boots: "#2b2d36", hat: "hair", hair: ["#2b2016", "#a5642e", "#5a3b2a"][v % 3], skin: ["#ffe2c2", "#c99067", "#f5c9a0"][v % 3], buttons: "#a82a2a" });
export const BLUE = (v: number): Outfit => ({ jacket: "#2f63c9", pants: "#2b2d36", boots: "#2b2d36", hat: "hair", hair: ["#5a3b2a", "#2b2016", "#d9a441"][v % 3], skin: ["#f5c9a0", "#ffe2c2", "#ecd0b6"][v % 3], buttons: "#24489a" });
export const BAKER: Outfit = { jacket: "#ffffff", pants: "#3b3f52", boots: "#5a3b2a", hat: "cap", cap: "#ffffff", build: "kid", moustache: "#5a3b2a", buttons: "#c9ccd2" };
export const CLIENT = (v: number): Outfit => [
  { jacket: "#2b7a4b", pants: "#3b3f52", boots: "#5a3b2a", hat: "hair", hair: "#2b2016", skin: "#c99067" },
  { jacket: "#f08a2c", pants: "#3b5b9a", boots: "#f4f1ea", hat: "hair", hair: "#a5642e", dress: "#f08a2c" },
  { jacket: "#7b5ac9", pants: "#3b3f52", boots: "#2b2d36", hat: "cap", cap: "#22a7b6", skin: "#ffe2c2" },
][v % 3] as Outfit;
/** Suki, the ex (long hair), and Rudy, her new boyfriend (green football kit) */
export const SUKI: Outfit = { jacket: "#f2b8c6", pants: "#3b5b9a", boots: "#f4f1ea", hat: "long", hair: "#2b2016", skin: "#f5d3b0", dress: "#f2b8c6", buttons: "#d98ea2" };
export const RUDY: Outfit = { jacket: "#2b9a5b", pants: "#f4f1ea", boots: "#2b2d36", hat: "hair", hair: "#1d1a17", skin: "#d9a77c", buttons: "#1f7a46", build: "stout" };
const SEED: Record<string, number> = { han: 3, dave: 3, captain: 6, mum: 2, keeper: 5, baker: 4, suki: 7, rudy: 8 };

/** eyelids: blink every 2-3.6 s for 4 frames (half / shut / shut / half), deterministic per character */
const LID = [0.5, 1, 1, 0.5];
export const lidAt = (t: number, seed: number) => {
  const f = Math.round(t * 30);
  let s = Math.round(20 * ((seed * 0.37) % 1));
  for (let n = 0; s <= f && n < 200; n++) {
    const k = f - s;
    if (k >= 0 && k < 4) return LID[k];
    s += 60 + Math.round(48 * (((Math.sin(seed * 91.7 + n * 12.9) * 43758.5) % 1 + 1) % 1));
  }
  return 0;
};

/** drawing resolution by camera distance (sized for a 720 x 1280 final) */
const tier = (d: number): [number, number, number] =>
  d < 2.4 ? [1080, 1800, 1.8] : d < 5 ? [660, 1100, 1.1] : d < 12 ? [360, 600, 0.6] : [180, 300, 0.3];
export const SU = 0.00216; // metres per design unit (1000 units = 2.16 m)

export class Stage {
  cards: Card[] = [];
  constructor(public cam: V3, public t: number) {}
  private dist(x: number, y: number, z: number) { return Math.hypot(this.cam[0] - x, this.cam[1] - y, this.cam[2] - z); }
  add(c: Card) { this.cards.push(c); return c; }
  /** a character from the front, standing on (x, y, z); `who` names the outfit's blink seed */
  person(who: string, o: Outfit, opts: FrontOpts, x: number, y: number, z: number, more: { scale?: number; mirror?: boolean; blob?: boolean; blink?: boolean } = {}) {
    const sc = more.scale ?? 1, seed = SEED[who] ?? 1;
    const [w, h, k] = tier(this.dist(x, y + 1.4 * sc, z) / sc);
    const f2: FrontOpts = { seed, blink: more.blink === false ? 0 : lidAt(this.t, seed), ...opts };
    this.add({ key: `F|${who}|${fkey(o)}|${fkey(f2)}|${k}`, cw: w, ch: h, draw: (p) => { p.g.scale(k, k); bodyFront(p, o, f2); },
      x, y, z, w: 600 * SU * sc, h: 1000 * SU * sc, lit: true, anchor: "bottom", face: "cam", mirror: more.mirror, blob: more.blob ?? true, yOff: (975 - 1000) * SU * sc });
  }
  side(who: string, o: Outfit, opts: SideOpts, x: number, y: number, z: number, more: { scale?: number; mirror?: boolean } = {}) {
    const sc = more.scale ?? 1, seed = SEED[who] ?? 1;
    const [w, h, k] = tier(this.dist(x, y + 1.4 * sc, z) / sc);
    const s2: SideOpts = { seed, blink: lidAt(this.t, seed), ...opts };
    this.add({ key: `S|${who}|${fkey(o)}|${fkey(s2)}|${k}`, cw: w, ch: h, draw: (p) => { p.g.scale(k, k); bodySide(p, o, s2); },
      x, y, z, w: 600 * SU * sc, h: 1000 * SU * sc, lit: true, anchor: "bottom", face: "cam", mirror: more.mirror, blob: true, yOff: (975 - 1000) * SU * sc });
  }
  /** the seagull: g.h metres tall card (body ~0.55 of it); feet on (x, y, z) */
  gull(o: Gull, x: number, y: number, z: number, size = 0.8, more: { mirror?: boolean; face?: Face; blob?: boolean; rot?: number } = {}) {
    const d = this.dist(x, y + size / 2, z) / size, res = d < 2 ? 900 : d < 5 ? 600 : d < 12 ? 300 : 150;
    const o2: Gull = { blink: 0, ...o };
    this.add({ key: `G|${fkey(o2)}|${res}`, cw: res, ch: res, draw: (p) => { p.g.scale(res / 600, res / 600); seagull(p, o2); },
      x, y, z, w: size, h: size, lit: true, anchor: "bottom", face: more.face ?? "cam", mirror: more.mirror, blob: more.blob ?? false,
      rot: more.rot, yOff: (-40 / 600) * size });
  }
  /** unlit prop / effect card centred on (x, y, z) */
  fx(key: string, cw: number, ch: number, draw: (p: Pen) => void, x: number, y: number, z: number, w: number, h: number, more: Partial<Card> = {}) {
    return this.add({ key, cw, ch, draw, x, y, z, w, h, anchor: "center", face: "full", ...more });
  }
}
export const contactDraw = (p: Pen) => fxContact(p, "#7f8296");
