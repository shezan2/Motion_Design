import React from "react";
import { AbsoluteFill } from "remotion";
import { E, lerp, r, spring } from "../anim";
import { Aurora, C, head, heatText, MaskLine } from "../components";

// 0–3 s. STOP + STAY: a feed of flat grey posts flies past, one stops, blooms into the
// Ozen arc and fills the frame. "Static gets scrolled." becomes "Motion gets watched."

const FX = 1330; // feed column centre
const CW = 640;
const CH = 380;
const PITCH = 416;
const T0 = -0.5; // scroll starts (used by the loop tail)
const T1 = 1.25; // scroll lands
const D = 4400;

// Momentum scroll: fast at first, decelerating to a stop on the hero card.
export const scrollP = (t: number) => {
  if (t >= T1) return 0;
  const s = Math.max(0, (t - T0) / (T1 - T0));
  return -D * Math.pow(1 - s, 5);
};
export const scrollV = (t: number) => {
  if (t >= T1) return 0;
  const s = Math.max(0, (t - T0) / (T1 - T0));
  return (D * 5 * Math.pow(1 - s, 4)) / (T1 - T0);
};

const DullPost: React.FC<{ i: number }> = ({ i }) => {
  const wide = i % 3 === 0;
  return (
    <div style={{ position: "absolute", inset: 0, background: C.g1, borderRadius: 28, padding: 28, boxSizing: "border-box" }}>
      <div style={{ display: "flex", alignItems: "center", gap: 14 }}>
        <div style={{ width: 44, height: 44, borderRadius: 22, background: C.g3 }} />
        <div style={{ width: 150 + (i % 4) * 30, height: 14, borderRadius: 7, background: C.g3 }} />
      </div>
      <div
        style={{
          marginTop: 22,
          height: 200,
          borderRadius: 16,
          background: C.g2,
          display: "flex",
          alignItems: "center",
          justifyContent: "center",
        }}
      >
        {/* the universal "image goes here" glyph */}
        <svg width={92} height={70} viewBox="0 0 46 35">
          <rect x={1} y={1} width={44} height={33} rx={5} fill="none" stroke={C.g3} strokeWidth={2.4} />
          <circle cx={14} cy={12} r={4} fill={C.g3} />
          <path d="M4 31 L17 19 L25 26 L32 18 L43 31 Z" fill={C.g3} />
        </svg>
      </div>
      <div style={{ marginTop: 22, width: wide ? 460 : 380, height: 14, borderRadius: 7, background: C.g3 }} />
      <div style={{ marginTop: 12, width: wide ? 300 : 240, height: 14, borderRadius: 7, background: C.g2 }} />
    </div>
  );
};

export const Feed: React.FC<{ t: number }> = ({ t }) => {
  const p = scrollP(t);
  const blur = Math.min(22, scrollV(t) / 380);

  // hero card: lands, blooms (1.25–1.9), then grows to the full frame (2.3–3.0)
  const bloom = r(t, 1.22, 1.95, 0, 1, E.soft);
  const grow = r(t, 2.25, 3.0, 0, 1, E.inOut);
  const land = spring(t, T1, 0.5, 0.62); // a small settle when the scroll stops
  const landBump = (1 - land) * (t >= T1 ? 1 : 0);
  const hx = lerp(FX, 960, grow);
  const hy = lerp(540, 540, grow);
  const hw = lerp(CW, 1920, grow) * (1 + 0.04 * bloom * (1 - grow));
  const hh = lerp(CH, 1080, grow) * (1 + 0.04 * bloom * (1 - grow));
  const hr = lerp(28, 0, grow);
  const heroRise = lerp(lerp(0.35, 0.95, bloom), 0.6, grow);

  // neighbours leave once the hero is chosen
  const leave = r(t, 1.32, 1.95, 0, 1, E.in);

  // headline
  const l1 = t < 1.3 ? 1 : r(t, 1.3, 1.46, 1, 2, E.in); // "Static" out
  const l1b = r(t, 1.4, 1.85, 0, 1, E.out); // "Motion" in
  const l3 = t < 1.55 ? 1 : r(t, 1.55, 1.71, 1, 2, E.in); // "scrolled." out
  const l3b = r(t, 1.65, 2.1, 0, 1, E.out); // "watched." in
  const exit = (d: number) => (t < 2.68 + d ? 0 : r(t, 2.68 + d, 2.9 + d, 0, 1, E.in));
  const LH = 172;
  const size = 160;

  return (
    <AbsoluteFill>
      {/* feed, with vertical motion blur from scroll speed */}
      <svg width={0} height={0} style={{ position: "absolute" }}>
        <filter id="vblur" x="-5%" y="-30%" width="110%" height="160%">
          <feGaussianBlur stdDeviation={`0 ${blur.toFixed(2)}`} />
        </filter>
      </svg>
      <AbsoluteFill style={{ filter: blur > 0.3 ? "url(#vblur)" : undefined }}>
        {Array.from({ length: 16 }, (_, k) => k - 13).map((i) => {
          if (i === 0) return null;
          const y = 540 + i * PITCH - p + landBump * -10;
          if (y < -300 || y > 1380) return null;
          const off = i < 0 ? -380 * leave : 380 * leave;
          return (
            <div
              key={i}
              style={{
                position: "absolute",
                left: FX - CW / 2,
                top: y - CH / 2 + off,
                width: CW,
                height: CH,
                opacity: 1 - leave,
              }}
            >
              <DullPost i={i} />
            </div>
          );
        })}
        {/* hero card */}
        <div
          style={{
            position: "absolute",
            left: hx - hw / 2,
            top: hy - hh / 2 - p + landBump * -10,
            width: hw,
            height: hh,
            borderRadius: hr,
            overflow: "hidden",
          }}
        >
          <div style={{ position: "absolute", left: (hw - CW) / 2, top: (hh - CH) / 2, width: CW, height: CH, opacity: 1 - bloom }}>
            <DullPost i={0} />
          </div>
          <div
            style={{
              position: "absolute",
              inset: 0,
              clipPath: `circle(${bloom * 75}% at 50% 50%)`,
            }}
          >
            <Aurora rise={heroRise} w={hw} h={hh} />
          </div>
        </div>
      </AbsoluteFill>

      {/* headline */}
      <div style={{ position: "absolute", left: 120, top: 540 - (LH * 3) / 2 }}>
        <MaskLine k={l1} height={LH}>
          <div style={head(size)}>Static</div>
        </MaskLine>
        <div style={{ position: "absolute", top: 0, left: 0 }}>
          <MaskLine k={exit(0) ? 1 + exit(0) : l1b} height={LH}>
            <div style={{ ...head(size), ...heatText, paddingRight: 12 }}>Motion</div>
          </MaskLine>
        </div>
        <MaskLine k={1 + exit(0.04)} height={LH}>
          <div style={head(size)}>gets</div>
        </MaskLine>
        <div style={{ position: "relative" }}>
          <MaskLine k={l3} height={LH}>
            <div style={head(size)}>scrolled.</div>
          </MaskLine>
          <div style={{ position: "absolute", top: 0, left: 0 }}>
            <MaskLine k={exit(0.08) ? 1 + exit(0.08) : l3b} height={LH}>
              <div style={head(size)}>watched.</div>
            </MaskLine>
          </div>
        </div>
      </div>
    </AbsoluteFill>
  );
};
