import React from "react";
import { Composition } from "remotion";
import { Cube } from "./videos/cube/Cube";
import { BridgeShort, BRIDGE_FRAMES } from "./videos/bridge/Bridge";
import { SeagullShort, SEAGULL_FRAMES, DumpedShort, DUMPED_FRAMES } from "./videos/seagull/Seagull";

export const Root: React.FC = () => (
  <>
    <Composition id="SeagullShort" component={SeagullShort} durationInFrames={SEAGULL_FRAMES} fps={30} width={1080} height={1920} />
    <Composition id="DumpedShort" component={DumpedShort} durationInFrames={DUMPED_FRAMES} fps={30} width={1080} height={1920} />
    <Composition id="BridgeShort" component={BridgeShort} durationInFrames={BRIDGE_FRAMES} fps={30} width={1080} height={1920} />
    <Composition id="Cube" component={Cube} durationInFrames={30} fps={30} width={1080} height={1920} />
  </>
);
