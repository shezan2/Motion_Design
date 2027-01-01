import React from "react";
import { AbsoluteFill } from "remotion";
import { BAD, calc, DUE_BILLED, DUE_RIGHT, LINES, usd } from "../data";
import film from "../film.json";
import { BADCELL, Sheet } from "../Sheet";
import { blend, box, C, Camera, CellWipe, Cursor, Example, hash, keys, land, leave, lin, mix, MONO, p, Roll, S, SANS, shadow, soft, travel, useT, V, Words, Wordmark } from "../lib";

const clock = (s: number) => `${Math.floor(s / 60)}:${String(Math.floor(s % 60)).padStart(2, "0")}`;
const CheckMark: React.FC<{ size: number; color?: string; k?: number; w?: number }> = ({ size, color = "#fff", k = 1, w = 3.4 }) => (
  <svg width={size} height={size} viewBox="0 0 24 24" fill="none"><path d="M5 12.5l4.6 4.6L19 7.4" stroke={color} strokeWidth={w} strokeDasharray="21" strokeDashoffset={21 * (1 - k)} /></svg>
);

// 0:37 Five minutes of someone explaining how they check a bill, turned into rules.
const R0 = 38.0, RD = 4.6;
const RULES: [number, string][] = [[102, "Hold 10% to halfway, then 5%"], [140, "Never bill an unsigned change order"], [185, "Waivers over $5,000 need a notary"], [252, "Packet is due by the 20th"]];
export const Rulebook: React.FC = () => {
  const t = useT(), sec = Math.min(300, Math.max(0, ((t - R0) / RD) * 300)), a = p(t, 37.55, 0.75), b = p(t, 38.3, 0.75), bx = 90, by = 782;
  const circle = p(t, 38.9, 0.6, soft);
  return (
    <CellWipe t0={S.rulebook} from={[560, 690, 800, 26]} bg={C.cobalt} end={S.read + 0.75}>
      <Words text="Record it once." at={[V.s1, V.s1 + 0.5, V.s1 + 0.85]} x={110} y={96} size={100} color="#fff" />
      <Words text="Get a rulebook." at={[V.s1 + 4.0, V.s1 + 4.5, V.s1 + 4.9]} x={1060} y={96} size={100} color="#fff" />
      <div style={{ ...box(110, 260, 860, 660), background: C.paper, overflow: "hidden", boxShadow: "0 40px 90px -20px rgba(0,10,40,.55)", transform: `translateY(${(1 - a) * 860}px)` }}>
        <div style={{ position: "absolute", transformOrigin: "0 0", transform: `scale(${keys(t, [[38, 0.5], [39.1, 0.72], [42.6, 0.78, lin]])}) translate(${keys(t, [[38, -60], [39.1, -700], [42.6, -760, lin]])}px, ${keys(t, [[38, 30], [39.1, 20], [42.6, 0, lin]])}px)` }}>
          <Sheet>
            <svg style={{ position: "absolute", left: BADCELL.x - 30, top: BADCELL.y - 24, overflow: "visible" }} width="250" height="112"><ellipse cx="125" cy="56" rx="122" ry="50" fill="none" stroke={C.red} strokeWidth="6" strokeDasharray="570" strokeDashoffset={570 * (1 - circle)} transform="rotate(-4 125 56)" /></svg>
          </Sheet>
        </div>
        <div style={{ ...box(28, 388, 170, 170), background: "#BFD6F4", overflow: "hidden", border: "5px solid #fff", boxShadow: shadow }}>
          <div style={{ ...box(54, 32, 62, 72), background: C.deep, borderRadius: "50%", transform: `translateY(${Math.sin(t * 5.2) * 2}px)` }} /><div style={{ ...box(20, 112, 130, 90), background: C.deep, borderRadius: "50% 50% 0 0" }} />
        </div>
        <Cursor size={50} path={[[38, 300, 300], [38.85, 560, 250], [39.2, 745, 300], [39.5, 650, 365], [40.3, 420, 330], [41.2, 610, 420], [42.4, 520, 250]]} />
        <div style={{ ...box(0, 582, 860, 78), background: C.ink }}>
          <div style={{ ...box(28, 36, 640, 6), background: "#47536A" }} /><div style={{ ...box(28, 36, 640 * (sec / 300), 6), background: "#fff" }} />
          {RULES.map(([s]) => <div key={s} style={{ ...box(28 + 640 * (s / 300) - 5, 26, 10, 26), background: sec >= s ? C.mark : "#7C88A0" }} />)}
          <div style={{ ...box(690, 20, 160, 40), whiteSpace: "nowrap", letterSpacing: "-0.04em", fontFamily: MONO, fontSize: 25, lineHeight: "38px", color: "#fff" }}>{clock(sec)} / 5:00</div>
        </div>
      </div>
      <div style={{ ...box(1060, 260, 750, 660), background: C.paper, boxShadow: "0 40px 90px -20px rgba(0,10,40,.55)", transform: `translateY(${(1 - b) * 860}px)` }}>
        <div style={{ height: 104, borderBottom: `3px solid ${C.ink}`, margin: "0 40px", display: "flex", alignItems: "center", fontFamily: SANS, fontWeight: 660, fontSize: 40, letterSpacing: "-0.02em", color: C.ink }}>How {film.contractor} pays</div>
      </div>
      {RULES.map(([s, txt], i) => {
        const t0 = R0 + (s / 300) * RD, k = p(t, t0, 0.55, travel), q = p(t, t0 + 0.4, 0.5), y = 390 + i * 128, x0 = 110 + 28 + 640 * (s / 300) - 40;
        if (t < t0) return null;
        return <React.Fragment key={s}>
          <div style={{ ...box(mix(x0, 1100, k), mix(by + 60, y + 18, k) - Math.sin(k * Math.PI) * 70, 92, 46), background: C.mark, color: C.ink, fontFamily: MONO, fontWeight: 600, fontSize: 28, display: "flex", alignItems: "center", justifyContent: "center", zIndex: 5 }}>{clock(s)}</div>
          <div style={{ ...box(1100 + bx + 30, y, 560, 84), display: "flex", alignItems: "center", fontFamily: SANS, fontWeight: 520, fontSize: 32, lineHeight: 1.2, color: C.ink, clipPath: `inset(0 ${(1 - q) * 100}% 0 0)` }}>{txt}</div>
          <div style={{ ...box(1100, y + 105, 670 * q, 1.5), background: C.hair }} />
        </React.Fragment>;
      })}
      <Example light />
    </CellWipe>
  );
};

// 0:43 The packet lands as a mess. The scan passes, and it straightens into data.
type Doc = { name: string; kind: string; x: number; y: number; r: number; key?: string; body: React.ReactNode; to?: [number, number]; val?: string; hy: number };
const ln = (w: number, k = 0) => <div key={k} style={{ height: 9, width: `${w}%`, background: "#D5DDE7", marginBottom: 15 }} />;
const tx = (s: string) => <div style={{ fontFamily: SANS, fontSize: 24, lineHeight: 1.32, color: C.ink2, marginBottom: 14 }}>{s}</div>;
const DOCS: Doc[] = [
  { name: "Last pay app.pdf", kind: "pdf", x: 720, y: 70, r: -9, hy: 180, val: "45,000", to: [130, 300], body: <>{ln(70)}{ln(92, 1)}</> },
  { name: "Email from the PM", kind: "email", x: 1110, y: 110, r: 6, hy: 180, val: "15,000", to: [500, 300], body: <>{tx("Rough-in is at 60%. Bill this for January:")}</> },
  { name: "Supplier invoice.pdf", kind: "pdf", x: 1500, y: 60, r: -5, hy: 180, val: "5,000", to: [870, 300], body: <>{tx("Wire and conduit, stored on site")}</> },
  { name: "Schedule of values.xlsx", kind: "xls", x: 700, y: 560, r: 7, hy: 180, val: "100,000", to: [500, 505], body: <>{tx("03 Rough-in electrical")}{ln(60)}</> },
  { name: "Lien waiver.pdf", kind: "waiver", x: 1090, y: 600, r: -7, hy: 180, key: "Signed, notarized", body: <>{ln(88)}{ln(94, 1)}{ln(54, 2)}</> },
  { name: "Change order 4.pdf", kind: "pdf", x: 1490, y: 550, r: 10, hy: 180, key: "Not signed yet", body: <>{ln(90)}{ln(76, 1)}{ln(40, 2)}</> },
];
const DW = 350, DH = 400, CHIP: [number, number] = [300, 104];
const SCAN = (t: number) => mix(640, 1940, p(t, V.s2 + 1.9, 1.15, soft));
const chip = (x: number, y: number, w: number, h: number, fs: number, bg: string, col: string, txt: React.ReactNode, st: React.CSSProperties = {}) => (
  <div style={{ ...box(x, y, w, h), background: bg, color: col, fontFamily: MONO, fontWeight: 600, fontSize: fs, display: "flex", alignItems: "center", justifyContent: "center", whiteSpace: "nowrap", ...st }}>{txt}</div>
);
const OUT = 48.55;
export const Read: React.FC = () => {
  const t = useT(), sx = SCAN(t), dark = p(t, OUT, 0.5, travel);
  if (t >= S.math) return null;
  return (
    <CellWipe t0={S.read} from={[1100, 390, 670, 84]} bg={C.wash} end={S.math}>
      <div style={{ ...box(0, 0, 1920, 1080 * dark), background: C.night }} />
      <Words text="Drop in/the packet." at={[43.56, 43.96, 44.08, 44.24]} out={44.72} x={100} y={400} size={112} />
      <Words text="AI reads/the mess." at={[V.s2 + 1.5, V.s2 + 1.9, V.s2 + 2.4, V.s2 + 2.56]} out={OUT - 0.1} x={100} y={400} size={112} />
      {DOCS.map((d, i) => {
        const k = p(t, 43.75 + i * 0.13, 0.5), c = p(t, V.s2 + 1.9 + ((d.x - 640) / 1300) * 1.0, 0.5), gx = 700 + (i % 3) * 395, gy = 110 + Math.floor(i / 3) * 440;
        const say = d.kind === "pdf" ? V.s2 + 3.25 : d.kind === "email" ? V.s2 + 4.1 : d.kind === "waiver" ? V.s2 + 4.72 : 99, b = t > say ? Math.sin(Math.min(1, (t - say) / 0.45) * Math.PI) : 0;
        const fall = p(t, OUT + i * 0.03, 0.55, leave), x = mix(d.x, gx, c), y = mix(d.y, gy, c) + fall * 1100 - b * 26;
        return <div key={d.name} style={{ ...box(x, y, DW, DH), background: C.paper, boxShadow: shadow, zIndex: b > 0 ? 3 : 1, transform: `translateY(${(1 - k) * -1100}px) rotate(${mix(d.r + (1 - k) * 14, 0, c)}deg) scale(${1 + b * 0.05})`, outline: b > 0 ? `${b * 6}px solid ${C.cobalt}` : undefined }}>
          <div style={{ padding: "22px 24px", fontFamily: SANS, fontWeight: 640, fontSize: 26, letterSpacing: "-0.01em", color: C.ink, borderBottom: `2px solid ${C.ink}`, margin: "0 0 22px" }}>{d.name}</div>
          <div style={{ padding: "0 24px" }}>{d.body}</div>
          {d.val ? (t < OUT ? chip(24, d.hy + 10, 302, 74, 42, c > 0 ? C.mark : "transparent", C.ink, d.val, { justifyContent: "flex-start", paddingLeft: 14, boxSizing: "border-box", backgroundSize: "100%" }) : null)
            : <div style={{ ...box(24, d.hy + 30, 302, 62), background: c > 0 ? (i === 5 ? C.redWash : C.tealWash) : "transparent", color: c > 0 ? (i === 5 ? C.red : C.tealText) : C.ink2, fontFamily: SANS, fontWeight: 620, fontSize: 30, display: "flex", alignItems: "center", paddingLeft: 14, boxSizing: "border-box" }}>{d.key}</div>}
          <div style={{ position: "absolute", left: 24, right: 24, top: 300 }}>{ln(84)}{ln(66, 1)}</div>
        </div>;
      })}
      {sx > 641 && sx < 1939 && <div style={{ ...box(sx, 0, 7, 1080), background: C.cobalt, boxShadow: "-60px 0 90px 24px rgba(15,82,186,.20)", zIndex: 9 }} />}
      {t >= OUT && DOCS.map((d, i) => {
        if (!d.to) return null;
        const gx = 700 + (i % 3) * 395 + 24, gy = 110 + Math.floor(i / 3) * 440 + d.hy + 10, k = p(t, OUT + 0.02 * i, 0.6, travel);
        return <React.Fragment key={i}>{chip(mix(gx, d.to[0], k), mix(gy, d.to[1], k), mix(302, CHIP[0], k), mix(74, CHIP[1], k), mix(42, 56, k), C.mark, C.ink, d.val, { zIndex: 10 })}</React.Fragment>;
      })}
      <div style={{ opacity: 1 - dark }}><Example /></div>
    </CellWipe>
  );
};

// 0:49 The arithmetic, in the open. Same figures that were on the documents.
export const MathScene: React.FC = () => {
  const t = useT();
  if (t < S.math || t >= S.review + 0.75) return null;
  const op = (x: number, y: number, s: string, t0: number) => <div style={{ ...box(x, y, 70, 104), fontFamily: MONO, fontSize: 60, color: "#8FA6C8", display: "flex", alignItems: "center", justifyContent: "center", opacity: p(t, t0, 0.2) }}>{s}</div>;
  const lab = (x: number, y: number, s: string, t0: number, w = 300) => <div style={{ ...box(x, y + 110, w, 40), fontFamily: SANS, fontSize: 27, textAlign: "center", color: "#A9BAD3", opacity: p(t, t0, 0.35) }}>{s}</div>;
  const res = (x: number, y: number, w: number, s: string, t0: number, bg = "#fff", col = C.ink) => { const k = p(t, t0, 0.35); return t < t0 ? null : chip(x, y, w, 104, 56, bg, col, s, { clipPath: `inset(0 ${(1 - k) * 100}% 0 0)` }); };
  const a = 49.55, b = 50.45, c = 51.7, ne = 52.75;
  return (
    <AbsoluteFill style={{ background: C.night }}>
      <Words text="Plain code does the math." at={[49.2, 49.5, 49.95, 50.18, 50.36]} out={51.0} x={130} y={104} size={100} color="#fff" />
      <Words text="No language model touches the numbers." at={[51.2, 51.36, 51.9, 52.55, 52.95, 53.15]} x={130} y={110} size={86} color="#fff" />
      {chip(130, 300, 300, 104, 56, C.mark, C.ink, "45,000")}{op(430, 300, "+", a)}{chip(500, 300, 300, 104, 56, C.mark, C.ink, "15,000")}{op(800, 300, "+", a + 0.1)}{chip(870, 300, 300, 104, 56, C.mark, C.ink, "5,000")}{op(1195, 300, "=", a + 0.25)}{res(1290, 300, 500, "65,000", a + 0.35)}
      {lab(130, 300, "Billed before", a)}{lab(500, 300, "This month", a + 0.08)}{lab(870, 300, "Stored on site", a + 0.16)}{lab(1290, 300, "Work completed", a + 0.5, 500)}
      {res(130, 505, 300, "65,000", b)}{op(430, 505, "÷", b + 0.1)}{chip(500, 505, 300, 104, 56, C.mark, C.ink, "100,000")}{op(800, 505, "=", b + 0.25)}{res(870, 505, 300, "65%", b + 0.35)}{op(1195, 505, "→", b + 0.55)}{res(1290, 505, 500, "hold 5%", b + 0.65)}
      {lab(500, 505, "Line total", b)}{lab(870, 505, "Past halfway", b + 0.5)}{lab(1290, 505, "Rulebook, 1:42", b + 0.8, 500)}
      {res(130, 710, 300, "65,000", c)}{op(430, 710, "×", c + 0.1)}{res(500, 710, 300, "5%", c + 0.15)}{op(800, 710, "=", c + 0.3)}{res(870, 710, 300, "3,250", c + 0.4, C.teal, "#fff")}{op(1195, 710, "≠", ne)}{res(1290, 710, 500, "6,500 billed", ne + 0.1, C.red, "#fff")}
      {lab(870, 710, "Correct retainage", c + 0.6)}{lab(1290, 710, "Caught before it goes out", ne + 0.3, 500)}
    </AbsoluteFill>
  );
};

// 0:54 The review screen: the flag, the reason, the source, and one click to fix it.
const CLICK = 58.3, UW = 1800, LP = 640, LH = 62, EX = 306;
export const Review: React.FC = () => {
  const t = useT(), fixed = t >= CLICK + 0.05, g = p(t, CLICK + 0.05, 0.4), src = p(t, V.s4 + 2.2, 0.45), flag = p(t, V.s4 + 0.35, 0.2), rsn = p(t, V.s4 + 1.2, 0.5);
  const rows = 210, yBad = rows + LH * BAD, px = LP + 40, col = blend(C.red, C.teal, g);
  const srcY = 560;
  return (
    <CellWipe t0={S.review - 0.05} from={[1290, 710, 500, 104]} bg={C.wash} end={S.backtest + 0.75}>
      <Camera id="rev" path={[
        { t: 53.9, x: 900, y: 500, s: 0.9, rx: 12, ry: -16, rz: 1 }, { t: 54.75, x: 900, y: 490, s: 0.96, rx: 8, ry: -10, e: land },
        { t: 55.55, x: 1230, y: 480, s: 1.46, rx: 2, ry: -4 }, { t: 56.5, x: 1232, y: 486, s: 1.5, e: lin },
        { t: 57.15, x: 640, y: 560, s: 1.34, ry: 3 }, { t: 57.5, x: 646, y: 560, s: 1.34, ry: 3, e: lin },
        { t: 58.05, x: 1300, y: 470, s: 1.4 }, { t: 58.6, x: 1300, y: 466, s: 1.42, e: lin },
        { t: 59.35, x: 900, y: 500, s: 1.0 }, { t: 60.8, x: 900, y: 500, s: 1.03, e: lin },
      ]}>
        <div style={{ ...box(0, 0, UW, 1000), background: C.paper, boxShadow: "0 60px 140px -30px rgba(13,30,60,.45), 0 0 0 1px rgba(13,30,60,.1)", fontFamily: SANS, color: C.ink }}>
          <div style={{ ...box(0, 0, UW, 84), background: C.ink, color: "#fff", display: "flex", alignItems: "center", padding: "0 34px", boxSizing: "border-box", fontSize: 27 }}>
            <span style={{ fontWeight: 720, fontSize: 32, letterSpacing: "-0.03em", marginRight: 34 }}>{film.name}</span><span style={{ color: "#B8C4D6" }}>{film.sub}, pay app 6 to {film.contractor}</span>
          </div>
          <div style={{ ...box(0, 84, LP, 916), background: "#F4F7FB", borderRight: `1px solid ${C.hair}`, boxSizing: "border-box" }}>
            <div style={{ ...box(40, 30, 500, 40), fontWeight: 650, fontSize: 28 }}>Where this comes from</div>
            <div style={{ ...box(40, 92, 560, 300), background: C.paper, boxShadow: "0 0 0 1px " + C.hair, overflow: "hidden" }}>
              <div style={{ transform: "scale(.5) translate(-690px,-130px)", transformOrigin: "0 0", position: "absolute" }}><Sheet /></div>
              <div style={{ ...box(0, 252, 560, 48), background: C.ink, color: "#fff", fontFamily: MONO, fontSize: 22, display: "flex", alignItems: "center", paddingLeft: 20 }}>Walkthrough, 1:42</div>
            </div>
            <div style={{ ...box(40, srcY - 84 - 60, 560, 150), fontSize: 30, lineHeight: 1.5, color: C.ink }}>
              <span style={{ background: `linear-gradient(${C.mark},${C.mark}) 0 0 / ${src * 100}% 100% no-repeat`, padding: "3px 4px", boxDecorationBreak: "clone", WebkitBoxDecorationBreak: "clone" }}>“Once a line is past halfway, Halden only holds five percent.”</span>
            </div>
            <div style={{ ...box(40, 590, 560, 250), background: C.paper, boxShadow: "0 0 0 1px " + C.hair, padding: "20px 24px", boxSizing: "border-box" }}>
              <div style={{ fontWeight: 620, fontSize: 25, marginBottom: 18 }}>Last pay app, page 2</div>
              {[["03 Rough-in electrical", "45,000.00"], ["Complete", "45%"], ["Retainage held", "4,500.00"]].map(([a, b]) => <div key={a} style={{ display: "flex", justifyContent: "space-between", fontSize: 24, padding: "10px 0", borderTop: `1px solid ${C.hair}` }}><span>{a}</span><span style={{ fontFamily: MONO }}>{b}</span></div>)}
            </div>
          </div>
          <div style={{ ...box(px, 100, 1080, 90), display: "flex", justifyContent: "space-between", alignItems: "center" }}>
            <span style={{ fontWeight: 650, fontSize: 32, letterSpacing: "-0.02em" }}>{fixed ? "8 of 8 lines clear" : "7 of 8 lines clear"}</span>
            <span style={{ fontSize: 27, display: "flex", alignItems: "center", gap: 18 }}>Payment due <span style={{ fontFamily: MONO, fontWeight: 640, fontSize: 40, color: blend(C.ink, C.tealText, g) }}>$<Roll from={usd(DUE_BILLED)} to={usd(DUE_RIGHT)} t0={CLICK + 0.35} d={0.9} /></span></span>
          </div>
          {LINES.map((l, i) => {
            const bad = i === BAD, y = rows + i * LH + (i > BAD ? EX : 0), c = calc(l);
            return <div key={l.n} style={{ ...box(px, y, 1080, LH), borderTop: `1px solid ${C.hair}`, display: "flex", alignItems: "center", fontSize: 26, boxSizing: "border-box", padding: "0 20px", background: bad ? blend(C.paper, fixed ? C.tealWash : C.redWash, fixed ? g : flag) : undefined }}>
              <span style={{ width: 30, height: 30, background: bad ? (flag > 0 ? col : C.hair) : C.teal, display: "flex", alignItems: "center", justifyContent: "center", marginRight: 20, color: "#fff", fontWeight: 760, fontSize: 24 }}>{bad && !fixed ? (flag > 0 ? "!" : "") : <CheckMark size={26} k={bad ? g : 1} />}</span>
              <span style={{ width: 420 }}>{l.n} {l.desc}</span><span style={{ width: 130, fontFamily: MONO, textAlign: "right" }}>{c.pct.toFixed(0)}%</span><span style={{ flex: 1, fontFamily: MONO, textAlign: "right" }}>{usd(c.G)}</span>
              <span style={{ width: 220, fontFamily: MONO, display: "flex", justifyContent: "flex-end", fontWeight: bad ? 660 : 400, color: bad && flag > 0 ? blend(C.red, C.tealText, g) : C.ink }}>{bad ? <Roll from="6,500.00" to="3,250.00" t0={CLICK + 0.05} /> : usd(c.I)}</span>
            </div>;
          })}
          <div style={{ ...box(px, yBad + LH, 1080, EX), background: blend(C.paper, "#FFF7F7", 1 - g), borderLeft: `8px solid ${col}`, boxSizing: "border-box", padding: "26px 34px" }}>
            <div style={{ fontWeight: 680, fontSize: 42, letterSpacing: "-0.025em", color: blend(C.red, C.tealText, g) }}>{fixed ? "Fixed. Retainage is 5%." : "Retainage is 10%. It should be 5%."}</div>
            <div style={{ fontSize: 28, lineHeight: 1.4, color: C.ink2, marginTop: 12, clipPath: `inset(0 ${(1 - rsn) * 100}% 0 0)` }}>This line is 65% complete. {film.contractor} drops to 5% past halfway.</div>
            <div style={{ display: "flex", gap: 16, marginTop: 30, alignItems: "center" }}>
              <div style={{ background: fixed ? C.teal : C.cobalt, color: "#fff", fontWeight: 640, fontSize: 28, padding: "18px 30px", transform: `scale(${1 - Math.max(0, 1 - Math.abs(t - CLICK) / 0.1) * 0.05})` }}>{fixed ? "Approved" : "Approve fix"}</div>
              {["Walkthrough, 1:42", "Last pay app, p. 2"].map((s, i) => <div key={s} style={{ border: `2px solid ${src > 0 && i === 0 ? C.ink : C.hair}`, background: i === 0 ? blend(C.paper, C.mark, src) : C.paper, padding: "16px 20px", fontSize: 25, fontFamily: MONO }}>{s}</div>)}
            </div>
          </div>
          {t > 57.3 && t < 59.4 && <Cursor size={50} path={[[57.3, 1500, 900], [58.15, px + 130, yBad + LH + 200], [58.6, px + 130, yBad + LH + 200], [59.3, 1500, 860]]} click={CLICK} />}
        </div>
      </Camera>
      <Example plate />
    </CellWipe>
  );
};

// 1:00 Proof first. The score is literally the share of cells that match, packet by packet.
const MISS: number[][] = [[3, 17, 22, 34], [9, 21, 30], [6, 19, 38], [12, 27], [4, 33], [25], [14], [31], [], [], [], []];
const MON = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"];
const B0 = 61.7, BS = 0.6, acc = MISS.map((m) => ((40 - m.length) / 40) * 100);
export const Backtest: React.FC = () => {
  const t = useT(), done = Math.min(12, Math.max(0, (t - B0) / BS)), n = Math.floor(done);
  const cx = (i: number) => 1120 + i * 62, cy = (v: number) => 800 - ((v - 88) / 12) * 340;
  const drag = p(t, 65.15, 0.75, travel), pass = mix(94, 99, drag), on = p(t, 64.75, 0.4), clear = p(t, B0 + BS * 12 + 0.15, 0.35);
  return (
    <CellWipe t0={S.backtest} from={[1540, 300, 270, 64]} bg={C.paper} end={S.engine + 0.75}>
      <Words text="Don't take our word for it." at={[60.4, 61.0, 61.2, 61.42, 61.7, 61.98]} out={62.2} x={100} y={96} size={100} />
      <Words text="We run it on your past pay apps first." at={[62.3, 62.46, 62.7, 62.82, 62.94, 63.14, 63.54, 63.78, 64.2]} out={64.9} x={100} y={96} size={100} />
      <Words text="You set the pass mark." at={[65.0, 65.05, 65.26, 65.46, 65.78]} out={66.2} x={100} y={96} size={100} />
      <Words text="Until it clears, a person approves." at={[66.34, 66.74, 66.94, 67.42, 67.62, 67.98]} x={100} y={96} size={100} />
      {MISS.map((m, k) => {
        const x = 100 + (k % 4) * 236, y = 318 + Math.floor(k / 3.999) * 220, e = p(t, 60.5 + k * 0.05, 0.6);
        return <div key={k} style={{ ...box(x, y, 200, 200), opacity: e > 0 ? 1 : 0, transform: `translateY(${(1 - e) * 700}px)` }}>
          <div style={{ fontFamily: SANS, fontWeight: 560, fontSize: 23, color: C.ink2, height: 32 }}>{MON[k]} 2026</div>
          {Array.from({ length: 40 }, (_, i) => {
            const c = i % 5, r = Math.floor(i / 5), h = p(t, B0 + k * BS + (i / 40) * BS, 0.12), miss = m.includes(i);
            return <div key={i} style={{ ...box(c * 40, 34 + r * 18, 40, 18), boxSizing: "border-box", border: `1px solid ${h > 0 ? "#fff" : C.hair}`, background: h > 0 ? (miss ? C.red : blend("#8ADBD1", C.teal, p(t, B0 + k * BS + (i / 40) * BS, 0.5))) : C.paper }} />;
          })}
        </div>;
      })}
      <div style={{ ...box(1106, 280, 700, 150), fontFamily: MONO, fontWeight: 620, fontSize: 132, lineHeight: 1, letterSpacing: "-0.05em", color: clear > 0 ? C.tealText : C.ink }}>{n > 0 ? `${acc[Math.min(11, n - 1)].toFixed(1)}%` : ""}</div>
      <svg width="1920" height="1080" style={{ position: "absolute", left: 0, top: 0 }} fill="none">
        <path d="M 1112 812 H 1820" stroke={C.ink} strokeWidth="3" strokeDasharray="710" strokeDashoffset={710 * (1 - p(t, 61, 0.8, travel))} />
        {acc.map((v, i) => i < n && <g key={i}>{i > 0 && <path d={`M ${cx(i - 1)} ${cy(acc[i - 1])} L ${cx(i)} ${cy(v)}`} stroke={C.cobalt} strokeWidth="6" pathLength="1" strokeDasharray="1" strokeDashoffset={1 - p(t, B0 + BS * (i + 1), 0.3)} />}
          <rect x={cx(i) - 10} y={cy(v) - 10} width="20" height="20" fill={v >= 99 && on > 0 ? C.teal : C.cobalt} /></g>)}
        <path d={`M 1112 ${cy(pass)} H ${1112 + 708 * on}`} stroke={C.teal} strokeWidth="5" strokeDasharray="16 10" />
      </svg>
      {on > 0 && <div style={{ ...box(1112, cy(pass) - 60, 260, 50), background: C.teal, color: "#fff", fontFamily: SANS, fontWeight: 620, fontSize: 28, display: "flex", alignItems: "center", justifyContent: "center", clipPath: `inset(0 ${(1 - on) * 100}% 0 0)` }}>Pass mark {pass.toFixed(0)}%</div>}
      {t > 64.5 && t < 66.7 && <Cursor path={[[64.5, 1420, 1100], [65.1, 1330, cy(94) - 30], [65.9, 1330, cy(99) - 30], [66.7, 1460, 1120]]} />}
      <div style={{ ...box(1112, 858, 708, 104), background: blend(C.ink, C.teal, clear), color: "#fff", display: "flex", alignItems: "center", gap: 20, paddingLeft: 30, boxSizing: "border-box", fontFamily: SANS, fontWeight: 620, fontSize: 36, letterSpacing: "-0.01em", clipPath: `inset(0 ${(1 - p(t, V.t2 + 2.3, 0.5)) * 100}% 0 0)` }}>{clear > 0 ? <><CheckMark size={44} k={clear} />Cleared. Autopilot is your call.</> : "A person approves every line"}</div>
      <Example />
    </CellWipe>
  );
};

// 1:10 Every fix becomes training data for a model the customer keeps.
const FIX = ["6,500 → 3,250", "No notary → hold", "CO 4 → remove", "Prior 54,000 → 45,000", "Over 100% → cap", "Wrong payee → fix", "10% → 5%", "Invoice → matched"];
export const Engine: React.FC = () => {
  const t = useT(), M = { x: 1000, y: 470, d: 62 }, E0 = 70.75, own = p(t, V.e1 + 3.1, 0.6, travel), con = (i: number) => p(t, V.e1 + 5.3 + i * 0.28, 0.55);
  const landed = FIX.map((_, i) => E0 + i * 0.5 + 0.62);
  return (
    <CellWipe t0={S.engine} from={[1112, 858, 708, 104]} bg={C.deep} end={S.market + 0.75}>
      <Words text="Every fix/trains a/small model/you own." at={[70.6, 70.82, 72.0, 72.42, 72.6, 73.0, 73.8, 74.08]} out={74.45} x={110} y={270} size={136} color="#fff" hot={{ 6: C.mark, 7: C.mark }} />
      <Words text="So it learns/your contractors/and your rules." at={[74.6, 74.9, 75.1, 76.15, 76.3, 77.1, 77.28, 77.55]} x={110} y={350} size={102} color="#fff" />
      {FIX.map((f, i) => { const k = p(t, E0 + i * 0.5, 0.62, leave); return k <= 0 || k >= 1 ? null : chip(mix(1186 - 200, 1186 - 60, k), mix(-90, 560, k), mix(400, 120, k), mix(74, 30, k), mix(33, 10, k), C.mark, C.ink, f, { transform: `rotate(${(i % 2 ? 4 : -4) * (1 - k)}deg)` }); })}
      {Array.from({ length: 36 }, (_, i) => {
        const o = Math.floor(hash(i * 3 + 1) * 8), hit = landed[(i + o) % 8], k = p(t, hit, 0.35), deg = Math.sin(t * 2.4 + hash(i) * 6.3) * 0.5 + 0.5;
        return <div key={i} style={{ ...box(M.x + (i % 6) * M.d, M.y + Math.floor(i / 6) * M.d, M.d, M.d), boxSizing: "border-box", border: `2px solid ${C.deep}`, background: blend("#1E4FA3", blend("#5EC7BB", "#9BE8DE", deg), k), transform: `scale(${1 + Math.sin(Math.PI * Math.min(1, Math.max(0, (t - hit) / 0.3))) * 0.14})` }} />;
      })}
      <svg width="1920" height="1080" style={{ position: "absolute" }} fill="none">
        <rect x={M.x - 16} y={M.y - 16} width={404} height={404} stroke="#fff" strokeWidth="7" pathLength="1" strokeDasharray="1" strokeDashoffset={1 - own} />
        {[0, 1, 2].map((i) => <path key={i} d={`M 1404 656 H 1452 V ${510 + i * 146} H 1500`} stroke="#9CC2F5" strokeWidth="4" pathLength="1" strokeDasharray="1" strokeDashoffset={1 - con(i)} opacity={con(i) > 0 ? 1 : 0} />)}
      </svg>
      {own > 0 && <div style={{ ...box(M.x - 19, M.y + 398, 411, 70), background: "#fff", color: C.deep, fontFamily: SANS, fontWeight: 660, fontSize: 33, display: "flex", alignItems: "center", justifyContent: "center", clipPath: `inset(0 ${(1 - own) * 100}% 0 0)` }}>Your data, your model</div>}
      {[film.contractor, "Northgate", "Pell & Ross"].map((c, i) => <div key={c} style={{ ...box(1500, 460 + i * 146, 320, 100), background: "#fff", color: C.ink, fontFamily: SANS, fontWeight: 620, fontSize: 32, display: "flex", alignItems: "center", paddingLeft: 26, boxSizing: "border-box", clipPath: `inset(0 ${(1 - p(t, V.e1 + 5.6 + i * 0.28, 0.4)) * 100}% 0 0)` }}>{c}</div>)}
    </CellWipe>
  );
};

// 1:18 The size of it: a skyline where every window is a packet.
const BL: [number, number][] = [[4, 7], [3, 11], [5, 6], [4, 13], [3, 9], [6, 12], [3, 15], [5, 8], [4, 14], [3, 10], [5, 7]];
export const Market: React.FC = () => {
  const t = useT(), D = 32, G = 22; let x = 44; const wins: { x: number; y: number; b: number; r: number; i: number }[] = [], outl: { x: number; w: number; h: number; b: number }[] = [];
  BL.forEach(([c, r], b) => { const w = c * D + 14; outl.push({ x, w, h: r * D + 46, b }); for (let i = 0; i < c * r; i++) wins.push({ x: x + 12 + (i % c) * D, y: 1010 - 36 - (Math.floor(i / c) + 1) * D + 6, b, r: Math.floor(i / c), i: wins.length }); x += w + 24; });
  const hero = wins.filter((w) => w.b === 6)[3 * 9 + 1], up = (b: number, r: number) => p(t, 79.0 + Math.abs(b - 5) * 0.07 + r * 0.045, 0.5);
  const order = wins.length, lit = Math.max(0, (t - 82.1) * 60), z = p(t, 84.35, 1.05, travel);
  return (
    <CellWipe t0={S.market} from={[1500, 460, 320, 100]} bg={C.cobalt} end={S.close + 0.6}>
      <AbsoluteFill style={{ transform: `translate(${(960 - hero.x - G / 2) * z}px, ${(540 - hero.y - G / 2) * z}px) scale(${Math.exp(z * 3.2)})`, transformOrigin: `${hero.x + G / 2}px ${hero.y + G / 2}px` }}>
        {outl.map((o) => { const k = p(t, 78.9 + Math.abs(o.b - 5) * 0.07, 1.1); return <div key={o.b} style={{ ...box(o.x, 1010 - o.h * k, o.w, o.h * k), background: "#1B60CB" }} />; })}
        {wins.map((w) => { const k = up(w.b, w.r), hit = Math.floor(hash(w.i + 5) * order * 1.5), on = lit > hit || w === hero && t > 83.3; return <div key={w.i} style={{ ...box(w.x, w.y, G, G), background: w === hero && t > 83.3 ? "#fff" : on ? C.mark : "#4C88E0", transform: `scale(${k})` }} />; })}
        <div style={{ ...box(0, 1010, 1920, 5), background: "#fff" }} />
      </AbsoluteFill>
      <Words text="America builds/$2.2 trillion a year." at={[78.8, 79.24, 79.66, 80.4, 81.3, 81.48]} out={81.85} x={110} y={90} size={168} color="#fff" />
      <Words text="It gets paid for,/one packet at a time." at={[82.0, 82.26, 82.56, 82.96, 83.24, 83.55, 83.85, 84.0, 84.12]} out={84.5} x={110} y={90} size={150} color="#fff" />
      <div style={{ ...box(64, 1030, 1500, 34), fontFamily: SANS, fontSize: 22, color: "#CFE0F8", opacity: p(t, 79.8, 0.4) * (1 - p(t, 81.9, 0.3)) }}>U.S. Census Bureau, total construction spending, annual rate, August 2026</div>
    </CellWipe>
  );
};

// 1:25 Back inside the first cell. It is right this time.
export const Close: React.FC = () => {
  const t = useT(), w = V.c1 - 0.1, CX = BADCELL.x + 95, CY = BADCELL.y + 32;
  return (
    <CellWipe t0={S.close - 0.08} d={0.45} from={[866, 446, 188, 188]} bg={C.paper}>
      {t < w + 0.6 && <Camera id="end" path={[{ t: 84.7, x: CX - 6, y: CY + 4, s: 6.3, rz: -1.5 }, { t: 86.6, x: CX - 6, y: CY, s: 7.2, e: lin }]}>
        <Sheet bad="3,250.00" badStyle={{ background: C.tealWash, color: C.tealText, fontWeight: 640, boxShadow: `inset 0 0 0 3px ${C.teal}` }} />
      </Camera>}
      <CellWipe t0={w - 0.05} d={0.5} from={[300, 340, 1330, 400]} bg={C.paper}>
        <div style={{ position: "absolute", left: 150, top: 150 }}><Wordmark t0={w + 0.05} size={170} quick /></div>
        <Words text={film.tagline.join("/")} at={[87.2, 87.34, 87.5, 87.76, 88.14, 88.4]} x={140} y={510} size={232} hot={{ 4: C.tealText, 5: C.tealText }} />
      </CellWipe>
    </CellWipe>
  );
};
