import React from "react";
import { AbsoluteFill, Html5Audio, staticFile } from "remotion";
import { Freeze, Hook, Rekey, Reveal, Trades } from "./scenes/Act1";
import { Backtest, Close, Engine, Market, MathScene, Read, Review, Rulebook } from "./scenes/Act2";

export const Film: React.FC<{ audio: boolean }> = ({ audio }) => (
  <AbsoluteFill style={{ background: "#fff" }}>
    {audio && <Html5Audio src={staticFile("mix.wav")} />}
    <Hook /><Freeze /><Trades /><Rekey /><Reveal />
    <Rulebook /><Read /><MathScene /><Review /><Backtest /><Engine /><Market /><Close />
  </AbsoluteFill>
);
