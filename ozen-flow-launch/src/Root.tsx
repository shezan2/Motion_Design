import React from "react";
import { Composition } from "remotion";
import { Film, FilmProps } from "./Film";
import { FPS, DURATION } from "./timing";

// Renders at 120 fps; scripts/deliver.sh makes the 60 fps social file.
export const RemotionRoot: React.FC = () => (
  <>
    <Composition
      id="OzenFlow-16x9-SFX"
      component={Film}
      durationInFrames={Math.round(DURATION * FPS)}
      fps={FPS}
      width={1920}
      height={1080}
      defaultProps={{ audio: "sfx" } satisfies FilmProps}
    />
  </>
);
