// office_caption.tsx — word captions: one chunk at a time, hard cuts (IoU 1.0 inside a word,
// no pop/scale), centred x = 540, baseline y = 1376, x-height 40 px, white fill + thick black outline + soft shadow.
import React from 'react';
import {AbsoluteFill} from 'remotion';

// caps = [onsetFrame, text][]: one 1-3 word chunk at a time, each shown from its onset until the next one ('' = nothing).
export type Caps = [number, string][];
export const CAPS: Caps = [];
export const CAP_STYLE = {font: '"Arial Black", "Arial Bold", Arial, sans-serif', size: 71.5, baseline: 1376, stroke: 13, letter: -1};
export const capAt = (f: number, caps: Caps = CAPS) => {
  let t = '';
  for (const [s, w] of caps) if (f >= s) t = w;
  return t;
};
export const Captions: React.FC<{f: number; caps?: [number, string][]}> = ({f, caps = CAPS}) => {
  let t = '';
  for (const [s, w] of caps) if (f >= s) t = w;
  if (!t) return null;
  const st = CAP_STYLE;
  const common: React.CSSProperties = {
    position: 'absolute', left: 0, width: 1080, textAlign: 'center', top: st.baseline - st.size * 0.905, lineHeight: `${st.size}px`,
    fontFamily: st.font, fontSize: st.size, fontWeight: 900, letterSpacing: st.letter, whiteSpace: 'pre',
  };
  return (
    <AbsoluteFill>
      <div style={{...common, color: '#000', WebkitTextStroke: `${st.stroke}px #000`, filter: 'blur(1.5px)', transform: 'translate(2px,4px)', opacity: 0.55}}>{t}</div>
      <div style={{...common, color: '#000', WebkitTextStroke: `${st.stroke}px #000`}}>{t}</div>
      <div style={{...common, color: '#fff'}}>{t}</div>
    </AbsoluteFill>
  );
};
