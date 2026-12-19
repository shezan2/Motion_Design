import React from "react";
import { AbsoluteFill } from "remotion";
import { E, lerp, r, spring } from "../anim";
import { C, FONT, head, heatText, LOGO_H, LOGO_W, LogoPart, MaskLine, Star, STAR_C } from "../components";

// 20–30 s. PEAK: the three ads collapse into a star; the arc rises; the Ö forms around the star,
// ZEN follows, and the wordmark turns to chrome. END: "Flow", the send line, the URL, then the loop cut.

const S = 0.62; // wordmark scale
export const LOCK = { cx: 960, cy: 560 };
const X0 = LOCK.cx - (LOGO_W * S) / 2;
const Y0 = LOCK.cy - (LOGO_H * S) / 2;
// where the Ö's star sits once the full wordmark is in place
export const STAR_FINAL = { x: X0 + STAR_C.x * S, y: Y0 + STAR_C.y * S };
const DX_MARK = LOCK.cx - STAR_FINAL.x; // shift that centres the Ö alone

const ChromeDefs: React.FC<{ sweep: number }> = ({ sweep }) => (
  <svg width={0} height={0} style={{ position: "absolute" }}>
    <defs>
      {/* polished chrome: dark/light bands, with the arc's heat and cobalt caught in it */}
      <linearGradient
        id="chrome"
        gradientUnits="userSpaceOnUse"
        x1={0}
        y1={0}
        x2={LOGO_W}
        y2={-LOGO_H * 4}
        gradientTransform={`translate(${lerp(-500, 500, sweep)} 0)`}
        spreadMethod="reflect"
      >
        <stop offset="0" stopColor="#F4F3EF" />
        <stop offset="0.12" stopColor="#9B9DA3" />
        <stop offset="0.2" stopColor="#3E3F44" />
        <stop offset="0.27" stopColor="#E9E8E3" />
        <stop offset="0.33" stopColor="#E1A45E" />
        <stop offset="0.38" stopColor="#FFFFFF" />
        <stop offset="0.47" stopColor="#7E8189" />
        <stop offset="0.55" stopColor="#2C2D31" />
        <stop offset="0.62" stopColor="#C9CBD0" />
        <stop offset="0.7" stopColor="#4B72E6" />
        <stop offset="0.76" stopColor="#F7F7F4" />
        <stop offset="0.88" stopColor="#8A8C92" />
        <stop offset="1" stopColor="#EDEDEA" />
      </linearGradient>
    </defs>
  </svg>
);

const Mark: React.FC<{ t: number }> = ({ t }) => {
  const oIn = r(t, 20.9, 21.5, 0, 1, E.out);
  const bar1 = spring(t, 21.5, 0.42, 0.68);
  const bar2 = spring(t, 21.75, 0.42, 0.68);
  const slide = r(t, 22.0, 22.85, 0, 1, E.inOut);
  const zen = r(t, 22.05, 22.85, 0, 1, E.soft);
  const chrome = r(t, 22.95, 23.5, 0, 1, E.inOut);
  const sweep = r(t, 22.9, 25.9, 0, 1, E.soft);
  const dx = DX_MARK * (1 - slide);
  const originX = STAR_C.x * S;
  const originY = STAR_C.y * S;
  const oStyle: React.CSSProperties = {
    transformOrigin: `${originX}px ${originY}px`,
    transform: `scale(${lerp(1.4, 1, oIn)})`,
    filter: `blur(${14 * (1 - oIn)}px)`,
    opacity: oIn,
  };
  const bar = (k: number): React.CSSProperties => ({
    transform: `translateY(${-34 * (1 - k)}px)`,
    opacity: Math.min(1, k * 1.5),
  });
  const zenStyle: React.CSSProperties = { clipPath: `inset(0 ${(1 - zen) * 100}% 0 0)` };
  const layer = (fill: string, opacity: number) => (
    <div style={{ position: "absolute", inset: 0, opacity }}>
      <LogoPart part="o" scale={S} fill={fill} style={oStyle} />
      <LogoPart part="bar1" scale={S} fill={fill} style={bar(bar1)} />
      <LogoPart part="bar2" scale={S} fill={fill} style={bar(bar2)} />
      <LogoPart part="zen" scale={S} fill={fill} style={zenStyle} />
    </div>
  );
  return (
    <div
      style={{
        position: "absolute",
        left: X0 + dx,
        top: Y0,
        width: LOGO_W * S,
        height: LOGO_H * S,
        filter: "drop-shadow(0 18px 40px rgba(0,0,0,0.45))",
      }}
    >
      <ChromeDefs sweep={sweep} />
      {layer("url(#chrome)", chrome)}
      {layer(C.cream, 1 - chrome)}
    </div>
  );
};

export const Reveal: React.FC<{ t: number }> = ({ t }) => {
  // star glint, at the point the ads collapsed into
  const st = spring(t, 20.0, 0.55, 0.58);
  const starOut = r(t, 21.1, 21.4, 0, 1, E.linear);
  const glow = r(t, 20.0, 20.12, 0, 1, E.out) * (1 - r(t, 20.12, 20.9, 0, 1, E.out));

  // end card: the lockup lifts, the send line arrives
  const lift = r(t, 25.95, 26.6, 0, 1, E.inOut);
  const flowK = t < 25.95 ? r(t, 23.35, 23.85, 0, 1, E.out) : 1;
  const tagK = t < 25.85 ? r(t, 23.85, 24.35, 0, 1, E.out) : r(t, 25.85, 26.05, 1, 2, E.in);
  const sendK = r(t, 26.35, 26.85, 0, 1, E.out);
  const url = spring(t, 27.05, 0.5, 0.7);

  return (
    <AbsoluteFill>
      <AbsoluteFill
        style={{
          transformOrigin: `${LOCK.cx}px ${LOCK.cy}px`,
          transform: `translateY(${-168 * lift}px) scale(${1 - 0.28 * lift})`,
        }}
      >
        {t < 21.45 && (
          <>
            <div
              style={{
                position: "absolute",
                left: LOCK.cx - 260,
                top: STAR_FINAL.y - 260,
                width: 520,
                height: 520,
                borderRadius: 260,
                background: "radial-gradient(circle, rgba(251,250,242,0.55) 0%, rgba(215,178,72,0.18) 35%, rgba(0,0,0,0) 70%)",
                opacity: glow,
              }}
            />
            <Star
              size={170}
              style={{
                position: "absolute",
                left: LOCK.cx - 85,
                top: STAR_FINAL.y - 85,
                transform: `scale(${st}) rotate(${lerp(-135, -8, st)}deg)`,
                opacity: 1 - starOut,
                filter: "drop-shadow(0 0 18px rgba(251,250,242,0.6))",
              }}
            />
          </>
        )}
        {t >= 20.85 && <Mark t={t} />}
        {/* product name */}
        <div style={{ position: "absolute", left: 0, right: 0, top: LOCK.cy + 150, display: "flex", justifyContent: "center" }}>
          <MaskLine k={flowK} height={104}>
            <div style={{ ...head(96), letterSpacing: "-0.04em", ...heatText, padding: "0 8px" }}>Flow</div>
          </MaskLine>
        </div>
      </AbsoluteFill>

      {/* tagline (peak) */}
      <div style={{ position: "absolute", left: 0, right: 0, top: LOCK.cy + 282, display: "flex", justifyContent: "center" }}>
        <MaskLine k={tagK} height={52}>
          <div style={{ ...head(42), color: C.creamDim, letterSpacing: "-0.025em" }}>Motion design that captures attention.</div>
        </MaskLine>
      </div>

      {/* send cue (end) */}
      <div style={{ position: "absolute", left: 0, right: 0, top: 690, display: "flex", justifyContent: "center" }}>
        <MaskLine k={sendK} height={76}>
          <div style={{ ...head(64), letterSpacing: "-0.035em" }}>Send this to whoever runs your launch.</div>
        </MaskLine>
      </div>
      <div style={{ position: "absolute", left: 0, right: 0, top: 808, display: "flex", justifyContent: "center" }}>
        <div
          style={{
            height: 64,
            padding: "0 30px",
            borderRadius: 32,
            border: `1.5px solid ${C.glassLine}`,
            background: "rgba(251,250,242,0.06)",
            display: "flex",
            alignItems: "center",
            fontFamily: FONT,
            fontWeight: 500,
            fontSize: 30,
            letterSpacing: "-0.01em",
            color: C.cream,
            transform: `scale(${0.8 + 0.2 * url})`,
            opacity: Math.min(1, url * 1.5),
          }}
        >
          ozendigital.co
        </div>
      </div>
    </AbsoluteFill>
  );
};
