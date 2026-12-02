// Scene 8 = CTA (Nutzer 09.11.): "comment director and I'll send it to you"
// Same paper world as scene 7: on "comment" the camera whips DOWN (vertical smear) to a comment thread lying under
// the 75/25 layout. "director" types into the composer, the send button is pressed, the comment posts up into the
// thread, the director account answers with the SKILL.md file and "Delivered" ticks in.
import { skillDoc } from './scene5.js';
const C = window.Curves;
const CREAM = '#efe6d6', CORAL = '#e4474f', TEAL = '#3fd3c0', TEALD = '#168f80', INK = '#2a211c', MUTE = '#8a7d70';
let B = {};
export function setupScene8(env) {
  const b = (id) => env.beat(id);
  B = { comment: b('w123_comment'), director: b('w124_director'), and: b('w125_and'), ill: b('w126_ill'), send: b('w127_send'),
        it: b('w128_it'), to: b('w129_to'), you: b('w130_you'),
        but: b('w131_but'), quick: b('w133_quick'), first: b('w136_first'), one: b('w137_one'), people: b('w139_people'),
        free: b('w143_free'), after: b('w144_after'), paid: b('w147_paid'), only2: b('w148_only') };
  // 09.11. tail "But be quick, only the first 100 people get it for free. After that, it's paid only."
  B.f0 = B.but + 0.04; B.f1 = B.after - 0.04;      // comment flood (accelerating), stops when the counter hits 0
  B.c0 = B.people; B.c1 = B.after - 0.04;          // counter 100 -> 0
  B.flip = B.paid - 0.12;                          // badge flips to PAID ONLY
  B.w0 = B.comment - 0.14;          // vertical whip starts
  B.press = B.and - 0.08;           // send button pressed
  B.post = B.press + 0.1;           // comment flies up into the thread
  B.reply = B.send - 0.02;          // director replies with the file
  B.deliv = B.to - 0.02;            // "Delivered"
}
export const scene8 = () => B;

const cl = (x) => Math.max(0, Math.min(1, x)), lerp = (a, b, k) => a + (b - a) * k;
const ocub = (u) => C.easeOutCubic(cl(u)), eio = (u) => C.easeInOutCubic(cl(u));
const settle = (u, tau = 0.07, w = 32) => (u <= 0 ? 0 : Math.exp(-u / tau) * Math.sin(u * w));
// ramp a + exponential brake b, normalised to 1 (same curve as the scene 6 dive)
const F = (u, a, b) => { if (u <= 0) return 0; const n = b * b / (a + b); return (b * (1 - Math.exp(-u / b)) - (a * b / (a + b)) * (1 - Math.exp(-u * (a + b) / (a * b)))) / n; };

export const GAP = 1180;            // the thread lies this far below the 75/25 layout
export function whipY(t) {          // camera offset (px) of the vertical whip, with a small spring past the target
  const u = t - B.w0; if (u <= 0) return 0;
  const over = 0.025 * Math.exp(-Math.max(0, u - 0.28) / 0.12) * Math.sin(Math.max(0, u - 0.28) * 14) * cl(u / 0.28);
  return GAP * (F(u, 0.09, 0.11) + over);
}
export const whipV = (t) => (whipY(t + 1 / 480) - whipY(t - 1 / 480)) * 240;   // px / s

// ---- the thread (frame coordinates of its own 1920 x 1080 view)
const CX = 960, W = 940, L = CX - W / 2;
const ROW1 = 400, ROW2 = 560, COMP = 870;     // posted comment, reply, composer
const TXT = 'director';

function avatar(g, x, y, r, kind) {
  g.save();
  if (kind === 'you') {
    g.fillStyle = TEAL; g.beginPath(); g.arc(x, y, r, 0, 7); g.fill();
    g.fillStyle = INK; g.beginPath(); g.arc(x, y - r * 0.22, r * 0.32, 0, 7); g.fill();
    g.beginPath(); g.ellipse(x, y + r * 0.55, r * 0.55, r * 0.35, 0, Math.PI, 0); g.fill();
  } else {
    g.fillStyle = CORAL; g.beginPath(); g.arc(x, y, r, 0, 7); g.fill();
    g.strokeStyle = '#fff'; g.lineWidth = r * 0.13; g.lineCap = 'round';
    for (let k = 0; k < 6; k++) { const a = k / 6 * Math.PI; g.beginPath(); g.moveTo(x - Math.cos(a) * r * 0.5, y - Math.sin(a) * r * 0.5); g.lineTo(x + Math.cos(a) * r * 0.5, y + Math.sin(a) * r * 0.5); g.stroke(); }
  }
  g.restore();
}
function typedN(t) { const u = t - (B.director - 0.05); return u <= 0 ? 0 : Math.min(TXT.length, Math.ceil(TXT.length * u / 0.3)); }

function composer(g, t) {
  const posted = t >= B.post;
  const y = COMP, h = 120;
  g.save();
  g.shadowColor = 'rgba(60,40,20,0.18)'; g.shadowBlur = 40; g.shadowOffsetY = 14;
  g.fillStyle = '#fbf7ef'; g.beginPath(); g.roundRect(L, y - h / 2, W, h, h / 2); g.fill();
  g.restore();
  avatar(g, L + 70, y, 38, 'you');
  const n = posted ? 0 : typedN(t);
  g.font = '600 52px "InterSB"'; g.textAlign = 'left'; g.textBaseline = 'middle';
  if (n === 0) { g.fillStyle = 'rgba(42,33,28,0.35)'; g.fillText('Add a comment…', L + 132, y + 2); }
  else { g.fillStyle = INK; g.fillText(TXT.slice(0, n), L + 132, y + 2); }
  const cx = L + 132 + (n ? g.measureText(TXT.slice(0, n)).width : 0) + 6;
  const typing = t > B.director - 0.05 && t < B.director + 0.35;
  if (t > B.comment && !posted && (typing || Math.floor(t * 3.2) % 2 === 0)) { g.fillStyle = CORAL; g.fillRect(cx, y - 30, 4, 60); }
  // send button: appears with the first letter, pressed on "and"
  const on = ocub((t - B.director) / 0.15);
  const pu = t - B.press, ps = pu < 0 ? 1 : pu < 0.06 ? lerp(1, 0.82, ocub(pu / 0.06)) : 1 - 0.18 * Math.exp(-(pu - 0.06) / 0.05) + 0.05 * settle(pu - 0.06);
  const bx = L + W - 66;
  g.save(); g.translate(bx, y); g.scale(ps, ps);
  g.fillStyle = on > 0 ? `rgba(228,71,79,${0.25 + 0.75 * on})` : 'rgba(42,33,28,0.15)';
  g.beginPath(); g.arc(0, 0, 44, 0, 7); g.fill();
  g.fillStyle = '#fff'; g.beginPath(); g.moveTo(-14, -18); g.lineTo(20, 0); g.lineTo(-14, 18); g.lineTo(-7, 0); g.closePath(); g.fill();
  g.restore();
}

function bubble(g, x, y, w, h, fill) {
  g.save(); g.shadowColor = 'rgba(60,40,20,0.14)'; g.shadowBlur = 30; g.shadowOffsetY = 10;
  g.fillStyle = fill; g.beginPath(); g.roundRect(x, y, w, h, 34); g.fill(); g.restore();
}

function posted(g, t) {
  const u = t - B.post; if (u < 0) return;
  const e = ocub(u / 0.22), y = lerp(COMP, ROW1, e) - 10 * settle(u - 0.22);
  g.save(); g.globalAlpha = cl(u / 0.05);
  avatar(g, L + 70, y, 38, 'you');
  g.font = '600 26px "InterSB"'; g.textAlign = 'left'; g.textBaseline = 'alphabetic'; g.fillStyle = MUTE; g.fillText('you · now', L + 132, y - 34);
  g.font = '600 52px "InterSB"'; const tw = g.measureText(TXT).width;
  bubble(g, L + 122, y - 20, tw + 60, 84, '#fbf7ef');
  g.fillStyle = INK; g.textBaseline = 'middle'; g.fillText(TXT, L + 152, y + 23);
  g.restore();
}

function reply(g, t) {
  const u = t - B.reply; if (u < 0) return;
  const s = u < 0.14 ? lerp(0.6, 1, ocub(u / 0.14)) : 1 + 0.04 * settle(u - 0.14);
  const y = ROW2, bx = L + 122, bw = 640, bh = 190;
  g.save(); g.globalAlpha = cl(u / 0.05);
  avatar(g, L + 70, y + 20, 38, 'director');
  g.font = '600 26px "InterSB"'; g.textAlign = 'left'; g.textBaseline = 'alphabetic'; g.fillStyle = MUTE; g.fillText('director · now', bx + 10, y - 34);
  g.translate(bx, y - 20); g.scale(s, s);                       // pops out of the avatar corner
  bubble(g, 0, 0, bw, bh, INK);
  // file chip: SKILL.md card flies in a hair later and lands in the bubble
  const fu = t - (B.reply + 0.08), fe = ocub(fu / 0.22);
  if (fu > 0) {
    g.save(); g.translate(92, 95 - 30 * (1 - fe)); g.rotate(-0.25 * (1 - fe) + 0.03 * settle(fu - 0.22)); g.scale(0.62, 0.62);
    skillDoc(g, 0, 0, 190, 240, 0); g.restore();
  }
  g.fillStyle = CREAM; g.font = '400 44px "DepartureMono"'; g.fillText('SKILL.md', 190, 92);
  g.fillStyle = 'rgba(239,230,214,0.55)'; g.font = '400 26px "InterR"'; g.fillText('director skill · 12 KB', 190, 134);
  g.restore();
  // Delivered ✓
  const du = t - B.deliv; if (du < 0) return;
  const a = ocub(du / 0.12);
  g.save(); g.globalAlpha = a; g.font = '600 28px "InterSB"'; g.textAlign = 'right'; g.fillStyle = TEALD;
  const dx = bx + bw, dy = y + bh + 26 + 10 * (1 - a);
  g.fillText('Delivered', dx - 40, dy);
  g.strokeStyle = TEALD; g.lineWidth = 4; g.lineCap = 'round'; g.lineJoin = 'round';
  const k = ocub((du - 0.04) / 0.12);
  g.beginPath(); g.moveTo(dx - 28, dy - 10); g.lineTo(dx - 28 + 8 * Math.min(1, k * 2), dy - 10 + 8 * Math.min(1, k * 2));
  if (k > 0.5) g.lineTo(dx - 20 + 18 * (k - 0.5) * 2, dy - 2 - 18 * (k - 0.5) * 2);
  g.stroke(); g.restore();
}

// draws the thread view (frame coords); the caller has already translated it into the paper world
export function drawThread(g, t) {
  // camera: slow lean onto the reply, never still
  // Nutzer: fill the frame. Close on the composer while typing, then a slow pull to frame the whole thread
  const lean = eio((t - B.press) / 0.4), q = eio((t - (B.but - 0.06)) / 0.55);
  // "But be quick": camera slides right/out so the free-copies badge fits next to the thread
  const Z = (1 + 0.025 * cl((t - B.comment) / 2.4)) * Math.exp(lerp(lerp(Math.log(1.85), Math.log(1.48), lean), Math.log(1.18), q))
          * (1 + 0.04 * cl((t - B.but) / 5));
  const fy = lerp(lerp(COMP, 680, lean), 600, q), fx = lerp(960, 1180, q);
  g.save(); g.translate(960, 540); g.scale(Z, Z); g.translate(-fx, -fy);
  g.fillStyle = 'rgba(80,60,40,0.05)';
  for (let i = 0; i < 200; i++) g.fillRect(-200 + C.hash(i * 2.3 + 9) * 2400, -100 + C.hash(i * 4.1 + 5) * 1300, 3, 3);
  g.fillStyle = INK; g.font = '400 34px "DepartureMono"'; g.textAlign = 'left'; g.textBaseline = 'alphabetic';
    const S = scrollY(t);
  g.save(); g.beginPath(); g.rect(-400, -400, 2800, COMP - 62 + 400); g.clip();
  g.translate(0, -S);
  g.fillStyle = INK; g.font = '400 34px "DepartureMono"'; g.textAlign = 'left'; g.textBaseline = 'alphabetic';
  g.fillText('comments', L + 10, 300); g.fillStyle = CORAL; g.fillRect(L + 10, 316, 170, 5);
  posted(g, t); reply(g, t); g.restore();
  flood(g, t, S); composer(g, t); badge(g, t);
  g.restore();
}

// ---- tail: comment flood + free-copies counter
const NR = 44, RH = 104, BASE = 760;
const NAMES = ['mila.edits', 'jonas_cuts', 'reelsbyana', 'tom.makes', 'creator.lea', 'vid.nico', 'sarah_motion', 'ben.frames', 'kai.studio',
  'lina.posts', 'max_reels', 'emma.cut', 'leo.ai', 'nora.films', 'finn.edit', 'zoe.creates'];
const AV = [TEAL, CORAL, '#e8b04a', '#6a5cff', '#ff8a5c', TEALD, INK];
const rowT = (k) => B.f0 + (B.f1 - B.f0) * Math.sqrt(k / NR);              // arrivals get denser
function scrollY(t) { let S = 0; for (let k = 0; k < NR; k++) { const u = t - rowT(k); if (u <= 0) break; S += RH * ocub(u / 0.12); } return S; }
function flood(g, t, S) {
  g.save(); g.beginPath(); g.rect(-400, -400, 2800, COMP - 62 + 400); g.clip();
  for (let k = 0; k < NR; k++) {
    const u = t - rowT(k); if (u <= 0) break;
    const y = BASE + (k + 1) * RH - S; if (y < -200) continue;
    const a = cl(u / 0.06), x = L + 40 * (1 - ocub(u / 0.12));
    g.globalAlpha = a;
    g.fillStyle = AV[k % AV.length]; g.beginPath(); g.arc(x + 70, y, 30, 0, 7); g.fill();
    g.fillStyle = 'rgba(255,255,255,0.7)'; g.beginPath(); g.arc(x + 70, y - 7, 10, 0, 7); g.fill();
    g.font = '600 22px "InterSB"'; g.textAlign = 'left'; g.textBaseline = 'alphabetic'; g.fillStyle = MUTE; g.fillText(NAMES[(k * 7) % NAMES.length], x + 122, y - 26);
    g.font = '600 40px "InterSB"'; const tw = g.measureText(TXT).width;
    bubble(g, x + 114, y - 16, tw + 48, 64, '#fbf7ef');
    g.fillStyle = INK; g.textBaseline = 'middle'; g.fillText(TXT, x + 138, y + 17);
  }
  g.restore(); g.globalAlpha = 1;
}
function countV(t) { return 100 * (1 - C.easeInQuad(cl((t - B.c0) / (B.c1 - B.c0)))); }
function lock(g, x, y, s, col) {
  g.save(); g.translate(x, y); g.scale(s, s); g.strokeStyle = col; g.fillStyle = col; g.lineWidth = 9;
  g.beginPath(); g.arc(0, -18, 22, Math.PI, 0); g.lineTo(22, 0); g.moveTo(-22, 0); g.lineTo(-22, -18); g.stroke();
  g.beginPath(); g.roundRect(-34, -4, 68, 54, 10); g.fill(); g.restore();
}
function badge(g, t) {
  const u = t - (B.first - 0.04); if (u < 0) return;
  const X = 1650, Y = 560, BW = 430, BHh = 440;
  const s = u < 0.16 ? lerp(0.5, 1, ocub(u / 0.16)) : 1 + 0.05 * settle(u - 0.16);
  const fu = t - B.flip, f = cl(fu / 0.2), back = f >= 0.5;
  const sx = Math.max(0.02, Math.abs(Math.cos(Math.PI * f)));
  const pulse = 1 + 0.06 * settle(t - B.free, 0.09, 26) + (back ? 0.07 * settle(fu - 0.2, 0.08, 30) : 0);
  g.save(); g.translate(X + 80 * (1 - ocub(u / 0.16)), Y); g.rotate(0.03 * (1 - ocub(u / 0.25)) - 0.015);
  g.scale(s * sx * pulse, s * pulse); g.globalAlpha = cl(u / 0.05);
  g.shadowColor = 'rgba(60,40,20,0.22)'; g.shadowBlur = 50; g.shadowOffsetY = 18;
  g.fillStyle = back ? CORAL : '#fbf7ef'; g.beginPath(); g.roundRect(-BW / 2, -BHh / 2, BW, BHh, 44); g.fill();
  g.shadowColor = 'transparent';
  g.textAlign = 'center'; g.textBaseline = 'alphabetic';
  if (!back) {
    const fr = ocub((t - (B.free - 0.03)) / 0.1);
    g.font = '400 30px "DepartureMono"'; g.fillStyle = INK; g.fillText('COPIES LEFT', 0, -BHh / 2 + 70);
    // FREE tag: lights up teal on "free"
    g.fillStyle = fr > 0 ? `rgba(63,211,192,${fr})` : 'rgba(42,33,28,0.08)'; g.beginPath(); g.roundRect(-80, -BHh / 2 + 96, 160, 52, 26); g.fill();
    g.font = '400 30px "DepartureMono"'; g.fillStyle = INK; g.fillText('FREE', 0, -BHh / 2 + 132);
    const v = countV(t), n = Math.ceil(v - 1e-6);
    const hit = t > B.c1 ? settle(t - B.c1, 0.07, 34) : 0;
    g.save(); g.translate(14 * hit, 0);
    g.font = '400 230px "Anton"'; g.fillStyle = n === 0 ? CORAL : TEALD; g.fillText(String(n), 0, 150); g.restore();
    g.fillStyle = 'rgba(42,33,28,0.1)'; g.beginPath(); g.roundRect(-170, 180, 340, 16, 8); g.fill();
    if (v > 0) { g.fillStyle = TEAL; g.beginPath(); g.roundRect(-170, 180, 340 * v / 100, 16, 8); g.fill(); }
  } else {
    lock(g, 0, -128, 1.25, CREAM);
    g.font = '400 150px "Anton"'; g.fillStyle = CREAM; g.fillText('PAID', 0, 118);
    const oa = ocub((t - (B.only2 - 0.03)) / 0.1);
    g.globalAlpha = oa; g.font = '400 30px "DepartureMono"'; g.fillText('ONLY', 0, 176);
  }
  g.restore(); g.globalAlpha = 1;
}
