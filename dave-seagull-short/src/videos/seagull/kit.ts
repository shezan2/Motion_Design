// Shared pieces for every Dave episode: the shot type, camera helpers and the Film record the world and the
// composition read (shots, narration words, impacts, flashes). Each episode builds one with makeFilm().
import { Stage, V3 } from "./stage";
import { SetName } from "./sets";

export const FPS = 30;
export type Word = { w: string; s: number; e: number };
export type Cam = { pos: V3; look: V3; fov: number; roll?: number };
export type LightName = "day" | "night" | "indoor" | "studio" | "studio2";
export type Shot = {
  name: string; t0: number; set: SetName; light: LightName;
  cam: (t: number) => Cam;
  dof?: number; focus?: (t: number) => V3;
  stage: (S: Stage, t: number) => void;
  studio?: string; lid?: (t: number) => number; doors?: (t: number) => number; drawer?: boolean;
};

// ---------------- helpers ----------------
export const clamp01 = (x: number) => Math.max(0, Math.min(1, x));
export const glide = (u: number) => { const x = clamp01(u); return x * x * x * (x * (6 * x - 15) + 10); };
export const sine = (u: number) => 0.5 - 0.5 * Math.cos(Math.PI * clamp01(u));
export const lerp = (a: number, b: number, k: number) => a + (b - a) * k;
export const l3 = (a: V3, b: V3, k: number): V3 => [lerp(a[0], b[0], k), lerp(a[1], b[1], k), lerp(a[2], b[2], k)];
export const C = (pos: V3, look: V3, fov = 38, roll = 0): Cam => ({ pos, look, fov, roll });
export const mixC = (a: Cam, b: Cam, k: number): Cam => ({ pos: l3(a.pos, b.pos, k), look: l3(a.look, b.look, k), fov: lerp(a.fov, b.fov, k), roll: lerp(a.roll ?? 0, b.roll ?? 0, k) });
/** a slow creep from A to B across [t0, t1] (sine ease), the reference "every hold pushes in" */
export const creep = (t0: number, t1: number, A: Cam, B: Cam) => (t: number) => mixC(A, B, sine((t - t0) / (t1 - t0)));
/** keyed glides: [time, cam, dur] */
export const keys = (k: [number, Cam, number?][]) => (t: number) => {
  let c = k[0][1];
  for (let i = 1; i < k.length; i++) { const [tk, ck, d = 0.8] = k[i]; if (t < tk) break; c = mixC(c, ck, glide((t - tk) / d)); }
  return c;
};
/** pop-in scale for effects: overshoot then settle (0 before t0) */
export const pop = (t: number, t0: number, d = 0.25) => { const u = (t - t0) / d; if (u <= 0) return 0; if (u >= 1) return 1; return u < 0.6 ? 1.2 * sine(u / 0.6) : 1.2 - 0.2 * sine((u - 0.6) / 0.4); };
export const on = (t: number, a: number, b = 1e9) => t >= a && t < b;
export const flap = (t: number) => Math.sin(t * 16);
export const toward = (x: number, z: number, cam: V3, d: number): [number, number] => {
  const dx = cam[0] - x, dz = cam[2] - z, n = Math.hypot(dx, dz) || 1;
  return [x + (dx / n) * d, z + (dz / n) * d];
};

// ---------------- the film record ----------------
export type Film = {
  id: string;
  shots: Shot[]; words: Word[]; voiceEnd: number; total: number;
  /** caption words drawn in brand green */
  hot: RegExp;
  flashes: [number, number][];
  shotAt: (t: number) => Shot; shotEnd: (s: Shot) => number; kickAt: (t: number) => number;
};
export const END_CARD = 2.6;
export const makeFilm = (id: string, shots: Shot[], words: Word[], voiceEnd: number, kicks: [number, number][], flashes: [number, number][], hot: RegExp): Film => {
  shots.forEach((s, i) => { if (i && s.t0 <= shots[i - 1].t0) throw new Error(`${id}: shot ${s.name} starts before ${shots[i - 1].name}`); });
  const shotAt = (t: number) => { let i = 0; while (i + 1 < shots.length && t >= shots[i + 1].t0) i++; return shots[i]; };
  const shotEnd = (s: Shot) => { const i = shots.indexOf(s); return i + 1 < shots.length ? shots[i + 1].t0 : voiceEnd; };
  // impacts: the frame offset flips sign every frame and decays over 7 frames
  const kickAt = (t: number) => {
    let a = 0;
    for (const [t0, g] of kicks) { const n = Math.floor((t - t0) * FPS + 1e-6); if (n >= 0 && n < 7) a += g * (n % 2 ? -1 : 1) * (1 - n / 7) ** 1.5; }
    return a;
  };
  return { id, shots, words, voiceEnd, total: Math.round((voiceEnd + END_CARD) * FPS), hot, flashes, shotAt, shotEnd, kickAt };
};
