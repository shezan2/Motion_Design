// Drawings for "Dave Got Paid in Seagull": the seagull, props and the screens, all on canvases with the same ink
// pen as the cast (toon.ts). Each function draws into its own canvas size, given in the comment.
import { Pen, INK, mix, shade } from "../bridge/toon";

type P2 = [number, number];
const rad = (d: number) => (d * Math.PI) / 180;
export const rr = (x0: number, y0: number, x1: number, y1: number, r: number, n = 6): P2[] => {
  const pts: P2[] = [];
  for (const [cx, cy, a] of [[x1 - r, y0 + r, -90], [x1 - r, y1 - r, 0], [x0 + r, y1 - r, 90], [x0 + r, y0 + r, 180]])
    for (let i = 0; i <= n; i++) pts.push([cx + r * Math.cos(rad(a + (90 * i) / n)), cy + r * Math.sin(rad(a + (90 * i) / n))]);
  return pts;
};
const ell = (cx: number, cy: number, rx: number, ry: number, rot = 0, n = 40): P2[] => {
  const out: P2[] = [];
  for (let i = 0; i < n; i++) {
    const a = (i / n) * Math.PI * 2, x = rx * Math.cos(a), y = ry * Math.sin(a);
    out.push([cx + x * Math.cos(rad(rot)) - y * Math.sin(rad(rot)), cy + x * Math.sin(rad(rot)) + y * Math.cos(rad(rot))]);
  }
  return out;
};
const text = (p: Pen, s: string, x: number, y: number, size: number, col = INK, weight = 800, align: CanvasTextAlign = "center", font = "Inter") => {
  const g = p.g;
  g.font = `${weight} ${size}px ${font}, "DejaVu Sans", sans-serif`;
  g.textAlign = align; g.textBaseline = "middle"; g.fillStyle = col;
  g.fillText(s, x, y);
};
export const GREEN = "#74f260", BG = "#111113", CREAM = "#f0ebe4";

// ---------------- the seagull (600 x 600, side view facing screen right, feet at y 560) ----------------
export type Gull = {
  pose?: "stand" | "fly" | "held";
  flap?: number;      // wing angle -1 (down) .. 1 (up) for "fly"
  gulp?: number;      // 0..1 throat bulge
  open?: number;      // beak open 0..1
  blink?: number;     // 0 open, 1 shut
  look?: number;      // -1 back .. 1 forward (pupil slide); 2 = at the camera (eye turned to us)
  lanyard?: boolean;  // twist: tiny staff lanyard
  strap?: boolean;    // camera strap in the beak
  sweat?: boolean;
  mynah?: boolean;    // the Singapore cousin: brown body, black head, yellow eye patch and legs
  boot?: boolean;     // carrying a football boot in its beak
};
const WHITE = "#fbfbf7", GREY = "#a9b2bd", DARK = "#2a2d36", BEAK = "#f3c33b", LEG = "#f0934a";
export const seagull = (p: Pen, o: Gull = {}) => {
  const M = !!o.mynah, Wb = M ? "#5e4030" : WHITE, Wh = M ? "#2a2523" : WHITE, Gw = M ? "#4b3328" : GREY, Lg = M ? "#f2c230" : LEG;
  const { pose = "stand", flap = 0, gulp = 0, open = 0, blink = 0, look = 0, lanyard = false, strap = false } = o;
  p.ol = 11;
  const by = pose === "fly" ? 330 : 360;
  // legs (stand only; held: dangling)
  if (pose !== "fly") {
    const dang = pose === "held" ? 1 : 0;
    for (const dx of [-26, 14]) {
      const hx = 290 + dx, fx = hx + 4 + dang * 8, fy = 548 - dang * 30;
      p.line([[hx, 440], [fx, fy]], Lg, 12);
      p.poly([[fx - 6, fy - 6], [fx + 44, fy + 2], [fx + 30, fy + 14], [fx - 10, fy + 12]], Lg, 8);
    }
  }
  // tail
  p.poly([[150, by - 30], [40, by - 70], [52, by - 10], [44, by + 34], [150, by + 40]], M ? Wh : WHITE);
  p.poly([[64, by - 58], [40, by - 70], [52, by - 10], [44, by + 34], [72, by + 22]], DARK, 0);
  // far wing when flying
  const wingUp = (s: number): P2[] => {
    const a = flap * 55 * s;
    const tip: P2 = [250 + 40 * Math.cos(rad(-a)), by - 40 - 230 * Math.sin(rad(a + 70))];
    return [[210, by - 40], [320, by - 50], [tip[0] + 90, tip[1] + 20], tip];
  };
  if (pose === "fly") { const w = wingUp(0.6); p.poly(w, shade(Gw, 0.85)); }
  // body
  const body = ell(290, by, 170, 104, -6);
  p.poly(body, Wb);
  p.clip(body, () => { p.poly(ell(260, by + 70, 200, 50), M ? "#6f4d3a" : "#e6e8ee", 0); });
  p.poly(body, null);
  // neck + head
  const hx = 430, hy = by - 150;
  p.poly([[360, by - 70], [hx - 40, hy + 20], [hx + 40, hy + 30], [440, by - 30]], Wh, 0);
  if (gulp > 0) { // the swallowed thing travels down the throat: a lump
    const ly = hy + 60 + gulp * 70, lx = hx - 10 - gulp * 40;
    p.poly(ell(lx, ly, 52 * (0.5 + 0.5 * Math.sin(Math.PI * Math.min(1, gulp * 1.2))) + 20, 46), Wh);
  }
  p.path([[360, by - 70], [hx - 52, hy + 20]], false); p.g.lineWidth = 11; p.g.strokeStyle = INK; p.g.stroke();
  p.path([[440, by - 30], [hx + 44, hy + 34]], false); p.g.stroke();
  // beak (upper + lower mandible), red spot
  const bo = open * 26;
  p.poly([[hx + 60, hy + 14], [hx + 160, hy + 26 - bo * 0.3], [hx + 150, hy + 36], [hx + 62, hy + 40]], BEAK);
  p.poly([[hx + 62, hy + 40], [hx + 148, hy + 38 + bo], [hx + 132, hy + 56 + bo], [hx + 60, hy + 52]], BEAK);
  if (!M) p.dot(hx + 126, hy + 46 + bo * 0.8, 9, "#e2453c");
  const head = ell(hx, hy, 84, 74, -8);
  p.poly(head, Wh);
  // eye: the calm, unblinking stare. Round eye, small pupil, flat heavy lid line = deadpan.
  const ex = hx + 30, ey = hy - 12;
  if (M) p.poly(ell(ex - 12, ey + 4, 40, 30, -10), "#f2c230", 6); // the mynah's yellow eye patch
  if (blink >= 1) p.stroke([[ex - 22, ey], [ex + 22, ey]], 9);
  else {
    p.ell(ex, ey, 22, 22, "#fffdf0", 6);
    const px = look >= 2 ? -4 : look * 7;
    p.dot(ex + px, ey + 2, 9.5, INK);
    const lid = 0.38 + 0.6 * blink;
    p.g.save(); p.path(ell(ex, ey, 22, 22), true); p.g.clip();
    p.g.fillStyle = M ? "#e0b52a" : mix(WHITE, GREY, 0.35); p.g.fillRect(ex - 30, ey - 30, 60, 60 * lid * 0.55 + 4);
    p.g.restore();
    p.stroke([[ex - 26, ey - 22 + 36 * lid * 0.55], [ex + 26, ey - 24 + 36 * lid * 0.55]], 9);
  }
  // near wing
  if (pose === "fly") p.poly(wingUp(1), GREY);
  else {
    const w: P2[] = [[180, by - 50], [300, by - 66], [390, by - 30], [360, by + 30], [240, by + 46], [120, by + 10]];
    p.poly(w, Gw);
    p.poly([[150, by - 10], [120, by + 10], [170, by + 30], [210, by + 24]], DARK, 0);
    if (M) p.poly(ell(250, by + 6, 34, 16, -8), "#f4f1ea", 4); // white wing flash
    p.stroke([[220, by - 10], [330, by - 30]], 4, shade(Gw, 0.75));
  }
  if (lanyard) {
    p.stroke([[hx - 60, hy + 40], [hx - 20, by - 10], [hx + 26, hy + 50]], 7, "#5a55d3");
    p.poly(rr(hx - 42, by - 14, hx + 2, by + 34, 5), "#f4f1ea", 5);
    p.poly(rr(hx - 36, by - 6, hx - 4, by + 6, 2), GREEN, 0);
  }
  if (strap) p.line([[hx + 110, hy + 44], [hx + 80, hy + 140], [hx + 20, hy + 190]], "#2b2d36", 10);
  if (o.boot) { // a football boot dangling from the beak by its laces
    p.stroke([[hx + 140, hy + 40], [hx + 120, hy + 120]], 5, "#f4f1ea");
    p.g.save(); p.g.translate(hx + 40, hy + 110); p.g.rotate(0.35); boot(p, true); p.g.restore();
  }
  if (o.sweat) p.ell(hx - 80, hy - 70, 10, 16, "#9fd4ff", 4);
};

// ---------------- small props ----------------
/** 300 x 200 camera, side-on, lens to the right */
export const camProp = (p: Pen) => {
  p.ol = 7;
  p.poly(rr(20, 50, 170, 170, 14), "#33363f");
  p.poly(rr(40, 26, 100, 56, 6), "#33363f");
  p.poly(rr(170, 64, 280, 156, 10), "#1d1f26");
  p.poly(rr(262, 58, 290, 162, 6), "#3d4250");
  p.dot(140, 40, 9, "#e2453c");
};
/** 200 x 200 lens cap */
export const lensCap = (p: Pen) => { p.ol = 8; p.ell(100, 100, 80, 80, "#1d1f26"); p.ell(100, 100, 52, 52, "#2b2d36", 5); text(p, "CAP", 100, 102, 30, "#8b919e", 800); };
/** 200 x 260 memory card */
export const memCard = (p: Pen) => {
  p.ol = 8;
  p.poly([[30, 20], [140, 20], [170, 50], [170, 240], [30, 240]], "#2f63c9");
  p.poly(rr(48, 120, 152, 220, 8), "#f4f1ea", 5);
  text(p, "64GB", 100, 170, 34, INK, 900);
  for (let i = 0; i < 5; i++) p.poly(rr(46 + i * 20, 30, 60 + i * 20, 62, 3), "#e8c45a", 3);
};
/** 520 x 420 printed photo (white border) of THE shot: kick, ball, keeper mid-sneeze, seagull through the net */
export const photoPrint = (p: Pen, frame = false) => {
  p.ol = 7;
  const g = p.g;
  if (frame) p.poly(rr(0, 0, 520, 420, 10), "#8a5a3a");
  const x0 = frame ? 26 : 8, y0 = frame ? 26 : 8, x1 = 520 - x0, y1 = 420 - y0;
  p.poly(rr(x0, y0, x1, y1, 6), "#ffffff");
  const ix0 = x0 + 18, iy0 = y0 + 18, ix1 = x1 - 18, iy1 = y1 - 50;
  p.clip(rr(ix0, iy0, ix1, iy1, 2), () => {
    g.fillStyle = "#9cc6ef"; g.fillRect(ix0, iy0, ix1 - ix0, iy1 - iy0);
    g.fillStyle = "#6aab4f"; g.fillRect(ix0, iy0 + (iy1 - iy0) * 0.62, ix1 - ix0, iy1 - iy0);
    // goal + net
    const gx0 = ix0 + 170, gx1 = ix1 - 20, gy0 = iy0 + 50, gy1 = iy0 + (iy1 - iy0) * 0.7;
    g.strokeStyle = "rgba(255,255,255,0.7)"; g.lineWidth = 2;
    for (let x = gx0; x <= gx1; x += 14) { g.beginPath(); g.moveTo(x, gy0); g.lineTo(x + 10, gy1); g.stroke(); }
    for (let y = gy0; y <= gy1; y += 14) { g.beginPath(); g.moveTo(gx0, y); g.lineTo(gx1, y); g.stroke(); }
    p.stroke([[gx0, gy1], [gx0, gy0], [gx1, gy0], [gx1, gy1]], 9, "#ffffff");
    // keeper mid-sneeze (yellow), eyes shut
    p.poly(ell(gx0 + 110, gy1 - 50, 26, 34), "#f2d23c", 5);
    p.poly(ell(gx0 + 110, gy1 - 104, 24, 22), "#ffe2c2", 5);
    p.stroke([[gx0 + 100, gy1 - 108], [gx0 + 108, gy1 - 104]], 3); p.stroke([[gx0 + 114, gy1 - 108], [gx0 + 122, gy1 - 104]], 3);
    p.ell(gx0 + 112, gy1 - 94, 7, 6, "#5a1e28", 3);
    for (let i = 0; i < 6; i++) p.dot(gx0 + 136 + i * 9, gy1 - 98 - (i % 2) * 8, 3, "#9fd4ff");
    // kicker leg + ball
    p.poly(ell(ix0 + 60, gy1 - 30, 22, 36), "#d23b3b", 5);
    p.poly(ell(ix0 + 60, gy1 - 86, 20, 19), "#f5c9a0", 5);
    p.line([[ix0 + 70, gy1 + 2], [ix0 + 104, gy1 - 16]], "#f4f1ea", 9);
    p.ell(ix0 + 150, gy1 - 60, 16, 16, "#ffffff", 5); p.dot(ix0 + 150, gy1 - 60, 5);
    // the seagull, wings up, flying through the net
    g.save(); g.translate(gx0 + 30, gy0 + 4); g.scale(0.2, 0.2); seagull(new Pen(g), { pose: "fly", flap: 0.8 }); g.restore();
    p.ol = 7;
  });
  p.poly(rr(ix0, iy0, ix1, iy1, 2), null, 4);
  p.poly(rr(x0, y0, x1, y1, 6), null);
};
/** 400 x 300 garlic bread half */
export const garlicBread = (p: Pen) => {
  p.ol = 9;
  p.poly([[40, 170], [90, 90], [300, 70], [360, 150], [330, 220], [70, 230]], "#e8b462");
  p.poly([[70, 160], [110, 110], [290, 96], [330, 150], [300, 190], [90, 196]], "#f6dd8f", 0);
  for (let i = 0; i < 14; i++) p.dot(110 + ((i * 53) % 200), 120 + ((i * 37) % 60), 6, "#6aa84f");
};
/** 300 x 220 backup drive */
export const backupDrive = (p: Pen) => {
  p.ol = 8;
  p.poly(rr(30, 40, 270, 190, 18), "#5a5f6e");
  p.poly(rr(50, 60, 250, 120, 8), "#7b8191", 0);
  text(p, "BACKUP", 150, 92, 34, "#f4f1ea", 900);
  p.dot(240, 166, 9, GREEN);
};
/** 200 x 300 feather */
export const feather = (p: Pen) => {
  p.ol = 7;
  p.poly([[100, 20], [150, 90], [150, 200], [104, 270], [56, 200], [52, 90]], "#fbfbf7");
  p.stroke([[100, 30], [102, 290]], 6);
  for (let i = 0; i < 5; i++) { p.stroke([[100, 80 + i * 34], [140, 60 + i * 34]], 3, "#c5ccd6"); p.stroke([[100, 80 + i * 34], [62, 60 + i * 34]], 3, "#c5ccd6"); }
};
/** 360 x 460 invoice */
export const invoice = (p: Pen, amount = "$70") => {
  p.ol = 8;
  p.poly(rr(20, 20, 340, 440, 8), "#ffffff");
  text(p, "INVOICE", 180, 80, 50, INK, 900);
  text(p, "To: Seagull", 60, 150, 28, "#4a4f5c", 700, "left");
  for (let i = 0; i < 3; i++) p.stroke([[60, 200 + i * 40], [300, 200 + i * 40]], 6, "#d5d8de");
  text(p, "Total", 60, 360, 32, INK, 800, "left");
  text(p, amount, 300, 360, 46, "#c0353a", 900, "right");
};
/** 360 x 440 trophy: Shot of the Week */
export const trophy = (p: Pen) => {
  p.ol = 9;
  p.poly([[90, 40], [270, 40], [250, 170], [180, 220], [110, 170]], "#f2c94c");
  p.line([[92, 70], [40, 90], [60, 150], [112, 160]], "#f2c94c", 14);
  p.line([[268, 70], [320, 90], [300, 150], [248, 160]], "#f2c94c", 14);
  p.poly([[160, 215], [200, 215], [210, 300], [150, 300]], "#e0b23a");
  p.poly(rr(90, 300, 270, 360, 8), "#5a3b2a");
  p.poly(rr(60, 360, 300, 430, 10), BG);
  text(p, "SHOT OF", 180, 382, 26, GREEN, 900);
  text(p, "THE WEEK", 180, 412, 26, GREEN, 900);
  p.poly([[180, 80], [192, 112], [226, 112], [198, 132], [208, 166], [180, 146], [152, 166], [162, 132], [134, 112], [168, 112]], "#fff3b0", 5);
};
/** 300 x 300 suitcase (colour varies) */
export const suitcase = (p: Pen, col = "#c25a7a") => {
  p.ol = 9;
  p.line([[110, 70], [110, 30], [190, 30], [190, 70]], "#3a3d47", 12);
  p.poly(rr(40, 70, 260, 280, 18), col);
  p.stroke([[90, 80], [90, 270]], 8, shade(col, 0.7)); p.stroke([[210, 80], [210, 270]], 8, shade(col, 0.7));
};
/** 320 x 360 wall calendar; page = days shown, booked = stamps */
export const calendar = (p: Pen, month: string, day: number | null, booked = false) => {
  p.ol = 9;
  p.poly(rr(20, 30, 300, 340, 12), "#ffffff");
  p.poly(rr(20, 30, 300, 110, 12), "#e2453c", 0);
  p.poly(rr(20, 30, 300, 340, 12), null);
  text(p, month, 160, 72, 42, "#ffffff", 900);
  for (const x of [90, 230]) p.ell(x, 30, 10, 18, "#c9ccd2", 6);
  if (day !== null) text(p, String(day), 160, 220, 140, INK, 900);
  else for (let r = 0; r < 4; r++) for (let c = 0; c < 5; c++) p.poly(rr(46 + c * 48, 130 + r * 50, 82 + c * 48, 166 + r * 50, 4), booked ? "#ffd7d7" : "#eef0f4", 3);
  if (booked) {
    p.g.save(); p.g.translate(160, 230); p.g.rotate(rad(-14));
    p.poly(rr(-130, -40, 130, 40, 8), null, 10); p.g.strokeStyle = "#c0353a";
    text(p, "BOOKED", 0, 2, 58, "#c0353a", 900);
    p.g.lineWidth = 9; p.g.strokeStyle = "#c0353a"; p.g.strokeRect(-128, -38, 256, 76);
    p.g.restore();
  }
};
/** 380 x 380 robot that sells sunglasses */
export const bot = (p: Pen, t: number) => {
  p.ol = 9;
  p.stroke([[190, 40], [190, 80]], 8); p.dot(190, 36, 14, "#e2453c");
  p.poly(rr(90, 80, 290, 230, 30), "#b8c2cf");
  p.poly(rr(110, 120, 270, 170, 18), BG);           // sunglasses
  p.poly(rr(122, 128, 182, 162, 10), "#3a3f55", 0); p.poly(rr(198, 128, 258, 162, 10), "#3a3f55", 0);
  p.stroke([[150, 200], [230, 200]], 8);
  p.poly(rr(110, 240, 270, 360, 20), "#9aa6b5");
  // tray of sunglasses
  p.poly(rr(40, 300, 340, 340, 8), "#e8c45a");
  for (let i = 0; i < 3; i++) { const x = 90 + i * 100, y = 300 - 4 * Math.sin(t * 6 + i); p.poly(rr(x - 30, y - 22, x - 4, y - 4, 5), BG, 4); p.poly(rr(x + 4, y - 22, x + 30, y - 4, 5), BG, 4); }
};
/** 220 x 220 "like" heart pop */
export const heartPop = (p: Pen) => {
  p.ol = 9;
  const pts: P2[] = [];
  for (let i = 0; i < 60; i++) { const a = (i / 60) * Math.PI * 2, x = 16 * Math.sin(a) ** 3, y = -(13 * Math.cos(a) - 5 * Math.cos(2 * a) - 2 * Math.cos(3 * a) - Math.cos(4 * a)); pts.push([110 + x * 5.5, 104 + y * 5.5]); }
  p.poly(pts, "#ff5a78");
};
/** 600 x 260 speech burst with a word, e.g. ACHOO */
export const burstWord = (p: Pen, word: string, col = "#fff3b0") => {
  p.ol = 10;
  const pts: P2[] = [];
  for (let i = 0; i < 26; i++) { const a = (i / 26) * Math.PI * 2, r = i % 2 ? 1 : 0.78; pts.push([300 + 270 * r * Math.cos(a), 130 + 115 * r * Math.sin(a)]); }
  p.poly(pts, col);
  text(p, word, 300, 134, 88, INK, 900);
};
/** 260 x 160 laptop seen from the user's side (back of the lid), lid angle 0 closed .. 1 open */
export const laptopBack = (p: Pen, lid = 1) => {
  p.ol = 7;
  const h = 120 * lid;
  p.poly(rr(10, 140 - h, 250, 140, 8), "#c9ccd2");
  p.ell(130, 140 - h / 2, 14, 14 * lid + 1, "#e9ecf0", 4);
  p.poly(rr(0, 136, 260, 152, 5), "#9ea4ae");
};

// ---------------- screens ----------------
/** 600 x 1100 phone (bezel + screen) */
const phoneFrame = (p: Pen, inner: (x0: number, y0: number, x1: number, y1: number) => void) => {
  p.ol = 10;
  p.poly(rr(20, 20, 580, 1080, 70), "#1f2027");
  p.clip(rr(44, 44, 556, 1056, 52), () => inner(44, 44, 556, 1056));
  p.poly(rr(230, 60, 370, 92, 16), "#1f2027", 0);
  p.poly(rr(20, 20, 580, 1080, 70), null);
};
/** post with likes (count 0..3) */
export const phonePost = (p: Pen, likes: number) => phoneFrame(p, (x0, y0, x1, y1) => {
  const g = p.g;
  g.fillStyle = "#ffffff"; g.fillRect(x0, y0, x1 - x0, y1 - y0);
  p.ell(110, 150, 34, 34, "#3d7fd6", 4); text(p, "dave_shoots_sport", 160, 150, 30, INK, 800, "left");
  g.save(); g.translate(60, 210); g.scale(480 / 520, 480 / 520); photoPrint(new Pen(g)); g.restore();
  p.ol = 10;
  heartAt(p, 110, 700, likes > 0 ? "#ff5a78" : "#ffffff");
  text(p, `${likes} like${likes === 1 ? "" : "s"}`, 170, 700, 46, INK, 900, "left");
  text(p, "greatest sports photo of all time", 80, 790, 28, "#4a4f5c", 600, "left");
});
const heartAt = (p: Pen, cx: number, cy: number, col: string) => {
  const pts: P2[] = [];
  for (let i = 0; i < 40; i++) { const a = (i / 40) * Math.PI * 2, x = 16 * Math.sin(a) ** 3, y = -(13 * Math.cos(a) - 5 * Math.cos(2 * a) - 2 * Math.cos(3 * a) - Math.cos(4 * a)); pts.push([cx + x * 2.2, cy + y * 2.2]); }
  p.poly(pts, col, 5);
};
/** a chat thread: messages [fromMe, text][]; seen = small grey "Seen" under the last of mine */
export const phoneChat = (p: Pen, msgs: [boolean, string][], seen: boolean, title = "Sunday FC") => phoneFrame(p, (x0, y0, x1, y1) => {
  const g = p.g;
  g.fillStyle = "#f3f4f7"; g.fillRect(x0, y0, x1 - x0, y1 - y0);
  g.fillStyle = "#ffffff"; g.fillRect(x0, y0, x1 - x0, 170);
  p.ell(110, 130, 30, 30, "#d23b3b", 4); text(p, title, 160, 130, 34, INK, 800, "left");
  let y = 230;
  msgs.forEach(([me, s], i) => {
    const lines = wrap(s, 17), h = 40 + lines.length * 44, w = 380;
    const bx0 = me ? x1 - 30 - w : x0 + 30, col = me ? "#3d7fd6" : "#ffffff";
    p.poly(rr(bx0, y, bx0 + w, y + h, 26), col, 5);
    lines.forEach((l, k) => text(p, l, bx0 + 26, y + 42 + k * 44, 34, me ? "#ffffff" : INK, 700, "left"));
    y += h + 26;
    if (seen && me && i === msgs.length - 1) { text(p, "Seen", x1 - 40, y - 6, 30, "#8b919e", 700, "right"); y += 30; }
  });
});
const wrap = (s: string, n: number) => {
  const out: string[] = []; let cur = "";
  for (const w of s.split(" ")) { if ((cur + " " + w).trim().length > n) { out.push(cur); cur = w; } else cur = (cur + " " + w).trim(); }
  if (cur) out.push(cur);
  return out;
};
/** DMs inbox: everything Dave ever shot, buried in chat threads */
export const phoneDMs = (p: Pen) => phoneFrame(p, (x0, y0, x1, y1) => {
  const g = p.g;
  g.fillStyle = "#ffffff"; g.fillRect(x0, y0, x1 - x0, y1 - y0);
  text(p, "Messages", 80, 130, 44, INK, 900, "left");
  const names = ["Sunday FC", "Mum", "Mum (2)", "u14 Tigers", "Gary", "Sunglasses Bot", "Netball club", "Unknown", "Swim squad"];
  names.forEach((n, i) => {
    const y = 210 + i * 96;
    p.ell(110, y + 34, 32, 32, ["#d23b3b", "#7b5ac9", "#7b5ac9", "#f08a2c", "#3d7fd6", "#b8c2cf", "#2b7a4b", "#8b919e", "#22a7b6"][i], 4);
    text(p, n, 160, y + 20, 30, INK, 800, "left");
    text(p, i === 0 ? "Seen" : "sent a photo", 160, y + 54, 26, "#8b919e", 600, "left");
    p.poly(rr(450, y + 6, 520, y + 62, 6), "#9cc6ef", 3);
  });
});
/** the Outtakes profile page (shop window screen), 900 x 1300. state: 0 page, 1 "Book" pressed, 2 "Paid" tick */
export const outtakesPage = (p: Pen, state: number, who: "dave" | "gull" = "dave") => {
  const g = p.g;
  p.ol = 10;
  g.fillStyle = BG; g.fillRect(0, 0, 900, 1300);
  // top bar + search
  text(p, "outtakes", 60, 80, 54, CREAM, 900, "left", "OTWordmark");
  p.poly(rr(60, 130, 840, 210, 40), "#23202a", 0);
  text(p, "Search: sports photographer", 110, 170, 32, "rgba(255,255,255,0.62)", 600, "left");
  // profile header
  p.poly(rr(60, 250, 840, 700, 30), "#23202a", 0);
  g.save(); g.translate(90, 280); g.scale(720 / 520, 380 / 420); photoPrint(new Pen(g)); g.restore();
  p.ol = 10;
  p.ell(160, 720, 70, 70, who === "dave" ? "#3d7fd6" : "#fbfbf7", 8);
  if (who === "gull") { p.poly([[200, 712], [250, 720], [200, 734]], BEAK, 5); p.dot(180, 704, 8); }
  text(p, who === "dave" ? "Dave" : "The Seagull", 250, 760, 54, "#ffffff", 900, "left");
  text(p, "Sports photographer · Football", 250, 812, 30, "rgba(255,255,255,0.62)", 600, "left");
  // package card
  p.poly(rr(60, 870, 840, 1060, 30), CREAM, 0);
  text(p, "Match day package", 100, 925, 38, BG, 900, "left");
  text(p, "Full game, 40+ edited photos", 100, 975, 30, "#4a4f5c", 600, "left");
  text(p, "$70", 800, 925, 46, BG, 900, "right");
  // book button
  const pressed = state >= 1, paid = state >= 2;
  const by = pressed ? 1110 : 1100;
  p.poly(rr(60, by, 840, by + 120, 60), paid ? "#ffffff" : GREEN, 0);
  if (paid) {
    p.ell(330, by + 60, 34, 34, GREEN, 0);
    p.stroke([[314, by + 60], [328, by + 74], [350, by + 46]], 10, BG);
    text(p, "Paid securely", 390, by + 62, 48, BG, 900, "left");
  } else text(p, "Book", 450, by + 62, 56, BG, 900);
};
/** sign-up screen (twist), 900 x 1300 */
export const signedUp = (p: Pen, who: "dave" | "gull") => {
  const g = p.g;
  g.fillStyle = BG; g.fillRect(0, 0, 900, 1300);
  p.ol = 10;
  text(p, "outtakes", 450, 200, 90, CREAM, 900, "center", "OTWordmark");
  p.ell(450, 560, 190, 190, GREEN, 0);
  p.stroke([[370, 560], [430, 620], [540, 490]], 34, BG);
  text(p, "Welcome,", 450, 860, 64, "#ffffff", 800);
  text(p, who === "dave" ? "Dave" : "Seagull", 450, 950, 86, GREEN, 900);
};

// ---------------- set dressing ----------------
/** 1000 x 700 wardrobe interior: a tiny bakery (shelves of bread, counter, warm light) */
export const bakery = (p: Pen) => {
  const g = p.g;
  p.ol = 8;
  const gr = g.createLinearGradient(0, 0, 0, 700); gr.addColorStop(0, "#ffd9a0"); gr.addColorStop(1, "#e9a868");
  g.fillStyle = gr; g.fillRect(0, 0, 1000, 700);
  for (let s = 0; s < 3; s++) {
    const y = 140 + s * 150;
    p.poly(rr(60, y, 940, y + 22, 4), "#8a5a3a", 5);
    for (let i = 0; i < 7; i++) {
      const x = 110 + i * 125, k = (i + s) % 3;
      if (k === 0) p.poly(ell(x, y - 40, 52, 34), "#d99a4e", 6);
      else if (k === 1) p.poly(rr(x - 50, y - 70, x + 50, y - 2, 30), "#e8b462", 6);
      else p.poly(ell(x, y - 34, 56, 26, -10), "#c98a45", 6);
      if (k === 0) for (let j = -1; j <= 1; j++) p.stroke([[x + j * 18 - 8, y - 56], [x + j * 18 + 8, y - 26]], 4, "#a76a2e");
    }
  }
  // sign
  p.poly(rr(330, 20, 670, 90, 12), "#5a3b2a", 6);
  text(p, "BAKERY", 500, 57, 50, "#ffe9b8", 900);
};
/** 1400 x 1000 pitch-side banner / stand texture for the burger van */
export const burgerVan = (p: Pen) => {
  p.ol = 10;
  p.poly(rr(20, 120, 1380, 900, 40), "#f4f1ea");
  p.poly(rr(120, 260, 1100, 560, 16), "#3a3d47");
  p.poly([[120, 260], [1100, 260], [1160, 200], [60, 200]], "#d23b3b");
  for (let i = 0; i < 8; i++) p.poly([[60 + i * 137, 200], [129 + i * 137, 200], [129 + i * 137, 240], [60 + i * 137, 240]], i % 2 ? "#ffffff" : "#d23b3b", 4);
  text(p, "BURGERS", 610, 420, 120, "#f2c94c", 900);
  for (const x of [260, 1180]) { p.ell(x, 900, 90, 90, "#2b2d36"); p.ell(x, 900, 40, 40, "#9ea4ae", 6); }
};
/** "NO" sticker: a crossed-out thing (seen / garlic bread / bird), 400 x 400 */
export const noSticker = (p: Pen, what: "seen" | "bread" | "bird") => {
  p.ol = 10;
  p.ell(200, 200, 180, 180, "#ffffff");
  if (what === "seen") text(p, "Seen", 200, 204, 90, "#8b919e", 800);
  else if (what === "bread") { const g = p.g; g.save(); g.translate(90, 120); g.scale(0.55, 0.55); garlicBread(new Pen(g)); g.restore(); p.ol = 10; }
  else { const g = p.g; g.save(); g.translate(60, 70); g.scale(0.45, 0.45); seagull(new Pen(g), {}); g.restore(); p.ol = 10; }
  p.ell(200, 200, 180, 180, null, 26); p.g.save();
  p.stroke([[80, 320], [320, 80]], 30, "#e2453c"); p.ell(200, 200, 168, 168, null, 0);
  p.g.lineWidth = 30; p.g.strokeStyle = "#e2453c"; p.g.beginPath(); p.g.arc(200, 200, 165, 0, Math.PI * 2); p.g.stroke(); p.g.restore();
};
/** 260 x 260 ping bubble ("!" notification) */
export const ping = (p: Pen) => { p.ol = 9; p.ell(130, 130, 100, 100, "#e2453c"); text(p, "1", 130, 136, 120, "#ffffff", 900); };
/** 300 x 300 sparkle */
export const sparkle = (p: Pen, t: number) => {
  p.ol = 7;
  const s = 0.6 + 0.4 * Math.sin(t * Math.PI);
  const pts: P2[] = [];
  for (let i = 0; i < 8; i++) { const a = (i / 8) * Math.PI * 2 - Math.PI / 2, r = (i % 2 ? 30 : 120) * s; pts.push([150 + r * Math.cos(a), 150 + r * Math.sin(a)]); }
  p.poly(pts, "#fff3b0");
};
/** 400 x 200 motion lines (speed), dir right */
export const speedLines = (p: Pen) => { for (let i = 0; i < 4; i++) p.stroke([[20 + i * 30, 40 + i * 40], [300 - i * 20, 40 + i * 40]], 10, "rgba(36,23,38,0.7)"); };
export { text };

/** 760 x 300 chat bubble with up to two lines (incoming = white, tail bottom-left) */
export const bubble = (p: Pen, lines: string[], mine = false) => {
  p.ol = 9;
  const col = mine ? "#3d7fd6" : "#ffffff", tc = mine ? "#ffffff" : INK;
  p.poly([...rr(20, 20, 740, 240, 60)], col);
  p.poly([[90, 232], [60, 290], [150, 236]], col, 0);
  p.stroke([[96, 240], [60, 290], [150, 238]], 9);
  lines.forEach((l, i) => text(p, l, 380, 130 + (i - (lines.length - 1) / 2) * 76, 60, tc, 800));
};
/** 700 x 560 thought bubble holding the backup drive */
export const thoughtDrive = (p: Pen) => {
  p.ol = 9;
  for (const [x, y, r] of [[200, 270, 170], [350, 200, 190], [500, 270, 170], [350, 330, 170]] as const) p.ell(x, y, r, r * 0.8, "#ffffff");
  for (const [x, y, r] of [[200, 270, 160], [350, 200, 180], [500, 270, 160], [350, 330, 160]] as const) p.ell(x, y, r, r * 0.8, "#ffffff", 0);
  p.ell(150, 480, 34, 26, "#ffffff"); p.ell(90, 530, 18, 14, "#ffffff");
  const g = p.g; g.save(); g.translate(200, 160); g.scale(1, 1); backupDrive(new Pen(g)); g.restore();
};
/** 140 x 140 football */
export const ball = (p: Pen) => {
  p.ol = 7;
  p.ell(70, 70, 60, 60, "#ffffff");
  p.poly([[70, 48], [90, 62], [83, 86], [57, 86], [50, 62]], INK, 0);
  for (const a of [0, 72, 144, 216, 288]) { const r = (a - 90) * Math.PI / 180; p.dot(70 + 52 * Math.cos(r), 70 + 52 * Math.sin(r), 10, INK); }
};
/** 280 x 180 small phone held in a hand, screen glowing */
export const smallPhone = (p: Pen, col = "#9fe7ff") => { p.ol = 7; p.poly(rr(90, 10, 190, 170, 16), "#1f2027"); p.poly(rr(100, 24, 180, 156, 8), col, 0); };
/** 600 x 200 typing dots */
export const typing = (p: Pen, t: number) => { p.ol = 8; p.poly(rr(160, 30, 440, 170, 70), "#ffffff"); for (let i = 0; i < 3; i++) p.dot(230 + i * 70, 100 - 14 * Math.max(0, Math.sin(t * 9 - i)), 20, "#8b919e"); };

// ---------------- "Dave Gets Dumped" (episode 2) ----------------
/** football boot, drawn at the current origin (about 180 x 110 units, toe to the right); alone = also on its own canvas */
export const boot = (p: Pen, inBeak = false) => {
  p.ol = 7;
  p.poly([[0, 20], [60, 14], [100, 40], [170, 52], [178, 84], [0, 84]], "#e2453c");
  p.poly([[0, 84], [178, 84], [172, 96], [6, 96]], "#2b2d36", 6);
  for (const x of [30, 80, 130]) p.poly([[x, 96], [x + 12, 96], [x + 10, 108], [x + 2, 108]], "#c9ccd2", 4);
  p.stroke([[60, 30], [90, 48]], 5, "#ffffff"); p.stroke([[50, 40], [80, 56]], 5, "#ffffff");
  p.poly([[110, 50], [160, 62], [156, 74], [106, 64]], "#ffffff", 0);
  if (!inBeak) void 0;
};
/** 220 x 140 canvas holding a boot */
export const bootCard = (p: Pen) => { p.g.save(); p.g.translate(20, 14); boot(p); p.g.restore(); };
/** the goodbye sticker inside a chat (drawn at x, y, size s): a little blob waving, "BYE" */
const byeSticker = (p: Pen, x: number, y: number, s: number) => {
  const g = p.g; g.save(); g.translate(x, y); g.scale(s / 200, s / 200);
  p.ol = 7;
  p.poly(ell(100, 110, 74, 66), "#ffd36b");
  p.dot(76, 100, 7); p.dot(124, 100, 7);
  p.stroke([[80, 132], [100, 142], [120, 132]], 6);
  p.poly(ell(168, 70, 20, 26, 20), "#ffd36b");
  for (const [dx, dy] of [[194, 40], [206, 60]]) p.stroke([[dx, dy], [dx + 12, dy - 8]], 5);
  text(p, "BYE", 100, 196, 46, INK, 900);
  g.restore();
};
/** a chat thread (600 x 1100 phone). msgs: [fromMe, text]; text "@bye" is the sticker. title = who it is with */
export const phoneChat2 = (p: Pen, msgs: [boolean, string][], title = "Mel", avatar = "#e46a9a", typingDots = -1) => phoneFrame(p, (x0, y0, x1, y1) => {
  const g = p.g;
  g.fillStyle = "#e8eef5"; g.fillRect(x0, y0, x1 - x0, y1 - y0);
  g.fillStyle = "#4f8fd8"; g.fillRect(x0, y0, x1 - x0, 170);
  p.ell(110, 130, 30, 30, avatar, 4); text(p, title, 160, 130, 36, "#ffffff", 800, "left");
  let y = 220;
  for (const [me, s] of msgs) {
    if (s === "@bye") { byeSticker(p, x0 + 40, y, 200); y += 250; continue; }
    const lines = wrap(s, 17), h = 40 + lines.length * 44, w = 400;
    const bx0 = me ? x1 - 30 - w : x0 + 30, col = me ? "#d9f7c6" : "#ffffff";
    p.poly(rr(bx0, y, bx0 + w, y + h, 26), col, 5);
    lines.forEach((l, k) => text(p, l, bx0 + 26, y + 42 + k * 44, 34, INK, 700, "left"));
    y += h + 26;
  }
  if (typingDots >= 0) { p.poly(rr(x0 + 30, y, x0 + 190, y + 80, 40), "#ffffff", 5); for (let i = 0; i < 3; i++) p.dot(x0 + 70 + i * 40, y + 40 - 10 * Math.max(0, Math.sin(typingDots * 9 - i)), 10, "#8b919e"); }
});
/** 600 x 150 booking notification */
export const bookingToast = (p: Pen, n: number) => {
  p.ol = 8;
  p.poly(rr(10, 10, 590, 140, 40), "#ffffff");
  p.ell(80, 75, 36, 36, GREEN, 0);
  p.stroke([[64, 76], [76, 88], [98, 62]], 9, BG);
  text(p, "New booking", 136, 56, 40, INK, 900, "left");
  text(p, "Match day package", 136, 104, 30, "#4a4f5c", 600, "left");
  text(p, "#" + n, 560, 75, 40, "#8b919e", 800, "right");
};
/** 620 x 280 stamp: PAID IN FULL */
export const paidStamp = (p: Pen) => {
  p.ol = 0;
  p.poly(rr(20, 20, 600, 260, 30), "rgba(0,0,0,0)", 0);
  p.g.lineWidth = 16; p.g.strokeStyle = "#1f9d55"; p.path(rr(20, 20, 600, 260, 30), true); p.g.stroke();
  text(p, "PAID", 310, 110, 110, "#1f9d55", 900);
  text(p, "IN FULL", 310, 200, 64, "#1f9d55", 900);
};
/** 300 x 360 location sign, e.g. BISHAN */
export const placeSign = (p: Pen, name: string, col = "#2b7a4b") => {
  p.ol = 8;
  p.poly(rr(140, 150, 160, 350, 4), "#8b919e");
  p.poly(rr(10, 20, 290, 170, 18), col);
  text(p, name, 150, 98, 60, "#ffffff", 900);
};
