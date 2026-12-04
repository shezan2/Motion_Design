/* What is Outtakes: a LinkedIn explainer, 1080x1350 (4:5), 30 fps, about 38 s, sound effects only (a VO cut can follow).
 * Arc: dark hook on a real photographer's shot (a viewfinder hunts and locks on the ball: "Every sideline shot starts
 * with a search", the site's own line) -> the problem -> the lock floods the frame with light and the brackets become
 * the screen card: OUTTAKES -> four client beats and two photographer beats on the live site's real UI (plates from
 * the user's recordings) -> proof: 63 photographers onboard over a mixed-sport grid, the opening shot back in the centre
 * -> "Stories told through frames." -> OUTTAKES, outtakes.sg. Copy and claims are the site's (outtakes.sg, 4 Dec 2026).
 * All timing lives in T (L0013). Every frame is a pure function of t.
 */
(function () {
  const C = Curves;
  const W = 1080, H = 1350, FPS = 30;
  const COL = { ground: '#e5e9ec', ink: '#121214', green: '#4bff2c', sub: '#5b6168', dark: '#0f0f11',
                page: '#e5e9ec', sheet: '#f2f3f5', dash: '#edeef0', tg: '#9cc48a' };
  let E = null;
  const IMG = {};

  // ------------------------------------------------------------------ timing (film frames at 30 fps), one table
  const T = {
    // hook: the viewfinder hunts, then locks on the ball; the title builds; then the problem replaces it
    hunt1: 4, hunt2: 24, hunt3: 46, focus: 54, h1: 6, h2: 13, pb: 105,
    // the problem, shown: three DMs go out, one 'Seen', the typing dots start and stop; no answer
    dm1: 119, dm2: 130, dm3: 141, seen: 151, typing: 156, typingEnd: 171,
    // turn: the lock floods the frame with light, the brackets open into the screen card; OUTTAKES
    turn: 185, s0: 200,
    // for athletes and teams
    c1: 290, tapCard: 384, profile: 387,
    c2: 387, swoop1: 405, swoop1End: 429, swoop2: 452, swoop2End: 470, tapBook: 477, sheetIn: 481, sheet: 491,
    c3: 480, toDates: 497, toDatesEnd: 517, tapDate: 540, vswitch: 577, checkout: 585,
    c4: 580, glide: 615, glideEnd: 635, mark: 640, markLen: 14, hswitch1: 686, dash: 696,
    // for photographers
    p1: 690, hswitch2: 814, tg: 824,
    p2: 818, tgMark: 856,
    // proof, then the payoff line and the lockup (one beat drop on the lock, then silence: L0001)
    proof: 910, count: 930, countEnd: 960,
    end: 1040, lock: 1092, url: 1100, last: 1140,
  };
  const HOOKS = [
    { f: T.h1, lines: [['EVERY SIDELINE SHOT', '#ffffff'], ['STARTS WITH A SEARCH.', COL.green]] },
    { f: T.pb, lines: [['UNTIL NOW, IT MEANT', '#ffffff'], ['DMs AND GUESSWORK.', COL.green]] },
  ];
  const STEPS = [
    { f: T.s0, chip: null, title: 'OUTTAKES', sub: "Singapore's sports photographers, in one searchable place." },
    { f: T.c1, chip: 'FOR ATHLETES AND TEAMS', title: 'FIND BY SPORT', sub: 'Search by sport, budget and date.' },
    { f: T.c2, chip: 'FOR ATHLETES AND TEAMS', title: 'SEE THE WORK', sub: 'Photos, prices and free dates.' },
    { f: T.c3, chip: 'FOR ATHLETES AND TEAMS', title: 'BOOK IN ONE PLACE', sub: 'No booking fees for clients.' },
    { f: T.c4, chip: 'FOR ATHLETES AND TEAMS', title: 'PAYMENT HELD SAFE', sub: 'Paid out once you have your photos.' },
    { f: T.p1, chip: 'FOR PHOTOGRAPHERS', title: 'SHOOT, GET BOOKED, GET PAID.', sub: 'Free to join. You set the prices.' },
    { f: T.p2, chip: 'FOR PHOTOGRAPHERS', title: 'BOOKINGS ON TELEGRAM', sub: 'New bookings, payments and payouts.' },
  ];
  const SLOT = { chip: 96, title: 178, sub: 252 };
  const CARD = { x: 60, y: 330, w: 960, h: 940, r: 44 };
  const PAD = 130;

  // the hero shot (shutterfiq, football at night): cover-cropped into 4:5; the ball and the faces, in source pixels
  const HERO = { key: 'hero', cx: 1230, cy: 800, s: 1350 / 1600, ball: [1072, 1324, 72], face1: [1052, 490], knee: [1412, 900] };
  // the proof grid: mixed sports, never two of one sport side by side (L0003); the hero returns in the centre
  const TILES = [['rugby3', 0.55, 0.5], ['bball', 0.45, 0.62], ['padel', 0.45, 0.45],
                 ['floorball', 0.45, 0.55], ['hero', 0.45, 0.6], ['sepak', 0.45, 0.4],
                 ['silat', 0.5, 0.6], ['rugby6', 0.5, 0.6], ['football2', 0.55, 0.55]];
  const FILES = { hero: 'assets/shutterfiq-football-night.jpg', rugby3: 'assets/teaser-more-3.jpg', bball: 'assets/char-basketball-kid.jpg',
                  padel: 'assets/teaser-more-14.jpg', floorball: 'assets/char-floorball-huddle.jpg', sepak: 'assets/teaser-more-15.jpg',
                  silat: 'assets/teaser-more-2.jpg', rugby6: 'assets/teaser-more-6.jpg', football2: 'assets/sukishotz-football-celebration.jpg',
                  grid: 'plates/grid_long.jpg', profile: 'plates/profile_long.jpg', checkout: 'plates/checkout_long.jpg',
                  sheet45: 'plates/sheet_45.jpg', sheet100: 'plates/sheet_100.jpg', dash: 'plates/dash.jpg' };
  const TILE = { x0: 60, y0: 560, w: 312, h: 235, gap: 12 };

  // the card's content: segments of the real UI and the slides between them. Cameras: [frame, cx, cy, zoom, curve, dip]
  // in each plate's own pixels; card centre (540, 800).
  const SHEET_SCROLL = 156, CO_DY = 342;
  const CAM = {
    grid: [[T.turn, 1194, 1231, 0.39], [T.c1, 1194, 1240, 0.41, 'lin'], [T.c1 + 32, 1193, 1405, 1.0, 'SCR'], [T.profile, 1193, 1415, 1.05, 'lin']],
    profile: [[T.profile, 522, 1150, 0.92], [T.swoop1, 532, 1160, 0.96, 'lin'], [T.swoop1End, 1930, 1975, 1.0, 'io', 0.36],
              [T.swoop2, 1930, 1962, 1.05, 'lin'], [T.swoop2End, 524, 1300, 1.0, 'io', 0.4], [T.sheetIn, 526, 1305, 1.02, 'lin']],
    sheet: [[T.sheet, 447.5, 600, 1.0], [T.toDates, 447.5, 612, 1.02, 'lin'], [T.toDatesEnd, 447.5, 760, 1.04, 'io'], [T.vswitch, 447.5, 770, 1.06, 'lin']],
    checkout: [[T.checkout, 1754, 900, 1.08], [T.glide, 1754, 920, 1.1, 'lin'], [T.glideEnd, 1754, 1500, 1.1, 'io'], [T.hswitch1, 1754, 1506, 1.12, 'lin']],
    dash: [[T.dash, 384, 790, 1.22], [T.hswitch2, 390, 800, 1.3, 'lin']],
    tg: [[T.tg, 523, 1111, 0.95], [T.proof, 523, 1118, 0.98, 'lin']],
  };
  const SEGS = [['grid', T.turn, T.profile], ['profile', T.profile, T.sheetIn], ['ps', T.sheetIn, T.sheet], ['sheet', T.sheet, T.vswitch], ['vs', T.vswitch, T.checkout],
                ['checkout', T.checkout, T.hswitch1], ['hs1', T.hswitch1, T.dash], ['dash', T.dash, T.hswitch2], ['hs2', T.hswitch2, T.tg],
                ['tg', T.tg, T.end]];
  const SWITCH = { ps: ['profile', 'sheet', 'v'], vs: ['sheet', 'checkout', 'v'], hs1: ['checkout', 'dash', 'h'], hs2: ['dash', 'tg', 'h'] };
  const BG = { grid: COL.page, profile: COL.page, sheet: COL.sheet, checkout: COL.page, dash: COL.dash, tg: COL.tg };
  const TGMAP = [[T.tg, 140], [T.tg + 11, 151], [T.tg + 23, 163], [T.end, 200]];
  const TAPS = [
    { press: T.tapCard, seg: 'grid', p: [1193, 1360], from: [1000, 1330], rect: [843, 1130, 700, 600], bg: COL.page, s: 0.025 },
    { press: T.tapBook, seg: 'profile', p: [527, 1377], from: [980, 1330], rect: [333, 1336, 387, 83], bg: COL.page },
    { press: T.tapDate, seg: 'sheet', p: [801, 996], from: [1010, 1330] },
  ];
  // markers under the site's own words (highlighted, not changed): the payment line at checkout, the bot's list
  const MARK_CO = [[1428, 1349 + CO_DY, 2022, 1384 + CO_DY], [1428, 1384 + CO_DY, 1519, 1414 + CO_DY]];
  const MARK_TG = [[872, 1158, 934, 1198], [46, 1203, 734, 1243]];

  // ------------------------------------------------------------------ helpers
  const prog = (f, a, d) => C.clamp((f - a) / d);
  const mix = (a, b, u) => a + (b - a) * u;
  const font = (fam, px) => `${px}px "${fam}"`;
  const SCR = C.bezier(0.3, 0.0, 0.1, 1.0);
  const CURVE = { lin: (u) => u, io: C.easeInOutCubic, MORPH: C.MORPH, SCR };
  function rr(ctx, x, y, w, h, r) { ctx.beginPath(); ctx.roundRect(x, y, w, h, Math.max(0, Math.min(r, w / 2, h / 2))); }
  function canvasOf(w, h) {
    const c = document.createElement('canvas');
    c.width = Math.max(1, Math.ceil(w * E.scale)); c.height = Math.max(1, Math.ceil(h * E.scale));
    const x = c.getContext('2d'); x.setTransform(E.scale, 0, 0, E.scale, 0, 0);
    return [c, x];
  }
  function tmp(name, w, h) {
    const key = 'tmp_' + name, cw = Math.ceil(w * E.scale), ch = Math.ceil(h * E.scale);
    let c = E.cache[key];
    if (!c || c.width < cw || c.height < ch) { c = document.createElement('canvas'); c.width = cw; c.height = ch; E.cache[key] = c; }
    const x = c.getContext('2d'); x.setTransform(1, 0, 0, 1, 0, 0); x.clearRect(0, 0, c.width, c.height);
    x.setTransform(E.scale, 0, 0, E.scale, 0, 0);
    return [c, x];
  }
  function textSprite(lines, px, fam, pad = 30, lead = 0.86) {
    const [m] = canvasOf(4, 4); const mx = m.getContext('2d'); mx.font = font(fam, px);
    const widths = lines.map((ln) => ln.reduce((s, [t]) => s + mx.measureText(t).width, 0));
    const asc = px * 0.80, desc = px * 0.06, lh = px * lead;
    const w = Math.max(...widths) + pad * 2 + px * 0.2, h = asc + desc + lh * (lines.length - 1) + pad * 2;
    const [c, x] = canvasOf(w, h); x.font = font(fam, px); x.textBaseline = 'alphabetic';
    lines.forEach((ln, i) => {
      let xx = (w - widths[i]) / 2; const yy = pad + asc + i * lh;
      for (const [t, col] of ln) { x.fillStyle = col; x.fillText(t, xx, yy); xx += x.measureText(t).width; }
    });
    return { c, w, h, tw: Math.max(...widths) };
  }
  function measure(text, fam, px) { const [m] = canvasOf(4, 4); const mx = m.getContext('2d'); mx.font = font(fam, px); return mx.measureText(text).width; }
  function fit(texts, fam, maxW, maxPx) { let px = maxPx; while (px > 24 && Math.max(...texts.map((t) => measure(t, fam, px))) > maxW) px -= 2; return px; }
  function blit(ctx, spr, cx, cy, sc = 1, a = 1, blur = 0) {
    if (a <= 0.001) return;
    ctx.save(); ctx.globalAlpha = a;
    if (blur > 0.2) ctx.filter = `blur(${blur * E.scale}px)`;
    ctx.drawImage(spr.c, cx - spr.w * sc / 2, cy - spr.h * sc / 2, spr.w * sc, spr.h * sc);
    ctx.restore();
  }
  function glow(ctx, cx, cy, rx, ry, rgb, a) {
    ctx.save(); ctx.translate(cx, cy); ctx.scale(1, ry / rx);
    const g = ctx.createRadialGradient(0, 0, 0, 0, 0, rx);
    g.addColorStop(0, `rgba(${rgb},${a})`); g.addColorStop(1, `rgba(${rgb},0)`);
    ctx.fillStyle = g; ctx.fillRect(-rx, -rx, rx * 2, rx * 2); ctx.restore();
  }
  function grain(ctx, f, a) {
    const g = E.cache.grain; if (!g) return;
    const ox = Math.floor(C.hash(f) * 200), oy = Math.floor(C.hash(f + 77) * 200);
    ctx.save(); ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.globalAlpha = a; ctx.globalCompositeOperation = 'overlay';
    for (let y = -oy; y < E.height; y += g.height) for (let x = -ox; x < E.width; x += g.width) ctx.drawImage(g, x, y);
    ctx.restore();
  }
  function cover(ctx, im, x, y, w, h, fx, fy, zoom = 1) {      // fx, fy: focus as a fraction of the image
    const k = Math.max(w / im.width, h / im.height) * zoom, sw = w / k, sh = h / k;
    const sx = C.clamp(fx * im.width - sw / 2, 0, im.width - sw), sy = C.clamp(fy * im.height - sh / 2, 0, im.height - sh);
    ctx.drawImage(im, sx, sy, sw, sh, x, y, w, h);
  }
  async function load(src) {
    const im = new Image(); im.src = src;
    try { await im.decode(); } catch (e) { throw new Error('image failed: ' + src); }
    return im;
  }
  function remap(keys, f) {
    if (f <= keys[0][0]) return keys[0][1];
    for (let i = 1; i < keys.length; i++) if (f <= keys[i][0]) {
      const [a, pa] = keys[i - 1], [b, pb] = keys[i]; return pa + (pb - pa) * (f - a) / (b - a);
    }
    return keys[keys.length - 1][1];
  }
  const tgFrame = (f) => Math.max(140, Math.min(200, Math.floor(remap(TGMAP, f) + 1e-6)));
  const tgSrc = (n) => `plates/tg/${String(n).padStart(4, '0')}.jpg`;
  const LRU = new Map();
  async function need(src) {
    if (LRU.has(src)) return;
    LRU.set(src, await load(src)); while (LRU.size > 10) LRU.delete(LRU.keys().next().value);
  }

  // ------------------------------------------------------------------ camera
  function camAt(keys, f) {
    if (f <= keys[0][0]) return { x: keys[0][1], y: keys[0][2], z: keys[0][3] };
    for (let i = 1; i < keys.length; i++) {
      const k1 = keys[i];
      if (f <= k1[0] || i === keys.length - 1) {
        const k0 = keys[i - 1], u = C.clamp((f - k0[0]) / (k1[0] - k0[0]));
        const e = (CURVE[k1[4] || 'io'])(u);
        let z = k0[3] * Math.pow(k1[3] / k0[3], e);
        if (k1[5]) z *= 1 - k1[5] * Math.sin(Math.PI * e);
        return { x: mix(k0[1], k1[1], e), y: mix(k0[2], k1[2], e), z };
      }
    }
  }
  const segAt = (f) => SEGS.find(([, a, b]) => f >= a && f < b) || null;
  const segEnd = (seg) => SEGS.find((s) => s[0] === seg)[2];
  function toScreen(seg, p, f) {
    const cam = camAt(CAM[seg], f);
    return [CARD.x + CARD.w / 2 + (p[0] - cam.x) * cam.z, CARD.y + CARD.h / 2 + (p[1] - cam.y) * cam.z];
  }
  const switchU = (seg, f) => { const s = SEGS.find((q) => q[0] === seg); return C.easeInOutCubic(prog(f, s[1], s[2] - s[1])); };

  // ------------------------------------------------------------------ the hero shot and the viewfinder
  function heroScale(f) { return HERO.s * (1 + 0.05 * prog(f, 0, T.turn + 20)); }
  function heroPt(sx, sy, f) { const s = heroScale(f); return [540 + (sx - HERO.cx) * s, 675 + (sy - HERO.cy) * s]; }
  function drawHero(ctx, f) {
    const im = IMG.hero, s = heroScale(f);
    const focus = C.easeOutCubic(prog(f, T.hunt3, T.focus + 6 - T.hunt3));
    const blur = 24 * (1 - focus) + 7 * C.easeInOutCubic(prog(f, T.pb, 14));
    const bright = 0.42 + 0.5 * focus - 0.36 * C.easeInOutCubic(prog(f, T.pb, 16));
    ctx.save();
    ctx.filter = `blur(${blur * E.scale}px) brightness(${bright})`;
    ctx.drawImage(im, 540 - HERO.cx * s, 675 - HERO.cy * s, im.width * s, im.height * s);
    ctx.restore();
    const g = ctx.createLinearGradient(0, 0, 0, 560);               // the title reads on the shot's dark top
    g.addColorStop(0, 'rgba(15,15,17,0.86)'); g.addColorStop(1, 'rgba(15,15,17,0)');
    ctx.fillStyle = g; ctx.fillRect(0, 0, W, 560);
  }
  // the bracket box at frame f: hunts face -> knee -> ball, locks on the ball (exactly on it: L0002), then opens into the card
  function bracketBox(f) {
    const box = (pt, size) => { const [x, y] = heroPt(pt[0], pt[1], f), s = size * heroScale(f); return [x - s / 2, y - s / 2, s, s]; };
    const A = box(HERO.face1, 190), B = box(HERO.knee, 230), Cb = box([HERO.ball[0], HERO.ball[1]], HERO.ball[2] * 2 + 34);
    const lerpB = (p, q, u) => p.map((v, i) => mix(v, q[i], u));
    let b = A;
    if (f >= T.hunt1) b = lerpB(A, B, C.easeInOutCubic(prog(f, T.hunt2 - 8, 14)));
    if (f >= T.hunt2 + 6) b = lerpB(B, Cb, C.easeInOutCubic(prog(f, T.hunt3, T.focus - T.hunt3)));
    if (f >= T.turn) b = lerpB(Cb, [CARD.x, CARD.y, CARD.w, CARD.h], C.MORPH(prog(f, T.turn, 18)));
    return b;
  }
  function drawBrackets(ctx, f) {
    if (f > T.turn + 28) return;
    const a = (f < T.turn ? C.easeOutCubic(prog(f, 0, 4)) * (1 - C.easeInCubic(prog(f, T.pb, 8))) : C.easeOutCubic(prog(f, T.turn, 4)))
              * (1 - prog(f, T.turn + 18, 10));
    if (a <= 0.01) return;
    const [x, y, w, h] = bracketBox(f);
    const locked = f >= T.focus && f < T.pb;
    const sq = locked ? 1 - 0.06 * Math.sin(Math.PI * prog(f, T.focus, 4)) : 1;     // the lock: a 2-frame squeeze
    const cx = x + w / 2, cy = y + h / 2, ww = w * sq, hh = h * sq, L = Math.min(46, ww * 0.28);
    ctx.save(); ctx.globalAlpha = a; ctx.lineWidth = 6; ctx.lineCap = 'square';
    ctx.strokeStyle = locked || f >= T.turn ? COL.green : '#ffffff';
    const X0 = cx - ww / 2, Y0 = cy - hh / 2, X1 = cx + ww / 2, Y1 = cy + hh / 2;
    ctx.beginPath();
    ctx.moveTo(X0, Y0 + L); ctx.lineTo(X0, Y0); ctx.lineTo(X0 + L, Y0);
    ctx.moveTo(X1 - L, Y0); ctx.lineTo(X1, Y0); ctx.lineTo(X1, Y0 + L);
    ctx.moveTo(X1, Y1 - L); ctx.lineTo(X1, Y1); ctx.lineTo(X1 - L, Y1);
    ctx.moveTo(X0 + L, Y1); ctx.lineTo(X0, Y1); ctx.lineTo(X0, Y1 - L);
    ctx.stroke(); ctx.restore();
  }
  function drawHookTitle(ctx, f) {
    if (f > T.turn + 14) return;
    const roll = 12, dist = 150;
    ctx.save(); ctx.beginPath(); ctx.rect(0, 90, W, 300); ctx.clip();
    HOOKS.forEach((hk, k) => {
      const next = k + 1 < HOOKS.length ? HOOKS[k + 1].f : T.turn;
      if (f < hk.f - 1 || f > next + roll) return;
      const out = (g) => -dist * C.easeInOutCubic(prog(g, next, roll));
      hk.lines.forEach(([t], li) => {
        const t0 = hk.f + li * 5, spr = E.cache.hook[k][li];
        const inn = k === 0 ? C.LAND(prog(f, t0, 12)) : C.easeInOutCubic(prog(f, hk.f, roll));
        const dy = k === 0 ? 30 * (1 - inn) : dist * (1 - inn);
        const bl = k === 0 ? 10 * (1 - C.easeOutCubic(prog(f, t0, 7))) : 0;
        const a = (k === 0 ? C.easeOutCubic(prog(f, t0, 5)) : 1) * (1 - prog(f, next + 4, 8));
        blit(ctx, spr, 540, 190 + li * E.cache.hookLh + dy + out(f), 1, a, bl);
      });
    });
    ctx.restore();
  }

  // ------------------------------------------------------------------ the problem, shown: DMs with no answer
  const DMS = [['Hi! Do you shoot floorball?', 'dm1'], ['How much for one match?', 'dm2'], ['Free this Saturday?', 'dm3']];
  function drawDMs(ctx, f) {
    if (f < T.dm1 - 1 || f > T.turn + 4) return;
    const out = C.easeInCubic(prog(f, T.turn - 8, 10)), drift = -0.5 * (f - T.dm1) - 60 * out;
    const R = 980, px = 30, bh = 84, gap = 22, y0 = 640;
    ctx.save(); ctx.globalAlpha = 1 - out;
    if (out > 0.01) ctx.filter = `blur(${8 * out * E.scale}px)`;
    DMS.forEach(([t, key], i) => {
      const t0 = T[key]; if (f < t0) return;
      const u = C.SETTLE_SOFT(prog(f, t0, 10)), a = C.easeOutCubic(prog(f, t0, 4));
      const spr = E.cache.dm[i], bw = spr.tw + px * 2, y = y0 + i * (bh + gap) + drift + 24 * (1 - C.easeOutCubic(prog(f, t0, 8)));
      ctx.save(); ctx.globalAlpha *= a; ctx.translate(R, y + bh / 2); ctx.scale(mix(0.82, 1, u), mix(0.82, 1, u)); ctx.translate(-R, -(y + bh / 2));
      ctx.fillStyle = 'rgba(255,255,255,0.96)'; ctx.beginPath();
      ctx.roundRect(R - bw, y, bw, bh, [bh / 2, bh / 2, 10, bh / 2]); ctx.fill();
      ctx.drawImage(spr.c, R - bw + px - spr.pad, y + bh / 2 - spr.h / 2, spr.w, spr.h);
      ctx.restore();
    });
    const ySeen = y0 + 3 * (bh + gap) - 6 + drift;                  // 'Seen' under the last one
    if (f >= T.seen) blit(ctx, E.cache.seen, R - E.cache.seen.tw / 2 - 4, ySeen + 14, 1, 0.8 * C.easeOutCubic(prog(f, T.seen, 6)), 0);
    if (f >= T.typing && f < T.typingEnd + 6) {                     // their typing dots start ... and stop
      const a = C.easeOutCubic(prog(f, T.typing, 5)) * (1 - C.easeInCubic(prog(f, T.typingEnd, 6)));
      const s = mix(0.8, 1, C.SETTLE_SOFT(prog(f, T.typing, 10))), x0 = 100, y = ySeen + 62, bw = 150, h = 76;
      ctx.save(); ctx.globalAlpha *= a; ctx.translate(x0, y + h / 2); ctx.scale(s, s); ctx.translate(-x0, -(y + h / 2));
      ctx.fillStyle = 'rgba(70,72,78,0.92)'; ctx.beginPath(); ctx.roundRect(x0, y, bw, h, [h / 2, h / 2, h / 2, 10]); ctx.fill();
      for (let k = 0; k < 3; k++) {
        const ph = 0.5 + 0.5 * Math.sin((f - T.typing) / 2.2 - k * 1.1);
        ctx.fillStyle = `rgba(255,255,255,${0.35 + 0.55 * ph})`; ctx.beginPath(); ctx.arc(x0 + 43 + k * 32, y + h / 2 - 5 * ph, 10, 0, Math.PI * 2); ctx.fill();
      }
      ctx.restore();
    }
    ctx.restore();
  }

  // ------------------------------------------------------------------ the card content
  function page(x, im, cam, w, h, ox = 0, oy = 0, sx = 0, sy = 0, clip = null) {
    const k = cam.z, cx = PAD + w / 2 + sx, cy = PAD + h / 2 + sy;
    let x0 = cam.x - (w / 2 + PAD + sx) / k - ox, x1 = cam.x + (w / 2 + PAD - sx) / k - ox;
    let y0 = cam.y - (h / 2 + PAD + sy) / k - oy, y1 = cam.y + (h / 2 + PAD - sy) / k - oy;
    const [cx0, cy0, cx1, cy1] = clip || [0, 0, im.width, im.height];
    x0 = Math.max(x0, cx0); y0 = Math.max(y0, cy0); x1 = Math.min(x1, cx1); y1 = Math.min(y1, cy1);
    if (x1 <= x0 || y1 <= y0) return;
    x.drawImage(im, x0, y0, x1 - x0, y1 - y0, cx + (x0 + ox - cam.x) * k, cy + (y0 + oy - cam.y) * k, (x1 - x0) * k, (y1 - y0) * k);
  }
  function pressed(x, im, cam, w, h, tap, f) {
    if (!tap.rect) return;
    const d = f - (tap.press + 1); if (d < 0 || d > 7) return;
    const s = 1 - (tap.s || 0.04) * Math.sin(Math.PI * d / 7);
    const [rx, ry, rw, rh] = tap.rect, k = cam.z, cx = PAD + w / 2, cy = PAD + h / 2;
    const sx = cx + (rx - cam.x) * k, sy = cy + (ry - cam.y) * k, sw = rw * k, sh = rh * k;
    x.save(); x.fillStyle = tap.bg; x.fillRect(sx - 2, sy - 2, sw + 4, sh + 4);
    x.drawImage(im, rx, ry, rw, rh, sx + sw * (1 - s) / 2, sy + sh * (1 - s) / 2, sw * s, sh * s);
    x.restore();
  }
  function markers(x, cam, w, h, sx, sy, rects, f0, len, f) {
    const k = cam.z, ox0 = PAD + w / 2 + sx, oy0 = PAD + h / 2 + sy, m0 = Math.max(2, Math.round(len / 4));
    const mk = (r, u) => { if (u > 0) x.fillRect(ox0 + (r[0] - cam.x) * k, oy0 + (r[1] - cam.y) * k, (r[2] - r[0]) * k * u, (r[3] - r[1]) * k); };
    x.save(); x.globalCompositeOperation = 'multiply'; x.fillStyle = 'rgba(75,255,44,0.6)';
    if (rects === MARK_TG) { mk(rects[0], C.easeOutCubic(prog(f, f0, m0))); mk(rects[1], C.easeInOutCubic(prog(f, f0 + m0, len - m0))); }
    else { mk(rects[0], C.easeInOutCubic(prog(f, f0, len - 4))); mk(rects[1], C.easeOutCubic(prog(f, f0 + len - 4, 4))); }
    x.restore();
  }
  // one segment's picture into the content canvas, shifted by (sx, sy) screen pixels
  function drawSeg(x, seg, f, w, h, sx = 0, sy = 0) {
    const cam = camAt(CAM[seg], f);
    x.save(); x.fillStyle = BG[seg]; x.fillRect(PAD + sx - PAD, PAD + sy - PAD, w + PAD * 2, h + PAD * 2); x.restore();
    const tapsHere = (im) => { if (!sx && !sy) for (const tp of TAPS) if (tp.seg === seg) pressed(x, im, cam, w, h, tp, f); };
    if (seg === 'grid' || seg === 'profile' || seg === 'dash') { page(x, IMG[seg], cam, w, h, 0, 0, sx, sy); tapsHere(IMG[seg]); }
    else if (seg === 'sheet') {
      page(x, IMG.sheet45, cam, w, h, 0, 0, sx, sy);
      if (f >= T.tapDate + 1) page(x, IMG.sheet100, cam, w, h, 0, SHEET_SCROLL, sx, sy, [0, 112, 895, 1311]);   // the date ring, same content
    } else if (seg === 'checkout') {
      page(x, IMG.checkout, cam, w, h, 0, 0, sx, sy); markers(x, cam, w, h, sx, sy, MARK_CO, T.mark, T.markLen, f);
    } else if (seg === 'tg') {
      const im = LRU.get(tgSrc(tgFrame(f))); if (im) page(x, im, cam, w, h, 0, 0, sx, sy);
      markers(x, cam, w, h, sx, sy, MARK_TG, T.tgMark, 12, f);
    }
  }
  function drawContent(x, seg, f, w, h) {
    if (!SWITCH[seg]) { drawSeg(x, seg, f, w, h); return; }
    const [from, to, dir] = SWITCH[seg], u = switchU(seg, f), gap = 60, D = (dir === 'h' ? w : h) + gap, off = D * u;
    const a = SEGS.find((q) => q[0] === seg);
    if (dir === 'h') { drawSeg(x, from, a[1] - 0.01, w, h, -off, 0); drawSeg(x, to, a[2], w, h, D - off, 0); }
    else { drawSeg(x, from, a[1] - 0.01, w, h, 0, -off); drawSeg(x, to, a[2], w, h, 0, D - off); }
  }
  function drawCardAt(ctx, f, rect, contentAlpha = 1, photo = null, photoA = 1) {
    const sg = segAt(f); if (!sg) return;
    const [seg, a, b] = sg, w = CARD.w, h = CARD.h;
    const [c, x] = tmp('card', w + PAD * 2, h + PAD * 2);
    x.imageSmoothingEnabled = true; x.imageSmoothingQuality = 'high';
    drawContent(x, seg, f, w, h);
    let vx = 0, vy = 0;
    if (SWITCH[seg]) {
      const d = (switchU(seg, f + 0.5) - switchU(seg, f - 0.5)) * ((SWITCH[seg][2] === 'h' ? w : h) + 60);
      if (SWITCH[seg][2] === 'h') vx = -d; else vy = -d;
    } else if (f - 0.5 >= a && f + 0.5 < b) {
      const c0 = camAt(CAM[seg], f - 0.5), c1 = camAt(CAM[seg], f + 0.5), z = camAt(CAM[seg], f).z;
      vx = -(c1.x - c0.x) * z; vy = -(c1.y - c0.y) * z;
    }
    const k = rect.w / w;                                         // the card may be shrinking (proof morph)
    const SHUTTER = window.HTB_SHUTTER || 0.5, len = Math.min(2 * PAD - 10, Math.hypot(vx, vy) * SHUTTER) * k;
    ctx.save();
    ctx.shadowColor = 'rgba(10,12,16,0.22)'; ctx.shadowBlur = 70 * k * E.scale; ctx.shadowOffsetY = 26 * k * E.scale;
    ctx.fillStyle = BG[seg] || COL.page; rr(ctx, rect.x, rect.y, rect.w, rect.h, rect.r); ctx.fill();
    ctx.restore();
    ctx.save(); rr(ctx, rect.x, rect.y, rect.w, rect.h, rect.r); ctx.clip();
    if (!photo || photoA < 1) {
      const K = len > 3 ? Math.min(28, Math.ceil(len / 3)) : 1;
      const ux = len > 0 ? vx / Math.hypot(vx, vy) : 0, uy = len > 0 ? vy / Math.hypot(vx, vy) : 0;
      for (let i = 0; i < K; i++) {
        const s = K === 1 ? 0 : (i / (K - 1) - 0.5) * len;
        ctx.globalAlpha = contentAlpha / (i + 1);
        ctx.drawImage(c, 0, 0, (w + PAD * 2) * E.scale, (h + PAD * 2) * E.scale,
                      rect.x - PAD * k + ux * s, rect.y - PAD * k + uy * s, (w + PAD * 2) * k, (h + PAD * 2) * k);
      }
    }
    if (photo) { ctx.globalAlpha = photoA; cover(ctx, IMG[photo[0]], rect.x, rect.y, rect.w, rect.h, photo[1], photo[2], 1.0); }
    ctx.restore();
    ctx.save(); rr(ctx, rect.x + 1, rect.y + 1, rect.w - 2, rect.h - 2, rect.r - 1);
    ctx.strokeStyle = 'rgba(255,255,255,0.85)'; ctx.lineWidth = 2; ctx.stroke(); ctx.restore();
  }

  // ------------------------------------------------------------------ the finger (parks, presses, lifts; no rings)
  function drawFinger(ctx, tap, f) {
    const appear = tap.press - 16, park = tap.press - 6;
    if (f < appear || f > tap.press + 9) return;
    const tgt = toScreen(tap.seg, tap.p, Math.min(f, segEnd(tap.seg) - 0.01));
    const u = C.easeOutCubic(prog(f, appear, park - appear));
    const [x0, y0] = tap.from, dx = tgt[0] - x0, dy = tgt[1] - y0, d = Math.hypot(dx, dy) || 1;
    const bx = (x0 + tgt[0]) / 2 + (dy / d) * d * 0.16, by = (y0 + tgt[1]) / 2 - (dx / d) * d * 0.16;
    let x = (1 - u) ** 2 * x0 + 2 * (1 - u) * u * bx + u * u * tgt[0];
    let y = (1 - u) ** 2 * y0 + 2 * (1 - u) * u * by + u * u * tgt[1];
    const lift = prog(f, tap.press + 3, 6);
    x += 18 * C.easeInCubic(lift); y += 26 * C.easeInCubic(lift);
    const squash = f < tap.press ? 0 : f < tap.press + 2 ? prog(f, tap.press, 2) : 1 - prog(f, tap.press + 3, 3);
    const sc = mix(1.55, 1.0, u) * (1 - 0.18 * squash);
    const a = 0.95 * prog(f, appear, 4) * (1 - lift);
    if (a <= 0.01) return;
    ctx.save(); ctx.globalAlpha = a;
    ctx.shadowColor = 'rgba(10,12,16,0.28)'; ctx.shadowBlur = 18 * E.scale; ctx.shadowOffsetY = 6 * E.scale;
    ctx.fillStyle = `rgba(18,18,20,${0.26 + 0.12 * squash})`; ctx.beginPath(); ctx.arc(x, y, 40 * sc, 0, Math.PI * 2); ctx.fill();
    ctx.shadowColor = 'transparent';
    ctx.strokeStyle = 'rgba(255,255,255,0.95)'; ctx.lineWidth = 4; ctx.stroke();
    ctx.restore();
  }

  // ------------------------------------------------------------------ the slot: section chip, title, sub line
  function drawSlot(ctx, f) {
    if (f < T.s0 || f >= T.proof + 14) return;
    const roll = 12, dist = 104;
    let i = -1; for (let k = 0; k < STEPS.length; k++) if (f >= STEPS[k].f) i = k;
    // chip: pops in with the first client beat; rolls when the side changes
    const chips = STEPS.map((s, k) => [s.chip, s.f]).filter(([c, f0], k, arr) => c && (k === 0 || arr[k - 1][0] !== c));
    ctx.save(); ctx.beginPath(); ctx.rect(0, SLOT.chip - 30, W, 60); ctx.clip();
    chips.forEach(([c, f0], k) => {
      const next = k + 1 < chips.length ? chips[k + 1][1] : 1e9;
      if (f < f0 || f > next + roll) return;
      const spr = E.cache.chips[c];
      const pos = k === 0 ? 0 : 50 * (1 - C.easeInOutCubic(prog(f, f0, roll)));
      const out = -50 * C.easeInOutCubic(prog(f, next, roll));
      const pop = k === 0 ? C.SETTLE_SOFT(prog(f, f0, 10)) : 1;
      const y = SLOT.chip + pos + out;
      ctx.save(); ctx.translate(540, y); ctx.scale(pop, pop);
      ctx.fillStyle = COL.green; rr(ctx, -spr.tw / 2 - 22, -22, spr.tw + 44, 44, 22); ctx.fill();
      ctx.restore();
      blit(ctx, spr, 540, y + 1, pop, 1, 0);
    });
    ctx.restore();
    ctx.save(); ctx.beginPath(); ctx.rect(0, SLOT.title - 56, W, 112); ctx.clip();
    for (let k = 0; k <= i; k++) {
      const t0 = STEPS[k].f + 2, next = k + 1 < STEPS.length ? STEPS[k + 1].f + 2 : 1e9;
      if (f > next + roll) continue;
      const pos = (g) => (g < next ? dist * (1 - C.easeInOutCubic(prog(g, t0, roll))) : -dist * C.easeInOutCubic(prog(g, next, roll)));
      const dy = pos(f), s = C.clamp((Math.abs(dy) / dist - 0.3) / 0.7), a = 1 - s * s * (3 - 2 * s);
      blit(ctx, E.cache.title[k], 540, SLOT.title + dy, 1 + 0.02 * prog(f, t0 + roll, 110), a, 0);
    }
    ctx.restore();
    for (let k = 0; k <= i; k++) {
      const t0 = STEPS[k].f + 6, next = k + 1 < STEPS.length ? STEPS[k + 1].f + 1 : T.proof;
      if (f < t0 || f > next + 6) continue;
      const inn = C.easeOutCubic(prog(f, t0, 8)), out = C.easeInCubic(prog(f, next, 5));
      blit(ctx, E.cache.sub[k], 540, SLOT.sub + 14 * (1 - inn) - 10 * out, 1, inn * (1 - out), 8 * (1 - inn) + 6 * out);
    }
  }

  // ------------------------------------------------------------------ proof and end
  const tileRect = (i) => { const r = Math.floor(i / 3), c = i % 3; return { x: TILE.x0 + c * (TILE.w + TILE.gap), y: TILE.y0 + r * (TILE.h + TILE.gap), w: TILE.w, h: TILE.h, r: 18 }; };
  const ORDER = [4, 1, 5, 7, 3, 2, 8, 6, 0];                      // the centre first (it is the card), then outwards
  function drawProof(ctx, f) {
    const out = C.easeInCubic(prog(f, T.end, 14));
    glow(ctx, 540, 1480 - 60 * prog(f, T.proof, 80), 1000, 520, '75,255,44', 0.22 * prog(f, T.proof + 6, 20));
    ORDER.forEach((i, n) => {
      if (i === 4 && f < T.proof + 14) return;                       // the centre tile is the morphing card until it lands
      const t0 = i === 4 ? T.proof + 14 : T.proof + 12 + n * 2;
      if (f < t0) return;
      const u = C.SETTLE_SOFT(prog(f, t0, 12)), r = tileRect(i), [key, fx, fy] = TILES[i];
      const sc = mix(0.86, 1, i === 4 ? 1 : u) * (1 - 0.6 * out);
      const cx = mix(r.x + r.w / 2, 540, out), cy = mix(r.y + r.h / 2, 922, out), w = r.w * sc, h = r.h * sc;
      ctx.save(); ctx.globalAlpha = C.clamp(i === 4 ? 1 : u * 1.5) * (1 - out);
      rr(ctx, cx - w / 2, cy - h / 2, w, h, 18); ctx.clip();
      cover(ctx, IMG[key], cx - w / 2, cy - h / 2, w, h, fx, fy, 1.0 + 0.06 * prog(f, t0, 140));
      ctx.restore();
    });
    // the number lands on the site's own count; the lines follow
    const n = Math.round(63 * C.easeOutCubic(prog(f, T.count, T.countEnd - T.count)));
    const a1 = C.easeOutCubic(prog(f, T.count, 6)) * (1 - out), landed = f >= T.countEnd;
    if (a1 > 0) {
      ctx.save(); ctx.globalAlpha = a1; ctx.fillStyle = COL.green; ctx.textAlign = 'center'; ctx.textBaseline = 'alphabetic';
      const pulse = landed ? 1 + 0.04 * Math.exp(-(f - T.countEnd) / 4) : 1;
      ctx.translate(540, 330); ctx.scale(pulse, pulse); ctx.font = font('OT Wordmark', 250); ctx.fillText(String(n), 0, 0);
      ctx.restore();
    }
    blit(ctx, E.cache.onboard, 540, 418 - 40 * out, 1, C.easeOutCubic(prog(f, T.countEnd - 8, 8)) * (1 - out), 10 * (1 - C.easeOutCubic(prog(f, T.countEnd - 8, 8))) + 10 * out);
    blit(ctx, E.cache.weekly, 540, 486 - 40 * out, 1, C.easeOutCubic(prog(f, T.countEnd + 2, 10)) * (1 - out), 8 * (1 - C.easeOutCubic(prog(f, T.countEnd + 2, 10))));
  }
  function drawEnd(ctx, f) {
    glow(ctx, 540, 1460 - 80 * C.easeOutCubic(prog(f, T.end, 50)), 1100, 600, '75,255,44',
         0.24 + 0.08 * Math.exp(-Math.max(0, f - T.lock) / 9));
    // the payoff line (the site's tagline), then the lockup
    const so = C.easeInCubic(prog(f, T.lock - 14, 8));
    [[0, T.end + 6, 600], [1, T.end + 11, 712]].forEach(([li, t0, y]) => {
      const inn = C.easeOutCubic(prog(f, t0, 9));
      blit(ctx, E.cache.tag[li], 540, y + 30 * (1 - C.LAND(prog(f, t0, 12))) - 50 * so, 1, inn * (1 - so), 10 * (1 - inn) + 12 * so);
    });
    const wu = prog(f, T.lock - 10, 10), lock = f >= T.lock;
    if (f >= T.lock - 10) {
      const sc = lock ? 1 + 0.018 * Math.exp(-(f - T.lock) / 5) * Math.cos((f - T.lock) / 2.4) + 0.04 * prog(f, T.lock + 4, T.last - T.lock - 4)
                      : mix(1.22, 1.0, C.easeOutCubic(wu));
      blit(ctx, E.cache.wordmark, 540, 640, sc, C.easeOutCubic(prog(f, T.lock - 10, 6)), lock ? 0 : 18 * (1 - C.easeOutCubic(wu)));
    }
    const url = C.easeOutCubic(prog(f, T.url, 14));
    if (url > 0) {
      ctx.save(); ctx.globalAlpha = url * 0.85; ctx.fillStyle = '#ffffff'; ctx.font = font('OT Body Medium', 40);
      ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.fillText('outtakes.sg', 540, 790 + (1 - url) * 18); ctx.restore();
    }
  }

  // ------------------------------------------------------------------ frame
  function lightGround(ctx) {
    ctx.fillStyle = COL.ground; ctx.fillRect(0, 0, W, H);
    glow(ctx, 540, 1460, 1100, 560, '255,255,255', 0.6);
    glow(ctx, 540, -120, 900, 380, '255,255,255', 0.35);
  }
  function drawFrame(ctx, f) {
    if (f >= T.end) { ctx.fillStyle = COL.dark; ctx.fillRect(0, 0, W, H); drawProof(ctx, f); drawEnd(ctx, f); return; }
    if (f < T.turn + 20) {
      ctx.fillStyle = COL.dark; ctx.fillRect(0, 0, W, H);
      drawHero(ctx, f);
      if (f >= T.turn) {                                   // the lock floods the frame with light, from the ball outwards
        const [bx, by] = heroPt(HERO.ball[0], HERO.ball[1], f), r = 1800 * C.easeInCubic(prog(f, T.turn + 2, 16));
        ctx.save(); ctx.beginPath(); ctx.arc(bx, by, r, 0, Math.PI * 2); ctx.clip(); lightGround(ctx); ctx.restore();
      }
    } else lightGround(ctx);
    if (f >= T.turn + 12) {                                // the card opens inside the brackets
      const u = C.easeOutCubic(prog(f, T.turn + 12, 8)), s = mix(0.94, 1, u);
      const rect = { x: 540 - CARD.w * s / 2, y: 800 - CARD.h * s / 2, w: CARD.w * s, h: CARD.h * s, r: CARD.r };
      if (f < T.proof) drawCardAt(ctx, f, rect, u);
    }
    drawBrackets(ctx, f);
    drawDMs(ctx, f);
    drawHookTitle(ctx, f);
    if (f >= T.turn) { for (const tp of TAPS) drawFinger(ctx, tp, f); drawSlot(ctx, f); }
    if (f >= T.proof - 2) {                                // proof: a dark panel rises; the card shrinks into the centre tile
      const u = C.MORPH(prog(f, T.proof - 2, 14));
      ctx.fillStyle = COL.dark; ctx.fillRect(0, H * (1 - u), W, H * u + 1);
      if (f >= T.proof) {
        const m = C.MORPH(prog(f, T.proof, 14)), tr = tileRect(4);
        const rect = { x: mix(CARD.x, tr.x, m), y: mix(CARD.y, tr.y, m), w: mix(CARD.w, tr.w, m), h: mix(CARD.h, tr.h, m), r: mix(CARD.r, 18, m) };
        if (f < T.proof + 14) drawCardAt(ctx, f, rect, 1, f >= T.proof + 3 ? TILES[4] : null, C.easeInOutCubic(prog(f, T.proof + 3, 8)));
        drawProof(ctx, f);
      }
    }
  }

  // ------------------------------------------------------------------ scene
  Director.scene({
    async setup(env) {
      E = env;
      await Promise.all(Object.entries(FILES).map(async ([k, v]) => { IMG[k] = await load(v); }));
      const hpx = fit(HOOKS.flatMap((h) => h.lines.map(([t]) => t)), 'OT Wordmark', 940, 104);
      E.cache.hook = HOOKS.map((h) => h.lines.map(([t, c]) => textSprite([[[t, c]]], hpx, 'OT Wordmark', 24)));
      E.cache.hookLh = hpx * 1.02;
      const tpx = fit(STEPS.map((s) => s.title), 'OT Wordmark', 940, 96);
      E.cache.title = STEPS.map((s, k) => textSprite([[[s.title, COL.ink]]], k === 0 ? Math.min(124, Math.round(tpx * 1.35)) : tpx, 'OT Wordmark', 22));
      E.cache.sub = STEPS.map((s) => textSprite([[[s.sub, COL.sub]]], 32, 'OT Body Medium', 16));
      E.cache.dm = DMS.map(([t]) => Object.assign(textSprite([[[t, COL.ink]]], 38, 'OT Body Medium', 12), { pad: 12 + 38 * 0.1 }));
      E.cache.seen = textSprite([[['Seen', '#ffffff']]], 26, 'OT Body Medium', 8);
      E.cache.chips = {};
      for (const s of STEPS) if (s.chip && !E.cache.chips[s.chip]) E.cache.chips[s.chip] = textSprite([[[s.chip, COL.ink]]], 26, 'OT Label', 10);
      E.cache.onboard = textSprite([[['PHOTOGRAPHERS ONBOARD', '#ffffff']]], 76, 'OT Wordmark', 20);
      E.cache.weekly = textSprite([[["Singapore's sports photographers are joining every week.", 'rgba(255,255,255,0.78)']]], 30, 'OT Body Medium', 14);
      const gpx = fit(['STORIES TOLD', 'THROUGH FRAMES.'], 'OT Wordmark', 920, 140);
      E.cache.tag = [textSprite([[['STORIES TOLD', '#ffffff']]], gpx, 'OT Wordmark', 24), textSprite([[['THROUGH FRAMES.', COL.green]]], gpx, 'OT Wordmark', 24)];
      E.cache.wordmark = textSprite([[['OUTTAKES', '#ffffff']]], fit(['OUTTAKES'], 'OT Wordmark', 820, 250), 'OT Wordmark', 30);
      const [g, gx] = canvasOf(256 / E.scale, 256 / E.scale);
      const gd = gx.getImageData(0, 0, g.width, g.height);
      for (let i = 0; i < gd.data.length; i += 4) { const v = 128 + (C.hash(i * 0.37) - 0.5) * 120; gd.data[i] = gd.data[i + 1] = gd.data[i + 2] = v; gd.data[i + 3] = 255; }
      gx.putImageData(gd, 0, 0); E.cache.grain = g;
      window.__htb = { T, TAPS, STEPS, cam: (seg, f) => camAt(CAM[seg], f), segAt, heroPt, bracketBox };
    },
    async prepare(t) {
      const f = Math.round(t * FPS * 1000) / 1000;
      if (f >= T.hswitch2 && f < T.end) await need(tgSrc(tgFrame(f)));
    },
    draw(ctx, t, env) {
      const f = Math.round(t * FPS * 1000) / 1000;
      ctx.setTransform(env.scale, 0, 0, env.scale, 0, 0);
      drawFrame(ctx, f);
      grain(ctx, Math.floor(f), f < T.turn || f >= T.proof ? 0.06 : 0.045);
    },
  });
})();
