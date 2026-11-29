import React from 'react';
import {Composition} from 'remotion';
import {StickTemplate, TEMPLATE} from './scenes/Scene01Template';
import {GolfScene1, GB1} from './examples/scene01';
import {GolfScene3A, GB3} from './examples/scene03';

// All compositions: 1080x1920, 30 fps. Add your own scenes here (one <Composition> per scene).
export const RemotionRoot: React.FC = () => (
  <>
    <Composition id="StickTemplate" component={StickTemplate} width={TEMPLATE.w} height={TEMPLATE.h} fps={TEMPLATE.fps} durationInFrames={TEMPLATE.frames} />
    {/* worked examples: full-detail scenes built with the same rig + world (audio removed, timing kept) */}
    <Composition id="ExampleGolf1" component={GolfScene1} width={GB1.w} height={GB1.h} fps={GB1.fps} durationInFrames={GB1.frames} />
    <Composition id="ExampleGolf3" component={GolfScene3A} width={GB3.w} height={GB3.h} fps={GB3.fps} durationInFrames={GB3.frames} />
  </>
);
