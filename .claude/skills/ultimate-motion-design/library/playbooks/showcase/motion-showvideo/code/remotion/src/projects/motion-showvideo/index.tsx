// Motion Showvideo (Nutzer, 16.11.2026) – Apple Liquid Glass, VO 19,72 s.
// S01 (f0–94)  bd11-A Glas-Blob → Notification „So, you want to make" → Morph zur Spotlight-Leiste „silky smooth animations"
// S02 (f94–125) bd1-B Push nach unten in den Player „just like this" (Buchstaben klappen hoch)
// Kurven/Timings aus den abgenommenen Nachbauten (bd11 sceneA notif/NTH, bd1 sceneAB dyA/Bmain/FL). KEIN Originalmaterial:
// Hintergruende, Icons, Wallpaper und Nebenfenster sind gebaut.
import React from 'react';
import {AbsoluteFill, Img, continueRender, getInputProps, delayRender, staticFile, useCurrentFrame} from 'remotion';
import {Words, abs, clamp, glass, lerp, p01, spring, tab, eOutCubic, eOutExpo} from '../../replicas/ref-seamless-11/kit';
import TRK from '../../replicas/ref-seamless-1/tracks_AB.json';
import {MapScene, setVF} from './mapA';
import WARP4 from './warp_v4.json';
import PHONE3D from '../../replicas/motionbyemile/phone3d.json';
import {PhoneBody3D} from '../../replicas/motionbyemile/phone3d';
import TD11 from '../../replicas/ref-seamless-11/tracks_D.json';
import {interp as interp11} from '../../replicas/ref-seamless-11/kit';
import {LINE_A as EM_LA, LINE_W as EM_LW, fracAtX as emFracAtX} from '../../replicas/motionbyemile';
import {TaperStroke as EmStroke, trim as emTrim, tab as etab} from '../../replicas/motionbyemile/kit';
// F24: neue VO (vo_v4.wav, Pausen natuerlich auf 0,28 s) — Zeitachse: Bild-Frame -> Design-Zeit (PCHIP durch Satzanfaenge)
const WARP = WARP4 as [number, number][];
const warpF = (f: number) => { const [a, b] = WARP[WARP.length - 1]; return f >= a ? b + (f - a) : tab(f, WARP); };

export const MSV = {fps: 30, frames: 700, w: 1920, h: 1080};
const TR = TRK as unknown as Record<string, any>;
const SF = 'MSVSF';
// SF Pro explizit laden (sonst rendert der erste Frame mit Ersatzschrift → Buchstaben ueberlappen)
let fontReady: Promise<void> | null = null;
const loadSF = () => {
  if (!fontReady) {
    const ff = new FontFace(SF, `url('${staticFile('ref-seamless-1/AB/SFNS.ttf')}') format('truetype')`, {weight: '1 1000'});
    fontReady = ff.load().then((x) => { (document as any).fonts.add(x); });
  }
  return fontReady;
};
const Fonts: React.FC = () => {
  const [h] = React.useState(() => delayRender('SF font'));
  React.useEffect(() => { loadSF().then(() => continueRender(h)).catch(() => continueRender(h)); }, [h]);
  return null;
};

// ---------------------------------------------------------------- 3x3-Matrizen (bd1)
type M3 = number[];
const nrm = (m: M3) => m.map((v) => v / m[8]);
const m3 = (A: M3, B: M3): M3 => {
  const o = new Array(9).fill(0);
  for (let r = 0; r < 3; r++) for (let c = 0; c < 3; c++) for (let k = 0; k < 3; k++) o[r * 3 + c] += A[r * 3 + k] * B[k * 3 + c];
  return o;
};
const T3 = (x: number, y: number): M3 => [1, 0, x, 0, 1, y, 0, 0, 1];
const m3d = (H0: M3) => { const h = nrm(H0); return `matrix3d(${h[0]},${h[3]},0,${h[6]},${h[1]},${h[4]},0,${h[7]},0,0,1,0,${h[2]},${h[5]},0,${h[8]})`; };
const ap = (Hm: M3, x: number, y: number): [number, number] => { const w = Hm[6] * x + Hm[7] * y + Hm[8]; return [(Hm[0] * x + Hm[1] * y + Hm[2]) / w, (Hm[3] * x + Hm[4] * y + Hm[5]) / w]; };
const trk = (name: string, t: number): M3 => {
  const tbl = TR[name] as Record<string, number[]>;
  const ks = Object.keys(tbl).map(Number).sort((a, b) => a - b);
  const tc = clamp(t, ks[0], ks[ks.length - 1]);
  const i0 = Math.floor(tc), i1 = Math.min(i0 + 1, ks[ks.length - 1]);
  const a = nrm(tbl[String(i0)]), b = nrm(tbl[String(i1)]), u = tc - i0;
  return a.map((v, k) => v + (b[k] - v) * u);
};
const Plate: React.FC<{w: number; h: number; Hm: M3; style?: React.CSSProperties; children?: React.ReactNode}> = ({w, h, Hm, style, children}) => (
  <div style={{position: 'absolute', left: 0, top: 0, width: w, height: h, transformOrigin: '0 0', transform: m3d(Hm), ...style}}>{children}</div>
);
// Bewegungsunschaerfe: Mittelwert deckender Unter-Frames
const Avg: React.FC<{ts: number[]; render: (t: number) => React.ReactNode}> = ({ts, render}) => (
  <AbsoluteFill>{ts.map((t, i) => <AbsoluteFill key={i} style={{opacity: 1 / (i + 1)}}>{render(t)}</AbsoluteFill>)}</AbsoluteFill>
);
const shutterTs = (f: number, n: number, sh = 0.4) => (n <= 1 ? [f] : Array.from({length: n}, (_, i) => f + (i / (n - 1) - 0.5) * sh));

// ---------------------------------------------------------------- VO-Wortzeiten (Frames @30)
const W = {so: 0, you: 22.2, want: 26.4, to: 31.2, make: 33, silky: 37.2, smooth: 54, animations: 60.6, just: 94.2, like: 100.2, this: 106.2};

// ================================================================ S01
// Hintergrund: weiche Farbflecken (gebaut, wie bd11 bgA), driften langsam
const BgA: React.FC<{f: number}> = ({f}) => {
  // Nutzer-Wallpaper (macOS Tahoe), driftet langsam (Parallaxe gegen die Kamera)
  const s = 1.06 + 0.0004 * f, x = -0.35 * f, y = -0.1 * f;
  return <Img src={staticFile('motion-showvideo/bg_tahoe.jpg')} style={{position: 'absolute', left: -120, top: -68, width: 2160, height: 1215, objectFit: 'cover', transformOrigin: '50% 50%', transform: `translate(${x}px, ${y}px) scale(${s})`}} />;
};

// Zeitachse der Notification: bd11-Wachstum (lokal f6–20) auf f0–10 gestaucht, danach 1:1 (+10)
const nl = (f: number) => (f < 10 ? 6 + 1.4 * f : f + 10);
const NP: [number, number, number, number, number][] = [
  [6, 997, 340, 220, 300], [8, 997, 360, 262, 380], [9, 997, 372, 440, 394], [10, 997, 432, 640, 392], [11, 994, 480, 870, 385],
  [12, 990, 515, 1080, 372], [13, 988, 535, 1225, 356], [14, 988, 545, 1300, 338], [15, 988, 547.4, 1378, 322], [16, 988, 550.2, 1411, 305],
  [17, 988, 551.7, 1446, 291], [18, 988, 552, 1464, 278], [19, 988, 551.6, 1478, 269], [20, 988, 550.4, 1486, 263], [21, 988, 548.8, 1487, 263.5],
  [22, 988, 546, 1487, 263.5], [24, 988, 541.8, 1487, 263.5], [26, 988, 539.2, 1487, 263.5], [28, 988, 537.9, 1486, 263.5], [30, 988.5, 537.5, 1486, 263.5],
  [36, 990.5, 537.4, 1488, 263.5], [42, 990.5, 537.4, 1486, 263.5], [60, 990, 537.4, 1484, 263.5],
];
const notifRect = (L: number) => {
  const g = (i: number) => tab(L, NP.map((p) => [p[0], p[i]] as [number, number]));
  return {cx: g(1), cy: g(2), w: g(3), h: g(4)};
};
// Ziel des Morphs: Spotlight-Leiste (Glas-Pill)
const SPOT = {cx: 960, cy: 380, w: 1120, h: 116};
const M0 = 36; // Morph-Start (nach „make")
const morphK = (f: number) => spring(f, M0, 11, 0.62); // Objekt federt (~6 % Ueberschwinger)
const NTH: [number, number][] = [[6, 0], [10, 3], [13, 5.5], [15, 7.2], [17, 7.8], [20, 9.6], [24, 11.3], [30, 14.5], [36, 18.1], [46, 18.1]];

// Nachrichten-Icon (Nutzer F15), als Vektor gebaut: gruener Verlauf, weisse Sprechblase mit Schwanz unten links
const AppIcon: React.FC<{s: number}> = ({s}) => (
  <div style={{width: s, height: s, borderRadius: s * 0.225, background: 'linear-gradient(180deg, #66f37a 0%, #2fd34b 55%, #0fbf2f 100%)', boxShadow: 'inset 0 2px 2px rgba(255,255,255,0.35), inset 0 -3px 6px rgba(0,60,0,0.12)', position: 'relative'}}>
    <svg width={s} height={s} viewBox="0 0 100 100" style={{position: 'absolute', inset: 0}}>
      <path fill="#fff" d="M50 21c-19.9 0-36 12.9-36 28.8 0 9.4 5.6 17.7 14.3 23-.5 4.3-2.7 8.5-6.6 11.6 7.1.4 13.6-2.1 18.3-6.1 3.2.7 6.6 1.1 10 1.1 19.9 0 36-12.9 36-28.8S69.9 21 50 21z" />
    </svg>
  </div>
);
const Magnifier: React.FC<{s: number; c?: string}> = ({s, c = '#6e6e78'}) => (
  <svg width={s} height={s} viewBox="0 0 24 24" fill="none" stroke={c} strokeWidth={2.2} strokeLinecap="round"><circle cx="10.5" cy="10.5" r="6.5" /><path d="M15.5 15.5 L21 21" /></svg>
);

// Tippen: Buchstabe fuer Buchstabe, jeder blendet unscharf in ~4 f ein (bd11 Typed)
const TYPE_WORDS: [string, number, number][] = [['silky', W.silky + 2, 2.2], ['smooth', W.smooth, 1.4], ['animations', W.animations, 1.05]];
const TypedSpot: React.FC<{f: number}> = ({f}) => (
  <>{TYPE_WORDS.map(([w, on, per], wi) => (
    <React.Fragment key={wi}>
      {w.split('').map((ch, i) => {
        if (f < on + i * per) return null;
        const o = p01(f, on + i * per, on + i * per + 4);
        return <span key={i} style={{opacity: o, filter: o < 1 ? `blur(${(1 - o) * 6}px)` : undefined, display: 'inline-block', transform: `translateY(${(1 - eOutCubic(o)) * 10}px)`}}>{ch}</span>;
      })}
      {wi < TYPE_WORDS.length - 1 && f >= TYPE_WORDS[wi + 1][1] && <span style={{display: 'inline-block', width: '0.26em'}} />}
    </React.Fragment>
  ))}</>
);
const lastChar = (f: number) => {
  let x = 0;
  TYPE_WORDS.forEach(([w, on, per]) => w.split('').forEach((_, i) => { if (f >= on + i * per) x++; }));
  return x;
};

// Ergebnis-Karte unter der Leiste (Glas), Reihen gestaffelt alle 2 f (bd1 rows 55.4+2k)
const RES_ON = 64;
const ROWS: [string, string, string][] = [
  ['folder', 'Silky Smooth Animations', 'Ordner · Projekte'],
  ['film', 'camera-moves.mp4', 'Video · 0:12'],
  ['film', 'smooth-transitions.mp4', 'Video · 0:08'],
  ['doc', 'kinetic-type.html', 'Dokument'],
];
const RowIcon: React.FC<{k: string}> = ({k}) => k === 'folder' ? (
  <svg width={64} height={52} viewBox="0 0 64 52"><path d="M2 8a6 6 0 0 1 6-6h15l6 6h27a6 6 0 0 1 6 6v30a6 6 0 0 1-6 6H8a6 6 0 0 1-6-6z" fill="#3a9bf5" /><path d="M2 16h60v28a6 6 0 0 1-6 6H8a6 6 0 0 1-6-6z" fill="#62b4ff" /></svg>
) : (
  <svg width={52} height={60} viewBox="0 0 52 60"><path d="M6 2h28l14 14v38a4 4 0 0 1-4 4H6a4 4 0 0 1-4-4V6a4 4 0 0 1 4-4z" fill="#fff" stroke="#c9c9d0" strokeWidth={2} /><path d="M34 2v14h14" fill="#ececf1" stroke="#c9c9d0" strokeWidth={2} />
    {k === 'film' ? <path d="M19 26 L35 35 L19 44 Z" fill="#7a7a86" /> : <path d="M13 28h26M13 35h26M13 42h18" stroke="#9a9aa6" strokeWidth={3} strokeLinecap="round" />}</svg>
);
const Results: React.FC<{f: number}> = ({f}) => {
  const k = spring(f, RES_ON, 13, 0.66);
  if (k <= 0.002) return null;
  const h = 352 * k;
  return (
    <div style={{...abs(SPOT.cx - SPOT.w / 2, SPOT.cy + SPOT.h / 2 + 16, SPOT.w, h), ...glass({r: 36, blur: 26, sat: 1.4}), overflow: 'hidden', opacity: clamp(k * 1.6)}}>
      {ROWS.map(([ic, t, s], i) => {
        const a = clamp((f - (RES_ON + 3 + 2 * i)) / 7);
        if (a <= 0) return null;
        const y = 24 + i * 81 + (1 - eOutCubic(a)) * 20;
        return (
          <div key={i} style={{position: 'absolute', left: 30, right: 30, top: y, height: 72, opacity: a, borderRadius: 20, background: i === 0 ? 'rgba(60,130,246,0.16)' : undefined, display: 'flex', alignItems: 'center', gap: 22, paddingLeft: 20, fontFamily: SF}}>
            <div style={{width: 48, display: 'flex', justifyContent: 'center', transform: 'scale(0.75)'}}><RowIcon k={ic} /></div>
            <div>
              <div style={{fontSize: 30, fontWeight: 600, color: '#111'}}>{t}</div>
              <div style={{fontSize: 21, fontWeight: 450, color: '#6b6b75', marginTop: 2}}>{s}</div>
            </div>
          </div>
        );
      })}
    </div>
  );
};

// Notification → Spotlight: EIN Glas-Objekt, das sich umformt
const MorphCard: React.FC<{f: number}> = ({f}) => {
  if (f < 0) return null;
  const L = nl(f);
  const n = notifRect(Math.min(L, 46));
  const k = morphK(f);
  const cx = lerp(n.cx, SPOT.cx, k), cy = lerp(n.cy, SPOT.cy, k), w = lerp(n.w, SPOT.w, k), h = lerp(n.h, SPOT.h, k);
  const op = p01(L, 6, 8.5);
  const blur = tab(L, [[6, 30], [8, 34], [9, 34], [10, 22], [11, 15], [12, 8], [13, 4], [14, 2.5], [15, 1.2], [16, 0.5], [17, 0]]);
  const th = tab(L, NTH) * (1 - clamp(k)); // leichte Drehung der Karte, richtet sich beim Morph gerade
  const r = f < M0 ? lerp(Math.min(w, h) / 2, Math.min(h / 2, 100), p01(L, 9.5, 12)) : lerp(100, SPOT.h / 2, clamp(k));
  const cop = p01(L, 11.5, 13.5) * (1 - p01(f, M0, M0 + 5)); // Notification-Inhalt
  const sop = p01(f, M0 + 3, M0 + 8); // Spotlight-Inhalt
  const sc = Math.min(1, Math.pow(w / 1486, 0.25));
  const typing = TYPE_WORDS.some(([w, on, per]) => f >= on - 6 && f <= on + w.length * per + 6);
  const caretOn = f >= M0 + 4 && (typing || Math.floor(f / 8) % 2 === 0) && f < W.animations + 16;
  return (
    <div style={{position: 'absolute', inset: 0, perspective: 2500, perspectiveOrigin: '960px 540px'}}>
      <div style={{position: 'absolute', left: cx, top: cy, transform: `rotateY(${th}deg)`, transformStyle: 'preserve-3d', opacity: op}}>
        <div style={{...abs(-w / 2, -h / 2, w, h), ...glass({r, blur: 22, sat: 1.35, tint: 'linear-gradient(180deg, rgba(255,255,255,0.10) 45%, rgba(255,255,255,0.22) 100%), linear-gradient(90deg, rgba(246,247,252,0.72) 0%, rgba(238,240,250,0.62) 100%)'}),
          boxShadow: '0 20px 90px rgba(40,40,80,0.15), inset 0 0 0 1.5px rgba(255,255,255,0.6)', filter: blur > 0.05 ? `blur(${blur}px)` : undefined, overflow: 'hidden'}}>
          {cop > 0.003 && (
            <div style={{position: 'absolute', left: w / 2, top: h / 2, opacity: cop, filter: `blur(${(1 - cop) * 6}px)`, transform: `scale(${sc})`}}>
              <div style={{position: 'absolute', left: -686.5, top: -74.5}}><AppIcon s={151} /></div>
              <div style={{position: 'absolute', left: -480, top: -62, fontFamily: SF, lineHeight: '58px', fontSize: 50.6, whiteSpace: 'nowrap'}}>
                <div style={{fontWeight: 600, color: '#000'}}>Motion</div>
                <div style={{color: '#55555e', fontWeight: 400}}>
                  <Words f={f} w={[['So,', W.so + 6], ['you', W.you], ['want', W.want], ['to', W.to], ['make', W.make]]} gap="0.24em" />
                </div>
              </div>
              <div style={{position: 'absolute', right: -669, top: -86, fontFamily: SF, fontSize: 46, color: '#8f8f98', whiteSpace: 'nowrap'}}>now</div>
            </div>
          )}
          {sop > 0.003 && (
            <div style={{position: 'absolute', left: 0, top: 0, width: w, height: h, opacity: sop, display: 'flex', alignItems: 'center', paddingLeft: 40, fontFamily: SF}}>
              <Magnifier s={44} />
              <div style={{marginLeft: 22, fontSize: 56, fontWeight: 500, color: '#141414', letterSpacing: -0.6, whiteSpace: 'nowrap', display: 'flex', alignItems: 'center'}}>
                <TypedSpot f={f} />
                {caretOn && <span style={{display: 'inline-block', width: 3, height: 52, marginLeft: 3, borderRadius: 2, background: '#3a82f6'}} />}
              </div>
              {lastChar(f) < 2 && <div style={{position: 'absolute', left: 106, fontSize: 56, fontWeight: 400, color: 'rgba(60,60,67,0.3)'}}>Spotlight</div>}
            </div>
          )}
        </div>
      </div>
    </div>
  );
};

// Kamera S01: kriecht stetig (nie federn) – leichter Push + Drift
const camS1 = (f: number) => ({s: 1 + 0.0007 * f + 0.00001 * f * f, x: -0.25 * f, y: 0.12 * f});
const S1At: React.FC<{t: number}> = ({t}) => {
  const c = camS1(t);
  // Uebergang in S02 (bd1 A→B): ganze Ebene faellt nach unten weg, blendet linear aus, wird unscharf
  const dy = tab(t, [[87, 0], [88, 12], [89, 28], [90, 57], [91, 99], [92, 153], [93, 225], [94, 316], [95, 441], [96, 616], [97, 860]]);
  const fade = clamp(1 - (t - 92) / 5);   // wie bd1: voll sichtbar waehrend des Wegschiessens, erst am Ende weg (F14)
  const df = tab(t, [[84, 0], [90, 3], [96, 8]]);
  return (
    <AbsoluteFill style={{background: '#000', overflow: 'hidden'}}>
      {t >= 79.5 && <S2At t={t} noText />}
      <AbsoluteFill style={{opacity: fade, transform: `translateY(${dy}px)`, filter: df > 0.3 ? `blur(${df}px)` : undefined}}>
        <AbsoluteFill style={{transformOrigin: '960px 540px', transform: `translate(${c.x}px, ${c.y}px) scale(${c.s})`}}>
          <BgA f={t} />
          <MorphCard f={t} />
          <Results f={t} />
        </AbsoluteFill>
      </AbsoluteFill>
      {t >= 79.5 && <Plate w={1920} h={1080} Hm={trk('Bmain', t)}><BText t={t} /></Plate>}
    </AbsoluteFill>
  );
};

// ================================================================ S02 (bd1-B, Zeiten 1:1 bd1 f)
const BT = TR.textB as {bnd: number[]};
type FontSpec = {size: number; wght: number; ls: number; base: number; ch: [string, number, number][]};
const FA = TR.fontA as Record<string, FontSpec>;
const Glyphs: React.FC<{spec: FontSpec; box: number; ox: number; oy: number; fill: string}> = ({spec, box, ox, oy, fill}) => (
  <svg style={{position: 'absolute', left: 0, top: 0, overflow: 'visible'}} width={1} height={1}>
    {spec.ch.filter((c) => c[2] === box).map(([c, x], i) => <text key={i} x={x - ox} y={spec.base - oy} fontFamily={SF} fontSize={spec.size} fontWeight={spec.wght} fill={fill}>{c}</text>)}
  </svg>
);
const TOFF = TR.textOff as Record<string, number[]>;
const toffK = Object.keys(TOFF).map(Number).sort((a, b) => a - b);
const tOff = (t: number, i: number) => (t >= 106 ? (i === 2 ? 1 : 0) : tab(t, toffK.map((f) => [f, TOFF[String(f)][i]] as [number, number])));
// Buchstaben klappen hoch (bd1 flip.py), Einsatz pro Wort auf die VO gelegt: just 94 / like 100 / this 106 (je −3 f Vorlauf)
const FL = (() => {
  const on0 = [91.0, 92.0, 92.3, 94.4, 94.3, 94.8, 94.0, 96.3, 98.4, 98.0, 100.2, 99.8];
  const en0 = [96.6, 97.5, 98.5, 99.0, 99.0, 99.6, 100.0, 101.0, 101.6, 102.0, 102.4, 102.9];
  const shift = (i: number) => (i < 4 ? 0 : i < 8 ? (W.like - 3) - 94 : (W.this - 3) - 98);
  return {on: on0.map((v, i) => v + shift(i)), end: en0.map((v, i) => v + shift(i)), pw: 1.15, blur: 4, persp: 2000};
})();
const JLT = 'just like this';
const BText: React.FC<{t: number}> = ({t}) => {
  let li = -1;
  return (
    <div style={{position: 'absolute', left: 0, top: 0, width: 1920, height: 1080, transformOrigin: '955px 545px', transform: `translate(${tOff(t, 0).toFixed(2)}px, ${tOff(t, 1).toFixed(2)}px) scale(${tOff(t, 2).toFixed(4)})`}}>
      <div style={{position: 'absolute', left: 0, width: 1920, top: FA.jlt.base - 118, display: 'flex', justifyContent: 'center', fontFamily: SF, fontSize: 134, fontWeight: 600, letterSpacing: -2, color: '#fdfcfb', lineHeight: '150px'}}>
        {JLT.split('').map((ch, k) => {
          if (ch === ' ') return <span key={k} style={{display: 'inline-block', width: 34}} />;
          const i = ++li;
          const u = clamp((t - FL.on[i]) / (FL.end[i] - FL.on[i]));
          const th = 90 * Math.pow(1 - u, FL.pw), a = u <= 0 ? 0 : 0.5 + 0.5 * u * u, s = FL.blur * (1 - u) * (1 - u);
          return (
            <span key={k} style={{display: 'inline-block', opacity: a, filter: s > 0.3 ? `blur(${s.toFixed(2)}px)` : undefined,
              transformOrigin: '50% 118px', transform: th > 0.05 ? `perspective(${FL.persp}px) rotateX(${th.toFixed(2)}deg)` : undefined}}>{ch}</span>
          );
        })}
      </div>
    </div>
  );
};
type Run = {text: string; size: number; wght: number; base: number; xs: number[]; fill: string};
const TextRun: React.FC<{r: Run}> = ({r}) => (
  <svg style={{position: 'absolute', left: 0, top: 0, overflow: 'visible'}} width={1} height={1}>
    {[...r.text].map((c, i) => (c === ' ' ? null : <text key={i} x={r.xs[i]} y={r.base} fontFamily={SF} fontSize={r.size} fontWeight={r.wght} fill={r.fill}>{c}</text>))}
  </svg>
);
const MB = TR.mainBuilt as {grad: string; title: Run};
const CB = TR.ctrlBuilt as Record<string, Run>;
const BMain: React.FC = () => (
  <>
    <div style={{position: 'absolute', left: 187.5, top: 74, width: 1544.5, height: 880, borderRadius: 4, boxShadow: '0 22px 30px -2px rgba(0,0,0,0.7)'}} />
    <div style={{position: 'absolute', left: 188, top: 75, width: 1544, height: 879, borderRadius: 10, overflow: 'hidden', background: 'rgb(53,51,54)', boxShadow: 'inset 0 1.5px 0 rgba(255,255,255,0.12)'}}>
      <div style={{position: 'absolute', left: 0, top: 38, right: 0, bottom: 0, background: MB.grad}} />
    </div>
    <svg style={{position: 'absolute', left: 180, top: 66, overflow: 'visible'}} width={1} height={1}>
      <circle cx={30} cy={27.3} r={7.4} fill="rgb(203,84,80)" /><circle cx={54} cy={27.3} r={7.4} fill="rgb(201,154,53)" /><circle cx={78.5} cy={27.4} r={7.4} fill="rgb(49,172,68)" />
    </svg>
    <svg style={{position: 'absolute', left: 890, top: 84}} width={18} height={22} viewBox="0 0 18 22"><path d="M2 1h9l6 6v14H2z" fill="rgb(150,150,156)" /></svg>
    <div style={{position: 'absolute', left: 918, top: 80, fontFamily: SF, fontSize: 22, fontWeight: 600, color: 'rgb(178,176,182)'}}>Just_like_this.mp4</div>
  </>
);
const ctlOp = (t: number) => clamp((t - 108) / 9.1);
const BCtrl: React.FC = () => (
  <>
    <div style={{position: 'absolute', left: 725, top: 830.5, width: 471, height: 111, borderRadius: 10, background: 'linear-gradient(to right, rgb(84,85,139), rgb(86,86,136) 45%, rgb(80,80,121))'}} />
    <svg style={{position: 'absolute', left: 715, top: 828, overflow: 'visible'}} width={1} height={1}>
      <rect x={232} y={23} width={11.5} height={38} rx={2.5} fill="rgb(186,188,226)" /><rect x={249} y={23} width={11.5} height={38} rx={2.5} fill="rgb(186,188,226)" />
      <polygon points="171,41.5 187,32 187,51" fill="rgb(170,172,215)" /><polygon points="187,41.5 203,32 203,51" fill="rgb(170,172,215)" />
      <polygon points="303,41.5 287,32 287,51" fill="rgb(170,172,215)" /><polygon points="319,41.5 303,32 303,51" fill="rgb(170,172,215)" />
      <line x1={85} y1={89.4} x2={168} y2={89.4} stroke="rgb(172,174,216)" strokeWidth={3} strokeLinecap="round" />
      <line x1={168} y1={89.4} x2={403} y2={89.4} stroke="rgba(255,255,255,0.13)" strokeWidth={3} strokeLinecap="round" />
      <line x1={168.5} y1={80} x2={168.5} y2={98.5} stroke="rgb(200,202,236)" strokeWidth={2.6} strokeLinecap="round" />
    </svg>
    <div style={{position: 'absolute', left: 735, top: 904, fontFamily: SF, fontSize: 20, fontWeight: 500, color: 'rgb(172,174,216)'}}>00:14</div>
    <div style={{position: 'absolute', left: 1128, top: 904, fontFamily: SF, fontSize: 20, fontWeight: 500, color: 'rgb(140,141,184)'}}>00:20</div>
  </>
);
// gebaute Nebenfenster (statt der Original-Ausschnitte): Fensterrahmen + eigener Verlauf
const MiniWin: React.FC<{w: number; h: number; bg: string}> = ({w, h, bg}) => (
  <div style={{position: 'absolute', left: 0, top: 0, width: w, height: h, borderRadius: 12, overflow: 'hidden', background: bg, boxShadow: '0 18px 40px rgba(0,0,0,0.55), inset 0 0 0 1px rgba(255,255,255,0.14)'}}>
    <div style={{position: 'absolute', left: 0, top: 0, right: 0, height: 34, background: 'rgba(30,30,34,0.55)'}} />
    <svg style={{position: 'absolute', left: 14, top: 11}} width={60} height={14}><circle cx={6} cy={6} r={5.5} fill="#e0605a" /><circle cx={24} cy={6} r={5.5} fill="#e0b24a" /><circle cx={42} cy={6} r={5.5} fill="#5fc25a" /></svg>
  </div>
);
const WALL = [
  'radial-gradient(900px 700px at 1900px 300px, rgba(255,120,60,0.55), transparent)',
  'radial-gradient(1100px 800px at 400px 1300px, rgba(150,60,220,0.6), transparent)',
  'radial-gradient(1200px 900px at 1250px 800px, rgba(40,70,200,0.55), transparent)',
  'linear-gradient(160deg, #0b1230 0%, #1b1850 50%, #0c0f26 100%)',
].join(', ');
const Bm = (t: number) => trk('Bmain', t);
const Bl = (n: string, t: number) => m3(Bm(t), trk('Brel_' + n, t));
const S2At: React.FC<{t: number; noText?: boolean; noMain?: boolean; noCtrl?: boolean}> = ({t, noText = false, noMain = false, noCtrl = false}) => (
  <AbsoluteFill style={{background: '#06081a', overflow: 'hidden'}}>
    <Plate w={2500} h={1470} Hm={m3(t >= 106 ? Bl('wp', t) : Bm(t), T3(-200, -210))}><div style={{position: 'absolute', inset: 0, background: WALL}} /></Plate>
    {t >= 108 && <Plate w={398} h={325} Hm={m3(Bl('or', Math.min(t, 150)), T3(1490, -4))} style={{opacity: ctlOp(t)}}><MiniWin w={398} h={325} bg="linear-gradient(150deg,#ff9a4d,#e8484a 60%,#8a2a6a)" /></Plate>}
    {t >= 108 && <Plate w={766} h={479} Hm={m3(Bl('pu', Math.min(t, 149)), T3(-442, 401))} style={{opacity: ctlOp(t)}}><MiniWin w={766} h={479} bg="linear-gradient(140deg,#6a3df0,#b04de0 55%,#3a1f8a)" /></Plate>}
    {t >= 108 && <Plate w={817} h={679} Hm={m3(Bl('rd', Math.min(t, 148)), T3(1533, 621))} style={{opacity: ctlOp(t)}}><MiniWin w={817} h={679} bg="linear-gradient(200deg,#ff6a3d,#c0263a 55%,#4a0f2a)" /></Plate>}
    {!noMain && <Plate w={1920} h={1080} Hm={Bm(t)}>
      <BMain />
      {!noText && <BText t={t} />}
      {t > 108 && !noCtrl && <div style={{position: 'absolute', left: 0, top: 0, opacity: ctlOp(t)}}><BCtrl /></div>}
    </Plate>}
  </AbsoluteFill>
);
const bDisp = (f: number) => {
  let d = 0;
  for (const [x, y] of [[200, 80], [1720, 80], [200, 950], [1720, 950]]) {
    const a = ap(Bm(f - 0.2), x, y), b = ap(Bm(f + 0.2), x, y);
    d = Math.max(d, Math.hypot(a[0] - b[0], a[1] - b[1]));
  }
  return d;
};

// ================================================================ S03 (f125–212) bd11-A Karte, auf die VO gelegt
// bd11-Lokalzeit L(f): Eindrehen + Tippen (0,95x), Sheet faehrt bei „a" (f160) hoch, Tauchfahrt bis zum Puck bei f212
const L3 = (f: number) => tab(f, [[124, 60.8], [125, 62], [158, 95], [188, 128], [222, 192]]);
const S3At: React.FC<{t: number}> = ({t}) => {
  setVF(t);
  return (
    <AbsoluteFill style={{background: '#0b1240', overflow: 'hidden'}}>
      <BgA f={t} />
      <MapScene f={L3(t)} />
    </AbsoluteFill>
  );
};
// Naht S02→S03: der Player wird mit der bd1-Drehung (Bmain f125→150) weggerissen, die Karte dreht darunter ein
const SEAM3 = [124, 131];
const S23At: React.FC<{t: number}> = ({t}) => {
  const t2 = Math.min(152, 125 + Math.max(0, t - 124) * 3.6);
  const a = 1 - clamp((t - 126) / 5);
  return (
    <AbsoluteFill>
      <S3At t={t} />
      {a > 0.003 && <AbsoluteFill style={{opacity: a}}><S2At t={t2} /></AbsoluteFill>}
    </AbsoluteFill>
  );
};

// ================================================================ S03-Varianten (Nutzer F06: keine Karte; Dreh-Transition = ein Objekt,
// das sich dreht und an der richtigen Position landet). A Fenster dreht sich / B Kontroll-Pille dreht sich / C Woerter klappen
const SA = 118; // Drehung beginnt 8 f vor der Naht (Ease-in in die Naht, Bibliothek: exits 2–13 f)
const SEAMF = 126; // schnellster Moment = Naht
// EINE Kurve: Ease-in (quadratisch) bis zur Naht, dort dieselbe Geschwindigkeit als Expo-out weiter (kein Ueberschwingen)
// Ableitung stetig: 2·A1/8 = (1−A1)/TAU  →  A1 = 8/(8+2·TAU)
const TAU = 7, A1 = 8 / (8 + 2 * TAU);
const flipP = (t: number) => (t <= SA ? 0 : t <= SEAMF ? A1 * Math.pow((t - SA) / (SEAMF - SA), 2) : A1 + (1 - A1) * (1 - Math.exp(-(t - SEAMF) / TAU)));
const W3 = {or: 125.4, maybe: 136.2, something: 148.2, a: 159.6, little: 168.2, more: 178.8, subtle: 184.8};
const rectOf = (H: M3, x: number, y: number, w: number, h: number) => {
  const p = [ap(H, x, y), ap(H, x + w, y), ap(H, x + w, y + h), ap(H, x, y + h)];
  const cx = (p[0][0] + p[2][0] + p[1][0] + p[3][0]) / 4, cy = (p[0][1] + p[2][1] + p[1][1] + p[3][1]) / 4;
  return {cx, cy, w: Math.hypot(p[1][0] - p[0][0], p[1][1] - p[0][1]), h: Math.hypot(p[3][0] - p[0][0], p[3][1] - p[0][1])};
};
// L0107: das Objekt uebernimmt an der Naht die Bewegung des Players (Bmain laeuft mit Tempo 1 weiter) und bremst weich ab
const drift = (t: number) => (t <= SA ? t : SA + 6 * (1 - Math.exp(-(t - SA) / 6)));
const winAt = (t: number) => rectOf(Bm(drift(t)), 188, 75, 1544, 879);   // Player-Fenster auf dem Bildschirm
const ctlAt = (t: number) => rectOf(Bm(drift(t)), 725, 830.5, 471, 111); // Kontroll-Pille
// Hintergrund der Naht: Player-Welt zieht weiter, wird unscharf und blendet ins Tahoe-Wallpaper
const Bg3: React.FC<{t: number; noMain?: boolean; noCtrl?: boolean}> = ({t, noMain = true, noCtrl = false}) => {
  const a = 1 - clamp((t - (SEAMF - 3)) / 7), t2 = Math.min(150, t), bl = 14 * clamp((t - (SEAMF - 4)) / 7);
  return (
    <AbsoluteFill style={{overflow: 'hidden'}}>
      <BgA f={t} />
      {a > 0.003 && <AbsoluteFill style={{opacity: a, filter: bl > 0.3 ? `blur(${bl}px)` : undefined}}><S2At t={t2} noText noMain={noMain} noCtrl={noCtrl} /></AbsoluteFill>}
    </AbsoluteFill>
  );
};
// Player-Inhalt als Flaeche (Vorderseite des drehenden Fensters)
const PlayerFace: React.FC<{w: number; h: number; r: number}> = ({w, h, r}) => (
  <div style={{position: 'absolute', left: -w / 2, top: -h / 2, width: w, height: h, borderRadius: r, overflow: 'hidden', backfaceVisibility: 'hidden', WebkitBackfaceVisibility: 'hidden', boxShadow: '0 30px 60px rgba(0,0,0,0.5)'}}>
    <div style={{position: 'absolute', left: 0, top: 0, width: 1544, height: 879, transformOrigin: '0 0', transform: `scale(${w / 1544}, ${h / 879})`}}>
      <div style={{position: 'absolute', left: -188, top: -75, width: 1920, height: 1080}}><BMain /><BText t={130} /><BCtrl /></div>
    </div>
  </div>
);
const Tx: React.FC<{f: number; w: [string, number][]; size: number; weight: number; color: string; style?: React.CSSProperties}> = ({f, w, size, weight, color, style}) => (
  <div style={{fontFamily: SF, fontSize: size, fontWeight: weight, color, letterSpacing: -size * 0.012, whiteSpace: 'nowrap', ...style}}><Words f={f} w={w} gap="0.26em" /></div>
);

// ---- A: das Player-Fenster dreht sich um 180° und landet als Glas-Karte mit Regler; bei „subtle" faehrt der Regler runter
const CARD = {w: 1360, h: 600}; const KNOB_Y = 318;
// Liquid Glass (Nutzer F11: „durchsichtiger, wirklich wie Liquid Glass"): kaum Fuellung, leichte Unschaerfe + Saettigung des
// Dahinter, helle Lichtkante oben links, schwaecher unten rechts, Glanz-Verlauf; Text weiss
const liquid = (r: number, o: {blur?: number; fill?: number} = {}): React.CSSProperties => ({
  borderRadius: r,
  background: `linear-gradient(135deg, rgba(255,255,255,${0.20 + (o.fill ?? 0)}) 0%, rgba(255,255,255,${0.05 + (o.fill ?? 0)}) 38%, rgba(255,255,255,${0.02 + (o.fill ?? 0)}) 62%, rgba(255,255,255,${0.09 + (o.fill ?? 0)}) 100%)`,
  backdropFilter: `blur(${o.blur ?? 9}px) saturate(1.9) brightness(1.12)`,
  WebkitBackdropFilter: `blur(${o.blur ?? 9}px) saturate(1.9) brightness(1.12)`,
  boxShadow: [
    '0 30px 70px rgba(0,0,40,0.28)',
    'inset 0 0 0 1.5px rgba(255,255,255,0.42)',
    'inset 3px 4px 2px -2px rgba(255,255,255,0.85)',
    'inset -3px -4px 3px -2px rgba(255,255,255,0.38)',
    'inset 0 0 36px rgba(255,255,255,0.10)',
  ].join(', '),
});
// Karte wie im ersten Entwurf (Nutzer F17: Milchglas, dunkle Schrift), nur niedriger (F13: 1360x600)
// F29 (Referenz ugoki.ai): Anticipation → Strecken → ganz leichtes Nachfedern. Regler bei „a little more subtle":
// 6 f vorher holt der Knopf 10 px gegen die Laufrichtung aus und wird 12 % breiter / 12 % flacher, in der Fahrt streckt er
// sich mit der Geschwindigkeit (bis +22 % breit), Feder zeta 0.8 (≈1,5 % Ueberschwinger), Form setzt sich weich.
const KNOB_V = (t: number) => 0.86 - 0.58 * spring(t, W3.a, 6.5, 0.8);
const knobFx = (t: number) => {
  const v = KNOB_V(t);
  const a = eInOut(p01(t, W3.a - 6, W3.a)) * (1 - eInOut(p01(t, W3.a, W3.a + 3)));
  const vel = Math.abs(KNOB_V(t + 0.5) - KNOB_V(t - 0.5)) * 1200;   // px/Frame in Kartenkoordinaten
  const st = clamp(vel / 40);
  return {v, dx: 10 * a, sx: 1 + 0.12 * a + 0.22 * st, sy: 1 - 0.12 * a - 0.08 * st};
};
const CardFace: React.FC<{t: number; w: number; h: number; r: number; cx?: number; cy?: number; noKnob?: boolean}> = ({t, w, h, r, noKnob}) => {
  const kf = knobFx(t), v = kf.v;
  const knob = {x: 80 + v * 1200, y: KNOB_Y};
  return (
    <>
      <div style={{position: 'absolute', inset: 0, ...glass({r, blur: 30, sat: 1.4, tint: 'linear-gradient(180deg, rgba(250,250,254,0.78), rgba(236,238,248,0.66))'})}} />
      <div style={{position: 'absolute', left: 0, top: 0, width: CARD.w, height: CARD.h, transformOrigin: '0 0', transform: `scale(${w / CARD.w}, ${h / CARD.h})`}}>
        <div style={{position: 'absolute', left: 80, top: 50, display: 'flex', alignItems: 'center', gap: 18, fontFamily: SF, fontSize: 34, fontWeight: 600, color: '#6b6b74'}}>
          <svg width={40} height={40} viewBox="0 0 24 24" fill="none" stroke="#6b6b74" strokeWidth={2.2} strokeLinecap="round"><path d="M4 7h10M18 7h2M4 17h4M12 17h8" /><circle cx="16" cy="7" r="2.2" /><circle cx="10" cy="17" r="2.2" /></svg>Motion
        </div>
        <Tx f={t} w={[['or', W3.or + 3], ['maybe', W3.maybe], ['something', W3.something]]} size={104} weight={650} color="#111" style={{position: 'absolute', left: 76, top: 108}} />
        <div style={{position: 'absolute', left: 80, top: knob.y - 20, width: 1200, height: 40, borderRadius: 20, background: 'rgba(120,120,135,0.18)', boxShadow: 'inset 0 1px 3px rgba(0,0,0,0.12)'}} />
        <div style={{position: 'absolute', left: 80, top: knob.y - 20, width: v * 1200, height: 40, borderRadius: 20, background: 'linear-gradient(90deg,#4f8dff,#0a6cff)'}} />
        {!noKnob && <div style={{position: 'absolute', left: knob.x + kf.dx - 80 * kf.sx, top: knob.y - 50 * kf.sy, width: 160 * kf.sx, height: 100 * kf.sy, borderRadius: 50 * kf.sy, ...glass({r: 50, blur: 6, sat: 1.2, tint: 'linear-gradient(180deg, rgba(255,255,255,0.96), rgba(244,245,250,0.9))'}), boxShadow: '0 10px 26px rgba(20,30,80,0.28), inset 0 0 0 1.5px rgba(255,255,255,0.9)'}} />}
        <div style={{position: 'absolute', left: 80, top: knob.y + 60, fontFamily: SF, fontSize: 36, fontWeight: 500, color: '#7a7a84'}}>Intensity</div>
        <div style={{position: 'absolute', right: 80, top: knob.y + 60, fontFamily: SF, fontSize: 36, fontWeight: 600, color: '#3a3a42', fontVariantNumeric: 'tabular-nums'}}>{Math.round(v * 100)}%</div>
        <Tx f={t} w={[['a', W3.a], ['little', W3.little], ['more', W3.more], ['subtle', W3.subtle]]} size={84} weight={300} color="#55555e" style={{position: 'absolute', left: 78, top: 430}} />
      </div>
    </>
  );
};
// A2 (Nutzer F09 „so dreht wie vorher"): Drehung in der Bildebene im Uhrzeigersinn wie der bd1-Player-Whip (Ease-in in die Naht),
// an der Naht wird das Fenster zur Karte, dreht mit gleicher Rate weiter und landet nach 360° gerade (Expo-out, TAU 8 → 30°/f an der Naht)
let SPIN = false;
const TAU_S = 8, A1S = 8 / (8 + 2 * TAU_S);
const spinP = (t: number) => (t <= SA ? 0 : t <= SEAMF ? A1S * Math.pow((t - SA) / (SEAMF - SA), 2) : A1S + (1 - A1S) * (1 - Math.exp(-(t - SEAMF) / TAU_S)));
let SLOW = false;
const PUSH0 = 190, PUSH1 = 208; // Kamera-Fahrt auf den Reglerknopf (endet dort, wo S04 den Knopf uebernimmt)
// F32: Fahrt stoppte bei PUSH1 auf Geschwindigkeit 0 und die Karte stand danach eingefroren. Jetzt: weicher Anlauf, bei
// PUSH1 noch 60 % Restgeschwindigkeit, danach kriecht die Kamera exponentiell weiter (tau 10 f), waehrend die Karte ausblendet.
const pushK = (t: number) => {
  if (t <= PUSH1) { const p = p01(t, PUSH0, PUSH1); return (3 * p * p - 2 * p * p * p) + 0.6 * (p * p * p - p * p); }
  return 1 + (0.6 / (PUSH1 - PUSH0)) * 10 * (1 - Math.exp(-(t - PUSH1) / 10));
};
const TAU_F = 11, A1F = 8 / (8 + 2 * TAU_F);
const flipSlow = (t: number) => (t <= SA ? 0 : t <= SEAMF ? A1F * Math.pow((t - SA) / (SEAMF - SA), 2) : A1F + (1 - A1F) * (1 - Math.exp(-(t - SEAMF) / TAU_F)));
// F45: die Drehung laeuft nach der Naht langsam weiter (gleiche Richtung, abklingend tau 34 f) und setzt sich erst mit der
// Fahrt auf den Regler wieder gerade (Knopf-Uebergabe braucht die flache Karte).
const DRIFT_Y = 16, DRIFT_X = 4;
const flipDrift = (t: number) => (t <= SEAMF ? 0 : (1 - Math.exp(-(t - SEAMF) / 34)) * (1 - eInOut(p01(t, 176, 204))));
const VA: React.FC<{t: number; noKnob?: boolean}> = ({t, noKnob}) => {
  const k = SPIN ? spinP(t) : SLOW ? flipSlow(t) : flipP(t), kc = clamp(k), WIN0 = winAt(t);
  const dr = SPIN || SLOW ? 0 : flipDrift(t);
  const th = SPIN ? 0 : 180 * k + DRIFT_Y * dr, z = SPIN ? 0 : (SLOW ? -160 : -520) * Math.sin(Math.PI * kc), rz = SPIN ? 360 * k : 0;
  const sw = SPIN ? p01(t, SEAMF - 2, SEAMF + 2) : 0;
  const cx = lerp(WIN0.cx, 960, kc), cy = lerp(WIN0.cy, 540, kc) - (SPIN ? 0 : 60 * Math.sin(Math.PI * kc));
  const w = lerp(WIN0.w, CARD.w, kc), h = lerp(WIN0.h, CARD.h, kc), r = lerp(10, 54, kc);
  const kf = knobFx(t), v = kf.v;
  const knob = {x: 80 + v * 1200, y: KNOB_Y};
  // Kamera: kriecht, am Ende Fahrt auf den Reglerknopf (Kamera ohne Federn)
  const push = pushK(t), cs = 1 + 0.03 * p01(t, 140, 192) + 1.6 * push;
  const kxS = 960 + (knob.x - CARD.w / 2), kyS = 540 + (knob.y - CARD.h / 2);
  const ox = lerp(960, kxS, push), oy = lerp(540, kyS, push);
  return (
    <AbsoluteFill style={{overflow: 'hidden'}}>
      <AbsoluteFill style={{transformOrigin: `${ox}px ${oy}px`, transform: `scale(${cs})`}}>
        <Bg3 t={t} />
        <div style={{position: 'absolute', inset: 0, perspective: 2600, perspectiveOrigin: '960px 540px'}}>
          <div style={{position: 'absolute', left: cx, top: cy, transformStyle: 'preserve-3d', transform: `translateZ(${z}px) rotateX(${DRIFT_X * dr}deg) rotateY(${th}deg) rotateZ(${rz}deg)`}}>
            {sw < 1 && ((th % 360) < 90 || (th % 360) > 270) && <div style={{opacity: 1 - sw}}><PlayerFace w={w} h={h} r={r} /></div>}
            {(SPIN || th >= 90) && <div style={{position: 'absolute', left: -w / 2, top: -h / 2, width: w, height: h, transform: SPIN ? undefined : 'rotateY(180deg)', opacity: SPIN ? sw : 1, backfaceVisibility: 'hidden', WebkitBackfaceVisibility: 'hidden'}}>
              <CardFace t={t} w={w} h={h} r={r} cx={cx} cy={cy} noKnob={noKnob || t >= PUSH0} />
            </div>}
          </div>
        </div>
      </AbsoluteFill>
      {/* F19: waehrend der Kamerafahrt den Knopf in Bildschirmgroesse zeichnen (statt 2,6x hochskaliert → Treppenkanten) */}
      {!noKnob && t >= PUSH0 && (() => {
        const X = ox + (cx - CARD.w / 2 + knob.x + kf.dx - ox) * cs, Y = oy + (cy - CARD.h / 2 + knob.y - oy) * cs, kw = 160 * cs * kf.sx, kh = 100 * cs * kf.sy;
        return <div style={{position: 'absolute', left: X - kw / 2, top: Y - kh / 2, width: kw, height: kh, borderRadius: kh / 2, ...glass({r: kh / 2, blur: 6 * cs, sat: 1.2, tint: 'linear-gradient(180deg, rgba(255,255,255,0.96), rgba(244,245,250,0.9))'}), boxShadow: `0 ${10 * cs}px ${26 * cs}px rgba(20,30,80,0.28), inset 0 0 0 ${1.5 * cs}px rgba(255,255,255,0.9)`}} />;
      })()}
    </AbsoluteFill>
  );
};

// ---- B: die Kontroll-Pille loest sich, dreht sich einmal um die x-Achse und landet oben als Island; Island waechst, wird subtil kleiner
const VB: React.FC<{t: number}> = ({t}) => {
  const k = flipP(t), kc = clamp(k), CTL0 = ctlAt(t);
  const ISL = {cx: 960, cy: 300};
  const cx = lerp(CTL0.cx, ISL.cx, kc), cy = lerp(CTL0.cy, ISL.cy, kc) - 140 * Math.sin(Math.PI * kc);
  const rx = 360 * k;
  const e = spring(t, W3.maybe - 4, 9, 0.66), c = spring(t, W3.a - 1.5, 8, 0.72);
  let w = lerp(CTL0.w, 600, kc), h = lerp(CTL0.h, 128, kc);
  w = lerp(w, 1560, e); h = lerp(h, 300, e); w = lerp(w, 1240, c); h = lerp(h, 210, c);
  const toGlass = eInOut(p01(t, 194, 212));
  const cy2 = lerp(cy, 540, toGlass), sc = 1 + 0.25 * toGlass;
  const purple = 1 - p01(t, SEAMF - 2, SEAMF + 6);
  const bgc = `rgba(${Math.round(lerp(0, 84, purple))},${Math.round(lerp(0, 85, purple))},${Math.round(lerp(0, 139, purple))},${1 - 0.85 * toGlass})`;
  const l1 = 1 - p01(t, W3.a - 1, W3.a + 5), l1y = -40 * eInOut(p01(t, W3.a - 1, W3.a + 6));
  const fall = eIn(p01(t, SA + 2, SEAMF + 4));
  return (
    <AbsoluteFill style={{overflow: 'hidden'}}>
      <Bg3 t={t} noMain />
      {/* Player-Fenster ohne Pille faellt nach unten weg */}
      {fall < 1 && <AbsoluteFill style={{transform: `translateY(${fall * 1250}px) rotate(${fall * 4}deg)`, opacity: 1 - fall * 0.6, filter: `blur(${fall * 10}px)`}}>
        <Plate w={1920} h={1080} Hm={Bm(drift(t))}><BMain /><BText t={130} /></Plate>
      </AbsoluteFill>}
      <div style={{position: 'absolute', inset: 0, perspective: 2200, perspectiveOrigin: `${cx}px ${cy2}px`}}>
        <div style={{position: 'absolute', left: cx, top: cy2, transform: `rotateX(${rx}deg) scale(${sc})`}}>
          <div style={{position: 'absolute', left: -w / 2, top: -h / 2, width: w, height: h, borderRadius: h / 2, background: bgc, overflow: 'hidden',
            boxShadow: `0 24px 60px rgba(0,0,20,0.35), inset 0 0 0 1.5px rgba(255,255,255,${0.12 + 0.6 * toGlass})`, backdropFilter: toGlass > 0 ? `blur(${24 * toGlass}px) saturate(1.4)` : undefined}}>
            {purple > 0.01 && <div style={{position: 'absolute', left: w / 2 - 471 / 2, top: h / 2 - 55, width: 471, height: 111, opacity: purple}}>
              <div style={{position: 'absolute', left: -725 + 10, top: -830.5 + 2.5}}><BCtrl /></div>
            </div>}
            <div style={{position: 'absolute', left: 54, top: 0, height: h, display: 'flex', alignItems: 'center', opacity: clamp(e * 1.5) * (1 - toGlass)}}>
              <svg width={92} height={92} viewBox="0 0 24 24" fill="none" stroke="#ff9f0a" strokeWidth={2.2} strokeLinecap="round"><path d="M3 10v4M6 7v10M9 9v6M12 5v14M15 8v8M18 10v4M21 11v2" /></svg>
            </div>
            <div style={{position: 'absolute', left: 190, top: h / 2 - 60 + l1y, opacity: l1 * (1 - toGlass)}}>
              <Tx f={t} w={[['or', W3.maybe - 1], ['maybe', W3.maybe], ['something', W3.something]]} size={96} weight={650} color="#fff" />
            </div>
            <div style={{position: 'absolute', left: 190, top: h / 2 - 42, opacity: (1 - l1) * (1 - toGlass)}}>
              <Tx f={t} w={[['a', W3.a + 1], ['little', W3.little], ['more', W3.more], ['subtle', W3.subtle]]} size={72} weight={400} color="rgba(255,255,255,0.78)" />
            </div>
          </div>
        </div>
      </div>
    </AbsoluteFill>
  );
};

// ---- C: das Fenster wird zur Glas-Notiz, die Woerter klappen um ihre Grundlinie und landen auf derselben Zeile
const WordFlip: React.FC<{t: number; text: string; on: number; out?: number; size: number; weight: number; color: string}> = ({t, text, on, out, size, weight, color}) => {
  // raus: −90·u² ueber 5 f (Endtempo 36°/f) · rein: 90·e^(−(t−on)/2.5) (Starttempo 36°/f) → gleiche Drehrate an der Uebergabe
  const ko = out !== undefined ? Math.pow(p01(t, out - 5, out), 2) : 0;
  if (out !== undefined) {
    if (ko >= 1) return <span style={{display: 'inline-block', opacity: 0, fontSize: size, fontWeight: weight}}>{text}</span>;
    return <span style={{display: 'inline-block', fontSize: size, fontWeight: weight, color, opacity: 1 - ko * 0.6, transformOrigin: `50% ${size * 0.8}px`, transform: `perspective(1400px) rotateX(${-90 * ko}deg)`}}>{text}</span>;
  }
  if (t < on) return <span style={{display: 'inline-block', opacity: 0, fontSize: size, fontWeight: weight}}>{text}</span>;
  const th = 90 * Math.exp(-(t - on) / 2.5);
  return <span style={{display: 'inline-block', fontSize: size, fontWeight: weight, color, opacity: 0.4 + 0.6 * (1 - th / 90), transformOrigin: `50% ${size * 0.8}px`, transform: `perspective(1400px) rotateX(${th}deg)`}}>{text}</span>;
};
const VC: React.FC<{t: number}> = ({t}) => {
  const m = eInOut(p01(t, SEAMF - 2, SEAMF + 10));
  const push = 1 + 0.05 * p01(t, 124, 214);
  const dark = `rgba(0,0,0,${0.0})`;
  const tc = `rgb(${Math.round(lerp(253, 17, m))},${Math.round(lerp(252, 17, m))},${Math.round(lerp(251, 19, m))})`;
  const old: [string, number][] = [['just', W3.or + 1], ['like', W3.or + 3], ['this', W3.or + 5]];
  const neu: [string, number][] = [['or', W3.or + 1], ['maybe', W3.maybe], ['something', W3.something]];
  return (
    <AbsoluteFill style={{overflow: 'hidden'}}>
      <Bg3 t={t} noMain />
      <AbsoluteFill style={{transformOrigin: '960px 540px', transform: `scale(${push})`}}>
        <Plate w={1920} h={1080} Hm={Bm(drift(t))}>
          <div style={{opacity: 1 - m}}><BMain /></div>
          <div style={{position: 'absolute', left: 188, top: 75, width: 1544, height: 879, opacity: m, ...glass({r: 34, blur: 30, sat: 1.4, tint: 'linear-gradient(180deg, rgba(250,250,254,0.82), rgba(238,240,250,0.7))'})}}>
            <svg style={{position: 'absolute', left: 22, top: 20}} width={80} height={20}><circle cx={9} cy={9} r={8} fill="#ff5f57" /><circle cx={37} cy={9} r={8} fill="#febc2e" /><circle cx={65} cy={9} r={8} fill="#28c840" /></svg>
            <div style={{position: 'absolute', left: 0, right: 0, top: 14, textAlign: 'center', fontFamily: SF, fontSize: 24, fontWeight: 600, color: '#8a8a92'}}>Notes</div>
          </div>
          <div style={{position: 'absolute', left: 188, width: 1544, top: FA.jlt.base - 118, display: 'flex', justifyContent: 'center', gap: 34, fontFamily: SF, color: tc, lineHeight: '150px', letterSpacing: -2}}>
            {t < W3.or + 6 && <div style={{position: 'absolute', display: 'flex', gap: 34}}>{old.map(([w, o], i) => <WordFlip key={i} t={t} text={w} on={-99} out={o} size={134} weight={600} color={tc} />)}</div>}
            {neu.map(([w, o], i) => <WordFlip key={i} t={t} text={w} on={o} size={134} weight={600} color={tc} />)}
          </div>
          <div style={{position: 'absolute', left: 188, width: 1544, top: FA.jlt.base + 70, display: 'flex', justifyContent: 'center', gap: 22, fontFamily: SF, letterSpacing: -1}}>
            {([['a', W3.a], ['little', W3.little], ['more', W3.more], ['subtle', W3.subtle]] as [string, number][]).map(([w, o], i) => <WordFlip key={i} t={t} text={w} on={o} size={84} weight={300} color="#6b6b74" />)}
          </div>
          <div style={{opacity: 1 - m}}><BCtrl /></div>
        </Plate>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};
const eInOut = (u: number) => (u < 0.5 ? 4 * u * u * u : 1 - Math.pow(-2 * u + 2, 3) / 2);
const eIn = (u: number) => u * u * u;

// ---- A3 „wie in der Kartenfassung": Player wird mit dem bd1-Whip weggerissen (Bmain f124→150 ×3,6), die Glas-Karte dreht sich
// mit der gemessenen bd11-Eindrehkurve (rotateY −78° → 0, POSE ry) in die Bildmitte
const RY: [number, number][] = [[61, -78], [62, -70], [63, -62.8], [64, -56.1], [65, -50.8], [66, -46.4], [67, -42.7], [68, -39.4], [69, -36.4], [70, -33.7], [72, -29.2], [74, -25.4], [76, -22.3], [78, -19.6], [80, -17.5], [82, -15.6], [84, -13.4], [86, -11.5], [88, -9.3], [90, -5.5], [92, -2.6], [94, -2.1], [97, -1.7], [101, -0.8], [106, -0.4], [112, 0]];
const VA3: React.FC<{t: number}> = ({t}) => {
  if (t < 124) return <S2At t={t} />;
  const t2 = Math.min(152, 125 + Math.max(0, t - 124) * 3.6), a = 1 - clamp((t - 126) / 5);
  const L = t - 63, ry = tab(L, RY), op = p01(L, 61, 63);
  const push = eInOut(p01(t, 192, 214)), cs = 1 + 0.03 * p01(t, 140, 192) + 1.6 * push;
  return (
    <AbsoluteFill style={{overflow: 'hidden'}}>
      <AbsoluteFill style={{transformOrigin: `${lerp(960, 960 + (80 + 0.28 * 1200) - CARD.w / 2, push)}px ${lerp(540, 540 + KNOB_Y - CARD.h / 2, push)}px`, transform: `scale(${cs})`}}>
        <BgA f={t} />
        <div style={{position: 'absolute', inset: 0, perspective: 2944, perspectiveOrigin: '960px 540px'}}>
          <div style={{position: 'absolute', left: 960, top: 540, transform: `rotateY(${ry}deg)`, opacity: op}}>
            <div style={{position: 'absolute', left: -CARD.w / 2, top: -CARD.h / 2, width: CARD.w, height: CARD.h}}><CardFace t={t} w={CARD.w} h={CARD.h} r={54} /></div>
          </div>
        </div>
      </AbsoluteFill>
      {a > 0.003 && <AbsoluteFill style={{opacity: a}}><S2At t={t2} /></AbsoluteFill>}
    </AbsoluteFill>
  );
};
// ---- A5 „Whip in derselben Drehrichtung": Player dreht im Uhrzeigersinn weg (bd1-Whip ×3,6, ~16°/f an der Naht f131), die Karte kommt
// aus −40° und kleiner herein, dreht mit gleicher Rate im Uhrzeigersinn weiter und waechst weiter (wie der Zoom-in) → landet gerade
const VA5: React.FC<{t: number}> = ({t}) => {
  if (t < 124) return <S2At t={t} />;
  const t2 = Math.min(152, 125 + Math.max(0, t - 124) * 3.6), a = 1 - clamp((t - 129) / 3);
  const u = Math.max(0, t - 129.5), rz = -40 * Math.exp(-u / 2.5), sc = 1 - 0.25 * Math.exp(-u / 3), op = p01(t, 128.5, 131);
  const push = eInOut(p01(t, 192, 214)), cs = 1 + 0.03 * p01(t, 140, 192) + 1.6 * push;
  return (
    <AbsoluteFill style={{overflow: 'hidden'}}>
      <AbsoluteFill style={{transformOrigin: `${lerp(960, 960 + (80 + 0.28 * 1200) - CARD.w / 2, push)}px ${lerp(540, 540 + KNOB_Y - CARD.h / 2, push)}px`, transform: `scale(${cs})`}}>
        <BgA f={t} />
        <div style={{position: 'absolute', left: 960, top: 540, transform: `rotate(${rz}deg) scale(${sc})`, opacity: op}}>
          <div style={{position: 'absolute', left: -CARD.w / 2, top: -CARD.h / 2, width: CARD.w, height: CARD.h}}><CardFace t={t} w={CARD.w} h={CARD.h} r={54} /></div>
        </div>
      </AbsoluteFill>
      {a > 0.003 && <AbsoluteFill style={{opacity: a}}><S2At t={t2} /></AbsoluteFill>}
    </AbsoluteFill>
  );
};
const V3: Record<string, React.FC<{t: number}>> = {A: VA, A2: VA, A4: VA, A3: VA3, A5: VA5, B: VB, C: VC};

// ================================================================ Komposition

// ================================================================ S04 „I'm going to show you how to get" (f208–252)
// Der Reglerknopf ist das Traegerobjekt: er waechst (Feder, Objekt) zur Glas-Pill „I'm going to", die Pill schrumpft zur
// Linse einer Tab-Bar, die Bar waechst aus der Linse, die Linse gleitet pro Wort: show you → how → to get.
// Kamera: zieht sich vom Knopf-Zoom (2,63x) ohne Federn langsam zurueck; Karte loest sich in Unschaerfe auf.
// F21: VO mit drei Pausen à 0,3 s (vor show / how / to get) → vo_pad_v2.wav, words_v2.json
// F23: neue VO ab I'm (vo_pad_v3.wav: alter Kopf + neuer Take, Pausen auf 0,22 s), Einsaetze am Pegel gemessen -2 f
// Take 'Voiceover Showcase 3' (vo_v7.wav, Satzende-Pausen 0,3 s): I'm going to show | you how to get, Einsaetze -2 f
const W4 = {im: 211.5, going: 216.2, to: 220.4, show: 230.0, you: 239.7, how: 249.2, to2: 253.4, get: 255.8, d3: 266.9};
const S4A = PUSH1;
const TABX = [540, 960, 1380], BAR = {cx: 960, cy: 540, w: 1300, h: 200}, LENS = {w: 380, h: 236};
const ACC = '#0a6cff';
const knobScreen = (t: number) => {
  const v = KNOB_V(t), cs = 2.63;
  return {cx: 960 + (80 + v * 1200) - CARD.w / 2, cy: 540 + KNOB_Y - CARD.h / 2, w: 160 * cs, h: 100 * cs};
};
const TabIco: React.FC<{i: number; c: string}> = ({i, c}) => (
  <svg width={70} height={70} viewBox="0 0 24 24" fill="none" stroke={c} strokeWidth={1.9} strokeLinecap="round" strokeLinejoin="round">
    {i === 0 && <><circle cx="12" cy="12" r="9" /><path d="M10 8.5l5.5 3.5-5.5 3.5z" fill={c} /></>}
    {i === 1 && <><path d="M9 18h6M10 21h4" /><path d="M12 3a6 6 0 0 0-3.6 10.8c.6.5 1 1.2 1.1 2V16h5v-.2c.1-.8.5-1.5 1.1-2A6 6 0 0 0 12 3z" /></>}
    {i === 2 && <><path d="M12 4v11M7.5 10.5L12 15l4.5-4.5" /><path d="M5 19h14" /></>}
  </svg>
);
const TABL = ['show you', 'how', 'to get'];
let V4 = 'A';
let V5 = 'A';   // S05: A = Kalender, B = echte 3D-Kamerafahrt (Swipe nach „how to get")
const TabRow: React.FC<{t: number; c?: string; lit?: boolean}> = ({t, c = '#4a4a52', lit}) => (
  <>
    {TABX.map((x, i) => {
      const op = lit ? 1 : p01(t, W4.show - 4 + i * 3, W4.show + 4 + i * 3);
      return (
        <div key={i} style={{position: 'absolute', left: x - 170, top: BAR.cy - 74, width: 340, height: 148, display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center', gap: 6, opacity: op}}>
          <TabIco i={i} c={c} />
          <div style={{fontFamily: SF, fontSize: 38, fontWeight: lit ? 650 : 560, color: c, letterSpacing: -0.3}}>{TABL[i]}</div>
        </div>
      );
    })}
  </>
);
// F20: ruhiger (Linse gleitet mit Ease-in-out 14 f, Wege ueberlappen → Geschwindigkeit stetig), Linse dehnt sich mit der
// Geschwindigkeit wie in iOS 26 und hebt beim Gleiten leicht ab. Varianten: A klares Liquid Glass (Linse vergroessert das
// Dahinter), B Milchglas, C dunkles Liquid Glass mit weisser Schrift.
const sstep = (u: number) => u * u * u * (u * (6 * u - 15) + 10);
const M1 = [W4.how - 10, W4.how + 4], M2 = [W4.to2 - 10, W4.to2 + 4];
// F23: eine durchgehende, glatte Fahrt (PCHIP) statt Sprung-Stopp-Sprung: Linse gleitet langsam weiter und kommt
// genau auf dem Wort an (show you -> how -> to get), nur am Anfang und Ende in Ruhe
// „how to get" kommt in einem Zug → EINE Gleitfahrt show you → to get, „how" wird in der Mitte ueberfahren
// F28: Landung federt nach (ueberschiesst 28 px = 3 % des Wegs, schwingt -6 px zurueck, setzt sich)
// F31: wieder unsere Bewegung (eine Fahrt mit Ausholen + Strecken), dazu aus ref-seamless: Vorderkante fuehrt, Hinterkante
// zieht 1,2 f spaeter nach (Breite waechst aus der Bewegung selbst). Am Ende federt sie leicht (zeta 0.76 ≈ 2,5 % ueber,
// ein weicher Rueckweg) — beim Rueckfedern laeuft die Hinterkante noch nach, die Linse staucht sich kurz.
const LENS_T0 = W4.show + 7;
const lensAnt = (t: number) => eInOut(p01(t, W4.show + 1, W4.show + 7)) * (1 - eInOut(p01(t, W4.show + 7, W4.show + 10)));
const lensC = (t: number) => TABX[0] - 12 * lensAnt(t) + (TABX[2] - TABX[0]) * spring(t, LENS_T0, 8, 0.76);
const lensEdges = (t: number) => {
  const ant = lensAnt(t), w = LENS.w * (1 + 0.12 * ant);
  const lead = lensC(t), trail = lensC(t - 1.2);
  return {l: Math.min(lead, trail) - w / 2, r: Math.max(lead, trail) + w / 2, ant};
};
const lensX = (t: number) => { const e = lensEdges(t); return (e.l + e.r) / 2; };
const S4Cam: React.FC<{t: number}> = ({t}) => {
  const K = knobScreen(S4A), pull = eInOut(p01(t, S4A, 290));
  const camS = lerp(2.63, 1.18, pull), ox = lerp(K.cx, 960, pull), oy = lerp(K.cy, 540, pull);
  const cardOp = 1 - p01(t, S4A + 1, S4A + 10), cardBlur = 26 * p01(t, S4A, S4A + 10);
  return (
    <AbsoluteFill style={{transformOrigin: `${ox}px ${oy}px`, transform: `scale(${camS / 2.63})`}}>
      <AbsoluteFill style={{transformOrigin: `${K.cx}px ${K.cy}px`, transform: 'scale(2.63)'}}><BgA f={t} /></AbsoluteFill>
      {cardOp > 0.003 && <AbsoluteFill style={{opacity: cardOp, filter: cardBlur > 0.3 ? `blur(${cardBlur}px)` : undefined}}><VA t={t} noKnob /></AbsoluteFill>}
    </AbsoluteFill>
  );
};
const S4At: React.FC<{t: number; noLens?: boolean}> = ({t, noLens}) => {
  const K = knobScreen(S4A);
  const clear = V4 !== 'B', dark = V4 === 'C';
  const kp = spring(t, S4A, 11, 0.78);
  const P = {cx: lerp(K.cx, 960, kp), cy: lerp(K.cy, 540, kp), w: lerp(K.w, 940, kp), h: lerp(K.h, 190, kp)};
  const kl = eInOut(p01(t, W4.show - 9, W4.show + 3));                         // Pill → Linse ueber 14 f
  const E = lensEdges(t), lx = (E.l + E.r) / 2;
  const LW = E.r - E.l, st = clamp((LW - LENS.w) / (0.3 * LENS.w)), LH = LENS.h * (1 - 0.06 * st - 0.12 * E.ant);
  const L = {cx: lerp(P.cx, lx, kl), cy: lerp(P.cy, 540, kl), w: lerp(P.w, LW, kl), h: lerp(P.h, LH, kl)};
  const lr = Math.min(L.w, L.h) / 2;
  const kb = eInOut(p01(t, W4.show - 1, W4.show + 16));                         // Bar waechst aus der Linse ueber 18 f
  const B = {cx: lerp(TABX[0], BAR.cx, kb), w: lerp(LENS.w, BAR.w, kb), h: lerp(LENS.h - 20, BAR.h, kb)};
  const barOp = p01(t, W4.show - 2, W4.show + 2);
  const txtOp = 1 - p01(t, W4.show - 8, W4.show - 2);
  const ink = dark ? 'rgba(255,255,255,0.86)' : '#2a2a30';
  const barTint = dark ? 'linear-gradient(180deg, rgba(20,22,40,0.42), rgba(10,12,30,0.5))'
    : clear ? 'linear-gradient(180deg, rgba(255,255,255,0.40), rgba(255,255,255,0.24))'
    : 'linear-gradient(180deg, rgba(250,250,254,0.8), rgba(236,238,248,0.7))';
  const rim = dark ? 'inset 0 0 0 1.5px rgba(255,255,255,0.22), inset 0 2px 1px rgba(255,255,255,0.35)'
    : 'inset 0 0 0 1.5px rgba(255,255,255,0.6), inset 0 2px 1px rgba(255,255,255,0.9), inset 0 -2px 2px rgba(255,255,255,0.35)';
  const lensFill = clear ? lerp(0.96, dark ? 0.1 : 0.16, kl) : lerp(0.96, 0.9, kl);
  const inner = clear ? p01(t, W4.show - 1, W4.show + 5) : 0;   // Linse zeigt das Dahinter vergroessert (Hintergrund + Bar + Tabs)
  return (
    <AbsoluteFill style={{overflow: 'hidden'}}>
      <S4Cam t={t} />
      {barOp > 0.003 && (
        <div style={{position: 'absolute', left: B.cx - B.w / 2, top: BAR.cy - B.h / 2, width: B.w, height: B.h, opacity: barOp, ...glass({r: B.h / 2, blur: clear ? 18 : 30, sat: clear ? 1.8 : 1.4, tint: barTint}), boxShadow: `0 24px 60px rgba(10,20,70,0.25), ${rim}`}} />
      )}
      {barOp > 0.003 && <AbsoluteFill style={{opacity: barOp}}><TabRow t={t} c={ink} /></AbsoluteFill>}
      {!noLens && <div style={{position: 'absolute', left: L.cx - L.w / 2, top: L.cy - L.h / 2, width: L.w, height: L.h, borderRadius: lr, overflow: 'hidden',
        ...glass({r: lr, blur: 8, sat: 1.2, tint: `linear-gradient(180deg, rgba(255,255,255,${lensFill}), rgba(244,245,250,${lensFill * 0.92}))`}),
        boxShadow: `0 ${16 + 10 * st}px ${40 + 20 * st}px rgba(20,30,80,${0.22 + 0.1 * st}), inset 0 0 0 1.5px rgba(255,255,255,0.95), inset 3px 4px 3px -2px rgba(255,255,255,0.9), inset -3px -4px 4px -2px rgba(255,255,255,0.5)`}}>
        {inner > 0.003 && (
          <div style={{position: 'absolute', left: -(L.cx - L.w / 2), top: -(L.cy - L.h / 2), width: 1920, height: 1080, opacity: inner, transformOrigin: `${L.cx}px ${L.cy}px`, transform: 'scale(1.12)'}}>
            <S4Cam t={t} />
            <div style={{position: 'absolute', left: B.cx - B.w / 2, top: BAR.cy - B.h / 2, width: B.w, height: B.h, borderRadius: B.h / 2, background: barTint}} />
          </div>
        )}
        {txtOp > 0.003 && (
          <div style={{position: 'absolute', inset: 0, display: 'flex', alignItems: 'center', justifyContent: 'center', opacity: txtOp, filter: txtOp < 0.97 ? `blur(${(1 - txtOp) * 8}px)` : undefined}}>
            <div style={{transform: `scale(${clamp(P.h / 190)})`}}>
              <Tx f={t} w={[["I'm", W4.im + 1], ['going', W4.going], ['to', W4.to]]} size={92} weight={650} color="#111" />
            </div>
          </div>
        )}
        {kl > 0.003 && (
          <div style={{position: 'absolute', left: -(L.cx - L.w / 2), top: -(L.cy - L.h / 2), width: 1920, height: 1080, opacity: p01(t, W4.show - 1, W4.show + 5), transformOrigin: `${L.cx}px ${L.cy}px`, transform: 'scale(1.12)'}}>
            <TabRow t={t} c={clear ? '#fff' : ACC} lit />
          </div>
        )}
        <div style={{position: 'absolute', inset: 0, borderRadius: lr, background: 'linear-gradient(160deg, rgba(255,255,255,0.35) 0%, rgba(255,255,255,0) 35%, rgba(255,255,255,0) 70%, rgba(255,255,255,0.18) 100%)', opacity: clear ? kl : 0}} />
      </div>}
    </AbsoluteFill>
  );
};

// ================================================================ S05 „3D camera moves" (Storyboard: bd1-F Kalender)
// Carrier: die Linse auf „to get" wird rund und weiss, oeffnet sich als Iris zur Kalenderseite; in ihrer Mitte waechst
// der rote Heute-Punkt zu „3D", die Wochentage spreizen sich versetzt hinter ihm hervor, darunter tippt eine Glas-Pill
// „camera moves". Kamera: faehrt vom Linsenort zur Mitte, Rollen -6° → 0, Zoom-out langsam, danach Kriechen.
const W5 = {d3: 268.9, camera: 284.5, moves: 293.5, smooth: 308.5};
const S5A = W4.get + 6;              // Linse hat gelandet und ausgefedert
const IRIS = [S5A + 3, S5A + 15];    // Kreis oeffnet sich zur Seite
const DAYS: [string, number][] = [['31', -3], ['1', -2], ['2', -1], ['4', 1], ['5', 2], ['6', 3]];
const S5Cam = (t: number) => {
  const u = eInOut(p01(t, S5A + 2, S5A + 22));
  const creep = 0.0025 * Math.max(0, t - (S5A + 22));
  return {x: lerp(TABX[2], 960, u), y: lerp(540, 470, u), rot: lerp(-6, 0, eOutCubic(p01(t, S5A + 2, S5A + 26))), z: lerp(1.85, 1.38, eOutCubic(p01(t, S5A + 2, S5A + 34))) + creep};
};
const S5At: React.FC<{t: number; pageOnly?: boolean}> = ({t, pageOnly}) => {
  const E = lensEdges(t);
  // Linse → Kreis (4 f) → Iris
  const toC = eOutCubic(p01(t, S5A, S5A + 5));
  const w0 = E.r - E.l, cx0 = (E.l + E.r) / 2;
  const d = lerp(w0, LENS.h, toC);
  const ir = eInOut(p01(t, IRIS[0], IRIS[1]));
  const C = S5Cam(t);
  const R0 = LENS.h / 2, R = lerp(R0, 1500, ir);
  const white = p01(t, S5A + 1, S5A + 6);                     // Glas wird milchig-weiss
  const dotR = 84 * spring(t, W5.d3 - 4, 13, 0.62) + 14 * (1 - p01(t, W5.d3 - 4, W5.d3)) * p01(t, S5A + 2, S5A + 5);
  const txt3 = p01(t, W5.d3 - 1, W5.d3 + 3);
  const digOp = (i: number) => p01(t, W5.d3 + 2 + 2 * Math.abs(i), W5.d3 + 7 + 2 * Math.abs(i));
  const digX = (i: number) => 200 * i * eOutExpo(p01(t, W5.d3 + 1 + 2 * Math.abs(i), W5.d3 + 13 + 2 * Math.abs(i)));
  // Pill „camera moves": waechst bei „camera", Buchstaben steigen einzeln ein
  const word = 'camera moves';
  const typeT = (i: number) => (i < 6 ? W5.camera + i * 1.4 : W5.moves + (i - 7) * 1.4);
  const pw = spring(t, W5.camera - 3, 12, 0.8);
  const typed = word.split('').reduce((a, _, i) => a + eOutCubic(p01(t, typeT(i) - 1, typeT(i) + 3)), 0);   // Pill waechst weich mit dem Text
  const pillW = pw <= 0 ? 0 : Math.max(0, pw) * (130 + 33 * typed);
  const world = (children: React.ReactNode) => (
    <div style={{position: 'absolute', left: 0, top: 0, width: 1920, height: 1080, transformOrigin: '0 0',
      transform: `translate(${C.x}px, ${C.y}px) rotate(${C.rot}deg) scale(${C.z})`}}>{children}</div>
  );
  const page = (
    <AbsoluteFill style={{WebkitMaskImage: `radial-gradient(circle at ${lerp(cx0, C.x, toC)}px ${lerp(540, C.y, toC)}px, #000 ${R - 1}px, transparent ${R + 1}px)`,
      maskImage: `radial-gradient(circle at ${lerp(cx0, C.x, toC)}px ${lerp(540, C.y, toC)}px, #000 ${R - 1}px, transparent ${R + 1}px)`, opacity: ir > 0 ? 1 : 0}}>
      <AbsoluteFill style={{background: '#fbfbfd'}} />
      {world(<>
        <div style={{position: 'absolute', left: -2400, top: -190, width: 4800, height: 3, background: 'rgba(0,0,0,0.08)'}} />
        <div style={{position: 'absolute', left: -2400, top: 330, width: 4800, height: 900, background: 'linear-gradient(180deg, #ececf1, #e4e4ea)'}} />
        <div style={{position: 'absolute', left: -560, top: 362, fontFamily: SF, fontWeight: 600, fontSize: 46, color: '#d1182b'}}>Calendars</div>
        <div style={{position: 'absolute', left: 330, top: 362, fontFamily: SF, fontWeight: 600, fontSize: 46, color: '#d1182b'}}>Inbox</div>
        {DAYS.map(([l, i]) => (
          <div key={l} style={{position: 'absolute', left: digX(i) - 100, top: -60, width: 200, textAlign: 'center', fontFamily: SF, fontWeight: 700, fontSize: 96, lineHeight: '120px',
            color: l === '31' ? '#b9b9c0' : '#0c0c0e', opacity: digOp(i), filter: digOp(i) < 0.95 ? `blur(${(1 - digOp(i)) * 6}px)` : undefined}}>{l}</div>
        ))}
      </>)}
    </AbsoluteFill>
  );
  if (pageOnly) return page;
  return (
    <AbsoluteFill style={{overflow: 'hidden'}}>
      {ir < 1 && <S4At t={t} noLens />}
      {page}
      {/* Rand der Iris / die Linse selbst */}
      {ir < 1 && (() => {
        const X = lerp(cx0, C.x, toC), Y = lerp(540, C.y, toC), r = Math.max(d / 2, R) , h = lerp(LENS.h, 2 * r, toC);
        const ww = toC < 1 ? lerp(w0, 2 * r, toC) : 2 * r;
        return <div style={{position: 'absolute', left: X - ww / 2, top: Y - h / 2, width: ww, height: h, borderRadius: Math.min(ww, h) / 2,
          ...glass({r: Math.min(ww, h) / 2, blur: 8, sat: 1.2, tint: `linear-gradient(180deg, rgba(255,255,255,${lerp(0.16, 0.97, white)}), rgba(246,246,250,${lerp(0.14, 0.95, white)}))`}),
          opacity: 1 - p01(ir, 0.55, 1), boxShadow: `0 16px 40px rgba(20,30,80,${0.22 * (1 - ir)}), inset 0 0 0 1.5px rgba(255,255,255,0.95)`}} />;
      })()}
      {world(<>
        {dotR > 0.5 && <div style={{position: 'absolute', left: -dotR, top: -dotR, width: 2 * dotR, height: 2 * dotR, borderRadius: '50%', background: 'radial-gradient(circle at 40% 35%, #e3202c, #b8070d)', boxShadow: `0 ${dotR * 0.12}px ${dotR * 0.4}px rgba(150,0,10,0.25)`}} />}
        {txt3 > 0 && <div style={{position: 'absolute', left: -100, top: -60, width: 200, textAlign: 'center', fontFamily: SF, fontWeight: 700, fontSize: 92 * lerp(0.6, 1, eOutCubic(txt3)), lineHeight: '120px', color: '#0b0b0d', opacity: txt3}}>3D</div>}
        {pillW > 1 && (
          <div style={{position: 'absolute', left: -pillW / 2, top: 140, width: pillW, height: 96, borderRadius: 48, overflow: 'hidden',
            ...glass({r: 48, blur: 14, sat: 1.4, tint: 'linear-gradient(180deg, rgba(120,190,200,0.78), rgba(98,170,182,0.72))'}),
            boxShadow: '0 12px 30px rgba(20,60,80,0.18), inset 0 0 0 1.5px rgba(255,255,255,0.6), inset 0 2px 1px rgba(255,255,255,0.7)'}}>
            <div style={{position: 'absolute', left: 0, right: 0, top: 0, bottom: 0, display: 'flex', alignItems: 'center', justifyContent: 'center', fontFamily: SF, fontSize: 58, fontWeight: 500, color: '#123c44', whiteSpace: 'pre'}}>
              {word.split('').map((ch, i) => { const q = p01(t, typeT(i), typeT(i) + 2.5); return t < typeT(i) ? null : <span key={i} style={{display: 'inline-block', opacity: q, transform: `translateY(${(1 - eOutCubic(q)) * 26}px)`}}>{ch}</span>; })}
            </div>
          </div>
        )}
      </>)}
    </AbsoluteFill>
  );
};

// ================================================================ S04 R (Nutzer F22: wie bd11 8–12 s)
// Grauer Studio-Hintergrund (die gezoomte Milchglas-Karte loest sich hinein auf) · Knopf → grosse helle Pill mit pinker
// Schrift „I'm going to" → Pill wird zur Linse ueber einer langen Tab-Leiste (I'm going to · Show · You · Library …),
// gesprochene Woerter werden pink · Leiste klappt zur kompakten Tab-Bar How/To/Get + Suchkreis · klare Linse gleitet.
const PINK4 = 'rgb(240,32,90)';
const LONG: [string, number][] = [['▢', 96], ["I'm", 118], ['going to', 214], ['Show', 150], ['You', 118], ['Library', 186], ['Playlists', 214], ['New', 120]];
const LONG_W = LONG.reduce((a, [, w]) => a + w, 0) + 60;
const longCx = (i: number) => 30 + LONG.slice(0, i).reduce((a, [, w]) => a + w, 0) + LONG[i][1] / 2;
const CB4 = {cx: 900, cy: 540, w: 700, h: 200}, CTX = [CB4.cx - 225, CB4.cx, CB4.cx + 225], SRCH = {cx: CB4.cx + CB4.w / 2 + 130, d: 200};
const CTL: string[] = ['How', 'To', 'Get'];
const G4: React.FC<{t: number}> = () => (
  <AbsoluteFill style={{background: 'radial-gradient(120% 110% at 18% 62%, #e2e2e4 0%, #c9cacd 42%, #9fa1a6 100%)'}} />
);
const longX0 = (t: number) => 960 - (longCx(1) + longCx(2)) / 2 - 2.4 * Math.max(0, t - 226) - 0.03 * Math.pow(Math.max(0, t - 226), 2);
const CIco: React.FC<{i: number; c: string}> = ({i, c}) => (
  <svg width={62} height={62} viewBox="0 0 24 24" fill={c} stroke="none">
    {i === 0 && <path d="M12 3.2 2.8 11h2.6v9.4h5.2v-5.6h2.8v5.6h5.2V11h2.6z" />}
    {i === 1 && <><rect x="3" y="3" width="8" height="8" rx="1.6" /><rect x="13" y="3" width="8" height="8" rx="1.6" /><rect x="3" y="13" width="8" height="8" rx="1.6" /><rect x="13" y="13" width="8" height="8" rx="1.6" /></>}
    {i === 2 && <path d="M12 2.5v11.2l4.3-4.3 1.6 1.6L12 17 6.1 11l1.6-1.6 4.3 4.3V2.5zM4 19.5h16v2H4z" />}
  </svg>
);
// alles ausser Hintergrund und Linse; lit = Inhalt der Linse (pink)
const Under4: React.FC<{t: number; lit?: boolean; lensX: number}> = ({t, lit, lensX}) => {
  const coll = eInOut(p01(t, 241, 251));               // lange Leiste → kompakte Bar
  const x0 = longX0(t);
  const longOp = 1 - p01(t, 241, 247), longBlur = 10 * p01(t, 241, 247);
  const grow = eInOut(p01(t, 223, 233));               // Leiste waechst aus der Pill nach rechts
  const lw = lerp(300, LONG_W, grow);
  const pinkAt = (k: number) => k <= 2 ? 1 : k === 3 ? p01(t, W4.show - 1, W4.show + 3) : k === 4 ? p01(t, W4.you - 1, W4.you + 3) : 0;
  const cop = p01(t, 244, 250);
  const bw = lerp(LONG_W * 0.6, CB4.w, coll);
  const sk = spring(t, 248, 12, 0.72), sd = SRCH.d * sk;
  return (
    <>
      {longOp > 0.003 && (
        <div style={{position: 'absolute', left: x0, top: 540 - 72, width: lw, height: 144, opacity: longOp, filter: longBlur > 0.3 ? `blur(${longBlur}px)` : undefined}}>
          <div style={{position: 'absolute', inset: 0, borderRadius: 72, background: 'rgba(246,246,248,0.94)', boxShadow: '0 18px 40px rgba(40,40,60,0.16), inset 0 0 0 1.5px rgba(255,255,255,0.9)'}} />
          <div style={{position: 'absolute', inset: 0, borderRadius: 72, overflow: 'hidden'}}>
            {/* Auswahlband hinter den gesprochenen Woertern */}
            <div style={{position: 'absolute', left: longCx(1) - LONG[1][1] / 2 + 6, top: 30, height: 84, borderRadius: 42, width: lerp(LONG[1][1] + LONG[2][1], LONG[1][1] + LONG[2][1] + LONG[3][1] + LONG[4][1], eInOut(p01(t, W4.show - 2, W4.you + 4))) - 12, background: 'rgba(240,32,90,0.08)', opacity: p01(t, 231, 235)}} />
            {LONG.map(([s, w], k) => (
              <div key={k} style={{position: 'absolute', left: longCx(k) - w / 2, top: 0, width: w, height: 144, display: 'flex', alignItems: 'center', justifyContent: 'center', fontFamily: SF, fontSize: k === 0 ? 40 : 44, fontWeight: 650, letterSpacing: -0.4,
                color: lit || pinkAt(k) > 0.5 ? PINK4 : '#111', opacity: lit || pinkAt(k) > 0.5 ? 1 : 0.92, whiteSpace: 'nowrap'}}>{k === 0 ? <svg width={40} height={34} viewBox="0 0 24 20" fill="none" stroke="currentColor" strokeWidth={2.2}><rect x="2" y="2" width="20" height="16" rx="3" /><path d="M2 7h20" /></svg> : s}</div>
            ))}
          </div>
        </div>
      )}
      {cop > 0.003 && (
        <>
          <div style={{position: 'absolute', left: CB4.cx - bw / 2, top: CB4.cy - CB4.h / 2, width: bw, height: CB4.h, opacity: cop, borderRadius: CB4.h / 2, background: 'rgba(246,246,248,0.95)', boxShadow: '0 20px 46px rgba(40,40,60,0.18), inset 0 0 0 1.5px rgba(255,255,255,0.9)'}} />
          {CTX.map((x, i) => {
            const near = clamp(1 - Math.abs(lensX - x) / 150);
            const c = lit || near > 0.35 ? PINK4 : '#111';
            return (
              <div key={i} style={{position: 'absolute', left: x - 110, top: CB4.cy - 70, width: 220, height: 140, opacity: cop * p01(t, 245 + i * 2, 251 + i * 2), display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center', gap: 6}}>
                <CIco i={i} c={c} />
                <div style={{fontFamily: SF, fontSize: 34, fontWeight: 600, color: c}}>{CTL[i]}</div>
              </div>
            );
          })}
          {sd > 1 && (
            <div style={{position: 'absolute', left: SRCH.cx - sd / 2, top: CB4.cy - sd / 2, width: sd, height: sd, borderRadius: sd / 2, background: 'rgba(246,246,248,0.95)', boxShadow: '0 20px 46px rgba(40,40,60,0.18), inset 0 0 0 1.5px rgba(255,255,255,0.9)', display: 'flex', alignItems: 'center', justifyContent: 'center'}}>
              <div style={{transform: `scale(${sk})`}}><Magnifier s={70} c="#111" /></div>
            </div>
          )}
        </>
      )}
    </>
  );
};
const lens4X = (t: number) => {
  // Phase 2: ueber „I'm going to" in der Leiste, faehrt mit; Phase 3: auf How, dann gleitet sie ueber To nach Get
  const onLong = longX0(t) + (longCx(1) + longCx(2)) / 2;
  const toHow = eInOut(p01(t, 241, 251));
  const slide = sstep(p01(t, W4.to2 - 6, W4.to2 + 10));
  return lerp(onLong, CTX[0], toHow) + (CTX[2] - CTX[0]) * slide;
};
const S4R: React.FC<{t: number}> = ({t}) => {
  const K = knobScreen(S4A);
  const cardOp = 1 - p01(t, S4A + 1, S4A + 12), cardBlur = 30 * p01(t, S4A, S4A + 12);
  const kp = spring(t, S4A, 11, 0.8);
  const P = {cx: lerp(K.cx, 960, kp), cy: lerp(K.cy, 540, kp), w: lerp(K.w, 1000, kp), h: lerp(K.h, 250, kp)};
  const kl = eInOut(p01(t, 222, 233));
  const lx = lens4X(t), vel = lens4X(t + 0.5) - lens4X(t - 0.5);
  const st = clamp(Math.abs(vel) / 40);
  // Linse: in der Leiste flach ueber „I'm going to", danach (241–251) waechst sie zur Blase ueber der kompakten Bar
  const blob = eInOut(p01(t, 241, 251));
  const baseW = lerp(LONG[1][1] + LONG[2][1] + 30, 300, blob), baseH = lerp(176, 260, blob);
  const LW = baseW * (1 + 0.25 * st), LH = baseH * (1 - 0.05 * st);
  const L = {cx: lerp(P.cx, lx, kl), cy: lerp(P.cy, 540, kl), w: lerp(P.w, LW, kl), h: lerp(P.h, LH, kl)};
  const lr = Math.min(L.w, L.h) / 2;
  const txtOp = 1 - p01(t, 222, 227);
  const mag = lerp(1, 1.16, kl);
  const camS = 1 + 0.0016 * Math.max(0, t - S4A);   // Kamera kriecht
  return (
    <AbsoluteFill style={{overflow: 'hidden'}}>
      <AbsoluteFill style={{transformOrigin: '960px 540px', transform: `scale(${camS})`}}>
        <G4 t={t} />
        {cardOp > 0.003 && <AbsoluteFill style={{opacity: cardOp, filter: cardBlur > 0.3 ? `blur(${cardBlur}px)` : undefined}}><VA t={S4A} noKnob /></AbsoluteFill>}
        <Under4 t={t} lensX={lx} />
        <div style={{position: 'absolute', left: L.cx - L.w / 2, top: L.cy - L.h / 2, width: L.w, height: L.h, borderRadius: lr, overflow: 'hidden',
          background: `rgba(250,250,252,${lerp(0.97, 0.0, kl)})`,
          boxShadow: `0 ${14 + 8 * st}px ${34 + 16 * st}px rgba(40,40,70,${0.18 + 0.08 * st}), inset 0 0 0 1.5px rgba(255,255,255,0.95), inset 3px 4px 3px -2px rgba(255,255,255,0.95), inset -3px -4px 4px -2px rgba(255,255,255,0.6)`}}>
          {kl > 0.003 && (
            <div style={{position: 'absolute', left: -(L.cx - L.w / 2), top: -(L.cy - L.h / 2), width: 1920, height: 1080, opacity: kl, transformOrigin: `${L.cx}px ${L.cy}px`, transform: `scale(${mag})`}}>
              <G4 t={t} />
              <Under4 t={t} lit lensX={lx} />
            </div>
          )}
          {txtOp > 0.003 && (
            <div style={{position: 'absolute', inset: 0, display: 'flex', alignItems: 'center', justifyContent: 'center', opacity: txtOp, filter: txtOp < 0.97 ? `blur(${(1 - txtOp) * 8}px)` : undefined}}>
              <div style={{transform: `scale(${clamp(P.h / 250)})`}}>
                <Tx f={t} w={[["I'm", W4.im + 1], ['going', W4.going], ['to', W4.to]]} size={108} weight={680} color={PINK4} />
              </div>
            </div>
          )}
          <div style={{position: 'absolute', inset: 0, borderRadius: lr, background: 'linear-gradient(160deg, rgba(255,255,255,0.45) 0%, rgba(255,255,255,0) 32%, rgba(255,255,255,0) 70%, rgba(255,255,255,0.22) 100%)', opacity: kl}} />
        </div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

// ================================================================ S05 B „3D camera moves" — echte 3D-Kamerafahrt (F34)
// Nach der Landung auf „to get" wischt die Tab-Bar-Szene nach links raus (Whip 8 f, volle Deckkraft bis kurz vor Schluss),
// von rechts kommt eine 3D-Buehne: grosses extrudiertes „3D" auf spiegelndem Raster, schwebende Glas-Kacheln in
// verschiedenen Tiefen. Die Kamera orbitet (rotateY 38° → -22°), senkt sich (rotateX 20° → 8°) und faehrt rein —
// die Bewegung IST das Thema. „camera moves" tippt in eine Glas-Pill, die danach zur Modus-Leiste von S06 wird.
// F35 (gemessen bd11 f305–336): kein Vollbild-Wisch. Raus = exponentiell beschleunigen (x1,22/f, ~210 px), harter Schnitt
// bei Spitzengeschwindigkeit ~45 px/f, rein mit ~57 px/f weiter in dieselbe Richtung und exponentiell ausbremsen (x0,83/f).
const CUT5 = W5.d3 - 1, SW5 = [CUT5 - 13, CUT5];
const outX5 = (t: number) => (t <= SW5[0] ? 0 : -16.7 * (Math.exp(0.2 * (Math.min(t, CUT5) - SW5[0])) - 1));
const inX5 = (t: number) => 300 * Math.exp(-0.19 * Math.max(0, t - CUT5));
const swipeU = (t: number) => { const u = p01(t, SW5[0], SW5[1]); return u < 0.5 ? 4 * u * u * u : 1 - Math.pow(-2 * u + 2, 3) / 2; };
const word5 = 'camera moves';
const typeT5 = (i: number) => (i < 6 ? W5.camera + i * 1.4 : W5.moves + (i - 7) * 1.4);
const pill5W = (t: number) => { const pw = spring(t, W5.camera - 3, 12, 0.8); const typed = word5.split('').reduce((a, _, i) => a + eOutCubic(p01(t, typeT5(i) - 1, typeT5(i) + 3)), 0); return pw <= 0 ? 0 : Math.max(0, pw) * (130 + 33 * typed); };
const PILL5 = {cx: 960, cy: 880, h: 96};
const Cam5B = (t: number) => {
  const u = eOutCubic(p01(t, CUT5 - 6, H6[1]));
  return {ry: lerp(38, -22, u), rx: lerp(20, 8, eOutCubic(p01(t, CUT5 - 6, H6[1]))), s: lerp(0.82, 1.12, u), ty: lerp(40, -10, u)};
};
const TILES: [number, number, number, number, string][] = [[-720, -170, -380, 150, '#5ac8fa'], [690, -230, -620, 130, '#ff9f0a'], [-560, 170, 320, 110, '#bf5af2'], [600, 120, 260, 120, '#30d158']];
const Stage5B: React.FC<{t: number; dx?: number}> = ({t, dx = 0}) => {
  const C = Cam5B(t);
  const pop = spring(t, W5.d3 - 3, 11, 0.72);   // „3D" steigt beim Wort aus dem Boden
  const N = 22;
  return (
    <AbsoluteFill style={{overflow: 'hidden', background: 'radial-gradient(120% 90% at 50% 30%, #2b45c9 0%, #10208a 45%, #050a3a 100%)'}}>
      <AbsoluteFill style={{opacity: 0.55, filter: 'blur(30px)', transform: `translateX(${-C.ry * 6 + 0.6 * dx}px) scale(1.45)`}}><BgA f={t} /></AbsoluteFill>
      <AbsoluteFill style={{perspective: 1500, perspectiveOrigin: '50% 42%', transform: `translateX(${dx}px)`}}>
        <div style={{position: 'absolute', left: 960, top: 560, transformStyle: 'preserve-3d', transform: `translateY(${C.ty}px) scale(${C.s}) rotateX(${-C.rx}deg) rotateY(${C.ry}deg)`}}>
          {/* Boden mit Raster */}
          <div style={{position: 'absolute', left: -1800, top: -1800, width: 3600, height: 3600, transform: 'translateY(250px) rotateX(90deg)', transformOrigin: '1800px 1800px',
            background: 'radial-gradient(circle at 50% 50%, rgba(255,255,255,0.10) 0%, rgba(255,255,255,0) 55%), repeating-linear-gradient(0deg, rgba(255,255,255,0.13) 0 2px, transparent 2px 160px), repeating-linear-gradient(90deg, rgba(255,255,255,0.13) 0 2px, transparent 2px 160px)',
            WebkitMaskImage: 'radial-gradient(circle at 50% 50%, #000 0%, #000 30%, transparent 62%)', maskImage: 'radial-gradient(circle at 50% 50%, #000 0%, #000 30%, transparent 62%)'}} />
          {/* Schatten des 3D */}
          <div style={{position: 'absolute', left: -420, top: -120, width: 840, height: 240, transform: 'translateY(250px) rotateX(90deg)', borderRadius: '50%', background: 'radial-gradient(closest-side, rgba(0,0,30,0.55), rgba(0,0,30,0))', opacity: clamp(pop)}} />
          {/* extrudiertes 3D */}
          <div style={{position: 'absolute', left: 0, top: 0, transformStyle: 'preserve-3d', transform: `translateY(${(1 - pop) * 380}px) scale(${lerp(0.7, 1, clamp(pop))})`}}>
            {Array.from({length: N}, (_, k) => {
              const front = k === N - 1, d = (k - (N - 1)) * 3.2;
              return <div key={k} style={{position: 'absolute', left: -600, top: -300, width: 1200, height: 560, display: 'flex', alignItems: 'center', justifyContent: 'center',
                transform: `translateZ(${d + 34}px)`, fontFamily: SF, fontWeight: 800, fontSize: 520, letterSpacing: -20, lineHeight: '560px',
                color: front ? undefined : `rgb(${Math.round(lerp(70, 170, k / N))},${Math.round(lerp(90, 190, k / N))},${Math.round(lerp(200, 255, k / N))})`,
                background: front ? 'linear-gradient(180deg, #ffffff 0%, #e6ecff 55%, #b9c6ff 100%)' : undefined, WebkitBackgroundClip: front ? 'text' : undefined, backgroundClip: front ? 'text' : undefined,
                WebkitTextFillColor: front ? 'transparent' : undefined}}>3D</div>;
            })}
          </div>
          {/* schwebende Glas-Kacheln */}
          {TILES.map(([x, y, z, sz, col], i) => {
            const k = spring(t, W5.d3 + 2 + 3 * i, 10, 0.75), bob = 10 * Math.sin((t - W5.d3) / 14 + i * 1.7);
            return <div key={i} style={{position: 'absolute', left: x - sz / 2, top: y - sz / 2 + bob, width: sz, height: sz, borderRadius: sz * 0.26, transform: `translateZ(${z}px) scale(${k})`,
              background: `linear-gradient(150deg, rgba(255,255,255,0.55), rgba(255,255,255,0.12)), ${col}`, opacity: 0.92,
              boxShadow: `inset 0 0 0 2px rgba(255,255,255,0.6), 0 20px 50px rgba(0,0,40,0.35)`}} />;
          })}
        </div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};
const Pill5B: React.FC<{t: number}> = ({t}) => {
  const w = pill5W(t);
  if (w <= 1) return null;
  return (
    <div style={{position: 'absolute', left: PILL5.cx - w / 2, top: PILL5.cy - PILL5.h / 2, width: w, height: PILL5.h, borderRadius: 48, overflow: 'hidden',
      ...glass({r: 48, blur: 18, sat: 1.6, tint: 'linear-gradient(180deg, rgba(255,255,255,0.30), rgba(255,255,255,0.16))'}),
      boxShadow: '0 16px 40px rgba(0,0,40,0.3), inset 0 0 0 1.5px rgba(255,255,255,0.65), inset 0 2px 1px rgba(255,255,255,0.8)'}}>
      <div style={{position: 'absolute', inset: 0, display: 'flex', alignItems: 'center', justifyContent: 'center', fontFamily: SF, fontSize: 58, fontWeight: 600, color: '#fff', whiteSpace: 'pre'}}>
        {word5.split('').map((ch, i) => { const q = p01(t, typeT5(i), typeT5(i) + 2.5); return t < typeT5(i) ? null : <span key={i} style={{display: 'inline-block', opacity: q, transform: `translateY(${(1 - eOutCubic(q)) * 26}px)`}}>{ch}</span>; })}
      </div>
    </div>
  );
};
const S5Bt: React.FC<{t: number}> = ({t}) => {
  return (
    <AbsoluteFill style={{overflow: 'hidden', background: '#000'}}>
      {t < CUT5 ? <AbsoluteFill style={{transform: `translateX(${outX5(t)}px) scale(${1 + (2 * Math.abs(outX5(t))) / 1920})`}}><S4At t={t} /></AbsoluteFill>
        : <Stage5B t={t} dx={inX5(t)} />}
      <Pill5B t={t} />
    </AbsoluteFill>
  );
};

// ================================================================ S06 „smooth transitions" (Storyboard: bd11 Kamera-App)
// Carrier: der rote 3D-Punkt steigt auf und wird zum weissen Ausloeser, die Glas-Pill „camera moves" zieht sich zur
// Modus-Leiste der Kamera-App auf; die Kalenderseite taucht nach vorn weg (Skalierung + Blur) aufs blaue Wallpaper.
// Linse (klares Glas, gelbe Schrift innen) sitzt fest in der Mitte, die Leiste scrollt: VIDEO · SMOOTH · TRANSITIONS …
// bei „smooth" liegt SMOOTH unter der Linse, bei „transitions" faehrt die Leiste (Feder zeta 0.76, Vorder-/Hinterkante
// der Linse 1,2 f versetzt → Linse atmet in der Breite mit).
const W6 = {smooth: 308.5, transitions: 322.25, and: 346.7};
const H6 = [W5.moves + 9, W5.moves + 25];   // Uebergabe 302.5 → 318.5
const MODES = ['VIDEO', 'SMOOTH', 'TRANSITIONS', 'PORTRAIT', 'SLO-MO'];
const MFS = 50, MGAP = 74;
const mW = (() => { const c: Record<string, number> = {}; return (l: string) => {
  if (c[l] === undefined) { const g = document.createElement('canvas').getContext('2d')!; g.font = `600 ${MFS}px ${SF}`; c[l] = g.measureText(l).width + 0.06 * MFS * l.length; }
  return c[l]; }; })();
const mX = (i: number) => { let x = 0; for (let k = 0; k < i; k++) x += mW(MODES[k]) + MGAP; return x + mW(MODES[i]) / 2; };
const BAR6 = {cx: 960, cy: 640, h: 128};
const sel6 = (t: number) => 1 + spring(t, W6.transitions - 4, 9, 0.76);        // Index unter der Linse (1 → 2)
const rowShift = (t: number) => { const s = sel6(t), i = Math.min(3, Math.floor(s)), u = s - i; return lerp(mX(i), mX(i + 1), u); };
const S6At: React.FC<{t: number}> = ({t}) => {
  const C = S5Cam(t), z = C.z;
  const h = eInOut(p01(t, H6[0], H6[1]));
  const pageK = eInOut(p01(t, H6[0], H6[0] + 11));
  const creep = 1 + 0.004 * Math.max(0, t - H6[0]);
  // Punkt → Ausloeser
  const B5 = V5 === 'B';
  const dot0 = B5 ? {x: 960, y: 300, r: 0} : {x: C.x, y: C.y, r: 84 * z}, dot1 = {x: 960, y: 300, r: 118};
  const dk = eInOut(p01(t, H6[0] + 1, H6[1] - 1));
  const D = {x: lerp(dot0.x, dot1.x, dk), y: lerp(dot0.y, dot1.y, dk), r: lerp(dot0.r, dot1.r, dk)};
  const toW = B5 ? 1 : p01(t, H6[0] + 3, H6[0] + 11);
  // Pill → Modus-Leiste (Breite fuehrt, Hoehe folgt 2 f spaeter)
  const BW = 1460;
  const pw0 = B5 ? pill5W(H6[0]) : 526 * z, ph0 = B5 ? PILL5.h : 96 * z, py0 = B5 ? PILL5.cy : C.y + 188 * z;
  const bw = lerp(pw0, BW, eInOut(p01(t, H6[0], H6[1]))), bh = lerp(ph0, BAR6.h, eInOut(p01(t, H6[0] + 2, H6[1] + 2)));
  const by = lerp(py0, BAR6.cy, eInOut(p01(t, H6[0] + 1, H6[1])));
  const oldTxt = 1 - p01(t, H6[0], H6[0] + 5);
  const lbl = p01(t, H6[0] + 7, H6[0] + 15);
  const tint = `linear-gradient(180deg, rgba(${Math.round(lerp(120, 40, h))},${Math.round(lerp(190, 44, h))},${Math.round(lerp(200, 70, h))},${lerp(0.78, 0.34, h)}), rgba(${Math.round(lerp(98, 20, h))},${Math.round(lerp(170, 24, h))},${Math.round(lerp(182, 50, h))},${lerp(0.72, 0.4, h)}))`;
  const shift = rowShift(t), vel = rowShift(t + 0.5) - rowShift(t - 0.5);
  const rowX = (i: number) => BAR6.cx + (mX(i) - shift);
  // Linse: Breite = Label unter ihr; Vorderkante fuehrt, Hinterkante 1,2 f spaeter
  const lensW = (tt: number) => { const s = sel6(tt), i = Math.min(3, Math.floor(s)); return lerp(mW(MODES[i]), mW(MODES[i + 1]), s - i) + 70; };
  const lw = lensW(t) + Math.abs(rowShift(t) - rowShift(t - 1.2)) * 0.9, lh = 100 * (1 - 0.05 * clamp(Math.abs(vel) / 40));
  const lensOp = p01(t, H6[0] + 10, H6[0] + 16);
  const row = (inLens: boolean) => (
    <>{MODES.map((m, i) => {
      const x = rowX(i);
      const sm = Math.abs(vel) > 2 ? Math.min(6, Math.abs(vel) / 8) : 0;
      return <div key={m} style={{position: 'absolute', left: x - 300, top: BAR6.cy - 34, width: 600, textAlign: 'center', fontFamily: SF, fontWeight: 600, fontSize: MFS,
        letterSpacing: 0.06 * MFS, lineHeight: '68px', color: inLens ? '#ffd60a' : 'rgba(255,255,255,0.92)', filter: sm > 0.3 ? `blur(${sm}px)` : undefined, opacity: lbl}}>{m}</div>;
    })}</>
  );
  const flipK = spring(t, H6[0] + 12, 12, 0.8);
  return (
    <AbsoluteFill style={{overflow: 'hidden', background: '#000'}}>
      <AbsoluteFill style={{transform: `scale(${creep})`}}><S4Cam t={t} /></AbsoluteFill>
      {pageK < 1 && <AbsoluteFill style={{opacity: 1 - pageK, transformOrigin: `${C.x}px ${C.y}px`, transform: `scale(${1 + 0.5 * pageK})`, filter: pageK > 0.02 ? `blur(${22 * pageK}px)` : undefined}}>{B5 ? <Stage5B t={t} /> : <S5At t={t} pageOnly />}</AbsoluteFill>}
      {/* Modus-Leiste */}
      <div style={{position: 'absolute', left: BAR6.cx - bw / 2, top: by - bh / 2, width: bw, height: bh, borderRadius: bh / 2, overflow: 'hidden',
        ...glass({r: bh / 2, blur: 20, sat: 1.6, tint}), boxShadow: `0 18px 50px rgba(10,20,60,0.28), inset 0 0 0 1.5px rgba(255,255,255,${lerp(0.6, 0.35, h)}), inset 0 2px 1px rgba(255,255,255,0.6)`}}>
        {oldTxt > 0.003 && <div style={{position: 'absolute', inset: 0, display: 'flex', alignItems: 'center', justifyContent: 'center', fontFamily: SF, fontSize: B5 ? 58 : 58 * z, fontWeight: B5 ? 600 : 500, color: B5 ? '#fff' : '#123c44', opacity: oldTxt, filter: `blur(${(1 - oldTxt) * 8}px)`}}>camera moves</div>}
        <div style={{position: 'absolute', left: -(BAR6.cx - bw / 2), top: -(by - bh / 2), width: 1920, height: 1080}}>{row(false)}</div>
      </div>
      {/* Linse */}
      {lensOp > 0.003 && (
        <div style={{position: 'absolute', left: BAR6.cx - lw / 2, top: BAR6.cy - lh / 2, width: lw, height: lh, borderRadius: lh / 2, overflow: 'hidden', opacity: lensOp,
          ...glass({r: lh / 2, blur: 6, sat: 1.3, tint: 'linear-gradient(180deg, rgba(255,255,255,0.16), rgba(255,255,255,0.08))'}),
          boxShadow: '0 10px 26px rgba(0,0,20,0.25), inset 0 0 0 1.5px rgba(255,255,255,0.7), inset 2px 3px 2px -1px rgba(255,255,255,0.8), inset -2px -3px 3px -1px rgba(255,255,255,0.35)'}}>
          <div style={{position: 'absolute', left: -(BAR6.cx - lw / 2), top: -(BAR6.cy - lh / 2), width: 1920, height: 1080, transformOrigin: `${BAR6.cx}px ${BAR6.cy}px`, transform: 'scale(1.1)'}}>{row(true)}</div>
        </div>
      )}
      {/* Flip-Knopf rechts */}
      {flipK > 0.01 && (
        <div style={{position: 'absolute', left: BAR6.cx + BW / 2 + 40, top: BAR6.cy - 64, width: 128, height: 128, borderRadius: 64, transform: `scale(${flipK})`,
          ...glass({r: 64, blur: 16, sat: 1.4, tint: 'linear-gradient(180deg, rgba(40,44,70,0.36), rgba(20,24,50,0.42))'}), boxShadow: '0 14px 34px rgba(10,20,60,0.28), inset 0 0 0 1.5px rgba(255,255,255,0.4)',
          display: 'flex', alignItems: 'center', justifyContent: 'center'}}>
          <svg width={64} height={64} viewBox="0 0 24 24" fill="none" stroke="#fff" strokeWidth={1.8} strokeLinecap="round" strokeLinejoin="round" style={{transform: `rotate(${180 * eInOut(p01(t, W6.transitions - 2, W6.transitions + 12))}deg)`}}>
            <path d="M20 12a8 8 0 0 1-13.7 5.6M4 12a8 8 0 0 1 13.7-5.6" /><path d="M17.7 3v3.6h-3.6M6.3 21v-3.6h3.6" />
          </svg>
        </div>
      )}
      {/* Punkt → Ausloeser */}
      <div style={{position: 'absolute', left: D.x - D.r, top: D.y - D.r, width: 2 * D.r, height: 2 * D.r, borderRadius: '50%',
        background: `radial-gradient(circle at 40% 35%, ${toW < 1 ? `rgb(${Math.round(lerp(227, 255, toW))},${Math.round(lerp(32, 255, toW))},${Math.round(lerp(44, 255, toW))})` : '#fff'}, ${`rgb(${Math.round(lerp(184, 238, toW))},${Math.round(lerp(7, 238, toW))},${Math.round(lerp(13, 242, toW))})`})`,
        boxShadow: `0 ${D.r * 0.12}px ${D.r * 0.45}px rgba(${toW < 0.5 ? '150,0,10' : '10,20,60'},0.28)${toW > 0.5 ? `, 0 0 0 ${10 * toW}px rgba(255,255,255,${0.25 * toW})` : ''}`}} />
      {!B5 && oldTxt > 0.003 && <div style={{position: 'absolute', left: D.x - 100 * z, top: D.y - 60 * z, width: 200 * z, textAlign: 'center', fontFamily: SF, fontWeight: 700, fontSize: 92 * z, lineHeight: `${120 * z}px`, color: '#0b0b0d', opacity: oldTxt}}>3D</div>}
    </AbsoluteFill>
  );
};

// ================================================================ S07 „and kinetic type" (Storyboard: bd11 Suchleiste)
// Uebergang wie bd11 f305–336 (L0125): S06 driftet beschleunigend nach links, Schnitt bei Spitzentempo, die Suchleiste auf
// dem Wallpaper kommt mit gleichem Tempo rein und bremst aus. Getippt wird „kinetic type"; jedes fertige Wort springt
// danach Buchstabe fuer Buchstabe aus der Leiste nach oben und wird gross (2 f versetzt, Feder mit leichtem Ueberschwinger)
// — Kinetic Type wird gezeigt, nicht nur getippt. Kamera: Punch-in 1,0 → 1,22 in 12 f, danach Kriechen.
const W7 = {and: 346.7, kinetic: 353.6, type: 367.1, next: 381.95};
const CUT7 = W7.and - 1;
const outX = (t: number, cut: number) => (t <= cut - 13 ? 0 : -16.7 * (Math.exp(0.2 * (Math.min(t, cut) - (cut - 13))) - 1));
const inX = (t: number, cut: number) => 300 * Math.exp(-0.19 * Math.max(0, t - cut));
const TXT7 = 'kinetic type';
const tT7 = (i: number) => (i < 7 ? W7.kinetic + i * 1.35 : i === 7 ? W7.type - 1.5 : W7.type + (i - 8) * 1.35);
const SB7 = {x: 270, cy: 640, w: 1060, h: 124};   // Gruppe Leiste + 2 Knoepfe mittig (1380 px)
const lift7 = (i: number) => (i < 7 ? W7.kinetic + 7 * 1.35 + 0.5 + 1.3 * i : W7.type + 4 * 1.35 + 0.5 + 1.3 * (i - 8));
const S7At: React.FC<{t: number; exit?: number}> = ({t, exit = 0}) => {
  if (t < CUT7) return <AbsoluteFill style={{overflow: 'hidden', background: '#000', transform: `translateX(${outX(t, CUT7)}px) scale(${1 + (2 * Math.abs(outX(t, CUT7))) / 1920})`}}><S6At t={t} /></AbsoluteFill>;
  const dx = inX(t, CUT7);
  const z = 1 + 0.22 * eOutCubic(p01(t, W7.kinetic - 4, W7.kinetic + 8)) + 0.003 * Math.max(0, t - (W7.kinetic + 8));
  const meas = (() => { const g = document.createElement('canvas').getContext('2d')!; g.font = `500 52px ${SF}`; return (k: number) => g.measureText(TXT7.slice(0, k)).width; })();
  const tx0 = SB7.x + 110;
  const big = 190, bigW = (() => { const g = document.createElement('canvas').getContext('2d')!; g.font = `800 ${big}px ${SF}`; return (k: number) => g.measureText(TXT7.slice(0, k)).width; })();
  const bigX0 = 960 - bigW(TXT7.length) / 2;
  const caretI = TXT7.split('').filter((_, i) => t >= tT7(i)).length;
  return (
    <AbsoluteFill style={{overflow: 'hidden', background: '#000'}}>
      <AbsoluteFill style={{transformOrigin: '960px 560px', transform: `translateX(${dx}px) scale(${z})`}}>
        <AbsoluteFill style={{transform: `translateX(${0.4 * dx}px) scale(1.3)`}}><BgA f={t} /></AbsoluteFill>
        {/* Suchleiste */}
        {exit === 0 && <div style={{position: 'absolute', left: SB7.x, top: SB7.cy - SB7.h / 2, width: SB7.w, height: SB7.h, borderRadius: SB7.h / 2,
          ...glass({r: SB7.h / 2, blur: 18, sat: 1.6, tint: 'linear-gradient(180deg, rgba(231,243,249,0.5), rgba(220,234,246,0.38))'}),
          boxShadow: '0 18px 46px rgba(10,30,90,0.22), inset 0 0 0 1.5px rgba(255,255,255,0.7), inset 0 2px 1px rgba(255,255,255,0.9)'}}>
          <svg width={52} height={52} viewBox="0 0 24 24" fill="none" stroke="#2d3a52" strokeWidth={2.2} strokeLinecap="round" style={{position: 'absolute', left: 38, top: (SB7.h - 52) / 2}}>
            <circle cx="10.5" cy="10.5" r="6.5" /><path d="M15.5 15.5 21 21" />
          </svg>
          {caretI === 0 && <div style={{position: 'absolute', left: 110, top: 0, lineHeight: `${SB7.h}px`, fontFamily: SF, fontSize: 52, color: 'rgba(45,58,82,0.45)'}}>Search</div>}
          {(Math.floor(t / 8) % 2 === 0 || (caretI > 0 && caretI < TXT7.length)) && <div style={{position: 'absolute', left: 110 + meas(caretI) + 4, top: (SB7.h - 62) / 2, width: 4, height: 62, borderRadius: 2, background: ACC}} />}
        </div>}
        {[0, 1].map((i) => {
          const k = spring(t, CUT7 + 2 + 2 * i, 12, 0.75) * (1 - eInOut(p01(t, W8.out - 2 + 2 * i, W8.out + 5 + 2 * i))), cx = SB7.x + SB7.w + 40 + 62 + i * 156;
          const ic = ['M6 12h12M12 6v12', 'M5 7h14M5 12h14M5 17h9', 'M12 4a8 8 0 1 0 0 16 8 8 0 0 0 0-16zm0 4v4l3 2', 'M4 6h16v12H4zM4 9h16'][i];
          return <div key={i} style={{position: 'absolute', left: cx - 62, top: SB7.cy - 62, width: 124, height: 124, borderRadius: 62, transform: `scale(${k})`,
            ...glass({r: 62, blur: 18, sat: 1.6, tint: 'linear-gradient(180deg, rgba(231,243,249,0.5), rgba(220,234,246,0.38))'}),
            boxShadow: '0 14px 36px rgba(10,30,90,0.2), inset 0 0 0 1.5px rgba(255,255,255,0.7)', display: 'flex', alignItems: 'center', justifyContent: 'center'}}>
            <svg width={50} height={50} viewBox="0 0 24 24" fill="none" stroke="#2d3a52" strokeWidth={2} strokeLinecap="round" strokeLinejoin="round"><path d={ic} /></svg>
          </div>;
        })}
        {/* Buchstaben: getippt in der Leiste, dann springen sie hoch und werden gross */}
        {TXT7.split('').map((ch, i) => {
          if (t < tT7(i) || ch === ' ') return null;
          const q = p01(t, tT7(i), tT7(i) + 2.5);
          const L = spring(t, lift7(i), 13, 0.7);                          // 0 → 1 (+ ~5 % ueber)
          const x0 = tx0 + meas(i), y0 = SB7.cy, s0 = 52;
          const x1 = bigX0 + bigW(i), y1 = 400, s1 = big;
          const arc = -120 * Math.sin(Math.PI * clamp(L));                  // Bogen nach oben
          const x = lerp(x0, x1, L), y = lerp(y0, y1, L) + arc, fs = lerp(s0, s1, L);
          const ex = exit > 0 ? Math.pow(p01(t, W8.out - 1 + 0.8 * i, W8.out + 7 + 0.8 * i), 2.4) : 0;   // Abgang ease-in nach oben, versetzt
          const rot = 14 * Math.sin(Math.PI * clamp(L)) * (i % 2 ? -1 : 1) - 18 * ex * (i % 2 ? -1 : 1);
          const col = L > 0.02 ? `rgb(${Math.round(lerp(30, 255, clamp(L)))},${Math.round(lerp(40, 255, clamp(L)))},${Math.round(lerp(60, 255, clamp(L)))})` : '#1e283c';
          if (ex >= 1) return null;
          return <div key={i} style={{position: 'absolute', left: x, top: y - 700 * ex, transformOrigin: '50% 50%', transform: `translateY(-50%) translateY(${(1 - eOutCubic(q)) * 20}px) rotate(${rot}deg)`, filter: ex > 0.05 ? `blur(${8 * ex}px)` : undefined,
            fontFamily: SF, fontWeight: Math.round(lerp(500, 800, clamp(L))), fontSize: fs, lineHeight: 1, color: col, opacity: q, whiteSpace: 'pre',
            textShadow: L > 0.1 ? `0 ${8 * L}px ${30 * L}px rgba(5,15,70,${0.35 * clamp(L)})` : undefined}}>{ch}</div>;
        })}
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

// ================================================================ S08 „out of Claude in seconds" (Storyboard: bd1-G1 + bd1-I)
// Carrier: die Suchleiste aus S07 wird zur blauen iMessage-Blase (Farbe, Breite, Schwanz), die grossen Buchstaben fliegen
// versetzt nach oben raus. „out of Claude" erscheint Wort fuer Wort in der Blase, „Delivered" darunter. Bei „in" zieht die
// Kamera zurueck: Blase steigt und wird kleiner, von unten federt ein Glas-Dock hoch, ein Zeiger faehrt zur Uhr, das Dock
// vergroessert sich um sie (macOS-Magnification), Tooltip „in seconds" springt auf, der Sekundenzeiger rast.
const W8 = {out: 381.95, of: 387.95, claude: 391.55, in: 404.15, seconds: 407.75, end: 418.7, no: 426.2};
const z7 = (t: number) => 1 + 0.22 * eOutCubic(p01(t, W7.kinetic - 4, W7.kinetic + 8)) + 0.003 * Math.max(0, t - (W7.kinetic + 8));
const DOCK = ['folder', 'notes', 'msg', 'clock', 'cal', 'gear', 'music'];
const DIco: React.FC<{k: string; s: number; t: number}> = ({k, s, t}) => {
  const r = s * 0.225, base: React.CSSProperties = {width: s, height: s, borderRadius: r, position: 'relative', overflow: 'hidden', boxShadow: 'inset 0 2px 2px rgba(255,255,255,0.35), 0 6px 14px rgba(0,0,30,0.25)'};
  if (k === 'msg') return <AppIcon s={s} />;
  if (k === 'clock') {
    const sec = 360 * eInOut(p01(t, W8.seconds - 2, W8.end + 2)) * 2 + 6 * t * 0.0;   // rast 2 Umdrehungen
    return <div style={{...base, background: 'linear-gradient(180deg, #2b2b30, #0e0e12)'}}>
      <svg width={s} height={s} viewBox="0 0 100 100" style={{position: 'absolute', inset: 0}}>
        <circle cx="50" cy="50" r="38" fill="#fff" />
        {Array.from({length: 12}, (_, i) => <line key={i} x1="50" y1="15" x2="50" y2={i % 3 ? 19 : 22} stroke="#222" strokeWidth={i % 3 ? 1.6 : 2.6} transform={`rotate(${i * 30} 50 50)`} />)}
        <line x1="50" y1="50" x2="50" y2="30" stroke="#111" strokeWidth={4} strokeLinecap="round" transform={`rotate(${300 + sec / 60} 50 50)`} />
        <line x1="50" y1="50" x2="50" y2="22" stroke="#111" strokeWidth={3} strokeLinecap="round" transform={`rotate(${60 + sec / 12} 50 50)`} />
        <line x1="50" y1="58" x2="50" y2="18" stroke="#ff9f0a" strokeWidth={1.6} strokeLinecap="round" transform={`rotate(${sec} 50 50)`} />
        <circle cx="50" cy="50" r="2.6" fill="#ff9f0a" />
      </svg></div>;
  }
  const bg: Record<string, string> = {folder: 'linear-gradient(180deg, #6ec6ff, #1e8cf0)', notes: 'linear-gradient(180deg, #fff6c8, #ffd84a)', cal: '#fff', gear: 'linear-gradient(180deg, #a9adb6, #6d717b)', music: 'linear-gradient(180deg, #ff6b8a, #fa2d55)'};
  return <div style={{...base, background: bg[k]}}>
    <svg width={s} height={s} viewBox="0 0 100 100" style={{position: 'absolute', inset: 0}}>
      {k === 'folder' && <path d="M22 34h20l6 6h30v32H22z" fill="rgba(255,255,255,0.9)" />}
      {k === 'notes' && <>{[40, 52, 64].map((y) => <rect key={y} x="24" y={y} width="52" height="4" rx="2" fill="rgba(120,90,0,0.45)" />)}<rect x="0" y="0" width="100" height="24" fill="rgba(255,190,0,0.6)" /></>}
      {k === 'cal' && <><rect x="0" y="0" width="100" height="28" fill="#ff3b30" /><text x="50" y="78" textAnchor="middle" fontFamily={SF} fontWeight={300} fontSize="46" fill="#111">17</text></>}
      {k === 'gear' && <><circle cx="50" cy="50" r="22" fill="none" stroke="#fff" strokeWidth="9" strokeDasharray="7 5" /><circle cx="50" cy="50" r="9" fill="#fff" /></>}
      {k === 'music' && <path d="M60 24v36a9 9 0 1 1-6-8.5V34l-18 4v28a9 9 0 1 1-6-8.5V30z" fill="#fff" />}
    </svg></div>;
};
const S8At: React.FC<{t: number}> = ({t}) => {
  const z = z7(t);
  const scr = (x: number, y: number) => ({x: 960 + (x - 960) * z, y: 560 + (y - 560) * z});
  // Blase: Start = Suchleiste (Bildschirm), Ziel = Blase rechts der Mitte
  const m = eInOut(p01(t, W8.out - 2, W8.out + 10));
  const a0 = scr(SB7.x, SB7.cy - SB7.h / 2), a1 = scr(SB7.x + SB7.w, SB7.cy + SB7.h / 2);
  const g = document.createElement('canvas').getContext('2d')!; g.font = `500 96px ${SF}`;
  const words: [string, number][] = [['out', W8.out], ['of', W8.of], ['Claude', W8.claude]];
  const fullW = g.measureText('out of Claude').width + 2 * 64;
  const shown = words.reduce((a, [w, t0], i) => a + eOutCubic(p01(t, t0 - 1, t0 + 4)) * (g.measureText((i ? ' ' : '') + w).width), 0);
  const bw1 = Math.max(fullW * 0.55, shown + 2 * 64 + 6), bh1 = 172;
  // Rueckzug bei „in": Blase hoch + kleiner
  const pb = eInOut(p01(t, W8.in - 4, W8.in + 12)), bs = lerp(1, 0.78, pb);
  const cx1 = lerp(980, 1060, pb), cy1 = lerp(500, 230, pb);
  const BW = lerp(a1.x - a0.x, bw1 * bs, m), BH = lerp(a1.y - a0.y, bh1 * bs, m);
  const BX = lerp((a0.x + a1.x) / 2, cx1, m), BY = lerp((a0.y + a1.y) / 2, cy1, m);
  const blue = m, tail = p01(t, W8.out + 4, W8.out + 9);
  const deliv = p01(t, W8.claude + 6, W8.claude + 11);
  // Dock
  const dk = spring(t, W8.in - 3, 10, 0.8);
  const curK = eInOut(p01(t, W8.in - 1, W8.in + 10));
  const hov = eInOut(p01(t, W8.in + 5, W8.in + 12));
  const IS = 150, GAP = 26;
  const sc = DOCK.map((_, i) => 1 + 0.55 * hov * Math.exp(-Math.pow((i - 3) / 1.15, 2)));
  const tw = sc.reduce((a, v) => a + v * IS, 0) + GAP * (DOCK.length - 1);
  const dockW = IS * DOCK.length + GAP * (DOCK.length - 1) + 56 + (tw - (IS * DOCK.length + GAP * (DOCK.length - 1))) * 0.35;
  const dockY = lerp(1300, 900, dk);
  let xx = 960 - tw / 2;
  const icons = DOCK.map((k, i) => { const s2 = sc[i] * IS, x = xx; xx += s2 + GAP; return {k, x, s2}; });
  const clk = icons[3];
  const tip = spring(t, W8.in + 1, 12, 0.72), tipLetters = 'in seconds';
  const curX = lerp(1500, clk.x + clk.s2 * 0.62, curK), curY = lerp(1150, dockY - 40 + clk.s2 * 0.1, curK);
  return (
    <AbsoluteFill style={{overflow: 'hidden', background: '#000'}}>
      <S7At t={t} exit={1} />
      {/* Blase */}
      <div style={{position: 'absolute', left: BX - BW / 2, top: BY - BH / 2, width: BW, height: BH, borderRadius: BH / 2,
        ...glass({r: BH / 2, blur: 18, sat: 1.6, tint: `linear-gradient(180deg, rgba(${Math.round(lerp(231, 22, blue))},${Math.round(lerp(243, 132, blue))},${Math.round(lerp(249, 255, blue))},${lerp(0.5, 1, blue)}), rgba(${Math.round(lerp(220, 0, blue))},${Math.round(lerp(234, 110, blue))},${Math.round(lerp(246, 245, blue))},${lerp(0.38, 1, blue)}))`}),
        boxShadow: `0 18px 46px rgba(10,30,90,0.25), inset 0 0 0 1.5px rgba(255,255,255,${lerp(0.7, 0.25, blue)})`}}>
        <div style={{position: 'absolute', inset: 0, display: 'flex', alignItems: 'center', justifyContent: 'center', transform: `scale(${bs})`, fontFamily: SF, fontWeight: 500, fontSize: 96, color: '#fff', whiteSpace: 'pre'}}>
          {words.map(([w, t0], i) => { const q = p01(t, t0 - 1, t0 + 4); return q <= 0 ? null : <span key={w} style={{display: 'inline-block', opacity: q, transform: `translateY(${(1 - eOutCubic(q)) * 30}px)`, filter: q < 0.95 ? `blur(${(1 - q) * 6}px)` : undefined}}>{(i ? ' ' : '') + w}</span>; })}
        </div>
      </div>
      {tail > 0 && <svg width={60 * bs} height={50 * bs} viewBox="0 0 60 50" style={{position: 'absolute', left: BX + BW / 2 - 34 * bs, top: BY + BH / 2 - 40 * bs, opacity: tail}}>
        <path d="M6 0 C 10 22, 26 40, 56 46 C 30 50, 12 42, 2 30 Z" fill="#0a7cf5" /></svg>}
      {deliv > 0 && <div style={{position: 'absolute', left: BX + BW / 2 - 300, width: 290, top: BY + BH / 2 + 14 * bs, textAlign: 'right', fontFamily: SF, fontWeight: 600, fontSize: 40 * bs, color: 'rgba(255,255,255,0.75)', opacity: deliv}}>Delivered</div>}
      {/* Dock */}
      {dk > 0.003 && <>
        <div style={{position: 'absolute', left: 960 - dockW / 2, top: dockY - 104, width: dockW, height: 208, borderRadius: 58,
          ...glass({r: 58, blur: 22, sat: 1.7, tint: 'linear-gradient(180deg, rgba(255,255,255,0.32), rgba(255,255,255,0.18))'}), boxShadow: '0 24px 60px rgba(0,10,60,0.3), inset 0 0 0 1.5px rgba(255,255,255,0.55), inset 0 2px 1px rgba(255,255,255,0.8)'}} />
        {icons.map(({k, x, s2}, i) => <div key={k} style={{position: 'absolute', left: x, top: dockY + IS / 2 - 4 - s2, transform: `translateY(${(1 - clamp(spring(t, W8.in - 2 + 1.5 * i, 11, 0.75))) * 120}px)`}}><DIco k={k} s={s2} t={t} /></div>)}
        {/* Tooltip */}
        {tip > 0.01 && <div style={{position: 'absolute', left: clk.x + clk.s2 / 2 - 300, top: dockY - clk.s2 - 170, width: 600, height: 128, transformOrigin: '50% 100%', transform: `scale(${tip})`,
          borderRadius: 64, ...glass({r: 64, blur: 18, sat: 1.6, tint: 'linear-gradient(180deg, rgba(40,44,60,0.55), rgba(20,24,40,0.62))'}), boxShadow: '0 16px 40px rgba(0,10,50,0.3), inset 0 0 0 1.5px rgba(255,255,255,0.3)',
          display: 'flex', alignItems: 'center', justifyContent: 'center', fontFamily: SF, fontWeight: 600, fontSize: 76, color: '#fff', whiteSpace: 'pre'}}>
          {tipLetters.split('').map((ch, i) => { const t0 = i < 2 ? W8.in + 1 + i : W8.seconds + (i - 3) * 1.1; const q = p01(t, t0, t0 + 2.5); return <span key={i} style={{opacity: q, display: 'inline-block', transform: `translateY(${(1 - eOutCubic(q)) * 18}px)`}}>{ch}</span>; })}
        </div>}
        {/* Zeiger */}
        {curK > 0 && <svg width={54} height={70} viewBox="0 0 27 35" style={{position: 'absolute', left: curX, top: curY}}>
          <path d="M1 1v29l7-7 5 11 5-2-5-11h10z" fill="#111" stroke="#fff" strokeWidth={1.8} strokeLinejoin="round" /></svg>}
      </>}
    </AbsoluteFill>
  );
};

// ================================================================ S08 v2 „out of Claude in seconds" (F40: Claude-Fenster)
// Carrier: die Suchleiste aus S07 waechst zum Eingabefeld eines Chat-Fensters (warmes Creme, weisses Composer-Feld, oranger
// Senden-Knopf, Modell-Chip „Claude"; kein Logo). Hinter ihm zieht das Fenster auf. Der Prompt tippt sich schnell, bei „in"
// wird gesendet: Nachricht steigt als Bubble nach oben, die Antwort streamt sofort, eine Video-Karte federt rein und ihr
// Fortschritt fuellt sich in Sekunden. Kamera: Push-in zum Composer, bei „in" Schwenk mit nach oben (kein Federn).
const PROMPT8 = 'Make a smooth 3D product animation';
const REPLY8 = "Done — here's your animation.";
const WIN8 = {x: 150, y: 90, w: 1620, h: 900};
const COMP8 = {cx: 960, cy: 850, w: 1180, h: 200};
const CREAM = '#262624', CORANGE = '#d97757', CINK = '#ece9e1';   // F41: Claude Dark Theme (Director Showcase S3)
const S8Ct: React.FC<{t: number}> = ({t}) => {
  const z = z7(t);
  const scr = (x: number, y: number) => ({x: 960 + (x - 960) * z, y: 560 + (y - 560) * z});
  const m = eInOut(p01(t, W8.out - 2, W8.out + 12));
  const wk = eInOut(p01(t, W8.out, W8.out + 14));                      // Fenster zieht auf
  const a0 = scr(SB7.x, SB7.cy - SB7.h / 2), a1 = scr(SB7.x + SB7.w, SB7.cy + SB7.h / 2);
  // Kamera der neuen Szene: leichtes Kriechen + bei „in" Fahrt nach oben (Antwort kommt oben an)
  const up = eInOut(p01(t, W8.in - 2, W8.in + 16)), cz = 1 + 0.03 * p01(t, W8.out, W8.end + 10) + 0.06 * up, cy = -60 * up;
  const sent = t >= W8.in;
  // Composer: aus der Leiste
  const CX = lerp((a0.x + a1.x) / 2, COMP8.cx, m), CY = lerp((a0.y + a1.y) / 2, COMP8.cy, m);
  const CW = lerp(a1.x - a0.x, COMP8.w, m), CH = lerp(a1.y - a0.y, COMP8.h, m), CR = lerp((a1.y - a0.y) / 2, 34, m);
  // Fenster: aus dem Composer heraus
  const WX = lerp(CX - CW / 2, WIN8.x, wk), WY = lerp(CY - CH / 2, WIN8.y, wk), WW = lerp(CW, WIN8.w, wk), WH = lerp(CH, WIN8.h, wk);
  const typedN = sent ? 0 : Math.max(0, Math.min(PROMPT8.length, Math.floor((t - (W8.out + 6)) * 1.9)));
  const press = sent ? 1 - 0.12 * Math.sin(Math.PI * p01(t, W8.in - 1.5, W8.in + 2.5)) : 1;
  const msgK = eOutCubic(p01(t, W8.in, W8.in + 9));
  const think = p01(t, W8.in + 1, W8.in + 3) * (1 - p01(t, W8.in + 9, W8.in + 11));
  const replyN = Math.max(0, Math.min(REPLY8.length, Math.floor((t - (W8.in + 10)) * 3.4)));
  const card = spring(t, W8.in + 13, 11, 0.74);
  const prog = eInOut(p01(t, W8.in + 15, W8.in + 28));
  const greet = p01(t, W8.out + 8, W8.out + 14) * (1 - p01(t, W8.in - 1, W8.in + 4));
  return (
    <AbsoluteFill style={{overflow: 'hidden', background: '#000'}}>
      <S7At t={t} exit={1} />
      <AbsoluteFill style={{transformOrigin: '960px 560px', transform: `translateY(${cy}px) scale(${cz})`}}>
        {/* Fenster */}
        {wk > 0 && <div style={{position: 'absolute', left: WX, top: WY, width: WW, height: WH, borderRadius: lerp(CR, 28, wk), overflow: 'hidden', background: CREAM,
          opacity: clamp(wk * 3), boxShadow: '0 40px 120px rgba(0,5,30,0.6), inset 0 0 0 1px rgba(255,255,255,0.08)'}}>
          {/* Titelleiste */}
          <div style={{position: 'absolute', left: 0, top: 0, right: 0, height: 64, borderBottom: '1px solid rgba(255,255,255,0.06)', opacity: p01(wk, 0.5, 1)}}>
            {['#ff5f57', '#febc2e', '#28c840'].map((c, i) => <div key={c} style={{position: 'absolute', left: 28 + i * 34, top: 22, width: 20, height: 20, borderRadius: 10, background: c}} />)}
          </div>
          {/* Begruessung */}
          {greet > 0 && <div style={{position: 'absolute', left: 0, right: 0, top: 360 - (1 - greet) * 20, textAlign: 'center', fontFamily: 'Georgia, ui-serif, serif', fontSize: 76, color: '#e6e2d8', opacity: greet}}><span style={{color: CORANGE}}>✻</span> What should we animate?</div>}
          {/* gesendete Nachricht */}
          {sent && <div style={{position: 'absolute', right: 120, top: lerp(COMP8.cy - WIN8.y - 60, 110, msgK), padding: '26px 38px', borderRadius: 30, background: '#141413',
            fontFamily: SF, fontSize: 44, color: CINK, opacity: clamp(msgK * 2), whiteSpace: 'nowrap'}}>{PROMPT8}</div>}
          {/* Antwort */}
          {replyN > 0 && <div style={{position: 'absolute', left: 120, top: 230, fontFamily: 'Georgia, ui-serif, serif', fontSize: 54, color: CINK, whiteSpace: 'pre'}}>{REPLY8.slice(0, replyN)}</div>}
          {card > 0.01 && <div style={{position: 'absolute', left: 120, top: 320, width: 520, height: 292, borderRadius: 22, overflow: 'hidden', transformOrigin: '0 0', transform: `scale(${card})`,
            boxShadow: '0 18px 44px rgba(40,30,10,0.18)'}}>
            <div style={{position: 'absolute', inset: 0, transform: `scale(${1.25 + 0.08 * prog})`}}><BgA f={t} /></div>
            <div style={{position: 'absolute', left: '50%', top: '42%', transform: 'translate(-50%,-50%)', fontFamily: SF, fontWeight: 800, fontSize: 64, color: '#fff', textShadow: '0 6px 20px rgba(0,0,60,0.35)'}}>3D</div>
            <div style={{position: 'absolute', left: 24, right: 24, bottom: 22, height: 8, borderRadius: 4, background: 'rgba(255,255,255,0.35)'}}>
              <div style={{width: `${prog * 100}%`, height: '100%', borderRadius: 4, background: '#fff'}} /></div>
            <div style={{position: 'absolute', right: 24, top: 18, padding: '6px 14px', borderRadius: 14, background: 'rgba(0,0,0,0.35)', fontFamily: SF, fontWeight: 600, fontSize: 26, color: '#fff'}}>{`0:0${Math.min(4, Math.floor(prog * 4))}`}</div>
          </div>}
        </div>}
        {/* Composer */}
        <div style={{position: 'absolute', left: CX - CW / 2, top: CY - CH / 2, width: CW, height: CH, borderRadius: CR,
          background: m < 1 ? undefined : '#30302e', ...(m < 1 ? glass({r: CR, blur: 18, sat: 1.6, tint: `linear-gradient(180deg, rgba(${Math.round(lerp(231, 48, m))},${Math.round(lerp(243, 48, m))},${Math.round(lerp(249, 46, m))},${lerp(0.5, 1, m)}), rgba(${Math.round(lerp(220, 46, m))},${Math.round(lerp(234, 46, m))},${Math.round(lerp(246, 44, m))},${lerp(0.38, 1, m)}))`}) : {}),
          boxShadow: `0 ${lerp(18, 14, m)}px ${lerp(46, 40, m)}px rgba(0,5,30,0.3), inset 0 0 0 1.5px rgba(255,255,255,${lerp(0.7, 0.1, m)})`}}>
          {(() => { const us = t - W8.in, fly = sent ? eOutCubic(p01(us, 0, 6)) : 0;
            return <div style={{position: 'absolute', left: 44, top: 38, right: 44, fontFamily: SF, fontSize: 46, color: typedN || sent ? CINK : 'rgba(255,255,255,0.45)', opacity: p01(m, 0.6, 1), whiteSpace: 'nowrap', overflow: 'hidden', height: 60}}>
              {think > 0 ? <span style={{opacity: think}}><span style={{display: 'inline-block', color: CORANGE, transform: `rotate(${t * 9}deg)`, marginRight: 16}}>✻</span><span style={{color: 'rgba(255,255,255,0.55)'}}>Thinking…</span></span>
                : sent ? (fly < 1 ? <span style={{display: 'inline-block', opacity: 1 - fly, transform: `translateY(${-60 * fly}px)`}}>{PROMPT8}</span> : (t > W8.in + 11 ? 'Reply to Claude…' : ''))
                : typedN ? PROMPT8.slice(0, typedN) : 'Reply to Claude…'}
              {!sent && (typedN > 0 || Math.floor(t / 8) % 2 === 0) && <span style={{display: 'inline-block', width: 3, height: 48, marginLeft: 3, background: CINK, verticalAlign: 'middle'}} />}
            </div>; })()}
          <svg width={44} height={44} viewBox="0 0 24 24" fill="none" stroke="#d6d6d6" strokeWidth={1.8} strokeLinecap="round" style={{position: 'absolute', left: 40, bottom: 40, opacity: p01(m, 0.6, 1)}}><path d="M12 5v14M5 12h14" /></svg>
          <div style={{position: 'absolute', right: 124, bottom: 44, fontFamily: SF, fontSize: 34, color: 'rgba(255,255,255,0.5)', opacity: p01(m, 0.6, 1)}}>Claude ⌄</div>
          <div style={{position: 'absolute', right: 30, bottom: 28, width: 70, height: 70, borderRadius: 35, background: CORANGE, opacity: p01(m, 0.6, 1) * (typedN > 0 || sent ? 1 : 0.35),
            transform: `scale(${press})`, display: 'flex', alignItems: 'center', justifyContent: 'center'}}>
            <svg width={34} height={34} viewBox="0 0 24 24" fill="none" stroke="#fff" strokeWidth={2.6} strokeLinecap="round" strokeLinejoin="round"><path d="M12 19V5M5.5 11.5 12 5l6.5 6.5" /></svg>
          </div>
        </div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

// ================================================================ S08 v3 (F49): Claude Desktop so echt wie moeglich
// 1:1 nach Nutzer-Screenshots (Claude-App macOS, dunkel; Koordinaten = Screenshot-Pixel relativ zum Fenster, Fenster 1586x1150),
// Texte englisch wie die VO, Sidebar mit neutralen Namen. Ablauf: Suchleiste aus S07 wird zum Composer, das Fenster zieht um
// ihn auf (Startseite: Begruessung, Composer, Modellzeile, Neueste Artefakte). Prompt tippt; bei „in" Senden -> Chat-Ansicht:
// Bubble oben rechts, „Pondering ›" mit orangen Punkten, Antwort + Artefakt-Karte, Composer rutscht nach unten („Reply…").
const CRW = 1586, CRH = 1150, CRK = 0.92, CRX = (1920 - CRW * CRK) / 2, CRY = 12;
const RBG = '#1a1a19', RSIDE = '#1e1e1d', RLINE = 'rgba(255,255,255,0.09)', RTXT = '#e9e7e2', RDIM = '#9b9a96', RCOMP = '#2f2f2e', RORG = '#d97757';
const RSANS = SF, RSERIF = 'ui-serif, "New York", Georgia, serif';
const rL = (x: number, y: number) => ({x: CRX + x * CRK, y: CRY + y * CRK});   // Fenster-lokal -> Bild
const HOMEC = {x: 545, y: 491, w: 866, h: 135}, CHATC = {x: 471, y: 1042, w: 1014, h: 56};
const Ico: React.FC<{d: string; x: number; y: number; s?: number; c?: string; w?: number}> = ({d, x, y, s = 22, c = RTXT, w = 1.6}) => (
  <svg width={s} height={s} viewBox="0 0 24 24" fill="none" stroke={c} strokeWidth={w} strokeLinecap="round" strokeLinejoin="round" style={{position: 'absolute', left: x - s / 2, top: y - s / 2}}><path d={d} /></svg>);
const IC = {
  plus: 'M12 5v14M5 12h14', search: 'M11 18a7 7 0 1 0 0-14 7 7 0 0 0 0 14zM20 20l-4-4', proj: 'M5 8h14v11H5zM7 5h10M6 8V6.5',
  art: 'M8 4h9v12H8zM5 8v12h9', clock: 'M12 21a9 9 0 1 0 0-18 9 9 0 0 0 0 18zM12 7v5l3 2', pal: 'M12 3a9 9 0 0 0 0 18c1.5 0 2-1 2-2s-1-1.5-1-2.5 1-1.5 2-1.5h2a4 4 0 0 0 4-4c0-4.5-4-8-9-8zM7.5 11.5h.01M10 7.5h.01M15 7.5h.01',
  plug: 'M9 7V3M15 7V3M6 7h12v4a6 6 0 0 1-12 0zM12 17v4', chat: 'M4 12a8 8 0 1 1 3.5 6.6L4 20l1.2-3.6A8 8 0 0 1 4 12z',
  side: 'M4 5h16v14H4zM9 5v14', back: 'M15 5l-7 7 7 7', fwd: 'M9 5l7 7-7 7', code: 'M8 7l-5 5 5 5M16 7l5 5-5 5M14 4l-4 16',
  mic: 'M12 3a3 3 0 0 0-3 3v6a3 3 0 0 0 6 0V6a3 3 0 0 0-3-3zM6 11a6 6 0 0 0 12 0M12 17v4', chev: 'M7 10l5 5 5-5',
  wave: 'M4 11v2M8 8v8M12 5v14M16 8v8M20 11v2', share: 'M12 15V3M7 8l5-5 5 5M5 13v7h14v-7', ghost: 'M5 20V11a7 7 0 0 1 14 0v9l-2.5-2-2.3 2-2.2-2-2.2 2-2.3-2zM9.5 11h.01M14.5 11h.01',
  globe: 'M12 21a9 9 0 1 0 0-18 9 9 0 0 0 0 18zM3 12h18M12 3c3 3.5 3 14.5 0 18M12 3c-3 3.5-3 14.5 0 18', list: 'M9 6h11M9 12h11M9 18h11M4 6h.01M4 12h.01M4 18h.01',
};
const T: React.FC<{x: number; y: number; s?: number; c?: string; children: React.ReactNode; w?: number; f?: string; anchor?: 'l' | 'r' | 'c'}> = ({x, y, s = 19, c = RTXT, children, w = 400, f = RSANS, anchor = 'l'}) => (
  <div style={{position: 'absolute', left: anchor === 'l' ? x : anchor === 'r' ? x - 800 : x - 400, top: y - s * 0.62, width: 800, textAlign: anchor === 'l' ? 'left' : anchor === 'r' ? 'right' : 'center',
    fontFamily: f, fontSize: s, fontWeight: w, color: c, whiteSpace: 'nowrap', lineHeight: `${s * 1.24}px`}}>{children}</div>);
const SIDE_NAV: [string, string][] = [['plus', 'New'], ['search', 'Search'], ['proj', 'Projects'], ['art', 'Artifacts'], ['clock', 'Scheduled'], ['pal', 'Design'], ['plug', 'Plugins']];
const SIDE_PIN: [string | null, string][] = [['proj', 'YouTube Shorts'], [null, 'Hook script analysis'], ['proj', 'Personal Brand'], [null, 'Motion graphics showreel'], [null, 'Product launch film'], [null, 'Show all'],
  ['proj', 'Client videos'], [null, 'Show all'], ['chat', 'Content plan November'], ['art', 'My videos'], ['chat', 'Caption style guide'], ['chat', 'Motion graphics capabilities']];
const ClaudeStar: React.FC<{x: number; y: number; s: number; rot?: number}> = ({x, y, s, rot = 0}) => (
  <svg width={s} height={s} viewBox="-12 -12 24 24" style={{position: 'absolute', left: x - s / 2, top: y - s / 2, transform: `rotate(${rot}deg)`}}>
    {Array.from({length: 12}, (_, i) => { const a = (i / 12) * Math.PI * 2 + (i % 2) * 0.06, L = i % 3 === 0 ? 11 : i % 3 === 1 ? 9.6 : 10.4;
      return <line key={i} x1={Math.cos(a) * 2.2} y1={Math.sin(a) * 2.2} x2={Math.cos(a) * L} y2={Math.sin(a) * L} stroke={RORG} strokeWidth={2.3} strokeLinecap="round" />; })}
  </svg>);
const ReplyCursor: React.FC<{on: boolean}> = ({on}) => on ? <span style={{display: 'inline-block', width: 2, height: 22, marginLeft: 1, background: RTXT, verticalAlign: 'middle'}} /> : null;
const S8Real: React.FC<{t: number}> = ({t}) => {
  const z = z7(t);
  const scr = (x: number, y: number) => ({x: 960 + (x - 960) * z, y: 560 + (y - 560) * z});
  const m = eInOut(p01(t, W8.out - 2, W8.out + 12));
  const wk = eInOut(p01(t, W8.out + 1, W8.out + 15));
  const a0 = scr(SB7.x, SB7.cy - SB7.h / 2), a1 = scr(SB7.x + SB7.w, SB7.cy + SB7.h / 2);
  const sent = t >= W8.in, sk = eInOut(p01(t, W8.in, W8.in + 11));
  // Kamera (ohne Federn): nach dem Aufziehen sanft auf den Composer, nach dem Senden zurueck aufs ganze Fenster und leicht nach oben
  const hc = rL(HOMEC.x + HOMEC.w / 2, HOMEC.y + HOMEC.h / 2);
  const zin = eInOut(p01(t, W8.out + 12, W8.in - 2)) * (1 - eInOut(p01(t, W8.in + 1, W8.in + 18)));
  const zch = eInOut(p01(t, W8.in + 6, W8.in + 26)), cc = rL(1000, 330);
  const cam = 1 + 0.32 * zin + 0.5 * zch + 0.02 * p01(t, W8.out, W8.no + 20);
  const fx = lerp(lerp(960, hc.x, zin), cc.x, zch), fy = lerp(lerp(540, hc.y, zin), cc.y, zch);
  // Composer-Rechteck (Bild): Suchleiste -> Home-Composer -> Chat-Composer
  const hs = {x: rL(HOMEC.x, 0).x, y: rL(0, HOMEC.y).y, w: HOMEC.w * CRK, h: HOMEC.h * CRK}, cs = {x: rL(CHATC.x, 0).x, y: rL(0, CHATC.y).y, w: CHATC.w * CRK, h: CHATC.h * CRK};
  const tx = lerp(hs.x, cs.x, sk), ty = lerp(hs.y, cs.y, sk), tw = lerp(hs.w, cs.w, sk), th = lerp(hs.h, cs.h, sk);
  const CXL = lerp(a0.x, tx, m), CYT = lerp(a0.y, ty, m), CW = lerp(a1.x - a0.x, tw, m), CH = lerp(a1.y - a0.y, th, m), CR = lerp((a1.y - a0.y) / 2, (sent ? lerp(18, 16, sk) : 18) * CRK, m);
  // Fenster zieht aus dem Composer auf
  const FW = CRW * CRK, FH = CRH * CRK, WX = lerp(CXL, CRX, wk), WY = lerp(CYT, CRY, wk), WW = lerp(CW, FW, wk), WH = lerp(CH, FH, wk);
  const typedN = sent ? PROMPT8.length : Math.max(0, Math.min(PROMPT8.length, Math.floor((t - (W8.out + 8)) * 2.1)));
  const home = 1 - p01(t, W8.in, W8.in + 5), chat = p01(t, W8.in + 5, W8.in + 10);
  const bub = eOutCubic(p01(t, W8.in, W8.in + 10));
  const think = p01(t, W8.in + 6, W8.in + 8) * (1 - p01(t, W8.in + 15, W8.in + 17));
  const replyN = Math.max(0, Math.min(REPLY8.length, Math.floor((t - (W8.in + 15)) * 3.6)));
  const card = t > W8.in + 18 ? spring(t, W8.in + 18, 11, 0.76) : 0;
  const prog = eInOut(p01(t, W8.in + 20, W8.in + 32));
  const busy = sent && prog < 1;
  const blink = Math.floor(t / 8) % 2 === 0;
  return (
    <AbsoluteFill style={{overflow: 'hidden', background: '#000'}}>
      <S7At t={t} exit={1} />
      <AbsoluteFill style={{transformOrigin: `${fx}px ${fy}px`, transform: `scale(${cam})`}}>
        {wk > 0 && <div style={{position: 'absolute', left: WX, top: WY, width: WW, height: WH, borderRadius: lerp(CR, 20 * CRK, wk), overflow: 'hidden', opacity: clamp(wk * 4),
          boxShadow: '0 40px 120px rgba(0,5,30,0.55), 0 0 0 1px rgba(0,0,0,0.6)'}}>
          <div style={{position: 'absolute', left: CRX - WX, top: CRY - WY, width: CRW, height: CRH, transformOrigin: '0 0', transform: `scale(${CRK})`, background: RBG}}>
            {/* Sidebar */}
            <div style={{position: 'absolute', left: 0, top: 0, width: 369, height: CRH, background: RSIDE, borderRight: `1px solid ${RLINE}`}} />
            {['#ff5f57', '#febc2e', '#28c840'].map((c, i) => <div key={c} style={{position: 'absolute', left: 25 + i * 26, top: 23, width: 14, height: 14, borderRadius: 7, background: c}} />)}
            <Ico d={IC.side} x={129} y={29} /><Ico d={IC.back} x={166} y={29} s={20} /><Ico d={IC.fwd} x={203} y={29} s={20} c={RDIM} />
            <div style={{position: 'absolute', left: 266, top: 9, width: 46, height: 40, borderRadius: 9, background: '#3a3a39'}} />
            <Ico d={IC.chat} x={289} y={29} s={21} /><Ico d={IC.code} x={334} y={29} s={21} />
            <div style={{position: 'absolute', left: 10, top: 65, width: 348, height: 42, borderRadius: 10, background: '#2e2e2d', opacity: home}} />
            {SIDE_NAV.map(([ic, l], i) => <React.Fragment key={l}><Ico d={(IC as any)[ic]} x={34} y={86 + 45 * i} s={21} /><T x={58} y={86 + 45 * i}>{l}</T></React.Fragment>)}
            <T x={24} y={425} s={17} c={RDIM}>Pinned ⌄</T>
            {SIDE_PIN.map(([ic, l], i) => <React.Fragment key={i}>{ic && <Ico d={(IC as any)[ic]} x={34} y={470 + 45 * i} s={21} />}<T x={58} y={470 + 45 * i} c={l === 'Show all' ? RDIM : RTXT}>{l}</T></React.Fragment>)}
            <div style={{position: 'absolute', left: 0, top: 1093, width: 369, height: 57, background: RSIDE, borderTop: `1px solid ${RLINE}`}} />
            <div style={{position: 'absolute', left: 23, top: 1112, width: 22, height: 22, borderRadius: 11, background: '#e0a33a', fontFamily: RSANS, fontSize: 13, fontWeight: 600, color: '#3b2400', textAlign: 'center', lineHeight: '22px'}}>T</div>
            <T x={58} y={1123}>Nutzer <span style={{color: RDIM}}>· Max ⌄</span></T>
            {/* Startseite */}
            <div style={{position: 'absolute', inset: 0, opacity: home}}>
              <Ico d={IC.ghost} x={1557} y={29} s={22} />
              <ClaudeStar x={777} y={435} s={44} rot={t * 0.6} />
              <T x={810} y={437} s={46} f={RSERIF}>Good morning, Nutzer</T>
              <T x={566} y={656} s={20}>Project or folder <span style={{color: RDIM, fontSize: 15}}>⌄</span></T>
              <T x={1295} y={656} s={20} anchor="r">Opus 5.5 <span style={{color: RDIM}}>High</span></T>
              <T x={1379} y={656} s={20} anchor="r">Auto</T>
              <T x={566} y={767} s={20} c={RDIM}>Recent artifacts</T><T x={1390} y={767} s={20} c={RDIM} anchor="r">Show all</T>
              {[0, 1, 2].map((i) => <div key={i} style={{position: 'absolute', left: 555 + 287 * i, top: 796, width: 271, height: 188, borderRadius: 12, background: '#262625', border: `1px solid ${RLINE}`, overflow: 'hidden'}}>
                <div style={{position: 'absolute', left: 0, top: 0, right: 0, height: 134, background: ['#4a2416', '#232323', '#1e2c52'][i]}}>
                  <div style={{position: 'absolute', left: 32, top: 26, right: 32, bottom: 0, borderRadius: '8px 8px 0 0', background: ['#1b1b1b', '#121212', '#f2f0ea'][i], boxShadow: '0 4px 14px rgba(0,0,0,0.4)'}}>
                    {[0, 1, 2].map((k) => <div key={k} style={{position: 'absolute', left: 14, top: 22 + k * 14, width: [120, 90, 140][k], height: k ? 5 : 9, borderRadius: 3, background: i === 2 ? '#3a3a3a' : 'rgba(255,255,255,0.65)'}} />)}</div></div>
                <T x={16} y={161} s={19}>{['Launch film script', 'Caption style kit', 'Storyboard v2'][i]}</T><T x={256} y={161} s={17} c={RDIM} anchor="r">{['8 Nov', '5 Nov', '30 Oct'][i]}</T>
              </div>)}
            </div>
            {/* Chat-Ansicht */}
            <div style={{position: 'absolute', inset: 0, opacity: chat}}>
              <T x={397} y={29} s={19}>3D product animation <span style={{color: RDIM, fontSize: 15}}>⌄</span></T>
              <Ico d={IC.globe} x={1409} y={29} s={21} /><Ico d={IC.list} x={1451} y={29} s={21} /><Ico d={IC.share} x={1495} y={29} s={20} /><T x={1514} y={29} s={19}>Share</T>
              <div style={{position: 'absolute', left: 369, right: 0, top: 58, height: 1, background: RLINE}} />
            </div>
            {sent && <div style={{position: 'absolute', right: CRW - 1465, top: lerp(500, 108, bub), padding: '0 20px', height: 58, lineHeight: '58px', borderRadius: 14, background: '#2b2b2a',
              fontFamily: RSANS, fontSize: 19, color: RTXT, opacity: clamp(bub * 3)}}>{PROMPT8}</div>}
            {think > 0 && <div style={{position: 'absolute', left: 0, top: 0, opacity: think}}>
              {[0, 1, 2].map((i) => <div key={i} style={{position: 'absolute', left: 498 + 11 * i, top: 227 + -3 * Math.max(0, Math.sin(t / 2.2 - i * 0.9)), width: 6, height: 6, borderRadius: 3, background: RORG}} />)}
              <T x={539} y={230} c={RDIM}>Pondering ›</T></div>}
            {replyN > 0 && <T x={498} y={230} s={20} f={RSERIF}>{REPLY8.slice(0, replyN)}</T>}
            {card > 0.01 && <div style={{position: 'absolute', left: 498, top: 268, width: 440, height: 316, borderRadius: 12, overflow: 'hidden', border: `1px solid ${RLINE}`, background: '#262625',
              transformOrigin: '0 0', transform: `scale(${card})`, opacity: clamp(card * 3)}}>
              <div style={{position: 'absolute', left: 0, top: 0, width: 440, height: 248, overflow: 'hidden'}}>
                <div style={{position: 'absolute', inset: 0, transform: `scale(${1.25 + 0.08 * prog})`}}><BgA f={t} /></div>
                <div style={{position: 'absolute', left: '50%', top: '44%', transform: 'translate(-50%,-50%)', fontFamily: SF, fontWeight: 800, fontSize: 56, color: '#fff', textShadow: '0 6px 20px rgba(0,0,60,0.35)'}}>3D</div>
                <div style={{position: 'absolute', left: 18, right: 18, bottom: 16, height: 6, borderRadius: 3, background: 'rgba(255,255,255,0.35)'}}><div style={{width: `${prog * 100}%`, height: '100%', borderRadius: 3, background: '#fff'}} /></div>
              </div>
              <T x={18} y={272} s={18}>3D product animation</T><T x={18} y={297} s={15} c={RDIM}>Video · MP4 · 0:0{Math.min(4, Math.floor(prog * 4))}</T>
            </div>}
            <div style={{position: 'absolute', inset: 0, opacity: chat}}>
              <Ico d={IC.plus} x={495} y={1126} s={22} /><Ico d={IC.mic} x={533} y={1126} s={20} /><Ico d={IC.chev} x={561} y={1126} s={14} c={RDIM} />
              <T x={979} y={1126} s={17} c={RDIM} anchor="c">Claude is AI and can make mistakes.</T>
              <T x={1403} y={1126} s={19} anchor="r">Opus 5.5 <span style={{color: RDIM}}>High</span></T><T x={1466} y={1126} s={19} anchor="r">Auto</T>
            </div>
          </div>
        </div>}
        {/* Composer (eigene Ebene: kommt aus der Suchleiste) */}
        <div style={{position: 'absolute', left: CXL, top: CYT, width: CW, height: CH, borderRadius: CR,
          background: m < 1 ? undefined : RCOMP, ...(m < 1 ? glass({r: CR, blur: 18, sat: 1.6, tint: `linear-gradient(180deg, rgba(${Math.round(lerp(231, 47, m))},${Math.round(lerp(243, 47, m))},${Math.round(lerp(249, 46, m))},${lerp(0.5, 1, m)}), rgba(${Math.round(lerp(220, 47, m))},${Math.round(lerp(234, 47, m))},${Math.round(lerp(246, 46, m))},${lerp(0.38, 1, m)}))`}) : {}),
          boxShadow: `0 ${lerp(18, 2, m)}px ${lerp(46, 6, m)}px rgba(0,5,30,${lerp(0.3, 0.25, m)}), inset 0 0 0 1px rgba(255,255,255,${lerp(0.7, 0.1, m)})`}}>
          <div style={{position: 'absolute', left: 0, top: 0, width: CW / CRK, height: CH / CRK, transformOrigin: '0 0', transform: `scale(${CRK})`, opacity: p01(m, 0.6, 1)}}>
            <div style={{position: 'absolute', inset: 0, opacity: 1 - p01(sk, 0, 0.35)}}>
              <div style={{position: 'absolute', left: 21, top: 18, fontFamily: RSANS, fontSize: 20, color: typedN && !sent ? RTXT : '#8d8c88', whiteSpace: 'nowrap'}}>
                {sent ? <span style={{display: 'inline-block', color: RTXT, opacity: 1 - p01(t, W8.in, W8.in + 4), transform: `translateY(${-40 * eOutCubic(p01(t, W8.in, W8.in + 5))}px)`}}>{PROMPT8}</span> : typedN ? PROMPT8.slice(0, typedN) : 'Type / for skills'}{!sent && (typedN > 0 || blink) && <ReplyCursor on />}</div>
              <Ico d={IC.plus} x={29} y={106} s={24} /><Ico d={IC.mic} x={769} y={106} s={22} /><Ico d={IC.chev} x={800} y={106} s={14} c={RDIM} /><Ico d={IC.wave} x={838} y={106} s={22} />
              {typedN > 0 && !sent && <div style={{position: 'absolute', right: 14, top: 88, width: 36, height: 36, borderRadius: 9, background: RORG, transform: `scale(${1 - 0.14 * Math.sin(Math.PI * p01(t, W8.in - 2, W8.in + 1))})`}}>
                <Ico d="M12 18V6M6.5 11.5 12 6l5.5 5.5" x={18} y={18} s={20} c="#fff" w={2.4} /></div>}
            </div>
            <div style={{position: 'absolute', inset: 0, opacity: p01(sk, 0.65, 1)}}>
              <div style={{position: 'absolute', left: 19, top: 16, fontFamily: RSANS, fontSize: 20, color: '#8d8c88'}}>Reply…</div>
              {busy && <div style={{position: 'absolute', right: 21, top: 21, width: 14, height: 14, borderRadius: 3, background: RTXT}} />}
            </div>
          </div>
        </div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

// ================================================================ S08 v4 (F51): Rahmen/Groesse/Uebergang wie v26 (S8Ct), ohne Sidebar;
// nur das AUSSEHEN des Composers 1:1 wie die echte Claude-App (Nutzer-Screenshot: 866x135 -> hier x1,3626 = 1180x184):
// #2f2f2e, 1px heller Rand, r 18, Platzhalter oben links, + unten links, Mikro ⌄ Wellenform unten rechts, darunter
// „Project or folder ⌄ … Opus 5.5 High  Auto"; Begruessung „✻ Good morning, Nutzer" (Serif). Nach dem Senden: Chat-Ansicht wie die App.
const KQ = 1180 / 866;
const COMPH = {cx: 960, cy: 600, w: 1180, h: 135 * KQ}, COMPC = {cx: 960, cy: 895, w: 1290, h: 56 * KQ};
const S8Cr: React.FC<{t: number}> = ({t}) => {
  const z = z7(t);
  const scr = (x: number, y: number) => ({x: 960 + (x - 960) * z, y: 560 + (y - 560) * z});
  const m = eInOut(p01(t, W8.out - 2, W8.out + 12));
  const wk = eInOut(p01(t, W8.out, W8.out + 14));
  const a0 = scr(SB7.x, SB7.cy - SB7.h / 2), a1 = scr(SB7.x + SB7.w, SB7.cy + SB7.h / 2);
  const up = eInOut(p01(t, W8.in - 2, W8.in + 16)), cz = 1 + 0.03 * p01(t, W8.out, W8.end + 10) + 0.06 * up, cy = -40 * up;
  const sent = t >= W8.in, sk = eInOut(p01(t, W8.in, W8.in + 11));
  const tc = {cx: lerp(COMPH.cx, COMPC.cx, sk), cy: lerp(COMPH.cy, COMPC.cy, sk), w: lerp(COMPH.w, COMPC.w, sk), h: lerp(COMPH.h, COMPC.h, sk)};
  const CX = lerp((a0.x + a1.x) / 2, tc.cx, m), CY = lerp((a0.y + a1.y) / 2, tc.cy, m);
  const CW = lerp(a1.x - a0.x, tc.w, m), CH = lerp(a1.y - a0.y, tc.h, m), CR = lerp((a1.y - a0.y) / 2, lerp(18, 16, sk) * KQ, m);
  const WX = lerp(CX - CW / 2, WIN8.x, wk), WY = lerp(CY - CH / 2, WIN8.y, wk), WW = lerp(CW, WIN8.w, wk), WH = lerp(CH, WIN8.h, wk);
  const typedN = sent ? PROMPT8.length : Math.max(0, Math.min(PROMPT8.length, Math.floor((t - (W8.out + 6)) * 1.9)));
  const home = p01(t, W8.out + 7, W8.out + 13) * (1 - p01(t, W8.in, W8.in + 5)), chat = p01(t, W8.in + 5, W8.in + 10);
  const bub = eOutCubic(p01(t, W8.in, W8.in + 10));
  const think = p01(t, W8.in + 5, W8.in + 7) * (1 - p01(t, W8.in + 13, W8.in + 15));
  const replyN = Math.max(0, Math.min(REPLY8.length, Math.floor((t - (W8.in + 13)) * 3.4)));
  const card = t > W8.in + 16 ? spring(t, W8.in + 16, 11, 0.76) : 0;
  const prog = eInOut(p01(t, W8.in + 18, W8.in + 30));
  const busy = sent && prog < 1, blink = Math.floor(t / 8) % 2 === 0;
  const ox = WIN8.x, oy = WIN8.y;   // Fenster-Inhalte in Bild-Koordinaten, Fenster clippt
  const cTop = COMPH.cy - COMPH.h / 2, cBot = COMPH.cy + COMPH.h / 2, cL = COMPH.cx - COMPH.w / 2, cR = COMPH.cx + COMPH.w / 2;
  return (
    <AbsoluteFill style={{overflow: 'hidden', background: '#000'}}>
      <S7At t={t} exit={1} />
      <AbsoluteFill style={{transformOrigin: '960px 560px', transform: `translateY(${cy}px) scale(${cz})`}}>
        {wk > 0 && <div style={{position: 'absolute', left: WX, top: WY, width: WW, height: WH, borderRadius: lerp(CR, 26, wk), overflow: 'hidden', background: RBG,
          opacity: clamp(wk * 3), boxShadow: '0 40px 120px rgba(0,5,30,0.6), inset 0 0 0 1px rgba(255,255,255,0.1)'}}>
          <div style={{position: 'absolute', left: ox - WX, top: oy - WY, width: 1920, height: 1080}}>
            <div style={{position: 'absolute', left: -ox, top: -oy, width: 1920, height: 1080}}>
              {['#ff5f57', '#febc2e', '#28c840'].map((c, i) => <div key={c} style={{position: 'absolute', left: ox + 26 + i * 32, top: oy + 24, width: 18, height: 18, borderRadius: 9, background: c, opacity: p01(wk, 0.5, 1)}} />)}
              {/* Startseite */}
              <div style={{position: 'absolute', inset: 0, opacity: home}}>
                <ClaudeStar x={960 - 300} y={cTop - 82} s={58} rot={t * 0.6} />
                <T x={960 + 32} y={cTop - 80} s={63} f={RSERIF} anchor="c">Good morning, Nutzer</T>
                <T x={cL + 21 * KQ} y={cBot + 41 * KQ} s={27}>Project or folder <span style={{color: RDIM, fontSize: 20}}>⌄</span></T>
                <T x={cR - 168 * KQ} y={cBot + 41 * KQ} s={27} anchor="r">Opus 5.5 <span style={{color: RDIM}}>High</span></T>
                <T x={cR - 31 * KQ} y={cBot + 41 * KQ} s={27} anchor="r">Auto</T>
              </div>
              {/* Chat */}
              <div style={{position: 'absolute', inset: 0, opacity: chat}}>
                <T x={ox + 140} y={oy + 33} s={25}>3D product animation <span style={{color: RDIM, fontSize: 19}}>⌄</span></T>
                <Ico d={IC.share} x={ox + WIN8.w - 118} y={oy + 33} s={26} /><T x={ox + WIN8.w - 98} y={oy + 33} s={25}>Share</T>
                <div style={{position: 'absolute', left: ox, width: WIN8.w, top: oy + 66, height: 1, background: RLINE}} />
                <T x={960} y={COMPC.cy + COMPC.h / 2 + 32} s={21} c={RDIM} anchor="c">Claude is AI and can make mistakes.</T>
                <T x={COMPC.cx + COMPC.w / 2 - 92} y={COMPC.cy + COMPC.h / 2 + 32} s={23} anchor="r">Opus 5.5 <span style={{color: RDIM}}>High</span></T>
                <T x={COMPC.cx + COMPC.w / 2 - 10} y={COMPC.cy + COMPC.h / 2 + 32} s={23} anchor="r">Auto</T>
              </div>
              {sent && <div style={{position: 'absolute', right: 1920 - (COMPC.cx + COMPC.w / 2), top: lerp(COMPH.cy - 40, oy + 100, bub), padding: '0 27px', height: 79, lineHeight: '79px', borderRadius: 19, background: '#2b2b2a',
                fontFamily: RSANS, fontSize: 26, color: RTXT, opacity: clamp(bub * 3), whiteSpace: 'nowrap'}}>{PROMPT8}</div>}
              {think > 0 && <div style={{position: 'absolute', inset: 0, opacity: think}}>
                {[0, 1, 2].map((i) => <div key={i} style={{position: 'absolute', left: 330 + 15 * i, top: oy + 245 - 4 * Math.max(0, Math.sin(t / 2.2 - i * 0.9)), width: 8, height: 8, borderRadius: 4, background: RORG}} />)}
                <T x={386} y={oy + 249} s={26} c={RDIM}>Pondering ›</T></div>}
              {replyN > 0 && <T x={330} y={oy + 249} s={30} f={RSERIF}>{REPLY8.slice(0, replyN)}</T>}
              {card > 0.01 && <div style={{position: 'absolute', left: 330, top: oy + 300, width: 560, height: 400, borderRadius: 16, overflow: 'hidden', border: `1px solid ${RLINE}`, background: '#262625',
                transformOrigin: '0 0', transform: `scale(${card})`, opacity: clamp(card * 3)}}>
                <div style={{position: 'absolute', left: 0, top: 0, width: 560, height: 315, overflow: 'hidden'}}>
                  <div style={{position: 'absolute', inset: 0, transform: `scale(${1.25 + 0.08 * prog})`}}><BgA f={t} /></div>
                  <div style={{position: 'absolute', left: '50%', top: '44%', transform: 'translate(-50%,-50%)', fontFamily: SF, fontWeight: 800, fontSize: 70, color: '#fff', textShadow: '0 6px 20px rgba(0,0,60,0.35)'}}>3D</div>
                  <div style={{position: 'absolute', left: 22, right: 22, bottom: 20, height: 7, borderRadius: 4, background: 'rgba(255,255,255,0.35)'}}><div style={{width: `${prog * 100}%`, height: '100%', borderRadius: 4, background: '#fff'}} /></div>
                </div>
                <T x={22} y={346} s={24}>3D product animation</T><T x={22} y={378} s={20} c={RDIM}>Video · MP4 · 0:0{Math.min(4, Math.floor(prog * 4))}</T>
              </div>}
            </div>
          </div>
        </div>}
        {/* Composer: kommt aus der Suchleiste, sieht aus wie in der App */}
        <div style={{position: 'absolute', left: CX - CW / 2, top: CY - CH / 2, width: CW, height: CH, borderRadius: CR,
          background: m < 1 ? undefined : RCOMP, ...(m < 1 ? glass({r: CR, blur: 18, sat: 1.6, tint: `linear-gradient(180deg, rgba(${Math.round(lerp(231, 47, m))},${Math.round(lerp(243, 47, m))},${Math.round(lerp(249, 46, m))},${lerp(0.5, 1, m)}), rgba(${Math.round(lerp(220, 47, m))},${Math.round(lerp(234, 47, m))},${Math.round(lerp(246, 46, m))},${lerp(0.38, 1, m)}))`}) : {}),
          boxShadow: `0 ${lerp(18, 4, m)}px ${lerp(46, 14, m)}px rgba(0,5,30,0.3), inset 0 0 0 1.5px rgba(255,255,255,${lerp(0.7, 0.11, m)})`}}>
          <div style={{position: 'absolute', inset: 0, opacity: p01(m, 0.6, 1)}}>
            <div style={{position: 'absolute', inset: 0, opacity: 1 - p01(sk, 0, 0.35)}}>
              <div style={{position: 'absolute', left: 31 * KQ / 1.36 * 1.36, top: 18 * KQ, fontFamily: RSANS, fontSize: 27, color: typedN && !sent ? RTXT : '#8d8c88', whiteSpace: 'nowrap', lineHeight: '34px'}}>
                {sent ? <span style={{display: 'inline-block', color: RTXT, opacity: 1 - p01(t, W8.in, W8.in + 4), transform: `translateY(${-50 * eOutCubic(p01(t, W8.in, W8.in + 5))}px)`}}>{PROMPT8}</span> : typedN ? PROMPT8.slice(0, typedN) : 'How can I help you today?'}
                {!sent && (typedN > 0 || blink) && <span style={{display: 'inline-block', width: 2.5, height: 30, marginLeft: 2, background: RTXT, verticalAlign: 'middle'}} />}</div>
              <Ico d={IC.plus} x={43 * KQ / 1.0 * 0.74} y={CH - 40 * KQ * 0.74 - 5} s={34} w={1.7} />
              {typedN > 0 && !sent ? <div style={{position: 'absolute', right: 20, bottom: 20, width: 50, height: 50, borderRadius: 12, background: RORG, transform: `scale(${1 - 0.14 * Math.sin(Math.PI * p01(t, W8.in - 2, W8.in + 1))})`}}>
                  <Ico d="M12 18V6M6.5 11.5 12 6l5.5 5.5" x={25} y={25} s={28} c="#fff" w={2.4} /></div>
                : <><Ico d={IC.mic} x={CW - 132} y={CH - 45} s={30} /><Ico d={IC.chev} x={CW - 90} y={CH - 45} s={19} c={RDIM} /><Ico d={IC.wave} x={CW - 39} y={CH - 45} s={30} /></>}
            </div>
            <div style={{position: 'absolute', inset: 0, opacity: p01(sk, 0.65, 1)}}>
              <div style={{position: 'absolute', left: 26, top: 0, height: CH, display: 'flex', alignItems: 'center', fontFamily: RSANS, fontSize: 27, color: '#8d8c88'}}>Reply…</div>
              {busy && <div style={{position: 'absolute', right: 29, top: CH / 2 - 10, width: 20, height: 20, borderRadius: 4, background: RTXT}} />}
            </div>
          </div>
        </div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

// ================================================================ S09 „No After Effects, no keyframes." (Wortzeiten per Kreuzkorrelation vo3→vo_v7)
// Gleiche dunkle Claude-Welt. Auf „No" federt ein klassisches Timeline-Fenster (Ebenen, Balken, Keyframe-Rauten, Playhead;
// kein Logo) von rechts vor das Claude-Fenster. Nach „effects" wird der rote Schliessen-Knopf gedrueckt und das Fenster
// schnurrt in ihn hinein (macOS-Schliessen). Auf „no" liegt eine Keyframe-Spur ueber dem Chat, auf „keyframes" ploppen
// die Rauten nacheinander weg (kurz groesser, dann 0). Kamera kriecht weiter, kein Stillstand.
const W9 = {no: 441.35, after: 445.55, effects: 453.95, no2: 477.95, keyframes: 484.55, kfEnd: 500.75, just: 513.5};
const AEW = {x: 700, y: 150, w: 1120, h: 700};
const CLOSE9 = W9.effects + 8;
const LAYERS = [['Camera 1', '#8f8f99'], ['Title', '#d4a2f2'], ['Shape Layer 1', '#5ea6f2'], ['Null 2', '#f2c35e'], ['Background', '#6fd39a']];
const S9At: React.FC<{t: number}> = ({t}) => {
  const enter = spring(t, W9.no - 3, 9, 0.76);
  const press = 1 - 0.25 * Math.sin(Math.PI * p01(t, CLOSE9 - 3, CLOSE9 + 1));
  const cl = Math.pow(p01(t, CLOSE9, CLOSE9 + 9), 2.2);             // ease-in in den Knopf
  const ox = AEW.x + 34, oy = AEW.y + 32;                         // Schliessen-Knopf
  const sc = (0.9 + 0.1 * clamp(enter)) * (1 - cl);
  const tx = (1 - enter) * 380;
  const cam = 1 + 0.0015 * (t - W9.no);
  const ph = AEW.x + 300 + 600 * p01(t, W9.no, CLOSE9);
  // Keyframe-Spur
  const trk = spring(t, W9.no2 - 5, 10, 0.78) * (1 - p01(t, W9.kfEnd + 2, W9.kfEnd + 8));
  const KN = 8;
  return (
    <AbsoluteFill style={{overflow: 'hidden', background: '#000'}}>
      <AbsoluteFill style={{transformOrigin: '960px 540px', transform: `scale(${cam})`}}><S8Cr t={t} /></AbsoluteFill>
      {cl < 1 && t >= W9.no - 3 && <div style={{position: 'absolute', left: AEW.x, top: AEW.y, width: AEW.w, height: AEW.h, borderRadius: 22, overflow: 'hidden',
        background: '#1e1e20', transformOrigin: `${ox - AEW.x}px ${oy - AEW.y}px`, transform: `translateX(${tx}px) scale(${sc})`, opacity: clamp(enter * 3) * (1 - 0.6 * cl),
        boxShadow: '0 50px 140px rgba(0,0,0,0.6), inset 0 0 0 1px rgba(255,255,255,0.1)', fontFamily: SF}}>
        {/* Titelleiste */}
        <div style={{position: 'absolute', left: 0, right: 0, top: 0, height: 64, background: '#2a2a2d', borderBottom: '1px solid rgba(255,255,255,0.07)'}}>
          {['#ff5f57', '#febc2e', '#28c840'].map((c, i) => <div key={c} style={{position: 'absolute', left: 24 + i * 34, top: 22, width: 20, height: 20, borderRadius: 10, background: c, transform: i === 0 ? `scale(${press})` : undefined}} />)}
          <div style={{position: 'absolute', left: 0, right: 0, top: 0, lineHeight: '64px', textAlign: 'center', fontSize: 28, fontWeight: 600, color: 'rgba(255,255,255,0.7)'}}>After Effects — Untitled Project.aep</div>
        </div>
        {/* Zeitlineal */}
        <div style={{position: 'absolute', left: 280, right: 0, top: 64, height: 50, borderBottom: '1px solid rgba(255,255,255,0.07)'}}>
          {Array.from({length: 9}, (_, i) => <div key={i} style={{position: 'absolute', left: 20 + i * 100, top: 12, fontSize: 20, color: 'rgba(255,255,255,0.4)'}}>{`0:0${i}`}</div>)}
        </div>
        {LAYERS.map(([n, c], r) => { const y = 130 + r * 108;
          return <React.Fragment key={n}>
            <div style={{position: 'absolute', left: 0, top: y, width: 280, height: 96, borderBottom: '1px solid rgba(255,255,255,0.05)', display: 'flex', alignItems: 'center', gap: 14, paddingLeft: 22, fontSize: 26, color: 'rgba(255,255,255,0.8)'}}>
              <div style={{width: 16, height: 16, borderRadius: 3, background: c}} />{n}</div>
            <div style={{position: 'absolute', left: 300 + r * 40, top: y + 26, width: 640 - r * 60, height: 44, borderRadius: 8, background: c, opacity: 0.35}} />
            {[0, 1, 2, 3].map((k) => <div key={k} style={{position: 'absolute', left: 320 + r * 40 + k * (170 - r * 12), top: y + 36, width: 24, height: 24, background: '#fff', transform: 'rotate(45deg)', opacity: 0.9}} />)}
          </React.Fragment>; })}
        <div style={{position: 'absolute', left: ph - AEW.x, top: 64, width: 3, bottom: 0, background: '#4da3ff'}} />
      </div>}
      {/* Keyframe-Spur ueber dem Chat */}
      {trk > 0.003 && <div style={{position: 'absolute', left: 960 - 520, top: 520 - 60, width: 1040, height: 120, borderRadius: 60, transform: `scale(${clamp(trk, 0, 1.2)})`,
        background: 'rgba(30,30,32,0.92)', boxShadow: '0 30px 80px rgba(0,0,0,0.5), inset 0 0 0 1.5px rgba(255,255,255,0.12)'}}>
        <div style={{position: 'absolute', left: 60, right: 60, top: 58, height: 4, borderRadius: 2, background: 'rgba(255,255,255,0.18)'}} />
        {Array.from({length: KN}, (_, i) => {
          const a = spring(t, W9.no2 - 3 + 1.2 * i, 13, 0.7);
          const t0 = W9.keyframes + 1.6 * i, pop = p01(t, t0, t0 + 2.2), gone = p01(t, t0 + 2.2, t0 + 6);
          const s2 = clamp(a, 0, 1.15) * (1 + 0.35 * Math.sin(Math.PI * pop)) * (1 - eInOut(gone));
          if (s2 <= 0.001) return null;
          return <div key={i} style={{position: 'absolute', left: 80 + i * 126 - 20, top: 60 - 20, width: 40, height: 40, background: i % 2 ? CORANGE : '#f0ede6', borderRadius: 4, transform: `rotate(45deg) scale(${s2})`, boxShadow: '0 4px 14px rgba(0,0,0,0.4)'}} />;
        })}
      </div>}
    </AbsoluteFill>
  );
};

// ================================================================ S09–S11 v2 (F43/F44): macOS-Dock + Instagram-Handy
// S09: bd11-Swipe (L0125) vom Claude-Fenster auf das echte macOS-Dock (echte App-Icons aus /Applications, Glas wie bd1-I).
//      „No After Effects": Dock bremst auf After Effects, Tooltip. „no keyframes": Zeiger zieht das Icon aus dem Dock,
//      „Entfernen", Poof, die Luecke schliesst sich.  S10 „Just Claude.": Claude rutscht in die Mitte, Vergroesserung,
//      Tooltip, Start-Huepfer.  S11 „Follow": Ringe aus dem Claude-Icon, das Handy fliegt gross und schief rein wie im
//      Duolingo-Nachbau (gemessene PnP-Posen phone3d.json, 3D-Koerper), Instagram-Profil 1:1 nachgebaut; Profilbild,
//      Follow/Message und Tabs heben sich in 3D aus dem Screen, Follow wird gedrueckt -> Following, 0 -> 1 Follower.
const W10 = {just: 513.5, claude: 522.4, follow: 539.2, and: 554.3, brk: 561.5, step: 579.5, by: 590.3, step2: 596.3};
const CUT9 = W9.no - 1;
const DOCKI = ['Finder', 'Safari', 'Messages', 'Mail', 'Photos', 'Calendar', 'Notes', 'Music', 'Figma', 'Blender', 'AE', 'Claude', 'SystemSettings', '|', 'Trash'];
const IAE = DOCKI.indexOf('AE'), ICL = DOCKI.indexOf('Claude');
const IS9 = 200, GAP9 = 30, DY = 700;
const GRAB = W9.no2 - 1, REL = 495, P0 = W10.follow - 3;
const AeIcon: React.FC<{s: number}> = ({s}) => { const q = s * 0.805;
  return <div style={{width: s, height: s, display: 'flex', alignItems: 'center', justifyContent: 'center'}}>
    <div style={{width: q, height: q, borderRadius: q * 0.225, background: 'linear-gradient(180deg, #0a0a6e 0%, #00005b 60%, #00004a 100%)',
      boxShadow: `0 ${q * 0.02}px ${q * 0.05}px rgba(0,0,0,0.35), inset 0 0 0 ${q * 0.012}px rgba(153,153,255,0.28)`, display: 'flex', alignItems: 'center', justifyContent: 'center',
      fontFamily: SF, fontWeight: 700, fontSize: q * 0.46, letterSpacing: -q * 0.01, color: '#9999ff'}}>Ae</div></div>; };
const DIcon: React.FC<{k: string; s: number}> = ({k, s}) => k === 'AE' ? <AeIcon s={s} /> :
  <Img src={staticFile(`motion-showvideo/dock/${k}.png`)} style={{width: s, height: s, display: 'block', filter: 'drop-shadow(0 6px 10px rgba(0,0,30,0.25))'}} />;
const Tip9: React.FC<{x: number; y: number; text: string; k: number}> = ({x, y, text, k}) => k <= 0.01 ? null : (
  <div style={{position: 'absolute', left: x, top: y, transform: `translate(-50%, -100%) scale(${k})`, transformOrigin: '50% 100%', opacity: clamp(k * 2)}}>
    <div style={{padding: '18px 36px 20px', borderRadius: 26, background: 'linear-gradient(180deg, rgb(72,69,79), rgb(46,44,51))', border: '3px solid rgb(124,123,138)',
      fontFamily: SF, fontSize: 50, color: '#fff', whiteSpace: 'nowrap', boxShadow: '0 6px 18px rgba(0,0,0,0.55)'}}>{text}</div>
    <div style={{position: 'absolute', left: '50%', bottom: -15, width: 30, height: 30, marginLeft: -15, transform: 'rotate(45deg)', background: 'rgb(46,44,51)', borderRight: '3px solid rgb(124,123,138)', borderBottom: '3px solid rgb(124,123,138)'}} />
  </div>);
const Cursor9: React.FC<{x: number; y: number; s?: number}> = ({x, y, s = 1}) => (
  <svg width={62 * s} height={86 * s} viewBox="0 0 27 37" style={{position: 'absolute', left: x - 2 * s, top: y - 2 * s}}>
    <path d="M2 2v28l7-7 5 11 5-2-5-10h10z" fill="#000" stroke="#fff" strokeWidth={2} strokeLinejoin="round" /></svg>);
const dockLayout = (t: number) => {
  const rem = spring(t, REL + 1, 10, 0.82);
  const mag = eInOut(p01(t, W10.just - 3, W10.just + 7));
  const sc = DOCKI.map((_, i) => (i === IAE ? 1 : 1 + 0.36 * mag * Math.exp(-Math.pow((i - ICL) / 1.25, 2))));
  const ws = DOCKI.map((k, i) => (k === '|' ? 44 : (IS9 * sc[i] + GAP9) * (i === IAE ? 1 - clamp(rem, 0, 1.2) : 1)));
  const tot = ws.reduce((a, b) => a + b, 0);
  let x = -tot / 2; const cx = ws.map((w) => { const c = x + w / 2; x += w; return c; });
  return {sc, cx, tot, rem};
};
// Kamera-Fokus (Dock-Koordinate, die auf Bildschirm-x 960 liegt)
const dockFocus = (t: number, L: ReturnType<typeof dockLayout>) => lerp(L.cx[IAE], L.cx[ICL], eInOut(p01(t, REL - 2, REL + 12)));
// F53: die gemessenen PnP-Posen wackeln ab u 147 (Messrauschen + Lande-Wackler) -> ab u 138 mit Gauss sigma 4 glaetten (Rand gespiegelt fest)
const PoseK = (() => { const R0 = (PHONE3D as any).poses as Record<string, number[]>; const ks = Object.keys(R0).map(Number).sort((a, b) => a - b);
  const P: Record<string, number[]> = {}; const SIG = 4, U0 = 138, U1 = 168;
  ks.forEach((k) => { if (k < U0 || k > U1) { P[String(k)] = R0[String(k)]; return; }
    let w = 0; const acc = R0[String(k)].map(() => 0);
    for (let d = -12; d <= 12; d++) { const kk = Math.min(U1, Math.max(U0 - 3, k + d)); const g = Math.exp(-(d * d) / (2 * SIG * SIG)); w += g; R0[String(kk)].forEach((v, j) => (acc[j] += g * v)); }
    const sm = acc.map((v) => v / w), blend = Math.min(1, (k - U0) / 4); P[String(k)] = R0[String(k)].map((v, j) => v + (sm[j] - v) * blend); });
  return {P, ks}; })();
const poseRaw = (u: number) => { const {P, ks} = PoseK; const uu = clamp(u, ks[0], ks[ks.length - 1]); let i = 0; while (i < ks.length - 2 && ks[i + 1] < uu) i++;
  const a = P[String(ks[i])], b = P[String(ks[i + 1])], f = (uu - ks[i]) / (ks[i + 1] - ks[i]); return a.map((v, j) => v + (b[j] - v) * f); };
// nach u=168 (vor dem Whip des Originals) dreht das Handy mit der Restgeschwindigkeit langsam weiter (L0128), abklingend
const phonePose = (u: number) => { if (u <= 168) return poseRaw(u); const a = poseRaw(168), v0 = poseRaw(165), tau = 16, e = tau * (1 - Math.exp(-(u - 168) / tau));
  return a.map((q, j) => q + ((q - v0[j]) / 3) * e * (j < 3 ? 0.3 : 0.35)); };
const rod = ([x, y, z]: number[]) => { const th = Math.hypot(x, y, z) || 1e-9, kx = x / th, ky = y / th, kz = z / th, c = Math.cos(th), s2 = Math.sin(th), v = 1 - c;
  return [[c + kx * kx * v, kx * ky * v - kz * s2, kx * kz * v + ky * s2], [ky * kx * v + kz * s2, c + ky * ky * v, ky * kz * v - kx * s2], [kz * kx * v - ky * s2, kz * ky * v + kx * s2, c + kz * kz * v]]; };
const PFL = (PHONE3D as any).fl as number, PW = 470, PH = 1000, PD = 72;
const homRect = (w: number, h: number, q: number[][]) => {
  const [[x0, y0], [x1, y1], [x2, y2], [x3, y3]] = q;
  const dx1 = x1 - x2, dx2 = x3 - x2, dy1 = y1 - y2, dy2 = y3 - y2, sx = x0 - x1 + x2 - x3, sy = y0 - y1 + y2 - y3;
  const den = dx1 * dy2 - dx2 * dy1, g = (sx * dy2 - dx2 * sy) / den, hh = (dx1 * sy - sx * dy1) / den;
  const a = x1 - x0 + g * x1, b = x3 - x0 + hh * x3, d = y1 - y0 + g * y1, e = y3 - y0 + hh * y3;
  const m = [a / w, d / w, 0, g / w, b / h, e / h, 0, hh / h, 0, 0, 1, 0, x0, y0, 0, 1];
  return `matrix3d(${m.map((v) => v.toFixed(9)).join(',')})`;
};
// ---- Instagram-Profil 1:1 (Koordinaten = Screenshot 920x2000)
const IGB = '#0c0f14', IGF = SF;
const IgStatus: React.FC = () => (<>
  <div style={{position: 'absolute', left: 100, top: 50, fontFamily: IGF, fontWeight: 600, fontSize: 42, color: '#fff'}}>16:31</div>
  <svg width={34} height={36} viewBox="0 0 24 24" style={{position: 'absolute', left: 206, top: 57}} fill="none" stroke="#fff" strokeWidth={2.4} strokeLinecap="round"><path d="M6 17h12l-1.5-2V10a4.5 4.5 0 0 0-9 0v5zM10 20h4M3 3l18 18" /></svg>
  {[0, 1, 2, 3].map((i) => <div key={i} style={{position: 'absolute', left: 660 + i * 12, top: 83 - 6 - i * 5, width: 8, height: 12 + i * 5, borderRadius: 2, background: i < 2 ? '#fff' : 'rgba(255,255,255,0.35)'}} />)}
  <svg width={44} height={34} viewBox="0 0 24 18" style={{position: 'absolute', left: 718, top: 56}}><path d="M12 16l-3-3.4a4.5 4.5 0 0 1 6 0zM5.4 9.2a9.5 9.5 0 0 1 13.2 0l-2 2.2a6.6 6.6 0 0 0-9.2 0zM1.6 5.4a14.8 14.8 0 0 1 20.8 0l-2 2.2a12 12 0 0 0-16.8 0z" fill="#fff" /></svg>
  <div style={{position: 'absolute', left: 777, top: 58, width: 52, height: 32, borderRadius: 9, background: '#fff', fontFamily: IGF, fontWeight: 700, fontSize: 26, color: '#000', textAlign: 'center', lineHeight: '32px'}}>79</div>
  <div style={{position: 'absolute', left: 832, top: 68, width: 5, height: 12, borderRadius: 2, background: 'rgba(255,255,255,0.45)'}} />
</>);
const IgBtn: React.FC<{on: number}> = ({on}) => (
  <div style={{width: 417, height: 72, borderRadius: 16, background: on > 0.5 ? '#2b2f35' : '#4a5df6', display: 'flex', alignItems: 'center', justifyContent: 'center',
    fontFamily: IGF, fontWeight: 600, fontSize: 32, color: '#fff', gap: 12}}>{on > 0.5 ? <>Following<svg width={26} height={26} viewBox="0 0 24 24" fill="none" stroke="#fff" strokeWidth={2.6} strokeLinecap="round" strokeLinejoin="round"><path d="M5 9l7 7 7-7" /></svg></> : 'Follow'}</div>);
const IgMsg: React.FC = () => <div style={{width: 417, height: 72, borderRadius: 16, background: '#2b2f35', display: 'flex', alignItems: 'center', justifyContent: 'center', fontFamily: IGF, fontWeight: 600, fontSize: 32, color: '#fff'}}>Message</div>;
const IgAvatar: React.FC = () => (<div style={{position: 'relative', width: 198, height: 206}}>
  <Img src={staticFile('motion-showvideo/ig/avatar.png')} style={{position: 'absolute', left: 0, top: 0, width: 198, height: 198, borderRadius: 99}} />
  <div style={{position: 'absolute', left: 60, top: 167, width: 78, height: 41, borderRadius: 10, background: '#3897f0', border: `4px solid ${IGB}`, boxSizing: 'border-box',
    fontFamily: IGF, fontWeight: 600, fontSize: 21, color: '#fff', textAlign: 'center', lineHeight: '33px', letterSpacing: 0.5}}>NEW</div></div>);
const IgTab: React.FC<{i: number}> = ({i}) => (<svg width={60} height={60} viewBox="0 0 24 24" fill="none" stroke="#f8f9f9" strokeWidth={1.9} strokeLinejoin="round">
  {i === 0 && [0, 1, 2].flatMap((r) => [0, 1, 2].map((c) => <rect key={`${r}${c}`} x={3 + c * 6.4} y={3 + r * 6.4} width={4.8} height={4.8} rx={0.8} fill="#f8f9f9" stroke="none" />))}
  {i === 1 && <><rect x={3} y={3} width={18} height={18} rx={5} /><path d="M10 8.5v7l5.5-3.5z" /></>}
  {i === 2 && <><rect x={3} y={5} width={18} height={16} rx={4} /><circle cx={12} cy={11.5} r={3} /><path d="M7 21a5 5 0 0 1 10 0M9 5l1.5-2h3L15 5" /></>}
</svg>);
// Pop-Elemente: [Box im Screenshot, Start des Herausspringens (Design-Frame)]
const POPS9: {k: string; b: [number, number, number, number]; t0: number}[] = [
  {k: 'av', b: [36, 281, 198, 206], t0: P0 + 9}, {k: 'fol', b: [37, 657, 417, 72], t0: P0 + 11}, {k: 'msg', b: [466, 657, 417, 72], t0: P0 + 12.5},
  {k: 't0', b: [123, 778, 60, 60], t0: P0 + 14}, {k: 't1', b: [430, 778, 60, 60], t0: P0 + 15}, {k: 't2', b: [736, 778, 60, 60], t0: P0 + 16}];
const TAP = W10.and + 1;
const IgScreen: React.FC<{t: number}> = ({t}) => {
  const on = t >= TAP + 1 ? 1 : 0;
  const nF = on ? '1' : '0', lab = on ? 'follower' : 'followers';
  return <div style={{position: 'absolute', left: 0, top: 0, width: 920, height: 2000, background: IGB, fontFamily: IGF, color: '#fff'}}>
    <IgStatus />
    <svg width={44} height={56} viewBox="0 0 16 24" style={{position: 'absolute', left: 66, top: 172}} fill="none" stroke="#fff" strokeWidth={2.2} strokeLinecap="round" strokeLinejoin="round"><path d="M13 3L4 12l9 9" /></svg>
    <div style={{position: 'absolute', left: 166, top: 172, fontWeight: 700, fontSize: 46}}>t1mline</div>
    {on > 0 && <svg width={52} height={56} viewBox="0 0 24 24" style={{position: 'absolute', left: 684, top: 171, transform: `scale(${spring(t, TAP + 1, 14, 0.6)})`}} fill="none" stroke="#fff" strokeWidth={1.9} strokeLinejoin="round"><path d="M6 17h12l-1.6-2.2V10a4.4 4.4 0 0 0-8.8 0v4.8zM10 20.5h4" /></svg>}
    {[0, 1, 2].map((i) => <div key={i} style={{position: 'absolute', left: 815 + i * 16, top: 195, width: 7, height: 7, borderRadius: 4, background: '#fff'}} />)}
    <div style={{position: 'absolute', left: 283, top: 296, fontWeight: 600, fontSize: 33}}>Nutzer</div>
    {([[283, '1', 'post'], [448, nF, lab], [679, '11', 'following']] as [number, string, string][]).map(([x, n, l], i) => (
      <React.Fragment key={i}><div style={{position: 'absolute', left: x, top: 362, fontWeight: 600, fontSize: 36, transform: i === 1 && on ? `translateY(${-30 * (1 - eOutCubic(p01(t, TAP + 1, TAP + 6)))}px)` : undefined, opacity: i === 1 && on ? p01(t, TAP + 1, TAP + 4) : 1}}>{n}</div>
        <div style={{position: 'absolute', left: x, top: 404, fontSize: 33}}>{l}</div></React.Fragment>))}
    <div style={{position: 'absolute', left: 37, top: 504, fontSize: 32, color: '#a8a8a8'}}>Digital creator</div>
    <div style={{position: 'absolute', left: 37, top: 545, fontSize: 32}}>I build cool stuff with Ai <span style={{fontFamily: 'Apple Color Emoji'}}>💸</span></div>
    <div style={{position: 'absolute', left: 37, top: 586, fontSize: 32}}><span style={{fontFamily: 'Apple Color Emoji'}}>📩</span> t1mline@outlook.com</div>
    <div style={{position: 'absolute', left: 80, top: 853, width: 146, height: 4, background: '#fff'}} />
    <Img src={staticFile('motion-showvideo/ig/thumb.png')} style={{position: 'absolute', left: 0, top: 861, width: 305, height: 406}} />
  </div>;
};
const popInner = (k: string, t: number) => k === 'av' ? <IgAvatar /> : k === 'fol' ? <IgBtn on={t >= TAP + 1 ? 1 : 0} /> : k === 'msg' ? <IgMsg /> : <IgTab i={Number(k[1])} />;
const PhoneIG: React.FC<{t: number}> = ({t}) => {
  const u = 131 + (t - P0);
  if (u < 131) return null;
  const v = phonePose(u), Rm = rod(v.slice(0, 3));
  // Bildausschnitt: nach dem Duolingo-Einflug faehrt das Handy naeher ran (z x0,5) und der Profilkopf (Modell 235/300)
  // wandert in die Bildmitte, damit Profil + Buttons lesbar sind; der Einflug selbst bleibt die gemessene Bahn.
  const fr = eInOut(p01(u, 133, 152)), kz = lerp(1, 0.44, fr);
  const tv = v.slice(3).map((q) => q * kz);
  { const a = [235, 300, 0], c = [0, 1, 2].map((i) => Rm[i][0] * a[0] + Rm[i][1] * a[1] + Rm[i][2] * a[2] + tv[i]);
    const wx = ((1010 - 960) * c[2]) / PFL, wy = ((560 - 540) * c[2]) / PFL; tv[0] += (wx - c[0]) * fr; tv[1] += (wy - c[1]) * fr; }
  const proj = (x: number, y: number, z: number) => { const c = [0, 1, 2].map((i) => Rm[i][0] * x + Rm[i][1] * y + Rm[i][2] * z + tv[i]); return [960 + (PFL * c[0]) / c[2], 540 + (PFL * c[1]) / c[2]]; };
  const quad = (x0: number, y0: number, x1: number, y1: number, z: number) => [proj(x0, y0, z), proj(x1, y0, z), proj(x1, y1, z), proj(x0, y1, z)];
  const o = clamp((u - 131.5) / 3.5), bl = u < 139 ? lerp(22, 0, p01(u, 132, 139)) : 0;
  const SX = 13, SY = 17.5, K = 444 / 920;            // Screen-Ursprung + Massstab (Modell-px pro Screenshot-px)
  const m2 = (x: number, y: number) => [SX + x * K, SY + y * K];
  const tapK = Math.sin(Math.PI * p01(t, TAP - 2, TAP + 4));
  return (
    <AbsoluteFill style={{opacity: o, filter: bl > 0.2 ? `blur(${bl}px)` : undefined}}>
      <PhoneBody3D samples={[{R: Rm, t: tv, dx: 0, o: 1, look: {glass: 0, sideO: 1, backO: 1}}]} W={PW} H={PH} D={PD} R={58} fl={PFL} />
      {/* Vorderseite: Rahmen + Instagram-Screen */}
      <div style={{position: 'absolute', left: 0, top: 0, width: PW, height: PH, transformOrigin: '0 0', transform: homRect(PW, PH, quad(0, 0, PW, PH, 0))}}>
        <div style={{position: 'absolute', inset: 0, borderRadius: 58, background: '#050506', boxShadow: 'inset 0 0 0 2px #2c2d31'}} />
        <div style={{position: 'absolute', left: SX, top: 13, width: 444, height: 974, borderRadius: 47, overflow: 'hidden', background: IGB}}>
          <div style={{position: 'absolute', left: 0, top: SY - 13, width: 920, height: 2000, transform: `scale(${K})`, transformOrigin: '0 0'}}><IgScreen t={t} /></div>
          <div style={{position: 'absolute', left: 222 - 62 - SX, top: 19, width: 124, height: 36, borderRadius: 18, background: '#000'}} />
          <div style={{position: 'absolute', inset: 0, background: 'linear-gradient(125deg, rgba(255,255,255,0.10) 0%, rgba(255,255,255,0.02) 35%, rgba(255,255,255,0) 60%)'}} />
        </div>
      </div>
      {/* Elemente heben sich in 3D aus dem Screen (Schatten auf dem Screen, Element auf Hoehe z) */}
      {POPS9.map(({k, b, t0}) => {
        let L = t < t0 ? 0 : spring(t, t0, 11, 0.6);
        if (k === 'fol') L = L * (1 - 0.8 * tapK);
        const z = -42 * L, g = 1 + 0.05 * clamp(L);
        const [x0, y0] = m2(b[0], b[1]), [x1, y1] = m2(b[0] + b[2], b[1] + b[3]);
        const cx = (x0 + x1) / 2, cy = (y0 + y1) / 2, hw = ((x1 - x0) / 2) * g, hh = ((y1 - y0) / 2) * g;
        const shQ = quad(cx - hw, cy - hh + 10 * L, cx + hw, cy + hh + 10 * L, 0);
        return <React.Fragment key={k}>
          {L > 0.01 && <div style={{position: 'absolute', left: 0, top: 0, width: b[2], height: b[3], transformOrigin: '0 0', transform: homRect(b[2], b[3], shQ)}}>
            <div style={{position: 'absolute', inset: 0, borderRadius: k === 'av' ? 99 : 16, background: '#000', opacity: 0.6 * clamp(L), filter: `blur(${8 + 10 * clamp(L)}px)`}} /></div>}
          <div style={{position: 'absolute', left: 0, top: 0, width: b[2], height: b[3], transformOrigin: '0 0', transform: homRect(b[2], b[3], quad(cx - hw, cy - hh, cx + hw, cy + hh, z))}}>
            {popInner(k, t)}
            {k === 'fol' && t > TAP - 2 && t < TAP + 10 && <div style={{position: 'absolute', left: 208 - 110 * p01(t, TAP - 1, TAP + 8), top: 36 - 110 * p01(t, TAP - 1, TAP + 8), width: 220 * p01(t, TAP - 1, TAP + 8), height: 220 * p01(t, TAP - 1, TAP + 8),
              borderRadius: '50%', background: 'rgba(255,255,255,0.35)', opacity: 1 - p01(t, TAP + 2, TAP + 10)}} />}
          </div>
        </React.Fragment>;
      })}
    </AbsoluteFill>
  );
};
const S9Dock: React.FC<{t: number}> = ({t}) => {
  if (t < CUT9) return <AbsoluteFill style={{overflow: 'hidden', background: '#000', transform: `translateX(${outX(t, CUT9)}px) scale(${1 + (2 * Math.abs(outX(t, CUT9))) / 1920})`}}><S8Cr t={t} /></AbsoluteFill>;
  const L = dockLayout(t), F = dockFocus(t, L), dx = inX(t, CUT9);
  const z = 1 + 0.04 * p01(t, CUT9, P0) + 0.14 * eOutCubic(p01(t, W10.just - 3, W10.just + 12));
  const SXd = (c: number) => 960 + (c - F) + dx;
  // Ziehen des AE-Icons
  const cin = eInOut(p01(t, GRAB - 11, GRAB - 1));
  const drag = eInOut(p01(t, GRAB + 1, GRAB + 13));
  const aeX0 = SXd(L.cx[IAE]), aeY0 = DY + IS9 / 2 - IS9;
  const aeDX = 60 * drag, aeDY = -330 * drag;
  const gone = p01(t, REL, REL + 3);
  const curX = lerp(1350, aeX0 + 40, cin) + aeDX, curY = lerp(1150, aeY0 + 110, cin) + aeDY;
  const curO = t < REL + 4 ? 1 : 1 - p01(t, REL + 4, REL + 10);
  const bounce = t < W10.claude ? 0 : -95 * Math.abs(Math.sin((Math.PI * (t - W10.claude)) / 9)) * Math.exp(-(t - W10.claude) / 9);
  const ring = (i: number) => (t < P0 - 4 ? 0 : spring(t, P0 - 4 + 2.2 * i, 7.5, 0.86));
  const clX = SXd(L.cx[ICL]), clY = DY + IS9 / 2 - IS9 * L.sc[ICL] / 2 + bounce;
  const covered = ring(0) > 0.95;
  return (
    <AbsoluteFill style={{overflow: 'hidden', background: '#000'}}>
      {!covered && <AbsoluteFill style={{transformOrigin: '960px 640px', transform: `scale(${z})`}}>
        <AbsoluteFill style={{transform: `translateX(${0.3 * dx}px) scale(1.25)`}}><BgA f={t} /></AbsoluteFill>
        {/* Dock-Glas */}
        <div style={{position: 'absolute', left: SXd(-L.tot / 2) - 26, top: DY - IS9 / 2 - 26, width: L.tot + 52, height: IS9 + 52, borderRadius: 72,
          ...glass({r: 72, blur: 30, sat: 1.8, tint: 'linear-gradient(180deg, rgba(235,238,250,0.34), rgba(200,205,225,0.22))'}),
          boxShadow: '0 30px 70px rgba(0,0,40,0.3), inset 0 0 0 1.5px rgba(255,255,255,0.45), inset 0 2px 1px rgba(255,255,255,0.7)'}} />
        {DOCKI.map((k, i) => {
          if (k === '|') return <div key={i} style={{position: 'absolute', left: SXd(L.cx[i]) - 2, top: DY - IS9 / 2 + 20, width: 4, height: IS9 - 40, borderRadius: 2, background: 'rgba(255,255,255,0.35)'}} />;
          const s2 = IS9 * L.sc[i];
          if (i === IAE) {
            if (gone >= 1) return null;
            return <div key={i} style={{position: 'absolute', left: aeX0 - IS9 / 2 + aeDX, top: aeY0 + aeDY, width: IS9, height: IS9, opacity: (drag > 0 ? 0.85 : 1) * (1 - gone),
              transform: `scale(${(1 + 0.08 * drag) * (1 - 0.4 * gone)})`}}><DIcon k={k} s={IS9} /></div>;
          }
          return <div key={i} style={{position: 'absolute', left: SXd(L.cx[i]) - s2 / 2, top: DY + IS9 / 2 - s2 + (i === ICL ? bounce : 0), width: s2, height: s2}}><DIcon k={k} s={s2} /></div>;
        })}
        {/* laufende Apps */}
        {[0, ICL].map((i) => <div key={i} style={{position: 'absolute', left: SXd(L.cx[i]) - 6, top: DY + IS9 / 2 + 10, width: 12, height: 12, borderRadius: 6, background: 'rgba(255,255,255,0.85)', opacity: i === ICL ? p01(t, W10.claude + 10, W10.claude + 14) : 1}} />)}
        {gone < 1 && <div style={{position: 'absolute', left: SXd(L.cx[IAE]) - 6, top: DY + IS9 / 2 + 10, width: 12, height: 12, borderRadius: 6, background: 'rgba(255,255,255,0.85)', opacity: 1 - drag}} />}
        <Tip9 x={aeX0} y={aeY0 - 26} text="After Effects" k={spring(t, W9.after - 2, 12, 0.72) * (1 - p01(t, GRAB - 2, GRAB + 2))} />
        <Tip9 x={aeX0 + aeDX} y={aeY0 + aeDY - 26} text="Remove" k={(t > W9.keyframes - 2 ? spring(t, W9.keyframes - 2, 13, 0.7) : 0) * (1 - gone)} />
        <Tip9 x={clX} y={DY + IS9 / 2 - IS9 * L.sc[ICL] - 26 + bounce * 0.3} text="Claude" k={t > W10.just ? spring(t, W10.just, 12, 0.72) : 0} />
        {/* Poof */}
        {t >= REL && t < REL + 14 && [0, 1, 2, 3, 4, 5, 6].map((i) => { const q = p01(t, REL, REL + 12), an = i * 0.9 + 0.4, rr = 30 + 120 * eOutCubic(q);
          return <div key={i} style={{position: 'absolute', left: aeX0 + aeDX + Math.cos(an) * rr * 0.7 - (40 + 50 * q), top: aeY0 + aeDY + IS9 / 2 + Math.sin(an) * rr * 0.6 - (40 + 50 * q),
            width: 2 * (40 + 50 * q), height: 2 * (40 + 50 * q), borderRadius: '50%', background: 'radial-gradient(circle, rgba(250,250,255,0.95), rgba(220,224,235,0.6) 55%, rgba(220,224,235,0) 72%)', opacity: 1 - q}} />; })}
        {curO > 0 && cin > 0 && <div style={{opacity: curO}}><Cursor9 x={curX} y={curY} /></div>}
      </AbsoluteFill>}
      {/* Ringe aus dem Claude-Icon (Duolingo S5), danach das Handy */}
      {t >= P0 - 4 && [0, 1, 2].map((i) => { const k2 = ring(i), Rf = [2300, 900, 640][i], col = ['#3a4ef0', '#4a5df6', '#6576ff'][i];
        const cx = lerp(z * (clX - 960) + 960, 960, clamp(k2)), cy = lerp(z * (clY - 640) + 640, 560, clamp(k2)), r = Rf * k2 * (1 + 0.0015 * Math.max(0, t - P0));
        return <div key={i} style={{position: 'absolute', left: cx - r, top: cy - r, width: 2 * r, height: 2 * r, borderRadius: '50%', background: col, boxShadow: i ? '0 0 80px rgba(0,0,40,0.25)' : undefined}} />; })}
      <PhoneIG t={t} />
    </AbsoluteFill>
  );
};

// ================================================================ S09/S10 v3 (F46): Dock wie bd11 Szene D (f383–405, tracks_D.json)
// Bewegung 1:1 aus dem abgenommenen bd11-Nachbau: Dock kommt mit Tempo von rechts und bremst (Anker = Messages-x aus dem
// Track), der Zeiger gleitet ueber Messages -> Maps -> Mail -> Ae (Zeiger-Track), die Vergroesserung folgt dem Zeiger
// (Breiten 188..256 px, Gauss sigma 410 an die Track-Breiten angepasst), heller bd11-Tooltip. Material eigen: echte Mac-Icons,
// eigenes Wallpaper. Danach unsere Geschichte: Ae rausziehen -> Remove -> Poof, Claude rutscht unter den Zeiger, Klick, Huepfer.
const trD = (k: string, f: number, n?: string): number[] => interp11(n ? (TD11 as any)[k][n] : (TD11 as any)[k], f);
const DK = ['Finder', 'Safari', 'Messages', 'Maps', 'Mail', 'AE', 'Claude', 'Photos', 'Calendar', 'Notes', 'Music', 'Figma', 'Blender', 'SystemSettings', 'Trash'];
const DK_MES = 2, DK_AE = 5, DK_CL = 6, DGAP = 25, DW0 = 188, DWA = 68, DSIG = 410, DBOT = 706;
const dF = (t: number) => 383 + (t - CUT9);
const dAnchor = (t: number) => { const f = dF(t); return f <= 405 ? trD('ic', f, 'mes')[0] : 218 - 14 * (1 - Math.exp(-(f - 405) / 7)) - 0.25 * (f - 405); };
const dDrag = (t: number) => eInOut(p01(t, GRAB + 1, GRAB + 13));
const dCursor = (t: number, aeX: number, clX: number): [number, number] => {
  const f = dF(t);
  if (f <= 405) { const c = trD('cur', f); return [c[0], c[1]]; }
  const g = eInOut(p01(t, CUT9 + 23, GRAB - 1)), d = dDrag(t);
  let x = lerp(978, aeX + 8, g) + 40 * d, y = lerp(583, 600, g) - 330 * d;
  const back = eInOut(p01(t, W10.just - 9, W10.just + 1));
  x = lerp(x, clX + 6, back); y = lerp(y, 596, back);
  return [x, y];
};
const dockModel = (t: number) => {
  const rem = t < REL + 1 ? 0 : clamp(spring(t, REL + 1, 10, 0.82), 0, 1.15);
  const k = DK.map((_, i) => (i === DK_AE ? 1 - rem : 1));
  const anc = dAnchor(t);
  const chain = (w: number[]) => { const c = new Array(DK.length).fill(0); c[DK_MES] = anc;
    for (let i = DK_MES + 1; i < DK.length; i++) c[i] = c[i - 1] + ((w[i - 1] * k[i - 1] + w[i] * k[i]) / 2 + DGAP * (k[i - 1] + k[i]) / 2);
    for (let i = DK_MES - 1; i >= 0; i--) c[i] = c[i + 1] - ((w[i + 1] * k[i + 1] + w[i] * k[i]) / 2 + DGAP);
    return c; };
  let w = DK.map(() => DW0), c = chain(w);
  // Zeiger braucht AE-/Claude-Position -> zweimal iterieren
  let cur: [number, number] = [978, 583];
  for (let it = 0; it < 3; it++) {
    cur = dCursor(t, c[DK_AE], c[DK_CL]);
    const amp = DWA * clamp((cur[1] - 300) / 160);
    w = c.map((cx) => DW0 + amp * Math.exp(-Math.pow((cx - cur[0]) / DSIG, 2)));
    c = chain(w);
  }
  return {c, w, cur, rem, anc};
};
const TipD: React.FC<{x: number; top: number; text: string; k: number}> = ({x, top, text, k}) => {
  if (k <= 0.01) return null;
  const g = document.createElement('canvas').getContext('2d')!; g.font = `400 47px ${SF}`;
  const tw = g.measureText(text).width + 88, th = 82, pw = 30, ph = 28;
  const d = `M13 0 H${tw - 13} Q${tw} 0 ${tw} 13 V${th - 13} Q${tw} ${th} ${tw - 13} ${th} H${tw / 2 + pw} C${tw / 2 + pw * 0.45} ${th} ${tw / 2 + pw * 0.2} ${th + ph * 0.9} ${tw / 2} ${th + ph} C${tw / 2 - pw * 0.2} ${th + ph * 0.9} ${tw / 2 - pw * 0.45} ${th} ${tw / 2 - pw} ${th} H13 Q0 ${th} 0 ${th - 13} V13 Q0 0 13 0 Z`;
  return <div style={{position: 'absolute', left: x - tw / 2, top, width: tw, height: th + ph, transformOrigin: '50% 100%', transform: `scale(${k})`, opacity: clamp(k * 2)}}>
    <svg width={tw} height={th + ph} style={{position: 'absolute', left: 0, top: 0}}><path d={d} fill="rgba(36,36,40,0.88)" stroke="rgba(255,255,255,0.16)" strokeWidth={1.5} /></svg>
    <div style={{position: 'absolute', left: 0, top: 0, width: tw, height: th, display: 'flex', alignItems: 'center', justifyContent: 'center', fontFamily: SF, fontSize: 47, color: 'rgba(255,255,255,0.95)', whiteSpace: 'nowrap'}}>{text}</div>
  </div>;
};
const CurD: React.FC<{x: number; y: number}> = ({x, y}) => (
  <svg width={41} height={57.4} viewBox="-4 -4 40 56" style={{position: 'absolute', left: x - 4.1, top: y - 5.6, overflow: 'visible'}}>
    <path d="M-0.4 -0.8 L-0.4 32.2 L7.3 25.6 L12.6 39.4 Q13.6 42.2 16.3 41.2 L19.8 39.7 Q22.1 38.7 21.1 36.2 L15.6 22.9 L23.8 22.6 Z" fill="#000" stroke="#fff" strokeWidth={6} strokeLinejoin="round" paintOrder="stroke" /></svg>);
const ICF = 1 / 0.805;   // macOS-Icon-PNG: Squircle = 80,5 % der Kachel
const DockIco: React.FC<{k: string; w: number}> = ({k, w}) => k === 'AE' ? <div style={{width: w * ICF, height: w * ICF, display: 'flex', alignItems: 'center', justifyContent: 'center'}}>
  <Img src={staticFile('motion-showvideo/dock/AE.png')} style={{width: w * 0.985, height: w * 0.985, borderRadius: w * 0.225, display: 'block', boxShadow: '0 3px 6px rgba(0,0,0,0.25)'}} /></div> :
  <Img src={staticFile(`motion-showvideo/dock/${k}.png`)} style={{width: w * ICF, height: w * ICF, display: 'block'}} />;
const S9DockB: React.FC<{t: number}> = ({t}) => {
  if (t < CUT9) return <AbsoluteFill style={{overflow: 'hidden', background: '#000', transform: `translateX(${outX(t, CUT9)}px) scale(${1 + (2 * Math.abs(outX(t, CUT9))) / 1920})`}}><S8Cr t={t} /></AbsoluteFill>;
  const f = dF(t), M = dockModel(t), d = dDrag(t), gone = p01(t, REL, REL + 3);
  // F52: Kamera faehrt in den geklickten Claude-Knopf (ease-in, kein Federn), aus ihm brechen die Ringe auf
  const z = (1 + 0.0012 * Math.max(0, f - 405) + 0.07 * eOutCubic(p01(t, W10.just - 3, W10.just + 14))) * (1 + 1.8 * Math.pow(p01(t, P0 - 9, P0 + 1.5), 3));
  const bounce = t < W10.claude ? 0 : -95 * Math.abs(Math.sin((Math.PI * (t - W10.claude)) / 9)) * Math.exp(-(t - W10.claude) / 9);
  const top = (i: number) => DBOT - M.w[i];
  const aeX = M.c[DK_AE] + 40 * d, aeT = top(DK_AE) - 330 * d;
  const LBL = ['Finder', 'Safari', 'Messages', 'Maps', 'Mail', 'After Effects', 'Claude'];
  // Tooltip: Eintritt nach bd11 LABEL(f), dann After Effects bis zum Greifen, Remove beim Ziehen, Claude ab „Just"
  const tipI = f < 383.5 ? 1 : f < 386.5 ? 2 : f < 390.5 ? 3 : f < 397.5 ? 4 : 5;
  const ring = (i: number) => (t < P0 - 4 ? 0 : spring(t, P0 - 4 + 2.2 * i, 7.5, 0.86));
  const clX = M.c[DK_CL], clY = top(DK_CL) + M.w[DK_CL] / 2 + bounce;
  const press = 1 - 0.1 * Math.sin(Math.PI * p01(t, W10.claude - 2, W10.claude + 1));
  return (
    <AbsoluteFill style={{overflow: 'hidden', background: '#2a1fa0'}}>
      {t < P0 + 1.5 && <AbsoluteFill style={{transformOrigin: `${M.cur[0]}px 600px`, transform: `scale(${z})`}}>
        <AbsoluteFill style={{transform: `translateX(${0.825 * (M.anc - 218)}px) scale(2.3)`, filter: 'hue-rotate(14deg) saturate(1.1)'}}><BgA f={t} /></AbsoluteFill>
        {/* Band: Glas wie bd11 (links = Messages-x − 685, oben 441,5, 339 hoch, r 125) */}
        {/* F50: echtes macOS-Dock (Nutzer-Screenshot): dunkles Rauchglas, duenner heller Rand, Radius ~24 % der Hoehe */}
        <div style={{position: 'absolute', left: M.c[0] - 94 - 34, top: 488, width: M.c[DK.length - 1] - M.c[0] + 188 + 68, height: 282, borderRadius: 68,
          ...glass({r: 68, blur: 30, sat: 1.4, tint: 'linear-gradient(180deg, rgba(58,58,66,0.62), rgba(40,40,48,0.66))'}),
          boxShadow: '0 20px 50px rgba(0,0,20,0.35), inset 0 0 0 1.5px rgba(255,255,255,0.22), inset 0 1.5px 0 rgba(255,255,255,0.18)'}} />
        <div style={{position: 'absolute', left: (M.c[DK.length - 2] + M.c[DK.length - 1]) / 2 - 1.5, top: 530, width: 3, height: 196, borderRadius: 2, background: 'rgba(255,255,255,0.28)'}} />
        <div style={{position: 'absolute', left: M.c[0] - 7, top: 747, width: 14, height: 14, borderRadius: 7, background: 'rgba(250,248,255,0.92)'}} />
        {DK.map((k, i) => {
          if (i === DK_AE) { if (gone >= 1) return null;
            const w = M.w[i]; return <div key={k} style={{position: 'absolute', left: aeX - (w * ICF) / 2, top: aeT - (w * (ICF - 1)) / 2, opacity: (d > 0.05 ? 0.88 : 1) * (1 - gone), transform: `scale(${1 - 0.4 * gone})`}}><DockIco k={k} w={w} /></div>; }
          const w = M.w[i], cx = M.c[i];
          if (cx + w < -60 || cx - w > 1980) return null;
          return <div key={k} style={{position: 'absolute', left: cx - (w * ICF) / 2, top: top(i) - (w * (ICF - 1)) / 2 + (i === DK_CL ? bounce : 0), transformOrigin: '50% 100%', transform: i === DK_CL ? `scale(${press})` : undefined}}><DockIco k={k} w={w} />
            {k === 'Messages' && <div style={{position: 'absolute', left: (w * ICF) / 2 + w * 0.3, top: (w * (ICF - 1)) / 2 - w * 0.08, width: w * 0.3, height: w * 0.3, borderRadius: w * 0.15, background: '#ff3b30', boxShadow: '0 2px 4px rgba(0,0,0,0.3)',
              fontFamily: SF, fontWeight: 500, fontSize: w * 0.19, color: '#fff', textAlign: 'center', lineHeight: `${w * 0.3}px`}}>3</div>}</div>;
        })}
        <div style={{position: 'absolute', left: clX - 7, top: 747, width: 14, height: 14, borderRadius: 7, background: 'rgba(250,248,255,0.92)', opacity: p01(t, W10.claude + 8, W10.claude + 12)}} />
        {t < GRAB - 1 && <TipD x={M.c[tipI]} top={top(tipI) - 146} text={LBL[tipI]} k={1} />}
        <TipD x={aeX} top={aeT - 146} text="Remove" k={(t > W9.keyframes - 2 ? spring(t, W9.keyframes - 2, 13, 0.7) : 0) * (1 - gone)} />
        <TipD x={clX} top={top(DK_CL) - 146 + bounce * 0.3} text="Claude" k={t > W10.just ? spring(t, W10.just, 12, 0.72) : 0} />
        {t >= REL && t < REL + 14 && [0, 1, 2, 3, 4, 5, 6].map((i) => { const q = p01(t, REL, REL + 12), an = i * 0.9 + 0.4, rr = 30 + 130 * eOutCubic(q), R0 = 45 + 55 * q;
          return <div key={i} style={{position: 'absolute', left: aeX + Math.cos(an) * rr * 0.7 - R0, top: aeT + 128 + Math.sin(an) * rr * 0.6 - R0, width: 2 * R0, height: 2 * R0, borderRadius: '50%',
            background: 'radial-gradient(circle, rgba(250,250,255,0.95), rgba(220,224,235,0.6) 55%, rgba(220,224,235,0) 72%)', opacity: 1 - q}} />; })}
        {t < P0 - 2 && <CurD x={M.cur[0]} y={M.cur[1]} />}
      </AbsoluteFill>}
      {t >= P0 - 5 && <AbsoluteFill style={{transformOrigin: '960px 250px', transform: `scale(${1.3 + 0.0025 * Math.max(0, t - P0)})`}}>
        <RingsLineEm t={t} from={[960 + (M.cur[0] + (clX - M.cur[0]) * z - 960) / 1.3, 250 + (600 + (clY - 600) * z - 250) / 1.3]} />
        <PhoneEm t={t} /></AbsoluteFill>}
    </AbsoluteFill>
  );
};

// ================================================================ S11 v3 (F47/F48): Follow-Szene wie motionbyemile S5 (f131–190)
// Ablauf/Kurven 1:1 aus dem Duolingo-Nachbau (u = 131 + t − P0): Ringe decken das Bild und ziehen sich ums Handy zusammen
// (D-Tabelle), Handy fliegt auf der gemessenen PnP-Bahn ein (Groesse wie Original x1/0,82, F48 „zu nah"), Screen erst
// Milchglas, dann dunkler Diagonal-Wisch, die Elemente wachsen aus Punkten (popIn-Kurve, 2 f versetzt) und heben sich in 3D,
// Linie A zeichnet sich hinter dem Handy, Whip 170–189: Handy fliegt mit Echo raus, Linie laeuft in einen Punkt.
const EM_RINGS: [number, string][] = [[1, '#1c2680'], [0.782, '#3a4ef0'], [0.588, '#7d8cff'], [0.405, '#ffffff']];
const EM_D = (u: number) => 2 * etab(u, {132.5: 2850, 133: 2593, 134: 2356, 135: 2145, 136: 1930, 137: 1730, 138: 1535, 139: 1393, 140: 1271, 141: 1163, 142: 1070, 143: 985, 144: 908, 145: 838, 146: 774, 147: 718, 148: 664, 149: 616, 150: 574, 151: 532, 152: 496, 153: 462, 154: 430, 155: 402, 156: 376, 157: 352, 158: 329, 159: 309, 160: 290, 161: 273, 162: 257, 163: 243, 164: 230, 165: 219, 166: 208, 167: 190, 168: 140, 169: 0});
const EM_LINE = '#4a5df6';
const EM_KZ = 1;
const EM_POPT: Record<string, number> = {av: 136.5, fol: 138.5, msg: 140.5, t0: 142.5, t1: 144.5, t2: 146.5};
const emPopIn = (q: number) => etab(q, {'-2.5': 0.03, '-1.5': 0.06, '-0.5': 0.15, 0.5: 0.32, 1.5: 0.59, 2.5: 0.77, 3.5: 0.88, 4.5: 0.95, 5.5: 0.97, 6.5: 0.99, 7.5: 1} as any);
const TAP2 = P0 + 25;   // u 156 = „break"
const PhoneEm: React.FC<{t: number}> = ({t}) => {
  const u = 131 + (t - P0);
  if (u < 131.5) return null;
  // F54: Drehung um die Hochachse auf 45 %
  const v0 = phonePose(u), v = [v0[0], 0.45 * v0[1], v0[2], ...v0.slice(3)], Rm = rod(v.slice(0, 3)), tv = v.slice(3).map((q) => q * EM_KZ);
  const proj = (x: number, y: number, z: number) => { const c = [0, 1, 2].map((i) => Rm[i][0] * x + Rm[i][1] * y + Rm[i][2] * z + tv[i]); return [960 + (PFL * c[0]) / c[2], 540 + (PFL * c[1]) / c[2]]; };
  const quad = (x0: number, y0: number, x1: number, y1: number, z: number) => [proj(x0, y0, z), proj(x1, y0, z), proj(x1, y1, z), proj(x0, y1, z)];
  const o = etab(u, {131.5: 0, 132: 0.3, 133: 0.55, 134: 0.8, 135: 1}), bl = etab(u, {132: 22, 134: 12, 136: 5, 139: 0});
  const glassB = etab(u, {140: 1, 145: 0});
  const tau = etab(u, {136: 0.75, 137: 0.69, 138: 0.55, 139: 0.44, 140: 0.38, 141: 0.3, 142: 0.2, 143: 0.13, 144: 0.07, 145: 0.03, 146: 0});
  const gl = etab(u, {136: 242, 137: 237, 138: 234, 139: 230, 140: 225, 141: 218, 143: 214, 144: 206, 145: 181, 146: 163, 147: 155, 148: 142, 149: 140});
  const sw = p01(u, 141.5, 151.5), X = -20 + 140 * sw;   // Diagonal-Wisch von unten links
  const SX = 13, SY = 17.5, K = 444 / 920;
  const m2 = (x: number, y: number) => [SX + x * K, SY + y * K];
  const tapK = Math.sin(Math.PI * p01(t, TAP2 - 2, TAP2 + 4));
  return (
    <AbsoluteFill style={{opacity: o, filter: bl > 0.2 ? `blur(${bl}px)` : undefined}}>
      <PhoneBody3D samples={[{R: Rm, t: tv, dx: 0, o: 1, look: {glass: glassB, sideO: 0.55 + 0.45 * (1 - glassB), backO: clamp(1 - tau / 0.1)}}]} W={PW} H={PH} D={PD} R={58} fl={PFL} />
      <div style={{position: 'absolute', left: 0, top: 0, width: PW, height: PH, transformOrigin: '0 0', transform: homRect(PW, PH, quad(0, 0, PW, PH, 0))}}>
        <div style={{position: 'absolute', inset: 0, borderRadius: 58, background: '#050506', boxShadow: 'inset 0 0 0 2px #2c2d31', opacity: etab(u, {134: 0.5, 137: 0.6, 139: 0.85, 141: 1})}} />
        <div style={{position: 'absolute', left: SX, top: 13, width: 444, height: 974, borderRadius: 47, overflow: 'hidden', opacity: 1 - tau}}>
          <div style={{position: 'absolute', left: 0, top: SY - 13, width: 920, height: 2000, transform: `scale(${K})`, transformOrigin: '0 0'}}><IgScreen t={t - (TAP2 - TAP)} /></div>
          <div style={{position: 'absolute', left: 222 - 62 - SX, top: 19, width: 124, height: 36, borderRadius: 18, background: '#000'}} />
          {sw < 1 && <div style={{position: 'absolute', inset: 0, background: `linear-gradient(180deg, rgb(${gl + 4},${gl + 4},${gl + 6}), rgb(${gl - 6},${gl - 4},${gl}))`,
            WebkitMaskImage: `linear-gradient(45deg, transparent ${X}%, rgba(0,0,0,0.5) ${X + 8}%, #000 ${X + 16}%)`}} />}
          <div style={{position: 'absolute', inset: 0, background: 'linear-gradient(125deg, rgba(255,255,255,0.10) 0%, rgba(255,255,255,0.02) 35%, rgba(255,255,255,0) 60%)'}} />
        </div>
      </div>
      {POPS9.map(({k, b}) => {
        const q = u - EM_POPT[k];
        if (q <= -3) return null;
        const swell = k === 'fol' || k === 'msg' ? 1 + 0.16 * Math.sin(Math.PI * p01(u, EM_POPT[k] + 10, EM_POPT[k] + 24)) : 1;
        const sc = emPopIn(q) * swell;
        let L = clamp(emPopIn(q - 1.5));
        if (k === 'fol') L = L * (1 - 0.8 * tapK);
        const z = -55 * L;   // F54: weniger weit raus
        const [x0, y0] = m2(b[0], b[1]), [x1, y1] = m2(b[0] + b[2], b[1] + b[3]);
        const cx = (x0 + x1) / 2, cy = (y0 + y1) / 2, hw = ((x1 - x0) / 2) * sc, hh = ((y1 - y0) / 2) * sc;
        const shQ = quad(cx - hw, cy - hh + 10 * L, cx + hw, cy + hh + 10 * L, 0);
        return <React.Fragment key={k}>
          {L > 0.01 && <div style={{position: 'absolute', left: 0, top: 0, width: b[2], height: b[3], transformOrigin: '0 0', transform: homRect(b[2], b[3], shQ)}}>
            <div style={{position: 'absolute', inset: 0, borderRadius: k === 'av' ? 99 : 16, background: '#000', opacity: 0.55 * L, filter: `blur(${8 + 10 * L}px)`}} /></div>}
          {sc > 0.02 && <div style={{position: 'absolute', left: 0, top: 0, width: b[2], height: b[3], transformOrigin: '0 0', transform: homRect(b[2], b[3], quad(cx - hw, cy - hh, cx + hw, cy + hh, z)),
            opacity: clamp((q + 3) / 0.6)}}>
            <div style={{position: 'absolute', inset: 0, overflow: 'hidden', borderRadius: q < 3 ? '50%' : k === 'av' ? 99 : 16 * (1 - 0) }}>{popInner(k, t - (TAP2 - TAP))}</div>
            {k === 'fol' && t > TAP2 - 2 && t < TAP2 + 10 && <div style={{position: 'absolute', left: 208 - 110 * p01(t, TAP2 - 1, TAP2 + 8), top: 36 - 110 * p01(t, TAP2 - 1, TAP2 + 8), width: 220 * p01(t, TAP2 - 1, TAP2 + 8), height: 220 * p01(t, TAP2 - 1, TAP2 + 8),
              borderRadius: '50%', background: 'rgba(255,255,255,0.35)', opacity: 1 - p01(t, TAP2 + 2, TAP2 + 10)}} />}
          </div>}
        </React.Fragment>;
      })}
    </AbsoluteFill>
  );
};
const RingsLineEm: React.FC<{t: number; from: [number, number]}> = ({t, from}) => {
  const u = 131 + (t - P0);
  const pre = t < P0 + 1.5;
  const D = pre ? (t < P0 - 4 ? 0 : lerp(90, 5700, Math.pow(p01(t, P0 - 4, P0 + 1.5), 1.8))) : EM_D(u);
  const cx = pre ? lerp(from[0], 960, eInOut(p01(t, P0 - 5, P0 + 1.5))) : 960, cy = pre ? lerp(from[1], 540, eInOut(p01(t, P0 - 5, P0 + 1.5))) : 540;
  const headA = etab(u, {147: 0.004, 148: 0.013, 149: 0.035, 150: 0.062, 151: 0.089, 152: 0.124, 153: 0.156, 154: 0.194, 155: 0.236, 156: 0.284, 157: 0.336, 162: 0.631, 163: 0.688, 164: 0.744, 165: 0.801, 166: 0.858, 167: 0.913, 168: 0.965, 169: 1});
  const tailA = etab(u, {164: 0, 165: 0.012, 166: 0.028, 167: 0.052, 168: 0.087, 169: 0.135, 170: 0.18});
  const ax = etab(u, {147: 80, 148: 70, 149: 55, 150: 40, 151: 27, 152: 21, 153: 22, 154: 28, 155: 32, 156: 26, 157: 20.5, 158: 15.5, 159: 12, 160: 8, 161: 3.4, 162: 0, 164: -1.3, 166: -2.5, 168: -2.4, 169: -8, 170: -8});
  const ay = etab(u, {147: 99, 148: 80, 149: 70, 150: 65, 151: 55, 152: 46, 153: 40, 154: 34, 155: 27, 156: 21.5, 157: 18, 158: 14, 159: 11, 160: 7, 161: 2, 162: -2, 164: -2.2, 166: -3.6, 168: -1.8, 169: -8, 170: -8});
  const uw = Math.min(u, 189);
  const pan = etab(uw, {168: 1228, 169: 1224, 170: 1203, 171: 1155, 172: 1072, 173: 898, 174: 639, 175: 400, 176: 226, 177: 100, 178: 0, 180: -140, 182: -253, 184: -315, 186: -360, 188: -400, 189: -419});
  const hx = etab(uw, {168: 772, 172: 900, 173: 1000, 174: 1150, 175: 1320, 176: 1400, 178: 1440});
  const dyC = etab(uw, {170: 9, 171: 4, 173: 3, 174: 1, 176: 0.5, 178: 0, 180: 4, 182: 10, 183: 13, 185: 10, 187: 12, 188: 14, 189: 0});
  const lw = etab(uw, {170: 68, 171: 69, 173: 70, 175: 70, 177: 71, 180: 69, 182: 66});
  const tailW = etab(uw, {170: 0.136, 171: 0.184, 172: 0.23, 173: 0.3, 174: 0.36, 175: 0.395, 176: 0.449, 177: 0.513, 178: 0.58, 179: 0.644, 180: 0.7, 181: 0.753, 182: 0.802, 183: 0.847, 184: 0.886, 185: 0.917, 186: 0.944, 187: 0.965, 188: 0.981, 189: 0.992});
  const headW = uw <= 173 ? emFracAtX(hx) : etab(uw, {173: emFracAtX(1000), 174: 0.96, 175: 0.957, 176: 0.973, 177: 0.987, 178: 0.995, 180: 0.999, 181: 1});
  const breath = u > 189 ? 1 + 0.04 * Math.sin((u - 189) / 3) : 1;
  return <>
    {!pre && <AbsoluteFill style={{background: '#ffffff'}} />}
    {D > 1 && EM_RINGS.map(([fr, c], i) => <div key={i} style={{position: 'absolute', left: cx - (D * fr) / 2, top: cy - (D * fr) / 2, width: D * fr, height: D * fr, borderRadius: '50%', background: c}} />)}
    {u >= 147 && <EmStroke pts={emTrim(EM_LA as any, 0 * tailA, headA).map(([x, y]: number[]) => [x + ax, y + ay] as any)} w={65} taper={etab(u, {151: 0, 160: 220})} color={EM_LINE} />}
    {false && <div style={{position: 'absolute', inset: 0, transformOrigin: '1440px 533px', transform: `scale(${breath})`}}>
      <EmStroke pts={emTrim(EM_LW as any, tailW, headW).map(([x, y]: number[]) => [x + pan, y + dyC] as any)} w={lw} taper={etab(uw, {178: 220, 181: 0})} color={EM_LINE} /></div>}
  </>;
};

export const MotionShowvideo: React.FC = () => {
  const f0 = useCurrentFrame();
  const f = String((getInputProps() as any).vo ?? 'v4') === 'v4' ? warpF(f0) : f0;
  const v3 = String((getInputProps() as any).v3 ?? 'A');
  SPIN = v3 === 'A2'; SLOW = v3 === 'A4'; V4 = String((getInputProps() as any).v4 ?? 'A'); V5 = String((getInputProps() as any).v5 ?? 'A');
  let n = 1, render: (t: number) => React.ReactNode;
  if (f <= 96) {
    // Unter-Frames nach Geschwindigkeit: Blob-Wachstum, Morph, Push nach unten
    const fast = (f < 12) || (f >= M0 && f <= M0 + 12) || f >= 84;
    n = f < 2 ? 1 : fast ? (f >= 84 ? Math.min(24, Math.max(6, Math.ceil(bDisp(f) / 2.5))) : 10) : 1;
    render = (t) => <S1At t={t} />;
  } else if (f < (V3[v3] ? SA : SEAM3[0])) {
    n = Math.min(24, Math.max(1, Math.ceil(bDisp(f) / 2.5)));
    render = (t) => <S2At t={t} />;
  } else if (v3 === 'A' && V4 !== 'R' && V5 !== 'B' && f >= CUT9 - 13) {
    n = (f >= CUT9 - 5 && f <= CUT9 + 6) || (f >= REL - 1 && f <= REL + 6) || (f >= P0 - 4 && f <= P0 + 10) || (f >= TAP2 - 2 && f <= TAP2 + 4) ? 8 : (f >= P0 + 38 && f <= P0 + 50) ? 10 : 4;
    render = (t) => <S9DockB t={t} />;
  } else if (v3 === 'A' && V4 !== 'R' && V5 !== 'B' && f >= W8.out - 3) {
    n = (f <= W8.out + 12) || (f >= W8.in - 4 && f <= W8.in + 14) ? 8 : 4;
    render = (t) => <S8Cr t={t} />;
  } else if (v3 === 'A' && V4 !== 'R' && V5 !== 'B' && f >= CUT7 - 13) {
    n = (f >= CUT7 - 5 && f <= CUT7 + 6) ? 10 : (f >= W7.kinetic + 9 && f <= W7.type + 20) ? 8 : 4;
    render = (t) => <S7At t={t} />;
  } else if (v3 === 'A' && V4 !== 'R' && f >= H6[0]) {
    n = (f <= H6[1] + 2) || (f >= W6.transitions - 4 && f <= W6.transitions + 14) ? 8 : 4;
    render = (t) => <S6At t={t} />;
  } else if (v3 === 'A' && V4 !== 'R' && V5 === 'B' && f >= S5A) {
    n = (f >= CUT5 - 5 && f <= CUT5 + 6) ? 10 : (f >= W5.d3 - 3 && f <= W5.d3 + 10) ? 8 : 4;
    render = (t) => <S5Bt t={t} />;
  } else if (v3 === 'A' && V4 !== 'R' && f >= S5A) {
    n = (f <= IRIS[1] + 4) || (f >= W5.d3 && f <= W5.d3 + 16) ? 8 : 4;
    render = (t) => <S5At t={t} />;
  } else if (v3 === 'A' && f >= S4A) {
    n = f <= 290 ? 8 : 4;
    render = (t) => (V4 === 'R' ? <S4R t={t} /> : <S4At t={t} />);
  } else if (V3[v3]) {
    const C3 = V3[v3];
    n = SLOW ? ((f >= 120 && f <= 146) ? 6 : (f >= 192) ? 12 : 1) : (f <= 142) ? 16 : (f >= 156 && f <= 170) ? 6 : (f >= 192) ? 12 : 1;
    render = (t) => <C3 t={t} />;
  } else if (f <= SEAM3[1]) {
    n = 18;
    render = (t) => <S23At t={t} />;
    return (<AbsoluteFill style={{background: '#000'}}><Fonts /><Avg ts={shutterTs(f, n, 0.7)} render={render} /></AbsoluteFill>);
  } else {
    // Unter-Frames: Eindrehen, Sheet hochfahren, Tauchfahrt
    n = (f < 141) ? 8 : (f >= 157 && f <= 166) ? 10 : (f >= 192) ? 16 : 1;
    render = (t) => <S3At t={t} />;
  }
  return (
    <AbsoluteFill style={{background: '#000'}}>
      <Fonts />
      <Avg ts={shutterTs(f, n)} render={render} />
    </AbsoluteFill>
  );
};
