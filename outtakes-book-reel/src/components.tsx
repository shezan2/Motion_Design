import React, { CSSProperties } from "react";
import { AbsoluteFill, Img, staticFile } from "remotion";
import { C, display, ui } from "./brand";
import { E, clamp01, life, mix, ramp, sp } from "./motion";

// ---------------------------------------------------------------- type
// One line of display type that rises out of a mask on a spring and leaves upward.
export const Line: React.FC<{
  t: number;
  tin: number;
  tout?: number;
  size: number;
  color?: string;
  style?: CSSProperties;
  children: React.ReactNode;
}> = ({ t, tin, tout, size, color = C.white, style, children }) => {
  const [pin, pout] = life(t, tin, tout, 0.55, 0.26);
  if (pin <= 0 || pout >= 1) return null;
  const y = (1 - pin) * 108 - pout * 108;
  return (
    <div style={{ overflow: "hidden", padding: "0.06em 0.04em 0.1em", margin: "-0.06em -0.04em -0.1em" }}>
      <div
        style={{
          ...display,
          fontSize: size,
          color,
          transform: `translateY(${y}%)`,
          filter: `blur(${(1 - pin) * 8 + pout * 6}px)`,
          whiteSpace: "nowrap",
          ...style,
        }}
      >
        {children}
      </div>
    </div>
  );
};

// ---------------------------------------------------------------- photos
type Pos = { land: string; port: string };
export const PHOTO_POS: Record<string, Pos> = {
  "tackle-night": { land: "50% 40%", port: "58% 50%" },
  "celebrate-run": { land: "50% 35%", port: "46% 40%" },
  "point-orange": { land: "50% 30%", port: "40% 40%" },
  "celebrate-fists": { land: "50% 35%", port: "50% 40%" },
  "kids-duel": { land: "50% 45%", port: "50% 50%" },
  basketball: { land: "50% 30%", port: "50% 30%" },
  "team-talk": { land: "50% 40%", port: "50% 40%" },
};

export const Photo: React.FC<{
  name: string;
  portrait?: boolean;
  style?: CSSProperties;
  pos?: string;
}> = ({ name, portrait, style, pos }) => (
  <Img
    src={staticFile(`photos/${name}.jpg`)}
    style={{
      width: "100%",
      height: "100%",
      objectFit: "cover",
      objectPosition: pos ?? (PHOTO_POS[name] ? (portrait ? PHOTO_POS[name].port : PHOTO_POS[name].land) : "50% 40%"),
      display: "block",
      ...style,
    }}
  />
);

// A phone-camera snap: digital zoom, soft focus, blown highlights, noise, a smudge
// and the back of someone's head. Same photo as the pro version, so the flip reads.
export const BadPhoto: React.FC<{ name: string; zoom?: number; ox?: string }> = ({ name, zoom = 1.7, ox = "62% 58%" }) => (
  <AbsoluteFill style={{ overflow: "hidden", background: "#222" }}>
    <Photo
      name={name}
      pos={ox}
      style={{
        transform: `scale(${zoom}) rotate(-3deg)`,
        filter: "blur(5px) saturate(0.55) contrast(0.82) brightness(1.2)",
      }}
    />
    <AbsoluteFill
      style={{
        backgroundImage: `url(${staticFile("noise.png")})`,
        backgroundSize: "220px",
        mixBlendMode: "overlay",
        opacity: 0.85,
      }}
    />
    {/* someone's head in the way */}
    <div
      style={{
        position: "absolute",
        left: "-12%",
        bottom: "-24%",
        width: "62%",
        height: "56%",
        borderRadius: "50%",
        background: "radial-gradient(closest-side, rgba(12,10,10,0.95), rgba(12,10,10,0.75) 60%, transparent)",
        filter: "blur(10px)",
      }}
    />
    {/* finger smudge */}
    <div
      style={{
        position: "absolute",
        right: "-8%",
        top: "6%",
        width: "45%",
        height: "38%",
        borderRadius: "50%",
        background: "radial-gradient(closest-side, rgba(255,240,220,0.5), transparent)",
        filter: "blur(18px)",
      }}
    />
  </AbsoluteFill>
);

// ---------------------------------------------------------------- shutter
// Camera-shutter blades: close fast, hold a beat, open. The film's signature cut.
export const Shutter: React.FC<{ t: number; at: number; hold?: number; stay?: boolean }> = ({
  t,
  at,
  hold = 0.04,
  stay = false,
}) => {
  const close = ramp(t, at - 0.06, 0.06, E.in);
  const open = stay ? 0 : ramp(t, at + hold, 0.14, E.out);
  const k = clamp01(close - open);
  if (k <= 0) return null;
  const half: CSSProperties = { position: "absolute", left: 0, right: 0, height: "50.5%", background: "#050506" };
  return (
    <AbsoluteFill style={{ pointerEvents: "none" }}>
      <div style={{ ...half, top: 0, transform: `translateY(${(k - 1) * 100}%)` }} />
      <div style={{ ...half, bottom: 0, transform: `translateY(${(1 - k) * 100}%)` }} />
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- device
// A generic phone (no brand marks). Children are laid out on a 390 x 845 logical screen.
export const SCREEN_W = 390;
export const SCREEN_H = 845;
export const Device: React.FC<{ h: number; children: React.ReactNode; style?: CSSProperties }> = ({
  h,
  children,
  style,
}) => {
  const w = (h * 9) / 19.5;
  const bezel = h * 0.016;
  const k = (w - bezel * 2) / SCREEN_W;
  return (
    <div
      style={{
        width: w,
        height: h,
        borderRadius: h * 0.075,
        background: "linear-gradient(160deg, #3a3940, #141417 40%, #26252b)",
        padding: bezel,
        boxShadow:
          "0 60px 120px rgba(0,0,0,0.55), 0 20px 40px rgba(0,0,0,0.35), inset 0 0 0 1.5px rgba(255,255,255,0.14)",
        ...style,
      }}
    >
      <div
        style={{
          width: "100%",
          height: "100%",
          borderRadius: h * 0.062,
          overflow: "hidden",
          position: "relative",
          background: C.bg,
        }}
      >
        <div
          style={{
            width: SCREEN_W,
            height: SCREEN_H,
            transform: `scale(${k})`,
            transformOrigin: "0 0",
            position: "absolute",
            left: 0,
            top: 0,
          }}
        >
          {children}
        </div>
        {/* camera island */}
        <div
          style={{
            position: "absolute",
            top: h * 0.012,
            left: "50%",
            width: w * 0.3,
            height: h * 0.034,
            transform: "translateX(-50%)",
            borderRadius: 999,
            background: "#000",
          }}
        />
      </div>
    </div>
  );
};

export const StatusBar: React.FC<{ dark?: boolean }> = ({ dark }) => (
  <div
    style={{
      ...ui,
      height: 50,
      padding: "16px 30px 0",
      display: "flex",
      justifyContent: "space-between",
      fontSize: 15,
      fontWeight: 650,
      color: dark ? C.ink : C.white,
    }}
  >
    <span>4:12</span>
    <span style={{ letterSpacing: 2 }}>●●● ▮</span>
  </div>
);

// Fingertip tap: a soft ring that blooms and fades. x, y in screen coordinates.
export const Tap: React.FC<{ t: number; at: number; x: number; y: number }> = ({ t, at, x, y }) => {
  const p = (t - at) / 0.45;
  if (p < -0.25 || p > 1) return null;
  const down = clamp01((t - (at - 0.12)) / 0.12);
  const bloom = clamp01(p);
  return (
    <div
      style={{
        position: "absolute",
        left: x - 26,
        top: y - 26,
        width: 52,
        height: 52,
        borderRadius: "50%",
        background: "rgba(255,255,255,0.32)",
        border: "2px solid rgba(255,255,255,0.6)",
        transform: `scale(${mix(0.6, 1, down) + bloom * 0.6})`,
        opacity: p < 0 ? down * 0.9 : 0.9 * (1 - bloom),
        zIndex: 50,
      }}
    />
  );
};

// Small helper so springs read naturally at call sites.
export const enter = (t: number, at: number, dur = 0.55) => sp(t, at, dur);
