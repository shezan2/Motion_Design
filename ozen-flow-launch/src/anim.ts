import { Easing, interpolate, useCurrentFrame, useVideoConfig } from "remotion";

export const FPS = 120;
export const DURATION = 30;

// Time in seconds, so every timing in the film is independent of frame rate.
export const useT = () => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  return f / fps;
};

// Deceleration-heavy curves, after Apple's UI motion: things arrive fast and settle long.
export const E = {
  out: Easing.bezier(0.16, 1, 0.3, 1), // expo-out: arrivals
  soft: Easing.bezier(0.32, 0.72, 0, 1), // iOS sheet curve: large moves
  inOut: Easing.bezier(0.65, 0, 0.35, 1), // morphs between shapes
  in: Easing.bezier(0.7, 0, 0.84, 0), // exits
  linear: Easing.linear,
};

export const r = (
  t: number,
  t0: number,
  t1: number,
  a = 0,
  b = 1,
  ease: (x: number) => number = E.out,
) =>
  interpolate(t, [t0, t1], [a, b], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
    easing: ease,
  });

// SwiftUI-style spring: `response` is the period in seconds, `damping` the damping fraction.
// Returns 0 before t0 and settles at 1.
export const spring = (t: number, t0: number, response = 0.45, damping = 0.82) => {
  const tau = t - t0;
  if (tau <= 0) return 0;
  const w = (2 * Math.PI) / response;
  if (damping >= 1) return 1 - Math.exp(-w * tau) * (1 + w * tau);
  const wd = w * Math.sqrt(1 - damping * damping);
  return 1 - Math.exp(-damping * w * tau) * (Math.cos(wd * tau) + ((damping * w) / wd) * Math.sin(wd * tau));
};

export const lerp = (a: number, b: number, k: number) => a + (b - a) * k;
export const clamp01 = (x: number) => Math.max(0, Math.min(1, x));
