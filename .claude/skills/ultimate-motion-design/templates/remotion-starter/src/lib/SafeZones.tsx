import React from 'react';
import {AbsoluteFill, useVideoConfig} from 'remotion';
import zones from '../safezones.json';

// Semi-transparent overlay of the platform UI areas. Toggle with the `showSafeZones` prop (Studio or --props).
export const SafeZones: React.FC<{platform: string}> = ({platform}) => {
  const {width, height} = useVideoConfig();
  const z = (zones.platforms as Record<string, {top: number; bottom: number; left: number; right: number}>)[platform];
  if (!z) return null;
  const k = width / zones.reference_size[0];
  const c = 'rgba(255,0,80,0.28)';
  return (
    <AbsoluteFill style={{pointerEvents: 'none'}}>
      <div style={{position: 'absolute', left: 0, top: 0, width, height: z.top * k, background: c}} />
      <div style={{position: 'absolute', left: 0, bottom: 0, width, height: z.bottom * k, background: c}} />
      <div style={{position: 'absolute', left: 0, top: 0, width: z.left * k, height, background: c}} />
      <div style={{position: 'absolute', right: 0, top: 0, width: z.right * k, height, background: c}} />
    </AbsoluteFill>
  );
};
