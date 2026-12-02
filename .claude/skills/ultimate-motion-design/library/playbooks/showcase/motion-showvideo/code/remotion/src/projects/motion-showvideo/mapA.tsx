import React from 'react';
// Kopie von replicas/ref-seamless-11/sceneA.tsx (Karten-Teil) fuer Motion Showvideo S03: Texte auf Nutzer-VO, gebauter Avatar,
// keine Original-Plates. L = bd11-Lokalzeit (Bewegung), VF = Video-Frame (Woerter).
let VF = 0;
export const setVF = (f: number) => { VF = f; };
import {FONT, Sym, Words, abs, blobBg, clamp, eInOutCubic, eOutCubic, glass, lerp, p01, tab} from '../../replicas/ref-seamless-11/kit';

// Szene A (f0–191): Benachrichtigung waechst aus einem Glas-Blob → dreht weg (rotateY) → Karten-Handy dreht herein
// → Sheet faehrt auf, Kamera kippt → Tauchfahrt in die Karte bis zum Navi-Puck → Puck wird zur Glas-Pille (Szene B).

export const bgA = (f: number) => {
  const d = f * 0.5;
  return blobBg('#c7cad7', [
    [1720, 120 + d * 0.3, 700, 'rgba(222,224,229,0.95)'],
    [1380, 1000 - d, 620, 'rgba(158,160,183,0.9)'],
    [120, 980, 620, 'rgba(219,221,226,0.9)'],
    [1180, 560, 420, 'rgba(176,178,196,0.55)'],
    [420, 120, 520, 'rgba(198,204,222,0.6)'],
  ]);
};

// ---------------------------------------------------------------- Benachrichtigung
// measured in the original (agent_A/rim.py, fit with P=2500, origin 960/540): true card 1486x262, centre x 988-991,
// rotateY about its own centre from the start (right edge away), corner radius constant ~102 px (not tied to height)
const NW = 1486, NP = 2500;
const notif = (f: number) => {
  const P: [number, number, number, number, number][] = [
    [6, 997, 340, 220, 300], [8, 997, 360, 262, 380], [9, 997, 372, 440, 394], [10, 997, 432, 640, 392], [11, 994, 480, 870, 385],
    [12, 990, 515, 1080, 372], [13, 988, 535, 1225, 356], [14, 988, 545, 1300, 338], [15, 988, 547.4, 1378, 322], [16, 988, 550.2, 1411, 305],
    [17, 988, 551.7, 1446, 291], [18, 988, 552, 1464, 278], [19, 988, 551.6, 1478, 269], [20, 988, 550.4, 1486, 263], [21, 988, 548.8, 1487, 263.5],
    [22, 988, 546, 1487, 263.5], [23, 988, 543.6, 1487, 263.5], [24, 988, 541.8, 1487, 263.5], [25, 988, 540.4, 1487, 263.5], [26, 988, 539.2, 1487, 263.5],
    [27, 988, 538.5, 1487, 263.5], [28, 988, 537.9, 1486, 263.5], [30, 988.5, 537.5, 1486, 263.5], [36, 990.5, 537.4, 1488, 263.5], [42, 990.5, 537.4, 1486, 263.5],
    [46, 989, 537.4, 1479, 263.5], [48, 989, 537.4, 1476, 263.5], [62, 989, 537.4, 1476, 263.5],
  ];
  const g = (i: number) => tab(f, P.map((p) => [p[0], p[i]] as [number, number]));
  return {cx: g(1), cy: g(2), w: g(3), h: g(4)};
};
const NTH: [number, number][] = [[6, 0], [10, 3], [13, 5.5], [15, 7.2], [17, 7.8], [18, 8.2], [19, 8.8], [20, 9.6], [21, 9.9], [22, 10.5], [24, 11.3], [26, 12.2],
  [28, 13.2], [30, 14.5], [32, 15.7], [34, 16.8], [36, 18.1], [38, 19.2], [40, 20.1], [42, 21.0], [44, 21.9], [46, 23.2], [48, 25.1], [49, 27.0], [50, 28.8],
  [51, 30.7], [52, 32.7], [53, 35.0], [54, 37.2], [55, 40], [56, 42.5], [57, 45.8], [58, 50], [59, 55.3], [60, 62], [61, 71], [62, 82]];

// ---------------------------------------------------------------- Karten-Ebene
// card-local px: x 0..1440 (card centre 720), y = height above the card bottom. Layout rectified from the original
// (agent_A: f84 for the map + collapsed sheet, f120 for the expanded sheet), see agent_A/measurements.md
const PW = 1440, PH = 4200;
const Y = (y: number) => PH - y;
const ROAD = '#c1c6c9', STREET = '#cbd1d3', PARK = '#a8de86', BASE = '#f7f5f2', LBL = '#5f6570';


const Label: React.FC<{x: number; y: number; t: string; rot?: number; s?: number}> = ({x, y, t, rot = 90, s = 25}) => (
  <div style={{position: 'absolute', left: x, top: Y(y), transform: `translate(-50%,-50%) rotate(${rot}deg)`, fontFamily: FONT, fontWeight: 500, fontSize: s * 1.06, letterSpacing: 3.4, color: LBL, whiteSpace: 'nowrap'}}>{t}</div>
);
const VStreet = ({x, y0, y1, w = 19, c = STREET}: {x: number; y0: number; y1: number; w?: number; c?: string}) => (
  <div style={abs(x - w / 2, Y(y1), w, y1 - y0, {background: c})} />
);
const HStreet = ({y, x0 = 0, x1 = PW, w = 19, rot = 0, c = STREET}: {y: number; x0?: number; x1?: number; w?: number; rot?: number; c?: string}) => (
  <div style={abs(x0, Y(y) - w / 2, x1 - x0, w, {background: c, transform: `rotate(${rot}deg)`})} />
);
const VX = [83, 283.5, 489.5, 920.5, 1101, 1287.5]; // vertical streets (measured centres)
const MAINX = 715; // main road centre, 60 wide

// measured in the original via the Work icon (agent_A/brown.py): rises f95-103, overshoots ~40 local px at f106, settles f111
const SHEETY = (f: number, _expand: number) => tab(f, [[95, 313], [96, 330], [97, 420], [98, 560], [99, 730], [100, 925], [101, 1080], [102, 1190], [103, 1312], [104, 1332], [105, 1356], [106, 1364], [107, 1362], [108, 1354], [109, 1340], [110, 1328], [111, 1316], [112, 1306], [113, 1302], [114, 1302], [115, 1305], [116, 1310], [118, 1317]]);
// sheet top edge + header (grabber, search bar, avatar) lead the inner rows by up to ~250 local px while rising (f95-102)
const SHEETH = (f: number) => tab(f, [[94.5, 313], [95, 360], [96, 470], [97, 676], [98, 780], [99, 874], [100, 1060], [101, 1189], [102, 1271], [103, 1312]]);
// search text is typed letter by letter, each letter blurs in over ~3.5 frames (read off the original f63-79)
const TYPE_W: [string, number, number][] = [['or', 126, 2.2], ['maybe', 136.5, 1.8], ['something', 148.5, 1.3]];
const Typed: React.FC<{f: number}> = () => (
  <>{TYPE_W.map(([w, on, per], wi) => (
    <React.Fragment key={wi}>
      {w.split('').map((ch, i) => {
        const o = p01(VF, on + i * per, on + i * per + 5);
        return <span key={i} style={{opacity: o, filter: o < 1 ? `blur(${(1 - o) * 6}px)` : undefined, whiteSpace: 'pre'}}>{ch}</span>;
      })}
      {wi < TYPE_W.length - 1 && <span style={{whiteSpace: 'pre'}}> </span>}
    </React.Fragment>
  ))}</>
);
// filled glyphs like the original (SF-style house/briefcase/bus, thin plus), viewBox 100
const Glyph: React.FC<{k: string; s: number}> = ({k, s}) => (
  <svg width={s} height={s} viewBox="0 0 100 100" style={{display: 'block'}}>
    {k === 'home' && <><path fill="#fff" d="M10 52 L50 19 L90 52 L84 58 L50 30 L16 58 Z" /><rect fill="#fff" x={69} y={22} width={8} height={18} /><path fill="#fff" d="M26 56 L50 36 L74 56 L74 82 L26 82 Z" /><rect fill="rgb(2,178,212)" x={43} y={60} width={15} height={22} /></>}
    {k === 'briefcase' && <><path fill="#fff" fillRule="evenodd" d="M38 22 h24 a3 3 0 0 1 3 3 v10 h-5 v-8 h-20 v8 h-5 v-10 a3 3 0 0 1 3 -3 Z" /><rect fill="#fff" x={17} y={34} width={66} height={19} rx={6} /><rect fill="#fff" x={17} y={54.5} width={66} height={24} rx={6} /></>}
    {k === 'bus' && <path fill="#fff" fillRule="evenodd" d="M36 16 h28 a11 11 0 0 1 11 11 v51 h-5 v8 h-9 v-8 h-22 v8 h-9 v-8 h-5 v-51 a11 11 0 0 1 11 -11 Z M34 29 h32 a2 2 0 0 1 2 2 v24 a2 2 0 0 1 -2 2 h-32 a2 2 0 0 1 -2 -2 v-24 a2 2 0 0 1 2 -2 Z M38 64 a4 4 0 1 0 0.01 0 Z M62 64 a4 4 0 1 0 0.01 0 Z" />}
    {k === 'plus' && <path stroke="#111" strokeWidth={5.5} strokeLinecap="round" d="M50 31 V69 M31 50 H69" />}
  </svg>
);
// the Recents block springs behind the icon rows (Liquid-Glass row tracked in the original, agent_A/rowy.py), local px
const RECY = (f: number) => tab(f, [[100, -230], [102, -200], [103, -180], [104, -175], [105, -105], [106, -41], [107, -24], [108, -8], [109, 8], [110, 19], [111, 25], [112, 28], [113, 27], [114, 17], [115, 8], [116, -1], [117, 0]]);
// hypothesis test (c): the sheet zooms about its top edge while it slides out (f144-152)
// round 3: sheet content vs card edges during the turn-in, phase-correlated on the header (agent_A/wordoff.py), local px
const HDX = (f: number) => tab(f, [[66, 0], [68, -6], [70, -10], [72, -7], [76, 0]]);
const HDY = (f: number) => tab(f, [[66, 0], [68, -2], [70, -4], [72, -4], [76, 0], [118, 0], [120, -3], [124, -11], [128, -10], [132, -10], [136, 0]]);
const SZ = (f: number) => tab(f, [[146, 1], [147, 1.03], [148, 1.1], [149, 1.2], [150, 1.25], [152, 1.25]]);
const MapPlane: React.FC<{f: number; expand: number; ay: number}> = ({f, expand, ay}) => {
  // parks pale out during the dive (orig median 168,222,134 @153 -> 175,223,144 @156 -> 186,230,155 @168 -> 193,226,165 @172)
  const pk = [[168, 175, 186, 193], [222, 223, 230, 226], [134, 144, 155, 165]].map((c) => Math.round(tab(f, [[153, c[0]], [156, c[1]], [168, c[2]], [172, c[3]]])));
  const park = `rgb(${pk.join(',')})`;
  const py = ay;
  // sheet slides down the card while the camera dives (grabber tracked f140-152 in the original)
  const sdy = tab(f, [[136, 0], [138, -25], [140, -42], [142, -80], [144, -140], [146, -245], [148, -410], [150, -624], [152, -743], [156, -1150]]);
  // sheet top edge (card-local y): the content is rigid to the top edge and clipped by the sheet (slides up)
  const yi = SHEETY(f, expand);
  const y1 = f < 103 ? SHEETH(f) : yi;
  const e = clamp((y1 - 313) / 1004, 0, 1.2);
  // round 4: header (grabber, search bar, avatar) measured 8.7/7.7 px too low at f139/140 while the rows below sit (agent_A/wordoff.py)
  const dy = y1 - 1317 + tab(f, [[138, 0], [139, 11], [140, 4], [141, 2], [142, 0]]), dyI = yi - 1317;
  const L = (a: number, b: number) => lerp(a, b, Math.min(1, e));
  const sheet = {x0: L(71, 4), x1: L(1365, 1436), y0: L(81, 51), y1, r: L(116, 160)};
  const sb = {x0: L(111, 115), x1: L(1105, 1112), y0: 1132 + dy, h: L(148, 145)};
  const av = {x: L(1243, 1254), y: 1200 + dy, d: 150};
  const inner = y1 > 420 ? 1 : 0;
  return (
    <div style={{position: 'absolute', left: 0, top: 0, width: PW, height: PH, background: BASE, borderRadius: '0 0 205px 205px', overflow: 'hidden'}}>
      {/* Parks */}
      {[[105, 261], [310, 465], [517, 670]].map(([a, b], i) => <div key={i} style={abs(a, Y(628), b - a, 628 - L(40, 0), {background: park})} />)}
      {/* Strassen unten */}
      {VX.map((x) => <VStreet key={x} x={x} y0={21} y1={658} />)}
      <div style={{opacity: 1 - Math.min(1, e)}}><HStreet y={31} w={20} /></div>
      <HStreet y={649} rot={0.5} />
      {/* Strassen oben (rectified f146/f152/f156, agent_A) */}
      <svg style={{position: 'absolute', left: 0, top: 0}} width={PW} height={PH} viewBox={`0 0 ${PW} ${PH}`}>
        <g transform={`translate(0 ${PH}) scale(1 -1)`} fill="none">
          {/* parks between Barnwall and Excelsior */}
          <path fill={park} d="M0 1442 L140 1402 L140 1260 L205 1255 L205 1235 L185 1230 L185 1195 L245 1195 L245 1210 L262 1205 L262 1115 L390 1115 L390 1000 L0 1000 Z" />
          <path fill={park} d="M160 1522 L480 1500 L480 1000 L440 1000 L440 1370 L405 1372 L405 1410 L375 1412 L375 1440 L305 1442 L305 1460 L250 1462 L250 1480 L160 1500 Z" />
          <path stroke="#ffffff" strokeWidth={3} d="M462 1480 L462 1000" />
          {/* curved streets top-left */}
          <path stroke={STREET} strokeWidth={19} d="M90 2400 L90 1760 Q90 1700 45 1652" />
          <path stroke={STREET} strokeWidth={19} d="M300 2400 L300 1700 Q300 1620 268 1566" />
          {/* Excelsior Dr: grey carriageway + green median, bends up to the left */}
          <path stroke={STREET} strokeWidth={58} d="M-20 1668 C150 1600 300 1557 560 1547 L1460 1547" />
          <path stroke={park} strokeWidth={22} d="M-20 1668 C150 1600 300 1557 560 1547 L1460 1547" />
          <path stroke={STREET} strokeWidth={15} d="M30 1580 C150 1530 280 1494 420 1490 Q437 1490 437 1505 L437 1522" />
          {/* streets right of the main road below Excelsior: cross street + loop */}
          <path stroke={STREET} strokeWidth={19} d="M745 1000 L1460 1000" />
          <path stroke={STREET} strokeWidth={19} d="M930 1000 L930 784 Q930 744 970 744 L1220 744 Q1260 744 1260 784 L1260 1000" />
          <path stroke={STREET} strokeWidth={19} d="M-20 880 L480 880" />
          {/* verticals above Excelsior */}
          {[920, 1096, 1278].map((x) => <path key={x} stroke={STREET} strokeWidth={19} d={`M${x} 1560 L${x} ${PH}`} />)}
        </g>
      </svg>
      <VStreet x={489.5} y0={650} y1={PH} />
      {/* Hauptstrasse + Route */}
      <VStreet x={MAINX} y0={0} y1={PH} w={60} c={ROAD} />
      <VStreet x={MAINX} y0={0} y1={PH} w={3} c="#b7bcbf" />
      {f >= 140 && <div style={abs(719, Y(py), 20, py - 600, {background: '#1a8cff', borderRadius: 8, opacity: 1 - p01(f, 178, 183.5)})} />}
      {f >= 140 && f < PUCK_SCREEN && <div style={{position: 'absolute', left: 729, top: Y(py)}}><Puck d={50 * tab(f, [[160, 1], [166, 1.06]])} /></div>}
      {/* Beschriftungen (auf der Strasse, von oben nach unten lesend) */}
      {[['LEIBACHER', 87, 351], ['HALCOLM', 288.5, 359], ['LEFLOSS', 493.5, 349], ['STUDBAKER RD', MAINX - 8, 329], ['ALLINGHAM', 925.5, 346], ['BENFIELD', 1106, 346], ['CROSSDALE', 1292.5, 344]].map(([t, x, y]) => <Label key={t as string} x={x as number} y={y as number} t={t as string} />)}
      <Label x={1037} y={650} t="BARNWALL ST" rot={0.5} s={24} />
      <Label x={995} y={1568} t="EXCELSIOR DR" rot={0} />
      <Label x={180} y={1628} t="EXCELSIOR DR" rot={14} />
      {[['STUDBAKER RD', MAINX - 14, 1998], ['BRAHAM AVE', 920, 2015], ['BENFIELD AVE', 1096, 2030], ['CROSSDALE AVE', 1278, 2035]].map(([t, x, y]) => <Label key={t as string} x={x as number} y={y as number} t={t as string} />)}
      {/* Sheet */}
      <div style={{position: 'absolute', left: 0, top: 0, width: PW, height: PH, transform: `translate(${HDX(f)}px, ${-sdy + HDY(f)}px) scale(1, ${SZ(f)})`, transformOrigin: `720px ${Y(1317)}px`}}>
        <div style={{...abs(sheet.x0, Y(sheet.y1), sheet.x1 - sheet.x0, sheet.y1 - sheet.y0), ...glass({r: sheet.r, shadow: 0.5, blur: 8, sat: 1, tint: 'rgba(255,255,255,0)'}), backdropFilter: 'blur(28px) saturate(0.45) brightness(0.93)', WebkitBackdropFilter: 'blur(28px) saturate(0.45) brightness(0.93)', boxShadow: '0 16px 36px rgba(40,40,60,0.3), inset 0 0 0 1.5px rgba(255,255,255,0.35)'}} />
        <div style={{...abs(sheet.x0, Y(sheet.y1), sheet.x1 - sheet.x0, sheet.y1 - sheet.y0), borderRadius: sheet.r, overflow: 'hidden'}}><div style={{position: 'absolute', left: -sheet.x0, top: -Y(sheet.y1), width: PW, height: PH}}>
        <div style={abs(634, Y(1298 + dy) - 8.5, 179, 17, {borderRadius: 8.5, background: 'rgba(80,80,88,0.6)'})} />
        <div style={{...abs(sb.x0, Y(sb.y0 + sb.h), sb.x1 - sb.x0, sb.h), borderRadius: sb.h / 2, background: 'rgba(250,249,252,0.45)', backdropFilter: 'blur(6px) saturate(0.6)', WebkitBackdropFilter: 'blur(6px) saturate(0.6)', boxShadow: 'inset 0 0 0 1.5px rgba(255,255,255,0.35), 0 4px 14px rgba(0,0,0,0.05)'}}>
          <div style={{position: 'absolute', left: L(180, 181) - sb.x0 - 35, top: sb.h / 2 - 35}}><Sym k="search" s={70} c="#5e6165" sw={2} /></div>
          <div style={{position: 'absolute', left: L(245, 242) - sb.x0, top: sb.h / 2 - 36, fontFamily: FONT, fontSize: 60, lineHeight: '72px', color: '#64686a', fontWeight: 400, whiteSpace: 'nowrap'}}>
            <Typed f={f} />
          </div>
          <div style={{position: 'absolute', left: L(1042, 1047) - sb.x0 - 30, top: sb.h / 2 - 30}}><Sym k="mic" s={60} c="#5e6165" sw={2} /></div>
        </div>
        <div style={{position: 'absolute', left: av.x - av.d / 2, top: Y(av.y) - av.d / 2, width: av.d, height: av.d, borderRadius: '50%', overflow: 'hidden', background: 'linear-gradient(180deg,#a9adb8,#8a8f9c)'}}>
          <div style={{position: 'absolute', left: av.d * 0.32, top: av.d * 0.16, width: av.d * 0.36, height: av.d * 0.36, borderRadius: '50%', background: '#eef0f4'}} />
          <div style={{position: 'absolute', left: av.d * 0.14, top: av.d * 0.58, width: av.d * 0.72, height: av.d * 0.6, borderRadius: '50%', background: '#eef0f4'}} />
        </div>
        {inner > 0 && (
          <div style={{position: 'absolute', left: 0, top: 0, width: PW, height: PH, transform: `translateY(${-dyI}px)`, fontFamily: FONT}}>
            <div style={{position: 'absolute', left: 90, top: Y(905) - 59.5, fontSize: 63, fontWeight: 800, color: '#111', whiteSpace: 'nowrap'}}>Motion Style<span style={{color: '#b0b0b8', marginLeft: 34}}>›</span></div>
            {[
              ['home', 'linear-gradient(180deg, rgb(3,214,245), rgb(2,163,196))', 'Home', '15 min', '#fff'], ['briefcase', 'linear-gradient(180deg, rgb(192,138,116), rgb(123,78,56))', 'Work', 'Close by', '#fff'],
              ['bus', 'linear-gradient(180deg, rgb(50,156,241), rgb(9,100,228))', 'Transit', 'Nearby', '#fff'], ['plus', 'linear-gradient(180deg, #fdfdfd, #f3f2f4)', 'Add', '', '#111'],
            ].map(([k, c, t, s, ic], i) => {
              const x = [223, 556, 889, 1222][i];
              return (
                <React.Fragment key={k}>
                  <div style={{...abs(x - 135, Y(713) - 135, 270, 270), borderRadius: '50%', background: c, boxShadow: '0 10px 24px rgba(0,0,0,0.12), inset 0 2px 2px rgba(255,255,255,0.4)', display: 'flex', alignItems: 'center', justifyContent: 'center'}}>
                    <Glyph k={k} s={k === 'bus' ? 250 : k === 'plus' ? 215 : 205} />
                  </div>
                  <div style={{position: 'absolute', left: x - 3, top: Y(512) - 27, transform: 'translateX(-50%)', textAlign: 'center', whiteSpace: 'nowrap'}}>
                    <div style={{fontSize: 42.5, lineHeight: '54px', fontWeight: 600, color: '#1c1c1e'}}>{t}</div>
                    <div style={{fontSize: 40.5, lineHeight: '48px', color: '#9a9aa2'}}>{s}</div>
                  </div>
                </React.Fragment>
              );
            })}
            <div style={{position: 'absolute', left: 0, top: 0, width: PW, height: PH, transform: `translateY(${-RECY(f)}px)`}}>
            <div style={{position: 'absolute', left: 80, top: Y(344) - 40, fontSize: 64, lineHeight: '80px', fontWeight: 800, color: '#36363a', whiteSpace: 'nowrap'}}>Recents<span style={{color: '#b0b0b8', marginLeft: 36}}>›</span></div>
            <div style={{...abs(61, Y(268), 1318, 218), borderRadius: 109, background: 'rgba(248,248,249,0.95)', boxShadow: '0 6px 18px rgba(0,0,0,0.06)'}}>
              <div style={{...abs(173 - 61 - 52, 109 - 52, 104, 104), borderRadius: '50%', background: '#656569', display: 'flex', alignItems: 'center', justifyContent: 'center'}}><Sym k="turn" s={60} c="#fff" sw={2.6} /></div>
              <div style={{position: 'absolute', left: 269 - 61, top: 109 - 35, fontSize: 57.5, lineHeight: '70px', color: '#3a3a3e', fontWeight: 500, whiteSpace: 'nowrap'}}><Words f={VF} w={[['a', 159.5], ['little', 168], ['more', 178.8], ['subtle', 184.8]]} gap="0.26em" /></div>
              <div style={{position: 'absolute', left: 1264 - 61 - 32, top: 109 - 32}}><Sym k="dots" s={64} c="#6a6a70" /></div>
            </div>
            </div>
          </div>
        )}
        </div></div>
      </div>
    </div>
  );
};

// Kamera: card-local anchor (720, PH-ay) sits at (Cx, Cy) before perspective; transform rotateZ·rotateX·rotateY·scale
// about that anchor; perspective 2944 at 960/540 (fitted to card edges + icon circularity, agent_A)
const MP = 2944;
const POSE: [number, number, number, number, number, number, number, number][] = [
  // f, Cx, Cy, s, rx, ry, rz, ay
  
  // f97-140 refit on the whole card silhouette incl. rounded corners (agent_A/posefit.py, median-3 smoothed)
  [61, 957, 740, 1.02, 0, -78, 0, 0], [62, 958, 740.5, 1.02, 0, -70, 0, 0], [63, 958.7, 741.2, 1.02, 0, -62.8, 0, 0], [64, 961.6, 744.5, 1.02, 0, -56.1, 0, 0], [65, 962.3, 744.4, 1.02, 0, -50.8, 0, 0], [66, 962.6, 744.5, 1.02, 0, -46.4, 0, 0], [67, 963, 744.4, 1.02, 0, -42.7, 0, 0], [68, 963.1, 744.4, 1.02, 0, -39.4, 0, 0], [69, 962.8, 744.5, 1.02, 0, -36.4, 0, 0], [70, 962.5, 744.6, 1.02, 0, -33.7, 0, 0], [72, 960.9, 744.5, 1.02, 0, -29.2, 0, 0], [74, 959.3, 744.5, 1.02, 0, -25.4, 0, 0], [76, 957.6, 744.3, 1.02, 0, -22.3, 0, 0], [78, 955.3, 744.2, 1.02, 0, -19.6, 0, 0], [80, 953.2, 744.3, 1.02, 0, -17.5, 0, 0], [82, 951, 746.2, 1.02, 0, -15.6, 0, 0], [84, 950.8, 750.7, 1.02, 0.9, -13.4, 0, 0], [86, 950.7, 757.9, 1.02, 1.5, -11.5, 0, 0], [88, 952.5, 768.9, 1.02, 2.6, -9.3, 0, 0], [90, 959.7, 785.5, 1.022, 4.4, -5.5, 0, 0], [92, 966, 811.5, 1.029, 7.7, -2.6, 0, 0], [94, 963.3, 853.9, 1.047, 13.5, -2.1, 0, 0], [95, 961, 877, 1.06, 22, -2.4, 0, 0], [96, 956, 907.8, 1.072, 31, -2.7, 0, 0],
  [97, 958.9, 933.7, 1.070, 36.50, -1.70, 0, 0], [98, 959.3, 936.5, 1.059, 39.30, -1.40, 0, 0], [99, 959.0, 936.4, 1.049, 39.70, -1.20, 0, 0], [100, 958.9, 935.5, 1.039, 41.10, -1.00, 0, 0], [101, 958.8, 934.2, 1.029, 42.10, -0.80, 0, 0], [102, 958.6, 933.0, 0.996, 40.60, -0.70, 0, 0], [103, 958.0, 930.5, 0.991, 41.30, -0.60, 0, 0], [104, 957.5, 928.0, 0.986, 42.00, -0.50, 0, 0], [105, 957.4, 927.8, 0.986, 43.10, -0.45, 0, 0], [106, 957.3, 927.5, 0.985, 44.20, -0.40, 0, 0], [107, 957.2, 927.8, 0.988, 44.80, -0.35, 0, 0], [108, 957.1, 928.1, 0.990, 45.40, -0.30, 0, 0], [109, 957.5, 928.2, 0.990, 45.65, -0.20, 0, 0], [110, 957.9, 928.4, 0.990, 45.90, -0.10, 0, 0], [111, 958.2, 928.1, 0.994, 46.35, -0.05, 0, 0], [112, 958.6, 927.9, 0.998, 46.80, 0.00, 0, 0], [113, 958.5, 926.6, 0.998, 46.85, 0.00, 0, 0], [114, 958.4, 925.4, 0.999, 46.90, 0.00, 0, 0], [115, 958.5, 922.9, 1.001, 47.00, 0.00, 0, 0], [116, 958.7, 920.4, 1.003, 47.10, 0.00, 0, 0], [117, 958.4, 915.0, 1.003, 47.15, 0.00, 0, 0], [118, 958.1, 909.5, 1.004, 47.20, 0.00, 0, 0], [119, 958.2, 903.1, 1.007, 47.30, 0.00, 0, 0], [120, 958.3, 896.7, 1.010, 47.40, 0.00, 0, 0], [121, 958.3, 890.7, 1.016, 47.75, 0.00, 0, 0], [122, 958.3, 884.6, 1.022, 48.10, 0.00, 0, 0], [123, 958.3, 879.5, 1.030, 48.50, 0.00, 0, 0], [124, 958.4, 874.3, 1.038, 48.90, 0.00, 0, 0], [125, 958.2, 870.3, 1.048, 49.30, 0.00, 0, 0], [126, 958.1, 866.4, 1.058, 49.70, 0.00, 0, 0], [127, 958.3, 865.3, 1.070, 50.05, 0.00, 0, 0], [128, 958.5, 864.2, 1.082, 50.40, 0.00, 0, 0], [129, 959.1, 865.7, 1.097, 50.80, 0.00, 0, 0], [130, 959.7, 867.2, 1.111, 51.20, 0.00, 0, 0], [131, 959.8, 872.8, 1.130, 51.60, 0.00, 0, 0], [132, 959.8, 878.3, 1.149, 52.00, 0.00, 0, 0], [133, 959.4, 886.8, 1.172, 52.40, 0.00, 0, 0], [134, 959.0, 895.4, 1.195, 52.80, 0.00, 0, 0], [135, 959.2, 907.6, 1.223, 53.20, 0.00, 0, 0], [136, 959.4, 919.8, 1.251, 53.60, 0.00, 0, 0], [137, 959.8, 930.8, 1.284, 54.10, 0.00, 0, 0], [138, 960.2, 941.7, 1.318, 54.60, 0.00, 0, 0], [139, 960.1, 970.3, 1.369, 55.35, 0.00, 0, 0], [140, 960.0, 998.9, 1.420, 55.5, 0.00, 0, 0],
  [141, 960.5, 1027, 1.5, 56.5, 0, 0, 0],
];
// dive (f>=140): anchor = puck at card-local (729, ay) placed at (Cx, Cy, tz); translateZ·rotateZ·rotateX·scale(1.42)
// fitted per frame to the main-road edges, the puck and the Excelsior median (agent_A/divefit_run.py)
const AX = 729, S0 = 1.42, DIVE0 = 140.5;
const DIVE: [number, number, number, number, number, number, number][] = [
  // f, Cx, Cy, tz, rx, rz, ay
  [140, 961.3, 758.5, -364, 55, 0, 312], [141, 961.3, 731.2, -330, 55.3, 0, 363], [142, 960.9, 703.9, -296, 55.7, 0, 414], [143, 961.2, 677.6, -243, 56.1, 0, 471],
  [144, 961.4, 653.9, -199, 56.1, 0, 535], [145, 961, 624.2, -162, 57, 0, 579], [146, 961.3, 601.3, -104, 57, 0, 648], [147, 960.9, 572.5, -53, 58, 0, 698],
  [148, 961.1, 544.6, 13, 59.2, 0, 754], [149, 961.1, 523.4, 63, 59.5, 0, 826], [150, 960.9, 499.3, 117, 60.3, 0, 891], [151, 961.5, 475.1, 177, 61.5, 0, 956],
  [152, 961.2, 470.4, 230, 61.2, 0, 1023], [153, 961.2, 470.7, 311, 61.1, 0, 1082], [154, 961.2, 472.4, 394, 61, 0, 1140], [155, 961.4, 477.7, 483, 60.7, 0, 1196],
  [156, 962.1, 486.1, 592, 60.1, 0, 1249], [157, 962.1, 495.1, 682, 59.6, 0, 1295], [158, 961.6, 504.8, 765, 59.1, 0, 1338], [159, 962, 515.2, 860, 58.1, 0, 1382],
  [160, 961.6, 527, 934, 57.3, 0, 1417], [161, 961.9, 536.7, 1020, 56, 0, 1454], [162, 961.6, 544.4, 1089, 54.5, 0, 1490], [163, 961.6, 551, 1150, 53, 0, 1524],
  [164, 961.5, 556.5, 1210, 51.4, 0, 1564], [165, 961.4, 560, 1265, 49.4, 0, 1590], [166, 961.5, 561.6, 1316, 47.5, 0, 1618], [167, 961.3, 561.1, 1375, 43.2, 0, 1637],
  [168, 961.4, 558.3, 1425, 39.4, 0, 1659], [169, 961.6, 555.5, 1472, 36.1, 0, 1679], [170, 961.3, 549.2, 1515, 32.5, 0, 1699], [171, 961.3, 538.6, 1550, 29.8, 0, 1722],
  [172, 961, 533.2, 1570, 26.9, 0, 1745], [173, 961, 528.3, 1598, 22.1, 0, 1768], [174, 960.8, 532.6, 1632, 18.8, 0, 1791], [175, 960.6, 529.1, 1662, 16.1, 0, 1805],
  [176, 961, 526, 1685, 12.5, 0, 1812], [178, 961, 522, 1735, 9, 0.5, 1833], [180, 961, 520, 1790, 7, 1.5, 1848], [182, 961, 515, 1840, 5, 4, 1858],
  [183, 961, 514, 1862, 4.5, 6.5, 1863], [184, 961, 513, 1885, 4, 9.7, 1868], [185, 961, 512.5, 1908, 3.8, 14, 1883], [186, 961, 512, 1930, 3.5, 19.5, 1890],
  [187, 961, 511.5, 1952, 3.2, 29, 1898], [188, 961, 511, 1975, 3, 45, 1906], [189, 961, 510.5, 1997, 2.8, 54, 1913], [190, 961, 510, 2020, 2.6, 58, 1919], [192, 961, 510, 2060, 2.5, 66, 1928],
];
const camD = (f: number) => {
  const g = (i: number) => tab(f, DIVE.map((p) => [p[0], p[i]] as [number, number]));
  return {Cx: g(1), Cy: g(2), tz: g(3), rx: g(4), rz: g(5), ay: g(6)};
};
// round 4: the original's card SILHOUETTE (all four edges + rounded bottom corners, agent_A/posefit.py) sits 8-24 px outside
// the card that carries the map layout (the layout was rectified with POSE, refitting POSE moved the interior: rr 8.6 -> 12.8).
// So the silhouette is drawn as its own plane with its own pose, under the map plane: it only shows where it is wider.
const POSE_S: [number, number, number, number, number, number][] = [
  [97, 957.9, 934.4, 1.070, 33.02, -1.68], [98, 960.3, 936.7, 1.060, 36.97, -1.48], [99, 960.5, 936.7, 1.050, 39.47, -1.14], [100, 960.6, 935.9, 1.040, 41.39, -0.92], [101, 960.9, 934.4, 1.040, 42.89, -0.72], [102, 964.0, 932.6, 1.020, 43.73, -0.47], [103, 969.4, 922.3, 1.020, 44.27, 1.37], [104, 969.4, 920.0, 1.010, 44.63, 1.62], [105, 967.5, 918.6, 1.010, 45.41, 1.76], [106, 967.3, 918.6, 1.010, 46.06, 1.76], [107, 966.4, 918.6, 1.010, 46.75, 1.76], [108, 959.7, 927.4, 1.010, 47.65, 0.24], [109, 959.7, 927.5, 1.010, 47.97, 0.18], [110, 959.7, 927.8, 1.010, 48.26, 0.18], [111, 959.7, 927.8, 1.010, 48.38, 0.16], [112, 959.7, 927.5, 1.020, 48.50, 0.15], [113, 959.7, 926.6, 1.020, 48.55, 0.15], [114, 959.6, 925.4, 1.020, 48.60, 0.15], [115, 959.6, 923.6, 1.020, 48.63, 0.16], [116, 959.5, 920.0, 1.020, 48.71, 0.18], [117, 959.3, 915.3, 1.020, 48.92, 0.18], [118, 959.3, 909.6, 1.030, 49.15, 0.18], [119, 959.1, 903.1, 1.030, 49.42, 0.22], [120, 959.1, 896.3, 1.040, 49.73, 0.22], [121, 958.9, 890.7, 1.040, 50.03, 0.22], [122, 958.8, 884.2, 1.050, 50.38, 0.18], [123, 958.5, 879.0, 1.060, 50.78, 0.22], [124, 958.5, 874.0, 1.060, 51.12, 0.22], [125, 958.4, 869.5, 1.070, 51.46, 0.22], [126, 958.3, 866.4, 1.090, 51.88, 0.23], [127, 958.3, 864.3, 1.100, 52.23, 0.23], [128, 958.4, 863.9, 1.110, 52.60, 0.23], [129, 958.4, 863.9, 1.130, 52.99, 0.23], [130, 958.1, 867.3, 1.140, 53.39, 0.21], [131, 958.1, 871.8, 1.160, 53.73, 0.21], [132, 958.1, 878.0, 1.180, 54.12, 0.21], [133, 958.1, 885.9, 1.200, 54.50, 0.20], [134, 958.1, 895.0, 1.230, 54.89, 0.20], [135, 958.2, 906.6, 1.260, 55.24, 0.20], [136, 958.3, 920.0, 1.290, 55.59, 0.20], [137, 965.9, 923.3, 1.320, 56.08, 1.21], [138, 965.9, 941.8, 1.350, 56.44, 1.21], [139, 960.1, 967.0, 1.400, 56.84, 0.51], [140, 956.4, 1004.5, 1.450, 56.84, 0.08],
];
const CSH = (globalThis as any).__CSH ?? [4, 36, 0.2];
const camS = (f: number) => {
  const g = (i: number) => tab(f, POSE_S.map((p) => [p[0], p[i]] as [number, number]));
  return {Cx: g(1), Cy: g(2), s: g(3), rx: g(4), ry: g(5)};
};
const camA = (f: number) => {
  const g = (i: number) => tab(f, POSE.map((p) => [p[0], p[i]] as [number, number]));
  return {Cx: g(1), Cy: g(2), s: g(3), rx: g(4), ry: g(5), rz: g(6), ay: g(7)};
};

// from f176 the puck is drawn in screen space (measured in the original, agent_A/puckd.py): it stays sharp while the map
// blurs away, its outer ring turns into the clear glass capsule that scene B starts with at f192 (capL 470 / capH 214 / -15.5 deg)
const PUCK_SCREEN = 176;
// screen-space map offset once the puck is decoupled: road edges orig-rebuild (divecmp.py) +3 @176/180, +19 @184, +34 @186
// round 3: refit by masked registration of the whole map (agent_A/mapreg.py) once the road turns diagonal
const MAPDX = (f: number) => tab(f, [[178, 0], [180, 4], [182, 10], [184, 12], [186, 18], [187, -2], [188, -6], [189, 2], [192, 2]]);
const MAPDY = (f: number) => tab(f, [[185.5, 0], [186, 16], [187, 80], [188, 92], [189, 104], [190, 120], [192, 125]]);
const ScreenPuck: React.FC<{f: number; rz: number}> = ({f, rz}) => {
  const x = tab(f, [[176, 965], [178, 966], [180, 967], [182, 968], [184, 970], [186, 972], [190, 973], [191, 971], [192, 970]]);
  const y = tab(f, [[176, 508], [178, 498], [180, 495], [182, 500], [184, 510], [186, 521], [188, 530], [190, 535], [191, 536], [192, 537]]);
  const db = tab(f, [[176, 156], [178, 162], [180, 168], [182, 175], [184, 179], [186, 182], [189, 178], [190, 172], [191, 176], [192, 180]]);
  const dw = db * tab(f, [[176, 1.17], [186, 1.12]]);
  const whiteOp = 1 - p01(f, 185.5, 187.5);
  // glass ring -> capsule
  const L = tab(f, [[176, db * 1.67], [184, 178 * 1.62], [187, 285], [189, 285], [190, 272], [191, 329], [192, 470]]);
  const H = tab(f, [[176, db * 1.67], [184, 178 * 1.62], [187, 285], [189, 285], [190, 255], [191, 215], [192, 214]]);
  const ang = tab(f, [[189, 0], [190, -8], [191, -12], [192, -15.5]]);
  const glassFill = tab(f, [[176, 0.88], [186, 0.85], [188, 0.4], [189, 0.12], [191, 0.03], [192, 0.015]]);
  const blueRim = 1 - p01(f, 186, 189);
  const blueOp = tab(f, [[190, 1], [191, 0.85], [192, 0.4]]);
  const blueBlur = tab(f, [[188.5, 0], [190, 6], [191, 12], [192, 14]]);
  const arrowOp = tab(f, [[188, 1], [189, 0.8], [190, 0.5], [191, 0.3], [192, 0]]);
  return (
    <div style={{position: 'absolute', left: x, top: y}}>
      <div style={{position: 'absolute', left: -L / 2, top: -H / 2, width: L, height: H, transform: `rotate(${ang}deg)`, borderRadius: H / 2,
        background: `rgba(253,253,253,${glassFill})`,
        boxShadow: `0 0 34px rgba(0,0,0,${0.13 * blueRim}), 0 12px 22px rgba(30,30,50,${0.16 * (1 - blueRim)}), inset 0 0 0 2px rgba(30,130,255,${0.85 * blueRim}), inset 0 0 0 2.5px rgba(255,255,255,${0.75 * (1 - blueRim)})`}} />
      {whiteOp > 0 && <div style={{position: 'absolute', left: -dw / 2, top: -dw / 2, width: dw, height: dw, borderRadius: '50%', background: '#fff', opacity: whiteOp, boxShadow: '0 6px 16px rgba(0,0,0,0.25)'}} />}
      <div style={{position: 'absolute', left: -db / 2, top: -db / 2, width: db, height: db, borderRadius: '50%', opacity: blueOp, filter: blueBlur > 0 ? `blur(${blueBlur}px)` : undefined,
        background: f < 186 ? 'linear-gradient(180deg,#0080ff,#0079fa)' : `rgb(${[0, 1, 2].map((i) => Math.round(tab(f, [[186, [3, 126, 254][i]], [187, [37, 146, 254][i]], [188, [66, 159, 250][i]], [189, [92, 167, 244][i]], [190, [114, 174, 234][i]], [191, [131, 178, 225][i]], [192, [128, 183, 240][i]]]))).join(',')})`,
        display: 'flex', alignItems: 'center', justifyContent: 'center'}}>
        <div style={{opacity: arrowOp, transform: `rotate(${rz + tab(f, [[186, 0], [187, -4], [189, -4], [190, 0]])}deg)`}}><Sym k="arrow" s={db * 0.9 / 0.86} c="#fff" /></div>
      </div>
    </div>
  );
};
const Puck: React.FC<{d: number; glassy?: number}> = ({d, glassy = 0}) => (
  <div style={{position: 'absolute', left: -d / 2, top: -d / 2, width: d, height: d}}>
    <div style={{position: 'absolute', inset: -d * 0.22, borderRadius: '50%', background: 'rgba(225,236,255,0.6)', boxShadow: 'inset 0 0 0 2px rgba(30,130,255,0.85)'}} />
    <div style={{position: 'absolute', inset: 0, borderRadius: '50%', background: '#fff', boxShadow: '0 6px 16px rgba(0,0,0,0.25)'}} />
    <div style={{position: 'absolute', inset: d * 0.07, borderRadius: '50%', background: 'linear-gradient(180deg,#0080ff,#0079fa)', display: 'flex', alignItems: 'center', justifyContent: 'center'}}>
      <Sym k="arrow" s={d * 0.9} c="#fff" />
    </div>
  </div>
);

export const MapScene: React.FC<{f: number}> = ({f}) => {
  const c = camA(f);
  const d = f >= DIVE0 ? camD(f) : null;
  const expand = p01(f, 93, 102);
  const showMap = f >= 61.75;
  const fade = p01(f, 187, 191);
  const mapOp = tab(f, [[185.5, 1], [186, 0.97], [187, 0.9], [188, 0.8], [189, 0.7], [190, 0.55], [191, 0.4], [192, 0]]);
  const mapBr = tab(f, [[186, 1], [187, 0.965], [188, 0.955], [189, 0.925], [190, 0.895], [191, 0.846]]);
  // in-plane blur in local px (plane is scaled ~4.2x on screen): screen sigma ~1/1.5/3/5/8/11/14 at 183-191
  const mapBlur = tab(f, [[181, 0], [183, 1.3], [185, 1.6], [187, 2.2], [188, 3], [189, 4], [190, 4.8], [191, 5.5]]);
  return (
    <>
      {/* the shared clean plates are black from f147 (map fills the original there): hold the last clean one */}
      {f < 63 && <svg width={0} height={0} style={{position: 'absolute'}}><filter id="mhb" x="-20%" y="-5%" width="140%" height="110%"><feGaussianBlur stdDeviation={`${tab(f, [[61.75, 14], [62, 12], [62.5, 4], [63, 0]])} 0`} /></filter></svg>}
      {showMap && (
        <div style={{position: 'absolute', inset: 0, filter: f < 63 ? 'url(#mhb)' : undefined, transformOrigin: '960px 540px', transform: d ? `translate(${MAPDX(f)}px, ${MAPDY(f)}px) scale(${MP / (MP - d.tz)})` : undefined, opacity: mapOp}}>
        <div style={{position: 'absolute', inset: 0, perspective: d ? MP - d.tz : MP, perspectiveOrigin: '960px 540px'}}>
          {!d && f >= 102.5 && f < 138 && (() => {
            const q = camS(f);
            return (
              <div style={{position: 'absolute', left: q.Cx - 720, top: q.Cy - PH, width: PW, height: PH, transformOrigin: `720px ${PH}px`, transform: `rotateX(${q.rx}deg) rotateY(${q.ry}deg) scale(${q.s})`, opacity: p01(f, 102.5, 103.5) * (1 - p01(f, 137, 138))}}>
                <div style={{position: 'absolute', inset: 0, background: '#dfdde0', borderRadius: '0 0 205px 205px', boxShadow: `0 ${CSH[0]}px ${CSH[1]}px rgba(20,20,40,${CSH[2]})`}} />
              </div>
            );
          })()}
          <div
            style={{
              position: 'absolute', left: d ? d.Cx - AX : c.Cx - 720, top: d ? d.Cy - Y(d.ay) : c.Cy - Y(c.ay), width: PW, height: PH,
              transformOrigin: d ? `${AX}px ${Y(d.ay)}px` : `720px ${Y(c.ay)}px`,
              transform: d ? `rotateZ(${d.rz}deg) rotateX(${d.rx}deg) scale(${S0})` : `rotateZ(${c.rz}deg) rotateX(${c.rx}deg) rotateY(${c.ry}deg) scale(${c.s})`,
              filter: mapBlur > 0 ? `blur(${mapBlur}px) saturate(${1 - fade * 0.5}) brightness(${mapBr})` : undefined,
            }}
          >
            <MapPlane f={f} expand={expand} ay={d ? d.ay : 312} />
          </div>
        </div>
        </div>
      )}
      {d && f >= PUCK_SCREEN && <ScreenPuck f={f} rz={d.rz} />}
    </>
  );
};

// motion-blur windows of scene A [from, to, copies, shutter in frames] — owned by this file
export const BLUR_A: [number, number, number, number][] = [
  [62, 66, 8, 0.5],
  [92, 102, 12, 0.6],
  [138, 152, 24, 0.5],
  [184, 191, 12, 0.5],
];
