// "The reveal": the animatic. One function, draw(ctx, w, h, t), renders any moment of the film.
// World units: 1600x900 with the origin at the centre. Portrait shows 1000 units across, shifted up
// so key content clears the caption area of a Reel.
const LEN = 41;
const INK = '#141414', CREAM = '#F5F4F1', BLACK = '#050609', COBALT = '#2748C0', PALE = '#B8C4E0';
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const mix = (a, b, k) => a + (b - a) * k;
const prog = (t, a, d) => clamp((t - a) / d);
const E = {
  lin: x => x,
  out: x => x >= 1 ? 1 : 1 - 2 ** (-10 * x),
  in: x => x * x * x,
  io: x => x < .5 ? 4 * x ** 3 : 1 - ((-2 * x + 2) ** 3) / 2,
  back: x => 1 + 2.9 * (x - 1) ** 3 + 1.9 * (x - 1) ** 2,
  spring: x => x >= 1 ? 1 : 1 - Math.exp(-6.5 * x) * Math.cos(11 * x)
};
const rnd = n => { const s = Math.sin(n * 127.1) * 43758.5453; return s - Math.floor(s) };

/* ---------- act(): the dashes' performance, on its own clock (see draw for how scenes map to it) ---------- */
// [start, end, {x, y, s(cale), r(otation)}, ease]
const TRACK = P => {
  const top = P ? -480 : -330, tile = P ? -485 : -335;
  return [[
    [1.7, 2.1, { x: -200, r: -.07 }, E.out], [2.9, 3.12, { x: -64, y: 0, s: 1.05, r: 0 }, E.out],
    [4.5, 4.62, { x: -128, y: -74 }, E.out], [5.0, 5.4, { x: -58, y: 6 }, E.io],
    [5.72, 6, { x: -54, y: 10, s: .92 }, E.io], [6, 6.42, { x: -248, y: -20, s: 4.1 }, E.out],
    [9, 9.5, { x: -150, y: -20, s: 1.9 }, E.io], [12.1, 12.75, { x: -98, y: -20, s: 1.6, r: .1 }, E.io],
    [12.96, 13.4, { x: -74, y: top + 20, s: 1.15, r: 0 }, E.out],
    [16.8, 17.2, { x: -74, y: top, s: 1.15 }, E.out], [18.5, 18.7, { r: .2, y: top + 6 }, E.out],
    [19.7, 19.95, { r: 0, y: top - 34 }, E.io], [19.95, 20.3, { x: 262, y: 186, s: 2.35 }, E.in],
    [24.4, 24.8, { x: -74, y: tile, s: 1.15, r: 0 }, E.out],
    [33, 33.3, { x: -190, y: -300, s: 1.7, r: -.35 }, E.out], [34.05, 34.4, { x: 2.5, y: -400, r: -.12 }, E.out], [34.4, 34.55, { y: -267, r: 0 }, E.in],
    [36, 36.5, 'A', E.io], [39.25, 39.75, { x: -218, y: 0, s: 3.6 }, E.out]
  ], [
    [2.2, 2.4, { x: 246, r: .05 }, E.out], [2.95, 3.17, { x: 64, y: 0, s: 1.05, r: 0 }, E.out],
    [4.5, 4.64, { x: 136, y: -62 }, E.out], [5.1, 5.55, { x: 58, y: 6 }, E.io],
    [5.72, 6, { x: 54, y: 10, s: .92 }, E.io], [6, 6.42, { x: 248, y: -20, s: 4.1 }, E.out],
    [9, 9.6, { x: 150, y: -20, s: 1.9 }, E.io], [12.2, 12.85, { x: 74, y: -20, s: 1.6, r: -.1 }, E.io],
    [13, 13.44, { x: 74, y: top + 20, s: 1.15, r: 0 }, E.out],
    [16.8, 17.24, { x: 74, y: top, s: 1.15 }, E.out], [18.8, 19, { r: -.2, y: top + 6 }, E.out],
    [19.8, 20.1, { r: 0, y: top - 20 }, E.io], [20.6, 21, { x: -350, y: 90, s: .8 }, E.in],
    [24.4, 24.86, { x: 74, y: tile, s: 1.15, r: 0 }, E.out],
    [29.5, 29.9, { x: P ? -400 : -500, y: -190, s: 1.35, r: 0 }, E.out],
    [33.05, 33.35, { x: 330, y: -300, s: 1.7, r: .35 }, E.out], [34.3, 34.66, { x: 208, y: -410, r: .12 }, E.out], [34.66, 34.82, { y: -267, r: 0 }, E.in],
    [36, 36.5, 'B', E.io], [39.25, 39.75, { x: 218, y: 0, s: 3.6 }, E.out]
  ]];
};
const START = [{ x: -218, y: 0, s: 3.6, r: 0 }, { x: 218, y: 0, s: 3.6, r: 0 }];
const endLogo = P => P ? { m: .41, x: -156, y: -70, f: 136 } : { m: .5, x: -186, y: -72, f: 168 };   // end-card logo: scale, centre, size of "Flow"
const LOGO_W = 1024 * 1.278;
const endDash = (i, END) => ({ x: END.x + (-LOGO_W / 2 + (i ? 309.5 : 189)) * END.m, y: END.y + (11 - 168) * END.m, s: END.m, r: 0 });
const lineY = x => 60 - 120 * clamp((x + 350) / 400) - 22 * Math.sin((x + 350) / 58);

function act(i, t, P) {
  let p = { ...START[i], sx: 1, sy: 1, a: 1 };
  for (const [a, b, to, e] of TRACK(P)[i]) {
    if (t <= a) break;
    const q = typeof to === 'string' ? endDash(i, endLogo(P)) : to, k = e(prog(t, a, b - a));
    for (const n in q) p[n] = mix(p[n], q[n], k);
    if (t < b) break;
  }
  if (t > 3.15 && t < 5.9) {                        // nervous: random, stepped, never settles
    const w = prog(t, 3.15, .2) * (1 - prog(t, 5.6, .3)), f = Math.floor(t * 15), q = rnd(f * 2 + i * 57);
    p.x += (q - .5) * 11 * w; p.y += (rnd(f + 9 + i * 31) - .5) * 9 * w; p.r += (rnd(f * 3 + i) - .5) * .1 * w;
  }
  if (t > 6 && t < 6.5) p.sx = 1 + .22 * Math.sin(Math.PI * prog(t, 6, .4));   // certain: one stretch, then still
  if (t > 9.2 && t < 12.8) {                        // in love: one orbit, B always a beat behind A
    const u = t - i * .13, w = E.io(prog(t, 9.2, .6)) * (1 - E.io(prog(t, 12.05, .7)));
    const th = Math.PI * (1 - i) + E.io(prog(u, 9.3, 3.1)) * Math.PI * 4, R = 190 - 45 * Math.sin(Math.PI * prog(u, 9.3, 3.1));
    p.x = mix(p.x, Math.cos(th) * R, w); p.y = mix(p.y, -20 + Math.sin(th) * R * .62, w); p.r += Math.sin(th) * .28 * w;
  }
  if (t > 20.28 && t < 24.4 && !i) { const k = prog(t, 20.28, .5); p.sx *= 1 + .1 * Math.sin(k * 14) * (1 - k); p.sy *= 1 - .22 * Math.sin(k * 14) * (1 - k) }
  if (t > 21 && t < 24.4 && i) { const x = mix(-350, 50, E.io(prog(t, 21, .9))); p.x = x; p.y = lineY(x) - 24 }
  if (t > 24.8 && t < 29.4) p.y -= 14 * Math.abs(Math.sin(Math.PI * (t - 24.9 - i * .5))) * (1 - prog(t, 28.6, .5));
  if (t > 34.55 && t < 36) { const d = 26 * Math.exp(-9 * (t - 34.55)) + (t > 34.82 ? 26 * Math.exp(-9 * (t - 34.82)) : 0); if (i ? t > 34.82 : 1) p.y += d }
  return p;
}

/* ---------- drawing ---------- */
const DASH = new Path2D('M-22 -11 L43 -11 Q48 -11 45 -7 L26 9 Q23 11 20 11 L-43 11 Q-48 11 -45 7 L-26 -9 Q-24 -11 -22 -11Z');
const O = new Path2D(LOGO.O), ZEN = new Path2D(LOGO.ZEN);
function dash(c, p, fill, a = 1) {
  c.save(); c.globalAlpha *= a * p.a; c.translate(p.x, p.y); c.rotate(p.r); c.scale(p.s * p.sx, p.s * p.sy);
  c.fillStyle = fill; c.fill(DASH); c.restore();
}
// the Ozen metal. Dashes and logo parts are handed to CHROME (chrome.js); without WebGL2 they fall back to flat shapes
const blade = p => ({ s: 'D', x: p.x, y: p.y, m: p.s, sx: p.sx, sy: p.sy, r: p.r, pivot: [251.5, 93.2] });
const mark = (x, y, m, s = 'O', px = 250, py = 268) => ({ s, x, y, m, pivot: [px, py] });
const OPT = { metal: true, grain: true, dof: [0, 0] };   // metal: false draws the flat logo. grain and dof are used by film/render.js
function metal(c, parts, o = {}) {
  if (OPT.metal && typeof CHROME !== 'undefined' && CHROME.draw(c, parts, o)) return;
  c.save(); c.globalAlpha *= o.alpha ?? 1; c.fillStyle = o.flat || '#fff';
  for (const p of parts) { c.save(); c.translate(p.x, p.y); c.rotate(p.r || 0); c.scale(p.m * (p.sx ?? 1), p.m * (p.sy ?? 1)); if (p.s === 'D') c.fill(DASH); else { c.translate(-p.pivot[0], -p.pivot[1]); if (p.s === 'O') c.fill(O); else { c.translate(62.5, 82); c.scale(1.278, 1.278); c.fill(ZEN) } } c.restore() }
  c.restore();
}
const hex = h => [1, 3, 5].map(i => parseInt(h.slice(i, i + 2), 16));
const FIELD = {
  heat: [['#F4F0DF', 0], ['#EFE3B4', .2], ['#DDAE62', .36], ['#B08C98', .47], ['#3054C6', .6], ['#1B2C66', .72], ['#111111', .86]],
  night: [['#0E0F14', 0], ['#141E4C', .22], ['#2748C0', .46], ['#6E74B8', .62], ['#C9925F', .76], ['#E9CF92', .88], ['#F4F0DF', 1]],
  sky: [['#3E74DF', 0], ['#2748C0', .3], ['#2B52C4', .48], ['#2F7FE0', .68], ['#86ABE2', .86], ['#B8C4E0', 1]],
  mist: [['#F5F4F1', 0], ['#E4E7EC', .45], ['#C3CDE4', 1]]
};
const fields = {};
function field(name) {
  if (fields[name]) return fields[name];
  const W = 192, H = 108, cv = document.createElement('canvas'); cv.width = W; cv.height = H;
  const x = cv.getContext('2d'), im = x.createImageData(W, H), st = FIELD[name].map(([h, k]) => [hex(h), k]);
  for (let j = 0; j < H; j++) for (let i = 0; i < W; i++) {
    const v = clamp(j / H + .13 * Math.sin(i / W * 4.4 + .6) - (i / W - .5) * .22);
    let n = 1; while (n < st.length - 1 && v > st[n][1]) n++;
    const k = clamp((v - st[n - 1][1]) / (st[n][1] - st[n - 1][1])), s = k * k * (3 - 2 * k), o = (j * W + i) * 4;
    for (let q = 0; q < 3; q++) im.data[o + q] = mix(st[n - 1][0][q], st[n][0][q], s);
    im.data[o + 3] = 255;
  }
  x.putImageData(im, 0, 0); return fields[name] = cv;
}
let grain;
function noise() {
  if (grain) return grain;
  grain = document.createElement('canvas'); grain.width = grain.height = 256;
  const x = grain.getContext('2d'), im = x.createImageData(256, 256);
  for (let i = 0; i < im.data.length; i += 4) { const v = Math.random() * 255; im.data[i] = im.data[i + 1] = im.data[i + 2] = v; im.data[i + 3] = 20 }
  x.putImageData(im, 0, 0); return grain;
}
function wash(c, name, x, y, w, h, t = 0) {        // a slowly drifting brand gradient
  const z = 1.16, dx = Math.sin(t * .5) * .06 * w, dy = Math.cos(t * .4) * .05 * h;
  c.imageSmoothingEnabled = true; c.imageSmoothingQuality = 'high';
  c.drawImage(field(name), x - w * (z - 1) / 2 + dx, y - h * (z - 1) / 2 + dy, w * z, h * z);
}
function rr(c, x, y, w, h, r, f) { c.beginPath(); c.roundRect(x, y, w, h, r); if (f) { c.fillStyle = f; c.fill() } }
function type(c, s, x, y, size, col, t, at, o = {}) {   // words rise in one by one
  c.font = `500 ${size}px Geist, system-ui, sans-serif`; c.letterSpacing = `${-.045 * size}px`; c.textBaseline = 'middle'; c.textAlign = 'left'; c.fillStyle = col;
  let n = 0; const base = c.globalAlpha;
  s.split('\n').forEach((ln, j) => {
    const words = ln.split(' '), sp = c.measureText(' ').width, W = c.measureText(ln).width;
    let cx = o.left ? x : x - W / 2;
    for (const w of words) {
      const k = E.out(prog(t, at + n++ * .07, .55)); c.globalAlpha = base * clamp(k * 1.4);
      c.fillText(w, cx, y + j * size * 1.04 + (1 - k) * size * .4); cx += c.measureText(w).width + sp;
    }
  });
  c.globalAlpha = base;
}
function word(c, s, size, col, how) {               // one big word, placed letter by letter; how(i) gives {a, y, r, sy}
  c.font = `500 ${size}px Geist, system-ui, sans-serif`; c.letterSpacing = `${-.035 * size}px`; c.textAlign = 'left'; c.textBaseline = 'middle'; c.fillStyle = col; const W = c.measureText(s).width;
  [...s].forEach((l, i) => { const m = how(i), x = c.measureText(s.slice(0, i)).width - W / 2, w = c.measureText(l).width; c.save(); c.globalAlpha = m.a; c.translate(x + w / 2, m.y); c.rotate(m.r || 0); c.scale(1, m.sy || 1); c.fillText(l, -w / 2, 0); c.restore() });
}
const widthOf = (c, s, size) => { c.font = `500 ${size}px Geist, system-ui, sans-serif`; c.letterSpacing = `${-.045 * size}px`; return c.measureText(s).width };

// the sample product screen; how(i) gives element i its {a, dy, g(row)}
function product(c, how, live, t) {
  const el = (i, f) => { const m = how(i); if (m.a <= 0) return; c.save(); c.globalAlpha *= m.a; c.translate(0, m.dy); f(m); c.restore() };
  const X = -410, Y = -240, W = 820, H = 480;
  el(0, () => {
    c.save(); if (live) { c.shadowColor = 'rgba(20,30,90,.28)'; c.shadowBlur = 60; c.shadowOffsetY = 30 } rr(c, X, Y, W, H, 30, '#fff'); c.restore();
    if (live) { c.save(); rr(c, X, Y, W, H, 30); c.clip(); c.globalAlpha *= .9 * E.io(prog(t, 20.4, 1.1)); wash(c, 'heat', X, Y + H * .1, 490, H * 1.5, t); c.restore() }
    else { c.strokeStyle = '#d9d8d3'; c.lineWidth = 2; rr(c, X, Y, W, H, 30); c.stroke() }
  });
  const lab = (s, x, y, z, col) => { c.font = `500 ${z}px Geist, system-ui, sans-serif`; c.letterSpacing = `${-.03 * z}px`; c.textAlign = 'left'; c.textBaseline = 'middle'; c.fillStyle = col; c.fillText(s, x, y) };
  el(1, () => lab('This week', X + 38, Y + 52, 34, INK));
  for (let i = 0; i < 7; i++) el(2 + i, m => {
    const h = [58, 82, 70, 118, 104, 150, 186][i] * m.g; rr(c, X + 38 + i * 61, Y + 430 - h, 40, h, 9, live ? 'rgba(255,255,255,.9)' : '#d3d3cf');
  });
  if (live) {
    const k = E.io(prog(t, 21, .9)); if (k > 0) {
      c.beginPath(); for (let x = -350; x <= mix(-350, 50, k); x += 5) c.lineTo(x, lineY(x)); c.strokeStyle = COBALT; c.lineWidth = 7; c.lineCap = c.lineJoin = 'round'; c.stroke();
    }
  }
  for (let i = 0; i < 3; i++) el(9 + i, () => {
    const y = Y + 66 + i * 88; c.beginPath(); c.arc(140, y, 25, 0, 7); c.fillStyle = live ? [COBALT, '#DDAE62', '#3E74DF'][i] : '#cfcfca'; c.fill();
    rr(c, 182, y - 17, [150, 118, 170][i], 13, 7, live ? INK : '#b9b9b4'); rr(c, 182, y + 7, [96, 132, 80][i], 10, 5, '#d5d5d1');
  });
  if (!live) el(12, () => { rr(c, 152, 160, 220, 52, 8, '#a9a9a5'); lab('Send', 232, 187, 25, '#fff') });
}

function tile(c, i, t, X, Y, W, H, at, full) {         // arrives full screen, then drops into its place on the wall
  if (t < at) return; const u = t - at, k = E.io(prog(u, .62, .55)), g = 1 + .05 * (1 - prog(u, 0, .7));
  const x = mix(full[0], X, k), y = mix(full[1], Y, k), w = mix(full[2], W, k), h = mix(full[3], H, k), z = Math.min(w / 353, h / 300);
  c.save(); c.translate(x, y); rr(c, 0, 0, w, h, mix(0, 24, k)); c.save(); c.clip();
  if (i === 0) { wash(c, 'heat', 0, 0, w, h, t); const s = Math.min(1.1 * z, w / 330) * g; metal(c, [0, 1].map(j => blade({ x: w / 2 + (j ? 62 : -62) * s, y: h * .5, s, r: 0, sx: 1, sy: 1 })), { pivot: [w / 2, h / 2], tilt: [.28, .5 * (1 - E.out(prog(u, 0, 1.4))) - .22], depth: 20 * s, turn: -.5 + .35 * u, soft: .8 }) }
  if (i === 1) {
    c.fillStyle = PALE; c.fillRect(0, 0, w, h); c.save(); c.translate(w / 2, h * .56 + h * .03 * Math.sin(u * 1.6)); c.rotate(-.16 + .05 * Math.sin(u * 1.3)); const pw = Math.min(w * .5, h * .37);
    c.scale(pw / 150, pw / 150); rr(c, -63, -134, 150, 300, 26, 'rgba(20,30,90,.22)'); rr(c, -75, -150, 150, 300, 26, INK); rr(c, -68, -143, 136, 286, 20); c.clip(); wash(c, 'sky', -75, -150, 150, 300, t);
    for (let j = 0; j < 4; j++) { const q = E.back(prog(u, .15 + j * .09, .4)); rr(c, -55, -96 + j * 44, 110 * q, 26, 8, 'rgba(255,255,255,.9)') } c.restore();
  }
  if (i === 2) {
    c.fillStyle = '#26272B'; c.fillRect(0, 0, w, h); const r = [16 / 9, 1, 9 / 16][Math.floor(u * 2.6) % 3], bw = Math.min(w * .7, h * .74 * r), bh = bw / r;
    rr(c, w / 2 - bw / 2, h / 2 - bh / 2, bw, bh, 16); c.clip(); wash(c, 'night', w / 2 - bw / 2, h / 2 - bh / 2, bw, bh, t); const q = .42 * z;
    [0, 1].forEach(j => dash(c, { x: w / 2 + (j ? 62 : -62) * q, y: h / 2, s: q, r: 0, sx: 1, sy: 1, a: 1 }, '#fff'));
  }
  if (i === 3) {
    c.fillStyle = COBALT; c.fillRect(0, 0, w, h); const s = Math.min(w / 560, h / 470), q = E.spring(prog(u, 0, .7)), X0 = w / 2, Y0 = h / 2 + 12 * s;
    const ps = [{ ...mark(X0, Y0, s * Math.max(.01, q)), r: (1 - q) * -1.2 }]; [0, 1].forEach(j => { const d = E.in(prog(u, .25 + j * .16, .14)); if (d > 0) ps.push(blade({ x: X0 + (j ? 122 : 1.5) * s, y: Y0 + mix(-388, -175, d) * s, s, r: 0, sx: 1, sy: 1 })) });
    metal(c, ps, { pivot: [X0, Y0], tilt: [.2, .9 * (1 - E.out(prog(u, 0, 1.3))) - .24], depth: 26 * s, turn: .4 * u });
  }
  c.restore(); c.restore();
}

// a colossal metal form, seen only where one moving light catches it. m = scale, (fx, fy) = point of the O at screen centre
function macro(c, m, fx, fy, lx, ly, r, k, warm, tilt, turn) {
  if (OPT.metal && typeof CHROME !== 'undefined' && CHROME.draw(c, [mark(0, 0, m, 'O', fx, fy)], { dark: 1, warm, lamp: [lx, ly, r, 1.7 * k], tilt: [tilt[0] + OPT.dof[0], tilt[1] + OPT.dof[1]], depth: 24 * m, turn, expo: 1.1 })) return;
  form(c, m, fx, fy, lx, ly, r * 1.3, k, warm);
}
let soft;                                           // flat stand-in for macro()
function form(c, m, fx, fy, lx, ly, r, k, warm) {
  c.save(); c.scale(m, m); c.translate(-fx, -fy);
  const lamp = (rad, a, tint) => { const g = c.createRadialGradient(lx, ly, 0, lx, ly, rad); g.addColorStop(0, `rgba(${tint},${a})`); g.addColorStop(.45, `rgba(${tint},${a * .38})`); g.addColorStop(1, `rgba(${tint},0)`); return g };
  const w = warm || 0, tone = (p, q) => p.map((v, i) => Math.round(mix(v, q[i], w))).join(','), T = tone([62, 116, 223], [214, 128, 52]), R = tone([128, 168, 255], [255, 220, 160]), edge = tone([240, 245, 255], [255, 240, 208]);
  c.fillStyle = '#0A0C14'; c.fill(O); c.save(); c.clip(O); c.fillStyle = lamp(r * 1.5, (.5 + .25 * w) * k, T); c.fillRect(-100, -100, 800, 800);
  c.save(); const W = c.canvas.width, H = c.canvas.height, M = c.getTransform(); if (!soft || soft.width !== W || soft.height !== H) { soft = document.createElement('canvas'); soft.width = W; soft.height = H }   // the falloff is built as one mask, then lit once, so no rings show
  const e = soft.getContext('2d'); e.setTransform(1, 0, 0, 1, 0, 0); e.globalCompositeOperation = 'source-over'; e.clearRect(0, 0, W, H); e.setTransform(M); e.strokeStyle = 'rgba(255,255,255,.06)'; for (let i = 0; i < 26; i++) { e.lineWidth = 34 * (1 - i / 26) ** 1.6 + 2; e.stroke(O) }
  e.globalCompositeOperation = 'source-in'; e.fillStyle = lamp(r * 1.5, k, R); e.fillRect(-300, -300, 1200, 1200); c.setTransform(1, 0, 0, 1, 0, 0); c.drawImage(soft, 0, 0); c.restore();
  c.strokeStyle = lamp(r * 1.5, k, edge); c.lineWidth = 2.4; c.stroke(O);
  c.restore(); c.restore();
}
const scrim = (c, x, w, y) => { y -= 110; const g = c.createLinearGradient(0, y, 0, y + 470); for (let i = 0; i <= 12; i++) { const k = i / 12; g.addColorStop(k, `rgba(5,6,9,${.9 * k * k * (3 - 2 * k)})`) } c.fillStyle = g; c.fillRect(x, y, w, 1400) };
function lockup(c, P, q, z, f, o = {}) {           // q: mark travels to its place, z: ZEN slides out, f(at) draws "Flow", o.pair: the dashes
  const L = endLogo(P), m = mix(1.7, L.m, q), ex = L.x + (-LOGO_W / 2 + 187.5) * L.m, ey = L.y + 18 * L.m, x = mix(0, ex, q), y = mix(30, ey, q);
  const look = { pivot: [mix(0, L.x, q), y], depth: 24 * m, lift: mix(.02, .12, q), soft: mix(.12, 1.1, q), expo: mix(1.1, 1.35, q), ...o };
  if (z > 0) {
    c.save(); c.beginPath(); const X = u => L.x + (-LOGO_W / 2 + u * 1.278) * L.m, Y = v => L.y + (-168 + v * 1.278) * L.m; c.moveTo(X(296), Y(-10)); c.lineTo(X(230), Y(280)); c.lineTo(X(230 + 830 * z), Y(280)); c.lineTo(X(296 + 830 * z), Y(-10)); c.clip();
    metal(c, [mark(ex - 115 * L.m * (1 - z), ey, L.m, 'Z')], look); c.restore();
  }
  metal(c, [mark(x, y, m), ...(o.pair || []).map(blade)], look);
  f(L.x + LOGO_W / 2 * L.m + 32, L.y + 4, L.f);
}

const SCENES = [0, 3.5, 7.5, 10.5, 12, 16.5, 19.5, 24, 29.5, 33, 36.5, LEN];
const sceneAt = t => { let i = 0; while (i < 10 && t >= SCENES[i + 1]) i++; return i };
const slit = (i, sy) => ({ ...START[i], sx: 1, sy, a: 1 });

function draw(c, w, h, t) {
  const P = h > w, k = P ? w / 1000 : w / 1600, n = sceneAt(t), VW = w / k, VH = h / k, x0 = -VW / 2, y0 = -VH / 2 + (P ? 110 : 0);
  c.save(); c.setTransform(1, 0, 0, 1, 0, 0); c.globalAlpha = 1; c.beginPath(); c.rect(0, 0, w, h); c.clip();
  const bg = [BLACK, BLACK, BLACK, BLACK, BLACK, CREAM, 'sky', BLACK, t < 30.9 ? 'sky' : t < 31.9 ? COBALT : 'night', 'sky', BLACK][n];
  if (bg[0] === '#') { c.fillStyle = bg; c.fillRect(0, 0, w, h) } else wash(c, bg, 0, 0, w, h, t);
  c.translate(w / 2, h / 2); c.scale(k, k); if (P) c.translate(0, -110);
  const TY = P ? 270 : 262, big = P ? 74 : 84;
  let pair = null, col = '#fff', glow = 0, look = null;   // look: draw the pair in metal, look.k = how much of the plain light has become metal

  if (n === 0) {                                    // two slits of light open in the dark
    const o = E.io(prog(t, .3, 2.6)), z = 1 + .1 * t / 3.5; c.scale(z, z); glow = 1 - .55 * o; pair = [0, 1].map(i => slit(i, mix(.05, 1, o))); look = { k: E.io(prog(t, .7, 1.5)), tilt: [.1 + .25 * o, .3 - .45 * o], depth: 60 * o, turn: -.7 + .32 * t, soft: .25 };
    const g = c.createRadialGradient(0, 40, 0, 0, 40, 720); g.addColorStop(0, `rgba(62,104,235,${.1 + .42 * o})`); g.addColorStop(1, 'rgba(39,72,192,0)'); c.save(); c.scale(1, .5); c.fillStyle = g; c.fillRect(-900, -900, 1800, 1800); c.restore();
    c.scale(1 / z, 1 / z); type(c, 'Everything looks good now.', 0, TY, P ? 66 : big, '#fff', t, .1); c.scale(z, z);
  }
  if (n === 1) {                                    // the light runs along one enormous curve
    const u = (t - 3.5) / 4, a = mix(2.35, 4.05, u);
    macro(c, P ? 5.2 : 6.4, mix(128, 172, u), mix(262, 226, u), 250 + 175 * Math.cos(a), 268 + 132 * Math.sin(a), 78, E.out(prog(t, 3.5, .8)) * (1 - prog(t, 7.2, .3)), 0, [.3 - .1 * u, .32 - .3 * u], -.35 + .6 * u); scrim(c, x0, VW, P ? 60 : -10);
    type(c, P ? 'Almost nothing\nmoves you.' : 'Almost nothing moves you.', 0, P ? 215 : TY, big, '#fff', t, 4.1);
  }
  if (n === 2) {                                    // closer: the star, and the light turning warm
    const u = (t - 7.5) / 3;
    macro(c, (P ? 3.4 : 4.6) * (1 + .12 * u), 250, P ? 290 : 285, mix(150, 275, u), mix(310, 235, u), 100, E.out(prog(t, 7.46, .7)) * (1 - prog(t, 10.15, .35)), clamp(u * 1.6), [.22, -.3 + .42 * u], .3 - .7 * u); scrim(c, x0, VW, P ? 60 : -10);
    type(c, P ? 'So we made\nsomething that does.' : 'So we made something that does.', 0, P ? 215 : TY, P ? 74 : big, '#fff', t, 7.9);
  }
  if (n === 3) { pair = [0, 1].map(i => slit(i, .03)); pair.forEach(p => p.a = .22 + .3 * prog(t, 11.1, .9)) }   // the held breath
  if (n === 4) {                                    // the reveal. act clock = t + 22
    const u = t + 22, rise = E.out(prog(t, 12, 1.5)), fl = Math.exp(-5 * (t - 12));
    c.save(); c.globalAlpha = .25 + .75 * rise; wash(c, 'night', x0, y0 - VH * .12 + VH * .1 * (1 - rise), VW, VH * 1.24, t); c.restore();
    c.fillStyle = `rgba(255,255,255,${.9 * fl})`; c.fillRect(x0, y0, VW, VH);
    const land = d => u > d ? Math.exp(-9 * (u - d)) * Math.cos(16 * (u - d)) : 0, dip = land(34.55) + land(34.82), q = E.io(prog(u, 36, .6));
    const ps = u > 34.12 ? [act(0, u, P), act(1, u, P)] : [], spin = 1 - E.out(prog(t, 12, 2.1)), kick = .5 * (land(34.55) + land(34.82));
    c.save(); c.translate(0, 18 * dip); lockup(c, P, q, E.out(prog(u, 36.5, .7)), (x, y, f) => type(c, 'Flow', x, y, f, '#fff', u, 36.85, { left: true }), { pair: ps, tilt: [.16 * (1 - q) + .3 * spin, -.26 * (1 - q) + 1.05 * spin], turn: .2 * (t - 12) + kick - .5 * q }); c.restore();
    if (u > 36.2) type(c, 'Introducing', 0, P ? -255 : -262, 60, '#fff', u, 36.25);
  }
  if (n === 5) {                                    // act clock = t + .5
    const u = t + .5, a = prog(u, 17.3, .35); product(c, () => ({ a, dy: 0, g: 1 }), false, u); type(c, 'Your product.', 0, 335, 78, INK, u, 17.5);
  }
  if (n === 6) {
    const u = t + .5;
    product(c, i => { const s = i === 0 ? 20.05 : 20.3 + i * .06, q = prog(u, s, .6); return { a: clamp(q * 5), dy: (1 - E.out(q)) * 46, g: Math.max(0, E.back(prog(u, s, .5))) } }, true, u);
    type(c, 'Your product, in Flow.', 0, 335, 78, '#fff', u, 20.45); const ps = [act(0, u, P), act(1, u, P)], fly = 1 - prog(u, 20.3, .22), m = i => ({ pivot: [ps[i].x, ps[i].y], tilt: [.3, .5 * Math.sin(u * 2.2 + i)], depth: 14 * ps[i].s, turn: .3 + .5 * Math.sin(u * 1.7), soft: .9, flat: i ? (u < 20.25 ? '#fff' : COBALT) : ps[0].y < -250 ? '#fff' : COBALT });
    if (fly < 1) { col = COBALT; pair = [{ ...ps[0], a: 1 - fly }] } if (fly > 0) metal(c, [blade(ps[0])], { ...m(0), alpha: fly }); metal(c, [blade({ ...ps[1], s: ps[1].s * 1.15 })], m(1));
  }
  if (n === 7) ['Launch films', 'Product videos', 'Ads for every feed', 'Living logos'].forEach((s, i) => {
    const at = 24 + i * 1.22, x = P ? (i % 2 ? 12 : -432) : -742 + i * 377, y = P ? -400 + (i >> 1) * 405 : -255, W = P ? 420 : 353, H = P ? 310 : 440;
    if (i && t > at && t < at + .62) { c.fillStyle = BLACK; c.fillRect(x0, y0, VW, VH) }
    tile(c, i, t, x, y, W, H, at, [x0, y0, VW, VH]); if (i === 3 && t > at + 1.0 || t > 28.7) type(c, s, x + 4, y + H + 42, P ? 38 : 36, '#fff', t, 28.75 + i * .06, { left: true });
  });
  if (n === 8) {                                    // three words, each moving the way it means
    if (t < 30.9) word(c, 'Calm.', P ? 290 : 380, '#fff', (i, N) => { const e = E.io(prog(t, 29.5 + i * .1, .95)); return { a: e, y: (1 - e) * 60 - 10 * prog(t, 29.5, 1.4) } });
    else if (t < 31.9) { const e = E.out(prog(t, 30.9, .28)), z = mix(2.6, 1, e) + .02 * prog(t, 31.1, .8); c.save(); c.scale(z, z); word(c, 'Bold.', P ? 370 : 560, '#fff', () => ({ a: 1, y: 0 })); c.restore() }
    else word(c, 'Alive.', P ? 300 : 400, '#fff', i => { const u = t - 31.9 - i * .06, k = E.spring(clamp(u / .75)); return { a: u > 0 ? 1 : 0, y: (1 - k) * 330, r: (1 - k) * (i % 2 ? .5 : -.5), sy: 1 + .25 * (1 - k) } });
  }
  if (n === 9) {                                    // act clock = t - 3.5
    const u = t - 3.5, z = P ? 100 : 124, l = ['What do you want', 'people to feel?']; type(c, l.join('\n'), 0, -60, z, '#fff', u, 29.6);
    const W = widthOf(c, l[1], z), y1 = -60 + z * 1.04, on = u < 30.5 || Math.floor((u - 30.5) * 2) % 2 === 0;
    pair = [{ x: W / 2 + 36, y: -60 + z * 1.04, s: 1.25, r: -Math.PI / 2 + .32, sx: 1, sy: 1, a: on ? E.out(prog(u, 29.9, .4)) : 0 }]; look = { k: 1, pivot: [W / 2 + 36, y1], tilt: [.1, .45], depth: 16, turn: .3 + .25 * Math.sin(t * 2), lift: .14, soft: 1.1 };
  }
  if (n === 10) {                                   // end card, then everything but the slits goes dark and the film loops
    const out = 1 - prog(t, 40, .35), b = E.io(prog(t, 40.05, .85)), sun = E.out(prog(t, 36.5, 1.6)) * out, L = endLogo(P);
    const g = c.createRadialGradient(0, VH * .5, 0, 0, VH * .5, VW * .62); g.addColorStop(0, `rgba(221,174,98,${.75 * sun})`); g.addColorStop(.3, `rgba(176,140,152,${.45 * sun})`); g.addColorStop(.6, `rgba(39,72,192,${.5 * sun})`); g.addColorStop(1, 'rgba(39,72,192,0)');
    c.save(); c.translate(0, VH * .5 + (P ? 110 : 0)); c.scale(1.35, .62); c.translate(0, -VH * .5); c.fillStyle = g; c.fillRect(-VW, -VH, VW * 2, VH * 2); c.restore();
    c.globalAlpha = out; lockup(c, P, 1, 1, (x, y, f) => type(c, 'Flow', x, y, f, '#fff', 99, 0, { left: true }), { turn: -.62 + .16 * (t - 36.5), tilt: [0, .22 - .06 * (t - 36.5)] });
    type(c, 'Bring your brand to life.', 0, 100, 56, '#fff', t, 37); type(c, 'ozendigital.co', 0, 180, 36, '#D8D9DE', t, 37.4); c.globalAlpha = 1;
    pair = [0, 1].map(i => { const e = endDash(i, L), s = slit(i, .05); const p = { r: 0, sx: 1, a: 1 }; for (const v of ['x', 'y', 's']) p[v] = mix(e[v], s[v], b); p.sy = mix(1, .05, b); return p }); glow = b; look = { k: 1 - b, pivot: [L.x * (1 - b), L.y * (1 - b)], turn: -.62 + .16 * (t - 36.5), tilt: [0, (.22 - .06 * (t - 36.5)) * (1 - b)], depth: 24 * L.m * (1 - b), lift: .12, soft: 1.1, expo: 1.35 };
  }
  if (pair) {
    c.save(); if (glow) { c.shadowColor = `rgba(90,130,255,${.95 * glow})`; c.shadowBlur = 70 * k * 1.6 } if (!look || look.k < 1 || glow) pair.forEach(p => dash(c, p, col)); c.restore();
    if (look && look.k > 0) { const on = pair.filter(p => p.a > 0); if (on.length) metal(c, on.map(blade), { ...look, alpha: look.k * on[0].a }) }
    if (n === 6 && t > 19.85) { c.font = '500 25px Geist, system-ui, sans-serif'; c.letterSpacing = '-.7px'; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillStyle = '#fff'; c.fillText('Send', pair[0].x, pair[0].y + 1) }
  }
  if (OPT.grain) { c.setTransform(1, 0, 0, 1, 0, 0); c.globalAlpha = 1; c.globalCompositeOperation = 'overlay'; c.fillStyle = c.createPattern(noise(), 'repeat'); c.fillRect(0, 0, w, h); c.globalCompositeOperation = 'source-over' }
  c.restore();
}

/* ---------- key frames for the follow-up (a) and the alternative idea (b) ---------- */
function material(c, w, h, rx, ry, t) {              // the metal on its own, turned by the pointer
  const k = w / 1600, m = Math.min(2.8, h / k / 470); c.save(); c.setTransform(k, 0, 0, k, w / 2, h / 2); wash(c, 'heat', -800, -h / k / 2, 1600, h / k, t); const y = 38 * m;
  metal(c, [mark(0, y, m), ...[0, 1].map(j => blade({ x: (j ? 122 : 1.5) * m, y: y - 175 * m, s: m, r: 0, sx: 1, sy: 1 }))], { pivot: [0, 0], tilt: [ry, rx], depth: 26 * m, turn: rx * .5 + t * .1 });
  c.setTransform(1, 0, 0, 1, 0, 0); c.globalCompositeOperation = 'overlay'; c.fillStyle = c.createPattern(noise(), 'repeat'); c.fillRect(0, 0, w, h); c.restore();
}
function alt(c, w, h, id) {
  const k = w / 1600; c.save(); c.setTransform(k, 0, 0, k, w / 2, h / 2); const T = 99;
  const fill = (f, t = 0) => f[0] === '#' ? (c.fillStyle = f, c.fillRect(-800, -450, 1600, 900)) : wash(c, f, -800, -450, 1600, 900, t);
  const pill = (x, y, sx, sy, f, a = 1) => { c.save(); c.globalAlpha = a; c.translate(x, y); c.scale(sx, sy); rr(c, -250, -80, 500, 160, 80, f); c.restore() };
  if (id[0] === 'a') {
    fill(['mist', 'sky', 'night'][id[1] - 1], 2); const u = [4.75, 7.4, 11][id[1] - 1], s = ['Nervous.', 'Certain.', ''][id[1] - 1], f = id === 'a1' ? INK : '#fff';
    metal(c, [0, 1].map(i => blade(act(i, u, false))), { tilt: [.25, -.2], depth: 26, turn: u }); if (s) type(c, s, 0, 225, 92, f, T, 0);
  }
  if (id === 'b1') { fill(INK); pill(0, -20, 1, 1, '#fff'); type(c, 'Launch', 0, -18, 76, INK, T, 0); type(c, 'One button. One second.', 0, 250, 54, '#fff', T, 0); }
  if (id === 'b2') {
    fill('night', 2); const at = x => [-610 + x * 1180, 210 - 330 * E.spring(x)];
    c.beginPath(); for (let x = 0; x <= 1; x += .01) c.lineTo(...at(x)); c.strokeStyle = 'rgba(255,255,255,.55)'; c.lineWidth = 5; c.stroke();
    [[0, .52, .24, .5], [.11, .38, .5, .6], [.28, .47, .44, .78], [.56, .44, .4, .9], [1, .44, .44, 1]].forEach(([x, sx, sy, a]) => pill(...at(x), sx, sy, '#fff', a));
    type(c, 'Squash', -610, 310, 46, INK, T, 0); type(c, 'Overshoot', -280, -290, 46, '#fff', T, 0); type(c, 'Settle', 570, 0, 46, '#fff', T, 0);
  }
  if (id === 'b3') { fill('sky', 1); pill(0, -20, 1.06, 1.06, '#fff'); type(c, 'Launched', 0, -18, 76, COBALT, T, 0); type(c, 'You didn’t see it. You felt it.', 0, 250, 54, '#fff', T, 0); }
  c.setTransform(1, 0, 0, 1, 0, 0); c.globalCompositeOperation = 'overlay'; c.fillStyle = c.createPattern(noise(), 'repeat'); c.fillRect(0, 0, w, h); c.restore();
}

/* ---------- sound sketch: a drone, a pulse that tightens, silence, then the chord ---------- */
// [time, frequency, length, volume, attack]; frequency 0 = a low hit
const LO = 392, HI = 587.3;
const CUES = [[.02, 73.4, 6, .5, 1.2], [.02, 110, 6, .22, 2], [3.5, 73.4, 5, .55, .8], [3.5, 146.8, 5, .2, 1.5], [7.5, 73.4, 2.9, .7, .5], [7.5, 220, 2.9, .22, 1.6], [7.5, 329.6, 2.9, .16, 2],
  ...[.6, 1.9, 3.2, 4.4, 5.5, 6.5, 7.4, 8.2, 8.9, 9.5, 10].map((t, i) => [t, 0, .35, .3 + i * .05]),
  [12, 0, 1.4, 1.3], [12, 73.4, 4, .8, .01], [12, 146.8, 4, .5, .02], [12, 293.7, 4, .4, .03], [12, 440, 4, .25, .05],
  [12.55, LO, 1.6, .8], [12.55, 0, .3, .5], [12.82, HI, 2.4, .8], [12.82, 0, .3, .5], [14.85, 293.7, 1.6, .25, .2],
  [16.8, 220, .12, .25], [19.78, 0, .6, 1], [19.78, 73.4, 3, .5, .02], ...Array.from({ length: 11 }, (_, i) => [19.92 + i * .06, LO * 2 ** ([0, 2, 4, 7, 9, 12, 14, 16, 19, 21, 24][i] / 12), .3, .15]), [21.4, HI, .9, .4],
  ...[0, 1, 2, 3].flatMap(i => [[24 + i * 1.22, 0, .5, .8], [24 + i * 1.22, [146.8, 174.6, 196, 220][i], 1.2, .4, .01]]),
  [29.5, 220, 1.5, .4, .5], [29.5, 329.6, 1.5, .25, .7], [30.9, 0, 1, 1.3], [30.9, 73.4, 1, .8, .01], [30.9, 146.8, .9, .5, .01], ...[0, 1, 2, 3, 4, 5].map(i => [31.95 + i * .07, LO * 2 ** ([0, 4, 7, 12, 16, 19][i] / 12), .5, .28]), [34, HI, .06, .15], [35, HI, .06, .15], [36, HI, .06, .15],
  [36.5, 73.4, 3.6, .6, .02], [36.5, 146.8, 3.6, .4, .05], [36.5, 293.7, 3.6, .3, .1], [36.5, LO, 1.4, .5], [36.77, HI, 2.6, .5]];
let ac;
function ping([, f, len, v, at = .006]) {
  if (!ac) return; const n = ac.currentTime, o = ac.createOscillator(), g = ac.createGain(); o.type = f ? 'triangle' : 'sine';
  o.frequency.setValueAtTime(f || 110, n); if (!f) o.frequency.exponentialRampToValueAtTime(38, n + .2);
  g.gain.setValueAtTime(.0001, n); g.gain.exponentialRampToValueAtTime(.26 * v, n + at); g.gain.exponentialRampToValueAtTime(.0001, n + Math.max(len, at + .05)); o.connect(g).connect(ac.destination); o.start(n); o.stop(n + len + .1);
}
