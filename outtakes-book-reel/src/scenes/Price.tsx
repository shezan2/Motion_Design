import React from "react";
import { AbsoluteFill } from "remotion";
import { C, display, label } from "../brand";
import { Line } from "../components";
import { E, clamp01, life, mix, ramp, sp, spinValue, useLayout, useT } from "../motion";
import TL from "../timeline.json";
import { PhotoWall, WALL } from "./Opening";

const T = TL.t;

// One odometer column. `value` is continuous: 23.4 shows 3 sliding to 4.
const Digit: React.FC<{ value: number; vel: number; size: number; color: string }> = ({ value, vel, size, color }) => {
  const smear = Math.min(0.35, Math.abs(vel) * 0.012) * size;
  const shadows = smear > 0.5 ? [1, 2, 3].map((k) => `0 ${(-smear * k) / 3}px 0 ${color}33`).join(",") : "none";
  return (
    <span
      style={{
        display: "inline-block",
        height: size,
        overflow: "hidden",
        verticalAlign: "top",
        position: "relative",
      }}
    >
      <span style={{ display: "block", transform: `translateY(${-value * size}px)` }}>
        {Array.from({ length: 50 }).map((_, i) => (
          <span key={i} style={{ display: "block", height: size, lineHeight: `${size}px`, textShadow: shadows }}>
            {i % 10}
          </span>
        ))}
      </span>
    </span>
  );
};

export const Price: React.FC = () => {
  const t = useT();
  const { portrait } = useLayout();

  const dim = sp(t, T.s3 + 0.35, 0.9);
  const leave = ramp(t, T.s4 - 0.3, 0.4, E.in);
  const qSize = portrait ? 116 : 150;
  const pSize = portrait ? 300 : 380;

  // odometer
  const tens = spinValue(t, T.spinFrom, T.land10, 23);
  const ones = spinValue(t, T.spinFrom, T.land1, 35);
  const dt = 1 / 240;
  const vTens = (spinValue(t + dt, T.spinFrom, T.land10, 23) - tens) / dt;
  const vOnes = (spinValue(t + dt, T.spinFrom, T.land1, 35) - ones) / dt;
  const glow = t >= T.land1 ? Math.exp(-(t - T.land1) * 3.2) : 0;

  const strike = ramp(t, T.strike, 0.2, E.out);
  const [qIn, qOut] = life(t, T.q, T.priceIn, 0.55, 0.3);
  const [pIn, pOut] = life(t, T.priceIn + 0.15, T.s4 - 0.28, 0.7, 0.3);

  return (
    <AbsoluteFill style={{ background: C.bg }}>
      <AbsoluteFill
        style={{
          opacity: mix(1, 0.2, dim) * (1 - leave),
          filter: `blur(${dim * 4}px)`,
        }}
      >
        <PhotoWall p={sp(t, T.s3, 0.95)} names={WALL} />
      </AbsoluteFill>
      <AbsoluteFill
        style={{ background: `radial-gradient(55% 55% at 50% 50%, ${C.bg}ee 0%, ${C.bg}99 60%, transparent 100%)`, opacity: dim }}
      />

      {/* the myth */}
      {qIn > 0 && qOut < 1 ? (
        <AbsoluteFill
          style={{
            alignItems: "center",
            justifyContent: "center",
            transform: `translateY(${-qOut * 120}px) scale(${mix(1, 0.94, qOut)})`,
            opacity: 1 - qOut,
          }}
        >
          <div style={{ textAlign: "center" }}>
            <Line t={t} tin={T.q} size={qSize} style={{ textAlign: "center" }}>
              PROS COST
            </Line>
            <Line t={t} tin={T.q + 0.4} size={qSize} style={{ textAlign: "center" }}>
              <span style={{ position: "relative", opacity: mix(1, 0.45, strike) }}>
                A FORTUNE?
                <span
                  style={{
                    position: "absolute",
                    left: "-3%",
                    right: "-3%",
                    top: "46%",
                    height: qSize * 0.1,
                    background: C.green,
                    borderRadius: 99,
                    transform: `scaleX(${strike})`,
                    transformOrigin: "0 50%",
                  }}
                />
              </span>
            </Line>
          </div>
        </AbsoluteFill>
      ) : null}

      {/* the answer */}
      {pIn > 0 && pOut < 1 ? (
        <AbsoluteFill
          style={{
            alignItems: "center",
            justifyContent: "center",
            transform: `translateY(${(1 - pIn) * 140 - pOut * 100}px) scale(${mix(1.06, 1, pIn) * mix(1, 0.92, pOut)})`,
            opacity: clamp01(pIn * 1.4) * (1 - pOut),
            filter: `blur(${(1 - pIn) * 10 + pOut * 8}px)`,
          }}
        >
          <div style={{ textAlign: "center" }}>
            <div style={{ ...label, fontSize: portrait ? 46 : 56, color: C.green, marginBottom: portrait ? 10 : 6 }}>
              TEAM SHOOTS FROM
            </div>
            <div
              style={{
                ...display,
                fontSize: pSize,
                lineHeight: 1,
                height: pSize,
                display: "flex",
                justifyContent: "center",
                color: C.white,
                letterSpacing: "-0.04em",
                textShadow: `0 0 ${80 * glow}px rgba(116,242,96,${0.55 * glow})`,
              }}
            >
              <span style={{ fontSize: pSize * 0.55, lineHeight: `${pSize * 0.9}px`, marginRight: pSize * 0.04 }}>S$</span>
              <span style={{ color: C.green, display: "flex" }}>
                <Digit value={tens} vel={vTens} size={pSize} color={C.green} />
                <Digit value={ones} vel={vOnes} size={pSize} color={C.green} />
              </span>
            </div>
            <div style={{ height: portrait ? 40 : 34 }} />
            <div style={{ display: "flex", justifyContent: "center" }}>
              <Line t={t} tin={T.audience} size={portrait ? 40 : 40} color={C.muted} style={{ fontWeight: 600 }}>
                FOR TEAMS, CLUBS &amp; ATHLETES
              </Line>
            </div>
          </div>
        </AbsoluteFill>
      ) : null}
    </AbsoluteFill>
  );
};
