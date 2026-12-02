// Scene01Template.tsx — the starter scene. Copy this file per scene (Scene02.tsx, ...) and change the marked blocks.
//
// Workflow this file shows, top to bottom:
//   1. TIMING     one image per sentence; the sentence is split into 1-3 word BEATS (seconds) -> captions.
//   2. LOCATION   a few boxes in metres (y up). They are drawn flat (cartoon colours) AND ray-cast for light.
//   3. KEY LIGHT  ONE light, given as a direction vector. Every surface and every cast shadow uses it.
//   4. FIGURE     the 2D rig stands in the 3D world as a camera-facing card: head at a world point, feet ON the floor.
//                 Expression keys (faceAt), arm = shoulder/elbow/hand points measured in rig units, elbow via IK.
//   5. CAMERA     two keys, eased (ease-out), never linear. The figure is re-projected every frame (2.5D parallax).
//   6. COMPOSE    flat colours -> multiply the light buffer -> figure (tinted by the same light) -> captions.
//
// Rig units: head centre = (0,0), head radius = 100, +y DOWN. U converts rig units to metres.
// Everything is a pure function of the frame number (no Math.random, no Date) -> renders are reproducible.
import React, {useLayoutEffect, useMemo, useRef} from 'react';
import {AbsoluteFill, Easing, getRemotionEnvironment, useCurrentFrame} from 'remotion';
import {Captions, type Caps} from '../rig/office_caption';
import {buildStickman, drawOps, PAL, DEFAULT_POSE, faceAt, type FaceKey} from '../rig/stick';
import type {Op, P} from '../rig/stick_geo';
import {ellipseD} from '../rig/stick_geo';
import {Cam, type V, type Box, type Card, add, sub, mul, norm, cross, lerpV, lightBuffer, clamp01} from '../world/world';
import {INK, type C2, quad, line3, boxFaces, hash} from '../world/kit';

export const TEMPLATE = {fps: 30, w: 1080, h: 1920, frames: 180}; // 6 s
const W = TEMPLATE.w, H = TEMPLATE.h, FPS = TEMPLATE.fps;

// ================================================================== 1. TIMING (edit)
// One sentence = one image. Beats = caption chunks of 1-3 words with their onset in SECONDS (from your VO transcript).
// An empty text ends the last caption. Actions below are keyed to beats, never to hand-typed frame numbers.
const BEATS: {t: number; text: string}[] = [
  {t: 0.0, text: 'One room,'},
  {t: 0.8, text: 'one light,'},
  {t: 1.7, text: 'one idea'},
  {t: 2.5, text: 'per image.'},
  {t: 3.6, text: 'He points'},
  {t: 4.3, text: 'at the box.'},
  {t: 5.8, text: ''},
];
const fr = (s: number) => Math.round(s * FPS);
const beat = (text: string) => fr(BEATS.find((b) => b.text === text)!.t);
const CAPS: Caps = BEATS.map((b) => [fr(b.t), b.text]);

// ================================================================== 2. LOCATION (metres, y up, camera looks toward -z)
const WALL_Z = -1.2; // back wall plane
const CRATE: Box = {id: 'crate', min: [0.34, 0, 0.0], max: [0.76, 0.42, 0.42]};
const BOXES: Box[] = [
  {id: 'floor', min: [-4, -0.1, WALL_Z], max: [4, 0, 6]},
  {id: 'wall', min: [-4, 0, WALL_Z - 0.1], max: [4, 4, WALL_Z]},
  CRATE,
];

// ================================================================== 3. KEY LIGHT (one source, a direction)
// KEY_DIR = the direction the light TRAVELS (from the light toward the scene). Here: from upper left and in front,
// so the figure's shadow lands on the floor and the back wall behind him, to the right.
// The rig's head rim light sits on the upper left too, so keep the key on the left unless you also move pose.rim.
const KEY_DIR: V = norm([0.5, -0.5, -0.75]);
// lightBuffer() ray-casts from a point; a point far away along -KEY_DIR behaves like a sun (parallel shadows).
const KEY_DIST = 40, KEY_POWER = 1.05; // power ~ brightness on a surface facing the light
const KEY_POS: V = sub([0, 1, 0], mul(KEY_DIR, KEY_DIST));
const LIGHT = {
  pos: KEY_POS, power: KEY_POWER * KEY_DIST * KEY_DIST,
  warm: [255, 242, 220] as [number, number, number], // colour where fully lit
  amb: [118, 104, 150] as [number, number, number], // colour in shadow (cool, never black)
  bands: [[0.12, 0.45], [0.36, 0.8], [0.78, 1.0]] as [number, number][], // painted toon steps
  soft: 0.04,
};
// The light buffer is low-res and blurred = painted look. Studio preview uses half res + a per-frame cache.
const PREVIEW = getRemotionEnvironment().isStudio;
const LW = PREVIEW ? 180 : 360, LH = PREVIEW ? 320 : 640;
const LCACHE = new Map<number, ImageData>();

// ================================================================== 4. FIGURE
const U = 0.0027; // metres per rig unit (head radius 100 -> 0.27 m)
const HEAD: V = [-0.15, 1.45, -0.35]; // world position of the head centre
// Feet: world points ON the floor (y = 0). They are projected into rig units each frame, so they stay on the ground
// line from every camera angle. Never type foot positions in rig units.
const FOOT_L: V = [HEAD[0] - 0.12, 0, HEAD[2] + 0.02], FOOT_R: V = [HEAD[0] + 0.12, 0, HEAD[2]];
const HIP_L: P = [-22, 250], HIP_R: P = [20, 250]; // bottom of the default torso

// expression keys: face changes on a beat (dur = blend frames)
const FACES: FaceKey[] = [
  {f: 0, face: 'half'},
  {f: beat('one idea'), face: 'grin', dur: 5},
  {f: beat('at the box.') + 8, face: 'smirk', dur: 5},
];

// ARM POSE. Measure on a frame of your reference/sketch: shoulder, elbow, hand in rig units (head centre 0,0, r 100).
// Keep the shoulder fixed (DEFAULT_POSE: L [-45,100], R [42,100]); key the HAND; the elbow comes from IK with the
// measured upper-arm / forearm lengths so the arm never stretches. bend = which side the elbow goes (+1 / -1).
const SH_R: P = [42, 100], SH_L: P = [-45, 100];
const UPPER = 118, FORE = 112; // measured segment lengths (rig units)
type HandKey = {f: number; hand: P};
const HAND_R: HandKey[] = [
  {f: 0, hand: [108, 316]}, // relaxed at the side (almost straight)
  {f: beat('He points') - 2, hand: [108, 316]},
  {f: beat('He points') + 9, hand: [252, 176]}, // arm out, pointing down at the crate (snappy: 11 frames)
  {f: TEMPLATE.frames, hand: [256, 182]}, // tiny settle so the pose is never frozen
];
const HAND_L: P = [-110, 314];
const ARM_EASE = Easing.bezier(0.22, 1, 0.36, 1); // ease-out with a soft landing
const keyAt = (f: number, ks: HandKey[]): P => {
  let i = 0;
  while (i < ks.length - 2 && f >= ks[i + 1].f) i++;
  const a = ks[i], b = ks[i + 1], t = ARM_EASE(clamp01((f - a.f) / Math.max(1, b.f - a.f)));
  return [a.hand[0] + (b.hand[0] - a.hand[0]) * t, a.hand[1] + (b.hand[1] - a.hand[1]) * t];
};
// two-bone IK: elbow for shoulder sh -> hand, segment lengths l1/l2
const ik = (sh: P, hand: P, l1: number, l2: number, bend: number): P => {
  const dx = hand[0] - sh[0], dy = hand[1] - sh[1];
  const d = Math.max(1, Math.min(Math.hypot(dx, dy), l1 + l2 - 0.01));
  const cosB = Math.max(-1, Math.min(1, (l1 * l1 + d * d - l2 * l2) / (2 * l1 * d)));
  const a = Math.atan2(dy, dx), b = Math.acos(cosB);
  return [sh[0] + Math.cos(a + bend * b) * l1, sh[1] + Math.sin(a + bend * b) * l1];
};
// legs: hip -> knee (IK, knees bend a little outward) -> foot; simple dark shoe whose SOLE sits on the foot point
const legOps = (footL: P, footR: P): Op[] => {
  const o: Op[] = [];
  for (const [hp, ft, s] of [[HIP_L, footL, -1], [HIP_R, footR, 1]] as const) {
    const ankle: P = [ft[0], ft[1] - 14];
    const l = (Math.hypot(ankle[0] - hp[0], ankle[1] - hp[1]) / 2) * 1.02;
    const knee = ik(hp, ankle, l, l, s > 0 ? -1 : 1);
    o.push({d: `M${hp[0]} ${hp[1]}L${knee[0]} ${knee[1]}L${ankle[0]} ${ankle[1]}`, stroke: PAL.limb, sw: 11, cap: 'round'});
    o.push({d: ellipseD(ft[0] + s * 10, ft[1] - 11, 30, 11), fill: PAL.limb}); // bottom of the shoe = ft[1]
  }
  return o;
};

// ================================================================== 5. CAMERA (two keys, eased push-in)
const CAM_A = {pos: [0.55, 1.3, 3.7] as V, tg: [0.15, 0.95, -0.4] as V, fov: 50};
const CAM_B = {pos: [0.32, 1.36, 2.45] as V, tg: [0.16, 1.0, -0.4] as V, fov: 50}; // ends with figure + crate in frame
const CAM_EASE = Easing.out(Easing.cubic); // fast start, long slow arrival. No linear keys.
const camAt = (f: number) => {
  const t = CAM_EASE(clamp01(f / (TEMPLATE.frames - 1)));
  return new Cam(lerpV(CAM_A.pos, CAM_B.pos, t), lerpV(CAM_A.tg, CAM_B.tg, t), CAM_A.fov + (CAM_B.fov - CAM_A.fov) * t);
};

// ================================================================== flat (unlit) set dressing
const drawSet = (cam: Cam, ctx: C2) => {
  // back wall: wide painted boards + a skirting board
  const WALL = ['#d8c3a2', '#d2bc9a', '#dcc8a8', '#cfb895'];
  for (let i = 0; i < 20; i++) {
    const x0 = -4 + i * 0.4, x1 = x0 + 0.4;
    quad(cam, ctx, [[x0, 0, WALL_Z], [x1, 0, WALL_Z], [x1, 4, WALL_Z], [x0, 4, WALL_Z]], WALL[i % 4], 'rgba(56,38,43,0.5)', 2);
  }
  quad(cam, ctx, [[-4, 0, WALL_Z + 0.002], [4, 0, WALL_Z + 0.002], [4, 0.14, WALL_Z + 0.002], [-4, 0.14, WALL_Z + 0.002]], '#a98a66', INK, 2.4);
  // a picture frame on the wall (gives the push-in something to parallax against)
  quad(cam, ctx, [[-1.25, 1.35, WALL_Z + 0.01], [-0.65, 1.35, WALL_Z + 0.01], [-0.65, 1.85, WALL_Z + 0.01], [-1.25, 1.85, WALL_Z + 0.01]], '#7d5a3c', INK, 3);
  quad(cam, ctx, [[-1.19, 1.41, WALL_Z + 0.012], [-0.71, 1.41, WALL_Z + 0.012], [-0.71, 1.79, WALL_Z + 0.012], [-1.19, 1.79, WALL_Z + 0.012]], '#8fb3c4', null);
  line3(cam, ctx, [[-1.19, 1.5, WALL_Z + 0.013], [-1.0, 1.63, WALL_Z + 0.013], [-0.86, 1.54, WALL_Z + 0.013], [-0.71, 1.66, WALL_Z + 0.013]], '#5f7f5a', 6);
  // floor planks
  for (let i = 0; i < 40; i++) {
    const x0 = -4 + i * 0.2, x1 = x0 + 0.2;
    quad(cam, ctx, [[x0, 0, WALL_Z], [x1, 0, WALL_Z], [x1, 0, 6], [x0, 0, 6]], ['#a4724b', '#9c6c47', '#a8774f', '#976845'][i % 4], 'rgba(56,38,43,0.55)', 2);
  }
  for (let i = 0; i < 14; i++) { // plank joints
    const x = -2 + Math.floor(hash(i) * 20) * 0.2, z = WALL_Z + hash(i * 3.1) * 4;
    line3(cam, ctx, [[x, 0.001, z], [x + 0.2, 0.001, z]], 'rgba(56,38,43,0.5)', 2);
  }
};
const drawCrate = (cam: Cam, ctx: C2) => {
  boxFaces(cam, ctx, CRATE, {top: '#c9935c', front: '#b98450', side: '#a87546'}, 3.2);
  const {min: a, max: b} = CRATE, z = b[2] + 0.002;
  line3(cam, ctx, [[a[0], a[1] + 0.03, z], [b[0], b[1] - 0.03, z]], '#8a5a34', 7); // diagonal brace
  line3(cam, ctx, [[a[0], b[1] - 0.05, z], [b[0], b[1] - 0.05, z]], '#8a5a34', 5);
};

// ================================================================== component
export const StickTemplate: React.FC = () => {
  const f = useCurrentFrame();
  const ref = useRef<HTMLCanvasElement>(null);
  const bufs = useMemo(() => {
    const mk = (w: number, h: number) => { const c = document.createElement('canvas'); c.width = w; c.height = h; return c; };
    return {light: mk(LW, LH), layer: mk(W, H), mask: mk(W, H), card: mk(700, 1000)};
  }, []);

  useLayoutEffect(() => {
    const ctx = ref.current?.getContext('2d');
    if (!ctx) return;
    const cam = camAt(f);

    // ---- 4. figure as a camera-facing card: screen anchor + scale from the head's world position
    const [hx, hy, hd] = cam.proj(HEAD);
    const sc = (cam.F * U) / hd; // screen px per rig unit at the head's depth
    const toRig = (Pw: V): P => { const p = cam.proj(Pw); return [(p[0] - hx) / sc, (p[1] - hy) / sc]; };
    const handR = keyAt(f, HAND_R);
    const pose = {
      ...DEFAULT_POSE,
      armR: {sh: SH_R, el: ik(SH_R, handR, UPPER, FORE, -1), hand: handR},
      armL: {sh: SH_L, el: ik(SH_L, HAND_L, UPPER, FORE, 1), hand: HAND_L}, // bend sign mirrored: elbow stays outside
      look: [12 * ARM_EASE(clamp01((f - beat('He points') - 4) / 8)), 4 + 6 * ARM_EASE(clamp01((f - beat('He points') - 4) / 8))] as P, // eyes follow the point
    };
    const face = faceAt(f, FACES);
    const legs = legOps(toRig(FOOT_L), toRig(FOOT_R));
    const body = buildStickman({face, pose});

    // ---- the figure as an occluder for the light (so it casts a shadow on floor + wall)
    const cc = bufs.card.getContext('2d')!;
    cc.setTransform(1, 0, 0, 1, 0, 0); cc.clearRect(0, 0, 700, 1000);
    cc.setTransform(1, 0, 0, 1, 350, 400); // 1 px = 1 rig unit, head centre at (350,400)
    drawOps(cc, legs); drawOps(cc, body);
    const camFlat = norm([cam.p[0] - HEAD[0], 0, cam.p[2] - HEAD[2]] as V);
    const card: Card = {o: HEAD, right: norm(cross([0, 1, 0], camFlat)), up: [0, 1, 0], k: U,
      mask: cc.getImageData(0, 0, 700, 1000).data, mw: 700, mh: 1000, ox: 350, oy: 400};

    // ---- 3. light buffer: one ray cast per low-res pixel from the ONE key light (+ cheap contact darkening)
    const ao = (Pw: V, _n: V, id: string) => {
      if (id === 'floor') return 1 - 0.3 * Math.exp(-(Pw[2] - WALL_Z) / 0.15);
      if (id === 'wall') return 1 - 0.25 * Math.exp(-Pw[1] / 0.2);
      return 1;
    };
    const img = (PREVIEW && LCACHE.get(f)) || lightBuffer(cam, LW, LH, BOXES, [], [card], LIGHT, ao);
    if (PREVIEW) LCACHE.set(f, img);
    bufs.light.getContext('2d')!.putImageData(img, 0, 0);
    const multiplyLight = (c: C2) => {
      c.save(); c.setTransform(1, 0, 0, 1, 0, 0);
      c.globalCompositeOperation = 'multiply'; c.imageSmoothingEnabled = true; c.imageSmoothingQuality = 'high';
      c.filter = 'blur(2.5px)'; c.drawImage(bufs.light, 0, 0, W, H); c.filter = 'none';
      c.restore();
    };

    // ---- 6. compose: flat set -> light multiply -> lit crate -> figure
    ctx.setTransform(1, 0, 0, 1, 0, 0);
    ctx.globalCompositeOperation = 'source-over';
    ctx.fillStyle = '#2a2230'; ctx.fillRect(0, 0, W, H);
    drawSet(cam, ctx);
    multiplyLight(ctx);
    // draw a layer into an offscreen canvas, tint it, keep it only where it was drawn, put it on screen
    const lay = bufs.layer.getContext('2d')!, msk = bufs.mask.getContext('2d')!;
    const withLayer = (draw: (c: C2) => void, tint: (c: C2) => void) => {
      for (const c of [lay, msk]) { c.setTransform(1, 0, 0, 1, 0, 0); c.globalCompositeOperation = 'source-over'; c.clearRect(0, 0, W, H); draw(c); }
      tint(lay);
      lay.setTransform(1, 0, 0, 1, 0, 0); lay.globalCompositeOperation = 'destination-in'; lay.drawImage(bufs.mask, 0, 0);
      lay.globalCompositeOperation = 'source-over';
      ctx.drawImage(bufs.layer, 0, 0);
    };
    // crate: same light buffer (its lit top/left, shaded front, figure shadow on it)
    const crateDepth = cam.cs(mul(add(CRATE.min, CRATE.max), 0.5))[2];
    const drawLitCrate = () => withLayer((c) => drawCrate(cam, c), multiplyLight);
    if (crateDepth > hd) drawLitCrate(); // painter's order: farther first
    // figure: tinted by the SAME key light: a gradient along the light's screen direction (lit side warm, far side cool)
    const [lx, ly] = cam.proj(sub(HEAD, mul(KEY_DIR, 0.6))); // a point toward the light, on screen
    const dl = Math.hypot(lx - hx, ly - hy) || 1, ux = (lx - hx) / dl, uy = (ly - hy) / dl, R = 330 * sc;
    const lightTint = (c: C2) => {
      c.setTransform(1, 0, 0, 1, 0, 0); c.globalCompositeOperation = 'multiply';
      const g = c.createLinearGradient(hx + ux * R * 0.6, hy + uy * R * 0.6, hx - ux * R, hy - uy * R);
      g.addColorStop(0, '#fff6e8'); g.addColorStop(0.45, '#f1e0cf'); g.addColorStop(1, '#a796b8');
      c.fillStyle = g; c.fillRect(0, 0, W, H);
    };
    const rig = (c: C2, ops: Op[]) => { c.setTransform(sc, 0, 0, sc, hx, hy); drawOps(c, ops); };
    withLayer((c) => { rig(c, legs); rig(c, body); }, lightTint);
    if (crateDepth <= hd) drawLitCrate();

    // soft vignette keeps the eye in the centre
    const vg = ctx.createRadialGradient(W * 0.5, H * 0.45, H * 0.32, W * 0.5, H * 0.48, H * 0.78);
    vg.addColorStop(0, 'rgba(30,20,35,0)'); vg.addColorStop(1, 'rgba(30,20,35,0.45)');
    ctx.fillStyle = vg; ctx.fillRect(0, 0, W, H);
  }, [f, bufs]);

  return (
    <AbsoluteFill style={{background: '#2a2230'}}>
      <canvas ref={ref} width={W} height={H} style={{width: '100%', height: '100%'}} />
      <Captions f={f} caps={CAPS} />
    </AbsoluteFill>
  );
};
