// [Bibliothek] Typo-Einstiege aus Director Showvideo 2 (html/hookreal.js, Zeilen 250–300), als eigenständiges Modul.
// Werte 1:1 aus dem abgenommenen Code. Benutzt in ALLEN Szenen des Videos (window.HookReal.typo).
// Fonts per configure() setzbar; im Original: Wörter = Helvetica Now Display Bold (kommerziell, nicht in der Bibliothek),
// Schlagwörter = Anton (OFL). Ersatz für Helvetica Now z. B. Inter Bold.
//
//   import * as Typo from './typo.js';  Typo.configure({ word: 'Inter', key: 'Anton', lead: 0.12 });
//   Typo.blurRise(ctx, t, wordStart, 'Nobody', x, y, 104, '#f4f1ea', -3, outTime);
//
// Alle Funktionen sind reine f(t): t0 = Sprechzeit aus words.json, out = Zeitpunkt des Ausstiegs (oder null).
// LEAD (F40, Nutzer: "die Wörter passen nie punktgenau aufs Voiceover"): Einblendung 0,12 s VOR dem Wort, damit es lesbar steht.

const cfg = { word: 'HelveticaNow', key: 'Anton', lead: 0.12, fps: 30, red: '#ff3d57', width: 1920, margin: 80 };
export function configure(o) { Object.assign(cfg, o); }
export const WD = (px) => `700 ${Math.round(px)}px ${cfg.word}`;
export const AN = (px) => `400 ${Math.round(px)}px ${cfg.key}`;
const FR = () => 1 / cfg.fps;
const cl = (x) => Math.max(0, Math.min(1, x));
const P = (t, a, d) => cl((t - a) / d);
const lerp = (a, b, u) => a + (b - a) * u;
const eo = (x) => 1 - Math.pow(1 - x, 3);
const H = (n) => { const x = Math.sin(n * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };   // Ersatz für Curves.hash (deterministisch)

// gedämpfte Feder (Sprungantwort 0 -> 1, schießt über und setzt sich); f = Frequenz Hz, z = Dämpfung
export function spr(dt, f = 2.4, z = 0.42) {
  if (dt <= 0) return 0; const w = 2 * Math.PI * f, wd = w * Math.sqrt(1 - z * z);
  return 1 - Math.exp(-z * w * dt) * (Math.cos(wd * dt) + (z / Math.sqrt(1 - z * z)) * Math.sin(wd * dt));
}
function shadow(ctx, size) { ctx.shadowColor = 'rgba(0,0,0,0.5)'; ctx.shadowBlur = size * 0.16; ctx.shadowOffsetY = size * 0.04; }
// Ausstieg: word-exit-rise-blur (beschleunigt nach oben, verschwimmt) – 0,2 s, quadratisch, -70 px, Blur bis 16 px
const exitK = (t, out) => (out == null ? 0 : Math.pow(P(t, out, 0.2), 2));

// blur-rise-word + Feder: steigt 36 px, Deckkraft 3 f, Blur 13->0 in 6 f, Skala federt 0.9 -> 1 (spr f 2.6, z 0.5)
export function blurRise(ctx, t, t0, text, x, y, size, color, rot, out) { t0 -= cfg.lead;
  const dt = t - t0; if (dt <= 0) return; const po = exitK(t, out); if (po >= 1) return;
  const sp = spr(dt, 2.6, 0.5), dy = (1 - sp) * 36 - po * 70, sc = lerp(0.9, 1, sp);
  ctx.save(); ctx.translate(x, y + dy); ctx.rotate(rot * Math.PI / 180); ctx.scale(sc, sc);
  ctx.globalAlpha = cl(dt / (3 * FR())) * (1 - po); const bl = 13 * (1 - cl(dt / (6 * FR()))) + 16 * po; ctx.filter = bl > 0.3 ? `blur(${bl.toFixed(1)}px)` : 'none';
  ctx.font = WD(size); ctx.textBaseline = 'alphabetic'; shadow(ctx, size); ctx.fillStyle = color; ctx.fillText(text, 0, 0); ctx.restore();
}
// letter-rise-overshoot: jeder Buchstabe startet 53-80 px tiefer, Feder f 2.9 z 0.38 (~34 % Überschwinger), Stagger 1,5 f
export function letterRise(ctx, t, t0, text, x, y, size, color, rot, out, font = WD, stag = 1.5 / cfg.fps) { t0 -= cfg.lead;
  if (t < t0) return; const po = exitK(t, out); if (po >= 1) return;
  ctx.save(); ctx.font = font(size); const ws = [...text].map((c) => ctx.measureText(c).width); const tw = ws.reduce((a, b) => a + b, 0); x = Math.min(x, cfg.width - cfg.margin - tw);
  ctx.translate(x, y - po * 70); ctx.rotate(rot * Math.PI / 180); ctx.textBaseline = 'alphabetic'; if (po > 0) ctx.filter = `blur(${(16 * po).toFixed(1)}px)`;
  let cx = 0; [...text].forEach((ch, i) => { const dt = t - t0 - i * stag; if (dt > 0) { const sp = spr(dt, 2.9, 0.38), from = 53 + H(i * 7 + t0) * 27; ctx.save(); ctx.translate(cx, (1 - sp) * from); ctx.globalAlpha = cl(dt / (2 * FR())) * (1 - po); shadow(ctx, size); ctx.fillStyle = color; ctx.fillText(ch, 0, 0); ctx.restore(); } cx += ws[i]; });
  ctx.restore(); return tw;
}
// headline-anton-defocus-land: startet 12 % zu groß, 14 px unscharf, 35 % deckend, setzt sich in 7 f (+ Feder f 2.2 z 0.55)
export function defocusLand(ctx, t, t0, text, x, y, size, color, rot, out) { t0 -= cfg.lead;
  const dt = t - t0; if (dt <= 0) return 0; const po = exitK(t, out); if (po >= 1) return 0;
  ctx.save(); ctx.font = AN(size); const tw = ctx.measureText(text).width; x = Math.min(x, cfg.width - cfg.margin - tw);
  const sp = spr(dt, 2.2, 0.55), sc = lerp(1.12, 1, sp), u = cl(dt / (7 * FR()));
  ctx.translate(x + tw / 2, y - po * 70); ctx.rotate(rot * Math.PI / 180); ctx.scale(sc, sc); ctx.translate(-tw / 2, 0);
  ctx.globalAlpha = lerp(0.35, 1, eo(u)) * (1 - po); const bl = 14 * (1 - eo(u)) + 16 * po; ctx.filter = bl > 0.3 ? `blur(${bl.toFixed(1)}px)` : 'none';
  ctx.textBaseline = 'alphabetic'; shadow(ctx, size); ctx.fillStyle = color; ctx.fillText(text, 0, 0); ctx.restore(); return tw;
}
// keyword-slide-diagonal-expo: 195 px von links unten (Steigung 0,075), Restfaktor 0,37 pro Frame, Blur 18 px * Rest
export function slideDiag(ctx, t, t0, text, x, y, size, color, rot, out) { t0 -= cfg.lead;
  const dt = t - t0; if (dt <= 0) return 0; const po = exitK(t, out); if (po >= 1) return 0;
  ctx.save(); ctx.font = AN(size); const tw = ctx.measureText(text).width; x = Math.min(x, cfg.width - cfg.margin - tw);
  const r = Math.pow(0.37, dt / FR()), dx = -195 * r, dy = 195 * 0.075 * r;
  ctx.translate(x + dx, y + dy - po * 70); ctx.rotate(rot * Math.PI / 180); ctx.globalAlpha = cl(dt / (2 * FR())) * (1 - po);
  const bl = 18 * r + 16 * po; ctx.filter = bl > 0.3 ? `blur(${bl.toFixed(1)}px)` : 'none';
  ctx.textBaseline = 'alphabetic'; shadow(ctx, size); ctx.fillStyle = color; ctx.fillText(text, 0, 0); ctx.restore(); return tw;
}
// strike-through-draw: zeichnet sich in 7 f Expo-out (1-2^-10u) leicht schräg (rot - 4°) mit rotem Glow durch
export function strike(ctx, t, t0, x, y, w, size, rot, out) {
  const u = cl((t - t0) / (7 * FR())); if (u <= 0) return; const po = exitK(t, out); if (po >= 1) return;
  const k = 1 - Math.pow(2, -10 * u);
  ctx.save(); ctx.translate(x - 14, y - size * 0.36 - po * 70); ctx.rotate((rot - 4) * Math.PI / 180); ctx.globalAlpha = 1 - po;
  ctx.shadowColor = 'rgba(255,61,87,0.8)'; ctx.shadowBlur = 22; ctx.fillStyle = cfg.red; ctx.beginPath(); ctx.roundRect(0, -size * 0.05, (w + 28) * k, size * 0.1, size * 0.05); ctx.fill(); ctx.restore();
}
// weicher Einstieg für Text in einer schnellen Kamera-Ankunft (scene3.js text3, F38): gleitet 240 px aus der Fahrtrichtung,
// easeOutCubic 0,75 s, Deckkraft smoothstep 0,45 s, Blur 12->0, Skala 0.94->1. NIE an die Welt hängen, solange die Kamera noch fährt.
export function softArrive(ctx, t, t0, text, x, y, size, color, rot, out, dir = 1) {
  const d = t - t0; if (d <= 0) return; const po = out == null ? 0 : Math.pow(P(t, out, 0.2), 2); if (po >= 1) return;
  const u = P(d, 0, 0.75), e = 1 - Math.pow(1 - u, 3), f = P(d, 0, 0.45), fe = f * f * (3 - 2 * f);
  ctx.save(); ctx.translate(x + dir * 240 * (1 - e), y - po * 70); ctx.rotate(rot * Math.PI / 180); const sc = 0.94 + 0.06 * e; ctx.scale(sc, sc);
  ctx.globalAlpha = fe * (1 - po); const bl = 12 * (1 - fe) + 16 * po; ctx.filter = bl > 0.3 ? `blur(${bl.toFixed(1)}px)` : 'none';
  ctx.font = WD(size); ctx.textBaseline = 'alphabetic'; ctx.shadowColor = 'rgba(0,0,0,0.5)'; ctx.shadowBlur = 19; ctx.shadowOffsetY = 5; ctx.fillStyle = color; ctx.fillText(text, 0, 0); ctx.restore();
}
