/* Get your bookings on Telegram, in 3 steps: Instagram guide reel for photographers, 1080x1920, 30 fps, about 16.9 s.
 * The user's iPad recording (3 Dec 2026) of the dashboard -> account menu -> Settings -> Notifications -> Connect
 * Telegram -> the Outtakes bot -> Start -> Connected, in one screen card that never leaves; every cut inside the card
 * comes from a tap. The web-to-Telegram seam is an app switch (the site slides out, the bot chat slides in), as on the
 * iPad. Footage: html/plates (edit/plates.py; email, phone and bank digits blurred, the Telegram chat list never shown).
 * Same series look as "How to book in 4 steps". All timing lives in T and the tables under it (L0013).
 */
(function () {
  const C = Curves;
  const W = 1080, H = 1920, FPS = 30;
  const COL = { ground: '#e5e9ec', ink: '#121214', green: '#4bff2c', sub: '#5b6168', dark: '#0f0f11',
                page: '#edeef0', white: '#ffffff', tg: '#9cc48a' };
  let E = null;
  const IMG = {};
  let PL = null;

  // ------------------------------------------------------------------ timing (film frames at 30 fps), one table per cut
  // the sound-effects cut; the voiceover cut (T_VO below) is the same edit timed to the take
  const T_SFX = {
    // hook: the title over the photographer dashboard, in a landscape card
    w1: -3, w2: 0, w3: 3, w4: 7, w5: 13, hookOut: 74,          // the title is gone before the card grows into it
    // 1 OPEN SETTINGS: tap your name, the account menu pops, tap Settings
    morph: 78, morphEnd: 102, s1: 86, tapName: 124, menu: 125, tapSettings: 164, settings: 167,
    // 2 CONNECT TELEGRAM: Notifications in the settings nav, read the Telegram row, tap Connect Telegram
    s2: 167, tapNotif: 192, notif: 195, pan2: 238, tapConnect: 262, switch: 265, telegram: 275,
    // 3 PRESS START: the bot chat opens, the intro card lands, tap Start, /start goes out, Connected comes back
    s3: 267, tapStart: 318, sent: 328, connected: 343,
    // the payoff: the circle becomes a check; push into the bot's reply; a marker under what it sends you
    s4: 352, mark: 371, markLen: 12,
    // end lockup: one beat drop on the lock, then silence (L0001)
    end: 442, lock: 452, cta: 460, url: 466, last: 508,
  };
  // the voiceover cut (index120vo.html / ?vo=1), on the take's measured phrases (edit/vo/take1.mp3, 23.56 s):
  // hook 0.04-2.82 s, "One" 3.22, "tap your name" 5.25-6.0, "then Settings" -7.07, "Two" 7.46, "Notifications" ~8.8,
  // "Connect Telegram" -11.27, "Three" 11.69, "Press Start" 14.63-15.2, "Done" 15.71, the list 16.51-19.0,
  // "Turn it on at outtakes dot S G" 21.07-23.33. Each tap lands on its word; holds stretch where nothing moves.
  const T_VO = {
    w1: -3, w2: 0, w3: 3, w4: 7, w5: 13, hookOut: 82,
    morph: 86, morphEnd: 110, s1: 94, tapName: 172, menu: 173, tapSettings: 204, settings: 207,
    s2: 220, tapNotif: 264, notif: 267, pan2: 302, tapConnect: 326, switch: 329, telegram: 339,
    s3: 349, tapStart: 446, sent: 456, connected: 471,
    s4: 476, mark: 496, markLen: 70,
    end: 628, lock: 638, cta: 648, url: 672, last: 716,       // the url lands on "dot S G"
  };
  const VO = !!window.HTB_VO || new URLSearchParams(location.search).get('vo') === '1';
  const T = VO ? T_VO : T_SFX;
  const STEPS = [
    { n: '1', f: T.s1, title: 'OPEN SETTINGS', sub: 'Tap your name, then Settings.' },
    { n: '2', f: T.s2, title: 'CONNECT TELEGRAM', sub: 'Notifications, then Connect Telegram.' },
    { n: '3', f: T.s3, title: 'PRESS START', sub: 'Telegram opens the Outtakes bot.' },
    { n: 'check', f: T.s4, title: "YOU'RE CONNECTED.", sub: 'New bookings, payments, messages and payouts.' },
  ];
  const HOOK = [[['GET', T.w1], ['YOUR', T.w2], ['BOOKINGS', T.w3]], [['ON', T.w4], ['TELEGRAM', T.w4 + 2]], [['IN 3 STEPS.', T.w5]]];

  // card: the hook shows the whole dashboard (landscape, the plate's own aspect); then it grows into the step card
  const CARD_A = { x: 90, y: 800, w: 900, h: 591, r: 30 };
  const CARD_B = { x: 90, y: 580, w: 900, h: 920, r: 44 };
  const PAD = 130;
  const SLOT = { circle: 322, title: 424, sub: 508, r: 42 };

  // plate frame remaps: [film frame, plate frame]; each press lands where the recording answers it
  // (menu pops at plate 5-9 of 60 fps; Connect Telegram's pressed state 75-81; bot: card 26-36, Start pressed 104,
  // tooltip off 107-110, /start 133-144, Connected 152-163)
  const REMAP = {
    menu: [[T.menu, 4], [T.menu + 3, 10], [T.settings, 50]],
    notif: [[T.notif, 1], [T.tapConnect - 1, 73], [T.tapConnect, 75], [T.tapConnect + 3, 81]],
    tg: [[T.telegram, 22], [T.telegram + 4, 26], [T.telegram + 14, 36], [T.tapStart - 1, 103], [T.tapStart, 104],
         [T.tapStart + 6, 110], [T.sent - 1, 132], [T.sent + 11, 144], [T.connected - 1, 151], [T.connected + 11, 163], [T.end, 210]],
  };

  // cameras per segment: [frame, cx, cy, zoom, curve into this key, zoom dip]; crop coordinates of that segment
  // (web: 2370 x 1556 below Safari's bar; tg: the bot chat, 1572 x 1606). The camera never overshoots.
  const CAM = {
    dash: [[0, 1185, 778, 0.3797], [T.morph, 1185, 778, 0.392, 'lin'], [T.morphEnd, 470, 1096, 1.0, 'MORPH'],
           [T.tapName, 472, 1098, 1.02, 'lin'], [T.menu + 14, 470, 1050, 1.04, 'io'], [T.settings, 470, 1046, 1.05, 'lin']],
    // My account: the nav and the whole page title inside the safe area (title x 1016-1318 -> screen <= 930)
    set: [[T.settings, 928, 462, 1.0], [T.notif, 930, 464, 1.05, 'lin'], [T.notif + 18, 1450, 460, 1.0, 'io'],
          [T.pan2, 1452, 462, 1.04, 'lin'], [T.pan2 + 14, 2160, 470, 1.15, 'io'], [T.switch, 2163, 472, 1.2, 'lin']],
    // the bot's intro card (x 94-1490) and the /start bubble (x 1306-1558) stay whole: zoom <= 0.64 here
    tg: [[T.telegram, 786, 803, 0.5725], [T.tapStart - 20, 786, 812, 0.58, 'lin'], [T.tapStart - 6, 786, 887, 0.64, 'io'],
         [T.tapStart + 8, 786, 889, 0.64, 'lin'], [T.sent + 8, 786, 803, 0.5725, 'io'], [T.connected + 6, 786, 805, 0.575, 'lin'],
         // the reply's text (x 52-929) inside the Reels safe area: zoom 0.93-0.95, centred at x 523
         [T.connected + 22, 523, 1111, 0.93, 'io'], [T.end, 523, 1116, 0.95, 'lin']],
  };
  CAM.switch = [[T.switch, 0, 0, 1], [T.telegram, 0, 0, 1]];         // the app switch moves the pages, not the camera
  const SEGS = [['dash', 0, T.settings], ['set', T.settings, T.switch], ['switch', T.switch, T.telegram], ['tg', T.telegram, T.end]];

  // taps: press frame, segment, target (crop coordinates), where the finger comes from (screen), and the element that
  // answers the press (rect, the colour around it) where the recording has no pressed state of its own
  const TAPS = [
    { press: T.tapName, seg: 'dash', p: [184, 1464], from: [980, 1720], rect: [12, 1428, 470, 80], bg: COL.white, s: 0.03 },
    { press: T.tapSettings, seg: 'dash', p: [172, 1004], from: [900, 1700], rect: [24, 978, 470, 54], bg: COL.white, s: 0.03 },
    { press: T.tapNotif, seg: 'set', p: [685, 314], from: [960, 1700], rect: [556, 290, 260, 48], bg: COL.page, s: 0.04 },
    { press: T.tapConnect, seg: 'set', p: [2148, 476], from: [1000, 1740] },
    { press: T.tapStart, seg: 'tg', p: [794, 1484], from: [980, 1780] },
  ];
  // the bot's reply, settled (tg plate 163+): "new" + "bookings, payments, messages and payouts." get the marker
  const MARK = [[872, 1158, 934, 1198], [46, 1203, 734, 1243]];

  // ------------------------------------------------------------------ helpers
  const prog = (f, a, d) => C.clamp((f - a) / d);
  const mix = (a, b, u) => a + (b - a) * u;
  const font = (fam, px) => `${px}px "${fam}"`;
  const CURVE = { lin: (u) => u, io: C.easeInOutCubic, INOUT: C.INOUT, MORPH: C.MORPH };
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
  // which web plate a frame shows: dashboard, account menu, My account, Notifications
  function webAt(f) {
    if (f < T.menu) return ['dash', 1];
    if (f < T.settings) return ['menu', frameOf('menu', f)];
    if (f < T.notif) return ['acct', 1];
    return ['notif', frameOf('notif', Math.min(f, T.switch))];
  }
  function platesFor(f) {
    const out = [];
    if (f < T.telegram) { const [s, n] = webAt(Math.min(f, T.switch - 0.01)); out.push(srcOf(s, n)); }
    if (f >= T.switch && f < T.end) out.push(srcOf('tg', frameOf('tg', f)));
    return out;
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
  function cardAt(f) {
    const u = C.MORPH(prog(f, T.morph, T.morphEnd - T.morph));
    const r = {}; for (const k of ['x', 'y', 'w', 'h', 'r']) r[k] = mix(CARD_A[k], CARD_B[k], u);
    return r;
  }
  function toScreen(seg, p, f) {
    const cam = camAt(CAM[seg], f), cd = cardAt(f);
    return [cd.x + cd.w / 2 + (p[0] - cam.x) * cam.z, cd.y + cd.h / 2 + (p[1] - cam.y) * cam.z];
  }
  // the app switch: how far the pages have slid (0 -> 1), in card widths
  const switchU = (f) => C.easeInOutCubic(prog(f, T.switch, T.telegram - T.switch));

  // ------------------------------------------------------------------ the card content
  function page(x, im, cam, w, h, ox = 0, oy = 0, sx = 0) {
    const k = cam.z, cx = PAD + w / 2 + sx, cy = PAD + h / 2;
    let x0 = cam.x - (w / 2 + PAD + sx) / k - ox, x1 = cam.x + (w / 2 + PAD - sx) / k - ox;
    let y0 = cam.y - (h / 2 + PAD) / k - oy, y1 = cam.y + (h / 2 + PAD) / k - oy;
    x0 = Math.max(x0, 0); y0 = Math.max(y0, 0); x1 = Math.min(x1, im.width); y1 = Math.min(y1, im.height);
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
  function drawWeb(x, seg, f, w, h, sx = 0) {
    const cam = camAt(CAM[seg], f), [s, n] = webAt(f), im = plate(s, n);
    page(x, im, cam, w, h, 0, 0, sx);
    if (!sx) for (const tp of TAPS) if (tp.seg === seg) pressed(x, im, cam, w, h, tp, f);
  }
  function drawTg(x, f, w, h, sx = 0) {
    const cam = camAt(CAM.tg, Math.max(f, T.telegram)), im = plate('tg', frameOf('tg', f));
    page(x, im, cam, w, h, 0, 0, sx);
    // the bot's own words, highlighted (not changed): a green marker sweeps under what it will send you
    const k = cam.z, ox0 = PAD + w / 2 + sx, oy0 = PAD + h / 2;
    const mark = (r, u) => { if (u > 0) x.fillRect(ox0 + (r[0] - cam.x) * k, oy0 + (r[1] - cam.y) * k, (r[2] - r[0]) * k * u, (r[3] - r[1]) * k); };
    x.save(); x.globalCompositeOperation = 'multiply'; x.fillStyle = 'rgba(75,255,44,0.6)';
    const m0 = Math.round(T.markLen / 4);                  // "new" first, then the list, at the pace it is read (VO cut)
    mark(MARK[0], C.easeOutCubic(prog(f, T.mark, m0))); mark(MARK[1], C.easeInOutCubic(prog(f, T.mark + m0, T.markLen - m0)));
    x.restore();
  }
  function drawContent(x, seg, f, w, h) {
    x.fillStyle = seg === 'tg' ? COL.tg : COL.page; x.fillRect(0, 0, w + PAD * 2, h + PAD * 2);
    if (seg === 'dash' || seg === 'set') { drawWeb(x, seg, f, w, h); return; }
    if (seg === 'tg') { drawTg(x, f, w, h); return; }
    // the app switch: the site slides out to the left, Telegram slides in from the right, one card width + a gap apart
    const u = switchU(f), gap = 60, off = (w + gap) * u;
    x.fillStyle = COL.page; x.fillRect(0, 0, PAD + w / 2 - off + w / 2 + gap / 2, h + PAD * 2);
    drawWeb(x, 'set', T.switch - 0.01, w, h, -off);
    x.save(); x.beginPath(); x.rect(PAD + w + gap - off, 0, w + PAD * 2, h + PAD * 2); x.clip();
    x.fillStyle = COL.tg; x.fillRect(0, 0, w + PAD * 2, h + PAD * 2);
    drawTg(x, f, w, h, w + gap - off);
    x.restore();
  }
  function drawCard(ctx, f) {
    const sg = segAt(f); if (!sg) return;
    const [seg, a, b] = sg, cd = cardAt(f), w = Math.round(cd.w), h = Math.round(cd.h);
    const [c, x] = tmp('card', w + PAD * 2, h + PAD * 2);
    x.imageSmoothingEnabled = true; x.imageSmoothingQuality = 'high';
    drawContent(x, seg, f, w, h);
    let vx = 0, vy = 0;
    if (seg === 'switch') {
      vx = -(switchU(f + 0.5) - switchU(f - 0.5)) * (w + 60);
    } else if (f - 0.5 >= a && f + 0.5 < b) {
      const c0 = camAt(CAM[seg], f - 0.5), c1 = camAt(CAM[seg], f + 0.5), z = camAt(CAM[seg], f).z;
      vx = -(c1.x - c0.x) * z; vy = -(c1.y - c0.y) * z;
    }
    const SHUTTER = window.HTB_SHUTTER || 0.5, len = Math.min(2 * PAD - 10, Math.hypot(vx, vy) * SHUTTER);
    ctx.save();
    ctx.shadowColor = 'rgba(10,12,16,0.20)'; ctx.shadowBlur = 70 * E.scale; ctx.shadowOffsetY = 26 * E.scale;
    ctx.fillStyle = COL.page; rr(ctx, cd.x, cd.y, cd.w, cd.h, cd.r); ctx.fill();
    ctx.restore();
    ctx.save(); rr(ctx, cd.x, cd.y, cd.w, cd.h, cd.r); ctx.clip();
    const K = len > 3 ? Math.min(28, Math.ceil(len / 3)) : 1;
    const ux = len > 0 ? vx / Math.hypot(vx, vy) : 0, uy = len > 0 ? vy / Math.hypot(vx, vy) : 0;
    for (let k = 0; k < K; k++) {
      const s = K === 1 ? 0 : (k / (K - 1) - 0.5) * len;
      ctx.globalAlpha = 1 / (k + 1);
      ctx.drawImage(c, 0, 0, (w + PAD * 2) * E.scale, (h + PAD * 2) * E.scale,
                    cd.x - PAD + ux * s, cd.y - PAD + uy * s, w + PAD * 2, h + PAD * 2);
    }
    ctx.globalAlpha = 1;
    ctx.restore();
    ctx.save(); rr(ctx, cd.x + 1, cd.y + 1, cd.w - 2, cd.h - 2, cd.r - 1);
    ctx.strokeStyle = 'rgba(255,255,255,0.85)'; ctx.lineWidth = 2; ctx.stroke(); ctx.restore();
  }

  // ------------------------------------------------------------------ the finger (parks, presses, lifts; no rings)
  function drawFinger(ctx, tap, f) {
    const appear = tap.press - 16, park = tap.press - 6;
    if (f < appear || f > tap.press + 9 || f >= T.end) return;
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
        if (li === 2) {                                         // "IN 3 STEPS." sits on a green highlight that wipes in
          const wu = C.easeOutCubic(prog(f, f0 + 1, 7)), bw = spr.tw + 44, bh = sp.px * 0.86;
          ctx.save(); ctx.globalAlpha = 1 - out; ctx.fillStyle = COL.green;
          rr(ctx, px - bw * breathe / 2, py - bh * breathe / 2 - 4 - 60 * out, bw * breathe * wu, bh * breathe, 14); ctx.fill(); ctx.restore();
        }
        blit(ctx, spr, px, py, breathe, a, bl);
      });
    });
  }
  function drawCheck(ctx, f, t0) {                    // the circle's last state: a check that draws itself on
    const p = C.easeOutCubic(prog(f, t0 + 4, 9));
    const pts = [[-15, 1], [-5, 12], [16, -11]], seg1 = Math.hypot(10, 11), seg2 = Math.hypot(21, 23), L = (seg1 + seg2) * p;
    ctx.save(); ctx.strokeStyle = COL.ink; ctx.lineWidth = 8; ctx.lineCap = 'round'; ctx.lineJoin = 'round';
    ctx.beginPath(); ctx.moveTo(...pts[0]);
    if (L <= seg1) ctx.lineTo(pts[0][0] + 10 * L / seg1, pts[0][1] + 11 * L / seg1);
    else { ctx.lineTo(...pts[1]); const q = (L - seg1) / seg2; ctx.lineTo(pts[1][0] + 21 * q, pts[1][1] - 23 * q); }
    if (p > 0) ctx.stroke();
    ctx.restore();
  }
  function drawSlot(ctx, f) {
    if (f < T.s1 || f >= T.end) return;
    const roll = 12, dist = 104;
    let i = -1; for (let k = 0; k < STEPS.length; k++) if (f >= STEPS[k].f) i = k;
    const pop = C.SETTLE_SOFT(prog(f, T.s1, 10));
    ctx.save(); ctx.translate(540, SLOT.circle); ctx.scale(pop, pop);
    ctx.fillStyle = COL.green; ctx.beginPath(); ctx.arc(0, 0, SLOT.r, 0, Math.PI * 2); ctx.fill();
    ctx.beginPath(); ctx.arc(0, 0, SLOT.r, 0, Math.PI * 2); ctx.clip();
    for (let k = 0; k <= i; k++) {
      const t0 = STEPS[k].f, next = k + 1 < STEPS.length ? STEPS[k + 1].f : 1e9;
      if (f > next + roll) continue;
      const pos = (g) => (g < next ? 70 * (1 - C.easeInOutCubic(prog(g, t0, roll))) : -70 * C.easeInOutCubic(prog(g, next, roll)));
      if (STEPS[k].n === 'check') { ctx.save(); ctx.translate(0, pos(f)); drawCheck(ctx, f, t0); ctx.restore(); }
      else blit(ctx, E.cache.num[k], 0, pos(f) + 1, 1, 1, 0);
    }
    ctx.restore();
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
    for (let k = 0; k <= i; k++) {
      const t0 = STEPS[k].f + 6, next = k + 1 < STEPS.length ? STEPS[k + 1].f + 1 : 1e9;
      if (f < t0 || f > next + 6) continue;
      const inn = C.easeOutCubic(prog(f, t0, 8)), out = C.easeInCubic(prog(f, next, 5));
      blit(ctx, E.cache.sub[k], 540, SLOT.sub + 14 * (1 - inn) - 10 * out, 1, inn * (1 - out), 8 * (1 - inn) + 6 * out);
    }
  }

  // ------------------------------------------------------------------ ground and the end lockup
  function ground(ctx) {
    ctx.fillStyle = COL.ground; ctx.fillRect(0, 0, W, H);
    glow(ctx, 540, 2010, 1100, 620, '255,255,255', 0.65);
    glow(ctx, 540, -120, 900, 420, '255,255,255', 0.35);
  }
  function drawEnd(ctx, f) {
    ctx.fillStyle = COL.dark; ctx.fillRect(0, 0, W, H);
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
      ctx.fillText('Connect Telegram', 540, y + 3);
      const sh = prog(f, T.url + 12, 22);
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
  }

  // ------------------------------------------------------------------ scene
  Director.scene({
    async setup(env) {
      E = env;
      PL = await (await fetch('plates/plates.json', { cache: 'no-store' })).json();
      const hpx = fit(['GET YOUR BOOKINGS', 'ON TELEGRAM', 'IN 3 STEPS.'], 'OT Wordmark', 760, 156);
      const words = {};
      for (const line of HOOK) for (const [t] of line) words[t] = textSprite([[[t, COL.ink]]], hpx, 'OT Wordmark', 24);
      E.cache.hook = { px: hpx, words };
      const tpx = fit(STEPS.map((s) => s.title), 'OT Wordmark', 760, 92);
      E.cache.title = STEPS.map((s) => textSprite([[[s.title, COL.ink]]], tpx, 'OT Wordmark', 22));
      E.cache.sub = STEPS.map((s) => textSprite([[[s.sub, COL.sub]]], 34, 'OT Body Medium', 16));
      E.cache.num = STEPS.map((s) => textSprite([[[s.n === 'check' ? '' : s.n, COL.ink]]], 56, 'OT Wordmark', 10));
      E.cache.wordmark = textSprite([[['OUTTAKES', '#ffffff']]], fit(['OUTTAKES'], 'OT Wordmark', 760, 250), 'OT Wordmark', 30);
      E.cache.px = { hook: hpx, title: tpx };
      const [g, gx] = canvasOf(256 / E.scale, 256 / E.scale);
      const gd = gx.getImageData(0, 0, g.width, g.height);
      for (let i = 0; i < gd.data.length; i += 4) { const v = 128 + (C.hash(i * 0.37) - 0.5) * 120; gd.data[i] = gd.data[i + 1] = gd.data[i + 2] = v; gd.data[i + 3] = 255; }
      gx.putImageData(gd, 0, 0); E.cache.grain = g;
      window.__htb = { T, TAPS, STEPS, REMAP, px: E.cache.px, cam: (seg, f) => camAt(CAM[seg], f), segAt };
    },
    async prepare(t) {
      const f = Math.round(t * FPS * 1000) / 1000;
      await Promise.all(platesFor(f).map(need));
    },
    draw(ctx, t, env) {
      const f = Math.round(t * FPS * 1000) / 1000;
      ctx.setTransform(env.scale, 0, 0, env.scale, 0, 0);
      if (f >= T.end) { drawEnd(ctx, f); grain(ctx, Math.floor(f), 0.06); return; }
      ground(ctx);
      drawCard(ctx, f);
      for (const tp of TAPS) drawFinger(ctx, tp, f);
      drawHook(ctx, f);
      drawSlot(ctx, f);
      grain(ctx, Math.floor(f), 0.045);
    },
  });
})();
