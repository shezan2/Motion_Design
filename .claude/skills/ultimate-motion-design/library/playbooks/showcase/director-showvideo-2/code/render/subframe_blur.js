// [Bibliothek] Unterbild-Bewegungsunschärfe IN der Seite (Muster aus Director Showvideo 2: scene2/3/8/10/11.js, office3d.js).
// Statt nur am Ende per tmix zu mitteln, rendert die Szene bei schnellen Fahrten NB Zustände über einen Bruchteil des Frames
// und mittelt sie laufend (Alpha 1/(i+1) = gleichgewichteter Mittelwert). Gilt für Bild UND weltverankerte Schrift (F34/L0090).
//
//   import { blurred } from './subframe_blur.js';
//   blurred(ctx, t, env, (c, ts) => frame(c, ts, env), { nb: on ? 6 : 1, shutter: 0.6 });
//
// Werte im abgenommenen Video (Shutter in Frames bei 30 fps):
//   Kamerafahrt/Orbit/Tilt/Bildschirm-Flug   nb 5–6, shutter 0.5–0.6
//   Swipe in voller Fahrt                    nb 24, shutter 1.0 (Schrift: 12 Kopien entlang der Bewegung)
//   Ankunft aus dem Swipe (erste 0,32 s)      nb 16, shutter 1.0
//   Ruhige Passagen                          nb 1 (kostet sonst Renderzeit)
// Zusätzlich lief das ganze Video mit 120 fps und ffmpeg tmix=frames=4 -> 30 fps (Brief + Log v01).
// Achtung: Canvas mittelt in 8 Bit; bei sehr vielen Unterbildern bandet es (L0053) -> nb nur so hoch wie nötig.

let SUB = null;
export function blurred(ctx, t, env, drawFn, { nb = 6, shutter = 0.6, fps = 30 } = {}) {
  if (nb <= 1) { drawFn(ctx, t); return; }
  if (!SUB || SUB.width !== env.width || SUB.height !== env.height) { SUB = document.createElement('canvas'); SUB.width = env.width; SUB.height = env.height; }
  const sc = SUB.getContext('2d');
  ctx.save();
  for (let i = 0; i < nb; i++) {
    sc.setTransform(1, 0, 0, 1, 0, 0); sc.globalAlpha = 1; sc.clearRect(0, 0, SUB.width, SUB.height);
    drawFn(sc, t - (i / nb) * shutter / fps);
    ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.globalAlpha = 1 / (i + 1); ctx.drawImage(SUB, 0, 0);
  }
  ctx.restore(); ctx.globalAlpha = 1;
}
// Schrift-Ebene, die mit einer horizontalen Fahrt rauswischt (scene2.js, Swipe): dx(t) Verschiebung, v Pixel pro Frame
export function smearLayer(ctx, layer, dx, vPerFrame, copies = 12) {
  ctx.save(); ctx.setTransform(1, 0, 0, 1, 0, 0);
  for (let i = 0; i < copies; i++) { ctx.globalAlpha = 1 / (i + 1); ctx.drawImage(layer, -dx + (i / copies) * vPerFrame, 0); }
  ctx.restore();
}
