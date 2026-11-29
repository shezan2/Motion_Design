// Example: two scenes joined by an approved library transition (swipe-pair-directional-blur), timed from beats.json.
// Everything is a function of the frame number: no Date, no Math.random, no state carried between frames.
import React from 'react';
import {AbsoluteFill, useCurrentFrame, useVideoConfig} from 'remotion';
import {LAND, SETTLE, SETTLE_SOFT, lerp, prog} from './lib/curves';
import {beat} from './lib/beats';
import {fontStack, loadFonts} from './lib/fonts';
import {LibraryTransition, TransitionSpec} from './lib/LibraryTransition';
import {SafeZones} from './lib/SafeZones';
import swipe from './transitions/swipe-pair-directional-blur.json';

loadFonts();
const TX = swipe as unknown as TransitionSpec;

export type MainProps = {showSafeZones: boolean; platform: string};

const useT = () => {
  const frame = useCurrentFrame();
  const {fps, width} = useVideoConfig();
  return {t: frame / fps, k: width / 1080};
};

// Slow linear creep (12 px/s) so the frame is never dead still between moves.
// Move things with `transform` (sub-pixel), never with top/left/background-position: layout positions snap to
// whole pixels and turn slow moves into a stutter that the render-level smooth check flags as jumps + stills.
const Grid: React.FC<{color: string}> = ({color}) => {
  const {t, k} = useT();
  const off = ((t * 12) % 120) * k;
  return (
    <AbsoluteFill style={{overflow: 'hidden'}}>
      <div
        style={{
          position: 'absolute', left: -120 * k, top: -120 * k, right: -120 * k, bottom: -120 * k,
          backgroundImage: `linear-gradient(${color} 2px, transparent 2px), linear-gradient(90deg, ${color} 2px, transparent 2px)`,
          backgroundSize: `${120 * k}px ${120 * k}px`,
          transform: `translate3d(${off}px, ${off}px, 0)`,
        }}
      />
    </AbsoluteFill>
  );
};

const SceneA: React.FC = () => {
  const {t, k} = useT();
  const y = lerp(1300, 820, SETTLE(prog(t, 0.0, 0.7))) - 14 * Math.max(0, t - 0.8); // land with 8 % overshoot, then keep creeping
  return (
    <AbsoluteFill style={{background: '#111317'}}>
      <Grid color="rgba(255,255,255,0.05)" />
      <div
        style={{
          position: 'absolute', left: 0, top: 0, width: 700 * k, height: 420 * k, borderRadius: 36 * k,
          transform: `translate3d(${190 * k}px, ${y * k}px, 0)`,
          background: '#f2f2f2', display: 'flex', alignItems: 'center', justifyContent: 'center',
          fontFamily: fontStack(), fontWeight: 800, fontSize: 96 * k, color: '#111317',
        }}
      >
        Scene A
      </div>
    </AbsoluteFill>
  );
};

const SceneB: React.FC = () => {
  const {t, k} = useT();
  const t0 = beat('swipe') + TX.duration_s * 0.6;
  const r = 60 + 200 * SETTLE_SOFT(prog(t, t0, 0.8)) + 6 * Math.max(0, t - t0);
  const ty = lerp(1240, 1200, LAND(prog(t, beat('outro'), 0.6)));
  return (
    <AbsoluteFill style={{background: '#f4f1ea'}}>
      <Grid color="rgba(0,0,0,0.05)" />
      <div
        style={{
          position: 'absolute', left: 0, top: 0, width: 520 * k, height: 520 * k, borderRadius: '50%', background: '#ff4d2e',
          transform: `translate3d(${(540 - 260) * k}px, ${(760 - 260) * k}px, 0) scale(${r / 260})`,
        }}
      />
      <div
        style={{
          position: 'absolute', left: 0, top: 0, width: 1080 * k, height: 120 * k, textAlign: 'center',
          transform: `translate3d(0, ${(ty - 60) * k}px, 0)`,
          fontFamily: fontStack(), fontWeight: 800, fontSize: 96 * k, lineHeight: `${120 * k}px`, color: '#111317',
        }}
      >
        Scene B
      </div>
    </AbsoluteFill>
  );
};

export const Main: React.FC<MainProps> = ({showSafeZones, platform}) => (
  <AbsoluteFill style={{background: '#000'}}>
    <LibraryTransition spec={TX} startS={beat('swipe')} from={<SceneA />} to={<SceneB />} />
    {showSafeZones ? <SafeZones platform={platform} /> : null}
  </AbsoluteFill>
);
