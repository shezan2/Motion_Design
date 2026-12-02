/* How to book on Outtakes, in 4 steps: Instagram guide reel, 1080x1920, 30 fps, about 19.4 s, sound effects only.
 * One real booking from the user's iPad recordings of outtakes.sg (2 Dec 2026) lives in one screen card that never
 * leaves; every cut inside the card comes from a tap (the finger drives the action). Footage: html/plates, made by
 * edit/plates.py (plate frames, the scroll track, long pages for the list and the profile).
 * All timing lives in T and the tables under it (L0013). Every frame is a pure function of t; prepare(t) loads the
 * plate frames that frame needs before the synchronous draw.
 */
(function () {
  const C = Curves;
  const W = 1080, H = 1920, FPS = 30;
  const COL = { ground: '#e5e9ec', ink: '#121214', green: '#4bff2c', sub: '#5b6168', dark: '#0f0f11',
                page: '#e5e9ec', sheet: '#f2f3f5', home: '#121212', pay: '#f2f6f9' };
  let E = null;
  const IMG = {};                                   // stills: home, grid_long, profile_long
  let PL = null;                                    // plates.json

  // ------------------------------------------------------------------ timing (film frames at 30 fps), one table
  const T = {
    // hook: the title over the live home page, in a landscape card
    w1: -3, w2: 0, w3: 3, w4: 7, w5: 13, hookOut: 70,          // the first word is already resolving on frame 0
    // 1 FIND YOUR PHOTOGRAPHER
    morph: 70, morphEnd: 94, s1: 80, tapLook: 106, grid: 109, scrollEnd: 140, tapCard: 176, profile: 179,
    // 2 CHECK THEIR PROFILE
    s2: 179, swoop1: 204, swoop1End: 228, swoop2: 256, swoop2End: 278, tapBook: 286,
    // 3 PICK A PACKAGE AND DATE
    whip: 288, whipEnd: 302, s3: 289, tapExtra: 314, tapDate: 344, down: 358, downEnd: 370, tapContinue: 412,
    // 4 PAY SECURELY
    checkout: 415, s4: 415, scroll: 439, tapTerms: 465, info: 469, infoEnd: 487, pay: 505, payEnd: 517, tapPay: 525,
    // end lockup: the press cuts straight to it; one beat drop on the lock, then silence (L0001)
    end: 527, lock: 537, cta: 545, url: 551, last: 594,          // the end card holds <= 1.4 s after the url lands
  };
  const STEPS = [
    { n: 1, f: T.s1, title: 'FIND YOUR PHOTOGRAPHER', sub: 'Browse by sport, prices up front.' },
    { n: 2, f: T.s2, title: 'CHECK THEIR PROFILE', sub: 'See their photos and free dates.' },
    { n: 3, f: T.s3, title: 'PICK A PACKAGE AND DATE', sub: 'Then add the venue and a note.' },
    { n: 4, f: T.s4, title: 'PAY SECURELY', sub: 'Held until you get your photos.' },
  ];
  const HOOK = [[['BOOK', T.w1], ['A', T.w2], ['SPORTS', T.w3]], [['PHOTOGRAPHER', T.w4]], [['IN 4 STEPS.', T.w5]]];

  // card: the hook shows the whole home page (landscape); then it grows into the step card
  const CARD_A = { x: 90, y: 800, w: 900, h: 530, r: 34 };
  const CARD_B = { x: 90, y: 580, w: 900, h: 920, r: 44 };
  const PAD = 130;                                   // the card content is drawn with a margin so motion blur never runs out
  // slot above the card
  const SLOT = { circle: 322, title: 424, sub: 508, r: 42 };

  // sheet + form share the order sheet's plate coordinates; the form is the same sheet scrolled 710 px further
  // (measured), so it is drawn 710 px lower and the camera scrolls down one continuous sheet.
  const FORM_DY = 710, SHEET_FOOT = 1311, SHEET_HEAD = 112;
  // the recordings' own scrolls (iOS scrolls start at full speed) become eased camera moves: content coordinates are the
  // pre-scroll plate coordinates, and frames after a scroll are drawn that much lower (sheet 156 px, checkout 342 px)
  // voiceover cut (index120vo.html sets HTB_VO): film frame -> scene frame, so each step title lands on the voice saying
  // its number; measured onsets in the take: One 3.09 s, Two 6.84, Three 11.0, Four 14.87, "Book yours" 19.26
  const VO = !!window.HTB_VO;
  const WARP = [[0, 0], [90, 80], [202, 179], [328, 289], [442, 415], [572, 527], [656, 594]];
  function warp(fn) {
    if (!VO) return fn;
    for (let i = 1; i < WARP.length; i++) if (fn <= WARP[i][0]) { const [a, sa] = WARP[i - 1], [b, sb] = WARP[i]; return sa + (sb - sa) * (fn - a) / (b - a); }
    return 594 + (fn - 656);
  }
  const SHEET_SCROLL = 156, FORM_Y = SHEET_SCROLL + FORM_DY, CO_DY = 342;
  // the profile behind the sliding sheet, in sheet coordinates (the page as it sat when Book was tapped in the recording)
  const PROF_DX = -1493, PROF_DY = -414;

  // plate frame remaps: [film frame, plate frame], linear between keys. Idle stretches run fast, and each press lands
  // on the plate frame where the site answers it (measured: extras tick 45, date ring 100, terms tick 92; typing ends at 68).
  const REMAP = {
    sheet: [[T.whipEnd, 20], [T.tapExtra - 1, 41], [T.tapExtra, 44], [T.tapExtra + 1, 45]],          // before the sheet's scroll
    sheetB: [[T.tapDate - 1, 85], [T.tapDate, 99], [T.tapDate + 1, 100], [T.down, 111]],                // after it (drawn 156 lower)
    form: [[T.downEnd, 1], [T.downEnd + 34, 68], [T.tapContinue + 2, 80]],
    checkout: [[T.tapTerms - 1, 90], [T.tapTerms, 91], [T.tapTerms + 1, 92], [T.end, 120]],             // from the terms tick
  };

  // cameras per segment: [frame, cx, cy, zoom, curve into this key, zoom dip mid-move]; page coordinates of that segment.
  // The camera never overshoots; holds keep a slow creep so no frame is dead.
  const CAM = {
    home: [[0, 1194, 702, 0.3769], [T.morph, 1194, 702, 0.392, 'lin'], [T.morphEnd, 1194, 770, 0.84, 'MORPH'],
           [T.grid, 1194, 790, 0.88, 'lin']],
    grid: [[T.grid, 1194, 890, 0.52], [T.grid + 3, 1194, 892, 0.52, 'lin'], [T.scrollEnd, 1193, 1400, 0.98, 'SCR'],
           [T.profile, 1193, 1420, 1.05, 'lin']],
    profile: [[T.profile, 480, 1150, 0.92], [T.swoop1, 492, 1160, 0.96, 'lin'], [T.swoop1End, 1960, 1975, 1.0, 'io', 0.36],
              [T.swoop2, 1960, 1962, 1.06, 'lin'], [T.swoop2End, 480, 1300, 1.0, 'io', 0.4], [T.whip, 482, 1305, 1.02, 'lin']],
    // the sheet's text (x 40-855) stays inside the Reels safe area (x 100-930): zoom <= 1.02, centred at x 472.5
    sheet: [[T.whip, 482 + PROF_DX, 1305 + PROF_DY, 1.02], [T.whipEnd, 472.5, 600, 1.0, 'io', 0.45],
            [T.tapExtra + 4, 472.5, 610, 1.01, 'lin'], [T.tapDate - 6, 472.5, 700 + SHEET_SCROLL, 1.015, 'SCR'],
            [T.down, 472.5, 715 + SHEET_SCROLL, 1.02, 'lin'],
            [T.downEnd, 472.5, 1050 + FORM_Y, 1.0, 'io', 0.3], [T.checkout, 472.5, 1072 + FORM_Y, 1.02, 'lin']],
    // the summary's text (x 1390-2118) inside the Reels safe area (x 100-930): zoom 1.08-1.12, centred at x 1777;
    // zoom >= 1.08 also keeps out the When card's time field (x <= 1310)
    checkout: [[T.checkout, 1777, 800, 1.08], [T.scroll, 1777, 808, 1.09, 'lin'], [T.tapTerms - 7, 1777, 1060 + CO_DY, 1.09, 'io'],
               [T.info, 1777, 1064 + CO_DY, 1.10, 'lin'], [T.infoEnd, 1776, 1146 + CO_DY, 1.12, 'INOUT'],
               [T.pay, 1776, 1148 + CO_DY, 1.12, 'lin'], [T.payEnd, 1776, 1145 + CO_DY, 1.10, 'INOUT'],
               [T.end, 1776, 1145 + CO_DY, 1.11, 'lin']],
  };
  const SEGS = [['home', 0, T.grid], ['grid', T.grid, T.profile], ['profile', T.profile, T.whip], ['sheet', T.whip, T.checkout],
                ['checkout', T.checkout, T.end]];

  // taps: press frame, segment, target (page coordinates of that segment), where the finger comes from (screen),
  // and the element that answers the press (rect in page coordinates, the colour around it)
  const TAPS = [
    { press: T.tapLook, seg: 'home', p: [1194, 923], from: [990, 1640], rect: [886, 876, 616, 94], bg: COL.home },
    { press: T.tapCard, seg: 'grid', p: [1193, 1360], from: [1010, 1700], rect: [843, 1130, 700, 600], bg: COL.page, s: 0.025 },
    { press: T.tapBook, seg: 'profile', p: [527, 1377], from: [900, 1700], rect: [333, 1336, 387, 83], bg: COL.page },
    { press: T.tapExtra, seg: 'sheet', p: [59.5, 667.5], from: [760, 1640] },
    { press: T.tapDate, seg: 'sheet', p: [801, 840 + SHEET_SCROLL], from: [1000, 1700] },
    { press: T.tapContinue, seg: 'sheet', p: [448, 1450 + FORM_Y], from: [930, 1760], rect: [40, 1402 + FORM_Y, 816, 96], bg: COL.sheet },
    { press: T.tapTerms, seg: 'checkout', p: [1410, 1077 + CO_DY], from: [760, 1700] },
    { press: T.tapPay, seg: 'checkout', p: [1734, 1221 + CO_DY], from: [960, 1760], rect: [1390, 1173 + CO_DY, 687, 95], bg: COL.pay },
  ];
  // typing in the form ("North Vista Sec"): plate frames where a letter appears (for the sound sheet)
  const KEYS = [12, 22, 34, 40, 44, 57, 64, 68];
  // the info line under Pay (checkout plate, measured): two lines of the payment-held promise
  const MARK = [[1428, 1349 + CO_DY, 2022, 1384 + CO_DY], [1428, 1384 + CO_DY, 1519, 1414 + CO_DY]];

  // ------------------------------------------------------------------ helpers
  const prog = (f, a, d) => C.clamp((f - a) / d);
  const mix = (a, b, u) => a + (b - a) * u;
  const font = (fam, px) => `${px}px "${fam}"`;
  const SCR = C.bezier(0.3, 0.0, 0.1, 1.0);          // flick scroll: soft start, long brake
  const CURVE = { lin: (u) => u, io: C.easeInOutCubic, INOUT: C.INOUT, WHIP: C.WHIP, MORPH: C.MORPH, SCR };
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
  function textSprite(lines, px, fam, pad = 30, lead = 0.86) {   // lines: [[text, colour], ...] per line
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
  function fit(texts, fam, maxW, maxPx) { let px = maxPx; while (px > 30 && Math.max(...texts.map((t) => measure(t, fam, px))) > maxW) px -= 2; return px; }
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

  // ------------------------------------------------------------------ plates (loaded in prepare, kept in a small LRU)
  const LRU = new Map(), LRU_MAX = 12;
  const srcOf = (shot, n) => `plates/${shot}/${String(n).padStart(4, '0')}.jpg`;
  async function load(src) {
    const im = new Image(); im.src = src;
    try { await im.decode(); } catch (e) { throw new Error('plate failed: ' + src); }
    return im;
  }
  async function need(src) {
    if (LRU.has(src)) { const v = LRU.get(src); LRU.delete(src); LRU.set(src, v); return v; }
    const im = await load(src); LRU.set(src, im);
    while (LRU.size > LRU_MAX) LRU.delete(LRU.keys().next().value);
    return im;
  }
  function plate(shot, n) { const im = LRU.get(srcOf(shot, n)); if (!im) throw new Error('plate not prepared: ' + srcOf(shot, n)); return im; }
  function remap(keys, f) {
    if (f <= keys[0][0]) return keys[0][1];
    for (let i = 1; i < keys.length; i++) if (f <= keys[i][0]) {
      const [a, pa] = keys[i - 1], [b, pb] = keys[i]; return pa + (pb - pa) * (f - a) / (b - a);
    }
    return keys[keys.length - 1][1];
  }
  const frameOf = (shot, f) => Math.max(1, Math.min(PL[shot].frames, Math.floor(remap(REMAP[shot], f) + 1e-6)));
  function platesFor(f) {                            // the plate frames frame f draws
    const out = [];
    if (f >= T.whip && f < T.checkout) {
      if (f < T.whipEnd) out.push(srcOf('sheet', 20));
      else if (f < T.down) out.push(srcOf('sheet', sheetAt(f).n));
      if (f >= T.down && f < T.downEnd + 2) out.push(srcOf('sheet', 111));
      if (f >= T.down) out.push(srcOf('form', frameOf('form', f)));
    }
    if (f >= T.tapTerms - 1 && f < T.end) out.push(srcOf('checkout', frameOf('checkout', f)));
    return out;
  }
  // the order sheet: which plate frame, and where it sits in content coordinates (the post-scroll frames take over
  // halfway through the camera's scroll, where both show the same content in the window)
  const SHEET_SWAP = (T.tapExtra + 4 + T.tapDate - 6) / 2;
  function sheetAt(f) {
    if (f < SHEET_SWAP) return { n: Math.max(1, Math.floor(remap(REMAP.sheet, f) + 1e-6)), oy: 0 };
    return { n: Math.min(111, Math.floor(remap(REMAP.sheetB, f) + 1e-6)), oy: SHEET_SCROLL };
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
  function cardAt(f) {
    const u = C.MORPH(prog(f, T.morph, T.morphEnd - T.morph));
    const r = {}; for (const k of ['x', 'y', 'w', 'h', 'r']) r[k] = mix(CARD_A[k], CARD_B[k], u);
    return r;
  }
  // page point of a segment -> screen, through that segment's camera at frame f
  function toScreen(seg, p, f) {
    const cam = camAt(CAM[seg], f), cd = cardAt(f);
    return [cd.x + cd.w / 2 + (p[0] - cam.x) * cam.z, cd.y + cd.h / 2 + (p[1] - cam.y) * cam.z];
  }

  // ------------------------------------------------------------------ the card content
  // draws image `im` placed at page (ox, oy) through camera `cam` into the content canvas x (w x h, plus PAD)
  function page(x, im, cam, w, h, ox = 0, oy = 0, clip = null) {
    const k = cam.z, cx = PAD + w / 2, cy = PAD + h / 2;
    // visible window in page coordinates, clamped to the image (and an optional clip in image coordinates)
    let x0 = cam.x - (w / 2 + PAD) / k - ox, x1 = cam.x + (w / 2 + PAD) / k - ox;
    let y0 = cam.y - (h / 2 + PAD) / k - oy, y1 = cam.y + (h / 2 + PAD) / k - oy;
    const [cx0, cy0, cx1, cy1] = clip || [0, 0, im.width, im.height];
    x0 = Math.max(x0, cx0); y0 = Math.max(y0, cy0); x1 = Math.min(x1, cx1); y1 = Math.min(y1, cy1);
    if (x1 <= x0 || y1 <= y0) return;
    x.drawImage(im, x0, y0, x1 - x0, y1 - y0, cx + (x0 + ox - cam.x) * k, cy + (y0 + oy - cam.y) * k, (x1 - x0) * k, (y1 - y0) * k);
  }
  // the element a finger presses answers one frame later: it dips 4 % (cards 2.5 %) and comes back
  function pressed(x, im, cam, w, h, tap, f, ox = 0, oy = 0) {
    if (!tap.rect) return;
    const d = f - (tap.press + 1); if (d < 0 || d > 7) return;
    const s = 1 - (tap.s || 0.04) * Math.sin(Math.PI * d / 7);
    const [rx, ry, rw, rh] = tap.rect, k = cam.z, cx = PAD + w / 2, cy = PAD + h / 2;
    const sx = cx + (rx - cam.x) * k, sy = cy + (ry - cam.y) * k, sw = rw * k, sh = rh * k;
    x.save(); x.fillStyle = tap.bg; x.fillRect(sx - 2, sy - 2, sw + 4, sh + 4);
    x.drawImage(im, rx - ox, ry - oy, rw, rh, sx + sw * (1 - s) / 2, sy + sh * (1 - s) / 2, sw * s, sh * s);
    x.restore();
  }
  function drawContent(x, seg, f, w, h) {
    const cam = camAt(CAM[seg], f);
    const fill = (c) => { x.fillStyle = c; x.fillRect(0, 0, w + PAD * 2, h + PAD * 2); };
    const tapsHere = TAPS.filter((tp) => tp.seg === seg);
    if (seg === 'home') {
      fill(COL.home); page(x, IMG.home, cam, w, h);
      for (const tp of tapsHere) pressed(x, IMG.home, cam, w, h, tp, f);
    } else if (seg === 'grid') {
      fill(COL.page); page(x, IMG.grid, cam, w, h);
      for (const tp of tapsHere) pressed(x, IMG.grid, cam, w, h, tp, f);
    } else if (seg === 'profile') {
      fill(COL.page); page(x, IMG.profile, cam, w, h);
      for (const tp of tapsHere) pressed(x, IMG.profile, cam, w, h, tp, f);
    } else if (seg === 'sheet') {
      if (f < T.whipEnd) {
        // Book -> the order sheet slides in from the right over the dimmed profile while the camera whips across
        fill(COL.page); page(x, IMG.profile, cam, w, h, PROF_DX, PROF_DY);
        const dim = 0.26 * C.easeOutCubic(prog(f, T.whip, 10));
        x.fillStyle = `rgba(10,12,16,${dim})`; x.fillRect(0, 0, w + PAD * 2, h + PAD * 2);
        const slide = 895 * (1 - C.easeOutCubic(prog(f, T.whip + 1, T.whipEnd - T.whip - 2)));
        const k = cam.z, sx = PAD + w / 2 + (slide - cam.x) * k;
        x.save(); x.shadowColor = 'rgba(10,12,16,0.22)'; x.shadowBlur = 40 * k * E.scale; x.fillStyle = COL.sheet;
        x.fillRect(sx, PAD + h / 2 + (0 - cam.y) * k, (895 + 400) * k, 1548 * k); x.restore();
        page(x, plate('sheet', 20), cam, w, h, slide, 0);
      } else if (f < T.down) {
        const sa = sheetAt(f);
        fill(COL.sheet); page(x, plate('sheet', sa.n), cam, w, h, 0, sa.oy);
      } else {
        // one continuous sheet: the form (scrolled 710 px further) below, the last sheet frame above its sticky footer
        fill(COL.sheet);
        const fm = plate('form', frameOf('form', f));
        page(x, fm, cam, w, h, 0, FORM_Y, [0, SHEET_HEAD, fm.width, fm.height]);
        if (f < T.downEnd + 2) page(x, plate('sheet', 111), cam, w, h, 0, SHEET_SCROLL, [0, SHEET_HEAD, 895, SHEET_FOOT]);
        for (const tp of tapsHere) pressed(x, fm, cam, w, h, tp, f, 0, FORM_Y);
      }
    } else if (seg === 'checkout') {
      // the long page until the terms are ticked, then the recording again (its frames sit 342 px lower)
      const live = f >= T.tapTerms - 1, im = live ? plate('checkout', frameOf('checkout', f)) : IMG.checkout, oy = live ? CO_DY : 0;
      fill(COL.page); page(x, im, cam, w, h, 0, oy);
      for (const tp of tapsHere) pressed(x, im, cam, w, h, tp, f, 0, oy);
      // "Outtakes holds your payment until you've received your photos.": a green marker sweeps under the site's line
      const k = cam.z, ox0 = PAD + w / 2, oy0 = PAD + h / 2;
      const mark = (x0, y0, x1, y1, u) => { if (u > 0) x.fillRect(ox0 + (x0 - cam.x) * k, oy0 + (y0 - cam.y) * k, (x1 - x0) * k * u, (y1 - y0) * k); };
      x.save(); x.globalCompositeOperation = 'multiply'; x.fillStyle = 'rgba(75,255,44,0.6)';
      mark(MARK[0][0], MARK[0][1], MARK[0][2], MARK[0][3], C.easeInOutCubic(prog(f, T.info + 6, 9)));
      mark(MARK[1][0], MARK[1][1], MARK[1][2], MARK[1][3], C.easeOutCubic(prog(f, T.info + 15, 4)));
      x.restore();
    }
  }
  // the card: content rendered with a margin, then drawn into the rounded card, with directional motion blur on fast moves
  function drawCard(ctx, f) {
    const sg = segAt(f); if (!sg) return;
    const [seg, a, b] = sg, cd = cardAt(f), w = Math.round(cd.w), h = Math.round(cd.h);
    const [c, x] = tmp('card', w + PAD * 2, h + PAD * 2);
    x.imageSmoothingEnabled = true; x.imageSmoothingQuality = 'high';
    drawContent(x, seg, f, w, h);
    // screen velocity of the content (per film frame): the camera's pan, opposite sign
    let vx = 0, vy = 0;
    if (f - 0.5 >= a && f + 0.5 < b) {
      const c0 = camAt(CAM[seg], f - 0.5), c1 = camAt(CAM[seg], f + 0.5), z = camAt(CAM[seg], f).z;
      vx = -(c1.x - c0.x) * z; vy = -(c1.y - c0.y) * z;
    }
    // smear per rendered frame, in film frames: 0.5 for 30 fps previews; the 120 fps master (index120.html) uses 0.25,
    // so its 4 averaged sub-frames join into one continuous blur
    const SHUTTER = window.HTB_SHUTTER || 0.5, len = Math.min(2 * PAD - 10, Math.hypot(vx, vy) * SHUTTER);
    // shadow + ground plate of the card
    ctx.save();
    ctx.shadowColor = 'rgba(10,12,16,0.20)'; ctx.shadowBlur = 70 * E.scale; ctx.shadowOffsetY = 26 * E.scale;
    ctx.fillStyle = seg === 'home' ? COL.home : COL.page; rr(ctx, cd.x, cd.y, cd.w, cd.h, cd.r); ctx.fill();
    ctx.restore();
    ctx.save(); rr(ctx, cd.x, cd.y, cd.w, cd.h, cd.r); ctx.clip();
    const K = len > 3 ? Math.min(28, Math.ceil(len / 3)) : 1;
    const ux = len > 0 ? vx / Math.hypot(vx, vy) : 0, uy = len > 0 ? vy / Math.hypot(vx, vy) : 0;
    for (let k = 0; k < K; k++) {
      const s = K === 1 ? 0 : (k / (K - 1) - 0.5) * len;
      ctx.globalAlpha = 1 / (k + 1);                 // running average: K copies, each weighted 1/K
      ctx.drawImage(c, 0, 0, (w + PAD * 2) * E.scale, (h + PAD * 2) * E.scale,
                    cd.x - PAD + ux * s, cd.y - PAD + uy * s, w + PAD * 2, h + PAD * 2);
    }
    ctx.globalAlpha = 1;
    ctx.restore();
    // a fine light edge so the screen reads on the same-colour ground
    ctx.save(); rr(ctx, cd.x + 1, cd.y + 1, cd.w - 2, cd.h - 2, cd.r - 1);
    ctx.strokeStyle = seg === 'home' && f < T.morphEnd ? 'rgba(255,255,255,0.10)' : 'rgba(255,255,255,0.85)'; ctx.lineWidth = 2; ctx.stroke(); ctx.restore();
  }

  // ------------------------------------------------------------------ the finger (parks, presses, lifts; no rings)
  function drawFinger(ctx, tap, f) {
    const appear = tap.press - 16, park = tap.press - 6;
    if (f < appear || f > tap.press + 9) return;
    if (tap.press >= T.tapPay && f >= T.end) return;         // press and cut: nothing follows the Pay press
    const tgt = toScreen(tap.seg, tap.p, Math.min(f, segEnd(tap.seg) - 0.01));
    const u = C.easeOutCubic(prog(f, appear, park - appear));
    const [x0, y0] = tap.from, dx = tgt[0] - x0, dy = tgt[1] - y0, d = Math.hypot(dx, dy) || 1;
    const bx = (x0 + tgt[0]) / 2 + (dy / d) * d * 0.16, by = (y0 + tgt[1]) / 2 - (dx / d) * d * 0.16;  // a bow, not a straight line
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
  const segEnd = (seg) => SEGS.find((s) => s[0] === seg)[2];

  // ------------------------------------------------------------------ the hook title and the step slot
  function drawHook(ctx, f) {
    if (f > T.hookOut + 14) return;
    const sp = E.cache.hook, lh = sp.px * 0.93, HY = 530, cy0 = HY - lh;
    const breathe = 1 + 0.02 * prog(f, T.w5 + 8, T.hookOut - T.w5 - 8);
    HOOK.forEach((line, li) => {
      const ly = cy0 + li * lh;
      const out = C.easeInCubic(prog(f, T.hookOut + li * 1.5, 9));
      const widths = line.map(([t]) => sp.words[t].tw), gap = sp.px * 0.22;
      const total = widths.reduce((s, v) => s + v, 0) + gap * (line.length - 1);
      let xx = 540 - total / 2;
      line.forEach(([t, f0], wi) => {
        const spr = sp.words[t], cx = xx + widths[wi] / 2; xx += widths[wi] + gap;
        if (f < f0) return;
        const bl = 10 * (1 - C.easeOutCubic(prog(f, f0, 7))) + 12 * out;
        const rise = 34 * (1 - C.LAND(prog(f, f0, 12))) - 60 * out;
        const a = C.easeOutCubic(prog(f, f0, 5)) * (1 - out);
        const px = 540 + (cx - 540) * breathe, py = HY + (ly + rise - HY) * breathe;
        if (li === 2) {                                         // "IN 4 STEPS." sits on a green highlight that wipes in
          const wu = C.easeOutCubic(prog(f, f0 + 1, 7)), bw = spr.tw + 44, bh = sp.px * 0.86;
          ctx.save(); ctx.globalAlpha = 1 - out; ctx.fillStyle = COL.green;
          rr(ctx, px - bw * breathe / 2, py - bh * breathe / 2 - 4 - 60 * out, bw * breathe * wu, bh * breathe, 14); ctx.fill(); ctx.restore();
        }
        blit(ctx, spr, px, py, breathe, a, bl);
      });
    });
  }
  function drawSlot(ctx, f) {
    if (f < T.s1 || f >= T.end) return;
    const roll = 12, dist = 104;
    let i = -1; for (let k = 0; k < STEPS.length; k++) if (f >= STEPS[k].f) i = k;
    // numbered circle (the site's checkout step marker, in the action green); pops in once, then the numeral rolls
    const pop = C.SETTLE_SOFT(prog(f, T.s1, 10));
    ctx.save(); ctx.translate(540, SLOT.circle); ctx.scale(pop, pop);
    ctx.fillStyle = COL.green; ctx.beginPath(); ctx.arc(0, 0, SLOT.r, 0, Math.PI * 2); ctx.fill();
    ctx.beginPath(); ctx.arc(0, 0, SLOT.r, 0, Math.PI * 2); ctx.clip();
    for (let k = 0; k <= i; k++) {
      const t0 = STEPS[k].f, next = k + 1 < STEPS.length ? STEPS[k + 1].f : 1e9;
      if (f > next + roll) continue;
      const pos = (g) => (g < next ? 70 * (1 - C.easeInOutCubic(prog(g, t0, roll))) : -70 * C.easeInOutCubic(prog(g, next, roll)));
      blit(ctx, E.cache.num[k], 0, pos(f) + 1, 1, k === 0 && f < t0 + roll ? 1 : 1, 0);
    }
    ctx.restore();
    // title: rolls through a fixed slot, outgoing and incoming on one curve, one slot apart
    ctx.save(); ctx.beginPath(); ctx.rect(0, SLOT.title - 56, W, 112); ctx.clip();
    for (let k = 0; k <= i; k++) {
      const t0 = STEPS[k].f + 2, next = k + 1 < STEPS.length ? STEPS[k + 1].f + 2 : 1e9;
      if (f > next + roll) continue;
      const pos = (g) => (g < next ? dist * (1 - C.easeInOutCubic(prog(g, t0, roll))) : -dist * C.easeInOutCubic(prog(g, next, roll)));
      const dy = pos(f), s = C.clamp((Math.abs(dy) / dist - 0.3) / 0.7), a = 1 - s * s * (3 - 2 * s);
      const breathe = 1 + 0.02 * prog(f, t0 + roll, 110);
      blit(ctx, E.cache.title[k], 540, SLOT.title + dy, breathe, a, 0);
    }
    ctx.restore();
    // sub line: blur swap, a beat after the title
    for (let k = 0; k <= i; k++) {
      const t0 = STEPS[k].f + 6, next = k + 1 < STEPS.length ? STEPS[k + 1].f + 1 : 1e9;
      if (f < t0 || f > next + 6) continue;
      const inn = C.easeOutCubic(prog(f, t0, 8)), out = C.easeInCubic(prog(f, next, 5));
      blit(ctx, E.cache.sub[k], 540, SLOT.sub + 14 * (1 - inn) - 10 * out, 1, inn * (1 - out), 8 * (1 - inn) + 6 * out);
    }
  }

  // ------------------------------------------------------------------ ground and the end lockup
  function ground(ctx, f) {
    ctx.fillStyle = COL.ground; ctx.fillRect(0, 0, W, H);
    glow(ctx, 540, 2010, 1100, 620, '255,255,255', 0.65);
    glow(ctx, 540, -120, 900, 420, '255,255,255', 0.35);
  }
  function drawEnd(ctx, f) {
    ctx.fillStyle = COL.dark; ctx.fillRect(0, 0, W, H);
    const fe = f - T.end;
    // the site's green glow rising from the bottom edge: the film's one light; it drifts, never pulses
    glow(ctx, 540, 2060 - 70 * C.easeOutCubic(prog(f, T.end, 40)) - 0.4 * Math.max(0, f - T.end - 40), 1150, 660, '75,255,44',
         0.30 * C.easeOutCubic(prog(f, T.end, 14)) + 0.07 * Math.exp(-Math.max(0, f - T.lock) / 9));
    const wu = prog(f, T.end, T.lock - T.end), lock = f >= T.lock;
    const sc = lock ? 1 + 0.018 * Math.exp(-(f - T.lock) / 5) * Math.cos((f - T.lock) / 2.4) + 0.045 * prog(f, T.lock + 4, T.last - T.lock - 4)
                    : mix(1.22, 1.0, C.easeOutCubic(wu));
    const blur = lock ? 0 : 18 * (1 - C.easeOutCubic(wu));
    blit(ctx, E.cache.wordmark, 540, 860, sc, C.easeOutCubic(prog(f, T.end, 6)), blur);
    if (f >= T.cta) {
      const cta = C.SETTLE_SOFT(prog(f, T.cta, 18)), y = 1080 + (1 - cta) * 56;
      ctx.save(); ctx.globalAlpha = C.clamp(cta * 2);
      ctx.fillStyle = COL.green; rr(ctx, 540 - 270, y - 56, 540, 112, 56); ctx.fill();
      ctx.fillStyle = COL.ink; ctx.font = font('OT Body Medium', 42); ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
      ctx.fillText('Find a Photographer', 540, y + 3);
      const sh = prog(f, T.url + 12, 22);                         // one sheen across the pill, then it rests
      if (sh > 0 && sh < 1) {
        rr(ctx, 540 - 270, y - 56, 540, 112, 56); ctx.clip();
        const gx0 = 540 - 270 - 160 + 700 * C.easeInOutCubic(sh);
        const gr = ctx.createLinearGradient(gx0 - 80, 0, gx0 + 80, 0);
        gr.addColorStop(0, 'rgba(255,255,255,0)'); gr.addColorStop(0.5, 'rgba(255,255,255,0.55)'); gr.addColorStop(1, 'rgba(255,255,255,0)');
        ctx.fillStyle = gr; ctx.fillRect(gx0 - 80, y - 56, 160, 112);
      }
      ctx.restore();
    }
    const url = C.easeOutCubic(prog(f, T.url, 14));
    if (url > 0) {
      ctx.save(); ctx.globalAlpha = url * 0.82; ctx.fillStyle = '#ffffff'; ctx.font = font('OT Body Medium', 38);
      ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.fillText('outtakes.sg', 540, 1206 + (1 - url) * 18); ctx.restore();
    }
    void fe;
  }

  // ------------------------------------------------------------------ scene
  Director.scene({
    async setup(env) {
      E = env;
      PL = await (await fetch('plates/plates.json', { cache: 'no-store' })).json();
      [IMG.home, IMG.grid, IMG.profile, IMG.checkout] = await Promise.all([load(srcOf('home', 1)), load('plates/grid_long.jpg'),
        load('plates/profile_long.jpg'), load('plates/checkout_long.jpg')]);
      // hook words: one size, the widest line fits 760 px (inside the Reels safe zone)
      const hpx = fit(['BOOK A SPORTS', 'PHOTOGRAPHER', 'IN 4 STEPS.'], 'OT Wordmark', 760, 156);
      const words = {};
      for (const line of HOOK) for (const [t] of line) words[t] = textSprite([[[t, COL.ink]]], hpx, 'OT Wordmark', 24);
      E.cache.hook = { px: hpx, words };
      const tpx = fit(STEPS.map((s) => s.title), 'OT Wordmark', 760, 92);
      E.cache.title = STEPS.map((s) => textSprite([[[s.title, COL.ink]]], tpx, 'OT Wordmark', 22));
      E.cache.sub = STEPS.map((s) => textSprite([[[s.sub, COL.sub]]], 34, 'OT Body Medium', 16));
      E.cache.num = STEPS.map((s) => textSprite([[[String(s.n), COL.ink]]], 56, 'OT Wordmark', 10));
      E.cache.wordmark = textSprite([[['OUTTAKES', '#ffffff']]], fit(['OUTTAKES'], 'OT Wordmark', 760, 250), 'OT Wordmark', 30);   // inside the safe zone
      E.cache.px = { hook: hpx, title: tpx };
      const [g, gx] = canvasOf(256 / E.scale, 256 / E.scale);
      const gd = gx.getImageData(0, 0, g.width, g.height);
      for (let i = 0; i < gd.data.length; i += 4) { const v = 128 + (C.hash(i * 0.37) - 0.5) * 120; gd.data[i] = gd.data[i + 1] = gd.data[i + 2] = v; gd.data[i + 3] = 255; }
      gx.putImageData(gd, 0, 0); E.cache.grain = g;
      window.__htb = { T, TAPS, KEYS, STEPS, REMAP, px: E.cache.px, cam: (seg, f) => camAt(CAM[seg], f), segAt };   // sound sheet, checks
    },
    async prepare(t) {
      const f = Math.round(warp(Math.round(t * FPS * 1000) / 1000) * 1000) / 1000;
      await Promise.all(platesFor(f).map(need));
    },
    draw(ctx, t, env) {
      const f = Math.round(warp(Math.round(t * FPS * 1000) / 1000) * 1000) / 1000;
      ctx.setTransform(env.scale, 0, 0, env.scale, 0, 0);
      if (f >= T.end) { drawEnd(ctx, f); grain(ctx, Math.floor(f), 0.06); return; }
      ground(ctx, f);
      drawCard(ctx, f);
      for (const tp of TAPS) drawFinger(ctx, tp, f);
      drawHook(ctx, f);
      drawSlot(ctx, f);
      grain(ctx, Math.floor(f), 0.045);
    },
  });
})();
