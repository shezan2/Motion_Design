// Registrierung im eigenen Remotion-Projekt (Original: remotion/src/Root.tsx Z. 14 + 94).
// Diese Datei nach src/Root.tsx uebernehmen bzw. die zwei Zeilen in die vorhandene Root einfuegen.
import React from 'react';
import {Composition} from 'remotion';
import {MotionShowvideo, MSV} from './src/projects/motion-showvideo';

export const RemotionRoot: React.FC = () => (
  <>
    {/* MSV = {fps: 30, frames: 700, w: 1920, h: 1080}; das Final nutzt die ersten 602 Frames (20,07 s) */}
    <Composition id="MotionShowvideo" component={MotionShowvideo} durationInFrames={MSV.frames} fps={MSV.fps} width={MSV.w} height={MSV.h} />
  </>
);
