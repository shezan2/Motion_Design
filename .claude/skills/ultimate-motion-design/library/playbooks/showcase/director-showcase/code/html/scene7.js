// Scene 7 (Nutzer 09.11.): "it does 75% of the work - the other 25% - that's your idea and your taste"
// We are INSIDE the SKILL.md card (scene 6 dives into its paper). A thick bar fills to 75 % (coral, SKILL) with a
// rolling number picker; "the other 25%" lights the rest (teal, YOU) with its own picker, the camera pushes onto
// that quarter, and "YOUR IDEA / + YOUR TASTE" slam in under it.
const C = window.Curves;
const CREAM = '#efe6d6', CORAL = '#e4474f', TEAL = '#3fd3c0', TEALD = '#168f80', INK = '#2a211c';
let B = {};
export function setupScene7(env) {
  const b = (id) => env.beat(id);
  B = { it: b('w107_it'), n75: b('w109_75'), pct: b('w110_x'), of: b('w111_of'), the: b('w112_the'), work: b('w113_work'),
        the2: b('w114_the'), other: b('w115_other'), n25: b('w116_25'), thats: b('w117_thats'), your: b('w118_your'), idea: b('w119_idea'),
        and: b('w120_and'), your2: b('w121_your'), taste: b('w122_taste'), comment: b('w123_comment') };
  B.z0 = B.it - 0.3; B.full = -1;                        // header + track are printed on the card from the start
}
export const scene7Dive = () => B.z0;

const cl = (x) => Math.max(0, Math.min(1, x)), lerp = (a, b, k) => a + (b - a) * k;
const ocub = (u) => C.easeOutCubic(cl(u)), eio = (u) => C.easeInOutCubic(cl(u));
const settle = (u, tau = 0.06, w = 38) => (u <= 0 ? 0 : Math.exp(-u / tau) * Math.sin(u * w));

// Nutzer 09.11.: the dive is ONE camera move. Scene 7 already lies on the card's paper at 1/KL; the camera accelerates in
// (ramp a), brakes exponentially (tail b) so it keeps zooming while the bar fills, and springs a few % past and settles.
export const CARD7 = { x: 0, y: 0, rot: 0.06, s: 0.8 };      // settled card pose in scene 6 (set by vox3d)
export const P7 = { x: 40, y: 96 }, KL = 25;                        // card point that becomes the frame centre (blank paper)
function F7(u) {
  if (u <= 0) return 0;
  const a = 0.06, b = 0.14, n = b * b / (a + b);
  return (b * (1 - Math.exp(-u / b)) - (a * b / (a + b)) * (1 - Math.exp(-u * (a + b) / (a * b)))) / n;
}
function cam7(t) {
  const u = t - B.z0; if (u <= 0) return null;
  const f = F7(u), over = 0.035 * (1 - Math.exp(-u / 0.05)) * Math.exp(-Math.max(0, u - 0.3) / 0.16) * Math.sin(Math.max(0, u - 0.3) * 11);
  const k = CARD7.s * Math.exp(Math.log(KL / CARD7.s) * (f + over));
  const c = Math.cos(CARD7.rot), sn = Math.sin(CARD7.rot);
  const Ps = { x: CARD7.x + CARD7.s * (P7.x * c - P7.y * sn), y: CARD7.y + CARD7.s * (P7.x * sn + P7.y * c) };
  return { k, f, tx: lerp(Ps.x, 960, f), ty: lerp(Ps.y, 540, f), rot: CARD7.rot * (1 - f) };
}
function applyCam(g, m) { g.translate(m.tx, m.ty); g.scale(m.k, m.k); g.rotate(m.rot); g.translate(-P7.x, -P7.y); }
// does the card's paper cover the whole frame?
export function cardCovers(t) {
  const m = cam7(t); if (!m) return false;
  const c = Math.cos(-m.rot), sn = Math.sin(-m.rot);
  for (const [X, Y] of [[0, 0], [1920, 0], [0, 1080], [1920, 1080]]) {
    const dx = (X - m.tx) / m.k, dy = (Y - m.ty) / m.k, lx = dx * c - dy * sn + P7.x, ly = dx * sn + dy * c + P7.y;
    if (lx < -93 || lx > 63 || ly < -118 || ly > 118) return false;   // inside the paper (dog-ear corner kept out)
  }
  return true;
}
function layoutOnPaper(g, t) { g.save(); g.translate(P7.x, P7.y); g.scale(1 / KL, 1 / KL); g.translate(-960, -540); drawLayout7(g, t); g.restore(); }
function vignette(g, a) {
  if (a <= 0) return;
  const vg = g.createRadialGradient(960, 540, 400, 960, 540, 1200); vg.addColorStop(0, 'rgba(120,90,60,0)'); vg.addColorStop(1, `rgba(120,90,60,${0.22 * a})`);
  g.fillStyle = vg; g.fillRect(0, 0, 1920, 1080);
}
// while the 3D office is still visible: card + the layout on its paper, under the moving camera
export function drawDive7(ctx, t, drawCard) {
  const m = cam7(t); if (!m) return false;
  ctx.save(); applyCam(ctx, m); drawCard(ctx); layoutOnPaper(ctx, t); ctx.restore();
  vignette(ctx, m.f);
  return true;
}
// once the paper fills the frame
export function drawScene7(ctx, t) {
  const m = cam7(t);
  ctx.fillStyle = CREAM; ctx.fillRect(0, 0, 1920, 1080);
  ctx.save(); applyCam(ctx, m); layoutOnPaper(ctx, t); ctx.restore();
  vignette(ctx, m.f);
}

// rolling digits: value v (continuous), right-aligned at x; each column rolls like an odometer wheel
function picker(g, v, x, y, size, col, pctAlpha) {
  g.save(); g.font = `400 ${size}px "Anton"`; g.textAlign = 'right'; g.textBaseline = 'alphabetic'; g.fillStyle = col;
  const lh = size * 1.0, dw = g.measureText('0').width;
  const pw = g.measureText('%').width;
  if (pctAlpha > 0) { g.globalAlpha = pctAlpha; g.fillText('%', x, y); g.globalAlpha = 1; }
  let cx = x - pw - 4;
  const units = v % 10, tens = Math.floor(v / 10) + (units > 9 ? units - 9 : 0);
  for (const [d, show] of [[units, true], [tens, v >= 1]]) {
    if (!show) break;
    const n = Math.floor(d), f = d - n;
    g.save(); g.beginPath(); g.rect(cx - dw - 6, y - size * 0.95, dw + 12, size * 0.97); g.clip();
    g.fillText(String(n % 10), cx, y - f * lh); g.fillText(String((n + 1) % 10), cx, y + lh - f * lh);
    g.restore(); cx -= dw;
  }
  g.restore();
}

function word(g, w, x, y, at, t, font, col, align = 'left') {
  const u = t - at; if (u < 0) return;
  const a = Math.min(1, u / 0.07);
  g.save(); g.globalAlpha = a; g.font = font; g.textAlign = align; g.fillStyle = col; g.fillText(w, x, y + 12 * (1 - C.easeOutCubic(a))); g.restore();
}
function slam(g, txt, x, y, at, t, font, col, align = 'left') {
  const u = t - at; if (u < 0) return;
  const s = u < 0.09 ? lerp(1.3, 1, ocub(u / 0.09)) : 1 - 0.05 * settle(u - 0.09);
  g.save(); g.translate(x, y); g.scale(s, s); g.globalAlpha = Math.min(1, u / 0.03); g.font = font; g.textAlign = align;
  g.fillStyle = 'rgba(42,33,28,0.12)'; g.fillText(txt, 5, 7); g.fillStyle = col; g.fillText(txt, 0, 0); g.restore();
}

const X0 = 150, X1 = 1770, BY = 560, BH = 120, XQ = X0 + 0.75 * (X1 - X0);

export function drawLayout7(ctx, t) {
  // camera: slow creep, then the push onto the 25 % quarter on "the other" (never stands still)
  const push = eio((t - (B.the2 - 0.04)) / 0.85);
  const Z = (1 + 0.03 * cl((t - B.full) / 2.2)) * lerp(1, 1.25, push) * (1 + 0.025 * cl((t - B.thats) / 2.2));
  const cx = lerp(960, 1500, push), cy = lerp(560, 640, push);
  ctx.save(); ctx.translate(960, 540); ctx.scale(Z, Z); ctx.translate(-cx, -cy);
  // paper grain (deterministic)
  ctx.fillStyle = 'rgba(80,60,40,0.05)';
  for (let i = 0; i < 260; i++) ctx.fillRect(-200 + C.hash(i * 1.7) * 2400, -100 + C.hash(i * 3.3) * 1300, 3, 3);
  // header, as on the card
  const ha = ocub((t - B.full) / 0.2);
  ctx.globalAlpha = ha;
  ctx.fillStyle = INK; ctx.font = '400 34px "DepartureMono"'; ctx.textAlign = 'left'; ctx.fillText('SKILL.md', X0, 120);
  ctx.fillStyle = CORAL; ctx.fillRect(X0, 136, 140, 5);
  ctx.fillStyle = INK; ctx.font = '700 60px "Gilroy"'; ctx.fillText('director', X0, 210);
  ctx.globalAlpha = 1;
  // track
  const ta = ocub((t - B.full) / 0.18);
  ctx.globalAlpha = ta; ctx.fillStyle = 'rgba(42,33,28,0.1)'; ctx.beginPath(); ctx.roundRect(X0, BY, X1 - X0, BH, BH / 2); ctx.fill(); ctx.globalAlpha = 1;
  // 75 %: coral fill with a small spring at the end
  const u75 = t - (B.n75 - 0.06), e75 = ocub(u75 / 0.62), sp = 0.012 * settle(u75 - 0.62, 0.08, 30);
  if (u75 > 0) {
    const xe = X0 + (XQ - X0) * (e75 + sp);
    ctx.save(); ctx.beginPath(); ctx.roundRect(X0, BY, X1 - X0, BH, BH / 2); ctx.clip();
    ctx.fillStyle = CORAL; ctx.fillRect(X0, BY, xe - X0, BH);
    ctx.fillStyle = 'rgba(255,255,255,0.18)'; ctx.fillRect(X0, BY + 10, xe - X0, 14);
    ctx.globalAlpha = ocub((u75 - 0.2) / 0.2); ctx.fillStyle = CREAM; ctx.font = '400 44px "DepartureMono"'; ctx.fillText('SKILL', X0 + 50, BY + BH / 2 + 15);
    ctx.restore(); ctx.globalAlpha = 1;
    picker(ctx, 75 * e75, X0 + 420, BY - 45, 260, INK, ocub((t - (B.pct - 0.06)) / 0.08));
  }
  word(ctx, 'of', X0, BY + BH + 110, B.of - 0.04, t, '600 66px "InterSB"', INK);
  ctx.font = '600 66px "InterSB"'; const wOf = ctx.measureText('of ').width, wThe = ctx.measureText('the ').width;
  word(ctx, 'the', X0 + wOf, BY + BH + 110, B.the - 0.04, t, '600 66px "InterSB"', INK);
  word(ctx, 'work', X0 + wOf + wThe, BY + BH + 110, B.work - 0.04, t, '600 66px "InterSB"', INK);
  // the other 25 %: the empty quarter gets a dashed teal outline, then fills teal with "YOU"
  const uo = t - (B.the2 - 0.04);
  if (uo > 0) {
    const a = ocub(uo / 0.15);
    ctx.save(); ctx.globalAlpha = a; ctx.setLineDash([16, 12]); ctx.lineDashOffset = -uo * 60; ctx.strokeStyle = TEALD; ctx.lineWidth = 6;
    ctx.beginPath(); ctx.roundRect(XQ + 6, BY - 8, X1 - XQ + 2, BH + 16, (BH + 16) / 2); ctx.stroke(); ctx.restore();
  }
  const u25 = t - (B.n25 - 0.04);
  if (u25 > 0) {
    const e = ocub(u25 / 0.4);
    ctx.save(); ctx.beginPath(); ctx.roundRect(X0, BY, X1 - X0, BH, BH / 2); ctx.clip();
    ctx.fillStyle = TEAL; ctx.fillRect(XQ, BY, (X1 - XQ) * e, BH);
    ctx.fillStyle = 'rgba(255,255,255,0.22)'; ctx.fillRect(XQ, BY + 10, (X1 - XQ) * e, 14);
    ctx.globalAlpha = ocub((u25 - 0.15) / 0.2); ctx.fillStyle = INK; ctx.font = '400 44px "DepartureMono"'; ctx.textAlign = 'center'; ctx.fillText('YOU', (XQ + X1) / 2, BY + BH / 2 + 15);
    ctx.restore(); ctx.globalAlpha = 1;
    // glow pulse when it lands
    const gl = 0.35 * Math.exp(-Math.max(0, u25 - 0.4) / 0.25) * ocub(u25 / 0.4);
        ctx.save(); ctx.shadowColor = TEAL; ctx.shadowBlur = 60 * gl / 0.35; ctx.strokeStyle = `rgba(63,211,192,${gl})`; ctx.lineWidth = 10;
    ctx.beginPath(); ctx.roundRect(XQ, BY, X1 - XQ, BH, BH / 2); ctx.stroke(); ctx.restore();
    picker(ctx, 25 * ocub(u25 / 0.45), X1, BY - 45, 260, TEALD, ocub((u25 - 0.3) / 0.08));
  }
  // that's your idea + your taste (under the quarter)
  const LX = XQ - 40;
  word(ctx, "that's", LX, BY + BH + 72, B.thats - 0.04, t, '600 54px "InterSB"', INK);
  slam(ctx, 'YOUR', LX, BY + BH + 222, B.your - 0.03, t, '400 140px "Anton"', INK);
  ctx.font = '400 140px "Anton"'; const wY = ctx.measureText('YOUR ').width;
  slam(ctx, 'IDEA', LX + wY, BY + BH + 222, B.idea - 0.03, t, '400 140px "Anton"', TEALD);
  word(ctx, '+', LX, BY + BH + 352, B.and - 0.04, t, '400 140px "Anton"', INK);
  ctx.font = '400 140px "Anton"'; const wP = ctx.measureText('+ ').width;
  slam(ctx, 'YOUR', LX + wP, BY + BH + 352, B.your2 - 0.03, t, '400 140px "Anton"', INK);
  slam(ctx, 'TASTE', LX + wP + wY, BY + BH + 352, B.taste - 0.03, t, '400 140px "Anton"', TEALD);
  ctx.restore();
}
