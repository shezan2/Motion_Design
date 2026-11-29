import React from 'react';
import {Composition} from 'remotion';
import {Main, MainProps} from './Main';
import {PROJECT} from './project';
import {DURATION_S} from './lib/beats';

export const RemotionRoot: React.FC = () => (
  <Composition
    id="Main"
    component={Main}
    width={PROJECT.width}
    height={PROJECT.height}
    fps={PROJECT.fps}
    durationInFrames={Math.round(DURATION_S * PROJECT.fps)}
    defaultProps={{showSafeZones: false, platform: PROJECT.platform} as MainProps}
  />
);
