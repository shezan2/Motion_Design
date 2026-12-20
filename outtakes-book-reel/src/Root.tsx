import React from "react";
import { Composition } from "remotion";
import { Film } from "./Film";
import TL from "./timeline.json";

// Master is 16:9 at 120 fps. The 9:16 Reel shares the timeline with its own layout.
export const RemotionRoot: React.FC = () => (
  <>
    <Composition
      id="Book-16x9"
      component={Film}
      durationInFrames={Math.round(TL.duration * TL.fps)}
      fps={TL.fps}
      width={1920}
      height={1080}
    />
    <Composition
      id="Book-9x16"
      component={Film}
      durationInFrames={Math.round(TL.duration * TL.fps)}
      fps={TL.fps}
      width={1080}
      height={1920}
    />
  </>
);
