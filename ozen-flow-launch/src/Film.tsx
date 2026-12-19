import React from "react";
import { AbsoluteFill, Audio, staticFile } from "remotion";
import { E, r, spring, useT } from "./anim";
import { Aurora, C, Grain } from "./components";
import { Feed } from "./scenes/Feed";
import { Build } from "./scenes/Build";
import { Turn } from "./scenes/Turn";
import { Reveal } from "./scenes/Reveal";

export type FilmProps = { audio: "none" | "sfx" | "vo" };

// Background arc height over the film. The feed (0–3 s) carries its own arc inside the hero card.
const riseAt = (t: number) => {
  if (t < 19.6) return 0.6;
  if (t < 20.4) return r(t, 19.6, 19.95, 0.6, 0, E.in);
  if (t < 26) return r(t, 20.45, 21.9, 0, 1, E.soft);
  return r(t, 26, 26.7, 1, 0.82, E.inOut);
};

// The last quarter second is the first quarter second's lead-in, so the film loops.
const LOOP_AT = 29.75;

export const Film: React.FC<FilmProps> = ({ audio }) => {
  const T = useT();
  const looping = T >= LOOP_AT;
  const t = looping ? T - 30 : T;
  const bgOn = t >= 3;
  // a single slow push-in over the whole piece, so nothing is ever perfectly still
  const push = 1 + 0.025 * spring(T, 0, 30, 1);

  return (
    <AbsoluteFill style={{ background: C.bg, overflow: "hidden" }}>
      {bgOn && <Aurora rise={riseAt(t)} w={1920} h={1080} />}
      <AbsoluteFill style={{ transform: `scale(${push})` }}>
        {t < 3.05 && <Feed t={t} />}
        {t >= 2.95 && t < 10.2 && <Build t={t} />}
        {t >= 9.2 && t < 20.2 && <Turn t={t} />}
        {t >= 19.9 && <Reveal t={t} />}
      </AbsoluteFill>
      {/* soft vignette */}
      <AbsoluteFill
        style={{ background: "radial-gradient(ellipse 80% 75% at 50% 50%, rgba(0,0,0,0) 60%, rgba(0,0,0,0.35) 100%)" }}
      />
      <Grain t={T} />
      {audio === "sfx" && <Audio src={staticFile("audio/mix_sfx.wav")} />}
      {audio === "vo" && <Audio src={staticFile("audio/mix_vo.wav")} />}
    </AbsoluteFill>
  );
};

