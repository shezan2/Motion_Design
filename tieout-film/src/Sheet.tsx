import React from "react";
import { BAD, calc, DUE_BILLED, LINES, usd } from "./data";
import film from "./film.json";
import { box, C, MONO, SANS } from "./lib";

// The continuation sheet, in its own pixel space (1830 wide). Scenes point the camera at it.
const COLS: [string, number][] = [["No.", 70], ["Description of work", 360], ["Scheduled value", 190], ["Previous", 190], ["This period", 190], ["Stored", 170], ["Completed", 190], ["%", 90], ["Balance", 190], ["Retainage", 190]];
export const SW = 1830, TOP = 210, RH = 64, HH = 66, SH = TOP + HH + RH * 9 + 150;
const X = COLS.map((_, i) => COLS.slice(0, i).reduce((s, c) => s + c[1], 0));
export const BADCELL = { x: X[9], y: TOP + HH + RH * BAD, w: 190, h: RH };
export const DUEBOX = { x: SW - 560, y: TOP + HH + RH * 9 + 36, w: 560, h: 84 };

export const Sheet: React.FC<{ bad?: React.ReactNode; badStyle?: React.CSSProperties; rowTint?: string; due?: React.ReactNode; dueStyle?: React.CSSProperties; children?: React.ReactNode }> = ({ bad, badStyle, rowTint, due, dueStyle, children }) => {
  const sum = (f: (l: (typeof LINES)[0]) => number) => LINES.reduce((s, l) => s + f(l), 0);
  const retTotal = sum((l) => calc(l).I) + 3250;
  const cell = (ci: number, y: number, h: number, txt: React.ReactNode, st: React.CSSProperties = {}) => (
    <div key={`${ci}-${y}`} style={{ ...box(X[ci], y, COLS[ci][1], h), boxSizing: "border-box", borderRight: ci < 9 ? `1px solid ${C.hair}` : undefined, borderBottom: `1px solid ${C.hair}`, display: "flex", alignItems: "center", justifyContent: ci > 1 ? "flex-end" : "flex-start", padding: "0 16px", fontFamily: ci === 1 ? SANS : MONO, fontSize: 22, color: C.ink, ...st }}>{txt}</div>
  );
  return (
    <div style={{ ...box(-50, -40, SW + 100, SH + 60), background: C.paper, boxShadow: "0 50px 120px -30px rgba(13,30,60,.35), 0 0 0 1px rgba(13,30,60,.08)" }}>
      <div style={{ position: "absolute", left: 50, top: 40 }}>
        <div style={{ ...box(0, 0, 1200, 60), fontFamily: SANS, fontWeight: 680, fontSize: 46, letterSpacing: "-0.02em", color: C.ink }}>Application for payment no. 6</div>
        <div style={{ ...box(0, 72, 1200, 40), fontFamily: SANS, fontSize: 25, color: C.ink2 }}>{film.sub} to {film.contractor}</div>
        <div style={{ ...box(0, 110, 1200, 40), fontFamily: SANS, fontSize: 25, color: C.ink2 }}>Work through January 20, 2027</div>
        {COLS.map(([h], i) => cell(i, TOP, HH, h, { fontFamily: SANS, fontWeight: 620, fontSize: 20, borderTop: `3px solid ${C.ink}`, borderBottom: `1.5px solid ${C.ink}` }))}
        {LINES.map((l, r) => {
          const c = calc(l), y = TOP + HH + r * RH, v = [l.n, l.desc, usd(l.C), usd(l.D), usd(l.E), usd(l.F), usd(c.G), c.pct.toFixed(0), usd(c.H), usd(c.I)];
          return v.map((x, i) => cell(i, y, RH, r === BAD && i === 9 ? (bad ?? "6,500.00") : x, { background: r === BAD ? rowTint : undefined, ...(r === BAD && i === 9 ? badStyle : {}) }));
        })}
        {["", "Total", usd(sum((l) => l.C)), usd(sum((l) => l.D)), usd(sum((l) => l.E)), usd(sum((l) => l.F)), usd(sum((l) => calc(l).G)), "", usd(sum((l) => calc(l).H)), usd(retTotal)].map((x, i) =>
          cell(i, TOP + HH + RH * 8, RH, x, { fontWeight: 620, borderTop: `1.5px solid ${C.ink}`, borderBottom: `3px solid ${C.ink}` }))}
        <div style={{ ...box(DUEBOX.x, DUEBOX.y, DUEBOX.w, DUEBOX.h), display: "flex", alignItems: "center", justifyContent: "space-between", fontFamily: SANS, fontSize: 26, fontWeight: 600, color: C.ink, ...dueStyle }}>
          <span>Payment due</span><span style={{ fontFamily: MONO, fontSize: 38, fontWeight: 620 }}>{due ?? `$${usd(DUE_BILLED)}`}</span>
        </div>
        {children}
      </div>
    </div>
  );
};
