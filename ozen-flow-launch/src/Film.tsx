import React from "react";
import { AbsoluteFill, Audio, staticFile } from "remotion";
import { E, r, spring, useT } from "./anim";
import { DURATION, LOOP_AT, MONTAGE, punchAt, toScene } from "./timing";

const END_T = toScene(LOOP_AT); // scene time of the end card when the loop tail starts
import { Montage } from "./scenes/Montage";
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


export const Film: React.FC<FilmProps> = ({ audio }) => {
  const T = useT(); // film seconds
  // the last quarter second is the first quarter second's lead-in, so the film loops
  const film = T >= LOOP_AT ? T - DURATION : T;
  const t = toScene(film); // scene seconds: every scene is timed on this clock
  const inMontage = film >= MONTAGE[0] && film < MONTAGE[1];
  const bgOn = t >= 3;
  // a slow push-in under everything, plus a punch on each main hit
  const push = 1 + 0.02 * spring(film, 0, 24, 1) + punchAt(film); // film, not T: no jump at the loop
  // loop tail: the end card is flicked up and away like one more post in the feed. It starts at
  // rest and accelerates (ease-in, like a thumb flick), with motion blur from its speed, and is off
  // screen before the seam, where the feed is already scrolling: one gesture across the loop
  const tail = T >= LOOP_AT;
  const tau = tail ? Math.min(1, (T - LOOP_AT) / (DURATION - LOOP_AT - 1 / 120)) : 0;
  const flick = -1240 * Math.pow(tau, 2.4);
  const flickV = (1240 * 2.4 * Math.pow(tau, 1.4)) / (DURATION - LOOP_AT);
  const flickBlur = tail ? Math.min(24, flickV / 380) : 0;
  const endT = END_T + (T - LOOP_AT);

  return (
    <AbsoluteFill style={{ background: C.bg, overflow: "hidden" }}>
      {bgOn && <Aurora rise={riseAt(t)} w={1920} h={1080} />}
      <AbsoluteFill style={{ transform: `scale(${push})` }}>
        {t < 3.05 && <Feed t={t} />}
        {t >= 2.95 && t < 10.2 && <Build t={t} />}
        {t >= 9.2 && film < MONTAGE[0] && <Turn t={t} />}
        {inMontage && <Montage m={film - MONTAGE[0]} />}
        {t >= 19.9 && <Reveal t={t} />}
      </AbsoluteFill>
      {tail && (
        <AbsoluteFill
          style={{
            transform: `translateY(${flick}px) scale(${1 - 0.05 * Math.min(1, tau * 3)})`,
            borderRadius: 48 * Math.min(1, tau * 3),
            overflow: "hidden",
            boxShadow: "0 40px 120px rgba(0,0,0,0.6)",
            filter: flickBlur > 0.3 ? "url(#vblurEnd)" : undefined,
          }}
        >
          <svg width={0} height={0} style={{ position: "absolute" }}>
            <filter id="vblurEnd" x="-5%" y="-30%" width="110%" height="160%">
              <feGaussianBlur stdDeviation={`0 ${flickBlur.toFixed(2)}`} />
            </filter>
          </svg>
          <AbsoluteFill style={{ background: C.bg }}>
            <Aurora rise={riseAt(endT)} w={1920} h={1080} />
          </AbsoluteFill>
          <AbsoluteFill style={{ transform: `scale(${1 + 0.02 * spring(LOOP_AT, 0, 24, 1)})` }}>
            <Reveal t={endT} />
          </AbsoluteFill>
        </AbsoluteFill>
      )}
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

