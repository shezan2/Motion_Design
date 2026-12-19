import T from "./timeline.json";

export const FPS = T.fps;
export const DURATION = T.duration;
export const LOOP_AT = T.loopAt;
export const MONTAGE = T.montage as [number, number];

const W = T.warp as [number, number][];

// film seconds -> scene seconds
export const toScene = (film: number) => {
  if (film < 0) return film * T.loopScale; // the loop tail plays the feed's lead-in
  for (let i = 1; i < W.length; i++) {
    const [f0, s0] = W[i - 1];
    const [f1, s1] = W[i];
    if (film <= f1) return s0 + ((film - f0) / (f1 - f0)) * (s1 - s0);
  }
  return W[W.length - 1][1];
};

// scene seconds -> film seconds
export const toFilm = (scene: number) => {
  for (let i = 1; i < W.length; i++) {
    const [f0, s0] = W[i - 1];
    const [f1, s1] = W[i];
    if (scene <= s1) return f0 + ((scene - s0) / (s1 - s0)) * (f1 - f0);
  }
  return W[W.length - 1][0];
};

const beat = (x: number) => (x < 0 ? 0 : x < 0.04 ? x / 0.04 : Math.exp(-(x - 0.04) * 10));
const MONTAGE_HITS = [0, 0.25, 0.5, 0.75, 1.0, 1.25].map((d) => MONTAGE[0] + d);
const PUNCHES = [...T.punch.map(toFilm), ...MONTAGE_HITS];

// camera punch-in on the main hits: fast attack, quick decay
export const punchAt = (film: number) => PUNCHES.reduce((acc, p) => acc + 0.018 * beat(film - p), 0);
