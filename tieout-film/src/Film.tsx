import React from "react";
import { AbsoluteFill, Html5Audio, staticFile } from "remotion";
import { Block } from "./lib";
import { Gap, Size } from "./scenes/Open";
import { Freeze, Hook, Rekey, Reveal, Trades } from "./scenes/Act1";
import { Backtest, Close, Engine, MathScene, Read, Review, Rulebook, Wedge } from "./scenes/Act2";

export const Film: React.FC<{ audio: boolean }> = ({ audio }) => (
  <AbsoluteFill style={{ background: "#fff" }}>
    {audio && <Html5Audio src={staticFile("mix.wav")} />}
    <Block id="open"><Size /><Gap /></Block>
    <Block id="hook"><Hook /></Block>
    <Block id="body">
      <Freeze /><Trades /><Rekey /><Reveal /><Rulebook /><Read /><MathScene /><Review /><Backtest /><Engine /><Wedge />
    </Block>
    <Block id="close"><Close /></Block>
  </AbsoluteFill>
);
