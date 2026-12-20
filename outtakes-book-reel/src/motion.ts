import { Easing, useCurrentFrame, useVideoConfig } from "remotion";

// Every timing in this film is in seconds, so the same code renders at 120, 60 or 30 fps.
export const useT = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  return frame / fps;
};

export const useLayout = () => {
  const { width: W, height: H } = useVideoConfig();
  return { W, H, portrait: H > W };
};

export const clamp01 = (x: number) => Math.max(0, Math.min(1, x));
export const mix = (a: number, b: number, p: number) => a + (b - a) * p;

// Critically damped spring (no overshoot, like UIKit's damping 1.0), solved analytically.
// Goes 0 -> 1 starting at t0 and is 99% settled after `dur` seconds.
export const sp = (t: number, t0: number, dur = 0.6) => {
  if (t <= t0) return 0;
  const x = ((t - t0) * 6.64) / dur;
  return 1 - (1 + x) * Math.exp(-x);
};

export const E = {
  out: Easing.bezier(0.16, 1, 0.3, 1), // land: decelerate
  in: Easing.bezier(0.7, 0, 0.84, 0), // leave: accelerate
  inOut: Easing.bezier(0.65, 0, 0.35, 1),
  cubicOut: (x: number) => 1 - Math.pow(1 - x, 3),
};

export const ramp = (t: number, t0: number, dur: number, ez: (x: number) => number = E.out) =>
  ez(clamp01((t - t0) / dur));

// Enter with a spring at tin, leave with an accelerating ease at tout. Returns [pin, pout].
export const life = (t: number, tin: number, tout?: number, inDur = 0.6, outDur = 0.3) =>
  [sp(t, tin, inDur), tout === undefined ? 0 : ramp(t, tout, outDur, E.in)] as const;

// The odometer that lands on the price: shared with the sound script (scripts/mix.py) so ticks match digits.
export const spinValue = (t: number, t0: number, t1: number, target: number) =>
  target * E.cubicOut(clamp01((t - t0) / (t1 - t0)));
