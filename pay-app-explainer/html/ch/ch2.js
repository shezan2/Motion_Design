// Ch2: one horizontal bar = the wiring line, $0 to $100,000, always true to scale. Later it becomes the "% done" axis of the step-down graph.
export default function ({ stage, P, dur, K }) {
  const { C, E, el, svg, put, seg, spring, lerp, clamp, draw, money, text, paper } = K;
  const mix = (a, b, p) => { const h = s => [1, 3, 5].map(i => parseInt(s.slice(i, i + 2), 16)), A = h(a), B = h(b); return `rgb(${A.map((v, i) => Math.round(lerp(v, B[i], clamp(p)))).join()})`; };
  // text whose size is animated through scale. anchor: 0 left, .5 middle, 1 right ; (x,y) = anchor x, vertical centre
  const label = (s, size, o = {}) => { const d = el(stage, { left: 0, top: 0, fontSize: size, lineHeight: 1, whiteSpace: 'nowrap', fontWeight: 600, ...o }, s); d._sz = size; return d; };
  const at = (d, x, y, { a = 0, size = d._sz, o = 1, r = 0 } = {}) => { d.style.transformOrigin = '0 0'; d.style.transform = `translate(${x.toFixed(2)}px,${y.toFixed(2)}px) rotate(${r}deg) scale(${(size / d._sz).toFixed(4)}) translate(${-a * 100}%,-50%)`; d.style.opacity = o; d.style.visibility = o <= .002 ? 'hidden' : 'visible'; };
  const A = (n, o) => { for (const k in o) n.setAttribute(k, typeof o[k] === 'number' ? o[k].toFixed(2) : o[k]); };
  const show = (n, v) => n.style.visibility = v ? 'visible' : 'hidden';

  /* ---------- sheet ---------- */
  const f = K.form(stage, {}), ROW = 2, RY = 752;
  f.root.style.transformOrigin = '450px 452px'; f.root.style.overflow = 'hidden';
  const head = f.root.children[3], all = [head, ...f.rows];
  const rowBars = f.rows.map((r, i) => { const b = el(r, { left: 0, top: 10, width: K.ROWS[i][1] / 1000 * 8.4, height: 72, background: C.blueLt, transformOrigin: '0 50%' }); r.insertBefore(b, r.firstChild); return b; });
  const sumRow = el(f.root, { left: 30, top: 694, width: 840, height: 110, borderTop: `4px solid ${C.ink}` });
  el(sumRow, { left: 0, top: 30, fontSize: 46, fontWeight: 700, lineHeight: 1.1 }, 'Whole job');
  const sumN = el(sumRow, { right: 20, top: 24, fontSize: 58, fontWeight: 600, fontFamily: 'Mono', lineHeight: 1.1 }, '');
  const strip = paper(stage, { x: 0, y: 0, w: 100, h: 100 });

  const under = el(stage, { left: 0, top: 0, width: 100, height: 9, background: C.blue, transformOrigin: '100% 50%' });

  /* ---------- things that feed the bar ---------- */
  const pages = [1, 2, 3, 4, 5].map(i => { const p = paper(stage, { x: 0, y: 0, w: 132, h: 176, boxShadow: '0 2px 4px rgba(11,27,58,.10), 0 8px 24px rgba(11,27,58,.14)' });
    el(p, { left: 16, top: 16, fontSize: 48, fontWeight: 600, fontFamily: 'Mono', lineHeight: 1, color: C.blueDk }, '0' + i); [0, 1, 2].forEach(k => el(p, { left: 16, top: 88 + k * 24, width: k === 2 ? 56 : 98, height: 9, background: C.hair })); return p; });
  const jan = paper(stage, { x: 0, y: 0, w: 250, h: 236 });
  el(jan, { left: 22, top: 20, fontSize: 48, fontWeight: 600, fontFamily: 'Mono', lineHeight: 1, color: C.blue }, '06');
  el(jan, { right: 20, top: 30, fontSize: 32, fontWeight: 600, lineHeight: 1 }, 'January');
  const janS = svg(jan, `<path class=w d="M0 196H62V134H128" stroke="${C.blue}" stroke-width="7"/><rect x="128" y="92" width="96" height="112" stroke="${C.ink}" stroke-width="5" fill="#fff"/><path d="M160 126v22M192 126v22" stroke="${C.ink}" stroke-width="7"/><path d="M166 180a10 10 0 0 1 20 0z" fill="${C.ink}"/>`, 250, 236), janW = janS.querySelector('.w');
  const drum = svg(stage, `<g stroke="${C.ink}" stroke-width="5" stroke-linejoin="round">
    <path d="M10 262H250M10 290H250" stroke-width="12"/><path d="M34 268v18M130 268v18M226 268v18" stroke-width="20"/>
    <rect x="62" y="52" width="136" height="172" fill="${C.blue}"/>${[0, 1, 2, 3, 4, 5].map(i => `<path d="M62 ${74 + i * 25}L198 ${66 + i * 25}" stroke="#fff" stroke-width="4"/>`).join('')}
    <rect x="28" y="24" width="38" height="230" fill="#E8C99A"/><rect x="194" y="24" width="38" height="230" fill="#E8C99A"/>
    <path d="M47 62v154M213 62v154" stroke-width="4"/></g>`, 260, 298);
  const tag = svg(stage, `<path class=s d="M-34 8C-14 -22 10 -16 32 20" stroke="${C.ink}" stroke-width="4"/><path d="M0 30L32 2H222V126H0Z" fill="${C.amberLt}" stroke="${C.ink}" stroke-width="5" stroke-linejoin="round"/><circle cx="32" cy="30" r="7" fill="${C.ink}"/>`, 230, 130);
  el(tag, { left: 54, top: 20, fontSize: 36, fontWeight: 600, lineHeight: 1.16, whiteSpace: 'nowrap' }, 'Not<br>installed');

  /* ---------- graph (behind the bar) + bar ---------- */
  const G = svg(stage, `<path class=area fill="${C.amberLt}"/><path class=half stroke="${C.ink}" stroke-width="4" stroke-dasharray="4 14" stroke-linecap="round"/><path class=line stroke="${C.amber}" stroke-width="12" stroke-linejoin="miter"/><path class=mark stroke="${C.blue}" stroke-width="8"/><circle class=dot r="18" fill="#fff" stroke="${C.blue}" stroke-width="8"/>`);
  const g = s => G.querySelector('.' + s);
  const B = svg(stage, `<defs><pattern id="c2h" width="16" height="16" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><rect width="16" height="16" fill="#fff"/><rect width="8" height="16" fill="${C.blue}"/></pattern></defs>
    <rect class=bg fill="${C.blueLt}"/><rect class=f1 /><rect class=f2 fill="${C.blue}"/><rect class=f3 fill="url(#c2h)"/><rect class=f4 fill="${C.blue}"/><rect class=F fill="${C.blue}"/>
    <rect class=n1 stroke="${C.blue}" stroke-width="4" stroke-dasharray="12 10"/><rect class=ol stroke="${C.blue}" stroke-width="5"/><path class=tk stroke="${C.blue}" stroke-width="4"/><path class=ld stroke="${C.ink}" stroke-width="4"/>`);
  const b = s => B.querySelector('.' + s);

  /* ---------- GC drawer ---------- */
  const TY = 980, REST = 812, SH = 280;
  const tB = svg(stage, `<path d="M128 ${TY}V912H952V${TY}" fill="${C.navy}" stroke="${C.ink}" stroke-width="5"/>`);
  const SL = svg(stage, `<rect class=am fill="${C.amber}"/><rect class=rd fill="${C.red}"/><path class=cut stroke="${C.ink}" stroke-width="5" stroke-dasharray="14 10"/><path class=br stroke-width="5" stroke="${C.ink}"/>`);
  const sl = s => SL.querySelector('.' + s);
  const tF = svg(stage, `<rect x="92" y="${TY}" width="896" height="240" fill="#fff" stroke="${C.ink}" stroke-width="5"/><rect x="440" y="1164" width="200" height="22" fill="${C.ink}"/>`);
  const tName = el(tF, { left: 92, top: TY + 32, width: 896, textAlign: 'center', fontSize: 58, fontWeight: 700, lineHeight: 1.1 }, 'Held by the GC');
  const tUntil = el(tF, { left: 92, top: TY + 108, width: 896, textAlign: 'center', fontSize: 40, fontWeight: 500, lineHeight: 1.2, color: C.ink2 }, 'until the job is finished');
  const lock = svg(stage, `<path d="M548 ${TY}V772H800V${TY}" stroke="${C.ink}" stroke-width="18" stroke-linejoin="miter"/>`);
  const ptr = svg(stage, `<path d="M628 704V752" stroke="${C.red}" stroke-width="6"/>`), ptrP = ptr.querySelector('path');

  /* ---------- labels ---------- */
  const M = { fontFamily: 'Mono' };
  const lName = label('03 Wiring', 64, { fontWeight: 700 }), lPrice = label('$100,000', 84, M), l0 = label('$0', 34, { ...M, color: C.ink2 });
  const am = [label('', 72, M), label('$15,000', 72, M), label('$5,000', 72, M)];
  const nm = ['Earlier months', 'This month', 'Stored'].map(s => label(s, 38, { fontWeight: 500 }));
  const rule = svg(stage, `<path d="M90 612H990" stroke="${C.ink}" stroke-width="5"/>`).querySelector('path'), plus = label('+', 72, M);
  const tot = label('$65,000', 116, { ...M, color: C.blue }), pct = label('', 104, { ...M, color: C.blue }), pctD = label('done', 48), left = label('$35,000 left', 40, { color: C.blueDk });
  const paid = label('Paid now', 52, { color: C.ink }), notyet = label('Not yet', 52);
  const r10 = label('10%', 120, M), r5 = label('5%', 120, M), h10 = label('held back', 40, { fontWeight: 500 }), h5 = label('held back', 40, { fontWeight: 500 });
  const a0 = label('0% done', 36, { fontWeight: 500 }), aH = label('Half', 36, { fontWeight: 700 }), a1 = label('100%', 36, { fontWeight: 500 }), m65 = label('65%', 84, { ...M, color: C.blue });
  const held = label('', 116, M), stuck = label('$3,250 stuck', 66, { color: C.red, fontWeight: 700 });

  /* ---------- timing ---------- */
  const [p0, p1, p2, p3, p4, p5, p6, p7, p8, p9, p10] = P;
  const cut7 = p7 + .5, z9 = p9 + 1.1, cut9 = p9 + 1.72, cut10 = p10 + .5;
  const step = p8 + 3.3, L0 = p8 + .42;
  // bar states [x of $0, px per $1000, y, h]
  const sRow = [120, 8.4, 716, 72], sA = [90, 9, 760, 240], sB = [760 - 65 * 27, 27, 300, SH], sC = [90, 9, 930, 72];
  const moves = [[p2 - .12, .55, sA], [p6 - .05, .75, sB], [p8 - .05, .7, sC], [z9, .62, sB]];
  const state = t => { let s = sRow; for (const [a, d, to] of moves) { const k = seg(t, a, d, E.io); s = s.map((v, i) => lerp(v, to[i], k)); } return s; };
  const pop = (t, a, r = .45) => spring(t, a, r);
  const gone = (t, a, d = .22) => 1 - seg(t, a, d, E.in);

  function frame(t) {
    /* P0-P1 sheet */
    const push = seg(t, p0, .75, E.io) - seg(t, p1 - .08, .6, E.io), lift = spring(t, p0 + .5, .5) * (1 - seg(t, p1 - .08, .5, E.io));
    const slow = 1 + .012 * seg(t, p0 + .9, 2.4, E.io) * (1 - seg(t, p1 - .08, .5, E.io));
    const s = 1 + .12 * push, ty = 18 * push, lst = seg(t, p1 - .02, .6, E.io), ex = seg(t, p2 - .3, .32, E.in);
    put(f.root, { y: ty, x: -1120 * ex, s }); show(f.root, ex < 1);
    f.root.style.height = f.h + 108 * seg(t, p1 + .1, .5) + 'px';
    all.forEach((r, i) => { const h = i === 0, me = i === ROW + 1;
      put(r.c0, { s: lerp(1, h ? 1.5 : 1.7, lst), x: h ? 0 : 14 * lst, origin: '0 50%' }); put(r.c1, { s: lerp(1, h ? 1.5 : 1.9, lst), x: (h ? 432 : 418) * lst, origin: '100% 50%' });
      if (!h) text(r.c1, (lst > .4 ? '$' : '') + K.ROWS[i - 1][1].toLocaleString('en-US'));
      for (let c = 2; c < 6; c++) put(r['c' + c], { x: 260 * lst, o: 1 - seg(t, p1, .28, E.in) });
      if (me) for (let c = 0; c < 6; c++) if (t >= p0 + .5) show(r['c' + c], false);
      if (i === ROW || i === ROW + 2) r.style.opacity = 1 - clamp(lift * 1.4); });
    const ba = i => p1 + .45 + i * .24; let acc = 0;
    rowBars.forEach((d, i) => { const k = seg(t, ba(i), .45); acc += K.ROWS[i][1] * k; d.style.transform = `scaleX(${i === ROW ? 0 : k})`; });
    text(sumN, money(acc));
    /* wiring strip */
    const up = lift * slow, sw = lerp(840 * s, 900, lift) * slow, sh = lerp(92 * s, 230, lift) * slow, cy = RY + ty - 6 * lift;
    css(strip, { left: 540 - sw / 2, top: cy - sh / 2, width: sw, height: sh, boxShadow: `0 ${34 * up}px ${70 * up}px rgba(11,27,58,${.26 * clamp(up)})` }); show(strip, t >= p0 + .5 && t < p2 - .3);
    const uk = seg(t, p0 + 2.05, .45, E.io) * gone(t, p1 - .15, .15); css(under, { left: 540 + sw / 2 - 44 - 376, top: cy + 52, width: 376 }); put(under, { sx: uk }); show(under, uk > 0);
    /* bar */
    const [X0, pk, by, bh] = state(t), x = v => X0 + v * pk, seen = seg(t, ba(ROW), .45), end = x(100);
    A(b('bg'), { x: X0, y: by, width: 100 * pk * seen, height: bh });
    A(b('ol'), { x: X0, y: by, width: 100 * pk, height: bh, 'stroke-dasharray': 200 * pk + 2 * bh, 'stroke-dashoffset': (200 * pk + 2 * bh) * (1 - seg(t, p1 + 2.1, .6, E.io)) }); show(b('ol'), t > p1 + 2.1);
    b('tk').setAttribute('d', Array.from({ length: 21 }, (_, i) => `M${x(i * 5).toFixed(1)} ${by + bh}v${((i % 2 ? 10 : 20) * seg(t, p2 + .3 + i * .015, .3)).toFixed(1)}`).join(''));
    const v1 = [0, 1, 2, 3, 4].reduce((a, i) => a + 9 * seg(t, p2 + .74 + i * .15, .26), 0), v2 = 15 * seg(t, p3 + .8, .45), v3 = 5 * seg(t, p4 + .42, .4), mg = seg(t, p5 + .1, .4, E.io);
    const solo = t >= p6 - .05;
    A(b('f1'), { x: x(0), y: by, width: v1 * pk, height: bh }); b('f1').style.fill = mix(C.blueDk, C.blue, mg);
    A(b('f2'), { x: x(45), y: by, width: v2 * pk, height: bh }); A(b('f3'), { x: x(60), y: by, width: v3 * pk, height: bh }); A(b('f4'), { x: x(60), y: by + bh * (1 - mg), width: 5 * pk, height: bh * mg });
    ['f1', 'f2', 'f3', 'f4'].forEach(k => show(b(k), !solo));
    let F = t < cut7 ? 65 : 61.75;
    if (t >= p8 - .05) F = 61.75 * (1 - seg(t, p8 - .05, .6, E.io)) + 50 * seg(t, L0, step - L0, x => 1 - (1 - x) * (1 - x)) + 15 * seg(t, p9 - .02, .55, E.io);
    if (t >= cut9) F = 61.75; if (t >= cut10) F = 58.5;
    A(b('F'), { x: x(0), y: by, width: F * pk, height: bh }); show(b('F'), solo);
    const notch = (t >= cut7 && t < p8 - .05) || t >= cut9;
    A(b('n1'), { x: x(F), y: by + 4, width: (65 - F) * pk, height: bh - 8 }); show(b('n1'), notch); b('n1').style.stroke = t >= cut10 ? C.red : C.blue;

    /* P2-P4 feeders */
    const top = 760;
    pages.forEach((d, i) => { const a = spring(t, p2 + .12 + (4 - i) * .06, .42), dn = seg(t, p2 + .62 + i * .15, .26, E.in); put(d, { x: lerp(-160, 96 + i * 68, a), y: top - 190 + 200 * dn, r: (1 - a) * -8 }); show(d, t > p2 + .12 + (4 - i) * .06 && dn < 1); });
    { const a = spring(t, p3 - .02, .45), dn = seg(t, p3 + .68, .28, E.in); put(jan, { x: 437, y: lerp(120, top - 260, a) + 262 * dn, r: (1 - a) * 6 }); show(jan, t > p3 - .02 && dn < 1); draw(janW, seg(t, p3 + .15, .45, E.io)); if (t < p3 || dn >= 1) janW.style.visibility = 'hidden'; }
    { const fall = seg(t, p4 - .05, .34, E.in), sq = t > p4 + .29 ? Math.exp(-(t - p4 - .29) * 14) * .09 : 0, dn = seg(t, p5 - .05, .3, E.in);
      put(drum, { x: 522, y: lerp(-60, top - 300, fall) + 300 * dn, sx: (1 + sq) * lerp(1, .5, dn), sy: (1 - sq) * lerp(1, .75, dn), origin: '130px 296px', o: seg(t, p4 - .05, .08) }); show(drum, t > p4 - .05 && dn < 1);
      const tg = spring(t, p4 + 2, .5), to = gone(t, p5 - .18, .18); put(tag, { x: 770, y: 548, r: (1 - tg) * 50 + 4, o: t > p4 + 2 ? to : 0, origin: '-30px 8px', s: lerp(.6, 1, tg) }); }

    /* name + price follow the strip, then frame the bar */
    const toA = seg(t, p2 - .12, .55, E.io), cam = lerp(25 * s, 62, lift) * slow, out6 = gone(t, p6 - .12);
    at(lName, lerp(lerp(540 - sw / 2 + lerp(0, 44, lift) + 14 * lst, 540 - sw / 2 + 14, 0), 90, toA), lerp(cy, 300, toA), { size: lerp(lerp(cam, 42.5, lst), 64, toA), o: (t >= p0 + .5) * out6 });
    at(lPrice, lerp(lerp(lerp(540 - sw / 2 + 387 * s, 540 + sw / 2 - 44, lift), 940, lst), 990, toA), lerp(cy, 1046, toA), { a: 1, size: lerp(lerp(lerp(23 * s, 78, lift) * slow, 43.7, lst), 34, toA), o: (t >= p0 + .5) * out6 }); lPrice.style.color = mix(C.ink, C.ink2, toA);
    at(l0, 90, 1046, { o: seg(t, p2 + .3, .2) * out6 });

    /* amounts → column addition */
    text(am[0], money(v1 * 1000));
    const go = i => seg(t, p5 + .02 + i * .07, .5, E.io), sy = [392, 476, 560], sx = 930, so = gone(t, p6 - .16);
    const from = [[292, 898, 76, '#FFFFFF'], [615, 1120, 52, C.ink], [660, 1120, 52, C.ink]], inT = [p2 + .6, p3 + .9, p4 + .6];
    [0, 1, 2].forEach(i => { const k = go(i), a = spring(t, inT[i], .4), e = i === 0 ? .5 : i === 1 ? 1 : 0, W = t < inT[i] ? 0 : 1, [fx, fy, fs, fc] = from[i];
      const c1 = i === 1 ? lerp(40, 0, seg(t, p4 + .2, .35, E.io)) : 0; // "this month" makes room for "stored"
      at(am[i], lerp(fx + c1, lerp(sx - [302, 302, 259][i] * (1 - e), sx, 0), k) - 60 * 0, lerp(fy + (1 - a) * 34, sy[i], k) - 90 * (1 - so), { a: e, size: lerp(fs, 72, k), o: W * so * Math.min(1, a * 2) }); am[i].style.color = mix(fc, C.ink, k * 2);
      at(nm[i], lerp([292, 615 + c1, 660][i], 90, k), lerp([826, 1174, 1174][i] + (1 - a) * 34, sy[i], k) - 90 * (1 - so), { a: lerp([.5, 1, 0][i], 0, k), size: lerp(36, 42, k), o: W * so * Math.min(1, a * 2) }); nm[i].style.color = mix(fc, C.ink, k * 2); if (i === 0) [[am[0], 132, 319], [nm[0], 165, 255]].forEach(([d, l, w]) => d.style.clipPath = v1 < 44.9 ? `inset(-10% ${100 - 100 * clamp((x(v1) - l - 8) / w)}% -10% 0)` : 'none'); });
    const ldo = gone(t, p5 - .05, .15);
    b('ld').setAttribute('d', `M${x(52.5)} 1004V${1004 + 84 * seg(t, p3 + .9, .25)}` + (t > p4 + .5 ? `M${x(62.5)} 1004V${1004 + 84 * seg(t, p4 + .55, .25)}` : '')); b('ld').style.opacity = ldo; show(b('ld'), t > p3 + .9 && t < p5 + .1);
    draw(rule, seg(t, p5 + .5, .3, E.io) * (t < p6 - .1 ? 1 : 0)); at(plus, 590, 560, { a: .5, o: seg(t, p5 + .45, .15) * so });
    const ta = spring(t, p5 + .68, .42), t6 = seg(t, p6 - .05, .75, E.io), t8 = gone(t, p8 - .12, .2), back = seg(t, z9 + .3, .3);
    text(tot, money(65000 * seg(t, p5 + .66, .5)));
    at(tot, lerp(930, 540, t6), t > p9 ? by + bh / 2 : lerp(686 + (1 - ta) * 30, 440, t6), { a: 1, size: lerp(116, 106, t6), o: t < p9 ? (t > p5 + .66 ? 1 : 0) * t8 : back }); tot.style.color = mix(C.blue, '#FFFFFF', t < p6 - .05 ? 0 : t > p7 ? 1 : (lerp(686, 440, t6) - by) / 60 + .5);
    const pk5 = seg(t, p5 + 1.45, .6, E.io), po = (t > p5 + 1.45 ? 1 : 0) * out6; text(pct, Math.round(65 * pk5) + '%');
    const px = lerp(190, 675, pk5); at(pct, px, 1128, { a: .5, o: po }); at(pctD, px + 104, 1142, { o: seg(t, p5 + 2, .2) * out6 });
    if (t > p5 + 1.45 && t < p6 + .1) { b('ld').setAttribute('d', `M${px} 1000V1070`); b('ld').style.opacity = out6; show(b('ld'), true); }
    at(left, 832 + 40 * (1 - spring(t, p5 + 2.05, .45)), 880, { a: .5, o: seg(t, p5 + 2.05, .15) * out6 });

    /* drawer */
    const din = t < p8 + 1 ? 1 - spring(t, p6 + .35, .6, .9) : 1 - spring(t, z9 + .05, .55, .9), dout = seg(t, p8 - .2, .28, E.in) * (t < p8 + 1 ? 1 : 0), dx = 1020 * (din + dout);
    const thud = a => t > a ? 10 * Math.exp(-(t - a) * 12) * Math.cos((t - a) * 34) : 0, ty2 = thud(cut7 + .4) + thud(cut9 + .3) + thud(cut10 + .32);
    [tB, tF].forEach(d => put(d, { x: dx, y: ty2 })); show(tB, dx < 1000); show(tF, dx < 1000);
    put(tName, { y: 16 * (1 - seg(t, p7 + 1.35, .35, E.io)) }); tUntil.style.clipPath = `inset(0 ${100 - 100 * seg(t, p7 + 1.4, .6, E.io)}% 0 0)`;

    /* slices: amber = rightly held, crimson = too much */
    const fly = (t, c, d) => ({ dx: 26 * seg(t, c - .28, .24), y: lerp(by, REST, seg(t, c, d, E.in)) });
    const first = t < p8 + .3, c = first ? cut7 : cut9, fa = fly(t, c, first ? .4 : .3), k5 = seg(t, first ? p7 - .02 : p9 + .55, .25), stow = first ? 96 * seg(t, p7 + 3, .5, E.io) : 0;
    const settle = seg(t, c, .3, E.io), amx = x(61.75) + fa.dx * (1 - settle);
    A(sl('am'), { x: amx + (t > c + .5 ? dx : 0), y: t < c ? by + bh * (1 - k5) : fa.y + stow + ty2, width: 3.25 * pk, height: t < c ? bh * k5 : SH }); if (t > c + .5) sl('am').setAttribute('x', (760 - 87.75 + dx).toFixed(2));
    show(sl('am'), (t > p7 - .02 && t < p8 + .1) || t > p9 + .55);
    const fr = fly(t, cut10, .32), kr = seg(t, p10 + .02, .25), tug = a => { const u = (t - a) / .34; return u > 0 && u < 1 ? 31 * Math.sin(Math.PI * Math.min(1, u * 1.15)) ** .7 || 0 : 0; };
    const pull = tug(p10 + 2.25) + tug(p10 + 2.68) + 31 * seg(t, p10 + 3.5, .5, E.io) ;
    A(sl('rd'), { x: x(58.5), y: t < cut10 ? by + bh * (1 - kr) : fr.y + ty2 - pull, width: 3.25 * pk, height: t < cut10 ? bh * kr : SH }); show(sl('rd'), t > p10 + .02);
    const cl = seg(t, p6 + .75, .4, E.io), cx = x(61.75); sl('cut').setAttribute('d', `M${cx} ${by - 24}V${by - 24 + (bh + 48) * cl}`); show(sl('cut'), cl > 0 && t < cut7);
    const bo = gone(t, p7 - .14, .16), bl = spring(t, p6 + .95, .45), br = spring(t, p6 + 1.35, .4), by2 = 628;
    sl('br').setAttribute('d', `M${lerp(cx - 14, 90, clamp(bl))} ${by2}H${cx - 14}v-16` + (t > p6 + 1.35 ? `M${cx + 6} ${by2 - 16}v16H${lerp(cx + 6, 760, br)}v-16` : '')); show(sl('br'), t > p6 + .95 && bo > .02); sl('br').style.opacity = bo;
    at(paid, 372, 682 + 30 * (1 - bl), { a: .5, o: (t > p6 + .95 ? 1 : 0) * bo }); at(notyet, 718, 682 + 30 * (1 - br), { a: .5, o: (t > p6 + 1.35 ? 1 : 0) * bo });

    /* step graph */
    const gx = seg(t, z9 - .06, .26, E.in), y10 = 400, y5 = 665, base = by, Y = v => lerp(base, v, 1 - gx), on = t > L0 && gx < 1;
    const f1 = 50 * seg(t, L0, step - L0, x => 1 - (1 - x) * (1 - x)), fv = seg(t, step, .24, E.in), f2 = 50 * seg(t, step + .24, .7, E.io), yv = lerp(y10, y5, fv);
    g('line').setAttribute('d', `M${x(0)} ${Y(y10)}H${x(f1)}` + (fv > 0 ? `V${Y(yv)}` : '') + (f2 > 0 ? `H${x(50 + f2)}` : ''));
    g('area').setAttribute('d', `M${x(0)} ${base}V${Y(y10)}H${x(f1)}V${base}Z` + (f2 > 0 ? `M${x(50)} ${base}V${Y(y5)}H${x(50 + f2)}V${base}Z` : ''));
    const hp = seg(t, p8 + .5, .4, E.io); g('half').setAttribute('d', `M${x(50)} ${base}V${lerp(base, Y(330), hp)}`); ['line', 'area'].forEach(k => show(g(k), on)); show(g('half'), hp > 0 && gx < 1);
    const mk = seg(t, p9 + .4, .35), mo = t > p9 + .4 && gx < 1; g('mark').setAttribute('d', `M${x(65)} ${base}V${lerp(base, Y(y5), mk)}`); A(g('dot'), { cx: x(65), cy: lerp(base, Y(y5), mk) }); show(g('mark'), mo); show(g('dot'), mo);
    const ao = gone(t, z9 - .1, .2), ai = a => seg(t, a, .25) * ao;
    at(a0, 90, 1050, { o: ai(p8 + .5) }); at(aH, 540, 1050, { a: .5, o: ai(p8 + .55) }); at(a1, 990, 1050, { a: 1, o: ai(p8 + .6) });
    at(m65, x(F), 1142, { a: .5, o: (t > p9 - .02 ? 1 : 0) * ao }); text(m65, Math.round(F > 65 ? 65 : F) + '%');
    const i10 = spring(t, L0 + .5, .45), i5 = spring(t, step + .34, .42);
    at(r10, 116, 500 + 30 * (1 - i10), { o: (t > L0 + .5 ? 1 : 0) * ao * Math.min(1, i10 * 2) }); at(h10, 120, 590 + 30 * (1 - i10), { o: (t > L0 + .5 ? 1 : 0) * ao * Math.min(1, i10 * 2) });
    // the 5% travels from the graph to the drawer, then is wrongly swapped back to 10%
    const tr = seg(t, z9, .6, E.io), flip = seg(t, p10 - .02, .14, E.in), flop = spring(t, p10 + .12, .4);
    text(r5, t < p10 + .12 ? '5%' : '10%'); r5.style.color = t < p10 + .12 ? C.ink : C.red;
    at(r5, lerp(770, 110, tr), lerp(752 + 30 * (1 - i5), 732, tr), { size: lerp(120, 78, tr), o: (t > step + .34 ? 1 : 0) * Math.min(1, i5 * 2) * (t < p10 + .12 ? 1 - flip : Math.min(1, flop * 2)) }); if (t > p10 - .02) r5.style.transform += ` scale(1,${t < p10 + .12 ? 1 - flip : flop})`;
    at(h5, 774, 842, { o: seg(t, step + .5, .25) * ao });
    const hi = spring(t, cut9 + .28, .42), up10 = seg(t, cut10 + .3, .5); text(held, money(lerp(3250 * seg(t, cut9 + .26, .4), 6500, up10)));
    at(held, 108, 846 + 26 * (1 - hi), { o: t > cut9 + .28 ? 1 : 0, size: 104 }); held.style.color = mix(C.ink, C.red, up10);

    /* stuck */
    const lk = seg(t, p10 + 1.65, .26, E.in); put(lock, { y: -560 * (1 - lk) * 0 + lerp(260, 0, seg(t, p10 + 1.5, .35)) }); show(lock, t > p10 + 1.5);
    const st = spring(t, p10 + 3.05, .4); at(stuck, 628, 664 + 30 * (1 - st), { a: .5, o: t > p10 + 3.05 ? Math.min(1, st * 2) : 0 }); draw(ptrP, seg(t, p10 + 3.2, .25));
  }
  const css = K.css;
  return { frame, cues: [
    { t: p0 + .35, s: 'whoosh', g: -16, at: 'peak' }, { t: p0 + .62, s: 'swish', g: -16 },
    { t: p1 + .22, s: 'swish', g: -18, at: 'peak' }, ...[0, 1, 2, 3, 4].map(i => ({ t: p1 + .5 + i * .24, s: 'pluck', g: -18, n: i * 2 })),
    { t: p2 + .15, s: 'whoosh', g: -14, at: 'peak' }, ...[0, 2, 4].map(i => ({ t: p2 + .88 + i * .15, s: 'tap', g: -16, n: i })),
    { t: p3 + .05, s: 'swish', g: -18 }, { t: p3 + .96, s: 'press', g: -11 },
    { t: p4 + .29, s: 'kick', g: -8 }, { t: p4 + 2.05, s: 'tap', g: -16 },
    { t: p5 + .28, s: 'swish', g: -16, at: 'peak' }, { t: p5 + .72, s: 'bloom', g: -14 }, { t: p5 + 2, s: 'pluck', g: -14, n: 4 },
    { t: p6 + .32, s: 'whoosh', g: -14, at: 'peak' }, { t: p6 + 1, s: 'tap', g: -18 }, { t: p6 + 1.4, s: 'tap', g: -18, n: -3 },
    { t: p7 + .24, s: 'swish', g: -14 }, { t: cut7 + .4, s: 'press', g: -9 }, { t: p7 + 3.2, s: 'tap', g: -16, n: -5 },
    { t: p8 + .3, s: 'whoosh2', g: -14, at: 'peak' }, { t: L0 + .5, s: 'tap', g: -16 }, { t: step + .24, s: 'kick', g: -9 },
    { t: p9 + .7, s: 'pluck', g: -14, n: 4 }, { t: z9 + .31, s: 'whoosh', g: -14, at: 'peak' }, { t: cut9 + .3, s: 'press', g: -9 },
    { t: p10 + .14, s: 'tap', g: -14, n: -4 }, { t: cut10 + .32, s: 'impact', g: -8 }, { t: p10 + 1.82, s: 'press', g: -11 }, { t: p10 + 2.33, s: 'tap', g: -14, n: -6 }, { t: p10 + 2.76, s: 'tap', g: -16, n: -6 }, { t: p10 + 3.1, s: 'pluck', g: -15, n: -5 },
  ] };
}
