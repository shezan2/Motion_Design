import React from "react";
import { AbsoluteFill } from "remotion";
import { C, ui } from "../brand";
import { BadPhoto, Device, Line, Photo, Shutter, StatusBar } from "../components";
import { E, mix, ramp, sp, useLayout, useT } from "../motion";
import TL from "../timeline.json";

const T = TL.t;
const BAD = ["kids-duel", "basketball", "tackle-night"];
const PRO = ["tackle-night", "celebrate-run", "point-orange", "celebrate-fists"];

// The phone's camera roll: three soft, badly framed snaps you swipe through.
const CameraRoll: React.FC<{ t: number }> = ({ t }) => {
  const idx = sp(t, T.swipe1, 0.42) + sp(t, T.swipe2, 0.42);
  const thumbs = ["team-talk", "smile-orange", "kids-duel", "basketball", "tackle-night", "number-10", "team-backs"];
  return (
    <AbsoluteFill style={{ background: "#000" }}>
      <StatusBar />
      <div
        style={{
          ...ui,
          height: 46,
          padding: "0 18px",
          display: "flex",
          alignItems: "center",
          justifyContent: "space-between",
          color: C.white,
          fontSize: 16,
        }}
      >
        <span style={{ color: "#7fb2ff", fontSize: 17 }}>‹ Recents</span>
        <span style={{ textAlign: "center", lineHeight: 1.15 }}>
          <b style={{ fontWeight: 650 }}>Today</b>
          <br />
          <span style={{ fontSize: 12, opacity: 0.7 }}>4:12 PM</span>
        </span>
        <span style={{ color: "#7fb2ff", fontSize: 17 }}>Edit</span>
      </div>
      <div style={{ position: "absolute", top: 130, left: 0, width: 390, height: 560, overflow: "hidden" }}>
        <div style={{ display: "flex", width: 390 * 3 + 24, transform: `translateX(${-idx * (390 + 12)}px)` }}>
          {BAD.map((b) => (
            <div key={b} style={{ width: 390, height: 560, marginRight: 12, position: "relative" }}>
              <BadPhoto name={b} />
            </div>
          ))}
        </div>
      </div>
      <div style={{ position: "absolute", top: 718, left: 0, right: 0, display: "flex", justifyContent: "center", gap: 3 }}>
        {thumbs.map((th, i) => {
          const active = Math.round(idx) + 2 === i;
          return (
            <div
              key={i}
              style={{
                width: active ? 44 : 30,
                height: 44,
                overflow: "hidden",
                borderRadius: 3,
                opacity: active ? 1 : 0.7,
                filter: "blur(1.2px) saturate(0.6) brightness(1.1)",
              }}
            >
              <Photo name={th} />
            </div>
          );
        })}
      </div>
      <div
        style={{
          ...ui,
          position: "absolute",
          bottom: 34,
          left: 0,
          right: 0,
          display: "flex",
          justifyContent: "space-around",
          color: "#7fb2ff",
          fontSize: 22,
        }}
      >
        <span>⇪</span>
        <span>♡</span>
        <span>ⓘ</span>
        <span>⌫</span>
      </div>
    </AbsoluteFill>
  );
};

// A wall of the collective's photos. At p = 0 the centre tile fills the frame exactly
// (tiles share the frame's aspect), so zooming out from a full-bleed photo is seamless.
export const PhotoWall: React.FC<{ p: number; names: string[]; endScale?: number }> = ({ p, names, endScale = 1.06 }) => {
  const { W, H, portrait } = useLayout();
  const n = 5;
  const g = portrait ? 12 : 16;
  const tw = (W - (n + 1) * g) / n;
  const th = (tw * H) / W;
  const gridW = n * tw + (n + 1) * g;
  const gridH = n * th + (n + 1) * g;
  const s = mix(W / tw, endScale, p);
  return (
    <AbsoluteFill style={{ alignItems: "center", justifyContent: "center", overflow: "hidden" }}>
      <div
        style={{
          width: gridW,
          height: gridH,
          flexShrink: 0,
          position: "relative",
          transform: `scale(${s})`,
        }}
      >
        {Array.from({ length: n * n }).map((_, i) => {
          const r = Math.floor(i / n);
          const c = i % n;
          const center = r === 2 && c === 2;
          const name = center ? names[0] : names[1 + ((i * 7) % (names.length - 1))];
          return (
            <div
              key={i}
              style={{
                position: "absolute",
                left: g + c * (tw + g),
                top: g + r * (th + g),
                width: tw,
                height: th,
                borderRadius: mix(0, 10, p),
                overflow: "hidden",
                background: "#1a1a1d",
              }}
            >
              <Photo name={name} portrait={portrait} />
            </div>
          );
        })}
      </div>
    </AbsoluteFill>
  );
};

export const WALL = [
  "celebrate-fists",
  "tackle-night",
  "celebrate-run",
  "point-orange",
  "team-talk",
  "basketball",
  "kids-duel",
  "sepak-takraw",
  "smile-orange",
  "stretch-ball",
  "floodlight-profile",
  "number-10",
  "motion-blur",
  "heart-hands",
  "portrait-flare",
  "team-backs",
];

export const Opening: React.FC = () => {
  const t = useT();
  const { W, H, portrait } = useLayout();

  // ---- phone (0 -> flip)
  const phoneH = portrait ? 1000 : 900;
  const phoneX = portrait ? W / 2 : W * 0.76;
  const phoneY = portrait ? 1020 : H / 2;
  // a slow, deliberate push while the voice talks; it stops dead on the flip
  const push = mix(1, 1.045, ramp(t, 0, T.flip, E.inOut));
  const preFlip = t < T.flip;

  // ---- pro photos after the flip
  const proIdx = t < T.burst[0] ? 0 : t < T.burst[1] ? 1 : t < T.burst[2] ? 2 : 3;
  const proAt = proIdx === 0 ? T.flip : T.burst[proIdx - 1];
  const settle = mix(proIdx === 0 ? 1.14 : 1.05, 1, sp(t, proAt, proIdx === 0 ? 1.3 : 0.6));
  const wallP = sp(t, T.s3, 0.95);

  // ---- type
  const big = portrait ? 118 : 140;
  const textBox: React.CSSProperties = portrait
    ? { position: "absolute", left: 70, right: 70, top: 300 }
    : { position: "absolute", left: 130, top: 0, bottom: 0, display: "flex", flexDirection: "column", justifyContent: "center" };
  const postBox = textBox;

  return (
    <AbsoluteFill style={{ background: C.bg }}>
      {preFlip ? (
        <>
          <AbsoluteFill
            style={{
              background: `radial-gradient(60% 60% at ${portrait ? "50% 55%" : "70% 50%"}, #24222b 0%, ${C.bg} 70%)`,
            }}
          />
          <div
            style={{
              position: "absolute",
              left: phoneX,
              top: phoneY,
              transform: `translate(-50%, -50%) scale(${push}) rotate(${portrait ? 0 : -2}deg)`,
            }}
          >
            <Device h={phoneH}>
              <CameraRoll t={t} />
            </Device>
          </div>
          {portrait ? (
            <AbsoluteFill
              style={{ background: "linear-gradient(180deg, rgba(17,17,19,0.92) 0%, rgba(17,17,19,0.7) 30%, transparent 46%)" }}
            />
          ) : null}
        </>
      ) : (
        <>
          {/* the flip: same moment, shot properly, full bleed */}
          <AbsoluteFill style={{ transform: `scale(${settle})` }}>
            {wallP > 0 ? (
              <PhotoWall p={wallP} names={WALL} />
            ) : (
              <Photo name={PRO[proIdx]} portrait={portrait} />
            )}
          </AbsoluteFill>
          <AbsoluteFill
            style={{
              background: portrait
                ? "linear-gradient(180deg, rgba(10,10,12,0.85) 0%, rgba(10,10,12,0.45) 30%, transparent 50%)"
                : "linear-gradient(90deg, rgba(10,10,12,0.78) 0%, rgba(10,10,12,0.35) 45%, transparent 70%)",
              opacity: 1 - wallP,
            }}
          />
        </>
      )}

      <div style={preFlip ? textBox : postBox}>
        <Line t={t} tin={-1} tout={2.12} size={big}>
          YOUR BEST
        </Line>
        <Line t={t} tin={-1} tout={2.16} size={big} color={C.green}>
          GAME.
        </Line>
      </div>
      <div style={textBox}>
        <Line t={t} tin={T.swipe1 + 0.05} tout={T.or - 0.2} size={big}>
          SHOT LIKE
        </Line>
        <Line t={t} tin={T.swipe1 + 0.12} tout={T.or - 0.16} size={big} color={C.green}>
          THIS?
        </Line>
      </div>
      <div style={preFlip ? textBox : postBox}>
        <Line t={t} tin={T.or} tout={T.burst[2] - 0.1} size={big}>
          OR
        </Line>
        <Line t={t} tin={T.flip + 0.03} tout={T.burst[2] - 0.06} size={big} color={C.green}>
          LIKE THIS.
        </Line>
      </div>

      <Shutter t={t} at={T.flip} hold={0.05} />
      {T.burst.map((b) => (
        <Shutter key={b} t={t} at={b} hold={0.02} />
      ))}
    </AbsoluteFill>
  );
};
