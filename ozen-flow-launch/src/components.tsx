import React, { CSSProperties } from "react";
import { AbsoluteFill, continueRender, delayRender, staticFile } from "remotion";
import logo from "./logo.json";

// Ozen Branding Package tokens, sampled from the supplied frames (grainy heat-to-cobalt arc over near-black).
export const C = {
  bg: "#111111",
  cream: "#FBFAF2",
  creamDim: "rgba(251,250,242,0.62)",
  creamFaint: "rgba(251,250,242,0.32)",
  cobalt: "#2F62E0",
  cobaltDeep: "#173FA6",
  orange: "#C9823D",
  gold: "#D7B248",
  lilac: "#8A78A6",
  // the "static" feed: deliberately flat greys
  g1: "#1E1E21",
  g2: "#2A2A2E",
  g3: "#38383D",
  glass: "rgba(251,250,242,0.06)",
  glassLine: "rgba(251,250,242,0.16)",
};

export const FONT = "Geist, sans-serif";

const fontHandle = delayRender("Loading Geist");
new FontFace("Geist", `url(${staticFile("fonts/geist.woff2")}) format('woff2')`, { weight: "100 900" })
  .load()
  .then((f) => {
    document.fonts.add(f);
    continueRender(fontHandle);
  })
  .catch((e) => {
    console.error(e);
    continueRender(fontHandle);
  });

export const head = (size: number): CSSProperties => ({
  fontFamily: FONT,
  fontWeight: 500,
  fontSize: size,
  letterSpacing: "-0.045em",
  lineHeight: 1,
  color: C.cream,
  whiteSpace: "nowrap",
});

// The Ozen arc: a dark dome rising from below the frame, ringed cobalt -> lilac -> heat -> cream
// (sampled from the Primary Logo panel). rise 0 = the dome fills the frame, 1 = the full brand arc.
export const auroraCss = (rise: number) => {
  const k = 1 + 1.9 * Math.pow(1 - rise, 1.4);
  const ring = `radial-gradient(ellipse ${92 * k}% ${150 * k}% at 44% 112%, #111111 0%, #111111 49%, #0F1B3A 53%, #1E47B0 57%, #2F62E0 60%, #6F6FB4 65%, #9A7690 69%, #C2824E 74%, #D9A75A 78%, #E2CF92 84%, #E9E6CE 92%, #ECEAD9 100%)`;
  const lobe = `radial-gradient(ellipse 48% 40% at 96% ${118 - 36 * rise}%, rgba(47,98,224,${0.85 * rise}) 0%, rgba(47,98,224,0) 72%)`;
  return `${lobe}, ${ring}`;
};

export const Aurora: React.FC<{ rise: number; w: number; h: number; style?: CSSProperties }> = ({
  rise,
  w,
  h,
  style,
}) => {
  const m = Math.max(w, h);
  return (
    <div style={{ position: "absolute", width: w, height: h, overflow: "hidden", background: C.bg, ...style }}>
      <div
        style={{
          position: "absolute",
          left: -0.05 * m,
          top: -0.05 * m,
          width: w + 0.1 * m,
          height: h + 0.1 * m,
          background: auroraCss(rise),
          filter: `blur(${0.018 * m}px)`,
        }}
      />
    </div>
  );
};

// Film grain at 30 updates a second, so it reads as texture instead of fizz at 120 fps.
export const Grain: React.FC<{ t: number; opacity?: number }> = ({ t, opacity = 0.14 }) => {
  const seed = Math.floor(t * 30);
  return (
    <AbsoluteFill style={{ mixBlendMode: "overlay", opacity, pointerEvents: "none" }}>
      <svg width="100%" height="100%">
        <filter id={`grain${seed}`}>
          <feTurbulence type="fractalNoise" baseFrequency="0.8" numOctaves={2} seed={seed} stitchTiles="stitch" />
          <feColorMatrix type="saturate" values="0" />
        </filter>
        <rect width="100%" height="100%" filter={`url(#grain${seed})`} />
      </svg>
    </AbsoluteFill>
  );
};

// A line of type that slides through a mask. k: 0 = below the mask, 1 = resting, 2 = gone above.
export const MaskLine: React.FC<{
  k: number;
  children: React.ReactNode;
  style?: CSSProperties;
  height: number;
}> = ({ k, children, style, height }) => {
  const y = k <= 1 ? (1 - k) * 110 : -(k - 1) * 110;
  return (
    <div style={{ height, overflow: "hidden", ...style }}>
      <div style={{ transform: `translateY(${y}%)`, height }}>{children}</div>
    </div>
  );
};

// Text filled with the brand arc colours.
export const heatText: CSSProperties = {
  backgroundImage: `linear-gradient(100deg, #E6DCA2 0%, #D7B248 22%, #C9823D 42%, #8A78A6 66%, #2F62E0 100%)`,
  WebkitBackgroundClip: "text",
  backgroundClip: "text",
  color: "transparent",
};

// --- the traced ÖZEN wordmark ------------------------------------------------------------------
export const LOGO_W = logo.w;
export const LOGO_H = logo.h;
// centre of the Ö's star, in wordmark units
export const STAR_C = { x: 207, y: 206 };

type Part = "bar1" | "bar2" | "o" | "zen";
export const LogoPart: React.FC<{ part: Part; scale: number; style?: CSSProperties; fill?: string }> = ({
  part,
  scale,
  style,
  fill = C.cream,
}) => (
  <svg
    width={logo.w * scale}
    height={logo.h * scale}
    viewBox={`0 0 ${logo.w} ${logo.h}`}
    style={{ position: "absolute", left: 0, top: 0, overflow: "visible", ...style }}
  >
    <g transform={logo.transform}>
      <path d={logo.parts[part]} fill={fill} />
    </g>
  </svg>
);

// Four-point star, like the one inside the Ö.
export const Star: React.FC<{ size: number; color?: string; style?: CSSProperties }> = ({
  size,
  color = C.cream,
  style,
}) => (
  <svg width={size} height={size} viewBox="-1 -1 2 2" style={style}>
    <path
      d="M0,-1 C0.09,-0.2 0.2,-0.09 1,0 C0.2,0.09 0.09,0.2 0,1 C-0.09,0.2 -0.2,0.09 -1,0 C-0.2,-0.09 -0.09,-0.2 0,-1 Z"
      fill={color}
    />
  </svg>
);

export const Cursor: React.FC<{ style?: CSSProperties; press?: number }> = ({ style, press = 0 }) => (
  <svg width={40} height={52} viewBox="0 0 20 26" style={{ overflow: "visible", ...style }}>
    <g transform={`scale(${1 - 0.12 * press})`} style={{ transformOrigin: "2px 2px" }}>
      <path
        d="M1 1 L1 20 L6 15.5 L9.5 23.5 L13 22 L9.6 14.2 L16 14.2 Z"
        fill={C.cream}
        stroke="#111"
        strokeWidth={1.2}
        strokeLinejoin="round"
      />
    </g>
  </svg>
);

export const Heart: React.FC<{ size: number; color?: string; style?: CSSProperties }> = ({
  size,
  color = C.cream,
  style,
}) => (
  <svg width={size} height={size} viewBox="0 0 24 24" style={style}>
    <path
      d="M12 21s-7.5-4.6-9.6-9.2C.9 8.4 3 4.5 6.7 4.5c2.1 0 3.5 1.2 5.3 3.2 1.8-2 3.2-3.2 5.3-3.2 3.7 0 5.8 3.9 4.3 7.3C19.5 16.4 12 21 12 21z"
      fill={color}
    />
  </svg>
);

export const Plane: React.FC<{ size: number; color?: string; style?: CSSProperties }> = ({
  size,
  color = C.cream,
  style,
}) => (
  <svg width={size} height={size} viewBox="0 0 24 24" style={style}>
    <path d="M22 2 L2 10.5 L9.5 13.2 L12.2 21 Z M22 2 L9.5 13.2" fill="none" stroke={color} strokeWidth={1.8} strokeLinejoin="round" />
  </svg>
);
