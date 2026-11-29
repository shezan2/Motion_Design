/* Outtakes public launch film (clients) — direction A, "Whatever you play". Ozen Flow, built with Director.
 * 1080x1920, 30 fps, 30 s. Every frame is a pure function of t (no clock, no Math.random).
 * Real photographers (credits in ../edit/assets.json): Sukishotz, Shutterfiq, char, AJ shotzs.
 *
 *   f0-140    the reel: FOOTBALL FLOORBALL BASKETBALL VOLLEYBALL RUGBY, padel / sepak takraw / silat flick by,
 *             the reel stops on "WHATEVER YOU PLAY,"
 *   f175-340  the line becomes a header, the search bar rises, "Football" is typed, three real photographer cards
 *             rise, the list scrolls, Sukishotz's carousel turns to the football shot, tap
 *   f342-446  the card grows into Sukishotz's profile; tap "See packages"
 *   f446-598  booking sheet: tap Sat 12 Dec, Book, request sent ("PAY ONCE THEY ACCEPT."), accepted, pay, booked
 *   f598-775  match day: whip into the motion-blur shot, then the celebration lands as the delivered photo;
 *             it shrinks into a grid of everyone's sports
 *   f775-900  the grid collapses into OUTTAKES (lock + beat drop at f808), Find a Photographer, outtakes.sg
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
    ajHeader: 'assets/ajshotzs-football-header.jpg', rugby: 'assets/teaser-more-3.jpg', padel: 'assets/teaser-more-14.jpg',
    sepak: 'assets/teaser-more-15.jpg', silat: 'assets/teaser-more-2.jpg',
    avSuki: 'assets/sukishotz-avatar.png', avShut: 'assets/shutterfiq-avatar.png', avChar: 'assets/char-avatar.png',
    avAJ: 'assets/ajshotzs-avatar.png',
  };
  // focus points (source px) and grading per photo
  const FOCUS = { footballNight: [1150, 760], red10: [1130, 800], huddle: [870, 1140], collage: [900, 1200],
                  kid: [480, 650], volley: [360, 150], basket: [330, 230], blur: [430, 600], celeb: [450, 620],
                  ajHeader: [520, 330], rugby: [1000, 650], padel: [900, 1000], sepak: [600, 700], silat: [560, 290] };
  const IMG = {};
  let E = null;                                   // env
  // the timeline (frames @30). Holds follow the reading rule: 0.3 s per word + 0.6 s.
  const T = { header: 186, bar: 196, type: 222, go: 244, press: 252, results: 256, scroll: 300, carousel: 332, tapCard: 348,
              morph: 352, profIn: 366, profSwipe: 404, tapPkg: 446, sheet: 456, tapDay: 500, tapBook: 522, payLine: 530,
              accepted: 550, tapPay: 570, whip: 606, match: 634, cardIn: 660, chip: 684, grid: 736, collapse: 784, mark: 796,
              lock: 814, cta: 820, url: 830 };
  const F = (t) => t * FPS;
  const prog = (f, a, d) => C.clamp((f - a) / d);
  const font = (fam, px) => `${px}px "${fam}"`;
  const mix = (a, b, u) => a + (b - a) * u;
  const SET15_ = C.settle(0.015);                 // UI landings: 1.5 % overshoot (house range 1-3 %)
  const SET15 = (u) => { const v = SET15_(u), w = C.smoothstep((u - 0.7) / 0.3); return v + (1 - v) * w; };   // lands exactly, no end snap
  const SCR = C.bezier(0.3, 0.0, 0.1, 1.0);       // flick scroll: soft start, long brake
  const creep = (f) => 1 + 0.03 * prog(f, 141, 70);     // the statement keeps breathing while it holds
  const y8 = (f) => 900 - 0.3 * Math.max(0, f - 141);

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
  function photoWord(text, key, maxW, maxPx) {
    const [m] = canvasOf(4, 4); const mx = m.getContext('2d');
    let px = maxPx; mx.font = font('OT Wordmark', px);
    while (px > 40 && mx.measureText(text).width > maxW) { px -= 4; mx.font = font('OT Wordmark', px); }
    const spr = textSprite([[[text, '#fff']]], px, 'OT Wordmark', '#fff', 26);
    const x = spr.c.getContext('2d'); x.save(); x.globalCompositeOperation = 'source-in';
    photo(x, key, 0, 0, spr.w, spr.h, 1.0);
    x.restore();
    spr.px = px;
    return spr;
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

  // ------------------------------------------------------------------ the reel (f0-200)
  const REEL = [['FOOTBALL', 'footballNight'], ['FLOORBALL', 'huddle'], ['BASKETBALL', 'basket'], ['VOLLEYBALL', 'volley'],
                ['RUGBY', 'rugby'], ['PADEL', 'padel'], ['SEPAK TAKRAW', 'sepak'], ['SILAT', 'silat']];
  const SP = 540, REEL_X = 500, REEL_Y = 900;
  let reelR = null;
  function buildReel() {
    const pts = [[0, -0.40]];
    for (let i = 0; i < 5; i++) { const c = 11 + 22 * i; pts.push([c - 4, i - 0.03], [c + 4, i + 0.03]); }
    pts.push([117, 5], [123, 6], [129, 7], [141, 8], [240, 8]);
    reelR = C.pchip(pts);
  }
  function drawReel(ctx, f) {
    const R = reelR(f), v = (reelR(f + 0.5) - reelR(f - 0.5)) * SP;     // px per frame, upward
    const settle = f > 141 ? -16 * Math.exp(-(f - 141) / 5) * Math.sin((f - 141) / 2.4) : 0;
    for (let i = 0; i < E.cache.reel.length; i++) {
      const d = i - R; if (Math.abs(d) > 1.7) continue;
      const spr = E.cache.reel[i];
      const a = Math.abs(d) < 0.16 ? 1 : C.clamp(1 - (Math.abs(d) - 0.16) * 1.05) ** 2.2;
      const sc = (1 - 0.12 * Math.min(1, Math.abs(d))) * (i === 8 ? creep(f) : 1);
      let y = (i === 8 ? y8(f) : REEL_Y) + d * SP + (i === 8 ? settle : 0);
      if (i === 8 && f > T.header) continue;               // the statement is drawn by the header after f175
      smear(ctx, spr, REEL_X, y, sc, 0, -v * 0.5, a);
    }
  }

  // ------------------------------------------------------------------ cards
  const CARDS = [
    { name: 'AJ shotzs', sports: 'Football · Basketball · Rugby', pl: 'Football from', price: 'S$65', av: 'avAJ', cover: ['ajHeader'] },
    { name: 'Sukishotz', sports: 'Football · Basketball · Rugby', pl: 'From', price: 'S$90', av: 'avSuki', cover: ['basket', 'celeb'] },
    { name: 'Shutterfiq', sports: 'Football · Basketball · Events and …', pl: 'From', price: 'S$80', av: 'avShut', cover: ['footballNight'] },
  ];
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
  const BAR = { x: 90, w: 900, h: 124 };
  const LIST_X = 90, LIST_W = 900, LIST_Y0 = 690, LIST_GAP = 30;
  function scrollY(f) {
    const amt = LIST_Y0 + (656 * LIST_W / 741 + LIST_GAP) + 656 * LIST_W / 741 / 2 - 980;
    const drift = 0.7 * C.clamp(f - (T.results + 26), 0, T.morph + 22 - (T.results + 26));   // the list is already moving before the flick
    return -drift - amt * SCR(prog(f, T.scroll, 30));
  }
  function drawSearch(ctx, f) {
    if (f < T.header || f > T.morph + 30) return;
    const sy = scrollY(f);
    // header: the reel's last stop shrinks into a title
    const hu = C.easeInOutCubic(prog(f, T.header, 26));
    const spr = E.cache.reel[8];
    const hx = mix(REEL_X, 540, hu), hy = mix(y8(f), 330, hu) + sy, hs = mix(creep(f), 0.46, hu);
    if (f <= T.scroll + 32) smear(ctx, spr, hx, hy, hs, 0, 0, 1);
    // the search bar: rises with a spring that starts at speed
    const bu = prog(f, T.bar, 26), by = mix(2050, 560, SET15(bu)) + sy;
    if (f >= T.bar) {
      const bs = pressScale(f, T.press);
      ctx.save(); ctx.translate(540, by); ctx.scale(bs, bs); ctx.translate(-540, -by);
      shadow(ctx, 40, 16, 0.12); ctx.fillStyle = COL.white; rr(ctx, BAR.x, by - BAR.h / 2, BAR.w, BAR.h, 62); ctx.fill(); noShadow(ctx);
      // magnifier
      ctx.strokeStyle = COL.ink; ctx.lineWidth = 5; ctx.beginPath(); ctx.arc(160, by - 5, 18, 0, Math.PI * 2); ctx.stroke();
      ctx.beginPath(); ctx.moveTo(173, by + 8); ctx.lineTo(188, by + 23); ctx.stroke();
      const typed = 'Football', nT = Math.floor(C.clamp((f - T.type) / 2.6, 0, typed.length));
      ctx.textBaseline = 'middle'; ctx.textAlign = 'left';
      if (nT === 0) { ctx.fillStyle = '#9aa0a6'; ctx.font = font('OT Body', 38); ctx.fillText('Find a photographer', 215, by + 2); }
      else { ctx.fillStyle = COL.ink; ctx.font = font('OT Body Medium', 40); ctx.fillText(typed.slice(0, nT), 215, by + 2); }
      const tw = nT ? ctx.measureText(typed.slice(0, nT)).width : 0;
      if (f > T.bar + 14 && f < T.go + 4 && (nT < typed.length || Math.floor(f / 8) % 2 === 0)) { ctx.fillStyle = COL.greenText; ctx.fillRect(218 + tw, by - 26, 4, 54); }
      // green search button on the right
      const gb = C.SETTLE(prog(f, T.go, 12));
      ctx.fillStyle = COL.green; ctx.beginPath(); ctx.arc(BAR.x + BAR.w - 62, by, 44 * gb, 0, Math.PI * 2); ctx.fill();
      ctx.strokeStyle = COL.ink; ctx.lineWidth = 5 * gb; ctx.beginPath(); ctx.arc(BAR.x + BAR.w - 66, by - 4, 14 * gb, 0, Math.PI * 2); ctx.stroke();
      ctx.beginPath(); ctx.moveTo(BAR.x + BAR.w - 56, by + 6); ctx.lineTo(BAR.x + BAR.w - 46, by + 16); ctx.stroke();
      ctx.restore();
    }
    // results
        for (let i = 0; i < 3; i++) {
      const t0 = T.results + i * 4;
      if (f < t0) continue;
      const ru = prog(f, t0, 26);
      const cardH = 656 * LIST_W / 741;
      let y = LIST_Y0 + i * (cardH + LIST_GAP) + sy + (1 - SET15(ru)) * 1250;
      let a = C.clamp(ru * 3);
      if (i === 1) continue;                         // Sukishotz is drawn by the profile morph
      if (f >= T.morph) { y += (i === 0 ? -1 : 1) * 620 * C.easeInCubic(prog(f, T.morph, 18)); a *= 1 - prog(f, T.morph + 8, 10); }
      if (a > 0.01) drawCard(ctx, CARDS[i], LIST_X, y, LIST_W, 0, a);
    }
  }

  // Sukishotz: the card in the list that grows into the profile
  function drawSuki(ctx, f) {
    if (f < T.results + 4 || f > T.match) return;
    const cardH = 656 * LIST_W / 741, sy = scrollY(f);
    const ru = prog(f, T.results + 4, 26);
    const y = LIST_Y0 + (cardH + LIST_GAP) + sy + (1 - SET15(ru)) * 1250;
    const car = C.MORPH(prog(f, T.carousel, 13));   // the carousel turns to the football shot
    const m = C.MORPH(prog(f, T.morph, 22));
    if (m <= 0) {
      const ps = pressScale(f, T.tapCard);
      ctx.save(); ctx.translate(540, y + cardH / 2); ctx.scale(ps, ps); ctx.translate(-540, -(y + cardH / 2));
      drawCard(ctx, CARDS[1], LIST_X, y, LIST_W, car, C.clamp(ru * 3)); ctx.restore();
      return;
    }
    drawProfile(ctx, f, m, y);
  }
  function drawProfile(ctx, f, m, y0) {
    const k0 = LIST_W / 741;
    // container morph: card rect -> profile rect
    const X = mix(LIST_X, 40, m), Y = mix(y0, 236, m), Wd = mix(LIST_W, 1000, m), Ht = mix(656 * k0, 1460, m);
    const exitU = C.easeInCubic(prog(f, T.sheet, 20));  // when the sheet rises the profile recedes
    const dim = 0.35 * C.easeOutCubic(prog(f, T.sheet, 18));
    const sc = 1 - 0.06 * C.easeOutCubic(prog(f, T.sheet, 22));
    ctx.save(); ctx.translate(540, 960); ctx.scale(sc, sc); ctx.translate(-540, -960);
    shadow(ctx, 50, 22, 0.12); ctx.fillStyle = COL.card; rr(ctx, X, Y, Wd, Ht, mix(30 * k0, 40, m)); ctx.fill(); noShadow(ctx);
    const px = X + mix(20 * k0, 24, m), py = Y + mix(25 * k0, 24, m), pw = Wd - 2 * mix(20 * k0, 24, m), ph = mix(462 * k0, 660, m);
    ctx.save(); rr(ctx, px, py, pw, ph, mix(24 * k0, 30, m)); ctx.clip();
    const car = 1 + C.MORPH(prog(f, T.profSwipe, 14)); // profile carousel: celebration -> motion blur
    const keys = ['basket', 'celeb', 'blur'];
    for (let i = 0; i < 3; i++) { const ox = (i - car) * pw; if (Math.abs(ox) < pw) photo(ctx, keys[i], px + ox, py, pw, ph, 1.0 + 0.03 * prog(f, T.profIn, 90)); }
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
    ctx.fillStyle = COL.card; ctx.beginPath(); ctx.arc(X + 120, ay, 82, 0, Math.PI * 2); ctx.fill();
    ctx.save(); ctx.beginPath(); ctx.arc(X + 120, ay + lift(0) * 0.3, 72, 0, Math.PI * 2); ctx.clip();
    ctx.drawImage(IMG.avSuki, X + 48, ay - 72 + lift(0) * 0.3, 144, 144); ctx.restore();
    ctx.restore();
    ctx.textBaseline = 'alphabetic'; ctx.textAlign = 'left';
    ctx.globalAlpha = in_(3); ctx.fillStyle = COL.ink; ctx.font = font('OT Display', 64); ctx.fillText('Sukishotz', X + 228, ay + 64 + lift(3));
    ctx.globalAlpha = in_(5); ctx.fillStyle = COL.grey; ctx.font = font('OT Body', 30); ctx.fillText('Sports photographer · Singapore', X + 230, ay + 108 + lift(5));
    let cx = X + 40; const chipsY = ay + 160 + lift(8);
    ctx.globalAlpha = in_(8);
    [['Football', true], ['Basketball', false], ['Rugby', false]].forEach(([t, on]) => {
      ctx.font = font('OT Body Medium', 32); const tw = ctx.measureText(t).width + 56;
      ctx.fillStyle = on ? COL.green : 'transparent'; ctx.strokeStyle = on ? COL.green : COL.line; ctx.lineWidth = 3;
      rr(ctx, cx, chipsY, tw, 68, 34); if (on) ctx.fill(); ctx.stroke();
      ctx.fillStyle = COL.ink; ctx.textBaseline = 'middle'; ctx.fillText(t, cx + 28, chipsY + 36); ctx.textBaseline = 'alphabetic';
      cx += tw + 16;
    });
    ctx.globalAlpha = in_(11);
    const pY = ay + 330 + lift(11);
    ctx.fillStyle = COL.grey; ctx.font = font('OT Body', 30); ctx.fillText('From', X + 40, pY - 70);
    ctx.fillStyle = COL.ink; ctx.font = font('OT Display', 92); ctx.fillText('S$90', X + 40, pY + 14);
    // portfolio strip: three of their shots
    ctx.globalAlpha = in_(13);
    const thY = ay + 372 + lift(13), thW = (Wd - 80 - 2 * 18) / 3, thH = 190;
    ['celeb', 'blur', 'basket'].forEach((key, i) => {
      ctx.save(); rr(ctx, X + 40 + i * (thW + 18), thY, thW, thH, 20); ctx.clip();
      photo(ctx, key, X + 40 + i * (thW + 18), thY, thW, thH, 1.0); ctx.restore();
    });
    // See packages
    const bY = Y + Ht - 150, bp = pressScale(f, T.tapPkg);
    ctx.globalAlpha = in_(14);
    ctx.save(); ctx.translate(540, bY + 55); ctx.scale(bp, bp); ctx.translate(-540, -(bY + 55));
    ctx.fillStyle = COL.green; rr(ctx, X + 40, bY, Wd - 80, 112, 56); ctx.fill();
    ctx.fillStyle = COL.ink; ctx.font = font('OT Body Medium', 42); ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
    ctx.fillText('See packages', 540, bY + 58); ctx.restore();
    ctx.globalAlpha = 1; ctx.textAlign = 'left'; ctx.textBaseline = 'alphabetic';
    if (dim > 0) { ctx.fillStyle = `rgba(15,15,17,${dim})`; ctx.fillRect(-100, -100, W + 200, H + 200); }
    ctx.restore();
    return exitU;
  }

  // ------------------------------------------------------------------ booking sheet (f446-616)
  function drawSheet(ctx, f) {
    if (f < T.sheet || f > T.match) return;
    const su = prog(f, T.sheet, 32);
    const top = mix(2600, 640, SET15(su));
    ctx.save();
    shadow(ctx, 60, -10, 0.18); ctx.fillStyle = COL.white; rr(ctx, 0, top, W, 1500, 54); ctx.fill(); noShadow(ctx);
    ctx.fillStyle = COL.line; rr(ctx, 480, top + 22, 120, 10, 5); ctx.fill();
    ctx.textBaseline = 'alphabetic'; ctx.textAlign = 'left';
    ctx.fillStyle = COL.ink; ctx.font = font('OT Display', 56); ctx.fillText('Book Sukishotz', 70, top + 120);
    ctx.fillStyle = COL.grey; ctx.font = font('OT Body', 32); ctx.fillText('Football · from S$90', 70, top + 172);
    // calendar
    ctx.fillStyle = COL.ink; ctx.font = font('OT Body Medium', 38); ctx.fillText('December 2026', 70, top + 268);
    const days = ['M', 'T', 'W', 'T', 'F', 'S', 'S'], cw = 134, ch = 98, gx = 70, gy = top + 330;
    ctx.font = font('OT Body Medium', 28); ctx.fillStyle = COL.grey; ctx.textAlign = 'center';
    days.forEach((d, i) => ctx.fillText(d, gx + i * cw + cw / 2, gy));
    const sel = C.SETTLE(prog(f, T.tapDay, 12));
    for (let d = 1; d <= 31; d++) {
      const idx = d + 0, col = idx % 7, row = Math.floor(idx / 7);       // 1 Dec 2026 is a Tuesday (col 1)
      const cx = gx + col * cw + cw / 2, cy = gy + 70 + row * ch;
      if (d === 12 && sel > 0) { ctx.fillStyle = COL.green; ctx.beginPath(); ctx.arc(cx, cy - 11, 42 * sel, 0, Math.PI * 2); ctx.fill(); }
      ctx.fillStyle = COL.ink; ctx.font = font(d === 12 && sel > 0.5 ? 'OT Body Medium' : 'OT Body', 34); ctx.fillText(String(d), cx, cy);
    }
    ctx.textAlign = 'left';
    // status row (accepted)
    const acc = C.easeOutCubic(prog(f, T.accepted, 12));
    if (acc > 0) {
      ctx.globalAlpha = acc; const ry = top + 890 + (1 - acc) * 20;
      ctx.fillStyle = '#eefbea'; rr(ctx, 70, ry, 940, 108, 30); ctx.fill();
      ctx.save(); ctx.beginPath(); ctx.arc(130, ry + 54, 32, 0, Math.PI * 2); ctx.clip(); ctx.drawImage(IMG.avSuki, 98, ry + 22, 64, 64); ctx.restore();
      ctx.fillStyle = COL.ink; ctx.font = font('OT Body Medium', 34); ctx.fillText('Sukishotz accepted', 186, ry + 50);
      ctx.fillStyle = COL.grey; ctx.font = font('OT Body', 28); ctx.fillText('Sat 12 Dec · Football', 186, ry + 88);
      ctx.strokeStyle = COL.greenText; ctx.lineWidth = 6; ctx.beginPath(); ctx.moveTo(930, ry + 56); ctx.lineTo(950, ry + 74); ctx.lineTo(984, ry + 36); ctx.stroke();
      ctx.globalAlpha = 1;
    }
    // the button and its states
    const by = top + 1060;
    let label = 'Choose a date', bg = COL.bar, fg = COL.grey;
    if (f >= T.tapDay + 4) { label = 'Book · Sat 12 Dec'; bg = COL.green; fg = COL.ink; }
    if (f >= T.tapBook + 2) { label = 'Request sent'; bg = COL.bar; fg = COL.ink; }
    if (f >= T.accepted + 4) { label = 'Pay S$90'; bg = COL.green; fg = COL.ink; }
    if (f >= T.tapPay + 2) { label = 'Booked · Sat 12 Dec'; bg = COL.ink; fg = COL.green; }
    const bp = Math.min(pressScale(f, T.tapBook), pressScale(f, T.tapPay));
    ctx.save(); ctx.translate(540, by + 60); ctx.scale(bp, bp); ctx.translate(-540, -(by + 60));
    ctx.fillStyle = bg; rr(ctx, 70, by, 940, 120, 60); ctx.fill();
    ctx.fillStyle = fg; ctx.font = font('OT Body Medium', 42); ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
    ctx.fillText(label, 540, by + 62); ctx.restore();
    ctx.textAlign = 'left'; ctx.textBaseline = 'alphabetic';
    ctx.restore();
    // the site's own promise, on the dimmed profile
    const st = C.easeOutCubic(prog(f, T.payLine, 12)) * (1 - prog(f, T.whip - 8, 8));
    if (st > 0) smear(ctx, E.cache.payLine, 540, 470 - (1 - st) * 30, 1, 0, 0, st);
  }

  // ------------------------------------------------------------------ match day (f598-775) and the end (f775-900)
  const GRID = [['blur', 'rugby', 'huddle'],   // AJ shotzs' international shots stay inside AJ's card
                ['volley', 'celeb', 'basket'], ['collage', 'padel', 'footballNight'], ['kid', 'red10', 'sepak']];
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
      const cw = mix(960, TW, g), chh = mix(1280, TH, g), cx = mix(540, GX + TW + GAP + TW / 2, g) + xIn, cy = mix(905, GY + TH + GAP + TH / 2, g);
      // the other tiles fly in around it
      if (g > 0) drawGrid(ctx, f, g, true);
      ctx.save(); shadow(ctx, 60, 30, 0.45); ctx.fillStyle = '#000'; rr(ctx, cx - cw / 2, cy - chh / 2, cw, chh, mix(36, 22, g)); ctx.fill(); noShadow(ctx);
      rr(ctx, cx - cw / 2, cy - chh / 2, cw, chh, mix(36, 22, g)); ctx.clip();
      photo(ctx, 'celeb', cx - cw / 2, cy - chh / 2, cw, chh, 1.0 + 0.04 * prog(f, T.cardIn + 14, 60));
      ctx.restore();
      const ch_ = C.easeOutCubic(prog(f, T.chip, 12)) * (1 - prog(f, T.grid, 8));
      if (ch_ > 0) {
        ctx.save(); ctx.globalAlpha = ch_;
        ctx.fillStyle = 'rgba(255,255,255,0.95)'; rr(ctx, cx - cw / 2 + 34, cy - chh / 2 + 34, 360, 76, 38); ctx.fill();
        ctx.fillStyle = COL.ink; ctx.font = font('OT Body Medium', 32); ctx.textBaseline = 'middle'; ctx.fillText('Your photos are in', cx - cw / 2 + 64, cy - chh / 2 + 73);
        ctx.fillStyle = 'rgba(15,15,17,0.78)'; rr(ctx, cx - cw / 2 + 34, cy + chh / 2 - 110, 340, 72, 36); ctx.fill();
        ctx.fillStyle = '#fff'; ctx.font = font('OT Body', 28); ctx.fillText('Photos by Sukishotz', cx - cw / 2 + 64, cy + chh / 2 - 73);
        ctx.restore();
      }
    }
  }
  function blurShot(ctx, f, x, y) {               // Sukishotz's match shot, full screen, slow push-in from the whip on
    ctx.save(); ctx.translate(x, y);
    photo(ctx, 'blur', 0, 0, W, H, 1.03 + 0.06 * prog(f, T.whip, 80), 0, 0);
    ctx.fillStyle = 'rgba(255,255,255,0.94)'; rr(ctx, 70, 300, 410, 74, 37); ctx.fill();
    ctx.fillStyle = COL.ink; ctx.font = font('OT Body Medium', 32); ctx.textBaseline = 'middle'; ctx.fillText('Sat 12 Dec · Match day', 100, 338);
    ctx.restore();
  }
  function drawGrid(ctx, f, g, skipCeleb) {
    const drift = -18 * prog(f, T.grid + 4, 80);
    for (let r = 0; r < 4; r++) for (let c = 0; c < 3; c++) {
      const key = GRID[r][c]; if (skipCeleb && key === 'celeb') continue;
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
    glow(ctx, 540, 2050, 1100, 640, '75,255,44', 0.30 + 0.06 * Math.exp(-Math.max(0, f - T.lock) / 10));
    if (f < T.lock) drawGrid(ctx, f, 1, false);
    const wu = prog(f, T.mark, 18), lock = f >= T.lock;
    const sc = lock ? 1 + 0.02 * Math.exp(-(f - T.lock) / 6) * Math.cos((f - T.lock) / 2.2) + 0.035 * prog(f, T.lock + 4, 86) : mix(1.25, 1.0, C.easeOutCubic(wu));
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
      ctx.fillText('Find a Photographer', 540, y + 3); ctx.restore();
    }
    const url = C.easeOutCubic(prog(f, T.url, 16));
    if (url > 0) {
      ctx.save(); ctx.globalAlpha = url * 0.8; ctx.fillStyle = '#fff'; ctx.font = font('OT Body Medium', 38);
      ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.fillText('outtakes.sg', 540, 1210 + (1 - url) * 20); ctx.restore();
    }
  }

  // ------------------------------------------------------------------ frame
  function ground(ctx, f) {
    ctx.fillStyle = COL.ground; ctx.fillRect(0, 0, W, H);
    glow(ctx, 540, 2000, 1000, 560, '255,255,255', 0.6);
    if (f > T.bar) glow(ctx, 540, 1150, 620, 700, '75,255,44', 0.10 * prog(f, T.results, 40) * (1 - prog(f, T.sheet, 30)));
  }

  Director.scene({
    async setup(env) {
      E = env;
      const load = (src) => new Promise((res, rej) => { const im = new Image(); im.onload = () => res(im); im.onerror = () => rej(new Error('image failed: ' + src)); im.src = src; });
      await Promise.all(Object.entries(FILES).map(async ([k, v]) => { IMG[k] = await load(v); }));
      buildReel();
      E.cache.reel = REEL.map(([t, k], i) => photoWord(t, k, 880, i < 5 ? 370 : 320));
      E.cache.reel.push(textSprite([[['WHATEVER', COL.ink]], [['YOU ', COL.ink], ['PLAY,', COL.greenText]]], 236, 'OT Wordmark', COL.ink, 30, 0.9));
      E.cache.payLine = textSprite([[['PAY ONCE ', '#ffffff'], ['THEY ACCEPT.', COL.green]]], 96, 'OT Wordmark', '#fff', 20);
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
        const cam = 1 + 0.012 * prog(f, T.morph, 120) + 0.015 * prog(f, T.sheet, 150);   // slow creep, never a dead hold
        ctx.save(); ctx.translate(0, -H * pu); ctx.translate(540, 960); ctx.scale(cam, cam); ctx.translate(-540, -960);
        ground(ctx, f);
        if (f < T.header + 30) drawReel(ctx, f);
        drawSearch(ctx, f);
        drawSuki(ctx, f);
        drawSheet(ctx, f);
        touch(ctx, f, [T.tapCard - 18, T.tapCard - 3, 1000, 1700, 660, 1040], T.tapCard);
        touch(ctx, f, [T.tapPkg - 18, T.tapPkg - 3, 980, 1800, 560, 1600], T.tapPkg);
        touch(ctx, f, [T.tapDay - 16, T.tapDay - 2, 1000, 1800, 807, 1130], T.tapDay);
        touch(ctx, f, [T.tapBook - 14, T.tapBook - 2, 820, 1300, 560, 1760], T.tapBook);
        touch(ctx, f, [T.tapPay - 12, T.tapPay - 2, 900, 1840, 600, 1760], T.tapPay);
        ctx.restore();
        if (pu > 0) blurShot(ctx, f, 0, H * (1 - pu));
      }
      drawMatch(ctx, f);
      drawEnd(ctx, f);
      grain(ctx, Math.floor(f), f < T.match ? 0.05 : 0.07);
    },
  });
})();
