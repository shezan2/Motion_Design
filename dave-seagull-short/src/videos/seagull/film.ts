// The film's timeline: 22 shots locked to the narration's word timings (words.json, seconds into voice.wav).
// Every reaction lands 2 frames before its word (L). Coordinates are local to each shot's set (sets.ts).
import WORDS from "./words.json";
import { Stage, V3, DAVE, CAPTAIN, MUM, KEEPER, RED, BLUE, BAKER, CLIENT } from "./stage";
import { SetName } from "./sets";
import {
  phonePost, phoneChat, phoneDMs, outtakesPage, signedUp, photoPrint, lensCap, memCard, feather, invoice, trophy, suitcase,
  calendar, bot, heartPop, burstWord, sparkle, noSticker, camProp, bubble, thoughtDrive, ball, smallPhone, typing,
} from "./art";
import { fxStars } from "../bridge/toon";

export const FPS = 30;
export const W = WORDS as { w: string; s: number; e: number }[];
const w = (i: number) => W[i].s;
const L = 2 / FPS;
export const VOICE_END = 63.62;
export const END_CARD = 2.6;
export const TOTAL = Math.round((VOICE_END + END_CARD) * FPS);

export type Cam = { pos: V3; look: V3; fov: number; roll?: number };
export type LightName = "day" | "night" | "indoor" | "studio";
export type Shot = {
  name: string; t0: number; set: SetName; light: LightName;
  cam: (t: number) => Cam;
  dof?: number; focus?: (t: number) => V3;
  stage: (S: Stage, t: number) => void;
  studio?: string; lid?: (t: number) => number; doors?: (t: number) => number;
};

// ---------------- helpers ----------------
const clamp01 = (x: number) => Math.max(0, Math.min(1, x));
const glide = (u: number) => { const x = clamp01(u); return x * x * x * (x * (6 * x - 15) + 10); };
const sine = (u: number) => 0.5 - 0.5 * Math.cos(Math.PI * clamp01(u));
const lerp = (a: number, b: number, k: number) => a + (b - a) * k;
const l3 = (a: V3, b: V3, k: number): V3 => [lerp(a[0], b[0], k), lerp(a[1], b[1], k), lerp(a[2], b[2], k)];
const C = (pos: V3, look: V3, fov = 38, roll = 0): Cam => ({ pos, look, fov, roll });
const mixC = (a: Cam, b: Cam, k: number): Cam => ({ pos: l3(a.pos, b.pos, k), look: l3(a.look, b.look, k), fov: lerp(a.fov, b.fov, k), roll: lerp(a.roll ?? 0, b.roll ?? 0, k) });
/** a slow creep from A to B across [t0, t1] (sine ease), the reference "every hold pushes in" */
const creep = (t0: number, t1: number, A: Cam, B: Cam) => (t: number) => mixC(A, B, sine((t - t0) / (t1 - t0)));
/** keyed glides: [time, cam, dur] */
const keys = (k: [number, Cam, number?][]) => (t: number) => {
  let c = k[0][1];
  for (let i = 1; i < k.length; i++) { const [tk, ck, d = 0.8] = k[i]; if (t < tk) break; c = mixC(c, ck, glide((t - tk) / d)); }
  return c;
};
/** pop-in scale for effects: overshoot then settle (0 before t0) */
const pop = (t: number, t0: number, d = 0.25) => { const u = (t - t0) / d; if (u <= 0) return 0; if (u >= 1) return 1; return u < 0.6 ? 1.2 * sine(u / 0.6) : 1.2 - 0.2 * sine((u - 0.6) / 0.4); };
const on = (t: number, a: number, b = 1e9) => t >= a && t < b;
const flap = (t: number) => Math.sin(t * 16);

// ---------------- staging shortcuts ----------------
const davePos: V3 = [17, 0, -12];
const gullHeld = (S: Stage, x: number, z: number, cam: V3, o: Parameters<Stage["gull"]>[0], size = 0.85, y = 0.58) => {
  // in someone's arms: slightly toward the camera from their body
  const dx = cam[0] - x, dz = cam[2] - z, n = Math.hypot(dx, dz) || 1;
  S.gull({ pose: "held", ...o }, x + (dx / n) * 0.16, y, z + (dz / n) * 0.16, size);
};
const toward = (x: number, z: number, cam: V3, d: number): [number, number] => {
  const dx = cam[0] - x, dz = cam[2] - z, n = Math.hypot(dx, dz) || 1;
  return [x + (dx / n) * d, z + (dz / n) * d];
};

// ---------------- shots ----------------
export const SHOTS: Shot[] = [
  // 1a: the hook. Low hero angle on Dave, camera raised. "greatest sports photo" -> shutter + white flash.
  {
    name: "hook", t0: 0, set: "pitch", light: "day", dof: 5,
    cam: creep(0, 2.9, C([15.65, 0.45, -10.75], [17, 1.25, -12.1], 40), C([15.95, 0.5, -11.05], [17, 1.28, -12.08], 38)),
    stage: (S, t) => {
      S.person("dave", DAVE, { mode: "stand", prop: "camera", expr: t < w(3) - L ? "smile" : "grin", facing: -1 }, ...davePos);
      for (const [x, z, v] of [[-2, -20, 0], [4, -14, 1], [-6, -10, 2]] as const) S.person("p" + v, v % 2 ? BLUE(v) : RED(v), { mode: "stand", look: 0 }, x, 0, z);
    },
  },
  // 1b: CU Dave, hopeful ("He got paid...")
  {
    name: "paid", t0: w(9) - L, set: "pitch", light: "day", dof: 12,
    cam: creep(w(9), w(12), C([16.05, 1.62, -11.0], [17, 1.6, -12.05], 30), C([16.25, 1.62, -11.2], [17, 1.6, -12.05], 29)),
    stage: (S) => S.person("dave", DAVE, { mode: "stand", prop: "hold", expr: "relief", facing: -1 }, ...davePos),
  },
  // 1c: "...with a seagull." Medium: Dave holds the seagull like a trophy. It stares into the lens.
  {
    name: "gull-trophy", t0: w(12) - L, set: "pitch", light: "day", dof: 10,
    cam: creep(w(12), w(15), C([15.35, 1.15, -10.35], [17, 1.05, -12.05], 34), C([15.6, 1.15, -10.65], [17, 1.05, -12.05], 33)),
    stage: (S, t) => {
      S.person("dave", DAVE, { mode: "stand", prop: "hug", expr: "neutral", facing: -1 }, ...davePos);
      gullHeld(S, davePos[0], davePos[2], S.cam, { look: 2, open: on(t, w(14) - L, w(14) + 0.3) ? 1 : 0 });
    },
  },
  // 2a: wide aerial of the pitch gliding down; players set for the penalty, seagulls on the crossbar
  {
    name: "aerial", t0: w(15) - L, set: "pitch", light: "day",
    cam: creep(w(15) - L, w(20), C([27, 21, 15], [0, 0, -10], 42), C([15, 8.5, 3], [0, 0.8, -13], 40)),
    stage: (S, t) => {
      S.person("captain", CAPTAIN, { mode: "stand", expr: "stern" }, -0.4, 0, -7.4);
      S.person("keeper", KEEPER, { mode: "stand", expr: "neutral", tilt: 2 * Math.sin(t * 3) }, 0, 0, -19.4);
      [-8, -5.5, -3, 3, 5.5, 8].forEach((x, i) => S.person("p" + i, i % 2 ? BLUE(i) : RED(i), { mode: "stand" }, x, 0, -5 + (i % 2) * 0.4));
      S.person("dave", DAVE, { mode: "stand", prop: "camera", expr: "stern", facing: -1 }, ...davePos);
      [-2, -0.4, 1.6].forEach((x, i) => S.gull({ look: i - 1 }, x, 2.5, -20, 0.6, { mirror: i === 2 }));
    },
  },
  // 2b: Dave presses the shutter; "perfect moment" punches in
  {
    name: "shutter", t0: w(20) - L, set: "pitch", light: "day", dof: 12,
    cam: keys([[w(20) - L, C([15.5, 1.5, -13.35], [17, 1.45, -12.1], 34)], [w(26) - L, C([16.15, 1.52, -12.85], [17, 1.47, -12.1], 32), 0.5]]),
    stage: (S, t) => S.person("dave", DAVE, { mode: "stand", prop: "camera", expr: t < w(26) - L ? "stern" : "pained", facing: -1 }, ...davePos),
  },
  // 2c: slow-motion side angle: the kick, the ball, the keeper mid-sneeze, a seagull straight through the net
  {
    name: "penalty", t0: w(28) - L, set: "pitch", light: "day",
    cam: keys([[w(28) - L, C([4.2, 1.5, -3.6], [-0.5, 1.0, -12], 42)], [w(31), C([3.6, 1.6, -5.0], [-0.8, 1.4, -17], 40), 1.4],
      [w(37) - 0.2, C([3.4, 1.7, -6.2], [0.6, 1.9, -17.5], 40), 1.4]]),
    stage: (S, t) => {
      const tk = w(29) - L, tb = 12.3, tg = w(37) - L, ts = w(34) - L;
      // kicker (side view; screen right = toward the goal)
      if (t < tk) S.side("captain", CAPTAIN, { mode: "march", phase: ((t - 9.9) * 1.8) % 1, stride: 1.2, expr: "stern" }, -0.25, 0, lerp(-7.3, -8.4, clamp01((t - 10.0) / (tk - 10.0))));
      else S.side("captain", CAPTAIN, { mode: "march", phase: t < tk + 0.6 ? 0.85 : 0, stride: 1.4, stomp: 3, expr: t < tk + 0.6 ? "stern" : "shock" }, -0.25, 0, -8.4);
      // ball: on the spot, then a slow arc into the top corner, then down the net
      let bp: V3 = [0, 0.12, -9];
      if (t >= tk && t < tb) { const k = (t - tk) / (tb - tk); bp = [lerp(0, -2.5, k), 0.12 + 1.9 * Math.sin(k * Math.PI * 0.55) + 0.2 * k, lerp(-9, -21.2, k)]; }
      else if (t >= tb) { const k = clamp01((t - tb) / 0.8); bp = [-2.5, lerp(2.1, 0.12, k * k), -21.3]; }
      S.fx("ball", 140, 140, ball, ...bp, 0.24, 0.24, { rot: t * 2 });
      // keeper: waits, then sneezes the wrong way
      const sneeze = t >= ts;
      S.person("keeper", KEEPER, { mode: "stand", expr: sneeze ? (t < ts + 0.5 ? "pained" : "dazed") : "neutral", headTilt: sneeze ? 14 * Math.exp(-(t - ts) * 2) : -4, tilt: sneeze ? -6 : 0, facing: 1 }, 0.6, 0, -19.4);
      if (on(t, ts, ts + 1.1)) { const s = pop(t, ts, 0.2); S.fx("achoo", 600, 260, (p) => burstWord(p, "ACHOO!"), 0.1, 2.85, -19.0, 1.5 * s, 0.65 * s, { glow: true }); }
      // the seagull: flies through the back of the net and out over the keeper
      if (t >= tg - 0.4) {
        const k = clamp01((t - (tg - 0.4)) / 1.9);
        const p = k < 0.5 ? l3([-1.6, 1.8, -24.5], [0.0, 2.0, -20.4], k / 0.5) : l3([0.0, 2.0, -20.4], [1.6, 2.6, -11.5], (k - 0.5) / 0.5);
        S.gull({ pose: "fly", flap: flap(t) }, p[0], p[1] - 0.45, p[2], 0.95, { mirror: true });
      }
      [-1.6, 1.4].forEach((x, i) => S.gull({ look: 1 }, x, 2.5, -20, 0.55, { mirror: i === 1 }));
    },
  },
  // 2d: the photo itself, framed. "One frame."
  {
    name: "photo", t0: w(43) - L, set: "studio", light: "studio", studio: "#3a3470", dof: 6,
    cam: keys([[w(43) - L, C([0, 1.5, 4.2], [0, 1.5, -1], 32)], [w(43), C([0, 1.5, 2.2], [0, 1.5, -1], 32), 0.45]]),
    stage: (S, t) => {
      S.fx("print", 520, 420, (p) => photoPrint(p, true), 0, 1.5, -1, 0.9, 0.73, { face: 0, glow: true });
      if (t > w(44) - L) [[-0.42, 1.92], [0.4, 1.12], [0.38, 1.9]].forEach(([x, y], i) => { const s = 0.3 * pop(t, w(44) - L + i * 0.06); S.fx("spark" + ((t * 6) | 0) % 3, 300, 300, (p) => sparkle(p, ((t * 6) | 0) % 3 / 3), x, y, -0.9, s, s, { glow: true }); });
    },
  },
  // 3a: three likes. Dave at his desk at night, the post on his phone. His face falls.
  {
    name: "likes", t0: w(45) - L, set: "bed", light: "night", dof: 8, focus: () => [0.15, 1.0, -2.2], lid: () => 0,
    cam: creep(w(45), w(50), C([0, 1.2, 0.6], [0.02, 1.12, -2.4], 32), C([0, 1.18, 0.0], [0.02, 1.12, -2.4], 31)),
    stage: (S, t) => {
      const likes = t < 16.0 ? 0 : t < 16.27 ? 1 : t < w(48) - L ? 2 : 3;
      S.person("dave", DAVE, { mode: "sit", prop: "hold", expr: t < w(49) - L ? "relief" : "nervous" }, 0, 0.33, -2.62, { blob: false });
      S.fx("post" + likes, 600, 1100, (p) => phonePost(p, likes), 0.2, 0.9, -2.05, 0.24, 0.44, { glow: true, face: "cam", rot: -0.12 });
      for (const [tt, x] of [[16.0, 0.08], [16.27, 0.34], [w(48) - L, 0.2]] as const)
        if (on(t, tt, tt + 0.6)) { const s = 0.16 * pop(t, tt, 0.15), up = (t - tt) * 0.3; S.fx("heart", 220, 220, heartPop, x, 1.12 + up, -2.0, s, s, { glow: true }); }
    },
  },
  // 3b: His mum.
  {
    name: "mum", t0: w(50) - L, set: "lounge", light: "indoor", dof: 10,
    cam: creep(w(50), w(52), C([0.6, 1.45, 1.6], [0, 1.35, -1.4], 34), C([0.5, 1.45, 1.2], [0, 1.37, -1.4], 33)),
    stage: (S, t) => {
      S.person("mum", MUM, { mode: "stand", prop: "phone", expr: "grin" }, 0, 0, -1.4);
      if (on(t, w(51) - L, w(51) + 0.6)) { const s = 0.2 * pop(t, w(51) - L, 0.15); S.fx("heart", 220, 220, heartPop, 0.32, 1.6 + (t - w(51)) * 0.3, -1.25, s, s, { glow: true }); }
    },
  },
  // 3c: His mum's second account (two phones)
  {
    name: "mum2", t0: w(52) - L, set: "lounge", light: "indoor", dof: 10,
    cam: creep(w(52), w(56), C([-0.75, 1.42, 1.3], [0, 1.3, -1.4], 32), C([-0.6, 1.42, 0.95], [0, 1.32, -1.4], 31)),
    stage: (S, t) => {
      S.person("mum", MUM, { mode: "stand", prop: "hold", expr: "relief_open" }, 0, 0, -1.4);
      const [x, z] = toward(0, -1.4, S.cam, 0.2);
      S.fx("ph1", 280, 180, (p) => smallPhone(p), x - 0.16, 1.02, z, 0.3, 0.19, { glow: true, face: "cam" });
      S.fx("ph2", 280, 180, (p) => smallPhone(p, "#ffd0e0"), x + 0.16, 1.02, z, 0.3, 0.19, { glow: true, face: "cam" });
      if (on(t, w(55) - L, w(55) + 0.6)) { const s = 0.18 * pop(t, w(55) - L, 0.15); S.fx("heart", 220, 220, heartPop, x + 0.2, 1.4 + (t - w(55)) * 0.3, z, s, s, { glow: true }); }
    },
  },
  // 3d: a bot selling sunglasses
  {
    name: "bot", t0: w(56) - L, set: "studio", light: "studio", studio: "#f7c6d9", dof: 6,
    cam: creep(w(56), w(61), C([0, 0.85, 2.3], [0, 0.62, -1], 34), C([0, 0.8, 1.6], [0, 0.62, -1], 33)),
    stage: (S, t) => {
      S.add({ key: "bot" + (((t * 10) | 0) % 6), cw: 380, ch: 380, draw: (p) => bot(p, ((t * 10) | 0) / 10), x: 0, y: 0.02 + 0.03 * Math.abs(Math.sin(t * 5)), z: -1, w: 1.15, h: 1.15, lit: true, anchor: "bottom", face: "cam", blob: true });
      if (on(t, w(60) - L, w(61))) { const s = 0.35 * pop(t, w(60) - L, 0.15); S.fx("spk", 300, 300, (p) => sparkle(p, 0.5), 0.55, 1.15, -0.9, s, s, { glow: true }); }
    },
  },
  // 4a: So he messaged the team (typing at the desk)
  {
    name: "typing", t0: w(61) - L, set: "bed", light: "night", dof: 8, lid: () => 1.75,
    cam: creep(w(61), w(66), C([0.9, 1.25, 0.6], [0, 1.0, -2.2], 34), C([0.6, 1.22, 0.1], [0, 1.02, -2.2], 33)),
    stage: (S, t) => {
      S.person("dave", DAVE, { mode: "sit", prop: "hold", expr: "relief", headTilt: 3 * Math.sin(t * 6), look: 0.5 }, 0, 0.33, -2.62, { blob: false });
      S.fx("typing" + (((t * 8) | 0) % 6), 600, 200, (p) => typing(p, (((t * 8) | 0) % 6) / 8 * 6), 0.1, 1.62, -1.9, 0.42, 0.14, { glow: true });
    },
  },
  // 4b: "Seventy dollars for the photo." (the chat)
  {
    name: "chat1", t0: w(66) - L, set: "bed", light: "night", dof: 18, focus: () => [0, 1.2, -1.2], lid: () => 1.75,
    cam: creep(w(66), w(71), C([0, 1.2, 0.75], [0, 1.2, -1.2], 36), C([0, 1.2, 0.5], [0, 1.2, -1.2], 36)),
    stage: (S, t) => {
      const sent = t >= w(66) - L;
      S.fx("chat-a" + sent, 600, 1100, (p) => phoneChat(p, sent ? [[true, "Hi! $70 for the photo?"]] : [], false), 0, 1.2, -1.2, 0.55, 1.0, { glow: true, face: 0 });
    },
  },
  // 4c: the captain on the sofa, always on his phone
  {
    name: "captain-sofa", t0: w(71) - L, set: "lounge", light: "indoor", dof: 10,
    cam: creep(w(71), w(74), C([0.7, 1.0, 0.9], [0, 0.85, -2.15], 36), C([0.55, 1.0, 0.45], [0, 0.87, -2.15], 35)),
    stage: (S) => S.person("captain", CAPTAIN, { mode: "sit", prop: "phone", expr: "neutral", headTilt: 8, look: 0.4 }, 0, 0.28, -2.15, { blob: false }),
  },
  // 4d: "Seen."
  {
    name: "seen", t0: w(74) - L, set: "bed", light: "night", dof: 18, focus: () => [0, 1.2, -1.2], lid: () => 1.75,
    cam: creep(w(74), w(75), C([0, 1.2, 0.5], [0, 1.2, -1.2], 36), C([0, 1.2, 0.2], [0, 1.15, -1.2], 36)),
    stage: (S) => S.fx("chat-seen", 600, 1100, (p) => phoneChat(p, [[true, "Hi! $70 for the photo?"]], true), 0, 1.2, -1.2, 0.55, 1.0, { glow: true, face: 0 }),
  },
  // 5: four days later: calendar flips, two pings, the laptop closes slowly
  {
    name: "exposure", t0: w(75) - L, set: "bed", light: "night", dof: 6,
    lid: (t) => 1.75 * (1 - sine((t - 28.95) / 0.85)),
    cam: creep(w(75), w(94), C([0.15, 1.32, 1.5], [0, 1.3, -2.4], 38), C([0.08, 1.3, 0.6], [0, 1.3, -2.4], 36)),
    stage: (S, t) => {
      const day = Math.min(16, 12 + Math.max(0, Math.floor((t - w(75)) / 0.14)));
      S.fx("cal" + day, 320, 360, (p) => calendar(p, "OCT", day), -0.4, 1.9, -2.96, 0.36, 0.4, { face: 0 });
      const ex = w(78) - L, gb = w(85) - L, closing = t > 28.95;
      const twitch = on(t, w(83) - L, w(83) + 0.4) ? 7 * ((Math.round(t * 30) % 2) * 2 - 1) : 0;
      S.person("dave", DAVE, { mode: "sit", prop: "hold", expr: t < w(83) - L ? "relief" : t < gb ? "nervous" : closing ? "neutral" : "stern", headTilt: twitch }, 0, 0.33, -2.62, { blob: false });
      if (t >= ex) { const s = pop(t, ex, 0.2); S.fx("b1", 760, 300, (p) => bubble(p, ["Can you do it", "for exposure?"]), 0.14, 1.66, -2.0, 0.5 * s, 0.2 * s, { glow: true }); }
      if (t >= gb) { const s = pop(t, gb, 0.2); S.fx("b2", 760, 300, (p) => bubble(p, ["...for half a", "garlic bread?"]), -0.12, 1.9, -1.95, 0.5 * s, 0.2 * s, { glow: true }); }
    },
  },
  // 6: the doorstep. The captain pays him. With the seagull.
  {
    name: "doorstep", t0: w(94) - L, set: "door", light: "day", dof: 6,
    cam: creep(w(94), w(102), C([-0.2, 1.35, 4.0], [0.4, 1.15, -1.4], 40), C([-0.1, 1.35, 3.3], [0.35, 1.15, -1.4], 39)),
    stage: (S, t) => {
      const give = w(99) - L, gone = t - (give + 0.4);
      S.person("dave", DAVE, { mode: "stand", prop: t < give ? null : "hug", expr: t < give ? "relief" : "neutral", headTilt: t < give ? 0 : 6 }, -0.1, 0.12, -2.0);
      if (t < give) {
        S.person("captain", CAPTAIN, { mode: "stand", prop: "hug", expr: "neutral", headTilt: 10 }, 0.85, 0, -0.9);
        gullHeld(S, 0.85, -0.9, S.cam, { look: -1 }, 0.8);
      } else {
        S.person("captain", CAPTAIN, { mode: gone > 0 ? "stroll" : "stand", phase: Math.max(0, gone) * 1.2, prop: "phone", expr: "neutral", headTilt: 10 }, 0.85 + Math.max(0, gone) * 1.3, 0, -0.9 + Math.max(0, gone) * 0.3);
        gullHeld(S, -0.1, -2.0, S.cam, { look: -1 }, 0.8, 0.7);
      }
    },
  },
  // 7: the seagull eats the lens cap, the memory card, then the photo
  {
    name: "gulps", t0: w(102) - L, set: "bed", light: "night", dof: 12, focus: () => [0.25, 1.1, -1.7], lid: () => 0,
    cam: creep(w(102), w(115), C([0.4, 1.22, 1.1], [0.4, 1.08, -1.7], 34), C([0.4, 1.2, 0.75], [0.4, 1.08, -1.7], 33)),
    stage: (S, t) => {
      const gx = 0.22, gy = 0.78, gz = -1.72, sz = 0.72;
      const beak: V3 = [gx - sz / 2 + 0.93 * sz, gy - sz / 15 + 0.6 * sz, gz + 0.02];
      const items: [number, string, number, number, (p: import("../bridge/toon").Pen) => void, number, number][] = [
        [w(107), "cap", 200, 200, lensCap, 0.11, 0.11], [w(111), "card", 200, 260, memCard, 0.08, 0.1], [w(114), "print", 520, 420, (p) => photoPrint(p), 0.2, 0.16],
      ];
      let gulp = 0, open = 0;
      items.forEach(([te, key, cw, ch, d, iw, ih], i) => {
        const a = te - 0.45, b = te - 0.12;
        const rest: V3 = [0.56 + i * 0.1, 0.79 + ih / 2, -1.6 + i * 0.05];
        if (t < a) S.fx(key, cw, ch, d, ...rest, iw, ih, { face: "cam" });
        else if (t < b) { const k = sine((t - a) / (b - a)); S.fx(key, cw, ch, d, ...l3(rest, beak, k), iw, ih, { face: "cam", rot: k * 0.8 }); }
        if (on(t, a - 0.05, b + 0.02)) open = 1;
        if (on(t, b, b + 0.6)) gulp = (t - b) / 0.6;
      });
      S.gull({ gulp, open, look: t > w(114) ? 2 : 0 }, gx, gy, gz, sz);
      S.person("dave", DAVE, { mode: "sit", expr: t < w(107) ? "neutral" : t < w(114) ? "nervous" : "shock" }, -0.45, 0.33, -2.62, { blob: false });
    },
  },
  // 8a: "Luckily, Dave had a backup." Hope.
  {
    name: "backup", t0: w(115) - L, set: "bed", light: "night", dof: 6,
    cam: creep(w(115), w(120), C([0.75, 1.5, 3.0], [1.15, 1.45, -0.55], 38), C([0.8, 1.5, 2.5], [1.15, 1.48, -0.55], 37)),
    stage: (S, t) => {
      S.person("dave", DAVE, { mode: "stand", expr: t < w(119) - L ? "smile" : "relief_open", look: 0.6 }, 1.0, 0, -0.6);
      if (t >= w(119) - L) { const s = pop(t, w(119) - L, 0.2); S.fx("thought", 700, 560, thoughtDrive, 1.45, 2.05, -0.45, 0.6 * s, 0.48 * s, { glow: true }); }
    },
  },
  // 8b: smash cut: the drawer is empty except a feather
  {
    name: "drawer", t0: w(120) - L, set: "bed", light: "night",
    cam: creep(w(120), w(127), C([1.6, 2.0, 1.05], [1.6, 0.56, 0.6], 40), C([1.6, 1.8, 0.95], [1.6, 0.56, 0.6], 38)),
    stage: (S) => S.fx("feather", 200, 300, feather, 1.62, 0.585, 0.55, 0.14, 0.21, { face: "flat", rot: 0.5 }),
  },
  // 9a: "Here's the problem. Dave's work lived in his DMs." A giant phone; Dave tiny beside it.
  {
    name: "dms", t0: w(127) - L, set: "studio", light: "studio", studio: "#bcd3e8", dof: 4,
    cam: keys([[w(127) - L, C([-0.3, 0.7, 3.2], [-0.1, 1.2, -1], 40)], [w(130) - L, C([0.1, 1.0, 2.4], [0.2, 1.35, -1], 38), 1.2], [w(135) - L, C([0.3, 1.45, 1.3], [0.3, 1.5, -1.2], 36), 0.6]]),
    stage: (S, t) => {
      S.fx("dms", 600, 1100, phoneDMs, 0.3, 1.18, -1.2, 1.25, 2.29, { face: 0, glow: true });
      S.person("dave", DAVE, { mode: "stand", expr: "nervous", headTilt: -8, look: 0.8 }, -0.55, 0, -0.7, { scale: 0.55 });
      void t;
    },
  },
  // 9b: a bakery inside a wardrobe. Great bread. Nobody knows it's there: the doors swing shut.
  {
    name: "wardrobe", t0: w(136) - L, set: "bed", light: "night", dof: 6, focus: () => [-2.8, 1.1, -2.7],
    doors: (t) => 1.9 * (1 - glide((t - (w(149) - L - 0.12)) / 0.28)),
    cam: creep(w(136), w(146), C([-1.2, 1.4, 1.2], [-2.8, 1.15, -2.6], 40), C([-2.5, 1.22, -0.8], [-2.8, 1.1, -2.7], 34)),
    stage: (S, t) => {
      if (t < w(149)) S.person("baker", BAKER, { mode: "stand", expr: "grin", wave: Math.sin(t * 9) }, -2.8, 0.32, -2.6, { scale: 0.42 });
      if (on(t, w(144) - L, w(146))) { const s = 0.16 * pop(t, w(144) - L, 0.15); S.fx("spk", 300, 300, (p) => sparkle(p, 0.5), -2.55, 1.45, -2.7, s, s, { glow: true }); }
    },
  },
  // 10: Outtakes is the shop window. Clients search, book, pay. No "seen". No garlic bread. No birds.
  {
    name: "shop", t0: w(150) - L, set: "street", light: "day",
    cam: keys([[w(150) - L, C([0, 1.7, 6.5], [0, 2.1, -4.3], 44)], [w(150) - L, C([0, 1.55, 3.4], [0, 1.85, -4.3], 42), 1.6]]),
    stage: (S, t) => {
      const st = t < w(159) - L ? 0 : t < w(163) - L ? 1 : 2;
      S.fx("page" + st, 900, 1300, (p) => outtakesPage(p, st), 0, 1.85, -4.45, 1.8, 2.6, { face: 0, glow: true });
      const arrive = (x0: number, x1: number, d: number) => lerp(x0, x1, sine((t - (w(155) - L - 0.6)) / d));
      const walking = (d: number) => t < w(155) - L - 0.6 + d && t > w(155) - L - 0.6;
      S.person("c0", CLIENT(0), { mode: walking(1.2) ? "stroll" : "stand", phase: t * 1.6, expr: st === 2 ? "grin" : "smile", wave: on(t, w(159) - L, w(159) + 0.5) ? 1 : undefined, facing: 1 }, arrive(-4.5, -0.75, 1.2), 0, -2.5);
      S.person("c1", CLIENT(1), { mode: walking(1.4) ? "stroll" : "stand", phase: t * 1.6 + 0.3, expr: st === 2 ? "grin" : "smile", facing: -1 }, arrive(4.5, 0.8, 1.4), 0, -2.7);
      const stick = (i: number, what: "seen" | "bread", x: number, ta: number) => { if (t >= ta) { const s = 0.62 * pop(t, ta, 0.2); S.fx("no" + what, 400, 400, (p) => noSticker(p, what), x, 2.7 + 0.06 * i, -3.6, s, s, { glow: true, rot: (i ? -1 : 1) * 0.15 }); } };
      stick(0, "seen", -2.0, w(166) - L); stick(1, "bread", 2.0, w(168) - L);
      // "No birds": a seagull flies in and bonks off the window
      const tb = w(171) - L, a = tb - 0.5;
      if (t >= a) {
        if (t < tb) { const k = (t - a) / 0.5; S.gull({ pose: "fly", flap: flap(t) }, lerp(4.5, 0.5, k), lerp(2.6, 2.0, k), lerp(-1.0, -4.0, k), 0.9, { mirror: true }); }
        else { const k = clamp01((t - tb) / 0.45); S.gull({ pose: "stand", blink: 1 }, 0.5 + k * 0.3, Math.max(0, 2.0 - 2.0 * k * k), -3.9 + 0.3 * k, 0.75, { mirror: true, rot: k * 2.6 });
          if (t > tb + 0.1) S.fx("stars" + ((t * 10) | 0) % 5, 420, 210, (p) => fxStars(p, (((t * 10) | 0) % 5) / 5), 0.75, Math.max(0.6, 2.4 - 2 * k * k), -3.7, 0.6, 0.3, { glow: true }); }
      }
    },
  },
  // 11a: Dave signed up. So did the seagull.
  {
    name: "signup", t0: w(172) - L, set: "street", light: "day", dof: 8,
    cam: creep(w(172), w(179), C([0, 1.25, 2.8], [0, 1.05, -2.1], 42), C([0, 1.25, 2.3], [0, 1.05, -2.1], 41)),
    stage: (S, t) => {
      const g = w(175) - L;
      S.person("dave", DAVE, { mode: "stand", prop: "phone", expr: t < g ? "grin" : "neutral", headTilt: t < g ? 0 : 5 }, -0.42, 0, -2.2);
      const [x, z] = toward(-0.42, -2.2, S.cam, 0.25);
      S.fx("welcome", 900, 1300, (p) => signedUp(p, "dave"), x + 0.12, 1.62, z, 0.22, 0.32, { glow: true, face: "cam" });
      if (t >= g) { const s = pop(t, g, 0.2); S.gull({ lanyard: true, look: 2 }, 0.45, 0, -2.0, 0.85 * s, { mirror: true, blob: true }); }
    },
  },
  // 11b: the seagull's first upload won Shot of the Week
  {
    name: "sotw", t0: w(179) - L, set: "studio", light: "studio", studio: "#f0ebe4", dof: 8,
    cam: creep(w(179), w(188), C([0.1, 1.0, 3.4], [0.1, 0.75, -1], 36), C([0.1, 0.98, 2.8], [0.1, 0.75, -1], 35)),
    stage: (S, t) => {
      S.gull({ strap: true, look: 0 }, -0.3, 0.0, -1, 0.95, { blob: true });
      S.fx("camprop", 300, 200, camProp, 0.0, 0.42, -0.9, 0.3, 0.2, { face: "cam", rot: -0.3 });
      const tt = w(184) - L;
      if (t >= tt - 0.15) { const k = clamp01((t - (tt - 0.15)) / 0.15); S.fx("trophy", 360, 440, trophy, 0.48, lerp(3, 0.34, k * k), -0.8, 0.5, 0.62, { face: "cam" }); }
      if (on(t, tt, tt + 0.7)) { const s = 0.3 * pop(t, tt, 0.15); S.fx("spk", 300, 300, (p) => sparkle(p, 0.5), 0.7, 0.9, -0.7, s, s, { glow: true }); }
    },
  },
  // 11c: fully booked until March
  {
    name: "booked", t0: w(188) - L, set: "studio", light: "studio", studio: "#f0ebe4", dof: 4,
    cam: creep(w(188), w(194), C([0, 1.4, 2.6], [0, 1.4, -2], 40), C([0, 1.4, 2.0], [0, 1.4, -2], 38)),
    stage: (S, t) => {
      ["JAN", "FEB", "MAR"].forEach((m, i) => {
        const b = t >= w(191) - L + i * 0.15, big = m === "MAR" && t >= w(193) - L ? 1.15 : 1;
        S.fx("cal-" + m + b, 320, 360, (p) => calendar(p, m, null, b), (i - 1) * 0.18, 2.1 - i * 0.7, -2 + i * 0.02, 0.56 * big, 0.63 * big, { face: 0 });
      });
    },
  },
  // 11d: Dave is its assistant (carrying the bags)
  {
    name: "assistant", t0: w(194) - L, set: "street", light: "day", dof: 6,
    cam: (t) => { const dx = -1.4 + (t - (w(194) - L)) * 1.0; return C([dx + 0.45, 1.2, 2.6], [dx + 0.45, 0.95, -1.6], 40); },
    stage: (S, t) => {
      const dx = -1.4 + (t - (w(194) - L)) * 1.0;
      S.person("dave", DAVE, { mode: "stroll", phase: t * 1.7, prop: "hug", expr: "pained" }, dx, 0, -1.6);
      const [x, z] = toward(dx, -1.6, S.cam, 0.22);
      ["#c25a7a", "#3a6f9a", "#e8b462"].forEach((c, i) => S.fx("case" + i, 300, 300, (p) => suitcase(p, c), x + (i - 1) * 0.04, 0.72 + i * 0.22, z + 0.01 * i, 0.34 - i * 0.04, 0.34 - i * 0.04, { face: "cam", rot: (i - 1) * 0.08 }));
      S.gull({ lanyard: true, look: 0 }, dx + 0.95, 0.02 * Math.abs(Math.sin(t * 9)), -1.5, 0.8, { blob: true });
    },
  },
  // 12: He sent the seagull an invoice. (long pause) "Seen."
  {
    name: "invoice", t0: w(198) - L, set: "bed", light: "night", dof: 10, focus: () => [0.1, 1.1, -1.6], lid: () => 0,
    cam: creep(w(198), VOICE_END, C([-0.12, 1.25, 2.3], [-0.14, 1.1, -1.4], 40), C([-0.1, 1.22, 1.7], [-0.12, 1.1, -1.45], 38)),
    stage: (S, t) => {
      const seen = w(204) - L;
      S.person("dave", DAVE, { mode: "stand", prop: "hold", expr: t < 62.4 ? "smile" : "neutral", look: 0.8 }, -0.5, 0, -1.0, { blink: t < seen - 0.3 });
      const k = sine((t - 60.6) / 0.9);
      S.fx("invoice", 360, 460, invoice, lerp(-0.28, -0.05, k), lerp(1.08, 1.02, k), lerp(-0.9, -1.45, k), 0.2, 0.26, { face: "cam", rot: lerp(-0.1, 0.12, k) });
      const blink = on(t, seen, seen + 4 / 30) ? [0.5, 1, 1, 0.5][Math.min(3, Math.floor((t - seen) * 30))] : 0;
      S.gull({ look: t < seen ? -1 : t < seen + 0.3 ? -1 : 2, blink }, 0.22, 0.78, -1.72, 0.66, { mirror: true });
    },
  },
];
SHOTS.forEach((s, i) => { if (i && s.t0 <= SHOTS[i - 1].t0) throw new Error(`shot ${s.name} starts before ${SHOTS[i - 1].name}`); });

export const shotAt = (t: number) => { let i = 0; while (i + 1 < SHOTS.length && t >= SHOTS[i + 1].t0) i++; return SHOTS[i]; };
export const shotEnd = (s: Shot) => { const i = SHOTS.indexOf(s); return i + 1 < SHOTS.length ? SHOTS[i + 1].t0 : VOICE_END; };

// impacts: the frame offset flips sign every frame and decays over 7 frames
export const KICKS: [number, number][] = [[w(29) - L, 0.5], [w(107) - 0.12, 1], [w(111) - 0.12, 1], [w(114) - 0.12, 1.4], [w(120) - L, 1.2],
  [w(149) - L + 0.16, 1.3], [w(171) - L, 1.6], [w(184) - L, 0.9]];
export const kickAt = (t: number) => {
  let a = 0;
  for (const [t0, g] of KICKS) { const n = Math.floor((t - t0) * FPS + 1e-6); if (n >= 0 && n < 7) a += g * (n % 2 ? -1 : 1) * (1 - n / 7) ** 1.5; }
  return a;
};
/** white flashes (start, frames): the hook's shutter and "One frame." */
export const FLASHES: [number, number][] = [[w(5) - L, 4], [w(43) - L, 3]];
