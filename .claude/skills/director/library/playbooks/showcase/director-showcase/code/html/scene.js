/* Hook (0–6.2 s), 16:9. Nutzer's desk plate by the sea.
 *  0.00–1.30  camera cranes down from the sky to the desk; "WHAT IF" stands centred in the frame
 *  0.74       screen switches on: the next scene (studio with the clapperboard) already plays on the monitor;
 *             "WHAT IF" moves to the monitor's top-left corner, CLAUDE / COULD MAKE / THIS land AROUND the screen
 *             (a 3D-world creator layout: words anchored on the set, overlapping the bezel, THIS big red over the stand)
 *  2.35–3.05  zoom-through into the screen (ease-in ramp, sub-frame motion blur), content becomes full frame
 *  3.05–6.20  studio full frame: NOT AS AN EDITOR, / AS A DIRECTOR, punch on "director" (clap in the render)
 * All timing from beats.json (VO word starts). Everything is a pure function of t.
 */
(function () {
  const C = Curves;
  const W = 1920, H = 1080;
  const PW = 2752, PH = 1536;
  const D = { x: 1069, y: 466, w: 616, h: 355 };          // display area inside the bezel (measured on the plate)
  const DC = { x: D.x + D.w / 2, y: D.y + D.h / 2 };
  const KC = Math.max(D.w / W, D.h / H);                 // content cover scale inside the display
  const Z_FULL = 1 / KC;                                  // camera zoom at which the display content == full frame
  const STUDIO_T0 = 2.1, STUDIO_N = 141;   // +0.6 s pause after "What if" (07.11.)
  const RED = '#ff3b4e', WHITE = '#ffffff', WARM = '#f3d9c9';
  let plate, studio = [], off, offCtx;
  const FV = { A: { f: '800 %spx "Gilroy"', a: '800 %spx "Gilroy"', k: 0.78 },
               B: { f: '700 %spx "HelveticaNow"', a: '700 %spx "HelveticaNow"', k: 0.8 },
               C: { f: '600 %spx "InterSB"', a: '400 %spx "Marker"', k: 0.8 } };
  const V = FV[window.FONT || 'B'];
  const F = (px) => V.f.replace('%s', Math.round(px * V.k)), FA = (px) => V.a.replace('%s', Math.round(px * V.k));

  const B = {};
  // EXT = sky added above the plate (outpainted); plate coordinates below stay the measured ones
  let EXT = 0;
  const CRANE = C.bezier(0.55, 0.0, 0.15, 1.0);            // one curve: slow start in the sky, long soft landing
  const Z0 = 0.95;                                       // framing on the desk: monitor ~30 % of the width
  // Opening like a 3D-world creator "What If" (measured 07.11.): starts defocused and a bit zoomed in high in the sky, tilts/zooms
  // DOWN with a strong deceleration (~0.95 s) until the sea horizon sits low in the frame, "What If..." rides up with
  // the world into place; then holds; shortly before "Claude" the crane goes down to the desk.
  const TILT = 0.95, Z_SKY = 1.25;
  const CAM_SETTLE = C.settle(0.035);
  // Nutzer 07.11.: camera move = slow start -> fast -> slow end, then a gentle settle (no instant attack like a spring step)
  // 0..0.78: easeInOutCubic up to 1 + OS (velocity 0 at both ends), 0.78..1: eases back to 1 (easeInOutSine)
  const camInOut = (os) => (u) => {
    if (u <= 0) return 0; if (u >= 1) return 1;
    if (u < 0.78) return C.easeInOutCubic(u / 0.78) * (1 + os);
    return 1 + os - os * C.easeInOutSine((u - 0.78) / 0.22);
  };
  const CRANE_SETTLE = camInOut(0.025);   // small overshoot + settle on both camera landings
  let CY_HOLD = 0;
  function camBase(t) {
    const end = 690;
    const q = CAM_SETTLE(C.prog(t, 0, TILT * 1.35));          // Nutzer 07.11.: lands with a soft settle instead of a rigid stop
    const top = -EXT + H / 2 / Z_SKY;
    const pc = CRANE_SETTLE(C.prog(t, B.claude - 0.62, 1.05));   // Nutzer 07.11.: faster down to the desk (was 1.35 s)   // Nutzer 07.11.: hold on "What If...", go down only shortly before "Claude"
    const zBase = C.lerp(Z_SKY, Z0, q);
    // Nutzer 07.11.: as soon as the screen is in view, start pushing slowly into it; the push accelerates gently and runs
    // straight into the zoom-through ramp (one continuous move, no plateau before the zoom)
    const up = Math.max(0, t - (B.claude - 0.15));
    const push = Math.exp(0.10 * up + 0.05 * up * up);
    let z = zBase * (1 + 0.018 * t) * push, cx = 1376;
    let cy = C.lerp(top, CY_HOLD, q) + (end - CY_HOLD) * pc - 6 * t;
    const dm = 0.35 * C.smoothstep(C.prog(t, B.claude - 0.15, 1.2));
    cx = C.lerp(cx, DC.x, dm); cy = C.lerp(cy, DC.y, dm);
    return { z, cx, cy };
  }
  // Nutzer 07.11. v12: ONE move from the desk through the screen into the left studio framing (no stop on the bezel).
  // log-zoom in studio space (0 = display content fills the frame): piecewise-quadratic ease, peak speed at THRU_K,
  // crosses the bezel while still fast, then brakes into 1.25 (the "Not as an editor" framing). Blended onto the
  // ongoing desk push, so it starts with the push's own velocity.
  // v13: fast quadratic acceleration (THRU_K of the time, half the distance), then a long cubic brake (no jolt)
  // Nutzer 08.11.: the climax must be so fast you barely notice the transition. Cubic ease-IN into the screen
  // (peak speed exactly at the bezel), then a very short exponential catch inside the studio (tau 70 ms) into 1.10.
  const THRU_DUR = 0.42, TAU = 0.07, L_END = Math.log(1.10);
  function thruL(t) {
    if (t < B.ze) { const lb = Math.log(camBase(t).z / Z_FULL); return C.lerp(lb, 0, C.prog(t, B.zs, THRU_DUR) ** 3); }
    return L_END * (1 - Math.exp(-(t - B.ze) / TAU));
  }
  function cam(t) {
    const c = camBase(t);
    if (t <= B.zs) return c;
    const m = C.easeInOutCubic(C.prog(t, B.zs, B.ze - B.zs));
    return { z: Z_FULL * Math.exp(Math.min(0, thruL(t))), cx: C.lerp(c.cx, DC.x, m), cy: C.lerp(c.cy, DC.y, m) };
  }
  function solveThru(target) { B.ze = target; B.zs = target - THRU_DUR; }
  const toScreen = (c, x, y) => [(x - c.cx) * c.z + W / 2, (y - c.cy) * c.z + H / 2];

  function studioFrame(t) {
    const i = Math.max(0, Math.min(STUDIO_N - 1, Math.round((t - STUDIO_T0) * 30)));
    return studio[i];
  }

  function drawContent(ctx, t, x, y, w, h, on) {
    // studio frame cover-fitted into (x,y,w,h); `on` 0..1 = screen power (black -> picture with a flash)
    const img = studioFrame(t);
    ctx.save(); ctx.beginPath(); ctx.rect(x, y, w, h); ctx.clip();
    ctx.fillStyle = '#050505'; ctx.fillRect(x, y, w, h);
    if (img && on > 0) {
      const k = Math.max(w / W, h / H), cw = W * k, ch = H * k;
      ctx.globalAlpha = on; ctx.drawImage(img, x + (w - cw) / 2, y + (h - ch) / 2, cw, ch);
      // power-on flash (bright for 2 frames, then settles)
      const fl = Math.max(0, 1 - Math.abs(on - 0.55) * 4);
      if (fl > 0) { ctx.globalAlpha = 0.5 * fl; ctx.fillStyle = '#fff'; ctx.fillRect(x, y, w, h); }
      ctx.globalAlpha = 1;
    }
    // faint glass reflection from the sky (keeps it a monitor, not a sticker)
    const g = ctx.createLinearGradient(x, y, x + w * 0.6, y + h);
    g.addColorStop(0, 'rgba(255,240,220,0.10)'); g.addColorStop(0.45, 'rgba(255,240,220,0.0)');
    ctx.fillStyle = g; ctx.fillRect(x, y, w, h);
    ctx.restore();
  }

  // one word: rises 0.12 of its size, scale 0.86 -> 1 with settle, blur 10 px -> 0
  function word(ctx, t, t0, text, x, y, size, color, align, extra) {
    const p = C.prog(t, t0, 0.3);
    if (p <= 0) return;
    const po = extra && extra.out != null ? C.easeInCubic(C.prog(t, extra.out, 0.22)) : 0;   // word-exit-rise-blur
    if (po >= 1) return;
    const s = C.lerp(0.86, 1, C.SETTLE(p)) * (1 + 0.04 * po), rise = (1 - C.easeOutCubic(p)) * size * 0.12 - po * size * 0.14;
    ctx.save();
    ctx.translate(x, y + rise); if (extra && extra.rot) ctx.rotate(extra.rot * Math.PI / 180); ctx.scale(s, s);
    ctx.font = (extra && extra.accent) ? FA(size) : F(size); ctx.textAlign = align || 'left'; ctx.textBaseline = 'alphabetic';
    ctx.globalAlpha = Math.min(1, p * 3) * (1 - po);
    const bl = (1 - C.easeOutCubic(Math.min(1, p * 1.6))) * 10 + (extra && extra.blur || 0) + 14 * po;
    ctx.filter = bl > 0.3 ? `blur(${bl.toFixed(1)}px)` : 'none';
    ctx.shadowColor = 'rgba(0,0,0,0.45)'; ctx.shadowBlur = size * 0.18; ctx.shadowOffsetY = size * 0.04;
    ctx.fillStyle = color; ctx.fillText(text, 0, 0);
    ctx.restore();
  }

  // THIS: letters drop in one by one (2 frames apart) and settle, like a 3D-world creator's VIRAL
  function letters(ctx, t, t0, text, x, y, size, color, blur, left, rot) {
    ctx.save();
    if (rot) { ctx.translate(x, y); ctx.rotate(rot * Math.PI / 180); ctx.translate(-x, -y); }
    ctx.font = FA(size); ctx.textBaseline = 'alphabetic';
    const widths = [...text].map((ch) => ctx.measureText(ch).width + size * 0.02);
    let cx = left ? x : x - widths.reduce((a, b) => a + b, 0) / 2;
    [...text].forEach((ch, i) => {
      const p = C.prog(t, t0 + i * 0.067, 0.36);
      if (p > 0) {
        const dy = C.lerp(-size * 0.55, 0, C.SETTLE(p));
        const sy = 1 + 0.18 * (1 - C.easeOutCubic(Math.min(1, p * 2))) * (p < 0.5 ? 1 : -0.4);
        ctx.save(); ctx.translate(cx + widths[i] / 2, y + dy); ctx.scale(1 / Math.sqrt(sy), sy);
        ctx.globalAlpha = Math.min(1, p * 4);
        ctx.filter = blur > 0.3 ? `blur(${blur.toFixed(1)}px)` : 'none';
        ctx.shadowColor = 'rgba(60,0,8,0.55)'; ctx.shadowBlur = size * 0.12; ctx.shadowOffsetY = size * 0.03;
        ctx.fillStyle = color; ctx.textAlign = 'center'; ctx.fillText(ch, 0, 0);
        ctx.restore();
      }
      cx += widths[i];
    });
    ctx.restore();
  }


  // --- "What If..." entry variants (from the director library) ---------------------------------------------
  //  A  word-rise-stagger-deblur (ref-keynote-ui): each word 1.4 em below, blurred, rises with exponential decay, no overshoot
  //  B  char-rise-damped-spring: each letter 0.5 em below, up in 3 f, overshoots 0.17 em, settles in ~20 f, 2 f stagger
  //  C  expo-rise-word (ref-editorial): whole line rises 300 px with expo-out (0.37 s), opacity linear in 6.5 f
  // dots: one after another after "If" (rise 0.3 em + fade), same for all variants
  function whatIf(ctx, t, c) {
    const VAR = window.WHATIF || 'A';   // Nutzer 07.11.: A gewählt
    const size = 150 * c.z / Z0;
    const [cx0, cy0] = toScreen(c, 1376, CY_HOLD);   // world-anchored: rides up with the tilt; Nutzer 07.11.: exactly centred
    ctx.save();
    ctx.font = F(size); ctx.textBaseline = 'alphabetic'; ctx.textAlign = 'left';
    const wWhat = ctx.measureText('What ').width, wIf = ctx.measureText('If').width, wDot = ctx.measureText('.').width * 1.05;
    const total = wWhat + wIf + 3 * wDot;
    const x0 = cx0 - total / 2, base = cy0 + size * 0.27;      // optical centre: cap height ~0.54 em
    const po = C.easeInCubic(C.prog(t, B.claude - 0.3, 0.25));  // leaves (rise + blur) as the crane takes off
    if (po >= 1) { ctx.restore(); return; }
    const glyph = (txt, x, y, alpha, blur) => {
      if (alpha <= 0.002) return;
      ctx.globalAlpha = alpha * (1 - po);
      const bl = blur + 14 * po;
      ctx.filter = bl > 0.3 ? `blur(${bl.toFixed(1)}px)` : 'none';
      ctx.shadowColor = 'rgba(60,30,10,0.16)'; ctx.shadowBlur = size * 0.10; ctx.shadowOffsetY = size * 0.012;   // Nutzer: subtler
      ctx.fillStyle = WHITE; ctx.fillText(txt, x, y - po * size * 0.14);
    };
    const em = size;
    if (VAR === 'A') {
      [['What', x0, B.what - 0.06], ['If', x0 + wWhat, B.if - 0.06]].forEach(([w, x, t0]) => {
        const u = t - t0; if (u <= 0) return;
        const dy = 1.4 * em * (1 - C.SETTLE(Math.min(1, u / 0.55)));   // rise + 8 % overshoot, settles (ref-keynote-ui)
        const a = Math.min(1, 0.8 * Math.min(1, u / 0.023) + 0.2 * Math.min(1, u / 0.25));
        glyph(w, x, base + dy, a, 8 * Math.exp(-u / 0.06));
      });
    } else if (VAR === 'B') {
      let x = x0;
      [['What ', B.what - 0.04], ['If', B.if - 0.04]].forEach(([w, t0]) => {
        [...w].forEach((ch, i) => {
          const u = t - (t0 + i * 2 / 30);
          if (u > 0 && ch !== ' ') {
            const dy = 0.5 * em * Math.exp(-5.4 * u) * Math.cos(2 * Math.PI * 2.5 * u);   // up in 3 f, overshoot, settle
            glyph(ch, x, base + dy, Math.min(1, u / (2 / 30)), 0);
          }
          x += ctx.measureText(ch).width;
        });
      });
    } else {
      const u = t - (B.what - 0.1);
      if (u > 0) {
        const p = Math.min(1, u / 0.367), e = 1 - Math.pow(2, -10 * p);                // expo-out
        glyph('What If', x0, base + 300 * (c.z / Z0) * (1 - e), Math.min(1, u / (6.5 / 30)), 0);
      }
    }
    const dotsT = B.if + 0.3;                                    // "If" said -> . . . one after another
    for (let k = 0; k < 3; k++) {
      const u = t - (dotsT + k * 0.14); if (u <= 0) continue;
      const p = Math.min(1, u / 0.4), e = C.SETTLE(p);
      glyph('.', x0 + wWhat + wIf + k * wDot, base + 0.35 * em * (1 - e), Math.min(1, u / 0.1), 0);
    }
    ctx.restore();
  }

  function drawSet(ctx, t) {
    const c = cam(t);
    // plate
    const [px, py] = toScreen(c, 0, -EXT);
    const df = 12 * (1 - C.easeOutCubic(C.prog(t, 0, 0.7)));            // starts defocused, sharp by 0.7 s
    if (df > 0.3) ctx.filter = `blur(${df.toFixed(1)}px)`;
    ctx.drawImage(plate, px, py, PW * c.z, (PH + EXT) * c.z);
    ctx.filter = 'none';
    // screen content
    const [sx, sy] = toScreen(c, D.x, D.y);
    const on = C.easeOutCubic(C.prog(t, B.claude - 0.02, 0.2));
    drawContent(ctx, t, sx, sy, D.w * c.z, D.h * c.z, on);
    // words anchored on the set (they fly past the lens in the zoom-through)
    const fly = C.prog(t, B.zs, B.ze - B.zs), fb = 14 * C.easeInCubic(fly);
    // "What If..." IN THE CLOUDS, centred in the frame while the camera holds (Nutzer 07.11.), anchored in plate space so
    // the crane leaves it behind. Entry variant window.WHATIF (A/B/C, library animations), then the 3 dots one by one.
    whatIf(ctx, t, c);
    // then around the screen: Claude left, could right, make bottom-left, this bottom-right (red accent)
    // Nutzer 07.11.: words tilted (each a different angle, never square to the frame) and partly OVER the monitor,
    // not parked beside it (a 3D-world creator: type overlaps the bezel and the picture)
    const SZ = 112 * c.z / Z0 * Z0;
    const [lx, ly] = toScreen(c, D.x + 95, D.y + D.h * 0.30);            // Claude: right end reaches into the picture
    const [rx, ry] = toScreen(c, D.x + D.w - 40, D.y + D.h * 0.46);      // could: starts inside, runs out over the bezel
    const [blx, bly] = toScreen(c, D.x + 80, D.y + D.h + 30);            // make: sits on the bottom bezel / chin
    const [brx, bry] = toScreen(c, D.x + D.w - 150, D.y + D.h + 135);    // this: big red, over the bottom-right corner
    word(ctx, t, B.claude + 0.04, 'Claude', lx, ly, SZ, WHITE, 'right', { blur: fb, rot: -6 });
    word(ctx, t, B.could, 'could', rx, ry, SZ, WHITE, 'left', { blur: fb, rot: 4 });
    word(ctx, t, B.make, 'make', blx, bly, SZ, WHITE, 'right', { blur: fb, rot: 3 });
    letters(ctx, t, B.this - 0.04, 'this', brx, bry, 200 * c.z, RED, fb, true, -8);
  }

  // megaphone bell in the plate (measured on assets/studio 137/139/141, fraction of W/H); held after the last frame
  const BELL = [[6.633, 0.555, 0.60], [6.70, 0.51, 0.50], [6.767, 0.49, 0.47]];
  const BELL_R = 0.055;                                   // inner opening radius, fraction of W
  function bell(t) {
    if (t <= BELL[0][0]) return [BELL[0][1], BELL[0][2]];
    for (let i = 1; i < BELL.length; i++) if (t <= BELL[i][0]) {
      const k = (t - BELL[i - 1][0]) / (BELL[i][0] - BELL[i - 1][0]);
      return [C.lerp(BELL[i - 1][1], BELL[i][1], k), C.lerp(BELL[i - 1][2], BELL[i][2], k)];
    }
    const l = BELL[BELL.length - 1]; return [l[1], l[2]];
  }
  // next scene (Vox paper world, not built yet): placeholder paper surface
  function drawNext(ctx, t) { Vox.draw(ctx, t); }   // scene 2 (vox.js)

  function drawStudio(ctx, t) {
    // Nutzer 07.11. v10: camera films "Not as an editor," on the LEFT, pans right for "as a director", then flies
    // through the megaphone into the next scene when he shouts. Text lives on the plate (moves with the camera).
    // Every move: slow-fast-slow with max 2.5 % settle (L0053); starts at identity at B.ze -> no jump after the monitor.
    const kL = Math.max(0, Math.min(1, thruL(t) / L_END));          // in to the left framing = tail of the through-zoom
    const kR = CRANE_SETTLE(C.prog(t, B.as2 - 0.38, 0.8));         // pan right for "as a director"
    // Nutzer 08.11.: text simply fades in; camera only creeps minimally (+4 % over the whole line)
    // Nutzer 08.11. (5): no still frame before the megaphone - the creep does not brake to zero, it keeps accelerating
    // (ease-in) straight into the megaphone zoom (6.55) and only ends once that zoom has taken over
    let z = Math.exp(L_END * kL) * (1 + 0.04 * (1 - Math.cos(Math.PI / 2 * C.prog(t, B.ze + 0.2, 6.80 - (B.ze + 0.2)))));
    let cx = 0.5 + 0.20 * kR, cy = 0.5;
    const lim = 0.5 / z; cx = Math.max(lim, Math.min(1 - lim, cx)); cy = Math.max(lim, Math.min(1 - lim, cy));
    // zoom-through the megaphone (same mechanics as the monitor: log-zoom with ease-in ramp, centre eases onto the bell)
    // Nutzer 08.11.: like the monitor - cubic ease-in, peak speed at the moment the bell fills the frame
    const ZS = 6.55, ZE = 6.90, ZEND = 14;
    const pz = C.prog(t, ZS, ZE - ZS), e = pz ** 3, m = C.easeInOutCubic(pz);
    const [bx, by] = bell(t);
    if (pz > 0) { z = Math.exp(C.lerp(Math.log(z), Math.log(ZEND), e)); cx = C.lerp(cx, bx, m); cy = C.lerp(cy, by, m); }
    const rScr = BELL_R * W * z * C.easeOutCubic(C.prog(t, ZS + 0.02, 0.18));   // bell opening on screen, grows out of the dark centre
    const bsx = (bx - cx) * W * z + W / 2, bsy = (by - cy) * H * z + H / 2;
    if (rScr > Math.hypot(W / 2 + Math.abs(bsx - W / 2), H / 2 + Math.abs(bsy - H / 2))) { drawNext(ctx, t); return; }   // opening covers the frame      // opening covers the frame -> next scene only

    ctx.save(); ctx.translate(W / 2, H / 2); ctx.scale(z, z); ctx.translate(-cx * W, -cy * H);
    drawContent(ctx, t, 0, 0, W, H, 1);
    // soft dark pools behind the text (on the plate, so they travel with the camera)
    const pool = (x, y, r, a) => { const g = ctx.createRadialGradient(x, y, 0, x, y, r);
      g.addColorStop(0, `rgba(10,4,2,${a})`); g.addColorStop(0.55, `rgba(10,4,2,${a * 0.55})`); g.addColorStop(1, 'rgba(10,4,2,0)');
      ctx.fillStyle = g; ctx.fillRect(0, 0, W, H); };
    pool(W * 0.20, H * 0.62, W * 0.36, 0.7 * C.easeOutCubic(C.prog(t, B.not - 0.3, 0.5)));
    pool(W * 1.0, H * 0.92, W * 0.5, 0.75 * C.easeOutCubic(C.prog(t, B.as2 - 0.3, 0.5)));
    // LEFT: Not as an editor,  (left-aligned)
    const fL = C.easeInCubic(C.prog(t, B.as2 - 0.38, 0.45));     // left line leaves (fade + blur) as the camera pans away
    const lineL = (words, x, y, size, color) => {
      ctx.save(); ctx.font = F(size); const sp = ctx.measureText(' ').width; const ws = words.map(([w]) => ctx.measureText(w).width); ctx.restore();
      let px = x; words.forEach(([w, t0], i) => { riseWord(ctx, t, t0 - 0.05, w, px, y, size, color, fL); px += ws[i] + sp; });
    };
    // Nutzer 08.11.: two lines - 'Not as an' / 'editor' below
    // Nutzer 08.11.: block closer to the figure - its right edge sits just left of the chair (~0.32 W)
    ctx.save(); ctx.font = F(100); const xL = W * 0.32 - ctx.measureText('Not as an').width; ctx.restore();
    lineL([['Not', B.not], ['as', B.as1], ['an', B.an]], xL, H * 0.58, 100, WARM);
    lineL([['editor', B.editor]], xL, H * 0.58 + 100 * 1.05, 100, WARM);   // 08.11.: +25 % (no camera zoom any more)
    // RIGHT: as a / director  (right-aligned)
    const xr = W * 0.965;
    ctx.save(); ctx.font = F(80); const sp = ctx.measureText(' ').width, wa = ctx.measureText('as').width, wb = ctx.measureText('a').width; ctx.restore();
    riseWord(ctx, t, B.as2 - 0.05, 'as', xr - wa - sp - wb, H * 0.735, 80, WARM);
    riseWord(ctx, t, B.a - 0.05, 'a', xr - wb, H * 0.735, 80, WARM);
    ctx.save(); ctx.font = FA(185);
    const dw = [...'director'].reduce((acc, ch) => acc + ctx.measureText(ch).width + 185 * 0.02, 0); ctx.restore();
    letters(ctx, t, B.director - 0.04, 'director', xr - dw, H * 0.88, 185, RED, 0, true, -3);
    ctx.restore();

    // the next scene waits behind the bell: visible through the opening, scaled with the same zoom (one continuous move)
    if (pz > 0 && rScr > 2) {
      ctx.save(); ctx.beginPath(); ctx.arc(bsx, bsy, rScr, 0, Math.PI * 2); ctx.clip();
      drawNext(ctx, t);
      ctx.restore();
      // dark rim of the bell around the opening (soft), fades as it leaves the frame
      ctx.save(); ctx.globalAlpha = 0.5 * (1 - e); ctx.lineWidth = rScr * 0.18; ctx.strokeStyle = 'rgba(8,10,12,1)';
      ctx.filter = `blur(${(rScr * 0.05).toFixed(1)}px)`; ctx.beginPath(); ctx.arc(bsx, bsy, rScr * 1.05, 0, Math.PI * 2); ctx.stroke(); ctx.restore();
    }
  }

  // one word: appears almost at once 1.1 em low and slightly blurred, rises with an 8 % overshoot and settles
  function riseWord(ctx, t, t0, text, x, y, size, color, fade) {
    const u = t - t0; if (u <= 0) return;
    const dy = 1.1 * size * (1 - C.SETTLE(Math.min(1, u / 0.5)));
    ctx.save();
    ctx.font = F(size); ctx.textAlign = 'left'; ctx.textBaseline = 'alphabetic';
    const f = fade || 0;
    ctx.globalAlpha = Math.min(1, 0.8 * Math.min(1, u / 0.03) + 0.2 * Math.min(1, u / 0.25)) * (1 - f);
    const bl = 7 * Math.exp(-u / 0.06) + 12 * f; ctx.filter = bl > 0.3 ? `blur(${bl.toFixed(1)}px)` : 'none';
    ctx.shadowColor = 'rgba(0,0,0,0.35)'; ctx.shadowBlur = size * 0.12; ctx.shadowOffsetY = size * 0.02;
    ctx.fillStyle = color; ctx.fillText(text, x, y + dy);
    ctx.restore();
  }

  function frame(ctx, t) {
    if (t < B.ze) drawSet(ctx, t); else drawStudio(ctx, t);
    // shared finish: warm vignette
    const g = ctx.createRadialGradient(W / 2, H * 0.52, H * 0.35, W / 2, H / 2, H * 1.05);
    g.addColorStop(0, 'rgba(20,8,4,0)'); g.addColorStop(1, 'rgba(20,8,4,0.42)');
    ctx.fillStyle = g; ctx.fillRect(0, 0, W, H);
    // fine grain (seeded, changes every frame) - dithers the sky gradient so it does not band
    if (grain.length) { ctx.save(); ctx.globalAlpha = 0.06; ctx.globalCompositeOperation = 'overlay';
      const gi = grain[Math.floor(t * 30) % grain.length]; for (let y = 0; y < H; y += 256) for (let x = 0; x < W; x += 256) ctx.drawImage(gi, x, y);
      ctx.restore(); }
  }
  const grain = [];
  function makeGrain() {
    for (let k = 0; k < 6; k++) { const cv = document.createElement('canvas'); cv.width = cv.height = 256; const g = cv.getContext('2d');
      const d = g.createImageData(256, 256);
      for (let i = 0; i < 256 * 256; i++) { const v = Math.floor(C.hash(i * 7.13 + k * 99991.7) * 255); d.data[i*4] = d.data[i*4+1] = d.data[i*4+2] = v; d.data[i*4+3] = 255; }
      g.putImageData(d, 0, 0); grain.push(cv); }
  }

  const load = (src) => new Promise((ok, bad) => { const i = new Image(); i.onload = () => ok(i); i.onerror = () => bad(new Error('cannot load ' + src)); i.src = src; });

  Director.scene({
    async setup(env) {
      Object.assign(B, {
        what: env.beat('w000_what'), if: env.beat('w001_if'), ifEnd: env.beat('w002_claude'), claude: env.beat('w002_claude'),
        could: env.beat('w003_could'), make: env.beat('w004_make'), this: env.beat('w005_this'),
        not: env.beat('w006_not'), as1: env.beat('w007_as'), an: env.beat('w008_an'), editor: env.beat('w009_editor'), as2: env.beat('w010_as'), a: env.beat('w011_a'), director: env.beat('w012_director'),
      });
      B.zs = 0; B.ze = 1;   // Nutzer 07.11.: climax of the zoom-through much faster (was 0.74 s)          // zoom-through ends just before "not"
      makeGrain();
      if (!window.Vox) await new Promise((r) => window.addEventListener('vox-ready', r, { once: true }));
      await Vox.setup(env);
      plate = await load('assets/plate.jpg');
      EXT = plate.naturalHeight - PH;
      CY_HOLD = 190 - 0.34 * H / Z0;
      solveThru(env.beat('w006_not') - 0.12);   // bezel crossing just before "not"
      console.log('THRU zs', B.zs.toFixed(3), 'ze', B.ze.toFixed(3));                                    // sea horizon low in the frame while holding                                  // taller plate = sky outpainted on top
      const jobs = [];
      for (let i = 1; i <= STUDIO_N; i++) jobs.push(load(`assets/studio/${String(i).padStart(4, '0')}.jpg`).catch(() => null));
      studio = await Promise.all(jobs);
      off = document.createElement('canvas'); off.width = env.width; off.height = env.height; offCtx = off.getContext('2d');
    },
    draw(ctx, t, env) {
      const S = (c) => c.setTransform(env.scale, 0, 0, env.scale, 0, 0);
      // sub-frame motion blur only while the camera moves fast (zoom-through + its last frames)
      const fast = false;   // motion blur: render_mb.sh (240 fps -> tmix 4 = 180 deg shutter -> 30 fps)
      if (!fast) { S(ctx); frame(ctx, t); return; }
      const N = 8, shutter = 0.5 / env.fps;
      ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.fillStyle = '#000'; ctx.fillRect(0, 0, env.width, env.height);
      for (let k = 0; k < N; k++) {
        offCtx.setTransform(1, 0, 0, 1, 0, 0); offCtx.clearRect(0, 0, env.width, env.height);
        S(offCtx); frame(offCtx, t - shutter * (k / (N - 1) - 0.5));
        ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.globalAlpha = 1 / N; ctx.globalCompositeOperation = 'lighter';
        ctx.drawImage(off, 0, 0);
      }
      ctx.globalAlpha = 1; ctx.globalCompositeOperation = 'source-over';
    },
  });
})();
