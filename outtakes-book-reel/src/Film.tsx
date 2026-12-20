import React from "react";
import { AbsoluteFill } from "remotion";
import { C } from "./brand";
import { Shutter } from "./components";
import { useT } from "./motion";
import { Booking } from "./scenes/Booking";
import { End } from "./scenes/End";
import { Opening } from "./scenes/Opening";
import { Price } from "./scenes/Price";
import TL from "./timeline.json";

const T = TL.t;

// Picture only. Sound is mixed by scripts/mix.py from the same timeline and muxed on export,
// so the voiceover and SFX-only cuts share one render.
export const Film: React.FC = () => {
  const t = useT();
  return (
    <AbsoluteFill style={{ background: C.bg }}>
      {t < T.s3 ? <Opening /> : null}
      {t >= T.s3 && t < T.s4 + 0.6 ? <Price /> : null}
      {t >= T.s4 && t < T.s6 ? <Booking /> : null}
      {t >= T.s6 ? <End /> : null}
      {/* the shutter that closes the peak and cuts to the end card */}
      <Shutter t={t} at={T.s6} hold={0.12} />
    </AbsoluteFill>
  );
};
