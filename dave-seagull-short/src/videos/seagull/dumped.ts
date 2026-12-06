// Episode 2, "Dave Gets Dumped": 17 shots locked to voice/ep2 (words-dumped.json). Same world and cast as the
// seagull film, plus Mel (the ex), her new boyfriend, a mynah and HDB blocks behind the pitch.
// Every reaction lands 2 frames before its word (L). Coordinates are local to each shot's set (sets.ts).
import WORDS from "./words-dumped.json";
import { Stage, DAVE, MEL, BF, RED, BLUE, CLIENT } from "./stage";
import { FrontOpts, Expr } from "../bridge/toon";
import { outtakesPage, trophy, heartPop, sparkle, bubble, smallPhone, phoneChat2, bookingToast, paidStamp, placeSign, bootCard } from "./art";
import { FPS, Shot, C, creep, keys, pop, on, flap, sine, lerp, l3, clamp01, makeFilm, Word } from "./kit";

const W = WORDS as Word[];
const w = (i: number) => W[i].s;
const L = 2 / FPS;
const VOICE_END = 30.45;

const BREAKUP: [boolean, string][] = [[false, "it's over."], [false, "@bye"]];
const HEY: [boolean, string] = [false, "hey... you free saturday?"];
const MATCH: [boolean, string] = [false, "my new boyfriend has a match. can you shoot it?"];
const desk = (S: Stage, expr: Expr, more: FrontOpts = {}) =>
  S.person("dave", DAVE, { mode: "sit", prop: "hold", expr, ...more }, 0, 0.33, -2.62, { blob: false });
const chat = (key: string, msgs: [boolean, string][], dots = -1) => (S: Stage) =>
  S.fx("chat|" + key, 600, 1100, (p) => phoneChat2(p, msgs, "Mel", "#e46a9a", dots), 0, 1.2, -1.2, 0.55, 1.0, { glow: true, face: 0 });
/** players jogging across the far side of the pitch (x drifts with time) */
const joggers = (S: Stage, t: number, z0: number, x0: number, dir: number) => {
  for (let i = 0; i < 5; i++) {
    const x = x0 + dir * ((t * 2.2 + i * 2.7) % 14) - dir * 7, z = z0 - (i % 3) * 3.2;
    S.person("p" + i, i % 2 ? BLUE(i) : RED(i), { mode: "stroll", phase: t * 2.4 + i * 0.3, facing: dir > 0 ? 1 : -1 }, x, 0, z);
  }
};

const SHOTS: Shot[] = [
  // 1: the hook. Night, Dave at his desk, phone in hand, happy. "dumps" -> his face drops.
  {
    name: "dumped", t0: 0, set: "bed", light: "night", dof: 8, focus: () => [0.05, 1.1, -2.4], lid: () => 0,
    cam: creep(0, w(4), C([0, 1.2, 0.5], [0.02, 1.12, -2.4], 32), C([0, 1.18, -0.3], [0.02, 1.14, -2.4], 30)),
    stage: (S, t) => {
      const hit = w(2) - L;
      desk(S, t < hit ? "smile" : "shock", { headTilt: t < hit ? 4 : 0 });
      S.fx("ph", 280, 180, (p) => smallPhone(p, t < hit ? "#ffd0e0" : "#9fe7ff"), 0.08, 0.86, -2.0, 0.24, 0.155, { glow: true, face: "cam", rot: -0.15 });
      if (t < hit) { const s = 0.12 * pop(t, 0.1, 0.2); S.fx("heart", 220, 220, heartPop, 0.16, 1.62 + 0.04 * Math.sin(t * 4), -2.3, s, s, { glow: true }); }
    },
  },
  // 2: the chat. "it's over." Then the sticker lands.
  {
    name: "chat", t0: w(4) - L, set: "bed", light: "night", dof: 18, focus: () => [0, 1.2, -1.2], lid: () => 1.75,
    cam: creep(w(4), w(9), C([0, 1.2, 0.8], [0, 1.2, -1.2], 36), C([0, 1.1, 0.45], [0, 1.08, -1.2], 36)),
    stage: (S, t) => chat(t < w(8) - L ? "a" : "b", t < w(8) - L ? BREAKUP.slice(0, 1) : BREAKUP)(S),
  },
  // 3: "So you buy a camera." Studio, Dave raises the camera: flash.
  {
    name: "camera", t0: w(9) - L, set: "studio", light: "studio2", studio: "#ffd36b", dof: 6,
    cam: keys([[w(9) - L, C([0, 1.3, 3.4], [0, 1.15, -1], 38)], [w(13) - L, C([0, 1.4, 2.3], [0, 1.3, -1], 36), 0.35]]),
    stage: (S, t) => {
      const up = w(13) - L;
      S.person("dave", DAVE, { mode: "stand", prop: t < up ? "hold" : "camera", expr: t < up ? "pained" : "stern" }, 0, 0, -1);
      if (on(t, up, up + 0.8)) [[-0.5, 1.9], [0.5, 1.6], [0.45, 2.1]].forEach(([x, y], i) => { const s = 0.3 * pop(t, up + i * 0.05); S.fx("spk" + i, 300, 300, (p) => sparkle(p, i / 3), x, y, -0.8, s, s, { glow: true }); });
    },
  },
  // 4a: Sunday matches. Dave on the touchline, HDB blocks behind. "Bishan" sign.
  {
    name: "bishan", t0: w(14) - L, set: "pitch", light: "day", dof: 6, focus: () => [16.6, 1.4, -12.2],
    cam: creep(w(14), w(22), C([18.3, 1.3, -6.6], [16.0, 1.75, -13.4], 40), C([18.0, 1.35, -7.4], [15.9, 1.8, -13.4], 38)),
    stage: (S, t) => {
      S.person("dave", DAVE, { mode: "stand", prop: "camera", expr: "stern", facing: -1 }, 16.6, 0, -12.2);
      joggers(S, t, -24, 12, -1);
      if (t >= w(20) - L) { const s = pop(t, w(20) - L, 0.22); S.fx("sign-bishan", 300, 360, (p) => placeSign(p, "BISHAN"), 15.4, 2.1, -13.6, 0.75 * s, 0.9 * s, { face: "cam" }); }
    },
  },
  // 4b: whip to another pitch. "Jurong."
  {
    name: "jurong", t0: w(22) - L, set: "pitch", light: "day", dof: 6, focus: () => [18.3, 1.4, -13.5],
    cam: creep(w(22), w(23), C([16.6, 1.3, -8.9], [18.9, 1.7, -14.6], 38), C([16.8, 1.32, -9.4], [18.9, 1.72, -14.6], 37)),
    stage: (S, t) => {
      S.person("dave", DAVE, { mode: "stand", prop: "camera", expr: "stern", facing: 1 }, 18.3, 0, -13.5);
      joggers(S, t, -26, 24, 1);
      const s = pop(t, w(22) - L, 0.22);
      S.fx("sign-jurong", 300, 360, (p) => placeSign(p, "JURONG", "#c25a7a"), 19.4, 2.1, -14.6, 0.75 * s, 0.9 * s, { face: "cam" });
    },
  },
  // 5: "Everyone asks: Can send?" The team crowds Dave, phones out; a bubble each.
  {
    name: "cansend", t0: w(23) - L, set: "pitch", light: "day", dof: 8, focus: () => [10, 1.3, -10.6],
    cam: creep(w(23), w(27), C([10, 1.55, -4.2], [10, 1.45, -11], 44), C([10, 1.55, -4.8], [10, 1.5, -11], 42)),
    stage: (S, t) => {
      S.person("dave", DAVE, { mode: "stand", prop: "camera", expr: t < w(25) - L ? "smile" : "grin" }, 10, 0, -10);
      const crowd: [number, number][] = [[8.85, -10.7], [11.15, -10.6], [9.4, -11.6], [10.6, -11.7], [8.3, -12.2], [11.8, -12.3]];
      crowd.forEach(([x, z], i) => S.person("p" + i, i % 2 ? BLUE(i) : RED(i), { mode: "stand", prop: "phone", expr: "smile", facing: x < 10 ? 1 : -1 }, x, 0, z));
      crowd.forEach(([x, z], i) => {
        const ta = w(25) - L + i * 0.12;
        if (t >= ta) { const s = pop(t, ta, 0.18); S.fx("cansend", 760, 300, (p) => bubble(p, ["Can send?"]), 10 + (x - 10) * 0.55, 1.95 + (i % 3) * 0.3, z + 0.4, 0.85 * s, 0.34 * s, { glow: true, rot: (i % 2 ? -1 : 1) * 0.06 }); }
      });
    },
  },
  // 6: "Nobody pays." They all wander off. Dave alone. A mynah watches.
  {
    name: "nobody", t0: w(27) - L, set: "pitch", light: "day", dof: 4,
    cam: creep(w(27), w(29), C([10, 1.5, -4.6], [10, 1.25, -10.6], 40), C([10, 2.6, -1.8], [10, 1.0, -10.6], 44)),
    stage: (S, t) => {
      const go = Math.max(0, t - (w(27) - L));
      S.person("dave", DAVE, { mode: "stand", prop: "camera", expr: t < w(28) - L ? "nervous" : "pained" }, 10, 0, -10);
      const crowd: [number, number][] = [[8.85, -10.7], [11.15, -10.6], [9.4, -11.6], [10.6, -11.7], [8.3, -12.2], [11.8, -12.3]];
      crowd.forEach(([x, z], i) => { const d = x < 10 ? -1 : 1; S.person("p" + i, i % 2 ? BLUE(i) : RED(i), { mode: "stroll", phase: t * 1.8 + i * 0.2, prop: "phone", facing: d > 0 ? 1 : -1 }, x + d * go * 1.6, 0, z - go * 0.5); });
      S.gull({ mynah: true, look: 2 }, 10.7, 0, -9.6, 0.32, { blob: true });
    },
  },
  // 7: "Then you join Outtakes." The shop window: clients search, book, pay securely.
  {
    name: "join", t0: w(29) - L, set: "street", light: "day",
    cam: keys([[w(29) - L, C([0, 1.7, 6.5], [0, 2.1, -4.3], 44)], [w(29) - L, C([0, 1.55, 3.4], [0, 1.85, -4.3], 42), 1.6]]),
    stage: (S, t) => {
      const st = t < w(37) - L ? 0 : t < w(41) - L ? 1 : 2;
      S.fx("page" + st, 900, 1300, (p) => outtakesPage(p, st), 0, 1.85, -4.45, 1.8, 2.6, { face: 0, glow: true });
      const t0 = w(33) - L - 0.5, arrive = (x0: number, x1: number, d: number) => lerp(x0, x1, sine((t - t0) / d));
      const walking = (d: number) => t > t0 && t < t0 + d;
      S.person("c0", CLIENT(0), { mode: walking(1.1) ? "stroll" : "stand", phase: t * 1.6, expr: st === 2 ? "grin" : "smile", wave: on(t, w(37) - L, w(37) + 0.5) ? 1 : undefined, facing: 1 }, arrive(-4.5, -0.75, 1.1), 0, -2.5);
      S.person("c1", CLIENT(1), { mode: walking(1.3) ? "stroll" : "stand", phase: t * 1.6 + 0.3, expr: st === 2 ? "grin" : "smile", facing: -1 }, arrive(4.5, 0.8, 1.3), 0, -2.7);
    },
  },
  // 8: "Twenty bookings." Notifications stack up next to Dave.
  {
    name: "bookings", t0: w(43) - L, set: "studio", light: "studio2", studio: "#bcd3e8", dof: 6,
    cam: creep(w(43), w(45), C([0.15, 1.25, 2.9], [0.15, 1.2, -1], 38), C([0.15, 1.25, 2.5], [0.15, 1.22, -1], 37)),
    stage: (S, t) => {
      const n = Math.max(1, Math.min(20, 1 + Math.floor((t - (w(43) - L)) / 0.05)));
      S.person("dave", DAVE, { mode: "stand", prop: "phone", expr: n < 8 ? "smile" : "grin" }, -0.32, 0, -1);
      for (let k = 0; k < Math.min(n, 6); k++) {
        const id = n - k, y = 1.95 - k * 0.19, s = k === 0 ? pop(t, w(43) - L + (n - 1) * 0.05, 0.1) : 1;
        S.fx("toast" + id, 600, 150, (p) => bookingToast(p, id), 0.5, y, -0.8 + k * 0.001, 0.66 * s, 0.165 * s, { glow: true, face: 0 });
      }
    },
  },
  // 9: "Shot of the Week." The trophy drops in beside Dave.
  {
    name: "sotw", t0: w(45) - L, set: "studio", light: "studio2", studio: "#f0ebe4", dof: 8,
    cam: creep(w(45), w(49), C([0.1, 1.2, 3.2], [0.1, 1.0, -1], 38), C([0.1, 1.2, 2.7], [0.1, 1.02, -1], 37)),
    stage: (S, t) => {
      const tt = w(48) - L;
      S.person("dave", DAVE, { mode: "stand", prop: "camera", expr: t < tt ? "smile" : "grin" }, -0.3, 0, -1);
      if (t >= tt - 0.15) { const k = clamp01((t - (tt - 0.15)) / 0.15); S.fx("trophy", 360, 440, trophy, 0.5, lerp(3, 0.36, k * k), -0.8, 0.52, 0.64, { face: "cam" }); }
      if (on(t, tt, tt + 0.7)) { const s = 0.3 * pop(t, tt, 0.15); S.fx("spk", 300, 300, (p) => sparkle(p, 0.5), 0.75, 0.95, -0.7, s, s, { glow: true }); }
    },
  },
  // 10: "Then she texts." Night. The phone buzzes on the desk.
  {
    name: "texts", t0: w(49) - L, set: "bed", light: "night", dof: 8, focus: () => [0.2, 0.9, -2.0], lid: () => 0,
    cam: creep(w(49), w(52), C([0.35, 1.15, 0.4], [0.1, 1.0, -2.3], 32), C([0.32, 1.12, -0.1], [0.1, 1.0, -2.3], 31)),
    stage: (S, t) => {
      const buzz = t >= w(51) - L;
      desk(S, buzz ? "shock" : "neutral", { look: 0.6, prop: null });
      const jig = buzz ? 0.012 * Math.sin(t * 90) : 0;
      S.fx("ph", 280, 180, (p) => smallPhone(p, buzz ? "#ffd0e0" : "#3a4458"), 0.32 + jig, 0.8, -1.75, 0.28, 0.18, { glow: buzz, face: "flat", rot: 0.3 });
      if (buzz) { const s = 0.12 * pop(t, w(51) - L, 0.15); S.fx("heart", 220, 220, heartPop, 0.34, 0.98 + (t - w(51)) * 0.2, -1.75, s, s, { glow: true }); }
    },
  },
  // 11: "Hey... you free Saturday?"
  {
    name: "hey", t0: w(52) - L - 0.3, set: "bed", light: "night", dof: 18, focus: () => [0, 1.2, -1.2], lid: () => 1.75,
    cam: creep(w(52) - 0.4, w(56), C([0, 1.2, 0.75], [0, 1.2, -1.2], 36), C([0, 1.02, 0.45], [0, 1.0, -1.2], 36)),
    stage: (S, t) => (t < w(52) - L ? chat("dots" + (((t * 10) | 0) % 4), BREAKUP, ((t * 10) | 0) / 10) : chat("hey", [...BREAKUP, HEY]))(S),
  },
  // 12: "Your heart does a backflip."
  {
    name: "backflip", t0: w(56) - L, set: "studio", light: "studio2", studio: "#f7c6d9", dof: 6,
    cam: creep(w(56), w(61), C([0, 1.55, 2.9], [0, 1.6, -1], 38), C([0, 1.55, 2.5], [0, 1.62, -1], 37)),
    stage: (S, t) => {
      S.person("dave", DAVE, { mode: "stand", expr: "grin", headTilt: 3 * Math.sin(t * 5) }, 0, 0, -1);
      const tf = w(60) - L, k = clamp01((t - tf) / 0.5), rise = pop(t, w(56) - L + 0.2, 0.3);
      const y = 1.55 + 0.5 * rise + 0.4 * Math.sin(Math.PI * k);
      S.fx("bigheart", 220, 220, heartPop, 0.02, y, -0.7, 0.42 * rise, 0.42 * rise, { glow: true, rot: -Math.PI * 2 * sine(k) });
      if (on(t, tf + 0.5, tf + 1.0)) { const s = 0.28 * pop(t, tf + 0.5, 0.15); S.fx("spk", 300, 300, (p) => sparkle(p, 0.5), 0.4, y + 0.2, -0.6, s, s, { glow: true }); }
    },
  },
  // 13: "My new boyfriend has a match. Can you shoot it?"
  {
    name: "match", t0: w(61) - L, set: "bed", light: "night", dof: 18, focus: () => [0, 1.2, -1.2], lid: () => 1.75,
    cam: creep(w(61), w(67), C([0, 1.0, 0.6], [0, 1.0, -1.2], 36), C([0, 0.88, 0.4], [0, 0.88, -1.2], 36)),
    stage: (S) => chat("match", [...BREAKUP, HEY, MATCH])(S),
  },
  // 14: Dave's face, holding the grin a beat too long, then flat.
  {
    name: "deadpan", t0: w(67) - L, set: "bed", light: "night", dof: 10, focus: () => [0, 1.5, -2.62], lid: () => 0,
    cam: creep(w(67), w(71), C([0, 1.4, 0.0], [0, 1.36, -2.62], 30), C([0, 1.4, -0.4], [0, 1.38, -2.62], 28)),
    stage: (S, t) => desk(S, t < w(69) ? "grin" : "neutral", { prop: null }),
  },
  // 15: "You charge him full price." The pitch: Mel, the new boyfriend, Dave with the camera. PAID IN FULL.
  {
    name: "price", t0: w(71) - L, set: "pitch", light: "day", dof: 6, focus: () => [4.5, 1.3, -7.3],
    cam: creep(w(71), w(76), C([4.4, 1.4, -1.8], [4.45, 1.25, -7.3], 46), C([4.4, 1.4, -2.4], [4.45, 1.28, -7.3], 44)),
    stage: (S, t) => {
      const st = w(74) - L;
      S.person("bf", BF, { mode: "stand", prop: "phone", expr: t < st ? "smile" : "pained" }, 4.55, 0, -7.4);
      S.person("mel", MEL, { mode: "stand", expr: "smile", facing: 1 }, 3.9, 0, -7.6);
      S.person("dave", DAVE, { mode: "stand", prop: "camera", expr: t < st ? "neutral" : "smile", facing: -1 }, 5.0, 0, -6.6);
      if (t >= st) { const s = pop(t, st, 0.16), big = 1 + 0.6 * (1 - clamp01((t - st) / 0.12)); S.fx("paid", 620, 280, paidStamp, 4.6, 2.15, -6.4, 0.95 * s * big, 0.43 * s * big, { glow: true, rot: -0.12 }); }
    },
  },
  // 16: "The mynah steals his boot." It hops in, grabs the spare boot, flies off. Dave gets the shot.
  {
    name: "mynah", t0: w(76) - L, set: "pitch", light: "day", dof: 8, focus: () => [4.3, 0.5, -7.2],
    cam: creep(w(76), VOICE_END, C([4.4, 0.95, -3.7], [4.35, 0.75, -7.4], 40), C([4.4, 0.95, -4.1], [4.4, 0.8, -7.4], 39)),
    stage: (S, t) => {
      const grab = w(78) - L, shock = w(80) - L;
      S.person("bf", BF, { mode: "stand", expr: t < shock ? "neutral" : "shock", look: t < grab ? 0 : -0.6 }, 4.6, 0, -7.5);
      S.person("mel", MEL, { mode: "stand", expr: t < shock ? "smile" : "laugh", facing: 1 }, 3.8, 0, -7.7);
      if (t < grab) S.fx("boot", 220, 140, bootCard, 4.05, 0.07, -7.05, 0.26, 0.165, { face: "cam" });
      if (t < grab) {
        const k = clamp01((t - (w(76) - L)) / (grab - (w(76) - L) - 0.05));
        S.gull({ mynah: true, look: t > grab - 0.4 ? 2 : 1 }, lerp(3.1, 3.82, k), 0.05 * Math.abs(Math.sin(k * 14)), -7.0, 0.34, { blob: true });
      } else {
        const k = clamp01((t - grab) / 1.3), p = l3([3.82, 0.12, -7.0], [5.6, 1.9, -5.2], sine(k));
        S.gull({ mynah: true, pose: k > 0.05 ? "fly" : "stand", flap: flap(t), boot: true, look: 1 }, p[0], p[1], p[2], 0.38);
      }
    },
  },
];

const KICKS: [number, number][] = [[w(2) - L, 0.8], [w(8) - L, 0.6], [w(13) - L, 0.8], [w(28) - L, 0.5], [w(48) - L, 0.9], [w(60) - L, 0.6], [w(74) - L, 1.4], [w(78) - L, 1.0]];
const FLASHES: [number, number][] = [[w(13) - L, 3], [w(80) - L + 0.1, 3]];

export const DUMPED = makeFilm("dumped", SHOTS, W, VOICE_END, KICKS, FLASHES, /outtakes|telegram|sticker|send|nobody|bishan|jurong|saturday|backflip|boyfriend|mynah|boot/i);
