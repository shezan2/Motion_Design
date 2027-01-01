import React from "react";
import { AbsoluteFill } from "remotion";
import { BADCELL, Sheet } from "../Sheet";
import { blend, box, C, Camera, CellWipe, hash, keys, land, leave, lin, mix, MONO, p, pop, S, SANS, shadow, soft, travel, useT, V, Words, Wordmark } from "../lib";

const CX = BADCELL.x + 95, CY = BADCELL.y + 32;

// 0:19 One wrong cell. We open inside it, pull back to the packet, and watch the packet bounce.
export const Hook: React.FC = () => {
  const t = useT();
  if (t >= S.hookEnd) return null;
  const red = p(t, V.h1 + 0.62, 0.18), strike = p(t, V.h2 + 2.0, 0.4, travel), fix = p(t, V.h2 + 2.4, 0.5);
  const hit = V.h3 + 1.3; // "bounces"
  const go = keys(t, [[6.45, 0], [hit, 1180, leave], [hit + 0.85, 0, land]]);
  const stamp = p(t, hit + 0.02, 0.16, leave);
  const jolt = t > hit ? Math.exp(-(t - hit) * 9) * Math.sin((t - hit) * 60) * 10 : 0;
  return (
    <CellWipe t0={S.hook - 0.12} d={0.5} from={[949, 490, 22, 100]} bg={blend(C.paper, C.wash, p(t, 5.8, 1, soft))}>
      <Camera id="hook" path={[
        { t: 0, x: CX - 6, y: CY + 4, s: 7.3, rz: -1.5 }, { t: 5.75, x: CX + 2, y: CY - 7, s: 5.9, rz: 0, e: lin },
        { t: 6.95, x: 915, y: 500, s: 0.93, rx: 16, ry: -12 }, { t: 8.5, x: 915, y: 500, s: 0.97, rx: 14, ry: -9, e: lin },
        { t: 9.6, x: 1704, y: 930, s: 4.1, e: travel }, { t: S.hookEnd, x: 1704, y: 930, s: 5, e: lin },
      ]}>
        <div style={{ transform: `translate(${go}px, ${jolt}px) rotate(${go * 0.006}deg)` }}>
          <Sheet rowTint={t > 5.4 ? "#FFF6F6" : undefined}
            badStyle={{ background: red > 0 ? blend(C.paper, C.redWash, red) : undefined, boxShadow: `inset 0 0 0 ${red * 3}px ${C.red}`, color: blend(C.ink, C.red, red) }}
            bad={<span style={{ position: "relative" }}>6,500.00<span style={{ position: "absolute", left: -4, right: -4, top: "50%", height: 2.4, background: C.red, transform: `scaleX(${strike})`, transformOrigin: "0 0" }} /></span>}>
            {fix > 0 && t < 6.2 && <div style={{ opacity: 1 - p(t, 5.85, 0.25, leave), ...box(CX - 79, CY - 84, 158, 42), textAlign: "right", fontFamily: MONO, fontWeight: 640, fontSize: 22, lineHeight: "42px", color: C.tealText, background: C.tealWash, clipPath: `inset(0 ${(1 - fix) * 100}% 0 0)`, paddingRight: 10, boxSizing: "border-box" }}>3,250.00</div>}
            {t >= hit && <div style={{ ...box(470, 330, 900, 250), boxSizing: "border-box", border: `16px solid ${C.red}`, color: C.red, display: "flex", alignItems: "center", justifyContent: "center", fontFamily: SANS, fontWeight: 800, fontSize: 168, letterSpacing: "-0.02em", background: "rgba(255,255,255,.86)", transform: `rotate(-7deg) scale(${mix(1.9, 1, stamp)})`, opacity: stamp * (1 - p(t, 9.2, 0.3)) }}>Returned</div>}
          </Sheet>
        </div>
      </Camera>
    </CellWipe>
  );
};

// The film itself freezes: hard cut to ice, nothing moves, only the days count.
const DAY = { x: 150, y: 520, w: 54 };
const dayOn = (t: number, i: number) => i < 30 && t >= mix(14.15, 15.35, i / 29);
const payday = (i: number) => i === 13 || i === 27;
export const Freeze: React.FC = () => {
  const t = useT();
  if (t < S.freeze || t >= S.trades) return null;
  const k = p(t, 13.75, 0.6, travel), n = Array.from({ length: 30 }, (_, i) => i).filter((i) => dayOn(t, i)).length;
  const frost = p(t, S.freeze, 0.5), sz = mix(190, 210, k), pay = V.f3;
  return (
    <AbsoluteFill style={{ background: C.ice }}>
      <AbsoluteFill style={{ background: "radial-gradient(ellipse at 50% 50%, rgba(255,255,255,0) 42%, #fff 112%)", opacity: frost }} />
      <div style={{ position: "absolute", left: mix(960 - 627, 150, k), top: mix(540 - 95, 90, k), fontFamily: MONO, fontWeight: 620, fontSize: sz, lineHeight: 1, letterSpacing: `${mix(0, -0.05, k)}em`, color: C.iceInk, whiteSpace: "nowrap" }}>$150,000.00</div>
      {n > 0 && <div style={{ ...box(150, 340, 1500, 110), fontFamily: SANS, fontWeight: 620, fontSize: 96, lineHeight: 1.06, letterSpacing: "-0.032em", color: C.ink }}>Frozen for another <span style={{ fontVariantNumeric: "tabular-nums" }}>{n}</span> {n === 1 ? "day" : "days"}</div>}
      {Array.from({ length: 60 }, (_, i) => {
        const on = dayOn(t, i), pk = payday(i) ? p(t, pay + Math.floor(i / 14) * 0.12, 0.4, pop) : 0;
        return <div key={i} style={{ ...box(DAY.x + (i % 30) * DAY.w, DAY.y + Math.floor(i / 30) * DAY.w, DAY.w, DAY.w), boxSizing: "border-box", border: `1.5px solid ${C.iceInk}`, marginLeft: -0.75, background: pk > 0 ? C.red : on ? C.iceInk : "rgba(255,255,255,.55)", transform: `scale(${1 + pk * 0.22})`, zIndex: pk > 0 ? 2 : 0, opacity: p(t, 13.85 + (i % 30) * 0.006, 0.2) }} />;
      })}
      <Words text="Payroll doesn't wait." at={[pay, pay + 0.42, pay + 0.9]} x={150} y={700} size={150} hot={{ 0: C.red }} />
      <div style={{ ...box(150, 938, 1650, 60), fontFamily: SANS, fontWeight: 520, fontSize: 38, letterSpacing: "-0.01em", color: C.ink2, opacity: p(t, 15.0, 0.4) }}>7 in 10 contractors covered crews or suppliers while waiting to be paid. <span style={{ color: C.mute, fontSize: 28 }}>Rabbet, December 2026</span></div>
    </AbsoluteFill>
  );
};

// 0:18 The sixty days become sixty windows: who this happens to.
const F = { x: 1010, y: 300, d: 80, w: 56 };
export const Trades: React.FC = () => {
  const t = useT();
  if (t < S.trades || t >= S.rekey + 0.75) return null;
  const wire = p(t, V.p1 + 1.3, 1.5, soft), pipe = p(t, V.p1 + 1.94, 0.75, soft), roof = p(t, V.p1 + 2.5, 0.28, leave), sh = p(t, 18.5, 0.9, travel);
  const len = 6 * 800 + 5 * 80 + 60, cells = Array.from({ length: 60 }, (_, i) => i);
  let d = `M ${F.x - 12} 885 V ${F.y + 6 * 80 - 12}`;
  for (let r = 5; r >= 0; r--) { const y = F.y + r * 80 + 68; d += ` H ${r % 2 ? F.x + 788 : F.x - 12} ${r ? `V ${y - 80}` : ""}`; }
  const jolt = roof >= 1 ? Math.exp(-(t - V.p1 - 2.78) * 10) * 9 : 0;
  const push = p(t, S.rekey, 0.7, travel);
  const win = { x: F.x + 2 * 80 + 28, y: F.y + 2 * 80 + 28 };
  return (
    <AbsoluteFill style={{ background: blend(C.ice, C.cobalt, p(t, S.trades, 0.45, soft)) }}>
      <div style={{ position: "absolute", inset: 0, transform: `translateY(${jolt}px) scale(${1 + push * 2.2})`, transformOrigin: `${win.x}px ${win.y}px` }}>
        <svg width="1920" height="1080" style={{ position: "absolute" }} fill="none">
          <path d="M 60 900 H 1900" stroke="#fff" strokeWidth="4" strokeDasharray="1840" strokeDashoffset={1840 * (1 - sh)} />
          <path d={`M ${F.x - 30} 900 V ${F.y - 24} H ${F.x + 806} V 900`} stroke="#fff" strokeWidth="4" strokeDasharray="2120" strokeDashoffset={2120 * (1 - sh)} />
          <path d={`M ${F.x + 350} 900 V 815 H ${F.x + 426} V 900`} stroke="#fff" strokeWidth="4" opacity={sh > 0.9 ? 1 : 0} />
          <path d={d} stroke={C.mark} strokeWidth="6" strokeDasharray={len} strokeDashoffset={len * (1 - wire)} opacity={wire > 0 ? 1 : 0} />
          {[3, 7].map((c, i) => <path key={c} d={`M ${F.x + c * 80 - 12} 898 V ${F.y - 10}`} stroke="#9CC2F5" strokeWidth="15" strokeDasharray="640" strokeDashoffset={640 * (1 - p(t, V.p1 + 1.94 + i * 0.14, 0.7, soft))} opacity={pipe > 0 ? 1 : 0} />)}
          <rect x={F.x - 62} y={F.y - 62 - (1 - roof) * 420} width="900" height="38" fill="#fff" opacity={roof > 0 ? 1 : 0} />
        </svg>
        {cells.map((i) => {
          const k = p(t, S.trades + hash(i) * 0.28, 0.72, travel), r = Math.floor(i / 10), c = i % 10;
          const seq = (5 - r) * 10 + (r % 2 ? c : 9 - c), lit = p(t, V.p1 + 1.3 + (seq / 60) * 1.35 + 0.05, 0.16);
          const w = mix(DAY.w, F.w, k);
          return <div key={i} style={{ ...box(mix(DAY.x + (i % 30) * DAY.w, F.x + c * 80, k), mix(DAY.y + Math.floor(i / 30) * DAY.w, F.y + r * 80, k) - Math.sin(k * Math.PI) * 90 * hash(i + 9), w, w), background: lit > 0 ? blend("#3C78D2", C.mark, lit) : blend(payday(i) ? C.red : i < 30 ? C.iceInk : "#EEF4FA", "#3C78D2", k) }} />;
        })}
      </div>
      <Words text="They wire,/pipe and/roof every/building." at={[V.p1 + 1.0, V.p1 + 1.28, V.p1 + 1.92, V.p1 + 2.4, V.p1 + 2.74, V.p1 + 3.18, V.p1 + 3.5]} out={S.rekey - 0.05} x={120} y={290} size={142} color="#fff" />
    </AbsoluteFill>
  );
};

// 0:22.8 Billing by hand, then typing it all again for each contractor.
const TY: [string, string, string][] = [["01", "Mobilization & permits", "24,000.00"], ["02", "Temporary power", "42,000.00"], ["03", "Rough-in electrical", "65,000.00"], ["04", "Switchgear", "72,000.00"], ["05", "Feeders & branch circuits", "52,000.00"], ["06", "Lighting fixtures", "24,000.00"], ["07", "Fire alarm", "0.00"], ["08", "Testing & closeout", "0.00"]];
const typed = (t: number, s: string, t0: number, cps = 26) => s.slice(0, Math.max(0, Math.floor((t - t0) * cps)));
const PORT = [["Textura", "#FFFFFF"], ["GCPay", "#FFFFFF"], ["Procore", "#FFFFFF"], ["Email", "#FFFFFF"]];
const RULES = ["5% retainage after halfway", "Waivers must be notarized", "No unsigned change orders", "In by the 20th, or wait"];
export const Rekey: React.FC = () => {
  const t = useT(), a = p(t, 26.45, 0.9, travel), out = (i: number) => p(t, 32.35 + i * 0.05, 0.5, leave);
  const o0 = out(0), X = mix(790, 100, a), Y = mix(150, 330, a), sc = mix(1, 0.62, a);
  const into = (x: number, y: number, o: number) => `translate(${(960 - x) * o}px, ${(540 - y) * o}px) scale(${1 - o * 0.97})`;
  return (
    <CellWipe t0={S.rekey} from={[F.x + 160, F.y + 160, 56, 56]} bg={C.wash} end={S.reveal + 0.6}>
      <div style={{ ...box(X, Y, 1020, 780), transform: `${into(X + 510 * sc, Y + 390 * sc, o0)} scale(${sc})`, transformOrigin: o0 ? "50% 50%" : "0 0", background: C.paper, boxShadow: shadow, left: o0 ? X - 510 * (1 - sc) : X, top: o0 ? Y - 390 * (1 - sc) : Y }}>
        <div style={{ height: 66, background: "#1E6B43", color: "#fff", fontFamily: SANS, fontWeight: 580, fontSize: 27, display: "flex", alignItems: "center", padding: "0 26px" }}>Pay app 6 FINAL v3.xlsx</div>
        {TY.map(([n, d, v], i) => {
          const t0 = 23.35 + i * 0.36, cur = t > t0 && t < t0 + 0.36;
          return <div key={n} style={{ display: "flex", height: 89, alignItems: "center", borderBottom: `1px solid ${C.hair}`, fontSize: 31, color: C.ink }}>
            <div style={{ width: 90, height: "100%", display: "flex", alignItems: "center", justifyContent: "center", background: "#F1F4F7", color: C.mute, fontFamily: MONO, fontSize: 25 }}>{i + 1}</div>
            <div style={{ flex: 1, padding: "0 26px", fontFamily: SANS }}>{d}</div>
            <div style={{ width: 310, height: "100%", display: "flex", alignItems: "center", justifyContent: "flex-end", padding: "0 24px", boxSizing: "border-box", fontFamily: MONO, boxShadow: cur ? "inset 0 0 0 4px #1E6B43" : undefined, borderLeft: `1px solid ${C.hair}` }}>{typed(t, v, t0, 34)}</div>
          </div>;
        })}
      </div>
      {PORT.map(([name], i) => {
        const x = 880 + (i % 2) * 480, y = 280 + Math.floor(i / 2) * 375, t0 = 27.0 + i * 0.42, k = p(t, t0, 0.6), o = out(i + 1), fly = p(t, t0 + 0.15, 0.55, travel), nk = p(t, V.p3 + 0.25 + i * 0.32, 0.3, pop);
        return <React.Fragment key={name}>
          <div style={{ ...box(x, y, 440, 335), background: C.paper, boxShadow: shadow, opacity: k > 0 ? 1 : 0, transform: `${into(x + 220, y + 167, o)} translateX(${(1 - k) * 900}px)` }}>
            <div style={{ height: 58, background: C.ink, color: "#fff", fontFamily: SANS, fontWeight: 600, fontSize: 27, display: "flex", alignItems: "center", padding: "0 22px" }}>{name}</div>
            {["Completed", "Retainage"].map((f, j) => <div key={f} style={{ padding: "16px 22px 0" }}>
              <div style={{ fontFamily: SANS, fontSize: 22, color: C.mute, marginBottom: 6 }}>{f}</div>
              <div style={{ height: 58, border: `2px solid ${C.hair}`, fontFamily: MONO, fontSize: 30, display: "flex", alignItems: "center", padding: "0 14px", color: C.ink }}>{typed(t, j ? "6,500.00" : "65,000.00", t0 + 0.7 + j * 0.42, 24)}</div>
            </div>)}
          </div>
          {fly > 0 && fly < 1 && <div style={{ ...box(mix(540, x + 24, fly), mix(590, y + 110, fly), 250, 54), background: C.mark, fontFamily: MONO, fontSize: 30, display: "flex", alignItems: "center", justifyContent: "center", color: C.ink }}>65,000.00</div>}
          {nk > 0 && <div style={{ ...box(x + 52, y + 276, 410, 76), background: C.mark, fontFamily: SANS, fontWeight: 620, fontSize: 30, letterSpacing: "-0.01em", color: C.ink, display: "flex", alignItems: "center", justifyContent: "center", boxShadow: "0 16px 30px -10px rgba(60,40,0,.4)", transform: `${into(x + 257, y + 314, o)} rotate(${[-3, 2, 2.5, -2][i]}deg) scale(${mix(1.5, 1, nk)})`, opacity: Math.min(1, nk * 2) }}>{RULES[i]}</div>}
        </React.Fragment>;
      })}
      <Words text="Billed/by hand,/in Excel." at={[23.6, 24.45, 24.72, 25.28, 25.55]} out={26.35} x={110} y={330} size={142} />
      <Words text="Then typed again for every contractor." at={[26.56, 26.85, 27.1, 28.75, 28.95, 29.25]} out={30.05} x={100} y={104} size={92} />
      <Words text="Each with its own unwritten rules." at={[30.3, 30.65, 30.8, 31.0, 31.25, 31.85]} out={32.3} x={100} y={104} size={92} />
    </CellWipe>
  );
};

// 0:33 The name, resolved like a ledger entry and closed with a double rule.
export const Reveal: React.FC = () => {
  const r = V.r1;
  return (
    <CellWipe t0={S.reveal - 0.1} d={0.55} from={[930, 530, 60, 20]} bg={C.paper} end={S.rulebook + 0.75}>
      <div style={{ position: "absolute", left: 0, right: 0, top: 265, textAlign: "center" }}><Wordmark t0={S.reveal + 0.3} size={310} /></div>
      <Words text="Checks the packet before it goes out." at={[r + 0.46, r + 0.82, r + 0.98, r + 1.5, r + 1.82, r + 1.98, r + 2.42].map((x) => x - 0.08)} y={742} size={92} align="center" />
    </CellWipe>
  );
};
