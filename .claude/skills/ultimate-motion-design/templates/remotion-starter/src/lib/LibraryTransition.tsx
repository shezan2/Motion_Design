// A library transition as a building block: transition JSON in, animation out.
// Phase roles: "out" moves the outgoing scene, "in" the incoming scene, "camera" both. Props are [from, to] in
// px at 1080 width (scaled to the composition width), scale factor, degrees, opacity 0-1, blur px.
// Before a phase it holds `from`, after it holds `to`; the latest-started phase of a prop wins.
// Velocity-following directional blur (motion_blur.type "directional", follows_velocity) is derived from the
// per-frame displacement, like the library measurement: smear = min(max_px, |v px/frame| * 0.12).
import React from 'react';
import {AbsoluteFill, useCurrentFrame, useVideoConfig} from 'remotion';
import {curveFrom, CurveSpec} from './curves';

export type Phase = {role: string; target?: string; start_s: number; dur_s: number; curve: CurveSpec; props?: Record<string, number[]>};
export type TransitionSpec = {id: string; duration_s: number; phases: Phase[]; motion_blur?: {type?: string; max_px?: number; follows_velocity?: boolean}};

type State = {x: number; y: number; scale: number; rotate: number; opacity: number; blur: number};
const DEFAULTS: State = {x: 0, y: 0, scale: 1, rotate: 0, opacity: 1, blur: 0};
const KEYS = Object.keys(DEFAULTS) as (keyof State)[];
export const BLUR_PER_VELOCITY = 0.12;

const phaseValue = (ph: Phase, prop: string, t: number) => {
  const [a, b] = ph.props![prop];
  if (ph.dur_s <= 0) return t >= ph.start_s ? b : a;
  const u = (t - ph.start_s) / ph.dur_s;
  if (u <= 0) return a;
  if (u >= 1) return b;
  return a + (b - a) * curveFrom(ph.curve, ph.dur_s)(u);
};

export const roleState = (spec: TransitionSpec, role: string, t: number): State => {
  const st = {...DEFAULTS};
  const phases = spec.phases.filter((p) => p.role === role && p.props);
  for (const k of KEYS) {
    const own = phases.filter((p) => k in p.props!).sort((a, b) => a.start_s - b.start_s);
    if (!own.length) continue;
    let ph = own[0];
    for (const p of own) if (p.start_s <= t) ph = p;
    st[k] = phaseValue(ph, k, t);
  }
  return st;
};

const Layer: React.FC<{id: string; st: State; prev: State; k: number; spec: TransitionSpec; children: React.ReactNode}> = ({id, st, prev, k, spec, children}) => {
  const mb = spec.motion_blur ?? {};
  const vx = (st.x - prev.x) * k, vy = (st.y - prev.y) * k;
  let sx = 0, sy = 0;
  if (mb.follows_velocity && mb.type === 'directional') {
    const cap = (mb.max_px ?? 27) * k;
    const smear = Math.min(cap, Math.hypot(vx, vy) * BLUR_PER_VELOCITY);
    const len = Math.hypot(vx, vy) || 1;
    // SVG blur is axis-aligned: split the smear onto x/y (exact for horizontal/vertical moves). /2: std dev of a box
    sx = (smear * Math.abs(vx)) / len / 2;
    sy = (smear * Math.abs(vy)) / len / 2;
  }
  const filters: string[] = [];
  if (sx + sy > 0.05) filters.push(`url(#${id})`);
  if (st.blur > 0.05) filters.push(`blur(${(st.blur * k).toFixed(2)}px)`);
  if (st.opacity <= 0) return null;
  return (
    <AbsoluteFill
      style={{
        transform: `translate(${st.x * k}px, ${st.y * k}px) scale(${st.scale}) rotate(${st.rotate}deg)`,
        opacity: Math.min(1, st.opacity),
        filter: filters.length ? filters.join(' ') : undefined,
      }}
    >
      {sx + sy > 0.05 ? (
        <svg width={0} height={0} style={{position: 'absolute'}}>
          <filter id={id} x="-10%" y="-10%" width="120%" height="120%">
            <feGaussianBlur stdDeviation={`${sx.toFixed(2)} ${sy.toFixed(2)}`} />
          </filter>
        </svg>
      ) : null}
      {children}
    </AbsoluteFill>
  );
};

/** Plays `spec` starting at `startS` seconds (composition time). Before: only `from`; after: only `to`. */
export const LibraryTransition: React.FC<{spec: TransitionSpec; startS: number; from: React.ReactNode; to: React.ReactNode}> = ({spec, startS, from, to}) => {
  const frame = useCurrentFrame();
  const {fps, width} = useVideoConfig();
  const t = frame / fps - startS, dt = 1 / fps, k = width / 1080;
  const cam = roleState(spec, 'camera', t);
  const showOut = t < spec.duration_s, showIn = t >= 0;
  return (
    <AbsoluteFill
      style={{
        transform: `translate(${cam.x * k}px, ${cam.y * k}px) scale(${cam.scale}) rotate(${cam.rotate}deg)`,
        opacity: cam.opacity,
        filter: cam.blur > 0.05 ? `blur(${(cam.blur * k).toFixed(2)}px)` : undefined,
      }}
    >
      {showOut ? (
        <Layer id={`tx-${spec.id}-out`} st={roleState(spec, 'out', t)} prev={roleState(spec, 'out', t - dt)} k={k} spec={spec}>
          {from}
        </Layer>
      ) : null}
      {showIn ? (
        <Layer id={`tx-${spec.id}-in`} st={roleState(spec, 'in', t)} prev={roleState(spec, 'in', t - dt)} k={k} spec={spec}>
          {to}
        </Layer>
      ) : null}
    </AbsoluteFill>
  );
};
