/* Outtakes public launch film (clients): the problem, then the platform. Ozen Flow, built with Director.
 * 1080x1920, 30 fps, 40 s master (sound-effects cut 38.5 s). Every frame is a pure function of t (no clock, no Math.random).
 * Real photographers (credits in ../edit/assets.json): Sukishotz, Shutterfiq, char, AJ shotzs.
 * User, 29 Nov: "not being able to find photographers being the problem and the solution is the platform where they can
 * find exactly what they need" -> act 1 has no brand green; the green arrives with the turn.
 *
 *   f0-76     the team chat: "anyone know a sports photographer for sat??" -> nope / try IG? / my cousin does weddings
 *   f76-156   push to the DMs: one left on Seen (typing... then nothing), "Depends. Can we call?", "Sorry, weddings only."
 *   f156-210  the chat dims: STILL NO PHOTOGRAPHER.
 *   f210-280  the turn: the chat goes up and away, FIND EXACTLY WHAT YOU NEED. rises in, the green arrives
 *   f280-     the solution (the v7 film from the search bar on, 94 f later): search + sport chips, real cards,
 *             AJ shotzs' profile, booking, match day, the delivered photo, the grid, OUTTAKES; the 8 selling points
 *             roll through the slot, each answering a problem from act 1
 */
(function () {
  const C = Curves;
  const W = 1080, H = 1920, FPS = 30;
  const COL = { ground: '#e5e9ec', ink: '#121214', green: '#4bff2c', greenText: '#1f9e10', card: '#f4f6f7',
                bar: '#eaedf0', grey: '#6b7076', line: '#d8dde1', dark: '#0f0f11', white: '#ffffff' };
  const FILES = {
    footballNight: 'assets/shutterfiq-football-night.jpg', red10: 'assets/shutterfiq-football-red10.jpg',
    huddle: 'assets/char-floorball-huddle.jpg', collage: 'assets/char-floorball-collage.jpg',
    kid: 'assets/char-basketball-kid.jpg', volley: 'assets/char-cover.jpg', basket: 'assets/sukishotz-cover.jpg',
    blur: 'assets/sukishotz-football-blur.jpg', celeb: 'assets/sukishotz-football-celebration.jpg',
    ajHeader: 'assets/ajshotzs-football-header.jpg', ajBrazil6: 'assets/ajshotzs-football-brazil6.jpg', ajPortrait: 'assets/ajshotzs-football-portrait.jpg', rugby: 'assets/teaser-more-3.jpg', padel: 'assets/teaser-more-14.jpg',
    sepak: 'assets/teaser-more-15.jpg', silat: 'assets/teaser-more-2.jpg',
    avSuki: 'assets/sukishotz-avatar.png', avShut: 'assets/shutterfiq-avatar.png', avChar: 'assets/char-avatar.png',
    avAJ: 'assets/ajshotzs-avatar.png',
  };
  // focus points (source px) and grading per photo
  const FOCUS = { footballNight: [1150, 760], red10: [1130, 800], huddle: [870, 1140], collage: [900, 1200],
                  kid: [480, 650], volley: [360, 150], basket: [330, 230], blur: [430, 600], celeb: [450, 620],
                  ajHeader: [470, 330], ajBrazil6: [612, 400], ajPortrait: [900, 520], rugby: [1000, 650], padel: [900, 1000], sepak: [600, 700], silat: [560, 290] };
  const IMG = {};
  const DATE = 'Sat 12 Dec';                      // the example booking date, defined once
  let E = null;                                   // env
  // the timeline (frames @30). Holds follow the reading rule: 0.3 s per word + 0.6 s.
  const OFF = 94;                                 // act 1 (the problem and the turn) comes first: the solution starts 94 f later
  const T = { header: 186, bar: 196, type: 222, go: 244, press: 252, results: 256, scroll: 330, carousel: 395, tapCard: 412,
              morph: 416, profIn: 430, profSwipe: 470, tapPkg: 525, sheet: 535, tapDay: 590, tapBook: 612,
              accepted: 660, tapPay: 684, whip: 740, match: 768, cardIn: 800, chip: 824, grid: 880, collapse: 958, mark: 968,
              lock: 986, cta: 992, url: 1002 };
  for (const k of Object.keys(T)) T[k] += OFF;
  // the selling points (user, 29 Nov: all eight, as bold lines on screen). [frame, parts [text, keyword?], scheme]
  const BAND = [
    [200, [['EVERY SPORT. ', 0], ['ONE PLACE.', 1]], 'light'],
    [300, [['REAL ', 0], ['PORTFOLIOS.', 1]], 'light'],
    [445, [['CLEAR PRICES ', 0], ['UPFRONT.', 1]], 'light'],
    [545, [["SEE WHO'S ", 0], ['FREE.', 1]], 'dim'],
    [618, [['PAY ONCE ', 0], ['THEY ACCEPT.', 1]], 'dim'],
    [686, [['SECURE ', 1], ['PAYMENTS.', 0]], 'dim', T.whip],     // leaves with the booking page: match day runs clean ("Then just play.")
    [808, [['PHOTOS ', 0], ['DELIVERED.', 1]], 'dark'],
    [895, [['GET ', 0], ['FEATURED.', 1]], 'dark'],
  ].map(([fr, parts, sch, out]) => [fr + OFF, parts, sch, out]);   // an explicit out frame is already on the shifted T
  const BAND_OUT = 950 + OFF, BAND_Y = 335;
  const F = (t) => t * FPS;
  const prog = (f, a, d) => C.clamp((f - a) / d);
  const font = (fam, px) => `${px}px "${fam}"`;
  const mix = (a, b, u) => a + (b - a) * u;
  const SET15_ = C.settle(0.015);                 // UI landings: 1.5 % overshoot (house range 1-3 %)
  const SET15 = (u) => { const v = SET15_(u), w = C.smoothstep((u - 0.7) / 0.3); return v + (1 - v) * w; };   // lands exactly, no end snap
  const SCR = C.bezier(0.3, 0.0, 0.1, 1.0);       // flick scroll: soft start, long brake

  // ------------------------------------------------------------------ drawing helpers
  function rr(ctx, x, y, w, h, r) { ctx.beginPath(); ctx.roundRect(x, y, w, h, Math.max(0, Math.min(r, w / 2, h / 2))); }
  function cover(ctx, im, x, y, w, h, fx, fy, zoom = 1, filter = null) {
    const k = Math.max(w / im.width, h / im.height) * zoom, sw = w / k, sh = h / k;
    const sx = C.clamp(fx - sw / 2, 0, im.width - sw), sy = C.clamp(fy - sh / 2, 0, im.height - sh);
    if (filter) ctx.filter = filter;
    ctx.drawImage(im, sx, sy, sw, sh, x, y, w, h);
    if (filter) ctx.filter = 'none';
  }
  function photo(ctx, key, x, y, w, h, zoom = 1, dx = 0, dy = 0) {
    const [fx, fy] = FOCUS[key];
    cover(ctx, IMG[key], x, y, w, h, fx + dx, fy + dy, zoom, key === 'volley' ? 'contrast(1.45) brightness(0.86)' : null);
  }
  function shadow(ctx, blur, dy, a) { ctx.shadowColor = `rgba(10,12,16,${a})`; ctx.shadowBlur = blur * E.scale; ctx.shadowOffsetY = dy * E.scale; }
  function noShadow(ctx) { ctx.shadowColor = 'transparent'; ctx.shadowBlur = 0; ctx.shadowOffsetY = 0; }
  function canvasOf(w, h) {
    const c = document.createElement('canvas');
    c.width = Math.max(1, Math.ceil(w * E.scale)); c.height = Math.max(1, Math.ceil(h * E.scale));
    const x = c.getContext('2d'); x.setTransform(E.scale, 0, 0, E.scale, 0, 0);
    return [c, x];
  }
  function tmp(name, w, h) {                      // reusable scratch canvas
    const key = 'tmp_' + name, cw = Math.ceil(w * E.scale), ch = Math.ceil(h * E.scale);
    let c = E.cache[key];
    if (!c || c.width < cw || c.height < ch) { c = document.createElement('canvas'); c.width = cw; c.height = ch; E.cache[key] = c; }
    const x = c.getContext('2d'); x.setTransform(1, 0, 0, 1, 0, 0); x.clearRect(0, 0, c.width, c.height);
    x.setTransform(E.scale, 0, 0, E.scale, 0, 0);
    return [c, x];
  }
  // a sprite drawn with directional motion blur: K copies averaged ('lighter' with alpha 1/K) along (vx, vy)
  function smear(ctx, spr, cx, cy, sc, vx, vy, alpha) {
    const w = spr.w * sc, h = spr.h * sc, len = Math.hypot(vx, vy);
    const K = Math.max(1, Math.min(10, Math.round(len / 10)));
    if (K === 1) { ctx.globalAlpha = alpha; ctx.drawImage(spr.c, cx - w / 2, cy - h / 2, w, h); ctx.globalAlpha = 1; return; }
    const pw = w + Math.abs(vx), ph = h + Math.abs(vy);
    const [c, x] = tmp('smear', pw, ph);
    x.globalCompositeOperation = 'lighter'; x.globalAlpha = 1 / K;
    for (let k = 0; k < K; k++) {
      const s = k / (K - 1) - 0.5;
      x.drawImage(spr.c, pw / 2 - w / 2 + s * vx, ph / 2 - h / 2 + s * vy, w, h);
    }
    x.globalCompositeOperation = 'source-over'; x.globalAlpha = 1;
    ctx.globalAlpha = alpha;
    ctx.drawImage(c, 0, 0, pw * E.scale, ph * E.scale, cx - pw / 2, cy - ph / 2, pw, ph);
    ctx.globalAlpha = 1;
  }
  function textSprite(lines, px, fam, colours, pad = 30, lead = 0.86) {   // lines: [[text, colour], ...] per line
    const [m] = canvasOf(4, 4); const mx = m.getContext('2d'); mx.font = font(fam, px);
    const widths = lines.map((ln) => ln.reduce((s, [t]) => s + mx.measureText(t).width, 0));
    const asc = px * 0.80, desc = px * 0.06, lh = px * lead;
    const w = Math.max(...widths) + pad * 2 + px * 0.2, h = asc + desc + lh * (lines.length - 1) + pad * 2;
    const [c, x] = canvasOf(w, h); x.font = font(fam, px); x.textBaseline = 'alphabetic';
    lines.forEach((ln, i) => {
      let xx = (w - widths[i]) / 2; const yy = pad + asc + i * lh;
      for (const [t, col] of ln) { x.fillStyle = col || colours; x.fillText(t, xx, yy); xx += x.measureText(t).width; }
    });
    return { c, w, h };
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
  function touch(ctx, f, path, tPress) {          // a finger: arrives on an arc, hovers, presses, ring
    const [a, b, x0, y0, x1, y1] = path;
    if (f < a || f > tPress + 16) return;
    const u = C.easeInOutCubic(prog(f, a, b - a));
    const cxp = (x0 + x1) / 2 + 160, cyp = Math.min(y0, y1) - 80;     // bezier control: a bow, not a straight diagonal
    const x = (1 - u) ** 2 * x0 + 2 * (1 - u) * u * cxp + u * u * x1, y = (1 - u) ** 2 * y0 + 2 * (1 - u) * u * cyp + u * u * y1;
    const press = f >= tPress ? Math.sin(Math.PI * prog(f, tPress, 6)) : 0;
    const fade = 1 - prog(f, tPress + 8, 8);
    ctx.save(); ctx.globalAlpha = 0.9 * fade * prog(f, a, 5);
    ctx.fillStyle = 'rgba(18,18,20,0.22)'; ctx.strokeStyle = 'rgba(255,255,255,0.95)'; ctx.lineWidth = 4;
    ctx.beginPath(); ctx.arc(x, y, 40 * (1 - 0.16 * press), 0, Math.PI * 2); ctx.fill(); ctx.stroke();
    if (f >= tPress) {
      const r = prog(f, tPress, 14);
      ctx.globalAlpha = (1 - r) * 0.6 * fade; ctx.strokeStyle = COL.green; ctx.lineWidth = 5;
      ctx.beginPath(); ctx.arc(x, y, 40 + 70 * C.easeOutCubic(r), 0, Math.PI * 2); ctx.stroke();
    }
    ctx.restore();
  }
  const pressScale = (f, tp) => 1 - 0.035 * Math.sin(Math.PI * prog(f, tp, 8));

  // ------------------------------------------------------------------ act 1: the problem (f0-210) and the turn (f210-280)
  const P = { push: 76, dm: [94, 104, 114], seen: 122, typeA: 128, ghost: 150, rep: [134, 148], dim: 156, stmt: 160,
              out: 208, away: 210, turn: 214 };
  const GROUP = [               // [arrival frame, who ('' = you), text]; the first two are history, already there
    [-200, 'Kai', 'match confirmed, sat 4pm'], [-190, 'Ben', 'lets get proper photos this time'],
    [-4, '', 'anyone know a sports photographer for sat??'], [26, 'Ben', 'nope'], [38, 'Kai', 'try IG?'],
    [50, 'Jun', 'my cousin does weddings']];
  const TYPING = [[8, 24], [60, 76]];                     // the group's typing dots [from, to]: after the second, nobody
  const DMS = [
    { name: 'Photographer from IG', ini: 'P', col: '#c3cad0', when: '2d', out: 'Hi! Are you free Sat 12 Dec? Football match.' },
    { name: 'Sports studio', ini: 'S', col: '#d3cdc4', when: '1d', out: 'How much for 2 hours?', reply: 'Depends. Can we call?' },
    { name: "Jun's cousin", ini: 'J', col: '#c9d3c6', when: '5h', out: 'Do you shoot football?', reply: 'Sorry, weddings only.' },
  ];
  const PX = 110, PW = 820, PY = 300, PH = 1200, BUB = 38, CHAT_IN = '#eef0f2';
  const yT = (f) => 900 - 0.3 * Math.max(0, f - (P.turn + 16));          // the turn statement drifts up while it holds
  const creepT = (f) => 1 + 0.03 * prog(f, P.turn + 16, 66);
  function wrap(ctx, text, maxW) {
    const out = []; let line = '';
    for (const w of text.split(' ')) { const t = line ? line + ' ' + w : w; if (line && ctx.measureText(t).width > maxW) { out.push(line); line = w; } else line = t; }
    if (line) out.push(line);
    return out;
  }
  function bubbleSize(ctx, text, maxW) {
    ctx.font = font('OT Body', BUB); const lines = wrap(ctx, text, maxW - 56);
    return { lines, w: Math.max(...lines.map((l) => ctx.measureText(l).width)) + 56, h: lines.length * BUB * 1.3 + 34 };
  }
  function bubble(ctx, x, y, text, mine, maxW) {          // x: left edge (theirs) or right edge (mine); y: top
    const b = bubbleSize(ctx, text, maxW), bx = mine ? x - b.w : x;
    ctx.fillStyle = mine ? COL.ink : CHAT_IN;
    ctx.beginPath(); ctx.roundRect(bx, y, b.w, b.h, mine ? [32, 32, 8, 32] : [32, 32, 32, 8]); ctx.fill();
    ctx.fillStyle = mine ? '#ffffff' : COL.ink; ctx.font = font('OT Body', BUB); ctx.textAlign = 'left'; ctx.textBaseline = 'alphabetic';
    b.lines.forEach((l, i) => ctx.fillText(l, bx + 28, y + 17 + BUB * 0.98 + i * BUB * 1.3));
    return b;
  }
  function typingDots(ctx, x, y, f) {                     // three dots bouncing in an incoming bubble
    ctx.fillStyle = CHAT_IN; ctx.beginPath(); ctx.roundRect(x, y, 116, 68, [32, 32, 32, 8]); ctx.fill();
    for (let i = 0; i < 3; i++) {
      const b = Math.max(0, Math.sin(f * 0.42 - i * 0.9));
      ctx.fillStyle = `rgba(107,112,118,${0.45 + 0.4 * b})`; ctx.beginPath(); ctx.arc(x + 34 + i * 24, y + 36 - 7 * b, 7, 0, Math.PI * 2); ctx.fill();
    }
  }
  function avatar(ctx, cx, cy, r, ini, col) {
    ctx.fillStyle = '#ffffff'; ctx.beginPath(); ctx.arc(cx, cy, r + 4, 0, Math.PI * 2); ctx.fill();
    ctx.fillStyle = col; ctx.beginPath(); ctx.arc(cx, cy, r, 0, Math.PI * 2); ctx.fill();
    ctx.fillStyle = '#4a4f55'; ctx.font = font('OT Body Medium', r * 0.9); ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
    ctx.fillText(ini, cx, cy + 2); ctx.textAlign = 'left'; ctx.textBaseline = 'alphabetic';
  }
  function chatPanel(ctx, x, title, sub) {                 // the card the chat lives in, with its header
    shadow(ctx, 50, 18, 0.10); ctx.fillStyle = COL.white; rr(ctx, x, PY, PW, PH, 44); ctx.fill(); noShadow(ctx);
    ctx.strokeStyle = COL.ink; ctx.lineWidth = 5; ctx.lineCap = 'round'; ctx.lineJoin = 'round';
    ctx.beginPath(); ctx.moveTo(x + 58, PY + 52); ctx.lineTo(x + 40, PY + 70); ctx.lineTo(x + 58, PY + 88); ctx.stroke();
    ctx.textAlign = 'left'; ctx.textBaseline = 'alphabetic';
    ctx.fillStyle = COL.ink; ctx.font = font('OT Body Medium', 40); ctx.fillText(title, x + (sub ? 214 : 88), PY + (sub ? 66 : 84));
    if (sub) { ctx.fillStyle = COL.grey; ctx.font = font('OT Body', 27); ctx.fillText(sub, x + 214, PY + 104); }
    ctx.fillStyle = COL.line; ctx.fillRect(x + 30, PY + 138, PW - 60, 2);
  }
  function drawGroup(ctx, f, x) {
    chatPanel(ctx, x, 'Saturday match', 'Ben, Kai, Jun, you');
    [['B', '#c3cad0'], ['K', '#d3cdc4'], ['J', '#c9d3c6']].forEach(([ini, col], i) => avatar(ctx, x + 112 + i * 30, PY + 70, 29, ini, col));
    const items = GROUP.map(([a, who, text]) => ({ a, d: 1e9, who, text })).concat(TYPING.map(([a, d]) => ({ a, d, typing: true })));
    items.sort((p, q) => p.a - q.a);
    const maxW = 620, gap = 18;
    const size = items.map((it) => (it.typing ? { h: 68 } : bubbleSize(ctx, it.text, maxW)));
    const e = items.map((it) => C.easeOutCubic(prog(f, it.a, 10)) * (1 - C.easeInOutCubic(prog(f, it.d, 6))));
    const hOf = (i) => (size[i].h + (items[i].who ? 36 : 0) + gap) * e[i];
    let y = PY + 176;                                   // a short thread: it starts under the header and grows down
    ctx.save(); ctx.beginPath(); ctx.rect(x, PY + 142, PW, PH - 142); ctx.clip();
    items.forEach((it, i) => {
      const h = hOf(i);
      if (e[i] > 0.001) {
        const u = prog(f, it.a, 12), sc = 0.9 + 0.1 * SET15(u), al = C.clamp(u * 3) * (1 - prog(f, it.d, 4));
        const mine = !it.who && !it.typing, ox = mine ? x + PW - 40 : x + 40;
        ctx.save(); ctx.globalAlpha = al; ctx.translate(ox, y + h); ctx.scale(sc, sc); ctx.translate(-ox, -(y + h));
        let yy = y;
        if (it.who) { ctx.fillStyle = COL.grey; ctx.font = font('OT Body Medium', 26); ctx.textAlign = 'left'; ctx.fillText(it.who, x + 48, yy + 26); yy += 36; }
        if (it.typing) typingDots(ctx, x + 40, yy, f); else bubble(ctx, ox, yy, it.text, mine, maxW);
        ctx.restore();
      }
      y += h;
    });
    ctx.restore();
  }
  function drawDMs(ctx, f, x) {
    chatPanel(ctx, x, 'Messages', '');
    DMS.forEach((d, k) => {
      const u = prog(f, P.dm[k], 14);
      if (u <= 0) return;
      const a0 = C.clamp(u * 3), y0 = PY + 172 + k * 336 + (1 - SET15(u)) * 60;
      ctx.save(); ctx.globalAlpha = a0;
      if (k) { ctx.fillStyle = COL.line; ctx.fillRect(x + 30, y0 - 20, PW - 60, 2); }
      avatar(ctx, x + 74, y0 + 30, 30, d.ini, d.col);
      ctx.fillStyle = COL.ink; ctx.font = font('OT Body Medium', 32); ctx.textAlign = 'left'; ctx.fillText(d.name, x + 124, y0 + 42);
      ctx.fillStyle = COL.grey; ctx.font = font('OT Body', 26); ctx.textAlign = 'right'; ctx.fillText(d.when, x + PW - 40, y0 + 42); ctx.textAlign = 'left';
      const b = bubble(ctx, x + PW - 40, y0 + 78, d.out, true, 580);
      const ry = y0 + 78 + b.h + 12;
      if (d.reply) {                                     // a reply that does not help
        const ru = prog(f, P.rep[k - 1], 12);
        if (ru > 0) {
          const sc = 0.9 + 0.1 * SET15(ru);
          ctx.save(); ctx.globalAlpha = a0 * C.clamp(ru * 3); ctx.translate(x + 40, ry + 80); ctx.scale(sc, sc); ctx.translate(-(x + 40), -(ry + 80));
          bubble(ctx, x + 40, ry, d.reply, false, 580); ctx.restore();
        }
      } else {                                           // Seen, typing... then nothing
        const su = prog(f, P.seen, 6);
        if (su > 0) { ctx.globalAlpha = a0 * su; ctx.fillStyle = COL.grey; ctx.font = font('OT Body', 26); ctx.textAlign = 'right'; ctx.fillText('Seen', x + PW - 46, ry + 24); ctx.textAlign = 'left'; ctx.globalAlpha = a0; }
        const tu = prog(f, P.typeA, 6) * (1 - prog(f, P.ghost, 6));
        if (tu > 0) { ctx.save(); ctx.globalAlpha = a0 * tu; typingDots(ctx, x + 40, ry + 36, f); ctx.restore(); }
      }
      ctx.restore();
    });
  }
  function drawProblem(ctx, f) {
    if (f >= T.header) return;
    const pu = C.easeInOutCubic(prog(f, P.push, 22));                 // push: the group chat goes left, the DMs follow
    const au = C.easeInOutCubic(prog(f, P.away, 32));                 // the turn: the chat goes up and away
    const z = 1 + 0.04 * prog(f, 0, P.out);                            // a slow creep while the problem builds
    const rise = 190 * (1 - SET15(prog(f, -3, 18)));                    // frame 0: the chat is still springing up into place
    const drift = -0.35 * Math.min(f, P.away);                          // and it keeps floating up slowly (camera alive, ~10 px/s)
    if (au < 1) {
      ctx.save(); ctx.translate(0, rise + drift - 1700 * au); ctx.translate(540, 900); ctx.scale(z, z); ctx.translate(-540, -900);
      if (pu < 1) drawGroup(ctx, f, PX - 1100 * pu);
      if (pu > 0) drawDMs(ctx, f, PX + 1100 * (1 - pu));
      ctx.restore();
    }
    // STILL NO PHOTOGRAPHER.: the chat dims and the line lands; at the turn it leaves upwards and the light comes back
    const dim = 0.8 * C.easeOutCubic(prog(f, P.dim, 10)) * (1 - C.easeInOutCubic(prog(f, P.out, 12)));
    if (dim > 0) { ctx.fillStyle = `rgba(15,15,17,${dim})`; ctx.fillRect(-100, -100, W + 200, H + 200); }
    if (f >= P.stmt) {
      const su = prog(f, P.stmt, 14), ou = C.easeInCubic(prog(f, P.out, 20));
      if (ou < 1) {
        const vy = 1300 * (C.easeInCubic(prog(f + 0.5, P.out, 20)) - C.easeInCubic(prog(f - 0.5, P.out, 20)));
        const sc = (1.1 - 0.1 * SET15(su)) * (1 + 0.05 * prog(f, P.stmt + 8, 40));     // it keeps growing while it holds
        smear(ctx, E.cache.stProblem, 540, 900 - 1300 * ou, sc, 0, -vy * 0.5, C.clamp(su * 3));
      }
    }
    // FIND EXACTLY WHAT YOU NEED.: rises in behind the chat; the header (drawSearch) takes it up and away from T.header
    if (f >= P.turn) {
      const tu = prog(f, P.turn, 16), lift = 300 * (1 - SET15(tu));
      const vy = 300 * (SET15(prog(f + 0.5, P.turn, 16)) - SET15(prog(f - 0.5, P.turn, 16)));
      smear(ctx, E.cache.stTurn, 540, yT(f) + lift, creepT(f), 0, -vy * 0.5, C.clamp(tu * 2.5));
    }
  }
  function statementPx(texts, maxW, maxPx) {              // one size for both statements: the widest line fits maxW
    const [m] = canvasOf(4, 4); const mx = m.getContext('2d'); let px = maxPx;
    const wid = () => { mx.font = font('OT Wordmark', px); return Math.max(...texts.map((t) => mx.measureText(t).width)); };
    while (px > 60 && wid() > maxW) px -= 4;
    return px;
  }

  // ------------------------------------------------------------------ cards
  const CARDS = [
    { name: 'Sukishotz', sports: 'Football · Basketball · Rugby', pl: 'From', price: 'S$90', av: 'avSuki', cover: ['basket'] },
    { name: 'Shutterfiq', sports: 'Football · Basketball · Events and …', pl: 'From', price: 'S$80', av: 'avShut', cover: ['footballNight'] },
    { name: 'AJ shotzs', sports: 'Football · Basketball · Rugby', pl: 'Football from', price: 'S$65', av: 'avAJ', cover: ['ajHeader', 'ajBrazil6'] },
  ];
  const CASE = 2;                                 // AJ shotzs: the photographer we follow end to end (user, 29 Nov)
  const PRO = { name: 'AJ shotzs', av: 'avAJ', pl: 'Football from', price: 'S$65', carousel: ['ajHeader', 'ajBrazil6', 'ajPortrait'],
                strip: ['ajHeader', 'ajBrazil6', 'ajPortrait'], match: 'ajHeader', delivered: 'ajBrazil6' };
  // the real site card, rebuilt from the screenshots (741 px reference width)
  function drawCard(ctx, card, x, y, w, carousel = 0, alpha = 1) {
    const k = w / 741, h = 656 * k;
    ctx.save(); ctx.globalAlpha = alpha;
    shadow(ctx, 44, 20, 0.10); ctx.fillStyle = COL.card; rr(ctx, x, y, w, h, 30 * k); ctx.fill(); noShadow(ctx);
    const px = x + 20 * k, py = y + 25 * k, pw = 693 * k, ph = 462 * k;
    ctx.save(); rr(ctx, px, py, pw, ph, 24 * k); ctx.clip();
    const n = card.cover.length, slide = carousel * pw;
    for (let i = 0; i < n; i++) {
      const ox = i * pw - slide; if (ox > pw || ox < -pw) continue;
      photo(ctx, card.cover[i], px + ox, py, pw, ph, 1.0);
    }
    ctx.restore();
    const active = Math.round(carousel);
    for (let i = 0; i < 5; i++) {
      ctx.fillStyle = i === active ? 'rgba(255,255,255,1)' : 'rgba(255,255,255,0.55)';
      ctx.beginPath(); ctx.arc(x + w / 2 + (i - 2) * 21 * k, py + ph - 24 * k, 5.5 * k, 0, Math.PI * 2); ctx.fill();
    }
    ctx.fillStyle = COL.bar; rr(ctx, x + 22 * k, y + 506 * k, 697 * k, 130 * k, 26 * k); ctx.fill();
    ctx.save(); ctx.beginPath(); ctx.arc(x + 87 * k, y + 568 * k, 40 * k, 0, Math.PI * 2); ctx.clip();
    ctx.drawImage(IMG[card.av], x + 47 * k, y + 528 * k, 80 * k, 80 * k); ctx.restore();
    ctx.textBaseline = 'alphabetic'; ctx.textAlign = 'left';
    ctx.fillStyle = '#222428'; ctx.font = font('OT Body Medium', 25 * k); ctx.fillText(card.name, x + 150 * k, y + 558 * k);
    ctx.fillStyle = COL.grey; ctx.font = font('OT Body', 21 * k); ctx.fillText(card.sports, x + 150 * k, y + 597 * k);
    ctx.textAlign = 'right'; ctx.font = font('OT Body Medium', 25 * k); ctx.fillStyle = '#222428';
    const pr = x + 697 * k; ctx.fillText(card.price, pr, y + 558 * k);
    const pwid = ctx.measureText(card.price).width;
    ctx.font = font('OT Body', 21 * k); ctx.fillStyle = COL.grey; ctx.fillText(card.pl + ' ', pr - pwid, y + 558 * k);
    // heart outline
    ctx.strokeStyle = COL.grey; ctx.lineWidth = 2.4 * k; const hx = x + 682 * k, hy = y + 590 * k, s = 10 * k;
    ctx.beginPath(); ctx.moveTo(hx, hy + s * 0.9);
    ctx.bezierCurveTo(hx - s * 1.4, hy - s * 0.1, hx - s * 0.9, hy - s * 1.2, hx, hy - s * 0.45);
    ctx.bezierCurveTo(hx + s * 0.9, hy - s * 1.2, hx + s * 1.4, hy - s * 0.1, hx, hy + s * 0.9); ctx.stroke();
    ctx.restore();
    return h;
  }

  // ------------------------------------------------------------------ search, results, profile (f175-446)
  const BAR = { x: 110, w: 820, h: 124 };          // Instagram safe zone: right edge <= 930
  const LIST_X = 150, LIST_W = 780, LIST_Y0 = 680, LIST_GAP = 28;
  function scrollY(f) {
    const amt = LIST_Y0 + CASE * (656 * LIST_W / 741 + LIST_GAP) + 656 * LIST_W / 741 / 2 - 980;
    const drift = 0.7 * C.clamp(f - (T.results + 26), 0, T.morph + 22 - (T.results + 26));   // the list is already moving before the flick
    return -drift - amt * SCR(prog(f, T.scroll, 30));
  }
  const SPORTS = ['Football', 'Floorball', 'Basketball', 'Volleyball', 'Rugby', 'Badminton', 'Padel', 'Sepak takraw', 'Silat', '+ more'];
  function drawChips(ctx, f, by) {
    // EVERY SPORT. ONE PLACE.: sport suggestions pop in under the bar; each letter typed rules chips out until only Football is left
    const typed = 'football';
    ctx.save(); ctx.font = font('OT Body Medium', 34); ctx.textBaseline = 'middle'; ctx.textAlign = 'center';
    const rows = []; let row = [], rw = 0;
    for (const sp of SPORTS) {
      const w = ctx.measureText(sp).width + 60;
      if (row.length && rw + 16 + w > 760) { rows.push({ row, rw }); row = []; rw = 0; }
      rw += (row.length ? 16 : 0) + w; row.push({ sp, w });
    }
    rows.push({ row, rw });
    const outA = 1 - C.easeInOutCubic(prog(f, T.press + 2, 8));     // they fade away (no move) as the results come up
    const glide = C.easeInOutCubic(prog(f, T.type + 9, 15));         // once only Football matches, it glides to the centre
    let k = 0;
    rows.forEach(({ row, rw }, ri) => {
      let x = 535 - rw / 2; const cy = by + 160 + ri * 92;
      for (const { sp, w } of row) {
        const u = prog(f, T.bar + 10 + k * 1.6, 14), sc = 0.6 + 0.4 * SET15(u);
        let miss = 0; const sl = sp.toLowerCase(); while (miss < typed.length && sl[miss] === typed[miss]) miss++;
        const isPick = miss === typed.length;
        const dimU = isPick ? 0 : C.easeOutCubic(prog(f, T.type + 2.6 * (miss + 1), 6));   // the letter that rules it out
        const pick = isPick ? C.easeInOutCubic(prog(f, T.type + 2.6 * typed.length - 2, 10)) : 0;   // turns green, grows 8 %, no spring jolt
        const gone = isPick ? 0 : C.easeInOutCubic(C.clamp(prog(f, T.type + 9, 15) * 1.8));  // ruled-out chips fade (no move) before the pick passes
        const a = C.clamp(u * 3) * (1 - 0.74 * dimU) * (1 - gone) * outA;
        if (a > 0.01) {
          const cx = isPick ? mix(x + w / 2, 535, glide) : x + w / 2;
          const z = sc * (1 + 0.08 * pick);
          ctx.save(); ctx.globalAlpha = a; ctx.translate(cx, cy); ctx.scale(z, z); ctx.translate(-(x + w / 2), -cy);
          shadow(ctx, 16, 6, 0.07); ctx.fillStyle = COL.white; rr(ctx, x, cy - 36, w, 72, 36); ctx.fill(); noShadow(ctx);
          if (pick > 0) { ctx.globalAlpha = a * C.clamp(pick); ctx.fillStyle = COL.green; rr(ctx, x, cy - 36, w, 72, 36); ctx.fill(); ctx.globalAlpha = a; }
          ctx.fillStyle = COL.ink; ctx.fillText(sp, x + w / 2, cy + 2);       // local coords: the transform carries it to cx
          ctx.restore();
        }
        x += w + 16; k++;
      }
    });
    ctx.restore();
  }
  function drawSearch(ctx, f) {
    if (f < T.header || f > T.morph + 30) return;
    const sy = scrollY(f);
    // the turn statement leaves upwards (ease-in, with motion blur); the selling-point slot takes over
    const hu = C.easeInCubic(prog(f, T.header, 20));
    if (hu < 1) {
      const vy = 1300 * (C.easeInCubic(prog(f + 0.5, T.header, 20)) - C.easeInCubic(prog(f - 0.5, T.header, 20)));
      smear(ctx, E.cache.stTurn, 540, yT(f) - 1300 * hu, creepT(f), 0, -vy * 0.5, 1);
    }
    // the search bar: rises with a spring that starts at speed
    const bu = prog(f, T.bar, 26), by = mix(2050, 560, SET15(bu)) + sy;
    if (f >= T.bar) {
      const bs = pressScale(f, T.press);
      ctx.save(); ctx.translate(540, by); ctx.scale(bs, bs); ctx.translate(-540, -by);
      shadow(ctx, 40, 16, 0.12); ctx.fillStyle = COL.white; rr(ctx, BAR.x, by - BAR.h / 2, BAR.w, BAR.h, 62); ctx.fill(); noShadow(ctx);
      // magnifier
      ctx.strokeStyle = COL.ink; ctx.lineWidth = 5; ctx.beginPath(); ctx.arc(180, by - 5, 18, 0, Math.PI * 2); ctx.stroke();
      ctx.beginPath(); ctx.moveTo(193, by + 8); ctx.lineTo(208, by + 23); ctx.stroke();
      const typed = 'Football', nT = Math.floor(C.clamp((f - T.type) / 2.6, 0, typed.length));
      ctx.textBaseline = 'middle'; ctx.textAlign = 'left';
      if (nT === 0) { ctx.fillStyle = '#9aa0a6'; ctx.font = font('OT Body', 38); ctx.fillText('Find a photographer', 235, by + 2); }
      else { ctx.fillStyle = COL.ink; ctx.font = font('OT Body Medium', 40); ctx.fillText(typed.slice(0, nT), 235, by + 2); }
      const tw = nT ? ctx.measureText(typed.slice(0, nT)).width : 0;
      if (f > T.bar + 14 && f < T.go + 4 && (nT < typed.length || Math.floor(f / 8) % 2 === 0)) { ctx.fillStyle = COL.greenText; ctx.fillRect(238 + tw, by - 26, 4, 54); }
      // green search button on the right
      const gb = C.SETTLE(prog(f, T.go, 12));
      if (gb > 0.001) {                     // (a 0 line width is ignored by canvas, so nothing is drawn before the button appears)
        ctx.fillStyle = COL.green; ctx.beginPath(); ctx.arc(BAR.x + BAR.w - 62, by, 44 * gb, 0, Math.PI * 2); ctx.fill();
        ctx.strokeStyle = COL.ink; ctx.lineWidth = 5 * gb; ctx.beginPath(); ctx.arc(BAR.x + BAR.w - 66, by - 4, 14 * gb, 0, Math.PI * 2); ctx.stroke();
        ctx.beginPath(); ctx.moveTo(BAR.x + BAR.w - 66 + 10 * gb, by - 4 + 10 * gb); ctx.lineTo(BAR.x + BAR.w - 66 + 20 * gb, by - 4 + 20 * gb); ctx.stroke();
      }
      ctx.restore();
    }
    if (f >= T.bar + 10 && f < T.results + 14) drawChips(ctx, f, by);
    // results
        for (let i = 0; i < 3; i++) {
      const t0 = T.results + i * 4;
      if (f < t0) continue;
      const ru = prog(f, t0, 26);
      const cardH = 656 * LIST_W / 741;
      let y = LIST_Y0 + i * (cardH + LIST_GAP) + sy + (1 - SET15(ru)) * 1250;
      let a = C.clamp(ru * 3);
      if (i === CASE) continue;                      // the case's card is drawn by the profile morph
      if (f >= T.morph) { y += (i < CASE ? -1 : 1) * 620 * C.easeInCubic(prog(f, T.morph, 18)); a *= 1 - prog(f, T.morph + 8, 10); }
      if (a > 0.01) drawCard(ctx, CARDS[i], LIST_X, y, LIST_W, 0, a);
    }
  }

  // the case's card in the list, which grows into the profile
  function drawSuki(ctx, f) {
    if (f < T.results + CASE * 4 || f > T.match) return;
    const cardH = 656 * LIST_W / 741, sy = scrollY(f);
    const ru = prog(f, T.results + CASE * 4, 26);
    const y = LIST_Y0 + CASE * (cardH + LIST_GAP) + sy + (1 - SET15(ru)) * 1250;
    const car = C.MORPH(prog(f, T.carousel, 13));   // the carousel turns to the football shot
    const m = C.MORPH(prog(f, T.morph, 22));
    if (m <= 0) {
      const ps = pressScale(f, T.tapCard);
      ctx.save(); ctx.translate(540, y + cardH / 2); ctx.scale(ps, ps); ctx.translate(-540, -(y + cardH / 2));
      drawCard(ctx, CARDS[CASE], LIST_X, y, LIST_W, car, C.clamp(ru * 3)); ctx.restore();
      return;
    }
    drawProfile(ctx, f, m, y);
  }
  function drawProfile(ctx, f, m, y0) {
    const k0 = LIST_W / 741;
    // container morph: card rect -> profile rect
    const X = mix(LIST_X, 110, m), Y = mix(y0, 430, m), Wd = mix(LIST_W, 820, m), Ht = mix(656 * k0, 1100, m);   // under the selling-point slot, inside the safe zone
    const exitU = C.easeInCubic(prog(f, T.sheet, 20));  // when the sheet rises the profile recedes
    const dim = 0.55 * C.easeOutCubic(prog(f, T.sheet, 18));   // dark enough for white lines in the slot
    const sc = 1 - 0.06 * C.easeOutCubic(prog(f, T.sheet, 22));
    ctx.save(); ctx.translate(540, 960); ctx.scale(sc, sc); ctx.translate(-540, -960);
    shadow(ctx, 50, 22, 0.12); ctx.fillStyle = COL.card; rr(ctx, X, Y, Wd, Ht, mix(30 * k0, 40, m)); ctx.fill(); noShadow(ctx);
    const px = X + mix(20 * k0, 24, m), py = Y + mix(25 * k0, 24, m), pw = Wd - 2 * mix(20 * k0, 24, m), ph = mix(462 * k0, 400, m);
    ctx.save(); rr(ctx, px, py, pw, ph, mix(24 * k0, 30, m)); ctx.clip();
    const car = 1 + C.MORPH(prog(f, T.profSwipe, 14)); // profile carousel continues from the card's photo
    const keys = PRO.carousel;
    for (let i = 0; i < 3; i++) { const ox = (i - car) * pw; if (Math.abs(ox) < pw) photo(ctx, keys[i], px + ox, py, pw, ph, 1.0 + 0.07 * prog(f, T.profIn, 120)); }
    ctx.restore();
    for (let i = 0; i < 5; i++) {
      ctx.fillStyle = i === Math.round(car) ? '#fff' : 'rgba(255,255,255,0.55)';
      ctx.beginPath(); ctx.arc(px + pw / 2 + (i - 2) * 26, py + ph - 30, 6.5, 0, Math.PI * 2); ctx.fill();
    }
    // profile body, staggered 3 f after the morph lands
    const in_ = (d) => C.easeOutCubic(prog(f, T.profIn + d, 14));
    const lift = (d) => (1 - in_(d)) * 40;
    ctx.save(); ctx.globalAlpha = in_(0);
    const ay = py + ph;
    ctx.fillStyle = COL.card; ctx.beginPath(); ctx.arc(X + 104, ay, 74, 0, Math.PI * 2); ctx.fill();
    ctx.save(); ctx.beginPath(); ctx.arc(X + 104, ay + lift(0) * 0.3, 64, 0, Math.PI * 2); ctx.clip();
    ctx.drawImage(IMG[PRO.av], X + 40, ay - 64 + lift(0) * 0.3, 128, 128); ctx.restore();
    ctx.restore();
    ctx.textBaseline = 'alphabetic'; ctx.textAlign = 'left';
    ctx.globalAlpha = in_(3); ctx.fillStyle = COL.ink; ctx.font = font('OT Display', 58); ctx.fillText(PRO.name, X + 196, ay + 58 + lift(3));
    ctx.globalAlpha = in_(5); ctx.fillStyle = COL.grey; ctx.font = font('OT Body', 30); ctx.fillText('Sports photographer · Singapore', X + 198, ay + 98 + lift(5));
    let cx = X + 36; const chipsY = ay + 132 + lift(8);
    ctx.globalAlpha = in_(8);
    [['Football', true], ['Basketball', false], ['Rugby', false]].forEach(([t, on]) => {
      ctx.font = font('OT Body Medium', 32); const tw = ctx.measureText(t).width + 56;
      ctx.fillStyle = on ? COL.green : 'transparent'; ctx.strokeStyle = on ? COL.green : COL.line; ctx.lineWidth = 3;
      rr(ctx, cx, chipsY, tw, 64, 32); if (on) ctx.fill(); ctx.stroke();
      ctx.fillStyle = COL.ink; ctx.textBaseline = 'middle'; ctx.fillText(t, cx + 28, chipsY + 34); ctx.textBaseline = 'alphabetic';
      cx += tw + 16;
    });
    ctx.globalAlpha = in_(11);
    const pY = ay + 314 + lift(11);
    ctx.fillStyle = COL.grey; ctx.font = font('OT Body', 30); ctx.fillText(PRO.pl, X + 36, pY - 66);
    ctx.fillStyle = COL.ink; ctx.font = font('OT Display', 80); ctx.fillText(PRO.price, X + 36, pY + 4);
    // portfolio strip: three of their shots
    ctx.globalAlpha = in_(13);
    const thY = ay + 336 + lift(13), thW = (Wd - 72 - 2 * 16) / 3, thH = 150;
    PRO.strip.forEach((key, i) => {
      ctx.save(); rr(ctx, X + 36 + i * (thW + 16), thY, thW, thH, 18); ctx.clip();
      photo(ctx, key, X + 36 + i * (thW + 16), thY, thW, thH, 1.0 + 0.06 * prog(f, T.profIn + 13, 110)); ctx.restore();
    });
    // See packages
    const bY = Y + Ht - 126, bp = pressScale(f, T.tapPkg);
    ctx.globalAlpha = in_(14);
    ctx.save(); ctx.translate(X + Wd / 2, bY + 52); ctx.scale(bp, bp); ctx.translate(-(X + Wd / 2), -(bY + 52));
    ctx.fillStyle = COL.green; rr(ctx, X + 36, bY, Wd - 72, 100, 50); ctx.fill();
    ctx.fillStyle = COL.ink; ctx.font = font('OT Body Medium', 42); ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
    ctx.fillText('See packages', X + Wd / 2, bY + 52); ctx.restore();
    ctx.globalAlpha = 1; ctx.textAlign = 'left'; ctx.textBaseline = 'alphabetic';
    if (dim > 0) { ctx.fillStyle = `rgba(15,15,17,${dim})`; ctx.fillRect(-100, -100, W + 200, H + 200); }
    ctx.restore();
    return exitU;
  }

  // ------------------------------------------------------------------ booking sheet (f446-616)
  const FREE = [5, 6, 9, 12, 13, 16, 19, 20, 23, 26, 27];   // example free days (Saturdays and Sundays plus a few evenings)
  function drawSheet(ctx, f) {
    if (f < T.sheet || f > T.match) return;
    const su = prog(f, T.sheet, 32);
    const top = mix(2600, 520, SET15(su));
    ctx.save();
    shadow(ctx, 60, -10, 0.18); ctx.fillStyle = COL.white; rr(ctx, 0, top, W, 1500, 54); ctx.fill(); noShadow(ctx);
    ctx.fillStyle = COL.line; rr(ctx, 480, top + 22, 120, 10, 5); ctx.fill();
    ctx.textBaseline = 'alphabetic'; ctx.textAlign = 'left';
    ctx.fillStyle = COL.ink; ctx.font = font('OT Display', 56); ctx.fillText('Book ' + PRO.name, 140, top + 100);
    ctx.fillStyle = COL.grey; ctx.font = font('OT Body', 32); ctx.fillText('Football · from ' + PRO.price, 140, top + 148);
    // calendar
    ctx.fillStyle = COL.ink; ctx.font = font('OT Body Medium', 38); ctx.fillText('December 2026', 140, top + 222);
    const days = ['M', 'T', 'W', 'T', 'F', 'S', 'S'], cw = 110, ch = 82, gx = 140, gy = top + 276;
    ctx.font = font('OT Body Medium', 28); ctx.fillStyle = COL.grey; ctx.textAlign = 'center';
    days.forEach((d, i) => ctx.fillText(d, gx + i * cw + cw / 2, gy));
    const sel = C.SETTLE(prog(f, T.tapDay, 12));
    for (let d = 1; d <= 31; d++) {
      const idx = d + 0, col = idx % 7, row = Math.floor(idx / 7);       // 1 Dec 2026 is a Tuesday (col 1)
      const cx = gx + col * cw + cw / 2, cy = gy + 56 + row * ch;
      if (d === 12 && sel > 0) { ctx.fillStyle = COL.green; ctx.beginPath(); ctx.arc(cx, cy - 11, 38 * sel, 0, Math.PI * 2); ctx.fill(); }
      ctx.fillStyle = COL.ink; ctx.font = font(d === 12 && sel > 0.5 ? 'OT Body Medium' : 'OT Body', 34); ctx.fillText(String(d), cx, cy);
      const fi = FREE.indexOf(d);
      if (fi >= 0) {
        const du = C.SETTLE(prog(f, T.sheet + 22 + fi * 2, 10)) * (d === 12 ? 1 - C.clamp(sel * 2) : 1);
        if (du > 0) { ctx.fillStyle = COL.greenText; ctx.beginPath(); ctx.arc(cx, cy + 20, 6 * du, 0, Math.PI * 2); ctx.fill(); }
      }
    }
    const lg = C.easeOutCubic(prog(f, T.sheet + 22, 12));          // legend: what the dots mean
    if (lg > 0) {
      ctx.globalAlpha = lg; ctx.font = font('OT Body Medium', 28); ctx.textAlign = 'right'; ctx.fillStyle = COL.grey;
      ctx.fillText('Free', 930, top + 220); const lw = ctx.measureText('Free').width;
      ctx.fillStyle = COL.greenText; ctx.beginPath(); ctx.arc(930 - lw - 18, top + 210, 7, 0, Math.PI * 2); ctx.fill(); ctx.globalAlpha = 1;
    }
    ctx.textAlign = 'left';
    // status row (accepted)
    const acc = C.easeOutCubic(prog(f, T.accepted, 12));
    if (acc > 0) {
      ctx.globalAlpha = acc; const ry = top + 694 + (1 - acc) * 20;
      ctx.fillStyle = '#eefbea'; rr(ctx, 140, ry, 790, 100, 28); ctx.fill();
      ctx.save(); ctx.beginPath(); ctx.arc(196, ry + 50, 30, 0, Math.PI * 2); ctx.clip(); ctx.drawImage(IMG[PRO.av], 166, ry + 20, 60, 60); ctx.restore();
      ctx.fillStyle = COL.ink; ctx.font = font('OT Body Medium', 34); ctx.fillText(PRO.name + ' accepted', 246, ry + 46);
      ctx.fillStyle = COL.grey; ctx.font = font('OT Body', 28); ctx.fillText(DATE + ' · Football', 246, ry + 82);
      ctx.strokeStyle = COL.greenText; ctx.lineWidth = 6; ctx.beginPath(); ctx.moveTo(860, ry + 52); ctx.lineTo(878, ry + 68); ctx.lineTo(908, ry + 34); ctx.stroke();
      ctx.globalAlpha = 1;
    }
    // the button and its states
    const by = top + 808;
    let label = 'Choose a date', bg = COL.bar, fg = COL.grey;
    if (f >= T.tapDay + 4) { label = 'Book · ' + DATE; bg = COL.green; fg = COL.ink; }
    if (f >= T.tapBook + 2) { label = 'Request sent'; bg = COL.bar; fg = COL.ink; }
    if (f >= T.accepted + 4) { label = 'Pay ' + PRO.price; bg = COL.green; fg = COL.ink; }
    if (f >= T.tapPay + 2) { label = 'Booked · ' + DATE; bg = COL.ink; fg = COL.green; }
    const bp = Math.min(pressScale(f, T.tapBook), pressScale(f, T.tapPay));
    ctx.save(); ctx.translate(535, by + 56); ctx.scale(bp, bp); ctx.translate(-535, -(by + 56));
    ctx.fillStyle = bg; rr(ctx, 140, by, 790, 112, 56); ctx.fill();
    if (f >= T.tapBook + 2 && f < T.accepted + 4) {                 // waiting for the photographer: a sheen sweeps the button
      const ph = ((f - T.tapBook - 2) / 24) % 1, sx = -60 + ph * 1190;
      ctx.save(); rr(ctx, 140, by, 790, 112, 56); ctx.clip();
      const g = ctx.createLinearGradient(sx - 160, 0, sx + 160, 0);
      g.addColorStop(0, 'rgba(255,255,255,0)'); g.addColorStop(0.5, 'rgba(255,255,255,0.75)'); g.addColorStop(1, 'rgba(255,255,255,0)');
      ctx.fillStyle = g; ctx.fillRect(140, by, 790, 112); ctx.restore();
    }
    ctx.fillStyle = fg; ctx.font = font('OT Body Medium', 42); ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
    ctx.fillText(label, 535, by + 58); ctx.restore();
    ctx.textAlign = 'left'; ctx.textBaseline = 'alphabetic';
    const sec = C.easeOutCubic(prog(f, T.accepted + 4, 12));      // 'Secure payment' under the Pay / Booked button
    if (sec > 0) {
      ctx.globalAlpha = sec; const ly = by + 150;
      ctx.strokeStyle = COL.grey; ctx.lineWidth = 3; ctx.fillStyle = COL.grey;
      rr(ctx, 418, ly - 8, 26, 22, 5); ctx.fill();
      ctx.beginPath(); ctx.arc(431, ly - 10, 8, Math.PI, 0); ctx.stroke();
      ctx.font = font('OT Body Medium', 28); ctx.textBaseline = 'middle'; ctx.fillText('Secure payment', 456, ly + 3);
      ctx.globalAlpha = 1; ctx.textBaseline = 'alphabetic';
    }
    ctx.restore();
  }

  // ------------------------------------------------------------------ match day (f598-775) and the end (f775-900)
  const GRID = [['celeb', 'rugby', 'huddle'],   // no two neighbours share a sport; the delivered photo sits in the middle
                ['volley', 'ajBrazil6', 'basket'], ['collage', 'padel', 'footballNight'], ['kid', 'red10', 'sepak']];
  const TW = 320, TH = 420, GAP = 20, GX = 40, GY = 90;
  function drawMatch(ctx, f) {
    if (f < T.match) return;
    ctx.fillStyle = COL.dark; ctx.fillRect(0, 0, W, H);
    glow(ctx, 540, 2050, 1100, 620, '75,255,44', 0.30 * prog(f, T.cardIn, 30));
    // 1) the match shot (pushed up behind the booking page), then pushed left by the delivered photo
    const push = C.easeInOutCubic(prog(f, T.cardIn, 26));      // one push: the match shot goes left, the delivered photo follows
    if (f < T.cardIn + 27) blurShot(ctx, f, -1300 * push, 0);
    // 2) the delivered photo lands, then shrinks into the grid
    if (f >= T.cardIn) {
      const xIn = 1300 * (1 - C.easeInOutCubic(prog(f, T.cardIn, 26)));
      const g = C.easeInOutCubic(prog(f, T.grid, 34));
      const cw = mix(780, TW, g), chh = mix(1040, TH, g), cx = mix(540, GX + TW + GAP + TW / 2, g) + xIn, cy = mix(965, GY + TH + GAP + TH / 2, g);
      // the other tiles fly in around it
      if (g > 0) drawGrid(ctx, f, g, true);
      ctx.save(); shadow(ctx, 60, 30, 0.45); ctx.fillStyle = '#000'; rr(ctx, cx - cw / 2, cy - chh / 2, cw, chh, mix(36, 22, g)); ctx.fill(); noShadow(ctx);
      rr(ctx, cx - cw / 2, cy - chh / 2, cw, chh, mix(36, 22, g)); ctx.clip();
      photo(ctx, PRO.delivered, cx - cw / 2, cy - chh / 2, cw, chh, 1.0 + 0.10 * prog(f, T.cardIn + 14, 110));   // keeps pushing in until the grid takes over
      ctx.restore();
      const ch_ = C.easeOutCubic(prog(f, T.chip, 12)) * (1 - prog(f, T.grid, 8));
      if (ch_ > 0) {
        ctx.save(); ctx.globalAlpha = ch_;
        ctx.fillStyle = 'rgba(255,255,255,0.95)'; rr(ctx, cx + cw / 2 - 74 - 360, cy - chh / 2 + 34, 360, 76, 38); ctx.fill();   // top right: the ball is top left
        ctx.fillStyle = COL.ink; ctx.font = font('OT Body Medium', 32); ctx.textBaseline = 'middle'; ctx.fillText('Your photos are in', cx + cw / 2 - 74 - 330, cy - chh / 2 + 73);
        ctx.fillStyle = 'rgba(15,15,17,0.78)'; rr(ctx, cx - cw / 2 + 34, cy + chh / 2 - 110, 340, 72, 36); ctx.fill();
        ctx.fillStyle = '#fff'; ctx.font = font('OT Body', 28); ctx.fillText('Photos by ' + PRO.name, cx - cw / 2 + 64, cy + chh / 2 - 73);
        ctx.restore();
      }
    }
  }
  function blurShot(ctx, f, x, y) {               // match day: the case's shot as a wide frame on the dark page, slow push-in
    ctx.save(); ctx.translate(x, y);
    ctx.fillStyle = COL.dark; ctx.fillRect(0, 0, W, H);
    glow(ctx, 540, 2050, 1100, 620, '75,255,44', 0.22);
    ctx.save(); rr(ctx, 0, 600, W, 720, 0); ctx.clip();
    photo(ctx, PRO.match, 0, 600, W, 720, 1.02 + 0.07 * prog(f, T.whip, 80), 0, 0);
    ctx.restore();
    ctx.fillStyle = 'rgba(255,255,255,0.94)'; rr(ctx, 70, 470, 410, 74, 37); ctx.fill();
    ctx.fillStyle = COL.ink; ctx.font = font('OT Body Medium', 32); ctx.textBaseline = 'middle'; ctx.fillText(DATE + ' · Match day', 100, 508);
    ctx.restore();
  }
  function drawGrid(ctx, f, g, skipCeleb) {
    const drift = -18 * prog(f, T.grid + 4, 80);
    for (let r = 0; r < 4; r++) for (let c = 0; c < 3; c++) {
      const key = GRID[r][c]; if (skipCeleb && key === PRO.delivered) continue;
      const d = Math.hypot(r - 1, c - 1), u = SET15(prog(f, T.grid + 2 + d * 4, 26));
      const tx = GX + c * (TW + GAP), ty = GY + r * (TH + GAP) + drift;
      const fx = (c - 1) * 700, fy = (r - 1.5) * 900;
      const x = tx + fx * (1 - u), y = ty + fy * (1 - u);
      const col = collapse(f, r, c);
      if (col.a <= 0) continue;
      ctx.save(); ctx.globalAlpha = Math.min(1, u * 2) * col.a;
      const s = col.s, w = TW * s, h = TH * s, cx = mix(x + TW / 2, 540, col.p), cy = mix(y + TH / 2, 905, col.p);
      rr(ctx, cx - w / 2, cy - h / 2, w, h, 22 * s); ctx.clip();
      photo(ctx, key, cx - w / 2, cy - h / 2, w, h, 1.0);
      ctx.restore();
    }
  }
  function collapse(f, r, c) {                     // the grid folds into the wordmark
    const d = Math.hypot(r - 1.5, c - 1), p = C.easeInCubic(prog(f, T.collapse + (2.2 - d) * 3, 22));
    return { p, s: 1 - 0.85 * p, a: 1 - C.clamp((p - 0.6) / 0.4) };
  }
  function drawEnd(ctx, f) {
    if (f < T.collapse) return;
    // the celebration tile collapses too (drawn by drawMatch until here): redraw the whole grid incl. it
    ctx.fillStyle = COL.dark; ctx.fillRect(0, 0, W, H);
    glow(ctx, 540, 2050 - 60 * prog(f, T.lock, 86), 1100, 640, '75,255,44', 0.30 + 0.06 * Math.exp(-Math.max(0, f - T.lock) / 10) + 0.03 * prog(f, T.lock + 10, 70));
    if (f < T.lock) drawGrid(ctx, f, 1, false);
    const wu = prog(f, T.mark, 18), lock = f >= T.lock;
    const sc = lock ? 1 + 0.02 * Math.exp(-(f - T.lock) / 6) * Math.cos((f - T.lock) / 2.2) + 0.05 * prog(f, T.lock + 4, Math.max(86, E.duration * FPS - T.lock - 4)) : mix(1.25, 1.0, C.easeOutCubic(wu));
    const blur = lock ? 0 : 20 * (1 - C.easeOutCubic(wu));
    const a = C.easeOutCubic(prog(f, T.mark, 10));
    if (a > 0) {
      ctx.save(); if (blur > 0.3) ctx.filter = `blur(${blur * E.scale}px)`;
      smear(ctx, E.cache.wordmark, 540, 860, sc, 0, 0, a); ctx.restore(); ctx.filter = 'none';
    }
    const cta = C.SETTLE_SOFT(prog(f, T.cta, 20));
    if (f >= T.cta) {
      ctx.save(); ctx.globalAlpha = C.clamp(cta * 2); const y = 1080 + (1 - cta) * 60;
      ctx.fillStyle = COL.green; rr(ctx, 540 - 270, y - 56, 540, 112, 56); ctx.fill();
      ctx.fillStyle = COL.ink; ctx.font = font('OT Body Medium', 42); ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
      ctx.fillText('Find a Photographer', 540, y + 3);
      const sh = prog(f, T.url + 14, 22);                       // one sheen across the pill, then it rests
      if (sh > 0 && sh < 1) {
        ctx.save(); rr(ctx, 540 - 270, y - 56, 540, 112, 56); ctx.clip();
        const gx0 = 540 - 270 - 160 + 700 * C.easeInOutCubic(sh);
        const gr = ctx.createLinearGradient(gx0 - 80, 0, gx0 + 80, 0);
        gr.addColorStop(0, 'rgba(255,255,255,0)'); gr.addColorStop(0.5, 'rgba(255,255,255,0.55)'); gr.addColorStop(1, 'rgba(255,255,255,0)');
        ctx.fillStyle = gr; ctx.fillRect(gx0 - 80, y - 56, 160, 112); ctx.restore();
      }
      ctx.restore();
    }
    const url = C.easeOutCubic(prog(f, T.url, 16));
    if (url > 0) {
      ctx.save(); ctx.globalAlpha = url * 0.8; ctx.fillStyle = '#fff'; ctx.font = font('OT Body Medium', 38);
      ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.fillText('outtakes.sg', 540, 1210 + (1 - url) * 20); ctx.restore();
    }
  }

  // ------------------------------------------------------------------ the selling-point slot
  function bandSprite(parts, scheme) {
    // one line of OT Wordmark; the keyword is ink on a green highlight on light grounds, green text on dark ones
    const [m] = canvasOf(4, 4); const mx = m.getContext('2d');
    let px = 96; mx.font = font('OT Wordmark', px);
    const width = () => parts.reduce((w, [t]) => w + mx.measureText(t).width, 0);
    while (px > 40 && width() > 780) { px -= 2; mx.font = font('OT Wordmark', px); }
    const pad = 22, w = width() + pad * 2 + 24, h = px * 1.15 + pad * 2;
    const [c, x] = canvasOf(w, h); x.font = font('OT Wordmark', px); x.textBaseline = 'alphabetic';
    let xx = pad; const base = pad + px * 0.86;
    for (const [t, key] of parts) {
      const tw = x.measureText(t.trimEnd()).width, adv = x.measureText(t).width;
      if (key && scheme === 'light') {
        x.fillStyle = COL.green; rr(x, xx - 8, base - px * 0.78, tw + 22, px * 0.92, 10); x.fill();
      }
      x.fillStyle = scheme === 'light' ? COL.ink : (key ? COL.green : '#ffffff');
      x.fillText(t, xx, base); xx += adv;
    }
    return { c, w, h };
  }
  function drawBand(ctx, f) {
    if (f < BAND[0][0] || f > BAND_OUT + 14) return;
    ctx.save(); ctx.setTransform(E.scale, 0, 0, E.scale, 0, 0);
    // sticky header: the list and the profile slide under the slot like an app header
    const back = prog(f, T.bar, 10) * (1 - prog(f, T.sheet, 10));
    if (back > 0) {
      const gr = ctx.createLinearGradient(0, 400, 0, 470);
      gr.addColorStop(0, `rgba(229,233,236,${back})`); gr.addColorStop(1, 'rgba(229,233,236,0)');
      ctx.fillStyle = `rgba(229,233,236,${back})`; ctx.fillRect(0, 0, W, 400); ctx.fillStyle = gr; ctx.fillRect(0, 400, W, 70);
    }
    // a dark scrim over the photo grid so the last points read
    const scrim = prog(f, T.grid + 6, 14) * (1 - prog(f, T.collapse - 4, 10));
    if (scrim > 0) {
      const gr = ctx.createLinearGradient(0, 0, 0, 560);
      gr.addColorStop(0, `rgba(15,15,17,${0.92 * scrim})`); gr.addColorStop(0.75, `rgba(15,15,17,${0.75 * scrim})`); gr.addColorStop(1, 'rgba(15,15,17,0)');
      ctx.fillStyle = gr; ctx.fillRect(0, 0, W, 560);
    }
    ctx.beginPath(); ctx.rect(0, 262, W, 150); ctx.clip();            // the slot: lines roll through it like a reel
    const roll = 12, dist = 124;
    const draw = (k, dy, vy, a, sc) => { const spr = E.cache.band[k]; smear(ctx, spr, 525, BAND_Y + dy, sc, 0, vy, a); };
    const breathe = (k) => 1 + 0.025 * prog(f, BAND[k][0], 120);            // each line keeps growing a little while it holds
    for (let k = 0; k < BAND.length; k++) {
      const t0 = BAND[k][0], next = BAND[k][3] !== undefined ? BAND[k][3] : (k + 1 < BAND.length ? BAND[k + 1][0] : BAND_OUT);
      if (f < t0 || f > next + roll) continue;
      // one reel motion: the outgoing and the incoming line ride the same curve, always exactly one slot apart,
      // so they never overlap; the speed peaks at the seam (mid-move)
      const pos = (g) => (g < next ? dist * (1 - C.easeInOutCubic(prog(g, t0, roll))) : -dist * C.easeInOutCubic(prog(g, next, roll)));
      const dy = pos(f), vy = pos(f + 0.5) - pos(f - 0.5);
      const s = C.clamp((Math.abs(dy) / dist - 0.35) / 0.65), a = 1 - s * s * (3 - 2 * s);   // soft edge at the slot's rim
      draw(k, dy, vy * 0.5, a, breathe(k));
    }
    let i = -1; for (let k = 0; k < BAND.length; k++) if (f >= BAND[k][0]) i = k;
    if (i === BAND.length - 1 && f >= T.grid) {                        // the real feature's name under GET FEATURED.
      ctx.restore(); ctx.save(); ctx.setTransform(E.scale, 0, 0, E.scale, 0, 0);
      const la = C.easeOutCubic(prog(f, BAND[i][0] + 6, 12)) * (1 - prog(f, BAND_OUT, 10));
      if (la > 0) { ctx.globalAlpha = la * 0.85; ctx.fillStyle = '#ffffff'; ctx.font = font('OT Label', 28); ctx.textAlign = 'center';
        ctx.textBaseline = 'middle'; ctx.fillText('PHOTOS OF THE WEEK', 525, 432); }
    }
    ctx.restore();
  }

  // ------------------------------------------------------------------ frame
  function ground(ctx, f) {
    ctx.fillStyle = COL.ground; ctx.fillRect(0, 0, W, H);
    glow(ctx, 540, 2000, 1000, 560, '255,255,255', 0.6);
    const tb = 0.10 * C.easeOutCubic(prog(f, P.turn, 30)) * (1 - prog(f, T.bar, 50));       // the turn: the green blooms
    if (tb > 0) glow(ctx, 540, 1050, 620, 700, '75,255,44', tb);
    if (f > T.bar) glow(ctx, 540, 1150 - 120 * prog(f, T.bar, 160), 620, 700, '75,255,44', 0.10 * prog(f, T.bar, 50) * (1 - prog(f, T.sheet, 30)));
  }

  Director.scene({
    async setup(env) {
      E = env;
      const load = (src) => new Promise((res, rej) => { const im = new Image(); im.onload = () => res(im); im.onerror = () => rej(new Error('image failed: ' + src)); im.src = src; });
      await Promise.all(Object.entries(FILES).map(async ([k, v]) => { IMG[k] = await load(v); }));
      const stPx = statementPx(['STILL NO', 'PHOTOGRAPHER.', 'FIND EXACTLY', 'WHAT YOU NEED.'], 860, 220);
      E.cache.stProblem = textSprite([[['STILL NO', '#ffffff']], [['PHOTOGRAPHER.', '#ffffff']]], stPx, 'OT Wordmark', '#ffffff', 30, 0.9);
      E.cache.stTurn = textSprite([[['FIND ', COL.ink], ['EXACTLY', COL.greenText]], [['WHAT YOU NEED.', COL.ink]]], stPx, 'OT Wordmark', COL.ink, 30, 0.9);
      E.cache.band = BAND.map(([fr, parts, sch]) => bandSprite(parts, sch));
      E.cache.wordmark = textSprite([[['OUTTAKES', '#ffffff']]], 250, 'OT Wordmark', '#fff', 30);
      const [g, gx] = canvasOf(256 / E.scale, 256 / E.scale);
      const gd = gx.getImageData(0, 0, g.width, g.height);
      for (let i = 0; i < gd.data.length; i += 4) { const v = 128 + (C.hash(i * 0.37) - 0.5) * 120; gd.data[i] = gd.data[i + 1] = gd.data[i + 2] = v; gd.data[i + 3] = 255; }
      gx.putImageData(gd, 0, 0); E.cache.grain = g;
    },
    draw(ctx, t, env) {
      const f = Math.round(F(t) * 1000) / 1000;
      ctx.setTransform(env.scale, 0, 0, env.scale, 0, 0);
      if (f < T.match) {
        // the push into match day: the whole booking page goes up and the match shot comes up right behind it
        const pu = C.easeInOutCubic(prog(f, T.whip, T.match - T.whip));
        const cam = 1 + 0.035 * prog(f, T.header, 230) + 0.03 * prog(f, T.morph, 119) + 0.035 * prog(f, T.sheet, 205);   // slow creep through every reading hold, never a dead hold
        ctx.save(); ctx.translate(0, -H * pu); ctx.translate(540, 960); ctx.scale(cam, cam); ctx.translate(-540, -960);
        ground(ctx, f);
        if (f < T.header) drawProblem(ctx, f);
        drawSearch(ctx, f);
        drawSuki(ctx, f);
        drawSheet(ctx, f);
        touch(ctx, f, [T.tapCard - 18, T.tapCard - 3, 1000, 1700, 660, 1040], T.tapCard);
        touch(ctx, f, [T.tapPkg - 18, T.tapPkg - 3, 960, 1800, 560, 1454], T.tapPkg);
        touch(ctx, f, [T.tapDay - 16, T.tapDay - 2, 980, 1700, 745, 916], T.tapDay);
        touch(ctx, f, [T.tapBook - 14, T.tapBook - 2, 800, 1100, 540, 1384], T.tapBook);
        touch(ctx, f, [T.tapPay - 12, T.tapPay - 2, 880, 1700, 600, 1384], T.tapPay);
        ctx.restore();
        if (pu > 0) blurShot(ctx, f, 0, H * (1 - pu));
      }
      drawMatch(ctx, f);
      drawEnd(ctx, f);
      drawBand(ctx, f);
      grain(ctx, Math.floor(f), f < T.match ? 0.05 : 0.07);
    },
  });
})();
