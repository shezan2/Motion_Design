/* Example scene: two scenes joined by an approved library transition (data from project.json -> "transition").
 * Draw in LOGICAL units (1080 x 1920); `S(ctx, env)` applies the output scale. Everything is a function of t.
 * Replace the two draw functions with your own content; keep the transition call.
 */
(function () {
  const C = Curves;
  const S = (ctx, env) => ctx.setTransform(env.scale, 0, 0, env.scale, 0, 0);
  const W = 1080, H = 1920;

  function grid(ctx, t, color) {
    // slow linear creep so the frame is never dead still between moves (12 px/s)
    const off = (t * 12) % 120;
    ctx.strokeStyle = color; ctx.lineWidth = 2;
    for (let x = -120 + off; x < W + 120; x += 120) { ctx.beginPath(); ctx.moveTo(x, 0); ctx.lineTo(x, H); ctx.stroke(); }
    for (let y = -120 + off; y < H + 120; y += 120) { ctx.beginPath(); ctx.moveTo(0, y); ctx.lineTo(W, y); ctx.stroke(); }
  }

  function sceneA(ctx, t, env) {
    S(ctx, env);
    ctx.fillStyle = '#111317'; ctx.fillRect(0, 0, W, H);
    grid(ctx, t, 'rgba(255,255,255,0.05)');
    // card lands with an 8 % object overshoot (SETTLE), 0.1 s -> 0.8 s
    const p = C.prog(t, 0.0, 0.7), y = C.lerp(1300, 820, C.SETTLE(p)) - 14 * Math.max(0, t - 0.8); // land, then keep creeping
    ctx.fillStyle = '#f2f2f2';
    roundRect(ctx, 190, y, 700, 420, 36); ctx.fill();
    ctx.fillStyle = '#111317'; ctx.font = env.font(96); ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
    ctx.fillText('Scene A', W / 2, y + 210);
  }

  function sceneB(ctx, t, env) {
    S(ctx, env);
    ctx.fillStyle = '#f4f1ea'; ctx.fillRect(0, 0, W, H);
    grid(ctx, t, 'rgba(0,0,0,0.05)');
    // accent disc grows with a soft settle once the swipe has landed, then keeps creeping
    const t0 = env.beat('swipe') + env.transition.duration_s * 0.6;
    const r = 60 + 200 * C.SETTLE_SOFT(C.prog(t, t0, 0.8)) + 6 * Math.max(0, t - t0);
    ctx.fillStyle = '#ff4d2e'; ctx.beginPath(); ctx.arc(W / 2, 760, r, 0, Math.PI * 2); ctx.fill();
    ctx.fillStyle = '#111317'; ctx.font = env.font(96); ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
    const ty = C.lerp(1240, 1200, C.LAND(C.prog(t, env.beat('outro'), 0.6)));
    ctx.fillText('Scene B', W / 2, ty);
  }

  function roundRect(ctx, x, y, w, h, r) {
    ctx.beginPath(); ctx.moveTo(x + r, y); ctx.arcTo(x + w, y, x + w, y + h, r); ctx.arcTo(x + w, y + h, x, y + h, r);
    ctx.arcTo(x, y + h, x, y, r); ctx.arcTo(x, y, x + w, y, r); ctx.closePath();
  }

  Director.scene({
    draw(ctx, t, env) {
      const tl = t - env.beat('swipe');
      Transition.drawCanvas(ctx, env.transition, tl, (c) => sceneA(c, t, env), (c) => sceneB(c, t, env),
        { fps: env.fps, width: env.width, height: env.height, cache: env.cache });
      ctx.setTransform(1, 0, 0, 1, 0, 0);
    },
  });
})();
