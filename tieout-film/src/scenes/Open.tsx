import React from "react";
import { AbsoluteFill } from "remotion";
import { blend, box, C, CellWipe, hash, leave, mix, p, pop, S, SANS, soft, travel, useT, V, Words } from "../lib";

const Source: React.FC<{ t0: number; out?: number; color: string; children: React.ReactNode }> = ({ t0, out, color, children }) => {
  const t = useT();
  return <div style={{ ...box(110, 1026, 1700, 36), fontFamily: SANS, fontSize: 24, color, opacity: p(t, t0, 0.4) * (out === undefined ? 1 : 1 - p(t, out, 0.25)) }}>{children}</div>;
};

// 0:00 How big it is. The skyline is a year of U.S. construction; 19.9% of its windows go dark,
// which is exactly the share behind the $437B estimate.
const BL: [number, number][] = [[4, 7], [3, 11], [5, 6], [4, 13], [3, 9], [6, 12], [3, 15], [5, 8], [4, 14], [3, 10], [5, 7]];
export const COST = 437, SHARE = 0.199;
export const Size: React.FC = () => {
  const t = useT(), D = 32, G = 22; let x = 44;
  const wins: { x: number; y: number; b: number }[] = [], towers: { x: number; w: number; h: number }[] = [];
  BL.forEach(([c, r], b) => { const w = c * D + 14; towers.push({ x, w, h: r * D + 46 }); for (let i = 0; i < c * r; i++) wins.push({ x: x + 12 + (i % c) * D, y: 1000 - 36 - (Math.floor(i / c) + 1) * D + 6, b }); x += w + 24; });
  const rank = wins.map((_, i) => i).sort((a, b) => hash(a + 5) - hash(b + 5)), hero = rank[0], h = wins[hero];
  const k = p(t, 0.5, 5.2, soft), dark = new Set(rank.slice(0, Math.round(wins.length * SHARE * k))), z = p(t, S.gap - 0.55, 1.0, travel);
  if (t >= S.gap + 0.65) return null;
  return (
    <AbsoluteFill style={{ background: C.cobalt }}>
      <AbsoluteFill style={{ transform: `scale(${Math.exp(z * 2.4)})`, transformOrigin: `${h.x + G / 2}px ${h.y + G / 2}px` }}>
        {towers.map((o, i) => <div key={i} style={{ ...box(o.x, 1000 - o.h, o.w, o.h), background: "#1B60CB" }} />)}
        {wins.map((w, i) => <div key={i} style={{ ...box(w.x, w.y, G, G), background: dark.has(i) ? "#0A2B66" : C.mark }} />)}
        <div style={{ ...box(-400, 1000, 2720, 5), background: "#fff" }} />
      </AbsoluteFill>
      <div style={{ opacity: 1 - p(t, S.gap - 0.5, 0.3, leave) }}>
        <Words text="Slow payments cost American construction" at={-0.7} x={110} y={58} size={88} color="#fff" />
        {t > 0.4 && <div style={{ ...box(98, 150, 1800, 300), fontFamily: SANS, fontWeight: 720, fontSize: 262, lineHeight: 1.1, letterSpacing: "-0.045em", color: "#fff", whiteSpace: "nowrap", fontVariantNumeric: "tabular-nums" }}>${Math.round(COST * k)} billion</div>}
        <Words text="a year" at={[6.5, 6.7]} x={1560} y={338} size={88} color="#fff" />
        <Source t0={1.4} color="#DCE8FB">Estimate: 123 contractors put the added cost at 19.9%, applied to $2.2T of annual spending. Rabbet, December 2026</Source>
      </div>
    </AbsoluteFill>
  );
};

// 0:07 Where the wait is, drawn to scale: one bar, one day. Then the honest part, and our slice of it.
const W = 30, H = 104, X0 = 105, YA = 300, YB = 570;
const SLIPS: [string, number, number, number][] = [["Missing waiver", 900, 538, -4], ["Unsigned change order", 1040, 644, 3], ["Wrong retainage", 1500, 528, -3], ["Returned packet", 1510, 650, -2]];
export const Gap: React.FC = () => {
  const t = useT(), o3 = V.o3, a = p(t, 9.05, 1.05, soft), b = p(t, 11.55, 1.5, soft), dim = p(t, o3 + 0.3, 0.5, soft), red = p(t, 12.85, 0.4);
  const hx = X0 + 50 * W + W / 2, hy = YB + H / 2, z = p(t, 19.0, 0.95, travel);
  const nA = Math.round(25 * a), nB = Math.round(57 * b), off = 1 - dim * 0.55;
  return (
    <CellWipe t0={S.gap} d={0.6} from={[949, 529, 22, 22]} bg={C.wash} end={20.1}>
      <AbsoluteFill style={{ transform: `translate(${(960 - hx) * z}px, ${(540 - hy) * z}px) scale(${Math.exp(z * 3.1)})`, transformOrigin: `${hx}px ${hy}px` }}>
        <div style={{ opacity: off }}>
          <Words text="The owner pays the general contractor in" at={7.62} x={X0} y={196} size={56} weight={560} />
          {Array.from({ length: 25 }, (_, i) => i < nA && <div key={i} style={{ ...box(X0 + i * W, YA, W - 4, H), background: C.cobalt }} />)}
          {nA > 0 && <div style={{ ...box(X0 + 25 * W + 26, YA - 14, 700, 130), fontFamily: SANS, fontWeight: 700, fontSize: 118, lineHeight: 1.1, letterSpacing: "-0.04em", color: C.cobalt, fontVariantNumeric: "tabular-nums" }}>{nA} days</div>}
          <Words text="The subcontractor waits" at={[11.0, 11.22, 12.0]} x={X0} y={466} size={56} weight={560} />
        </div>
        {Array.from({ length: 57 }, (_, i) => i < nB && <div key={i} style={{ ...box(X0 + i * W, YB, W - 4, H), background: i < 25 ? C.cobalt : blend(C.cobalt, C.red, red), opacity: i < 25 ? off : 1 }} />)}
        {nB > 0 && <div style={{ ...box(X0, YB + H + 6, 1706, 130), display: "flex", justifyContent: "flex-end", fontFamily: SANS, fontWeight: 700, fontSize: 118, lineHeight: 1.1, letterSpacing: "-0.04em", color: blend(C.cobalt, C.red, red), fontVariantNumeric: "tabular-nums", opacity: 1 - p(t, 15.9, 0.25) }}>{nB} days</div>}
        {SLIPS.map(([s, x, y, r], i) => { const k = p(t, o3 + 2.55 + i * 0.24, 0.3, pop); return k > 0 && <div key={s} style={{ ...box(x, y, s.length * 17.5 + 50, 74), background: C.mark, color: C.ink, fontFamily: SANS, fontWeight: 640, fontSize: 34, letterSpacing: "-0.01em", display: "flex", alignItems: "center", justifyContent: "center", whiteSpace: "nowrap", boxShadow: "0 16px 30px -10px rgba(60,40,0,.45)", transform: `rotate(${r}deg) scale(${mix(1.5, 1, k)})`, opacity: Math.min(1, k * 2) * (1 - p(t, 18.75, 0.3, leave)) }}>{s}</div>; })}
      </AbsoluteFill>
      <Words text="We can't make anyone pay faster." at={[o3, o3 + 0.1, o3 + 0.4, o3 + 0.7, o3 + 1.2, o3 + 1.5]} out={o3 + 2.0} x={X0} y={838} size={112} />
      <Words text="But we can fix the paperwork." at={[2.12, 2.36, 2.5, 2.7, 3.02, 3.18].map((d) => o3 + d)} out={o3 + 3.72} x={X0} y={838} size={112} />
      <Words text="It starts with one cell." at={[3.98, 4.06, 4.36, 4.58, 4.78].map((d) => o3 + d)} out={19.06} x={X0} y={838} size={112} />
      <Source t0={9.4} out={15.6} color={C.mute}>Average days to payment. Built payment ledger, 12 months to August 2026</Source>
    </CellWipe>
  );
};
