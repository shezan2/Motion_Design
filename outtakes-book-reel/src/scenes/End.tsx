import React from "react";
import { AbsoluteFill } from "remotion";
import { C, label, ui, wordmark } from "../brand";
import { E, clamp01, mix, ramp, sp, useLayout, useT } from "../motion";
import TL from "../timeline.json";

const T = TL.t;

const Rise: React.FC<{ t: number; at: number; children: React.ReactNode; style?: React.CSSProperties }> = ({
  t,
  at,
  children,
  style,
}) => {
  const p = sp(t, at, 0.6);
  if (p <= 0) return null;
  return (
    <div
      style={{
        opacity: clamp01(p * 1.6),
        transform: `translateY(${(1 - p) * 40}px)`,
        filter: `blur(${(1 - p) * 8}px)`,
        ...style,
      }}
    >
      {children}
    </div>
  );
};

export const End: React.FC = () => {
  const t = useT();
  const { portrait } = useLayout();

  const logo = sp(t, T.logo, 0.55);
  const pill = sp(t, T.cta1, 0.7);
  const url = ramp(t, T.cta2, 0.45, E.out);
  const glow = sp(t, T.logo, 2.5);

  const markSize = portrait ? 250 : 330;

  return (
    <AbsoluteFill style={{ background: C.bg, overflow: "hidden" }}>
      {/* the site's night -> violet -> sky glow, rising from below */}
      <AbsoluteFill
        style={{
          background: `radial-gradient(${portrait ? "120% 55%" : "75% 70%"} at 50% 118%, ${C.sky}55 0%, ${C.violet}55 30%, ${C.violetDeep}44 52%, transparent 78%)`,
          opacity: glow,
        }}
      />
      <AbsoluteFill
        style={{
          alignItems: "center",
          justifyContent: portrait ? "flex-start" : "center",
          paddingTop: portrait ? 420 : 0,
        }}
      >
        <div
          style={{
            ...wordmark,
            fontSize: markSize,
            color: C.white,
            lineHeight: 0.9,
            transform: `scale(${mix(1.32, 1, logo)})`,
            opacity: clamp01(logo * 2.2),
            filter: `blur(${(1 - logo) * 14}px)`,
            marginBottom: portrait ? 50 : 40,
          }}
        >
          OUTTAKES
        </div>

        <div
          style={{
            ...ui,
            background: C.green,
            color: C.ink,
            borderRadius: 999,
            fontWeight: 760,
            fontSize: portrait ? 46 : 46,
            letterSpacing: "-0.02em",
            padding: portrait ? "24px 44px" : "22px 46px",
            textAlign: "center",
            lineHeight: 1.15,
            opacity: clamp01(pill * 2),
            transform: `scale(${mix(0.6, 1, pill)})`,
            clipPath: `inset(0 ${(1 - pill) * 42}% round 999px)`,
            whiteSpace: "nowrap",
          }}
        >
          Book a photographer{portrait ? <br /> : " "}at{" "}
          <span style={{ position: "relative", fontWeight: 850 }}>
            outtakes.sg
            <span
              style={{
                position: "absolute",
                left: 0,
                right: 0,
                bottom: -2,
                height: 4,
                borderRadius: 4,
                background: C.ink,
                transform: `scaleX(${url})`,
                transformOrigin: "0 50%",
              }}
            />
          </span>
          {"  →"}
        </div>

        <Rise t={t} at={T.free} style={{ marginTop: portrait ? 56 : 46 }}>
          <div style={{ ...ui, fontSize: portrait ? 50 : 50, fontWeight: 650, color: C.white, letterSpacing: "-0.02em" }}>
            Sign-ups are free.
          </div>
        </Rise>
        <Rise t={t} at={T.send} style={{ marginTop: portrait ? 22 : 16 }}>
          <div style={{ ...label, fontSize: portrait ? 36 : 34, color: C.muted }}>SEND THIS TO YOUR CAPTAIN →</div>
        </Rise>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};
