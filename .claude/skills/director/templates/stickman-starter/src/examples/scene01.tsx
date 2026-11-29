// Example scene 1 ("golfball" story):
// "He took a hammer to a brand-new golf ball the night before the biggest match of his life."
// Shed at night, ONE light: a bare bulb hanging over the workbench. Camera = the sketch camera (3/4 from the right, eye level).
// Light + cast shadows are ray-cast per pixel from the bulb (world.ts) and multiplied over the flat cartoon colours,
// so walls, floor, bench, figure and props are all lit from the same point and every shadow falls away from it.
import React, {useLayoutEffect, useMemo, useRef} from 'react';
import {AbsoluteFill, useCurrentFrame, Easing, getRemotionEnvironment} from 'remotion';
import {Captions} from '../rig/office_caption';
import {buildStickman, drawOps, PAL, DEFAULT_POSE, type FaceKey, faceAt} from '../rig/stick';
import type {Op} from '../rig/stick_geo';
import {golferTorsoOps, capOps, shoeOps} from '../world/outfit';
import {Cam, type V, type Box, type Sphere, type Card, add, sub, mul, dot, norm, len, lerp, lerpV, cross, lightBuffer, smooth, clamp01} from '../world/world';
import {INK, type C2, path, quad, line3, boxFaces, onPlane, hash, shade} from '../world/kit';

export const GB1 = {fps: 30, w: 1080, h: 1920, frames: 180}; // VO 0-6.0 s ("life." ends 5.70 s, next line starts 6.02 s)
const IMP = 70; // first impact = onset of "ball" (2.34 s)
const HITS = [70]; // one hit; the action continues with the camera move to the calendar
const lastHit = (f: number) => { let h = -1; for (const x of HITS) if (f >= x) h = x; return h; };
const sinceHit = (f: number) => { const h = lastHit(f); return h < 0 ? 1e9 : f - h; };
const W = 1080, H = 1920;
// light buffer: full res for the render; Studio preview at half res + per-frame cache so playback runs in real time
// (the per-pixel ray cast costs ~150 ms/frame at 360x640 -> Studio only managed ~6 fps = looked like slow motion)
const PREVIEW = getRemotionEnvironment().isStudio || (typeof window !== 'undefined' && (window as any).__GB_PREVIEW);
const LW = PREVIEW ? 180 : 360, LH = PREVIEW ? 320 : 640;
const LCACHE = new Map<number, ImageData>();

// ------------------------------------------------------------------ layout (metres)
const WALL_Z = -1.5, LEFT_X = -2.05, CEIL = 2.75;
const TOP_Y = 0.9;
const HEAD: V = [0.0, 1.52, -1.12]; // figure head centre (billboard behind the bench)
const U = 0.0027; // metres per rig unit (head radius 100 -> 0.27 m)
const BALL: V = [-0.085, TOP_Y + 0.0215, -0.62];
const OLD_BALL: V = [0.4, TOP_Y + 0.0215, -0.36];
const PIVOT: V = [0.25, 2.58, -0.575];
const CORD = 0.55;

const BOXES: Box[] = [
  {id: 'floor', min: [-2.2, -0.1, -1.6], max: [2.9, 0, 3.6]},
  {id: 'wall', min: [-2.2, 0, -1.6], max: [2.9, CEIL, WALL_Z]},
  {id: 'lwall', min: [-2.15, 0, -1.6], max: [LEFT_X, CEIL, 3.6]},
  {id: 'ceil', min: [-2.2, CEIL, -1.6], max: [2.9, CEIL + 0.1, 3.6]},
  {id: 'beam', min: [LEFT_X, 2.6, -0.65], max: [2.9, CEIL, -0.5]},
  {id: 'top', min: [-0.8, 0.84, -0.95], max: [0.8, TOP_Y, -0.25]},
  ...[[-0.76, -0.69], [0.69, 0.76]].flatMap(([x0, x1], i) => [[-0.91, -0.84], [-0.36, -0.29]].map(([z0, z1], j) =>
    ({id: `leg${i}${j}`, min: [x0, 0, z0], max: [x1, 0.84, z1]} as Box))),
  {id: 'shelf', min: [-0.72, 0.16, -0.7], max: [0.72, 0.19, -0.3]},
  {id: 'toolbox', min: [-0.7, 0.19, -0.64], max: [-0.36, 0.37, -0.42]},
  {id: 'can', min: [0.44, 0.19, -0.6], max: [0.6, 0.39, -0.44]},
  {id: 'vise', min: [0.52, TOP_Y, -0.37], max: [0.7, 1.0, -0.25]},
  {id: 'pkg', min: [0.3, TOP_Y, -0.74], max: [0.5, 0.955, -0.62]},
  {id: 'lid', min: [0.3, 0.955, -0.755], max: [0.5, 1.075, -0.74]},
  {id: 'bag', min: [-1.74, 0, -1.46], max: [-1.46, 0.86, -1.2]},
];
const SPHERES: Sphere[] = [{id: 'ball', c: BALL, r: 0.0215}, {id: 'old', c: OLD_BALL, r: 0.0215}];

// ------------------------------------------------------------------ timing
// f0-36 hold up + wind up, f36-44 strike, f44 impact, f44-58 recoil, then he checks the dent (smirk)
const E = Easing.bezier(0.33, 0, 0.67, 1);
type CK = {f: number; pos: V; tg: V; ease?: (t: number) => number};
const WIDE_P: V = [1.25, 1.38, 1.45], WIDE_T: V = [0, 1.15, -0.8];
const CL_T: V = [0.07, 1.02, -0.7];
const CL_DIR = norm(sub(WIDE_P, WIDE_T));
const CAL_T: V = [0.25, 1.86, -1.5], CAL_END: V = [0.235, 1.84, -1.5];
const CIRC0 = 110, CIRC1 = 124; // red pen circles the 14 once the camera has arrived (f108) // calendar on the back wall, tomorrow (14) circled
const CAL_DIR = norm([0.7, 0.42, 1]); // from a bit above: his head/cap stays below the frame
const CAMK: CK[] = [
  {f: 0, pos: WIDE_P, tg: WIDE_T},
  {f: 44, pos: lerpV(WIDE_P, add(CL_T, mul(CL_DIR, 1.32)), 0.06), tg: lerpV(WIDE_T, CL_T, 0.06)}, // slow creep
  {f: 54, pos: add(CL_T, mul(CL_DIR, 1.32)), tg: CL_T, ease: Easing.out(Easing.cubic)}, // punch-in on "brand new" (10 f)
  {f: 96, pos: add(add(CL_T, [0, 0.01, 0]), mul(CL_DIR, 1.22)), tg: add(CL_T, [0, 0.01, 0]), ease: (x) => x}, // creep closer after the hit
  {f: 108, pos: add(CAL_T, mul(CAL_DIR, 1.05)), tg: CAL_T, ease: Easing.out(Easing.cubic)}, // "before": fast move onto the calendar behind him
  {f: 179, pos: add(CAL_END, mul(CAL_DIR, 0.72)), tg: CAL_END, ease: (x) => 1 - (1 - x) * (1 - x) * 0.15 - 0.85 * (1 - x)}, // slow push onto the 14
];
const SC_WIDE_CAM = () => new Cam(WIDE_P, WIDE_T, 50);
const camAt = (f: number) => {
  let i = 0;
  while (i < CAMK.length - 2 && f >= CAMK[i + 1].f) i++;
  const a = CAMK[i], b = CAMK[i + 1], tt = clamp01((f - a.f) / (b.f - a.f)), k = (b.ease ?? E)(tt);
  return new Cam(lerpV(a.pos, b.pos, k), lerpV(a.tg, b.tg, k), 50);
};
const bulbAt = (f: number): V => {
  // slow draught sway: ~2.3 s period, few degrees, plus a tiny shiver after the impact (the beam shakes)
  const sh = sinceHit(f), imp = sh < 1e8 ? Math.exp(-sh / 9) * Math.sin(sh * 1.9) * 0.8 : 0;
  const a = ((3.2 * Math.sin((f / 70) * Math.PI * 2 + 0.6) + imp) * Math.PI) / 180;
  const b = ((1.6 * Math.sin((f / 97) * Math.PI * 2)) * Math.PI) / 180;
  return [PIVOT[0] + CORD * Math.sin(a), PIVOT[1] - CORD * Math.cos(a) * Math.cos(b), PIVOT[2] + CORD * Math.sin(b)];
};
// hammer: angle of the handle (deg, screen, 0 = +x, -90 = up) + hand position in rig units, keyed
type HK = {f: number; hand: [number, number]; ang: number; k?: 'S' | 'L'};
const HAM: HK[] = [
  {f: 0, hand: [112, -58], ang: -100},
  {f: 34, hand: [114, -62], ang: -98},
  {f: 56, hand: [124, -92], ang: -72}, // wind-up during the punch-in: higher, head tips back over the shoulder
  {f: 62, hand: [124, -92], ang: -72},
  {f: 67, hand: [138, 36], ang: -90}, // arm pulls down BESIDE the head first (head of the hammer stays outside the face)
  {f: 68, hand: [150, 90], ang: -80}, // hammer head passes to the RIGHT of his head ...
  {f: 69, hand: [165, 170], ang: -115}, // ... and comes forward BELOW the chin, never through the face
  {f: 70, hand: [0, 0], ang: 0, k: 'S'}, // hit 1 on "ball": target filled in from the ball's screen position
  {f: 76, hand: [0, 0], ang: 0, k: 'S'},
  {f: 88, hand: [72, 176], ang: -70}, // hammer comes off, swings upright and stays low at his right side (calendar stays free)
  {f: 140, hand: [80, 168], ang: -66},
  {f: 180, hand: [76, 172], ang: -68},
];
// captions: word onsets from the VO (faster-whisper, frames @30), 1-2 words per chunk, hard cuts
const CAPS1: [number, string][] = [[0, 'He took'], [13, 'a hammer'], [29, 'to a'], [44, 'brand-new'], [62, 'golf ball'],
  [82, 'the night'], [104, 'before'], [115, 'the biggest'], [134, 'match'], [145, 'of his'], [154, 'life.'], [174, '']];
// (Audio stripped from this template: the original scene had a VO + SFX track timed to these same frames.)
const FACES: FaceKey[] = [
  {f: 0, face: 'half'},
  {f: 74, face: 'half'},
  {f: 78, face: 'smirk', dur: 5}, // on "before": he knows what he is doing
];

// ------------------------------------------------------------------ small canvas helpers
// ------------------------------------------------------------------ environment (flat colours, light comes later)
const WOOD_WALL = ['#b98457', '#b17c51', '#be8a5c', '#ad774d', '#b6825a'];
const drawWalls = (cam: Cam, ctx: C2) => {
  // ceiling + beam
  quad(cam, ctx, [[-2.2, CEIL, -1.6], [2.9, CEIL, -1.6], [2.9, CEIL, 3.6], [-2.2, CEIL, 3.6]], '#5b4030', null);
  // back wall: vertical boards 0.19 m, grain, knots, nails on two rails
  for (let i = 0; i < 26; i++) {
    const x0 = LEFT_X + i * 0.19, x1 = Math.min(x0 + 0.19, 2.9);
    if (x0 > 2.9) break;
    const z = WALL_Z;
    quad(cam, ctx, [[x0, 0, z], [x1, 0, z], [x1, CEIL, z], [x0, CEIL, z]], WOOD_WALL[i % 5], INK, 2.4);
    for (let g = 0; g < 3; g++) {
      const gx = x0 + 0.04 + 0.055 * g + hash(i * 7 + g) * 0.02, pts: V[] = [];
      for (let y = 0.05; y < CEIL; y += 0.12) pts.push([gx + Math.sin(y * 3 + i + g) * 0.008, y, z + 0.001]);
      line3(cam, ctx, pts, 'rgba(110,62,36,0.45)', 1.6);
    }
    if (hash(i * 3.3) > 0.55) {
      const ky = 0.4 + hash(i * 5.1) * 1.9, kx = x0 + 0.05 + hash(i) * 0.09;
      onPlane(cam, ctx, [kx, ky, z + 0.001], [1, 0, 0], [0, -1, 0], 0.001, (c) => {
        c.beginPath(); c.ellipse(0, 0, 11, 20, 0, 0, Math.PI * 2); c.fillStyle = 'rgba(110,62,36,0.5)'; c.fill();
        c.beginPath(); c.ellipse(0, 0, 5, 10, 0, 0, Math.PI * 2); c.fillStyle = 'rgba(80,44,28,0.6)'; c.fill();
      });
    }
  }
  // horizontal rails (nailers) with nail heads
  for (const ry of [0.62, 1.95]) {
    quad(cam, ctx, [[LEFT_X, ry, WALL_Z + 0.03], [2.9, ry, WALL_Z + 0.03], [2.9, ry + 0.09, WALL_Z + 0.03], [LEFT_X, ry + 0.09, WALL_Z + 0.03]], '#9b6740', INK, 2.4);
    quad(cam, ctx, [[LEFT_X, ry + 0.09, WALL_Z], [2.9, ry + 0.09, WALL_Z], [2.9, ry + 0.09, WALL_Z + 0.03], [LEFT_X, ry + 0.09, WALL_Z + 0.03]], '#c99567', INK, 2);
    for (let i = 0; i < 26; i++) {
      const [x, y] = cam.proj([LEFT_X + 0.095 + i * 0.19, ry + 0.045, WALL_Z + 0.031]);
      ctx.beginPath(); ctx.arc(x, y, 2.6, 0, Math.PI * 2); ctx.fillStyle = '#3d2a24'; ctx.fill();
    }
  }
  // left wall boards (run along z)
  for (let i = 0; i < 30; i++) {
    const z0 = WALL_Z + i * 0.19, z1 = z0 + 0.19;
    if (z0 > 3.6) break;
    quad(cam, ctx, [[LEFT_X, 0, z0], [LEFT_X, 0, z1], [LEFT_X, CEIL, z1], [LEFT_X, CEIL, z0]], WOOD_WALL[(i + 2) % 5], INK, 2.4);
  }
  // beam the bulb hangs from
  boxFaces(cam, ctx, {min: [LEFT_X, 2.6, -0.65], max: [2.9, CEIL, -0.5]}, {top: '#6e4a33', front: '#7c5338', side: '#6e4a33'}, 2.6);
};

const WIN = {x0: -0.94, x1: -0.5, y0: 1.62, y1: 2.12};
const drawBackWindow = (cam: Cam, ctx: C2, f: number, part: 'frame' | 'glass', L?: V) => {
  // window in the back wall: night outside (moon, stars, a fence line); the glass is NOT lit by the bulb -> drawn after the multiply
  const z = WALL_Z + 0.002, {x0, x1, y0, y1} = WIN;
  const glass: V[] = [[x0, y0, z], [x1, y0, z], [x1, y1, z], [x0, y1, z]];
  if (part === 'frame') {
    // deep reveal + sill (lit like the wall)
    quad(cam, ctx, [[x0 - 0.05, y0 - 0.05, z], [x1 + 0.05, y0 - 0.05, z], [x1 + 0.05, y1 + 0.05, z], [x0 - 0.05, y1 + 0.05, z]], '#7b4f33', INK, 3);
    boxFaces(cam, ctx, {min: [x0 - 0.08, y0 - 0.08, WALL_Z], max: [x1 + 0.08, y0 - 0.04, WALL_Z + 0.07]}, {top: '#c99567', front: '#9b6740', side: '#8a5a38'}, 2.6);
    return;
  }
  ctx.save();
  path(ctx, cam.poly(glass)); ctx.clip();
  const [ax, ay] = cam.proj([x0, y1, z]), [bx, by] = cam.proj([x1, y0, z]);
  const g = ctx.createLinearGradient(0, ay, 0, by);
  g.addColorStop(0, '#1c2342'); g.addColorStop(1, '#34406a');
  ctx.fillStyle = g; ctx.fillRect(ax - 50, ay - 50, bx - ax + 100, by - ay + 100);
  const [mx, my] = cam.proj([x0 + 0.3, y0 + 0.36, z]);
  const mg = ctx.createRadialGradient(mx, my, 4, mx, my, 80);
  mg.addColorStop(0, 'rgba(200,212,255,0.5)'); mg.addColorStop(1, 'rgba(200,212,255,0)');
  ctx.fillStyle = mg; ctx.fillRect(mx - 90, my - 90, 180, 180);
  ctx.beginPath(); ctx.arc(mx, my, 17, 0, Math.PI * 2); ctx.fillStyle = '#eef0fa'; ctx.fill();
  ctx.beginPath(); ctx.arc(mx + 6, my - 4, 14, 0, Math.PI * 2); ctx.fillStyle = 'rgba(52,64,106,0.0)'; ctx.fill();
  for (let i = 0; i < 12; i++) {
    const [sx, sy] = cam.proj([x0 + 0.03 + hash(i * 4.7) * 0.38, y0 + 0.16 + hash(i * 9.1) * 0.3, z]);
    const tw = 0.5 + 0.5 * Math.sin(f * 0.21 + i * 2.1);
    ctx.beginPath(); ctx.arc(sx, sy, 1.4 + tw, 0, Math.PI * 2); ctx.fillStyle = `rgba(230,236,255,${0.45 + 0.45 * tw})`; ctx.fill();
  }
  // dark tree line + fence posts outside
  const hz: V[] = []; for (let k = 0; k <= 12; k++) hz.push([x0 + (k / 12) * (x1 - x0), y0 + 0.1 + 0.05 * hash(k * 3.1), z]);
  const hp = hz.map((p) => cam.proj(p));
  ctx.beginPath(); ctx.moveTo(hp[0][0], hp[0][1]); hp.forEach(([x, y]) => ctx.lineTo(x, y));
  ctx.lineTo(bx + 50, by + 50); ctx.lineTo(ax - 50, by + 50); ctx.closePath(); ctx.fillStyle = '#141a2e'; ctx.fill();
  // reflection of the bulb in the glass (mirror the bulb about the wall plane, seen from the camera)
  if (L) {
    const Lm: V = [L[0], L[1], 2 * WALL_Z - L[2]];
    const d = sub(Lm, cam.p), t = (WALL_Z - cam.p[2]) / d[2], R: V = add(cam.p, mul(d, t));
    const [rx, ry] = cam.proj(R);
    const rg = ctx.createRadialGradient(rx, ry, 0, rx, ry, 46);
    rg.addColorStop(0, 'rgba(255,220,160,0.55)'); rg.addColorStop(1, 'rgba(255,220,160,0)');
    ctx.fillStyle = rg; ctx.fillRect(rx - 50, ry - 50, 100, 100);
  }
  // diagonal glass sheen
  ctx.strokeStyle = 'rgba(255,255,255,0.09)'; ctx.lineWidth = 22;
  ctx.beginPath(); ctx.moveTo(ax + 20, by); ctx.lineTo(ax + 140, ay); ctx.stroke();
  ctx.restore();
  // muntins + frame (drawn after the glass so they sit on top; colour pre-darkened like the multiplied wall)
  const xm = (x0 + x1) / 2, ym = (y0 + y1) / 2;
  line3(cam, ctx, [[xm, y0, z], [xm, y1, z]], '#3a2620', 9); line3(cam, ctx, [[x0, ym, z], [x1, ym, z]], '#3a2620', 9);
  line3(cam, ctx, [[xm, y0, z], [xm, y1, z]], '#6b4630', 5); line3(cam, ctx, [[x0, ym, z], [x1, ym, z]], '#6b4630', 5);
  line3(cam, ctx, [[x0, y0, z], [x1, y0, z], [x1, y1, z], [x0, y1, z]], INK, 4, true);
};

// shadow of a point lying `e` in front of the back wall, cast by the bulb onto the wall
const wallShadow = (P: V, L: V): V => {
  const t = (L[2] - WALL_Z) / (L[2] - P[2]);
  return [L[0] + (P[0] - L[0]) * t, L[1] + (P[1] - L[1]) * t, WALL_Z + 0.001];
};
const drawWallItems = (cam: Cam, ctx: C2, L: V, circ = 1) => {
  const z = WALL_Z + 0.004, e = 0.012;
  const items: {x0: number; x1: number; y0: number; y1: number; draw: (c: C2, w: number, h: number) => void}[] = [
    {
      // championship poster (pinned): "THE CHAMPIONSHIP · SATURDAY"
      x0: -1.44, x1: -1.02, y0: 1.04, y1: 1.6,
      draw: (c, w, h) => {
        c.fillStyle = '#efe3c6'; c.fillRect(0, 0, w, h);
        c.fillStyle = '#2f5d46'; c.fillRect(0, 0, w, h * 0.2);
        c.fillStyle = '#efe3c6'; c.font = `900 ${h * 0.085}px Arial Black, Arial`; c.textAlign = 'center';
        c.fillText('THE', w / 2, h * 0.085); c.fillText('CHAMPIONSHIP', w / 2, h * 0.175);
        // flag on a green
        c.fillStyle = '#7aa36b'; c.beginPath(); c.ellipse(w / 2, h * 0.68, w * 0.36, h * 0.07, 0, 0, Math.PI * 2); c.fill();
        c.strokeStyle = INK; c.lineWidth = 4; c.beginPath(); c.moveTo(w / 2, h * 0.68); c.lineTo(w / 2, h * 0.3); c.stroke();
        c.fillStyle = '#c8432f'; c.beginPath(); c.moveTo(w / 2, h * 0.3); c.lineTo(w / 2 + w * 0.22, h * 0.36); c.lineTo(w / 2, h * 0.42); c.fill();
        c.fillStyle = '#2f5d46'; c.font = `900 ${h * 0.075}px Arial Black, Arial`;
        c.fillText('SATURDAY', w / 2, h * 0.88);
        c.strokeStyle = INK; c.lineWidth = 4; c.strokeRect(0, 0, w, h);
        c.fillStyle = '#c8432f'; c.beginPath(); c.arc(w / 2, 10, 7, 0, Math.PI * 2); c.fill();
      },
    },
    {
      // calendar: past days crossed out, tomorrow circled in red
      x0: 0.1, x1: 0.4, y0: 1.66, y1: 2.06,
      draw: (c, w, h) => {
        c.fillStyle = '#f3ede0'; c.fillRect(0, 0, w, h);
        c.fillStyle = '#b8452f'; c.fillRect(0, 0, w, h * 0.17);
        c.fillStyle = '#f3ede0'; c.font = `900 ${h * 0.11}px Arial Black, Arial`; c.textAlign = 'center';
        c.fillText('JUNE', w / 2, h * 0.13);
        const cw = w / 7, ch = (h * 0.78) / 5;
        c.font = `700 ${ch * 0.42}px Arial`;
        for (let d = 1; d <= 30; d++) {
          const col = (d + 2) % 7, row = Math.floor((d + 2) / 7);
          const cx = col * cw + cw / 2, cy = h * 0.2 + row * ch + ch * 0.55;
          c.fillStyle = '#4a3a33'; c.fillText(String(d), cx, cy);
          if (d < 13) {
            c.strokeStyle = 'rgba(70,50,45,0.75)'; c.lineWidth = 2.4;
            c.beginPath(); c.moveTo(cx - cw * 0.32, cy - ch * 0.42); c.lineTo(cx + cw * 0.32, cy + ch * 0.12);
            c.moveTo(cx + cw * 0.32, cy - ch * 0.42); c.lineTo(cx - cw * 0.32, cy + ch * 0.12); c.stroke();
          }
          if (d === 14) {
            if (circ > 0) { // hand-drawn: starts top right, runs once around and a bit past the start (pen overshoot)
              const a0 = -Math.PI * 0.35, sw = Math.PI * 2.18 * circ;
              c.strokeStyle = '#d0342a'; c.lineWidth = 4.5; c.lineCap = 'round';
              c.beginPath(); c.ellipse(cx, cy - ch * 0.15, cw * 0.55, ch * 0.5, -0.2, a0, a0 + sw); c.stroke();
            }
          }
        }
        c.strokeStyle = INK; c.lineWidth = 4; c.strokeRect(0, 0, w, h);
        c.fillStyle = '#5a5a60'; c.beginPath(); c.arc(w / 2, 6, 5, 0, Math.PI * 2); c.fill();
      },
    },
    {
      // saw on a nail
      x0: -0.98, x1: -0.56, y0: 0.98, y1: 1.16,
      draw: (c, w, h) => {
        c.fillStyle = '#c9ccd2'; c.beginPath(); c.moveTo(w * 0.28, h * 0.15); c.lineTo(w, h * 0.45);
        for (let i = 0; i <= 14; i++) c.lineTo(w - (w * 0.72 * i) / 14, h * 0.62 + (i % 2) * 7);
        c.closePath(); c.fill(); c.strokeStyle = INK; c.lineWidth = 3; c.stroke();
        c.fillStyle = '#9a5b34'; c.beginPath(); c.roundRect(0, h * 0.02, w * 0.32, h * 0.8, 12); c.fill(); c.stroke();
        c.fillStyle = '#3a2a24'; c.beginPath(); c.roundRect(w * 0.07, h * 0.2, w * 0.15, h * 0.42, 8); c.fill();
        c.fillStyle = 'rgba(255,255,255,0.6)'; c.fillRect(w * 0.36, h * 0.27, w * 0.5, 3);
      },
    },
    {
      // wrench + coil of rope
      x0: -1.92, x1: -1.5, y0: 1.3, y1: 1.64,
      draw: (c, w, h) => {
        c.strokeStyle = INK; c.lineWidth = 3;
        c.fillStyle = '#b9bcc4'; c.beginPath(); c.roundRect(w * 0.05, h * 0.1, w * 0.1, h * 0.72, 8); c.fill(); c.stroke();
        c.beginPath(); c.arc(w * 0.1, h * 0.1, w * 0.09, 0, Math.PI * 2); c.fill(); c.stroke();
        c.fillStyle = '#26304f'; c.beginPath(); c.arc(w * 0.1, h * 0.06, w * 0.04, 0, Math.PI * 2); c.fill();
        c.lineWidth = 9;
        for (let k = 0; k < 4; k++) {
          c.strokeStyle = k % 2 ? '#b89a62' : '#a8884f';
          c.beginPath(); c.ellipse(w * 0.62, h * 0.5 + k * 3, w * 0.28 - k * 6, h * 0.36 - k * 5, 0, 0, Math.PI * 2); c.stroke();
        }
        c.lineWidth = 2.5; c.strokeStyle = INK;
        c.beginPath(); c.ellipse(w * 0.62, h * 0.5, w * 0.33, h * 0.42, 0, 0, Math.PI * 2); c.stroke();
      },
    },
  ];
  for (const it of items) {
    const corners: V[] = [[it.x0, it.y0, z + e], [it.x1, it.y0, z + e], [it.x1, it.y1, z + e], [it.x0, it.y1, z + e]];
    quad(cam, ctx, corners.map((p) => wallShadow(p, L)), 'rgba(60,30,40,0.35)', null);
  }
  for (const it of items) {
    const s = 0.001, w = (it.x1 - it.x0) / s, h = (it.y1 - it.y0) / s;
    onPlane(cam, ctx, [it.x0, it.y1, z + e], [1, 0, 0], [0, -1, 0], s, (c) => it.draw(c, w, h));
  }
};

const drawFloor = (cam: Cam, ctx: C2) => {
  // floor boards along z, staggered joints, sawdust near the bench
  for (let i = 0; i < 26; i++) {
    const x0 = LEFT_X + i * 0.2, x1 = x0 + 0.2;
    if (x0 > 2.9) break;
    const off = hash(i * 2.7) * 1.2;
    for (let z0 = WALL_Z - off; z0 < 3.6; z0 += 1.4) {
      const a = Math.max(z0, WALL_Z), b = Math.min(z0 + 1.4, 3.6);
      quad(cam, ctx, [[x0, 0, a], [x1, 0, a], [x1, 0, b], [x0, 0, b]], ['#8b5a3a', '#86563a', '#905e3e', '#83543a'][i % 4], INK, 2.2);
    }
  }
  for (let i = 0; i < 90; i++) {
    const r = 0.9 * Math.sqrt(hash(i * 1.7)), a = hash(i * 3.9) * Math.PI * 2;
    const [x, y, d] = cam.proj([0.05 + Math.cos(a) * r * 1.1, 0.002, -0.55 + Math.sin(a) * r * 0.6]);
    if (d < 0.1) continue;
    ctx.fillStyle = `rgba(232,196,140,${0.35 + 0.4 * hash(i)})`;
    ctx.fillRect(x, y, 3 + hash(i * 8) * 4, 2);
  }
};

const drawBag = (cam: Cam, ctx: C2) => {
  // patched leather golf bag leaning in the corner, three old clubs sticking out
  const c0: V = [-1.6, 0, -1.33], r = 0.13, h = 0.86, lean: V = [0.06, 0, -0.04];
  const ring = (y: number, off: V) => Array.from({length: 24}, (_, k) => {
    const a = (k / 24) * Math.PI * 2;
    return add(add(c0, off), [Math.cos(a) * r, y, Math.sin(a) * r] as V);
  });
  const bot = ring(0, [0, 0, 0]), top = ring(h, lean);
  const pts = [...bot, ...top].map((p) => cam.proj(p));
  // silhouette = hull
  const hull = (P: [number, number][]) => {
    const s = [...P].sort((a, b) => a[0] - b[0] || a[1] - b[1]);
    const cr = (o: number[], a: number[], b: number[]) => (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0]);
    const lo: [number, number][] = [], up: [number, number][] = [];
    for (const p of s) { while (lo.length > 1 && cr(lo[lo.length - 2], lo[lo.length - 1], p) <= 0) lo.pop(); lo.push(p); }
    for (const p of s.reverse()) { while (up.length > 1 && cr(up[up.length - 2], up[up.length - 1], p) <= 0) up.pop(); up.push(p); }
    return [...lo.slice(0, -1), ...up.slice(0, -1)];
  };
  // clubs behind the rim
  for (const [dx, dz, hh, hd] of [[-0.05, -0.03, 0.42, '#c9ccd2'], [0.04, 0.0, 0.36, '#8b6a4a'], [0.0, 0.05, 0.47, '#c9ccd2']] as const) {
    const a = add(add(c0, lean), [dx, h - 0.05, dz]), b = add(a, [0.03, hh, -0.02]);
    line3(cam, ctx, [a, b], INK, 7); line3(cam, ctx, [a, b], '#9aa0a8', 3.5);
    const [hx, hy] = cam.proj(b);
    ctx.fillStyle = hd; ctx.strokeStyle = INK; ctx.lineWidth = 3;
    ctx.beginPath(); ctx.roundRect(hx - 6, hy - 6, 26, 12, 5); ctx.fill(); ctx.stroke();
  }
  path(ctx, hull(pts.map((p) => [p[0], p[1]] as [number, number])));
  ctx.fillStyle = '#7a4a31'; ctx.fill(); ctx.strokeStyle = INK; ctx.lineWidth = 3; ctx.stroke();
  // top rim + band + a mismatched patch
  path(ctx, top.map((p) => { const q = cam.proj(p); return [q[0], q[1]] as [number, number]; }));
  ctx.fillStyle = '#3e2a22'; ctx.fill(); ctx.stroke();
  const band = ring(0.62, mul(lean, 0.62 / h)).map((p) => cam.proj(p));
  ctx.beginPath(); band.slice(2, 14).forEach(([x, y], i) => (i ? ctx.lineTo(x, y) : ctx.moveTo(x, y)));
  ctx.strokeStyle = '#c99567'; ctx.lineWidth = 9; ctx.stroke();
  const pc = cam.proj(add(c0, [0.08, 0.3, 0.11]));
  ctx.save(); ctx.translate(pc[0], pc[1]); ctx.rotate(-0.15);
  ctx.fillStyle = '#5f7f8a'; ctx.fillRect(-16, -14, 32, 30); ctx.strokeStyle = INK; ctx.lineWidth = 2.5; ctx.strokeRect(-16, -14, 32, 30);
  ctx.setLineDash([4, 4]); ctx.strokeStyle = '#e8dcc4'; ctx.strokeRect(-12, -10, 24, 22); ctx.setLineDash([]);
  ctx.restore();
};

// ------------------------------------------------------------------ bench (drawn in front of the figure)
const drawBench = (cam: Cam, ctx: C2) => {
  const legs = BOXES.filter((b) => b.id.startsWith('leg'));
  const byDepth = (b: Box) => -cam.cs(mul(add(b.min, b.max), 0.5))[2];
  const back = legs.filter((b) => b.max[2] < -0.6).sort((a, b) => byDepth(a) - byDepth(b));
  const front = legs.filter((b) => b.max[2] >= -0.6).sort((a, b) => byDepth(a) - byDepth(b));
  for (const b of back) boxFaces(cam, ctx, b, {top: '#a06c45', front: '#9a6640', side: '#8a5a38'});
  boxFaces(cam, ctx, BOXES.find((b) => b.id === 'shelf')!, {top: '#a87347', front: '#9a6640', side: '#8a5a38'});
  // toolbox (red, handle) and a paint can with a drip
  const tb = BOXES.find((b) => b.id === 'toolbox')!;
  boxFaces(cam, ctx, tb, {top: '#c4483a', front: '#b03c30', side: '#963228'});
  line3(cam, ctx, [[-0.62, 0.37, -0.53], [-0.62, 0.42, -0.53], [-0.44, 0.42, -0.53], [-0.44, 0.37, -0.53]], INK, 4);
  {
    const c0: V = [0.52, 0.19, -0.52], r = 0.075, h = 0.2;
    const ring = (y: number) => Array.from({length: 28}, (_, k) => { const a = (k / 28) * Math.PI * 2; return cam.proj([c0[0] + Math.cos(a) * r, c0[1] + y, c0[2] + Math.sin(a) * r]); });
    const bt = ring(0), tp = ring(h);
    const xs = [...bt, ...tp].map((p) => p[0]);
    const xl = Math.min(...xs), xr = Math.max(...xs);
    const yAt = (pts: number[][], side: 'min' | 'max') => pts.reduce((a, p) => (side === 'max' ? Math.max(a, p[1]) : Math.min(a, p[1])), side === 'max' ? -1e9 : 1e9);
    ctx.beginPath(); ctx.moveTo(xl, yAt(tp, 'max') - (yAt(tp, 'max') - yAt(tp, 'min')) / 2);
    ctx.lineTo(xl, yAt(bt, 'max') - (yAt(bt, 'max') - yAt(bt, 'min')) / 2);
    bt.filter((p) => p[1] >= (yAt(bt, 'max') + yAt(bt, 'min')) / 2).sort((a, b) => a[0] - b[0]).forEach(([x, y]) => ctx.lineTo(x, y));
    ctx.lineTo(xr, yAt(tp, 'max') - (yAt(tp, 'max') - yAt(tp, 'min')) / 2); ctx.closePath();
    ctx.fillStyle = '#5f86b0'; ctx.fill(); ctx.strokeStyle = INK; ctx.lineWidth = 3; ctx.stroke();
    path(ctx, tp.map((p) => [p[0], p[1]] as [number, number])); ctx.fillStyle = '#a3a9b2'; ctx.fill(); ctx.stroke();
    // label band + a paint drip
    ctx.fillStyle = '#e9e2d0'; const ym = (yAt(bt, 'max') + yAt(tp, 'max')) / 2;
    ctx.fillRect(xl + 2, ym - 14, xr - xl - 4, 26);
    ctx.fillStyle = '#e3b24a'; ctx.beginPath(); ctx.roundRect(xl + (xr - xl) * 0.62, yAt(tp, 'max') - 4, 8, 34, 4); ctx.fill();
  }
  for (const b of front) boxFaces(cam, ctx, b, {top: '#a06c45', front: '#a36d44', side: '#8a5a38'});
  // top: two thick planks + front edge highlight, a few nail heads, dents of earlier work
  const T = BOXES.find((b) => b.id === 'top')!;
  boxFaces(cam, ctx, T, {top: '#c08957', front: '#a86f43', side: '#94603b'}, 3.4);
  line3(cam, ctx, [[-0.8, TOP_Y + 0.001, -0.6], [0.8, TOP_Y + 0.001, -0.6]], 'rgba(70,40,30,0.8)', 2.4);
  for (let g = 0; g < 6; g++) {
    const z = -0.92 + g * 0.11 + (g > 2 ? 0.03 : 0), pts: V[] = [];
    for (let x = -0.78; x <= 0.78; x += 0.08) pts.push([x, TOP_Y + 0.001, z + Math.sin(x * 6 + g) * 0.012]);
    line3(cam, ctx, pts, 'rgba(120,70,40,0.4)', 1.6);
  }
  line3(cam, ctx, [[-0.8, 0.875, -0.249], [0.8, 0.875, -0.249]], 'rgba(255,220,170,0.35)', 2);
  for (const [x, z] of [[-0.74, -0.33], [0.74, -0.33], [-0.74, -0.87], [0.74, -0.87], [0.0, -0.3], [0.0, -0.9]]) {
    const [px, py] = cam.proj([x, TOP_Y + 0.001, z]);
    ctx.beginPath(); ctx.arc(px, py, 3, 0, Math.PI * 2); ctx.fillStyle = '#4a3a34'; ctx.fill();
  }
  // vise: cast iron body, jaw, screw handle (chrome glint)
  boxFaces(cam, ctx, BOXES.find((b) => b.id === 'vise')!, {top: '#5d6a78', front: '#4f5b68', side: '#44505c'});
  boxFaces(cam, ctx, {min: [0.54, 0.96, -0.255], max: [0.68, 1.02, -0.215]}, {top: '#6f7d8c', front: '#5d6a78', side: '#4f5b68'});
  line3(cam, ctx, [[0.61, 0.98, -0.21], [0.61, 0.98, -0.12]], INK, 7);
  line3(cam, ctx, [[0.56, 0.98, -0.12], [0.66, 0.98, -0.12]], INK, 7);
  line3(cam, ctx, [[0.61, 0.98, -0.21], [0.61, 0.98, -0.12]], '#c9ccd2', 3.5);
  line3(cam, ctx, [[0.56, 0.98, -0.12], [0.66, 0.98, -0.12]], '#c9ccd2', 3.5);
  // packaging: open box with tissue, the lid standing up behind it with the label
  const pk = BOXES.find((b) => b.id === 'pkg')!;
  const ld = BOXES.find((b) => b.id === 'lid')!;
  boxFaces(cam, ctx, ld, {top: '#f1ead8', front: '#1f4a3a', side: '#173a2d'}, 2.6);
  onPlane(cam, ctx, [ld.min[0] + 0.012, ld.max[1] - 0.012, ld.max[2] + 0.001], [1, 0, 0], [0, -1, 0], 0.0005, (c) => {
    c.fillStyle = '#e8c766'; c.font = '900 34px Arial Black, Arial'; c.textAlign = 'left';
    c.fillText('No.1', 0, 38);
    c.font = '700 22px Arial'; c.fillStyle = '#f1ead8'; c.fillText('BRAND NEW', 0, 78);
    c.fillText('· FINEST ·', 0, 108);
    c.strokeStyle = '#e8c766'; c.lineWidth = 3; c.strokeRect(-6, -2, 362, 200);
  });
  boxFaces(cam, ctx, pk, {top: '#1f4a3a', front: '#245541', side: '#1b4334'}, 2.6);
  quad(cam, ctx, [[pk.min[0] + 0.012, pk.max[1] + 0.001, pk.min[2] + 0.012], [pk.max[0] - 0.012, pk.max[1] + 0.001, pk.min[2] + 0.012],
    [pk.max[0] - 0.012, pk.max[1] + 0.001, pk.max[2] - 0.012], [pk.min[0] + 0.012, pk.max[1] + 0.001, pk.max[2] - 0.012]], '#f4efe6', INK, 2);
  // empty ball-shaped hollow in the tissue
  const hc: V = [(pk.min[0] + pk.max[0]) / 2 + 0.03, pk.max[1] + 0.002, (pk.min[2] + pk.max[2]) / 2]; // follows the box
  const [hx, hy, hd] = cam.proj(hc);
  if (hd < 0.05) return;
  const R = (cam.F * 0.024) / hd;
  ctx.beginPath(); ctx.ellipse(hx, hy, R, R * 0.45, 0, 0, Math.PI * 2); ctx.fillStyle = '#d9cfc0'; ctx.fill();
};

// ------------------------------------------------------------------ golf balls
const drawBall = (cam: Cam, ctx: C2, C: V, L: V, kind: 'new' | 'old', dent: number, glint: number) => {
  const [x, y, d] = cam.proj(C);
  if (d < 0.05) return; // behind the camera (calendar push-in)
  const R = (cam.F * 0.0215) / d;
  const l = norm(sub(L, C));
  const q = cam.proj(add(C, mul(l, 0.0215)));
  const dx = q[0] - x, dy = q[1] - y, dl = Math.hypot(dx, dy) || 1, ux = dx / dl, uy = dy / dl;
  const I = clamp01(1.6 / Math.pow(len(sub(L, C)), 2) / 1.4);
  const base = kind === 'new' ? '#fbf8f1' : '#ddd3bd', dark = kind === 'new' ? '#a99db8' : '#9b8f86';
  ctx.save();
  ctx.beginPath(); ctx.arc(x, y, R, 0, Math.PI * 2); ctx.fillStyle = dark; ctx.fill();
  ctx.clip();
  ctx.beginPath(); ctx.arc(x + ux * R * 0.28, y + uy * R * 0.28, R * 0.98, 0, Math.PI * 2); ctx.fillStyle = base; ctx.fill();
  ctx.globalAlpha = 1 - I; ctx.fillStyle = '#6d5f86'; ctx.fillRect(x - R, y - R, 2 * R, 2 * R); ctx.globalAlpha = 1;
  if (kind === 'old') {
    ctx.strokeStyle = 'rgba(90,70,60,0.8)'; ctx.lineWidth = 1.6;
    for (let i = 0; i < 7; i++) {
      const a = hash(i * 5.3) * 6.28, r = R * 0.7 * hash(i * 2.2), b = hash(i * 7.7) * 3.14, s = R * (0.2 + 0.3 * hash(i));
      ctx.beginPath(); ctx.moveTo(x + Math.cos(a) * r, y + Math.sin(a) * r); ctx.lineTo(x + Math.cos(a) * r + Math.cos(b) * s, y + Math.sin(a) * r + Math.sin(b) * s); ctx.stroke();
    }
    ctx.fillStyle = 'rgba(120,100,70,0.5)'; ctx.beginPath(); ctx.ellipse(x - R * 0.3, y + R * 0.2, R * 0.22, R * 0.14, 0.5, 0, Math.PI * 2); ctx.fill();
  }
  if (dent > 0) {
    // the first dent: a small dark crescent where the hammer hit (top, toward the camera)
    const ex = x - R * 0.05, ey = y - R * 0.45;
    ctx.globalAlpha = dent;
    ctx.beginPath(); ctx.ellipse(ex, ey, R * 0.24, R * 0.16, 0.1, 0, Math.PI * 2); ctx.fillStyle = '#9d92ad'; ctx.fill();
    ctx.beginPath(); ctx.ellipse(ex, ey + R * 0.05, R * 0.2, R * 0.1, 0.1, 0, Math.PI); ctx.strokeStyle = '#6d5f86'; ctx.lineWidth = 1.5; ctx.stroke();
    ctx.globalAlpha = 1;
  }
  ctx.restore();
  ctx.beginPath(); ctx.arc(x, y, R, 0, Math.PI * 2); ctx.strokeStyle = INK; ctx.lineWidth = 2.6; ctx.stroke();
  if (kind === 'new') {
    // specular highlight toward the bulb + a tiny mirrored bulb
    const hx = x + ux * R * 0.48, hy = y + uy * R * 0.48;
    ctx.beginPath(); ctx.ellipse(hx, hy, R * 0.2, R * 0.13, Math.atan2(uy, ux) + Math.PI / 2, 0, Math.PI * 2); ctx.fillStyle = '#ffffff'; ctx.fill();
    if (glint > 0) {
      ctx.save(); ctx.globalAlpha = glint; ctx.strokeStyle = '#fff6dc'; ctx.lineWidth = 2.4;
      const s = R * (0.9 + glint * 0.8);
      ctx.beginPath(); ctx.moveTo(hx - s, hy); ctx.lineTo(hx + s, hy); ctx.moveTo(hx, hy - s); ctx.lineTo(hx, hy + s); ctx.stroke();
      ctx.restore();
    }
  }
};

// ------------------------------------------------------------------ figure + hammer (rig units)
const ik = (sh: [number, number], hand: [number, number], l1: number, l2: number, bendSign: number): [number, number] => {
  const dx = hand[0] - sh[0], dy = hand[1] - sh[1];
  const d = Math.min(Math.hypot(dx, dy), l1 + l2 - 0.01);
  const a = Math.atan2(dy, dx), cosB = (l1 * l1 + d * d - l2 * l2) / (2 * l1 * d);
  const b = Math.acos(Math.max(-1, Math.min(1, cosB)));
  return [sh[0] + Math.cos(a + bendSign * b) * l1, sh[1] + Math.sin(a + bendSign * b) * l1];
};
// legs: sticks from the hips to shoes standing ON the floor (feet = true floor points, projected), slight knee bend
const ell = (x: number, y: number, rx: number, ry: number) => `M${x - rx} ${y}a${rx} ${ry} 0 1 0 ${2 * rx} 0a${rx} ${ry} 0 1 0 ${-2 * rx} 0Z`;
const legOps = (hipL: [number, number], hipR: [number, number], footL: [number, number], footR: [number, number], dip: number): Op[] => {
  const o: Op[] = [];
  for (const [hp, ft, s] of [[hipL, footL, -1], [hipR, footR, 1]] as const) {
    const h: [number, number] = [hp[0], hp[1] + dip];
    const Ll = (Math.hypot(ft[0] - h[0], ft[1] - 14 - h[1]) / 2) * 1.015; // almost straight legs, knees give only a little
    const kn = ik(h, [ft[0], ft[1] - 14], Ll, Ll, s > 0 ? -1 : 1);
    o.push({d: `M${h[0]} ${h[1]}L${kn[0]} ${kn[1]}L${ft[0]} ${ft[1] - 14}`, stroke: PAL.limb, sw: 11, cap: 'round'});
    o.push(...shoeOps(ft[0], ft[1], s)); // two-tone golf shoes
  }
  return o;
};
const HL = 112, HW = 10, HHL = 25;
const hammerOps = (hand: [number, number], angDeg: number, shine: number): Op[] => {
  const a = (angDeg * Math.PI) / 180, ca = Math.cos(a), sa = Math.sin(a);
  const Lh = HL, end: [number, number] = [hand[0] + ca * Lh, hand[1] + sa * Lh];
  const tail: [number, number] = [hand[0] - ca * 14, hand[1] - sa * 14];
  // head: block centred at end, long axis perpendicular to the handle (face points "forward" = -perp)
  const px = sa, py = -ca, hw = HW, hl = HHL;
  const corner = (u: number, v: number): [number, number] => [end[0] + ca * u + px * v, end[1] + sa * u + py * v];
  const head = [corner(-hw, -hl), corner(hw, -hl * 0.9), corner(hw, hl * 0.75), corner(-hw, hl)];
  const P = (pts: [number, number][]) => 'M' + pts.map((p) => p.join(' ')).join('L') + 'Z';
  const ops: Op[] = [
    {d: `M${tail[0]} ${tail[1]}L${end[0]} ${end[1]}`, stroke: INK, sw: 13, cap: 'round'},
    {d: `M${tail[0]} ${tail[1]}L${end[0]} ${end[1]}`, stroke: '#b07a48', sw: 7.5, cap: 'round'},
    {d: `M${tail[0] + px * 1.5} ${tail[1] + py * 1.5}L${end[0] + px * 1.5} ${end[1] + py * 1.5}`, stroke: '#d9a46e', sw: 2, cap: 'round'},
    {d: P(head), fill: '#7d8794', stroke: INK, sw: 4},
    // striking face (end of the long axis) + top bevel highlight
    {d: P([corner(-hw, hl), corner(hw, hl * 0.75), corner(hw * 0.7, hl * 0.62), corner(-hw * 0.7, hl * 0.86)]), fill: '#5d6672'},
    {d: `M${corner(-hw + 3, -hl + 4).join(' ')}L${corner(-hw + 3, hl - 6).join(' ')}`, stroke: '#c7cfd8', sw: 3.5, cap: 'round'},
  ];
  if (shine > 0) {
    const s = corner(-hw + 2, lerp(-hl, hl, shine));
    ops.push({d: `M${s[0] - 10} ${s[1]}L${s[0] + 10} ${s[1]}M${s[0]} ${s[1] - 10}L${s[0]} ${s[1] + 10}`, stroke: '#fff7e0', sw: 3, cap: 'round', op: Math.sin(shine * Math.PI)});
  }
  return ops;
};

const hammerAt = (f: number, strike: {hand: [number, number]; ang: number}): {hand: [number, number]; ang: number} => {
  const lift = {hand: [strike.hand[0] + 34, strike.hand[1] - 62] as [number, number], ang: -128}; // head up off the ball
  const ks = HAM.map((k) => (k.k === 'S' ? {...k, ...strike} : k.k === 'L' ? {...k, ...lift} : k));
  let i = 0;
  while (i < ks.length - 2 && f >= ks[i + 1].f) i++;
  const a = ks[i], b = ks[i + 1];
  let t = clamp01((f - a.f) / (b.f - a.f));
  t = a.f >= 67 && a.f < 70 ? t /* one-frame keys of the strike */ : a.f === 62 || a.k === 'L' ? Math.pow(t, 2) /* accelerate into the hit */ : a.k === 'S' && b.k === 'L' ? Easing.out(Easing.quad)(t) : E(t);
  // small recoil bounce right after the impact
  const sH = sinceHit(f), rec = sH < 4 ? Math.sin((sH / 4) * Math.PI) * 5 : 0;
  return {hand: [lerp(a.hand[0], b.hand[0], t), lerp(a.hand[1], b.hand[1], t) - rec], ang: lerp(a.ang, b.ang, t) - rec * 0.6};
};

const SC_WIDE = (() => { const c = SC_WIDE_CAM(); return (c.F * U) / c.proj(HEAD)[2]; })();
// ------------------------------------------------------------------ component
export const GolfScene1: React.FC = () => {
  const f = useCurrentFrame();
  const ref = useRef<HTMLCanvasElement>(null);
  const bufs = useMemo(() => {
    const mk = (w: number, h: number) => { const c = document.createElement('canvas'); c.width = w; c.height = h; return c; };
    return {light: mk(LW, LH), layer: mk(W, H), mask: mk(W, H), card: mk(700, 900)};
  }, []);

  useLayoutEffect(() => {
    const cv = ref.current;
    if (!cv) return;
    const ctx = cv.getContext('2d')!;
    const sHk = sinceHit(f), shake = sHk < 6 ? Math.sin(sHk * 2.6) * (6 - sHk) * 0.9 : 0;
    const cam = camAt(f);
    const L = bulbAt(f);

    // ---- figure placement: billboard facing the camera (horizontal), head at HEAD
    const [hx, hy, hd] = cam.proj(HEAD);
    const sc = (cam.F * U) / hd; // px per rig unit
    const toRig = (P: V): [number, number] => { const p = cam.proj(P); return [(p[0] - hx) / sc, (p[1] - hy) / sc]; };
    const ballR = toRig(BALL);
    // strike: handle almost horizontal (pointing left), the head's face comes down exactly onto the top of the ball
    const top = toRig(add(BALL, [0, 0.0215, 0]));
    const sa0 = (-172 * Math.PI) / 180, ca = Math.cos(sa0), sn = Math.sin(sa0);
    const contact: [number, number] = [top[0] - sn * HHL * 0.87, top[1] + ca * HHL * 0.87]; // end + (sa,-ca)*hl*0.87 = top
    const strike = {hand: [contact[0] - ca * HL, contact[1] - sn * HL] as [number, number], ang: -172};
    const ham = hammerAt(f, strike);
    const shL: [number, number] = [-45, 100], shR: [number, number] = [42, 100];
    const dR = Math.hypot(ham.hand[0] - shR[0], ham.hand[1] - shR[1]), lR = Math.max(70, Math.min(112, (dR / 2) * 1.06)); // nearly straight, slight bend
    const eA = ik(shR, ham.hand, lR, lR, 1), eB = ik(shR, ham.hand, lR, lR, -1);
    const armR = {sh: shR, el: eA[0] + 0.8 * eA[1] >= eB[0] + 0.8 * eB[1] ? eA : eB, hand: ham.hand}; // elbow out + down
    // holding hand: fingers on the left side of the ball, pressing it onto the bench (arms never cross)
    const holdHand: [number, number] = [ballR[0] - 26, ballR[1] - 8];
    const armL = {sh: shL, el: ik(shL, holdHand, 120, 120, 1), hand: holdHand};
    const bl = toRig(add(BALL, [0, 0.04, 0]));
    const look: [number, number] = [Math.max(-16, Math.min(16, bl[0] * 0.06)), Math.min(14, 6 + bl[1] * 0.02)];
    const face = faceAt(f, FACES);
    const pose = {...DEFAULT_POSE, armL, armR, armTh: 10.5, handR: 18, look,
      rim: {a0: 238, a1: 318, th: 0, x: 4, y: 4, r: 80}}; // the cap takes the top light now
    const shine = f >= 18 && f <= 32 ? (f - 18) / 14 : 0; // glint runs over the hammer head on "hammer" (f20)
    // outfit (outfit.ts): own torso (argyle vest, open collar), the rig's head + face, tweed cap on top
    const bodyOps = [...golferTorsoOps(), ...buildStickman({face, pose, parts: {torso: false, arms: false}}), ...capOps(look)];
    // feet on the real floor behind the bench; knees give a little at the impact
    const sD = sinceHit(f), dip = sD < 8 ? Math.sin((sD / 8) * Math.PI) * 5 : 0;
    const legs = legOps([-22, 246], [20, 246], toRig([-0.13, 0, -1.1]), toRig([0.12, 0, -1.09]), dip);
    const armsOps = buildStickman({face, pose, parts: {torso: false, head: false}});
    const hamOps = hammerOps(ham.hand, ham.ang, shine);
    const smear: Op[] = [];
    if (HITS.some((h) => f > h - (h === IMP ? 6 : 3) && f <= h)) for (const [dt, op] of [[0.35, 0.45], [0.7, 0.25], [1.05, 0.12]] as const) {
      const g = hammerAt(f - dt, strike);
      smear.push(...hammerOps(g.hand, g.ang, 0).map((o) => ({...o, op: (o.op ?? 1) * op})));
    }

    // ---- shadow card (figure + hammer arm + hammer, NOT the hand on the ball): world-plane mask
    const cc = bufs.card.getContext('2d')!;
    cc.setTransform(1, 0, 0, 1, 0, 0); cc.clearRect(0, 0, 700, 900);
    cc.setTransform(1, 0, 0, 1, 350, 400);
    drawOps(cc, legs);
    drawOps(cc, bodyOps);
    drawOps(cc, buildStickman({face, pose: {...pose, hideArm: 'L'}, parts: {torso: false, head: false}}));
    drawOps(cc, hamOps);
    const camFlat = norm([cam.p[0] - HEAD[0], 0, cam.p[2] - HEAD[2]] as V);
    const right = norm(cross([0, 1, 0], camFlat));
    const card: Card = {o: HEAD, right, up: [0, 1, 0], k: U, mask: cc.getImageData(0, 0, 700, 900).data, mw: 700, mh: 900, ox: 350, oy: 400};

    // ---- light buffer (one bulb)
    const ao = (P: V, n: V, id: string) => {
      let a = 1;
      if (id === 'floor') {
        a *= 1 - 0.35 * Math.exp(-(P[2] - WALL_Z) / 0.18) - 0.3 * Math.exp(-(P[0] - LEFT_X) / 0.18);
        if (P[0] > -0.85 && P[0] < 0.85 && P[2] > -1.0 && P[2] < -0.2) a *= 0.86;
      }
      if (id === 'wall') a *= 1 - 0.3 * Math.exp(-P[1] / 0.2) - 0.25 * Math.exp(-(CEIL - P[1]) / 0.25);
      if (id === 'lwall') a *= 1 - 0.3 * Math.exp(-P[1] / 0.2) - 0.25 * Math.exp(-(P[2] - WALL_Z) / 0.2);
      if (id === 'top') a *= 1 - 0.25 * Math.exp(-Math.abs(P[2] + 0.25) / 0.02);
      return Math.max(0.4, a);
    };
    const img = (PREVIEW && LCACHE.get(f)) || lightBuffer(cam, LW, LH, BOXES, SPHERES, [card], {
      pos: L, power: 1.7, warm: [255, 238, 210], amb: [86, 74, 116],
      bands: [[0.1, 0.42], [0.32, 0.78], [0.75, 1.0]], soft: 0.035,
    }, ao);
    if (PREVIEW) LCACHE.set(f, img);
    bufs.light.getContext('2d')!.putImageData(img, 0, 0);

    // ---- compose
    ctx.setTransform(1, 0, 0, 1, 0, 0);
    ctx.globalCompositeOperation = 'source-over';
    ctx.fillStyle = '#20182a'; ctx.fillRect(0, 0, W, H);
    ctx.save();
    ctx.translate(shake * 0.6, shake * 0.3);
    drawWalls(cam, ctx);
    drawWallItems(cam, ctx, L, Easing.inOut(Easing.quad)(clamp01((f - CIRC0) / (CIRC1 - CIRC0))));
    drawBackWindow(cam, ctx, f, 'frame');
    drawFloor(cam, ctx);
    drawBag(cam, ctx);
    ctx.restore();
    const multiplyLight = (c: C2) => {
      c.save(); c.setTransform(1, 0, 0, 1, 0, 0);
      c.globalCompositeOperation = 'multiply'; c.imageSmoothingEnabled = true; c.imageSmoothingQuality = 'high';
      c.filter = 'blur(2.5px)';
      c.drawImage(bufs.light, shake * 0.6, shake * 0.3, W, H);
      c.filter = 'none';
      c.restore();
    };
    multiplyLight(ctx);
    ctx.save(); ctx.translate(shake * 0.6, shake * 0.3); drawBackWindow(cam, ctx, f, 'glass', L); ctx.restore();
    // moonlight from the window stays cool and does not take the bulb's light: re-draw its glass glow additively
    // (the window itself is drawn before the multiply; the multiply darkens it like the wall around it)

    // figure body: lit by the bulb above/in front -> warm top, cooler lower torso (+ a bit darker toward the bench)
    const lay = bufs.layer.getContext('2d')!, msk = bufs.mask.getContext('2d')!;
    const withLayer = (draw: (c: C2) => void, tint: (c: C2) => void) => {
      lay.setTransform(1, 0, 0, 1, 0, 0); lay.globalCompositeOperation = 'source-over'; lay.clearRect(0, 0, W, H);
      msk.setTransform(1, 0, 0, 1, 0, 0); msk.globalCompositeOperation = 'source-over'; msk.clearRect(0, 0, W, H);
      draw(lay); draw(msk);
      tint(lay);
      lay.setTransform(1, 0, 0, 1, 0, 0); lay.globalCompositeOperation = 'destination-in'; lay.drawImage(bufs.mask, 0, 0);
      lay.globalCompositeOperation = 'source-over';
      ctx.drawImage(bufs.layer, 0, 0);
    };
    const rig = (c: C2, ops: Op[]) => { c.setTransform(sc, 0, 0, sc, hx + shake * 0.6, hy + shake * 0.3); drawOps(c, ops); };
    const [lx, ly] = cam.proj(L);
    const zk = sc / SC_WIDE; // tint falloff scales with the zoom
    withLayer((c) => rig(c, legs), multiplyLight);
    withLayer((c) => rig(c, bodyOps), (c) => {
      c.setTransform(1, 0, 0, 1, 0, 0); c.globalCompositeOperation = 'multiply';
      const g = c.createRadialGradient(lx, ly, 40 * zk, lx, ly, 1250 * zk);
      g.addColorStop(0, '#fff3e2'); g.addColorStop(0.42, '#f2dcc8'); g.addColorStop(1, '#8a76a4');
      c.fillStyle = g; c.fillRect(0, 0, W, H);
    });
    // bench + props on it (lit by the light buffer: its top catches the bulb, front faces fall off, cast shadows on it)
    withLayer((c) => { c.setTransform(1, 0, 0, 1, shake * 0.6, shake * 0.3); drawBench(cam, c); }, multiplyLight);
    // contact shadows of the balls + hand on the bench top are in the buffer; balls themselves:
    ctx.save(); ctx.translate(shake * 0.6, shake * 0.3);
    drawBall(cam, ctx, OLD_BALL, L, 'old', 0, 0);
    const glint = f >= 50 && f <= 64 ? Math.sin(((f - 50) / 14) * Math.PI) : 0; // "brand new": the new ball sparkles once in the close-up
    drawBall(cam, ctx, BALL, L, 'new', smooth(IMP, IMP + 3, f), glint);
    ctx.restore();
    // arms + hammer (in front of everything on the bench); slight warm tint like the body
    withLayer((c) => { rig(c, armsOps); rig(c, smear); rig(c, hamOps); }, (c) => {
      c.setTransform(1, 0, 0, 1, 0, 0); c.globalCompositeOperation = 'multiply';
      const g = c.createRadialGradient(lx, ly, 40 * zk, lx, ly, 1250 * zk);
      g.addColorStop(0, '#ffffff'); g.addColorStop(0.5, '#efe0d6'); g.addColorStop(1, '#9a88b0');
      c.fillStyle = g; c.fillRect(0, 0, W, H);
    });
    // impact: spark lines + chips + dust puff
    if (sinceHit(f) < 12) {
      const t = sinceHit(f) / 12, [bx, by, bd] = cam.proj(add(BALL, [0, 0.03, 0]));
      const ks = (cam.F * 0.0215) / bd / 17; // sizes were tuned on the wide shot (ball radius 17 px) -> scale with the zoom
      ctx.save(); ctx.translate(bx, by); ctx.scale(ks, ks); ctx.translate(-bx, -by);
      ctx.save(); ctx.globalAlpha = 1 - t; ctx.strokeStyle = '#fff2c8'; ctx.lineWidth = 5; ctx.lineCap = 'round';
      for (let i = 0; i < 7; i++) {
        const a = -Math.PI * (0.1 + 0.8 * (i / 6)), r0 = 26 + t * 30, r1 = r0 + 26 * (1 - t);
        ctx.beginPath(); ctx.moveTo(bx + Math.cos(a) * r0, by + Math.sin(a) * r0); ctx.lineTo(bx + Math.cos(a) * r1, by + Math.sin(a) * r1); ctx.stroke();
      }
      for (let i = 0; i < 10; i++) {
        const a = hash(i * 4.1) * Math.PI * 2, v = 60 + hash(i) * 90, dx = Math.cos(a) * v * t, dy = -Math.abs(Math.sin(a)) * v * t + 140 * t * t;
        ctx.fillStyle = 'rgba(235,200,150,0.9)'; ctx.fillRect(bx + dx, by + dy, 4, 3);
      }
      ctx.restore();
      ctx.restore();
    }
    // bulb: cord, socket, glass, glowing filament, glow (additive) + dust motes in its light
    const pv = cam.proj([PIVOT[0], 2.6, PIVOT[2]]);
    let bs = cam.proj(L);
    if (bs[2] < 0.05) bs = [-1e4, -1e4, 1]; // bulb behind the camera (calendar push-in): draw nothing visible
    const br = (cam.F * 0.045) / bs[2];
    ctx.save(); ctx.translate(shake * 0.6, shake * 0.3);
    ctx.strokeStyle = INK; ctx.lineWidth = 4; ctx.beginPath(); ctx.moveTo(pv[0], pv[1]); ctx.lineTo(bs[0], bs[1] - br * 1.5); ctx.stroke();
    ctx.globalCompositeOperation = 'lighter';
    for (const [rad, a] of [[br * 9, 0.16], [br * 4, 0.28], [br * 2, 0.4]] as const) {
      const g = ctx.createRadialGradient(bs[0], bs[1], 0, bs[0], bs[1], rad);
      g.addColorStop(0, `rgba(255,214,140,${a})`); g.addColorStop(1, 'rgba(255,214,140,0)');
      ctx.fillStyle = g; ctx.fillRect(bs[0] - rad, bs[1] - rad, rad * 2, rad * 2);
    }
    ctx.globalCompositeOperation = 'source-over';
    ctx.fillStyle = '#5a5f66'; ctx.strokeStyle = INK; ctx.lineWidth = 3;
    ctx.beginPath(); ctx.roundRect(bs[0] - br * 0.45, bs[1] - br * 1.55, br * 0.9, br * 0.75, 3); ctx.fill(); ctx.stroke();
    ctx.beginPath(); ctx.ellipse(bs[0], bs[1], br * 0.72, br * 0.85, 0, 0, Math.PI * 2); ctx.fillStyle = '#fff1c4'; ctx.fill(); ctx.stroke();
    ctx.strokeStyle = '#ff9a2e'; ctx.lineWidth = 2.5;
    ctx.beginPath(); ctx.moveTo(bs[0] - br * 0.25, bs[1] - br * 0.5); ctx.lineTo(bs[0] - br * 0.2, bs[1]); ctx.lineTo(bs[0] + br * 0.2, bs[1]); ctx.lineTo(bs[0] + br * 0.25, bs[1] - br * 0.5); ctx.stroke();
    ctx.fillStyle = '#ffffff'; ctx.beginPath(); ctx.ellipse(bs[0] - br * 0.32, bs[1] - br * 0.25, br * 0.12, br * 0.22, -0.3, 0, Math.PI * 2); ctx.fill();
    // dust motes drifting through the light (brighter close to the bulb)
    for (let i = 0; i < 46; i++) {
      const P: V = [-0.6 + hash(i * 1.3) * 1.5, 0.95 + ((hash(i * 2.9) * 1.4 + f * 0.0016 * (0.5 + hash(i))) % 1.4), -1.0 + hash(i * 3.7) * 1.2];
      P[0] += Math.sin(f * 0.04 + i) * 0.03;
      const [x, y, d] = cam.proj(P);
      if (d < 0.05) continue;
      const k = clamp01(0.5 / (len(sub(P, L)) ** 2)) * (0.4 + 0.6 * Math.sin(f * 0.13 + i * 1.7) ** 2);
      ctx.fillStyle = `rgba(255,236,190,${0.7 * k})`;
      ctx.beginPath(); ctx.arc(x, y, Math.max(1.2, 5 / d), 0, Math.PI * 2); ctx.fill();
    }
    ctx.restore();
    // night vignette
    const vg = ctx.createRadialGradient(W * 0.5, H * 0.42, H * 0.3, W * 0.5, H * 0.45, H * 0.75);
    vg.addColorStop(0, 'rgba(20,14,30,0)'); vg.addColorStop(1, 'rgba(20,14,30,0.55)');
    ctx.fillStyle = vg; ctx.fillRect(0, 0, W, H);
  }, [f, bufs]);

  return (
    <AbsoluteFill style={{background: '#20182a'}}>
      <canvas ref={ref} width={W} height={H} style={{width: '100%', height: '100%'}} />
      <Captions f={f} caps={CAPS1} />
    </AbsoluteFill>
  );
};
