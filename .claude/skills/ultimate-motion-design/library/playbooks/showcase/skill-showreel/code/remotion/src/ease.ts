// Bibliotheks-Kopie aus Skill Showreel (Stand 27.10.2026), Playbook playbooks/showcase/skill-showreel.
// TEILBAR. clamp/lerp/prog, backOut, nudge, mix, shake. Braucht remotion (random, spring).
import {random, spring, SpringConfig} from 'remotion';

export const clamp = (x: number, a = 0, b = 1) => Math.min(b, Math.max(a, x));
export const lerp = (a: number, b: number, t: number) => a + (b - a) * t;
export const prog = (f: number, a: number, b: number) => clamp((f - a) / (b - a));

export const lin = (t: number) => t;
export const p2in = (t: number) => t * t;
export const p3in = (t: number) => t * t * t;
export const p4in = (t: number) => t * t * t * t;
export const p2out = (t: number) => 1 - (1 - t) * (1 - t);
export const p3out = (t: number) => 1 - Math.pow(1 - t, 3);
export const p4out = (t: number) => 1 - Math.pow(1 - t, 4);
export const expoOut = (t: number) => (t >= 1 ? 1 : 1 - Math.pow(2, -10 * t));
export const expoIn = (t: number) => (t <= 0 ? 0 : Math.pow(2, 10 * t - 10));
export const p3inOut = (t: number) => (t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2);
export const p2inOut = (t: number) => (t < 0.5 ? 2 * t * t : 1 - Math.pow(-2 * t + 2, 2) / 2);
// back.out(1.5): erlaubter Eintritts-Overshoot
export const backOut = (t: number, s = 1.5) => 1 + (s + 1) * Math.pow(t - 1, 3) + s * Math.pow(t - 1, 2);

export const map = (f: number, a: number, b: number, from: number, to: number, ease: (t: number) => number = lin) =>
  lerp(from, to, ease(prog(f, a, b)));

export const spr = (f: number, start: number, config: Partial<SpringConfig> = {damping: 14, stiffness: 160, mass: 0.9}) =>
  spring({frame: f - start, fps: 60, config});

// gedaempfte Schwingung nach einem Ereignis (Squash, Shake)
export const ring = (dt: number, amp: number, decay: number, freq: number) =>
  dt < 0 ? 0 : amp * Math.exp(-dt / decay) * Math.cos(dt * freq);

// Kamera-Shake: deterministisch, klingt exponentiell ab
export const shake = (f: number, start: number, amp: number, decay = 5, seed = 'shk') => {
  const dt = f - start;
  if (dt < 0 || dt > decay * 6) return {x: 0, y: 0};
  const k = amp * Math.exp(-dt / decay);
  const i = Math.floor(f);
  return {x: (random(`${seed}x${i}`) - 0.5) * 2 * k, y: (random(`${seed}y${i}`) - 0.5) * 2 * k};
};

// Nudge-Kurve: slow-fast-slow (10/65/25 Strecke, 20/18/62 Zeit)
export const nudge = (t: number) => {
  t = clamp(t);
  if (t < 0.2) return 0.1 * p3in(t / 0.2);
  if (t < 0.38) return 0.1 + 0.65 * ((t - 0.2) / 0.18);
  return 0.75 + 0.25 * p4out((t - 0.38) / 0.62);
};

const hex = (c: string) => (c.startsWith('rgb') ? c.slice(c.indexOf('(') + 1, -1).split(',').map(Number) : [1, 3, 5].map((i) => parseInt(c.slice(i, i + 2), 16)));
export const mix = (a: string, b: string, t: number) => {
  const A = hex(a);
  const B = hex(b);
  const k = clamp(t);
  return `rgb(${A.map((v, i) => Math.round(v + (B[i] - v) * k)).join(',')})`;
};
