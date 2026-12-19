import React from "react";
import { AbsoluteFill } from "remotion";
import { E, lerp, r, spring } from "../anim";
import { C, Cursor, FONT, head, MaskLine, Star } from "../components";

// 3–10 s. BUILD: "Explain it." (a flow diagram draws) → "Show it." (a dashboard assembles)
// → "Launch it." (the dashboard becomes a button that gets pressed).

const VX = 1300; // visual centre
const VY = 560;

const WORDS = [
  { text: "Explain it.", in: 3.0, out: 4.92 },
  { text: "Show it.", in: 5.0, out: 6.92 },
  { text: "Launch it.", in: 7.0, out: 9.55 },
];

const glassBox = (w: number, h: number, radius: number): React.CSSProperties => ({
  position: "absolute",
  width: w,
  height: h,
  left: -w / 2,
  top: -h / 2,
  borderRadius: radius,
  background: "rgba(24,24,27,0.72)",
  border: `1.5px solid ${C.glassLine}`,
  boxShadow: "0 30px 80px rgba(0,0,0,0.45)",
  backdropFilter: "blur(18px)",
  boxSizing: "border-box",
});

// --- Explain it: three nodes, two links, one packet --------------------------------------------
const NODES = [
  { x: VX - 270, y: VY - 140, t: 3.08, icon: "circle" },
  { x: VX + 270, y: VY - 140, t: 3.33, icon: "square" },
  { x: VX, y: VY + 190, t: 3.58, icon: "star" },
];

const Node: React.FC<{ t: number; n: (typeof NODES)[number]; collapse: number }> = ({ t, n, collapse }) => {
  const s = spring(t, n.t, 0.42, 0.7);
  const x = lerp(n.x, VX, collapse);
  const y = lerp(n.y, VY, collapse);
  const icon =
    n.icon === "circle" ? (
      <div style={{ width: 46, height: 46, borderRadius: 23, border: `5px solid ${C.cream}` }} />
    ) : n.icon === "square" ? (
      <div style={{ width: 42, height: 42, borderRadius: 10, background: C.cream, transform: "rotate(45deg)" }} />
    ) : (
      <Star size={58} />
    );
  return (
    <div style={{ position: "absolute", left: x, top: y, transform: `scale(${s * (1 - collapse)})`, opacity: Math.min(1, s * 2) }}>
      <div style={{ ...glassBox(132, 132, 34), display: "flex", alignItems: "center", justifyContent: "center" }}>{icon}</div>
    </div>
  );
};

const Explain: React.FC<{ t: number }> = ({ t }) => {
  const collapse = r(t, 4.9, 5.12, 0, 1, E.in);
  const linkA = r(t, 3.72, 4.12, 0, 1, E.soft);
  const linkB = r(t, 3.98, 4.38, 0, 1, E.soft);
  const pk = r(t, 4.3, 4.86, 0, 1, E.inOut);
  // packet path: node 0 → node 1 → node 2
  const [a, b, c] = NODES;
  const seg1 = Math.hypot(b.x - a.x, b.y - a.y);
  const seg2 = Math.hypot(c.x - b.x, c.y - b.y);
  const along = pk * (seg1 + seg2);
  const px = along < seg1 ? lerp(a.x, b.x, along / seg1) : lerp(b.x, c.x, (along - seg1) / seg2);
  const py = along < seg1 ? lerp(a.y, b.y, along / seg1) : lerp(b.y, c.y, (along - seg1) / seg2);
  const arrive = spring(t, 4.86, 0.5, 0.55);
  const linkOp = 1 - collapse;
  return (
    <AbsoluteFill>
      <svg width={1920} height={1080} style={{ position: "absolute", opacity: linkOp }}>
        <defs>
          <linearGradient id="lk" gradientUnits="userSpaceOnUse" x1={a.x} y1={0} x2={b.x} y2={0}>
            <stop offset="0" stopColor={C.gold} />
            <stop offset="1" stopColor={C.cobalt} />
          </linearGradient>
        </defs>
        <line x1={a.x + 70} y1={a.y} x2={lerp(a.x + 70, b.x - 70, linkA)} y2={b.y} stroke="url(#lk)" strokeWidth={4} strokeLinecap="round" />
        <path
          d={`M ${b.x - 30} ${b.y + 70} L ${c.x + 40} ${c.y - 70}`}
          stroke={C.creamFaint}
          strokeWidth={4}
          strokeLinecap="round"
          fill="none"
          pathLength={1}
          strokeDasharray={1}
          strokeDashoffset={1 - linkB}
        />
      </svg>
      {NODES.map((n, i) => (
        <Node key={i} t={t} n={n} collapse={collapse} />
      ))}
      {pk > 0 && pk < 1 && (
        <div
          style={{
            position: "absolute",
            left: px - 11,
            top: py - 11,
            width: 22,
            height: 22,
            borderRadius: 11,
            background: C.cream,
            boxShadow: `0 0 24px 8px rgba(215,178,72,0.7)`,
          }}
        />
      )}
      {t > 4.86 && collapse < 1 && (
        <div
          style={{
            position: "absolute",
            left: c.x - 66 - 40 * arrive,
            top: c.y - 66 - 40 * arrive,
            width: 132 + 80 * arrive,
            height: 132 + 80 * arrive,
            borderRadius: 40 + 20 * arrive,
            border: `2px solid rgba(215,178,72,${0.8 * (1 - r(t, 4.86, 5.3, 0, 1, E.linear))})`,
            boxSizing: "border-box",
          }}
        />
      )}
    </AbsoluteFill>
  );
};

// --- Show it → Launch it: one object that is a dashboard, then a button ------------------------
const BARS = [0.34, 0.52, 0.41, 0.66, 0.58, 0.78, 0.71, 0.92];

const DashButton: React.FC<{ t: number }> = ({ t }) => {
  const appear = spring(t, 5.0, 0.5, 0.86);
  const toBtn = r(t, 7.0, 7.48, 0, 1, E.inOut);
  const w = lerp(700, 380, toBtn);
  const h = lerp(440, 116, toBtn);
  const rad = lerp(30, 58, toBtn);
  const dashOp = 1 - r(t, 7.0, 7.12, 0, 1, E.linear);

  const press = t >= 8.1 ? 1 - spring(t, 8.1, 0.32, 0.6) : 0; // 1 at the instant of the press
  const pressDown = t >= 8.1 ? r(t, 8.1, 8.16, 0, 1, E.linear) * press : 0;
  const scale = (0.86 + 0.14 * appear) * (1 - 0.06 * pressDown);
  const live = r(t, 8.42, 8.7, 0, 1, E.out);
  // leaves at 9.5–9.9 by shrinking into the next scene's frame
  const leave = r(t, 9.5, 9.95, 0, 1, E.inOut);
  const lineDraw = r(t, 5.9, 6.65, 0, 1, E.soft);

  // line chart through the bar tops
  const pts = BARS.map((v, i) => [52 + i * 78 + 22, 380 - v * 250] as const);
  const dPath = pts.map(([x, y], i) => `${i ? "L" : "M"} ${x} ${y - 26}`).join(" ");

  return (
    <div
      style={{
        position: "absolute",
        left: VX,
        top: VY,
        transform: `scale(${scale * (1 - leave * 0.4)})`,
        opacity: Math.min(1, appear * 1.6) * (1 - leave),
      }}
    >
      <div
        style={{
          ...glassBox(w, h, rad),
          background: toBtn > 0.5 ? (live > 0 ? `rgba(47,98,224,${1 - 0.15 * live})` : C.cobalt) : "rgba(24,24,27,0.72)",
          border: toBtn > 0.5 ? "1.5px solid rgba(255,255,255,0.22)" : `1.5px solid ${C.glassLine}`,
          overflow: "hidden",
        }}
      >
        {/* dashboard contents */}
        <div style={{ position: "absolute", inset: 0, opacity: dashOp }}>
          <div style={{ position: "absolute", left: 40, top: 34, fontFamily: FONT, fontWeight: 500, fontSize: 28, color: C.cream, letterSpacing: "-0.02em" }}>
            Overview
          </div>
          <div
            style={{
              position: "absolute",
              right: 36,
              top: 30,
              height: 38,
              padding: "0 16px",
              borderRadius: 19,
              background: "rgba(251,250,242,0.08)",
              display: "flex",
              alignItems: "center",
              gap: 10,
              fontFamily: FONT,
              fontSize: 20,
              fontWeight: 500,
              color: C.creamDim,
            }}
          >
            <div style={{ width: 10, height: 10, borderRadius: 5, background: C.gold, opacity: 0.6 + 0.4 * Math.sin(t * 8) }} />
            Live
          </div>
          {BARS.map((v, i) => {
            const g = spring(t, 5.18 + i * 0.06, 0.5, 0.78);
            return (
              <div
                key={i}
                style={{
                  position: "absolute",
                  left: 52 + i * 78,
                  bottom: 36,
                  width: 44,
                  height: Math.max(0, v * 250 * g),
                  borderRadius: 10,
                  background: i === BARS.length - 1 ? `linear-gradient(180deg, ${C.gold}, ${C.orange})` : "rgba(251,250,242,0.14)",
                }}
              />
            );
          })}
          <svg width={700} height={440} style={{ position: "absolute", left: 0, top: 0 }}>
            <defs>
              <linearGradient id="ln" x1="0" x2="1">
                <stop offset="0" stopColor={C.cobalt} />
                <stop offset="0.6" stopColor={C.lilac} />
                <stop offset="1" stopColor={C.gold} />
              </linearGradient>
            </defs>
            <path d={dPath} fill="none" stroke="url(#ln)" strokeWidth={5} strokeLinecap="round" strokeLinejoin="round" pathLength={1} strokeDasharray={1} strokeDashoffset={1 - lineDraw} />
            {lineDraw >= 1 && (
              <circle cx={pts[7][0]} cy={pts[7][1] - 26} r={10 * spring(t, 6.65, 0.4, 0.55)} fill={C.cream} />
            )}
          </svg>
        </div>
        {/* button label */}
        <div
          style={{
            position: "absolute",
            inset: 0,
            display: "flex",
            alignItems: "center",
            justifyContent: "center",
            opacity: r(t, 7.32, 7.5, 0, 1, E.linear),
          }}
        >
          <div style={{ position: "relative", height: 50, width: 240 }}>
            <MaskLine k={t < 8.42 ? 1 : 1 + live} height={50} style={{ position: "absolute", inset: 0 }}>
              <div style={{ ...head(42), letterSpacing: "-0.03em", textAlign: "center", width: 240 }}>Launch ↗</div>
            </MaskLine>
            <MaskLine k={live} height={50} style={{ position: "absolute", inset: 0 }}>
              <div style={{ ...head(42), letterSpacing: "-0.03em", textAlign: "center", width: 240, display: "flex", alignItems: "center", justifyContent: "center", gap: 14 }}>
                <span style={{ width: 14, height: 14, borderRadius: 7, background: C.cream, display: "inline-block" }} />
                Live
              </div>
            </MaskLine>
          </div>
        </div>
      </div>
    </div>
  );
};

const Ripples: React.FC<{ t: number }> = ({ t }) => (
  <>
    {[0, 0.12, 0.24].map((d, i) => {
      const k = r(t, 8.12 + d, 9.3 + d, 0, 1, E.out);
      if (k <= 0 || k >= 1) return null;
      const w = 380 + 520 * k;
      const h = 116 + 520 * k;
      return (
        <div
          key={i}
          style={{
            position: "absolute",
            left: VX - w / 2,
            top: VY - h / 2,
            width: w,
            height: h,
            borderRadius: h / 2,
            border: `2px solid rgba(251,250,242,${0.55 * (1 - k)})`,
          }}
        />
      );
    })}
  </>
);

const Pointer: React.FC<{ t: number }> = ({ t }) => {
  const inK = r(t, 7.45, 8.05, 0, 1, E.soft);
  const outK = r(t, 8.75, 9.3, 0, 1, E.in);
  if (inK <= 0 || outK >= 1) return null;
  const x = lerp(VX + 420, VX + 60, inK) + 380 * outK;
  const y = lerp(VY + 330, VY + 22, inK) + 260 * outK;
  const press = t > 8.06 && t < 8.26 ? 1 : 0;
  return <Cursor press={press} style={{ position: "absolute", left: x, top: y, filter: "drop-shadow(0 6px 10px rgba(0,0,0,0.5))" }} />;
};

export const Build: React.FC<{ t: number }> = ({ t }) => (
  <AbsoluteFill>
    {/* words */}
    <div style={{ position: "absolute", left: 120, top: 540 - 90 }}>
      {WORDS.map((w) => {
        const k = t < w.out ? r(t, w.in, w.in + 0.5, 0, 1, E.out) : r(t, w.out, w.out + 0.16, 1, 2, E.in);
        return (
          <MaskLine key={w.text} k={k} height={180} style={{ position: "absolute", left: 0, top: 0 }}>
            <div style={head(150)}>{w.text}</div>
          </MaskLine>
        );
      })}
    </div>
    {t < 5.2 && <Explain t={t} />}
    {t >= 4.95 && <DashButton t={t} />}
    <Ripples t={t} />
    <Pointer t={t} />
  </AbsoluteFill>
);
