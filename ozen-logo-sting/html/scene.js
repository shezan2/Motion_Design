/* Ozen Digital logo sting: "The Ease".
 *
 * A motion path with evenly spaced (linear) motion is shaped by a cursor: two bezier handles turn it into an S and the
 * keyframe glides with the ease the viewer just watched being made. Then the S winds up into the Ö stroke, the keyframe
 * blooms into the star, the two handles land as the umlaut dashes, ZEN cascades in and the ozendigital.co hero
 * gradient floods the ground. "Motion design videos".
 *
 * Rules kept here:
 * - every frame is a pure function of t (no clock, no Math.random; seeded noise only);
 * - all times come from beats.json (built from edit/cues.json by beats.py), never typed into this file;
 * - the logo at rest is the real ozendigital.co PNG, split into six exact layers (brand/logo/parts), drawn white as the
 *   site does (CSS brightness-0 invert). Vector shapes are UI (path, handles, keyframe) or masks that reveal real pixels.
 */
(function () {
  'use strict';
  const C = Curves, FPS = 30;
  const clamp = C.clamp, lerp = C.lerp, bz = C.bezier;

  // Ozen per-role eases (reference/ozen/craft.md section 3) plus the library MORPH / INOUT curves.
  const EASE = {
    glide: bz(0.40, 0.67, 0.76, 1.00),
    softInOut: bz(0.35, 0.06, 0.65, 0.94),
    softLand: bz(0.28, 1.00, 0.72, 0.93),
    snapSettle: bz(0.14, 1.00, 0.24, 0.95),
    gentleIn: bz(0.58, 0.00, 0.96, 0.95),
    accelExit: bz(0.40, 0.00, 0.67, 0.16),
    designed: bz(0.62, 0.00, 0.38, 1.00),   // the ease the cursor builds on screen; the keyframe then moves with it
    morph: C.MORPH,
    inout: C.INOUT,
  };
  const minJerk = (u) => { u = clamp(u); return u * u * u * (10 - 15 * u + 6 * u * u); };   // human hand moves
  const wrap = (a) => { while (a > Math.PI) a -= 2 * Math.PI; while (a <= -Math.PI) a += 2 * Math.PI; return a; };

  // Per-format layout, in world units = output pixels at camera zoom 1 (origin = frame centre).
  // k = logo scale at rest (1024 px source). ui = editor path in SCREEN px around the star centre.
  const LAYOUTS = {
    '9x16': { k: 0.703, logoC: [0, -86], lineY: 92, lineX: 34, ui: { A: [-275, 385], B: [275, -385], h: 462 },
              cursorH: 62, curFrom: [520, 760], curTo: [660, 980] },
    '16x9': { k: 0.80, logoC: [0, -64], lineY: 112, lineX: 40, ui: { A: [-230, 300], B: [230, -300], h: 360 },
              cursorH: 56, curFrom: [860, 520], curTo: [1040, 660] },
    '1x1':  { k: 0.66, logoC: [0, -60], lineY: 100, lineX: 31, ui: { A: [-220, 290], B: [220, -290], h: 348 },
              cursorH: 54, curFrom: [520, 520], curTo: [660, 660] },
  };

  const COL = {
    groundIn: '#131a3a', groundOut: '#06080f',
    white: '#ffffff', cobalt: '#2748c0', cobaltLit: '#3e75e2',
  };

  let env, L, T = {}, IMG = {}, PARTS, GEO, Zf, k, logoTL, starW, A, B, P1lin, P2lin, P1fin, P2fin;
  let DUI, DTG, TGpts, TGcum, dashGeo = {}, starTips, noise, cv = {}, lineSpec;

  const tf = (t) => t * FPS;
  const pf = (t, a, b) => clamp((tf(t) - T[a]) / (T[b] - T[a]));
  const pfr = (t, f0, f1) => clamp((tf(t) - f0) / (f1 - f0));
  const lerp2 = (a, b, u) => [lerp(a[0], b[0], u), lerp(a[1], b[1], u)];

  function loadImg(url) {
    return new Promise((res, rej) => { const im = new Image(); im.onload = () => res(im); im.onerror = () => rej(new Error('image ' + url)); im.src = url; });
  }
  async function getJSON(url) { const r = await fetch(url, { cache: 'no-store' }); if (!r.ok) throw new Error(url); return r.json(); }

  // ------------------------------------------------------------------ geometry helpers
  function cubic(p0, p1, p2, p3, t) {
    const u = 1 - t, a = u * u * u, b = 3 * u * u * t, c = 3 * u * t * t, d = t * t * t;
    return [a * p0[0] + b * p1[0] + c * p2[0] + d * p3[0], a * p0[1] + b * p1[1] + c * p2[1] + d * p3[1]];
  }
  function polyCum(pts) {
    const cum = [0];
    for (let i = 1; i < pts.length; i++) cum.push(cum[i - 1] + Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]));
    return cum;
  }
  function pointAt(pts, cum, s) {             // s = fraction of arc length
    const L0 = cum[cum.length - 1], d = clamp(s) * L0;
    let lo = 0, hi = cum.length - 1;
    while (hi - lo > 1) { const mid = (lo + hi) >> 1; if (cum[mid] < d) lo = mid; else hi = mid; }
    const seg = cum[hi] - cum[lo] || 1, u = (d - cum[lo]) / seg;
    return lerp2(pts[lo], pts[hi], u);
  }
  function resample(pts, n) {                  // n+1 points evenly spaced by arc length
    const cum = polyCum(pts), out = [];
    for (let i = 0; i <= n; i++) out.push(pointAt(pts, cum, i / n));
    return out;
  }
  function cubicPts(p0, p1, p2, p3, n) { const o = []; for (let i = 0; i <= n; i++) o.push(cubic(p0, p1, p2, p3, i / n)); return o; }
  function arcLerp(a, b, u, bulge) {           // quadratic arc between a and b (bulge = fraction of distance, left of travel)
    const dx = b[0] - a[0], dy = b[1] - a[1], m = [(a[0] + b[0]) / 2 - dy * bulge, (a[1] + b[1]) / 2 + dx * bulge];
    const v = 1 - u;
    return [v * v * a[0] + 2 * v * u * m[0] + u * u * b[0], v * v * a[1] + 2 * v * u * m[1] + u * u * b[1]];
  }
  // turning-angle ("turtle") form of a polyline, anchored at its middle point
  function decompose(pts) {
    const n = pts.length, segL = [], head = [];
    for (let j = 0; j < n - 1; j++) {
      const dx = pts[j + 1][0] - pts[j][0], dy = pts[j + 1][1] - pts[j][1];
      segL.push(Math.hypot(dx, dy)); head.push(Math.atan2(dy, dx));
    }
    const kap = [0];
    for (let j = 1; j < n - 1; j++) kap.push(wrap(head[j] - head[j - 1]));
    const m = (n - 1) / 2;
    return { segL, head, kap, m, mid: pts[m] };
  }
  function reconstruct(D0, D1, u) {
    const n = D0.segL.length + 1, m = D0.m;
    const wE = C.smoothstep((u - 0.65) / 0.35);
    const kT = (j) => (D1.kapS ? lerp(D1.kapS[j], D1.kap[j], wE) : D1.kap[j]);
    const pts = new Array(n);
    pts[m] = lerp2(D0.mid, D1.mid, u);
    const hm = D0.head[m] + wrap(D1.head[m] - D0.head[m]) * u;
    let h = hm;
    for (let j = m; j < n - 1; j++) {
      if (j > m) h += lerp(D0.kap[j], kT(j), u);
      const l = lerp(D0.segL[j], D1.segL[j], u);
      pts[j + 1] = [pts[j][0] + l * Math.cos(h), pts[j][1] + l * Math.sin(h)];
    }
    h = hm;
    for (let j = m - 1; j >= 0; j--) {
      h -= lerp(D0.kap[j + 1], kT(j + 1), u);
      const l = lerp(D0.segL[j], D1.segL[j], u);
      pts[j] = [pts[j + 1][0] - l * Math.cos(h), pts[j + 1][1] - l * Math.sin(h)];
    }
    return pts;
  }

  // ------------------------------------------------------------------ setup
  async function setup(e) {
    env = e;
    L = LAYOUTS[e.project.format || '9x16'];
    const b = await getJSON('beats.json');
    for (const beat of b.beats) {
      T[beat.id] = Math.round(beat.start_s * FPS);
      for (const ev of beat.events || []) if (ev.data && ev.data.id) {
        T[ev.data.id] = ev.at_f != null ? ev.at_f : Math.round(ev.at_s * FPS);
        if (ev.data.dur_f) T[ev.data.id + 'Dur'] = ev.data.dur_f;
      }
    }
    PARTS = (await getJSON('assets/parts/parts.json')).parts;
    GEO = await getJSON('assets/parts/geometry.json');
    for (const key of Object.keys(PARTS)) IMG[key] = await loadImg('assets/' + PARTS[key].file);
    IMG.grad = await loadImg('assets/hero-gradient.webp');
    // at rest the logo is drawn as ONE image (the white source): no resampling seams where Z, E and N touch
    IMG.full = await loadImg('assets/parts/full.png');
    PARTS.full = { x: 0, y: 0, w: 1024, h: 264 };

    k = L.k;
    logoTL = [L.logoC[0] - 512 * k, L.logoC[1] - 132 * k];
    const lw = (p) => [logoTL[0] + p[0] * k, logoTL[1] + p[1] * k];
    starW = lw(GEO.star_center);
    Zf = 0.998 / k;                                   // the logo raster is never drawn above its native size
    const ui = (o) => [starW[0] + o[0] / Zf, starW[1] + o[1] / Zf];
    A = ui(L.ui.A); B = ui(L.ui.B);
    P1lin = lerp2(A, B, 1 / 3); P2lin = lerp2(A, B, 2 / 3);
    P1fin = ui([L.ui.A[0], L.ui.A[1] - L.ui.h]);
    P2fin = ui([L.ui.B[0], L.ui.B[1] + L.ui.h]);

    // the shaped S (UI) and the Ö centreline (target), both split at their middle and resampled to 121 + 121 points
    const dense = cubicPts(A, P1fin, P2fin, B, 800);
    const uiPts = resample(dense.slice(0, 401), 120).concat(resample(dense.slice(400), 120).slice(1));
    const tg = GEO.spath.map((p) => lw(p));
    let mi = 0, md = 1e9;
    tg.forEach((p, i) => { const d = Math.hypot(p[0] - starW[0], p[1] - starW[1]); if (d < md) { md = d; mi = i; } });
    const tgPts = resample(tg.slice(0, mi + 1), 120).concat(resample(tg.slice(mi), 120).slice(1));
    DUI = decompose(uiPts); DTG = decompose(tgPts);
    // the line keeps the junctions rounded until the last third of the curl, then tightens into the true mark
    const sig = 5, ker = []; for (let i = -15; i <= 15; i++) ker.push(Math.exp(-i * i / (2 * sig * sig)));
    const ks = ker.reduce((a, b) => a + b, 0);
    DTG.kapS = DTG.kap.map((_, j) => { let v = 0; ker.forEach((w, i) => { const jj = Math.min(DTG.kap.length - 1, Math.max(1, j + i - 15)); v += w * DTG.kap[jj]; }); return j === 0 ? 0 : v / ks; });
    TGpts = tgPts; TGcum = polyCum(tgPts);
    T.restF = Math.max(T.revealB + 1, T.dashB + 1, T.starB + 1, ...['Z', 'E', 'N'].map((key) => T[key] + (T[key + 'Dur'] || 14)));

    // umlaut dashes: centre line of each parallelogram (logo px from the measured corners)
    const dashes = { dash1: [[119, 8], [175.5, 9.5]], dash2: [[213, 8], [269, 9.5]] };
    for (const key of Object.keys(dashes)) {
      const [l, r] = dashes[key].map(lw);
      dashGeo[key] = { l, r, c: lerp2(l, r, 0.5), ang: Math.atan2(r[1] - l[1], r[0] - l[0]), len: Math.hypot(r[0] - l[0], r[1] - l[1]), h: 17 * k };
    }
    // star hull (reveal mask): tips along the measured arm directions, logo px radii
    // measured star (logo px, polar around its centre): tips on the arm axes, concave corners between them
    starTips = { tips: [[293, 104], [0, 90], [113, 104], [180, 90]], inner: [[330, 37], [60, 29], [150, 37], [240, 29]] };

    // offscreen canvases (stage size)
    for (const name of ['acc', 'layer', 'mask', 'flood']) {
      const c = document.createElement('canvas'); c.width = env.width; c.height = env.height; cv[name] = c;
    }
    cv.accData = null;
    // seeded grain tile
    const n = document.createElement('canvas'); n.width = n.height = 256;
    const nc = n.getContext('2d'), id = nc.createImageData(256, 256);
    for (let i = 0; i < 256 * 256; i++) {
      const v = Math.floor(C.hash(i * 1.618 + 7.3) * 255);
      id.data[i * 4] = id.data[i * 4 + 1] = id.data[i * 4 + 2] = v; id.data[i * 4 + 3] = 255;
    }
    nc.putImageData(id, 0, 0); noise = n;

    // the line "Motion design videos": Geist for "Motion design", Radley for the accent word, equal cap heights
    const mc = document.createElement('canvas').getContext('2d');
    const xOf = (font) => { mc.font = font; return mc.measureText('x').actualBoundingBoxAscent; };
    const gs = L.lineX / (xOf('440 100px Geist') / 100), rs = 1.06 * L.lineX / (xOf('400 100px Radley') / 100);
    mc.font = `440 ${gs}px Geist`; L.lineCap = mc.measureText('M').actualBoundingBoxAscent;
    const words = [
      { text: 'Motion', font: `440 ${gs.toFixed(2)}px Geist`, id: 0 },
      { text: 'design', font: `440 ${gs.toFixed(2)}px Geist`, id: 1 },
      { text: 'videos', font: `400 ${rs.toFixed(2)}px Radley`, id: 2 },
    ];
    mc.font = words[0].font; const space = mc.measureText(' ').width * 1.0;
    let x = 0;
    for (const w of words) { mc.font = w.font; w.w = mc.measureText(w.text).width; w.x = x; x += w.w + space; }
    const total = x - space;
    for (const w of words) w.x -= total / 2;
    lineSpec = words;
  }

  // ------------------------------------------------------------------ camera: one formula from frame 0
  function camera(t) {
    const u = EASE.inout(pf(t, 'camA', 'camB'));
    const creep = 0.0067;                                     // log-zoom per second: the living push, never stops
    const logZ = Math.log(Zf) * (1 - u) + creep * (t - T.revealB / FPS);
    return { zoom: Math.exp(logZ), cx: lerp(starW[0], 0, u), cy: lerp(starW[1], 0, u), u };
  }
  function setCam(ctx, cam) {
    const s = env.scale * cam.zoom;
    ctx.setTransform(s, 0, 0, s, env.width / 2 - cam.cx * s, env.height / 2 - cam.cy * s);
  }
  function toScreen(cam, p) {
    const s = env.scale * cam.zoom;
    return [env.width / 2 + (p[0] - cam.cx) * s, env.height / 2 + (p[1] - cam.cy) * s];
  }

  // ------------------------------------------------------------------ state of the editor at time t
  function handleState(t) {
    const d1 = minJerk(pf(t, 'drag1a', 'drag1b')), d2 = minJerk(pf(t, 'drag2a', 'drag2b'));
    return { P1: arcLerp(P1lin, P1fin, d1, 0.08), P2: arcLerp(P2lin, P2fin, d2, 0.08), d1, d2 };
  }
  function diamondS(t) {
    const f = tf(t);
    if (f < T.dotStop) return lerp(0.30, 1, (f - T.dotStart) / (T.dotStop - T.dotStart));   // constant speed
    if (f < T.glideA) return 1;                                                             // stopped dead
    return 1 - 0.5 * EASE.designed(pf(t, 'glideA', 'glideB'));                              // eased glide to centre
  }
  function editorPath(t) {                         // polyline of the UI path at time t (before the wind-up)
    const h = handleState(t);
    const pts = cubicPts(A, h.P1, h.P2, B, 160);
    return { pts, cum: polyCum(pts), h };
  }
  function windPts(t) {                            // polyline during the wind-up (UI S -> Ö centreline)
    return reconstruct(DUI, DTG, EASE.morph(pf(t, 'windA', 'windB')));
  }

  // ------------------------------------------------------------------ drawing primitives (world space)
  function drawPart(ctx, key, dx = 0, dy = 0) {
    const p = PARTS[key];
    ctx.drawImage(IMG[key], logoTL[0] + p.x * k + dx, logoTL[1] + p.y * k + dy, p.w * k, p.h * k);
  }
  function diamond(ctx, c, r, ang = 0) {
    ctx.beginPath();
    for (let i = 0; i < 4; i++) {
      const a = ang + i * Math.PI / 2;
      const x = c[0] + Math.cos(a) * r, y = c[1] + Math.sin(a) * r;
      if (i) ctx.lineTo(x, y); else ctx.moveTo(x, y);
    }
    ctx.closePath();
  }
  function strokePoly(ctx, pts, i0 = 0, i1 = pts.length - 1) {
    ctx.beginPath(); ctx.moveTo(pts[i0][0], pts[i0][1]);
    for (let i = i0 + 1; i <= i1; i++) ctx.lineTo(pts[i][0], pts[i][1]);
    ctx.stroke();
  }
  function cursorShape(ctx) {                      // classic pointer, tip at (0,0), 1 unit = 1/40 of its height
    ctx.beginPath();
    ctx.moveTo(0, 0); ctx.lineTo(0, 30.5); ctx.lineTo(7.4, 23.6); ctx.lineTo(12.6, 35.6); ctx.lineTo(17.6, 33.4);
    ctx.lineTo(12.5, 21.6); ctx.lineTo(22.4, 21.6); ctx.closePath();
  }

  // ------------------------------------------------------------------ the frame
  function drawGround(ctx, t, cam) {
    const W = env.width, H = env.height, s = env.scale;
    ctx.setTransform(1, 0, 0, 1, 0, 0);
    const g = ctx.createRadialGradient(W / 2, H * 0.47, 0, W / 2, H * 0.47, Math.hypot(W, H) * 0.62);
    g.addColorStop(0, COL.groundIn); g.addColorStop(1, COL.groundOut);
    ctx.fillStyle = g; ctx.fillRect(0, 0, W, H);

    // ambient brand light: two faint cobalt hazes drifting on slow orbits (the ground lives, and it foreshadows the gradient)
    ctx.globalCompositeOperation = 'lighter';
    const hz = [[0.30, 0.34, 0.85, 0.11, 0.0], [0.72, 0.70, 0.95, 0.09, 2.1]];
    for (const [hx, hy, hr, ha, ph] of hz) {
      const cx = W * (hx + 0.06 * Math.sin(t * 0.55 + ph)), cy = H * (hy + 0.04 * Math.cos(t * 0.43 + ph));
      const r = Math.min(W, H) * hr;
      const hg = ctx.createRadialGradient(cx, cy, 0, cx, cy, r);
      hg.addColorStop(0, `rgba(39,72,192,${ha})`); hg.addColorStop(1, 'rgba(39,72,192,0)');
      ctx.fillStyle = hg; ctx.fillRect(0, 0, W, H);
    }
    ctx.globalCompositeOperation = 'source-over';

    // the brand gradient floods from the star (T3: the effect becomes the ground)
    const fu = EASE.morph(pf(t, 'floodA', 'floodB'));
    if (fu > 0) {
      const fc = cv.flood.getContext('2d');
      fc.setTransform(1, 0, 0, 1, 0, 0); fc.globalCompositeOperation = 'source-over'; fc.globalAlpha = 1; fc.filter = 'none';
      fc.clearRect(0, 0, W, H);
      // cover-fit with a slow drift that keeps living through the hold
      const drift = clamp((tf(t) - T.floodA) / (T.end - T.floodA));
      const im = IMG.grad, inset = 0.05 * im.width, sw = im.width - 2 * inset, sh = im.height - 2 * inset;
      const cover = Math.max(W / sw, H / sh) * (1.10 + 0.05 * drift);
      const dw = sw * cover, dh = sh * cover;
      const ox = (W - dw) / 2 - W * 0.04 * drift, oy = (H - dh) / 2 + H * 0.015 * drift;
      fc.drawImage(im, inset, inset, sw, sh, ox, oy, dw, dh);
      // soft circular reveal from the star's screen position
      const sp = toScreen(cam, starW), R = Math.hypot(W, H) * 1.25, r = R * fu, feather = 260 * s;
      fc.globalCompositeOperation = 'destination-in';
      const rg = fc.createRadialGradient(sp[0], sp[1], Math.max(0, r - feather), sp[0], sp[1], r + 1);
      rg.addColorStop(0, 'rgba(0,0,0,1)'); rg.addColorStop(1, 'rgba(0,0,0,0)');
      fc.fillStyle = rg; fc.fillRect(0, 0, W, H);
      ctx.drawImage(cv.flood, 0, 0);
    }
  }

  function drawGlow(ctx, t, cam, centre, sizePx) {
    // the film's one light: cobalt, carried by the keyframe, peaking as it blooms into the star
    const f = tf(t);
    const bloom = Math.sin(Math.PI * pfr(t, T.starA - 2, T.starB + 10));
    const flare = Math.exp(-Math.max(0, f - T.floodA) / 5) * (f >= T.floodA ? 1 : 0);
    const fade = 1 - pf(t, 'floodA', 'floodB') * 0.85;
    const inten = (0.55 + 0.55 * bloom + 0.6 * flare) * fade;
    if (inten <= 0.01) return;
    const sp = toScreen(cam, centre), s = env.scale;
    const r = (sizePx + 160 * bloom + 260 * flare) * s;
    ctx.setTransform(1, 0, 0, 1, 0, 0);
    ctx.globalCompositeOperation = 'lighter';
    const g = ctx.createRadialGradient(sp[0], sp[1], 0, sp[0], sp[1], r);
    g.addColorStop(0, `rgba(62,117,226,${(0.42 * inten).toFixed(3)})`);
    g.addColorStop(0.35, `rgba(39,72,192,${(0.20 * inten).toFixed(3)})`);
    g.addColorStop(1, 'rgba(39,72,192,0)');
    ctx.fillStyle = g; ctx.fillRect(sp[0] - r, sp[1] - r, 2 * r, 2 * r);
    ctx.globalCompositeOperation = 'source-over';
  }

  function drawEditor(ctx, t, cam) {
    const f = tf(t), z = cam.zoom;
    const px = (n) => n / z;                                  // screen px -> world units
    const winding = f >= T.windA;
    const uiFade = 1 - pf(t, 'revealA', 'revealB');           // the UI hairline hands over to the real stroke
    const ep = editorPath(t);
    const wp = winding ? windPts(t) : null;
    const path = winding ? wp : ep.pts;
    const cum = winding ? polyCum(wp) : ep.cum;

    // spacing dots: where the keyframe is on each frame of its move (the path's timing, After Effects style)
    const dotsA = 1 - pfr(t, T.windA, T.windA + 4);           // spacing dots bow out while the curl is still slow
    if (dotsA > 0) {
      const h = ep.h;
      const tb = bz(lerp(1 / 3, 0.62, h.d1), lerp(1 / 3, 0, h.d1), lerp(2 / 3, 0.38, h.d2), lerp(2 / 3, 1, h.d2));
      ctx.fillStyle = `rgba(255,255,255,${(0.58 * dotsA).toFixed(3)})`;
      for (let i = 1; i < 12; i++) {
        const p = pointAt(path, cum, tb(i / 12));
        ctx.beginPath(); ctx.arc(p[0], p[1], px(4.6), 0, Math.PI * 2); ctx.fill();
      }
    }
    // the path
    if (uiFade > 0) {
      ctx.strokeStyle = `rgba(255,255,255,${(0.86 * uiFade).toFixed(3)})`;
      ctx.lineWidth = px(3); ctx.lineCap = 'round'; ctx.lineJoin = 'round';
      strokePoly(ctx, path);
    }
    // handles (attached until the wind-up, then they fly to the umlaut)
    const hp = handleState(t);
    const fly = EASE.morph(pf(t, 'handlesA', 'handlesB'));
    const lineGone = 1 - pfr(t, T.dashA, T.dashA + 5);
    const handles = [
      { base: A, tip: hp.P1, dash: dashGeo.dash1, held: [T.press1 + 1, T.drag1b + 1], spin: +1 },
      { base: B, tip: hp.P2, dash: dashGeo.dash2, held: [T.press2 + 1, T.drag2b + 1], spin: -1 },
    ];
    for (const hd of handles) {
      let p0 = hd.base, p1 = hd.tip;
      if (fly > 0) {
        const m0 = lerp2(p0, p1, 0.5), a0 = Math.atan2(p1[1] - p0[1], p1[0] - p0[0]), l0 = Math.hypot(p1[0] - p0[0], p1[1] - p0[1]);
        const d = hd.dash;
        let da = wrap(d.ang - a0); if (Math.sign(da) !== hd.spin) da += hd.spin * 2 * Math.PI;   // fixed turning sense
        const ctrl = [lerp(m0[0], d.c[0], 0.5), Math.min(m0[1], d.c[1]) - px(120)];
        const v = 1 - fly;
        const m = [v * v * m0[0] + 2 * v * fly * ctrl[0] + fly * fly * d.c[0], v * v * m0[1] + 2 * v * fly * ctrl[1] + fly * fly * d.c[1]];
        const a = a0 + da * fly, l = lerp(l0, d.len, fly);
        p0 = [m[0] - Math.cos(a) * l / 2, m[1] - Math.sin(a) * l / 2];
        p1 = [m[0] + Math.cos(a) * l / 2, m[1] + Math.sin(a) * l / 2];
      }
      const alpha = (fly > 0 ? 1 : 0.62) * lineGone;
      if (alpha > 0) {
        ctx.strokeStyle = `rgba(255,255,255,${alpha.toFixed(3)})`;
        ctx.lineWidth = px(lerp(2, 3.2, fly)); ctx.lineCap = 'round';
        ctx.beginPath(); ctx.moveTo(p0[0], p0[1]); ctx.lineTo(p1[0], p1[1]); ctx.stroke();
      }
      // knob: white; cobalt while held (the target answers one frame after the press)
      const knobR = px(7) * (1 - fly);
      if (knobR > 0.05) {
        const on = clamp((f - hd.held[0]) / 3) * (1 - clamp((f - hd.held[1]) / 4));
        const r = knobR * (1 + 0.32 * on);
        if (on > 0) {
          ctx.fillStyle = `rgba(62,117,226,${(0.35 * on).toFixed(3)})`;
          ctx.beginPath(); ctx.arc(p1[0], p1[1], r * 2.4, 0, Math.PI * 2); ctx.fill();
        }
        ctx.fillStyle = on > 0.5 ? COL.cobaltLit : COL.white;
        ctx.beginPath(); ctx.arc(p1[0], p1[1], r, 0, Math.PI * 2); ctx.fill();
        ctx.strokeStyle = on > 0.5 ? COL.white : 'rgba(255,255,255,0)'; ctx.lineWidth = px(2);
        if (on > 0.5) ctx.stroke();
      }
    }
    // anchors: the path's two keyframe squares, carried to the Ö terminals, gone as the stroke arrives
    const anchorA = 1 - pfr(t, T.windA - 3, T.windA + 2);   // keyframe squares bow out just before the curl
    if (anchorA > 0) {
      for (const p of [path[0], path[path.length - 1]]) {
        const r = px(7.5);
        ctx.fillStyle = `rgba(14,18,40,${anchorA.toFixed(3)})`;
        ctx.strokeStyle = `rgba(255,255,255,${(0.95 * anchorA).toFixed(3)})`; ctx.lineWidth = px(2.4);
        ctx.beginPath(); ctx.rect(p[0] - r, p[1] - r, 2 * r, 2 * r); ctx.fill(); ctx.stroke();
      }
    }
    return { path, cum };
  }

  function drawKeyframe(ctx, t, cam, ed) {
    const f = tf(t), z = cam.zoom, px = (n) => n / z;
    if (f >= T.starA) return;                                 // from here the real star grows out of the same diamond
    const ep = f < T.windA ? editorPath(t) : null;
    const posAt = (tt) => {
      if (tf(tt) >= T.windA) return windPts(tt)[DUI.m];
      const e2 = editorPath(tt);
      return pointAt(e2.pts, e2.cum, diamondS(tt));
    };
    // ghost frames (onion skin): evenly spaced when linear, bunched when eased
    if (f < T.windA) {
      for (let j = 5; j >= 1; j--) {
        const pj = pointAt(ep.pts, ep.cum, diamondS(t - j / FPS));
        const a = 0.40 * (1 - j / 6);
        ctx.fillStyle = `rgba(255,255,255,${a.toFixed(3)})`;
        diamond(ctx, pj, px(9.5 - j * 0.6)); ctx.fill();
      }
    }
    const p = posAt(t);
    ctx.fillStyle = COL.white;
    diamond(ctx, p, px(11)); ctx.fill();
  }

  function drawMarkReveal(ctx, t, cam) {
    const f = tf(t);
    const W = env.width, H = env.height;
    // ---- Ö (ring + star): real pixels revealed along the centreline from the middle outward, and inside the star hull
    if (f >= T.starA) {
      if (f >= Math.max(T.revealB, T.starB) + 1) { setCam(ctx, cam); drawPart(ctx, 'O'); }
      else {
        const lc = cv.layer.getContext('2d'), mc = cv.mask.getContext('2d');
        for (const c of [lc, mc]) { c.setTransform(1, 0, 0, 1, 0, 0); c.globalCompositeOperation = 'source-over'; c.globalAlpha = 1; c.filter = 'none'; c.clearRect(0, 0, W, H); }
        setCam(lc, cam); lc.imageSmoothingQuality = 'high'; drawPart(lc, 'O');
        setCam(mc, cam);
        mc.filter = `blur(${(2.5 * env.scale).toFixed(2)}px)`;
        mc.fillStyle = '#fff'; mc.strokeStyle = '#fff';
        const ru = EASE.morph(pf(t, 'revealA', 'revealB'));
        const n = Math.round(ru * DUI.m);
        if (n > 0) {
          mc.lineWidth = 74 * k; mc.lineCap = 'round'; mc.lineJoin = 'round';
          strokePoly(mc, TGpts, DUI.m - n, DUI.m + n);
        }
        const su = EASE.snapSettle(pf(t, 'starA', 'starB'));
        starPath(mc, su, 11 / cam.zoom); mc.fill();
        lc.setTransform(1, 0, 0, 1, 0, 0); lc.globalCompositeOperation = 'destination-in'; lc.drawImage(cv.mask, 0, 0);
        ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.drawImage(cv.layer, 0, 0);
      }
    }
    // ---- umlaut dashes: the flown handle line thickens into the real dash
    if (f >= T.dashA) {
      if (f >= T.dashB + 1) { setCam(ctx, cam); drawPart(ctx, 'dash1'); drawPart(ctx, 'dash2'); }
      else {
        const du = EASE.softLand(pf(t, 'dashA', 'dashB'));
        for (const key of ['dash1', 'dash2']) {
          const d = dashGeo[key];
          const lc = cv.layer.getContext('2d');
          lc.setTransform(1, 0, 0, 1, 0, 0); lc.globalCompositeOperation = 'source-over'; lc.globalAlpha = 1; lc.filter = 'none';
          lc.clearRect(0, 0, W, H);
          setCam(lc, cam); drawPart(lc, key);
          lc.globalCompositeOperation = 'destination-in';
          lc.translate(d.c[0], d.c[1]); lc.rotate(d.ang);
          const hh = lerp(2.2 / cam.zoom, d.h * 1.3, du), ll = d.len + 22 * k;
          lc.fillStyle = '#fff'; lc.fillRect(-ll / 2, -hh / 2, ll, hh);
          ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.drawImage(cv.layer, 0, 0);
        }
      }
    }
  }

  // 4-point star outline: u=0 is the keyframe diamond (radius r0, world units), u=1 the measured star of the mark
  function starPath(ctx, u, r0) {
    const D = Math.PI / 180, dTip = [270, 0, 90, 180], dIn = [315, 45, 135, 225];
    ctx.beginPath();
    for (let i = 0; i < 4; i++) {
      const [ta, tr] = starTips.tips[i], [ia, ir] = starTips.inner[i];
      const a1 = lerp(dTip[i], ta > 200 && dTip[i] < 100 ? ta - 360 : ta, u) * D, r1 = lerp(r0, tr * k, u);
      const a2 = lerp(dIn[i], ia, u) * D, r2 = lerp(r0 * 0.7071, ir * k, u);
      const x1 = starW[0] + Math.cos(a1) * r1, y1 = starW[1] + Math.sin(a1) * r1;
      const x2 = starW[0] + Math.cos(a2) * r2, y2 = starW[1] + Math.sin(a2) * r2;
      if (i) ctx.lineTo(x1, y1); else ctx.moveTo(x1, y1);
      ctx.lineTo(x2, y2);
    }
    ctx.closePath();
  }

  function drawLetters(ctx, t, cam) {
    setCam(ctx, cam);
    for (const key of ['Z', 'E', 'N']) {
      const f0 = T[key], dur = T[key + 'Dur'] || 14;
      const p = pfr(t, f0, f0 + dur);
      if (p <= 0) continue;
      const e = EASE.softLand(p);
      const blur = (1 - e) * 11 * env.scale;
      ctx.globalAlpha = clamp(p * 2.6);
      ctx.filter = blur > 0.05 ? `blur(${blur.toFixed(2)}px)` : 'none';
      drawPart(ctx, key, (1 - e) * 78, 0);
      ctx.filter = 'none'; ctx.globalAlpha = 1;
    }
  }

  function drawLine(ctx, t, cam) {
    if (tf(t) < T.lineA) return;
    setCam(ctx, cam);
    ctx.textBaseline = 'alphabetic'; ctx.textAlign = 'left'; ctx.fillStyle = COL.white;
    const dur = T.lineADur || 14;
    for (const w of lineSpec) {
      const p = pfr(t, T.lineA + w.id * 4, T.lineA + w.id * 4 + dur);
      if (p <= 0) continue;
      const e = EASE.softLand(p);
      ctx.globalAlpha = clamp(p * 2.4);
      const blur = (1 - e) * 8 * env.scale;
      ctx.filter = blur > 0.05 ? `blur(${blur.toFixed(2)}px)` : 'none';
      ctx.font = w.font;
      ctx.fillText(w.text, w.x, L.lineY + L.lineCap / 2 + (1 - e) * 26);
      ctx.filter = 'none'; ctx.globalAlpha = 1;
    }
  }

  function drawCursor(ctx, t, cam) {
    const f = tf(t);
    if (f < T.curIn || f > T.curGone) return;
    const z = cam.zoom, px = (n) => n / z;
    const hs = handleState(t);
    // where the tip is
    let p, scale = 1;
    const off = (o) => [cam.cx + o[0] / z, cam.cy + o[1] / z];     // screen offset -> world
    if (f < T.curPark) {
      const u = minJerk(pf(t, 'curIn', 'curPark'));
      p = arcLerp(off(L.curFrom), P1lin, u, 0.18); scale = lerp(2.4, 1, EASE.glide(pf(t, 'curIn', 'curPark')));
    } else if (f < T.move2) p = hs.P1;
    else if (f < T.park2) p = arcLerp(P1fin, P2lin, minJerk(pf(t, 'move2', 'park2')), -0.22);
    else if (f < T.curOut) p = hs.P2;
    else {
      const u = EASE.accelExit(pf(t, 'curOut', 'curGone'));
      p = arcLerp(P2fin, off(L.curTo), u, 0.10); scale = lerp(1, 1.5, u);
    }
    // press squash: 2-3 frames, release with no rebound
    const press = (fp, rel) => clamp((f - fp) / 2) * (1 - clamp((f - rel) / 2));
    const sq = Math.max(press(T.press1, T.drag1b), press(T.press2, T.drag2b));
    scale *= 1 - 0.14 * sq;
    const hpx = L.cursorH * scale, u = px(hpx / 36);
    ctx.save();
    ctx.translate(p[0], p[1]); ctx.scale(u, u);
    ctx.shadowColor = 'rgba(0,0,0,0.45)'; ctx.shadowBlur = 14 * env.scale; ctx.shadowOffsetY = 4 * env.scale;
    cursorShape(ctx); ctx.fillStyle = '#fff'; ctx.fill();
    ctx.shadowColor = 'transparent';
    ctx.lineWidth = 1.6; ctx.lineJoin = 'round'; ctx.strokeStyle = '#0b0e1c'; ctx.stroke();
    ctx.restore();
  }

  function drawGrain(ctx, t) {
    const W = env.width, H = env.height, f = Math.round(tf(t));
    ctx.setTransform(1, 0, 0, 1, 0, 0);
    ctx.globalAlpha = 0.055; ctx.globalCompositeOperation = 'overlay';
    const ox = Math.floor(C.hash(f * 3.1) * 256), oy = Math.floor(C.hash(f * 7.7 + 1) * 256);
    const ts = Math.max(1, env.scale) * 256;
    for (let y = -oy; y < H; y += ts) for (let x = -ox; x < W; x += ts) ctx.drawImage(noise, x, y, ts, ts);
    ctx.globalAlpha = 1; ctx.globalCompositeOperation = 'source-over';
  }

  const LOGO_ONLY = new URLSearchParams(location.search).get('logoOnly') === '1';   // QA: final-frame contract check

  function drawFrame(ctx, t) {
    const cam = camera(t);
    ctx.imageSmoothingEnabled = true; ctx.imageSmoothingQuality = 'high';
    if (LOGO_ONLY) {
      ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.fillStyle = '#000'; ctx.fillRect(0, 0, env.width, env.height);
      setCam(ctx, cam); drawPart(ctx, 'full'); return;
    }
    const atRest = tf(t) >= T.restF;
    drawGround(ctx, t, cam);
    // keyframe position for the glow
    const f = tf(t);
    let glowAt;
    if (f >= T.windA) glowAt = f >= T.starA ? starW : windPts(t)[DUI.m];
    else { const e2 = editorPath(t); glowAt = pointAt(e2.pts, e2.cum, diamondS(t)); }
    drawGlow(ctx, t, cam, glowAt, 150);
    setCam(ctx, cam);
    const ed = drawEditor(ctx, t, cam);
    if (atRest) { setCam(ctx, cam); drawPart(ctx, 'full'); }
    else drawMarkReveal(ctx, t, cam);
    setCam(ctx, cam);
    drawKeyframe(ctx, t, cam, ed);
    if (!atRest) drawLetters(ctx, t, cam);
    drawLine(ctx, t, cam);
    setCam(ctx, cam);
    drawCursor(ctx, t, cam);
    drawGrain(ctx, t);
  }

  // motion blur: average sub-frames in float (180 degree shutter) where things move fast
  function samplesAt(t) {
    const f = tf(t);
    if (f <= T.curPark + 2) return 12;                       // keyframe dash + cursor fly-in (up to ~80 px/f)
    if (f >= T.curOut && f <= T.curGone + 2) return 12;      // cursor exit, accelerating
    if (f >= T.glideA && f <= T.glideB + 1) return 10;       // eased glide (peak ~57 px/f)
    if (f >= T.windA && f <= T.windA + 12) return 40;        // wind-up: curl tips exceed 100 px/f, smooth the smear
    if (f >= T.windA - 2 && f <= T.revealB + 2) return 16;   // reveal, handles landing
    if (f > T.revealB + 2 && f <= T.camB + 2) return 8;      // camera pull-back, letters
    if (f > T.camB + 2 && f <= T.floodB) return 4;           // flood front
    if (f > T.curPark + 2 && f < T.curOut) return 6;         // drags (up to ~37 px/f)
    return 1;
  }

  // ground-truth probe for QA (not used for drawing): screen positions of the moving elements at time t
  window.__ozenProbe = (t) => {
    const cam = camera(t), f = tf(t), hs = handleState(t);
    const out = { f, zoom: cam.zoom, cam: [cam.cx, cam.cy] };
    const ep = editorPath(t);
    out.diamond = f < T.starA ? toScreen(cam, f >= T.windA ? windPts(t)[DUI.m] : pointAt(ep.pts, ep.cum, diamondS(t))) : null;
    out.knob1 = toScreen(cam, hs.P1); out.knob2 = toScreen(cam, hs.P2);
    out.star = toScreen(cam, starW);
    const lt = (key) => { const f0 = T[key], dur = T[key + 'Dur'] || 14, e = EASE.softLand(pfr(t, f0, f0 + dur)); return toScreen(cam, [logoTL[0] + PARTS[key].x * k + (1 - e) * 78, logoTL[1] + PARTS[key].y * k]); };
    out.Z = lt('Z'); out.E = lt('E'); out.N = lt('N');
    const tipW = (() => {
      const off = (o) => [cam.cx + o[0] / cam.zoom, cam.cy + o[1] / cam.zoom];
      if (f < T.curIn || f > T.curGone) return null;
      if (f < T.curPark) return arcLerp(off(L.curFrom), P1lin, minJerk(pf(t, 'curIn', 'curPark')), 0.18);
      if (f < T.move2) return hs.P1;
      if (f < T.park2) return arcLerp(P1fin, P2lin, minJerk(pf(t, 'move2', 'park2')), -0.22);
      if (f < T.curOut) return hs.P2;
      return arcLerp(P2fin, off(L.curTo), EASE.accelExit(pf(t, 'curOut', 'curGone')), 0.10);
    })();
    out.cursor = tipW ? toScreen(cam, tipW) : null;
    return out;
  };

  Director.scene({
    setup,
    draw(ctx, t, e) {
      const K = samplesAt(t);
      if (K <= 1) { drawFrame(ctx, t); ctx.setTransform(1, 0, 0, 1, 0, 0); return; }
      const W = e.width, H = e.height, ac = cv.acc.getContext('2d');
      const acc = new Float32Array(W * H * 4);
      const shutter = 0.5 / FPS;
      for (let i = 0; i < K; i++) {
        const ts = t + ((i + 0.5) / K - 0.5) * shutter;
        ac.setTransform(1, 0, 0, 1, 0, 0); ac.globalAlpha = 1; ac.globalCompositeOperation = 'source-over'; ac.filter = 'none';
        ac.clearRect(0, 0, W, H);
        drawFrame(ac, Math.max(0, ts));
        const d = ac.getImageData(0, 0, W, H).data;
        for (let j = 0; j < d.length; j++) acc[j] += d[j];
      }
      const out = ctx.createImageData(W, H), inv = 1 / K;
      for (let j = 0; j < acc.length; j++) out.data[j] = acc[j] * inv + 0.5;
      ctx.setTransform(1, 0, 0, 1, 0, 0);
      ctx.putImageData(out, 0, 0);
    },
  });
})();
