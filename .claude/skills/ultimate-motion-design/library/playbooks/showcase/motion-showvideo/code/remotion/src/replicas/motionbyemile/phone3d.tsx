import React, {useLayoutEffect, useRef} from 'react';
import * as THREE from 'three';
import {RoomEnvironment} from 'three/examples/jsm/environments/RoomEnvironment.js';

// The phone body as a real 3D mesh (three.js), drawn with the camera pose measured in the original (PnP per frame,
// OpenCV convention: x right, y down, z into the scene, focal fl px, principal point = frame centre).
// Model space = OpenCV object space of phone3d.json: front face z = 0 (TL corner at the origin), back face z = D.
// The screen (cut-out, shading, pops) stays a CSS layer mapped onto the front face; this draws frame, sides, buttons, back.
//
// Motion blur: every shutter sample is rendered with its own pose and summed into a 2D canvas with 'lighter' at 1/K
// (premultiplied average, same maths as kit.tsx Accum).

export type BodyLook = {
  glass: number;   // 1 = frosted light glass body (start of the reveal), 0 = dark titanium frame
  sideO: number;   // opacity of side walls + buttons
  backO: number;   // opacity of the back cap (hidden while the glass is still see-through)
};
export type BodySample = {R: number[][]; t: number[]; dx: number; dy?: number; o: number; look: BodyLook};

type Rig = {renderer: THREE.WebGLRenderer; scene: THREE.Scene; cam: THREE.PerspectiveCamera; root: THREE.Group;
  side: THREE.MeshPhysicalMaterial; cap: THREE.MeshPhysicalMaterial; btn: THREE.MeshPhysicalMaterial; W: number; H: number};
let RIG: Rig | null = null;
const ZS = (globalThis as any).__ZS ?? 1;   // which way the body extends from the front face

const roundRect = (x0: number, y0: number, w: number, h: number, r: number) => {
  const s = new THREE.Shape();
  s.moveTo(x0 + r, y0);
  s.lineTo(x0 + w - r, y0); s.absarc(x0 + w - r, y0 + r, r, -Math.PI / 2, 0, false);
  s.lineTo(x0 + w, y0 + h - r); s.absarc(x0 + w - r, y0 + h - r, r, 0, Math.PI / 2, false);
  s.lineTo(x0 + r, y0 + h); s.absarc(x0 + r, y0 + h - r, r, Math.PI / 2, Math.PI, false);
  s.lineTo(x0, y0 + r); s.absarc(x0 + r, y0 + r, r, Math.PI, Math.PI * 1.5, false);
  return s;
};

const getRig = (W: number, H: number, D: number, R: number, fl: number, fw: number, fh: number): Rig => {
  if (RIG && RIG.W === fw && RIG.H === fh) return RIG;
  const canvas = document.createElement('canvas');
  canvas.width = fw; canvas.height = fh;
  const renderer = new THREE.WebGLRenderer({canvas, alpha: true, antialias: true, premultipliedAlpha: true, preserveDrawingBuffer: true});
  renderer.setPixelRatio(1);
  renderer.setSize(fw, fh, false);
  renderer.setClearColor(0x000000, 0);
  renderer.outputColorSpace = THREE.SRGBColorSpace;
  renderer.toneMapping = THREE.NoToneMapping;
  const scene = new THREE.Scene();
  const pm = new THREE.PMREMGenerator(renderer);
  scene.environment = pm.fromScene(new RoomEnvironment(), 0.04).texture;
  scene.environmentIntensity = 0.2;
  pm.dispose();
  scene.add(new THREE.HemisphereLight(0xffffff, 0x6a6a70, 0.2));
  const key = new THREE.DirectionalLight(0xffffff, 1.4);
  key.position.set(-0.4, 0.8, 1);   // three space: up-left, towards the camera
  scene.add(key);
  // vertical fov from the focal length; three camera looks down -z with y up
  const cam = new THREE.PerspectiveCamera((2 * Math.atan(fh / 2 / fl) * 180) / Math.PI, fw / fh, 5, 50000);

  // body: rounded slab with a soft bevel on both edges; shape inset by the bevel so the outer size is exactly W x H x D
  const bv = 7;
  const geo = new THREE.ExtrudeGeometry(roundRect(bv, bv, W - 2 * bv, H - 2 * bv, R - bv), {
    depth: D - 2 * bv, bevelEnabled: true, bevelThickness: bv, bevelSize: bv, bevelSegments: 5, curveSegments: 32,
  });
  geo.translate(0, 0, ZS > 0 ? bv : bv - D);
  const cap = new THREE.MeshPhysicalMaterial({color: 0x0d0e10, metalness: 0.2, roughness: 0.5, transparent: true});
  const side = new THREE.MeshPhysicalMaterial({color: 0x1c1d21, metalness: 0.85, roughness: 0.32, clearcoat: 0.6, transparent: true});
  const body = new THREE.Mesh(geo, [cap, side]);   // ExtrudeGeometry groups: 0 = caps, 1 = side walls + bevels
  const root = new THREE.Group();
  root.matrixAutoUpdate = false;
  root.add(body);
  // side buttons (protrude 4 px, rounded pills): left = action + volume up/down, right = power
  const btn = new THREE.MeshPhysicalMaterial({color: 0x1c1d21, metalness: 0.85, roughness: 0.3, transparent: true});
  const pill = (len: number) => {
    const g = new THREE.CapsuleGeometry(9, len - 18, 6, 16);
    return g;
  };
  ([[-1, 175, 48], [-1, 262, 92], [-1, 378, 92], [1, 330, 150]] as const).forEach(([sx, yc, len]) => {
    const m = new THREE.Mesh(pill(len), btn);
    m.position.set(sx < 0 ? 1 : W - 1, yc, ZS * D / 2);   // capsule axis = y, centred in depth
    m.scale.set(0.55, 1, 1);
    root.add(m);
  });
  scene.add(root);
  RIG = {renderer, scene, cam, root, side, cap, btn, W: fw, H: fh};
  return RIG;
};

const DARK = new THREE.Color(0x0e0f12), LIGHT = new THREE.Color(0xd4d6db);
const CAP_DARK = new THREE.Color(0x0d0e10), CAP_LIGHT = new THREE.Color(0xe6e7ea);

export const PhoneBody3D: React.FC<{samples: BodySample[]; W: number; H: number; D: number; R: number; fl: number;
  blur?: number; fw?: number; fh?: number; echo?: boolean}> = ({samples, W, H, D, R, fl, blur = 0, fw = 1920, fh = 1080, echo = false}) => {
  const ref = useRef<HTMLCanvasElement>(null);
  useLayoutEffect(() => {
    const ctx = ref.current!.getContext('2d')!;
    ctx.clearRect(0, 0, fw, fh);
    const rig = getRig(W, H, D, R, fl, fw, fh);
    const F = new THREE.Matrix4().makeScale(1, -1, -1);   // OpenCV camera -> three camera
    // echo (AE 'composite in back'): samples[0] = current frame drawn last on top at s.o, the rest behind it source-over
    ctx.globalCompositeOperation = echo ? 'source-over' : 'lighter';
    for (const s of echo ? [...samples].reverse() : samples) {
      const {R: M, t} = s;
      const P = new THREE.Matrix4().set(M[0][0], M[0][1], M[0][2], t[0], M[1][0], M[1][1], M[1][2], t[1],
        M[2][0], M[2][1], M[2][2], t[2], 0, 0, 0, 1);
      rig.root.matrix.copy(F).multiply(P);
      rig.root.matrixWorldNeedsUpdate = true;
      const g = s.look.glass;
      rig.side.color.copy(DARK).lerp(LIGHT, g); rig.btn.color.copy(rig.side.color);
      rig.side.metalness = rig.btn.metalness = 0.85 * (1 - g);
      rig.side.opacity = rig.btn.opacity = s.look.sideO;
      rig.cap.color.copy(CAP_DARK).lerp(CAP_LIGHT, g);
      rig.cap.opacity = s.look.backO;
      rig.cap.visible = s.look.backO > 0.002;
      rig.renderer.render(rig.scene, rig.cam);
      ctx.globalAlpha = echo ? s.o : s.o / samples.length;
      ctx.drawImage(rig.renderer.domElement, s.dx, s.dy ?? 0);
    }
    ctx.globalAlpha = 1;
    ctx.globalCompositeOperation = 'source-over';
  });
  return <canvas ref={ref} width={fw} height={fh} style={{position: 'absolute', inset: 0, width: fw, height: fh,
    filter: blur > 0.2 ? `blur(${blur}px)` : undefined}} />;
};
