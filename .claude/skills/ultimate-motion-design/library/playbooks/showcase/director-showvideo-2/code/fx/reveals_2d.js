// [Bibliothek] 2D-Szenenwechsel aus Director Showvideo 2, herausgelöst aus scene8.js / scene11.js / scene12.js / scene13.js.
// Alle reine f(t) auf Canvas 2D, Koordinaten in 1920x1080 (env.scale wie im html-starter).

const cl = (x) => Math.max(0, Math.min(1, x));
const P = (t, a, d) => cl((t - a) / d);
export function sprZ(dt, z, om) { if (dt <= 0) return 0; const od = om * Math.sqrt(1 - z * z); return 1 - Math.exp(-z * om * dt) * (Math.cos(od * dt) + z * om / od * Math.sin(od * dt)); }

// 1) Pixel-Block-Auflösung (scene8.js, 26.30–26.62 s): alte Szene liegt als Kopie über der neuen, die schon läuft;
//    Blöcke 96 px werden in Zufallsreihenfolge ausgestanzt, Mitte (vertikal) etwas früher. Dauer TX = 0.32 s.
let BLK = null;
export function pixelDissolve(ctx, oldCanvas, drawNew, t, t0, { dur = 0.32, block = 96, scale = 1 } = {}) {
  if (!BLK || BLK.width !== oldCanvas.width) { BLK = document.createElement('canvas'); BLK.width = oldCanvas.width; BLK.height = oldCanvas.height; }
  const b = BLK.getContext('2d'); b.setTransform(1, 0, 0, 1, 0, 0); b.globalCompositeOperation = 'source-over'; b.clearRect(0, 0, BLK.width, BLK.height); b.drawImage(oldCanvas, 0, 0);
  drawNew(ctx);
  const u = P(t, t0, dur), bs = Math.round(block * scale), nx = Math.ceil(BLK.width / bs), ny = Math.ceil(BLK.height / bs);
  b.globalCompositeOperation = 'destination-out'; b.fillStyle = '#000';
  for (let y = 0; y < ny; y++) for (let x = 0; x < nx; x++) { const hs = Math.sin(x * 127.1 + y * 311.7) * 43758.5453, r = hs - Math.floor(hs); const th = 0.15 * (1 - Math.abs(y - ny / 2) / ny) + r * 0.85; if (u > th) b.fillRect(x * bs, y * bs, bs, bs); }
  ctx.save(); ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.drawImage(BLK, 0, 0); ctx.restore();
}

// 2) Kreis-Durchschlag aus einem Element der alten Szene (scene11.js, 35.64–36.04 s): Radius 2400 px * (1 - 2^(-10u)) über 0,4 s
//    (expo-out), roter Rand 18 px * (1-u). Die alte Szene wird auf eine Ebene gezeichnet und dort kreisförmig ausgestanzt,
//    die neue Szene liegt darunter. Mittelpunkt = das Element, aus dem es "durchschlägt" (hier das letzte Häkchen).
let A = null;
export function circleBreak(ctx, drawOld, t, t0, cx, cy, { dur = 0.4, rMax = 2400, ring = 18, ringColor = 'rgba(255,61,87,0.9)', scale = 1 } = {}) {
  const u = P(t, t0, dur); if (u >= 1) return;
  if (!A) { A = document.createElement('canvas'); A.width = ctx.canvas.width; A.height = ctx.canvas.height; }
  const a = A.getContext('2d'); a.setTransform(1, 0, 0, 1, 0, 0); a.globalCompositeOperation = 'source-over'; a.clearRect(0, 0, A.width, A.height);
  drawOld(a);
  const r = rMax * scale * (1 - Math.pow(2, -10 * u));
  a.setTransform(1, 0, 0, 1, 0, 0); a.globalCompositeOperation = 'destination-out'; a.beginPath(); a.arc(cx * scale, cy * scale, r, 0, 7); a.fill();
  a.globalCompositeOperation = 'source-over'; a.strokeStyle = ringColor; a.lineWidth = ring * scale * (1 - u); a.beginPath(); a.arc(cx * scale, cy * scale, r, 0, 7); a.stroke();
  ctx.save(); ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.drawImage(A, 0, 0); ctx.restore();
}

// 3) Farbfläche springt aus einem Knopf auf (scene12.js orange(), ab 44.56 s): Radius 26 + spr(dt, 0.62, 13) * 2300 px.
export function buttonFill(g, t, t0, x, y, color, { r0 = 26, rMax = 2300, z = 0.62, om = 13 } = {}) {
  const dt = t - t0; if (dt <= 0) return; const r = r0 + sprZ(dt, z, om) * rMax;
  g.save(); g.fillStyle = color; g.beginPath(); g.arc(x, y, r, 0, 7); g.fill(); g.restore();
}

// 4) Boden federt von unten ins Bild (scene13.js bg(): spr(t-T0, 0.5, 9), Oberkante 1080 -> FY 650) –
//    in 3D (scene3.js, F41): y = -1.6 * e^(-z om u)(cos + ...) mit z 0.45, om 8, Start 10.6 s.
export const floorY = (t, t0, { from = 1080, to = 650, z = 0.5, om = 9 } = {}) => from - (from - to) * sprZ(t - t0, z, om);

// 5) Rückspulen durch echte Frames dieses Videos (scene12.js): Player-Zeit vt = RW0 * (1 - eioCubic((t-RW0)/(RW1-RW0))),
//    RW0 43.4 -> RW1 44.5 s, 30 Standbilder mit 45 % Deckkraft; Sound: ein Tick pro Bildwechsel, min. 0,045 s Abstand (cues_full.py).
export const eioCubic = (u) => (u < 0.5 ? 4 * u * u * u : 1 - Math.pow(-2 * u + 2, 3) / 2);
export const rewindIndex = (t, RW0, RW1, n = 30) => Math.min(n - 1, Math.floor(eioCubic(P(t, RW0, RW1 - RW0)) * n));
