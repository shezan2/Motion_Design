import React from "react";
import { AbsoluteFill } from "remotion";
import { E, lerp, r, spring } from "../anim";
import { Aurora, C, FONT, head, Heart, MaskLine, Plane } from "../components";

// 10–20 s. TURN: one frame that keeps changing shape, one Ozen Flow service per shape.
// Brand assets (1:1) → Social posts (9:16) → Product videos (16:9) → Ad creatives (three sizes).

const FX = 1300;
const FY = 540;

const SERVICES = [
  { label: "Brand assets", t: 10.0 },
  { label: "Social posts", t: 12.5 },
  { label: "Product videos", t: 15.0 },
  { label: "Ad creatives", t: 17.5 },
];

// frame size per state; each morph runs 0.55 s and starts just before the beat
const SHAPES = [
  { w: 540, h: 540, rad: 44 },
  { w: 372, h: 700, rad: 58 },
  { w: 920, h: 518, rad: 30 },
];
const frameAt = (t: number) => {
  // enters from the launch button (380 x 116, radius 58)
  const k0 = r(t, 9.5, 10.15, 0, 1, E.inOut);
  let w = lerp(380, SHAPES[0].w, k0);
  let h = lerp(116, SHAPES[0].h, k0);
  let rad = lerp(58, SHAPES[0].rad, k0);
  for (let i = 1; i < SHAPES.length; i++) {
    const k = r(t, SERVICES[i].t - 0.2, SERVICES[i].t + 0.38, 0, 1, E.inOut);
    w = lerp(w, SHAPES[i].w, k);
    h = lerp(h, SHAPES[i].h, k);
    rad = lerp(rad, SHAPES[i].rad, k);
  }
  return { w, h, rad };
};

// --- contents ---------------------------------------------------------------------------------
const BrandMark: React.FC<{ t: number }> = ({ t }) => {
  const ring = r(t, 10.2, 10.9, 0, 1, E.soft);
  const sq = spring(t, 10.75, 0.5, 0.7);
  const spin = r(t, 11.75, 12.2, 0, 90, E.inOut);
  const word = r(t, 11.1, 11.6, 0, 1, E.out);
  return (
    <AbsoluteFill style={{ alignItems: "center", justifyContent: "center" }}>
      <div style={{ position: "relative", width: 180, height: 180, transform: `rotate(${spin}deg)`, marginTop: -40 }}>
        <svg width={180} height={180} viewBox="0 0 180 180" style={{ position: "absolute" }}>
          <circle cx={90} cy={90} r={76} fill="none" stroke={C.cream} strokeWidth={14} pathLength={1} strokeDasharray={1} strokeDashoffset={1 - ring} transform="rotate(-90 90 90)" strokeLinecap="round" />
        </svg>
        <div
          style={{
            position: "absolute",
            left: 90 - 34,
            top: 90 - 34,
            width: 68,
            height: 68,
            borderRadius: 14,
            background: C.cream,
            transform: `scale(${sq}) rotate(${45 * sq}deg)`,
          }}
        />
      </div>
      <MaskLine k={word} height={60} style={{ marginTop: 34 }}>
        <div style={{ ...head(48), letterSpacing: "-0.03em" }}>Your brand</div>
      </MaskLine>
    </AbsoluteFill>
  );
};

const PostTile: React.FC<{ hue: number; liked?: number }> = ({ hue, liked = 0 }) => (
  <div style={{ width: 316, height: 400, borderRadius: 26, overflow: "hidden", position: "relative", marginBottom: 18, background: "#1a1a1d" }}>
    <div style={{ position: "absolute", left: 0, top: 0, width: 316, height: 316, filter: `hue-rotate(${hue}deg)` }}>
      <Aurora rise={0.9} w={316} h={316} />
    </div>
    <div style={{ position: "absolute", left: 20, bottom: 26, display: "flex", gap: 18, alignItems: "center" }}>
      <Heart size={34} color={liked > 0.5 ? "#E8694A" : C.creamDim} style={{ transform: `scale(${1 + 0.35 * Math.sin(Math.PI * Math.min(1, liked))})` }} />
      <Plane size={32} color={C.creamDim} />
    </div>
  </div>
);

const Social: React.FC<{ t: number }> = ({ t }) => {
  const scroll = r(t, 12.6, 13.55, 0, 1, E.soft);
  const liked = r(t, 13.72, 14.0, 0, 1, E.out);
  const fly = r(t, 14.3, 14.85, 0, 1, E.in);
  const y = -836 * scroll; // two tiles up
  return (
    <AbsoluteFill style={{ alignItems: "center", paddingTop: 28 }}>
      <div style={{ transform: `translateY(${y + 836}px)` }}>
        <PostTile hue={-30} />
        <PostTile hue={20} />
        <PostTile hue={0} liked={liked} />
        <PostTile hue={-50} />
      </div>
      {/* paper plane leaves the centred post: "send" */}
      {fly > 0 && fly < 1 && (
        <Plane
          size={46}
          color={C.cream}
          style={{ position: "absolute", left: 86 + 520 * fly, top: 386 - 520 * fly, transform: `rotate(${-10 * fly}deg) scale(${1 + fly})`, opacity: 1 - fly * 0.6 }}
        />
      )}
    </AbsoluteFill>
  );
};

const Product: React.FC<{ t: number }> = ({ t }) => {
  const tilt = r(t, 15.05, 16.2, 1, 0, E.soft);
  const scrub = r(t, 15.15, 17.45, 0, 1, E.linear);
  const play = r(t, 15.1, 15.3, 0, 1, E.out);
  return (
    <AbsoluteFill style={{ perspective: 1400 }}>
      <div
        style={{
          position: "absolute",
          left: 140,
          top: 56,
          width: 640,
          height: 360,
          borderRadius: 18,
          background: "#18181B",
          border: `1.5px solid ${C.glassLine}`,
          boxShadow: "0 40px 90px rgba(0,0,0,0.55)",
          transform: `rotateX(${16 * tilt}deg) rotateY(${-22 * tilt}deg) translateZ(${-60 * tilt}px)`,
          overflow: "hidden",
        }}
      >
        <div style={{ display: "flex", gap: 8, padding: "14px 16px" }}>
          {[0, 1, 2].map((i) => (
            <div key={i} style={{ width: 11, height: 11, borderRadius: 6, background: C.g3 }} />
          ))}
        </div>
        <div style={{ position: "absolute", left: 16, top: 44, width: 130, bottom: 16, borderRadius: 10, background: "rgba(251,250,242,0.05)" }} />
        <div style={{ position: "absolute", left: 162, top: 44, right: 16, height: 150, borderRadius: 12, overflow: "hidden" }}>
          <Aurora rise={0.8} w={462} h={150} />
        </div>
        {[0, 1, 2].map((i) => (
          <div
            key={i}
            style={{
              position: "absolute",
              left: 162 + i * 158,
              top: 210,
              width: 146,
              height: 118,
              borderRadius: 12,
              background: "rgba(251,250,242,0.06)",
              transform: `translateY(${(1 - spring(t, 15.5 + i * 0.12, 0.5, 0.8)) * 30}px)`,
              opacity: spring(t, 15.5 + i * 0.12, 0.5, 0.8),
            }}
          />
        ))}
      </div>
      {/* player bar */}
      <div style={{ position: "absolute", left: 40, right: 40, bottom: 34, display: "flex", alignItems: "center", gap: 18 }}>
        <svg width={26} height={26} viewBox="0 0 26 26">
          {play < 0.5 ? (
            <path d="M6 3 L22 13 L6 23 Z" fill={C.cream} />
          ) : (
            <g fill={C.cream}>
              <rect x={5} y={3} width={6} height={20} rx={2} />
              <rect x={15} y={3} width={6} height={20} rx={2} />
            </g>
          )}
        </svg>
        <div style={{ flex: 1, height: 6, borderRadius: 3, background: "rgba(251,250,242,0.18)", overflow: "hidden" }}>
          <div style={{ width: `${scrub * 100}%`, height: 6, background: C.cream }} />
        </div>
      </div>
    </AbsoluteFill>
  );
};

// The ad's copy and button; the montage re-uses it so its first frame is the ads, unchanged
export const AdFace: React.FC<{ w: number; opacity?: number }> = ({ w, opacity = 1 }) => (
  <div style={{ position: "absolute", left: 24, right: 24, bottom: 24, opacity }}>
    <div style={{ ...head(w > 280 ? 34 : 30), letterSpacing: "-0.03em", marginBottom: 14 }}>Your ad here.</div>
    <div
      style={{
        display: "inline-flex",
        height: 40,
        padding: "0 18px",
        alignItems: "center",
        borderRadius: 20,
        background: C.cream,
        color: "#111",
        fontFamily: FONT,
        fontWeight: 500,
        fontSize: 18,
      }}
    >
      Get started
    </div>
  </div>
);

// Three ad sizes, each the same ad re-laid out
export const ADS = [
  { w: 300, h: 300, x: FX - 330, t: 17.55 },
  { w: 300, h: 375, x: FX, t: 17.8 },
  { w: 252, h: 448, x: FX + 300, t: 18.05 },
];

const Ads: React.FC<{ t: number }> = ({ t }) => {
  const gather = r(t, 19.25, 19.85, 0, 1, E.in);
  const shift = r(t, 18.7, 19.15, 0, 1, E.inOut);
  return (
    <>
      {ADS.map((a, i) => {
        const s = spring(t, a.t, 0.48, 0.74);
        const x = lerp(a.x, 960, gather);
        const y = lerp(FY, 572, gather);
        const scale = s * (1 - gather);
        return (
          <div
            key={i}
            style={{
              position: "absolute",
              left: x - a.w / 2,
              top: y - a.h / 2,
              width: a.w,
              height: a.h,
              borderRadius: 26,
              overflow: "hidden",
              transform: `scale(${scale})`,
              boxShadow: "0 30px 70px rgba(0,0,0,0.5)",
            }}
          >
            <Aurora rise={0.62 + 0.25 * shift} w={a.w} h={a.h} />
            <AdFace w={a.w} />
          </div>
        );
      })}
    </>
  );
};

export const Turn: React.FC<{ t: number }> = ({ t }) => {
  const { w, h, rad } = frameAt(t);
  const split = r(t, 17.35, 17.6, 0, 1, E.in); // the single frame hands over to three ads
  const listOut = r(t, 18.7, 19.15, 0, 1, E.inOut); // gone before the montage takes over at 19.25
  const active = SERVICES.reduce((acc, s, i) => (t >= s.t ? i : acc), 0);
  const frameIn = r(t, 9.5, 9.7, 0, 1, E.linear);

  return (
    <AbsoluteFill>
      {/* service list: the current one bright, earlier ones dimmed */}
      <div style={{ position: "absolute", left: 120, top: 540 - 2 * 104, transform: `translateX(${-60 * listOut})`, opacity: 1 - listOut }}>
        {SERVICES.map((s, i) => {
          const k = r(t, s.t, s.t + 0.5, 0, 1, E.out);
          const dim = i < active ? 0.3 : 1;
          return (
            <MaskLine key={s.label} k={k} height={104}>
              <div style={{ ...head(88), opacity: dim, letterSpacing: "-0.04em" }}>{s.label}</div>
            </MaskLine>
          );
        })}
      </div>

      {/* the morphing frame */}
      {split < 1 && (
        <div
          style={{
            position: "absolute",
            left: FX - w / 2,
            top: FY - h / 2,
            width: w,
            height: h,
            borderRadius: rad,
            overflow: "hidden",
            background: "#141416",
            border: `1.5px solid ${C.glassLine}`,
            boxShadow: "0 40px 100px rgba(0,0,0,0.5)",
            opacity: frameIn * (1 - split),
            transform: `scale(${1 - 0.08 * split})`,
          }}
        >
          {/* the launch button's blue melts away as the frame opens */}
          <div style={{ position: "absolute", inset: 0, background: C.cobalt, opacity: r(t, 9.95, 10.35, 1, 0, E.inOut) }} />
          {t >= 10 && t < 12.6 && (
            <div style={{ position: "absolute", inset: 0, opacity: r(t, 12.25, 12.45, 1, 0, E.linear) }}>
              <Aurora rise={0.75} w={w} h={h} style={{ opacity: r(t, 9.95, 10.3, 0, 1, E.linear) }} />
              <BrandMark t={t} />
            </div>
          )}
          {t >= 12.3 && t < 15.1 && (
            <div style={{ position: "absolute", inset: 0, opacity: r(t, 12.3, 12.55, 0, 1, E.linear) * r(t, 14.85, 15.0, 1, 0, E.linear) }}>
              <Social t={t} />
            </div>
          )}
          {t >= 14.9 && (
            <div style={{ position: "absolute", inset: 0, opacity: r(t, 14.9, 15.15, 0, 1, E.linear) }}>
              <Product t={t} />
            </div>
          )}
        </div>
      )}
      {t >= 17.5 && <Ads t={t} />}
    </AbsoluteFill>
  );
};
