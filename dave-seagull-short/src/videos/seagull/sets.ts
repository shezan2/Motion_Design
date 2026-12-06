// The sets, built once from boxes and low-poly shapes with the world's two-tone materials (the ink pass outlines
// them). Each set lives far from the others and only the current shot's set is shown.
//   pitch   (0, 0, 0)     Sunday-league pitch: goal at z = -20, penalty spot z = -9, Dave's touchline x = 17
//   bed     (300, 0, 0)   Dave's bedroom at night: desk (Dave sits behind it, facing +z), laptop, lamp, wardrobe bakery
//   door    (-300, 0, 0)  front doorstep
//   lounge  (600, 0, 0)   a living room with a sofa (the captain, Mum)
//   street  (-600, 0, 0)  the shop window with the Outtakes page
//   studio  (900, 0, 0)   seamless backdrop for inserts and the montage
import * as THREE from "three";
import { lam, boxGeo, Batch, V, quad } from "../bridge/build";
import { ctex, grassHD, planksHD, facadeHD } from "../bridge/paint";
import { twoTone } from "../bridge/shade";
import { NOINK } from "../bridge/ink";
import { Pen } from "../bridge/toon";
import { bakery, burgerVan } from "./art";

export type SetName = "pitch" | "bed" | "door" | "lounge" | "street" | "studio";
export const ORIGIN: Record<SetName, [number, number, number]> = {
  pitch: [0, 0, 0], bed: [300, 0, 0], door: [-300, 0, 0], lounge: [600, 0, 0], street: [-600, 0, 0], studio: [900, 0, 0],
};

const col = (key: string, c: string) => lam(key, () => ({ color: c }));
const texMat = (key: string, t: THREE.Texture, extra: THREE.MeshLambertMaterialParameters = {}) => lam(key, () => ({ map: t, ...extra }));
const B = (b: Batch, x0: number, y0: number, z0: number, x1: number, y1: number, z1: number, m: THREE.Material, tile = 0) =>
  b.add(boxGeo(V(Math.min(x0, x1), Math.min(y0, y1), Math.min(z0, z1)), V(Math.max(x0, x1), Math.max(y0, y1), Math.max(z0, z1)), tile, true), m);

/** low-poly tree: faceted canopy + trunk */
const tree = (root: THREE.Object3D, x: number, z: number, s: number, seed: number) => {
  const g = new THREE.IcosahedronGeometry(1.6 * s, 0);
  const p = g.attributes.position;
  for (let i = 0; i < p.count; i++) p.setY(i, p.getY(i) * 1.15);
  g.computeVertexNormals();
  const greens = ["#4f9a45", "#5aa84a", "#3f8a3f"];
  const m = new THREE.Mesh(g, col("tree" + (seed % 3), greens[seed % 3]));
  m.position.set(x, 2.6 * s, z); m.rotation.y = seed; m.castShadow = true; m.receiveShadow = true;
  const t = new THREE.Mesh(boxGeo(V(-0.14 * s, 0, -0.14 * s), V(0.14 * s, 1.4 * s, 0.14 * s)), col("trunk", "#7a5235"));
  t.position.set(x, 0, z); t.castShadow = true;
  root.add(m, t);
};
const netTex = () => ctex("net", 256, 256, (g) => {
  g.clearRect(0, 0, 256, 256); g.strokeStyle = "#ffffff"; g.lineWidth = 5;
  for (let i = 0; i <= 256; i += 32) { g.beginPath(); g.moveTo(i, 0); g.lineTo(i, 256); g.stroke(); g.beginPath(); g.moveTo(0, i); g.lineTo(256, i); g.stroke(); }
});
/** mown pitch: 100 x 100 m around the origin, stripes along z, white lines */
const pitchTex = () => ctex("pitch", 2048, 2048, (g, r) => {
  const S = 2048, m = (v: number) => (v + 50) * (S / 100);
  for (let i = 0; i < 20; i++) { g.fillStyle = i % 2 ? "#6fae45" : "#64a33f"; g.fillRect(0, (i * S) / 20, S, S / 20); }
  for (let i = 0; i < 26; i++) { // mud and worn patches (Sunday league)
    const x = r() * S, y = r() * S, rr = 20 + r() * 60;
    const gr = g.createRadialGradient(x, y, 0, x, y, rr);
    gr.addColorStop(0, "rgba(140,110,70,0.55)"); gr.addColorStop(1, "rgba(140,110,70,0)");
    g.fillStyle = gr; g.fillRect(x - rr, y - rr, 2 * rr, 2 * rr);
  }
  g.strokeStyle = "#f4f4ee"; g.lineWidth = 4;
  const rect = (x0: number, z0: number, x1: number, z1: number) => g.strokeRect(m(x0), m(z0), m(x1) - m(x0), m(z1) - m(z0));
  rect(-16, -20, 16, 20);            // touchlines + goal lines
  g.beginPath(); g.moveTo(m(-16), m(20)); g.lineTo(m(16), m(20)); g.stroke();
  rect(-10, -20, 10, -6); rect(-5, -20, 5, -15.5);
  g.beginPath(); g.arc(m(0), m(-9), 5, 0, Math.PI * 2); g.fillStyle = "#f4f4ee"; g.fill();
  g.beginPath(); g.arc(m(0), m(-9), 9.15 * (S / 100), 0.2 * Math.PI, 0.8 * Math.PI); g.stroke();
});
const brickWall = (key: string, wm: number, hm: number) => facadeHD(key, wm, hm, { wall: "#e9d3b4", shutter: "#3d7fd6", brick: true });
const wallpaper = (key: string, base: string, stripe: string) => ctex(key, 512, 512, (g) => {
  g.fillStyle = base; g.fillRect(0, 0, 512, 512);
  g.fillStyle = stripe; for (let x = 0; x < 512; x += 64) g.fillRect(x, 0, 18, 512);
});
const draw = (key: string, w: number, h: number, fn: (p: Pen) => void) => ctex(key, w, h, (g) => fn(new Pen(g)));
/** an HDB slab facade: floors of windows, corridor bands, laundry poles with clothes, block number up top */
const hdbFacade = (p: Pen, wall: string, floors: number, num: number) => {
  const g = p.g, W = g.canvas.width, H = g.canvas.height, fh = (H - 40) / floors;
  g.fillStyle = wall; g.fillRect(0, 0, W, H);
  g.fillStyle = "rgba(0,0,0,0.08)"; for (let x = 0; x < W; x += 128) g.fillRect(x + 60, 0, 8, H);
  g.fillStyle = "#3a4458"; g.font = "900 26px Inter, sans-serif"; g.textAlign = "center"; g.fillText("BLK " + num, W / 2, 30);
  for (let f = 0; f < floors; f++) {
    const y = 40 + f * fh;
    g.fillStyle = "rgba(255,255,255,0.55)"; g.fillRect(0, y + fh - 6, W, 6);
    for (let k = 0; k < 8; k++) {
      const x = 14 + k * (W - 28) / 8, ww = (W - 28) / 8 - 16, r = Math.sin(num * 7.1 + f * 3.3 + k * 1.7);
      g.fillStyle = r > 0.6 ? "#f6e3a3" : "#4d5d78"; g.fillRect(x, y + fh * 0.22, ww, fh * 0.5);
      g.strokeStyle = "#2b2d36"; g.lineWidth = 3; g.strokeRect(x, y + fh * 0.22, ww, fh * 0.5);
      if (r < -0.55) { // laundry pole with clothes
        g.fillStyle = "#c9ccd2"; g.fillRect(x - 4, y + fh * 0.2, ww + 8, 3);
        ["#e2453c", "#3d7fd6", "#f2c94c", "#ffffff"].forEach((cc, j) => { g.fillStyle = cc; g.fillRect(x + 2 + j * ww / 4, y + fh * 0.2 + 3, ww / 5, fh * 0.28); });
      }
    }
  }
};


export class Sets {
  groups: Record<SetName, THREE.Group>;
  laptopLid: THREE.Group;           // rotation.x: 0 closed .. 1.75 open
  wardL: THREE.Group; wardR: THREE.Group; // door yaw
  drawer: THREE.Group;
  studioMat: THREE.MeshLambertMaterial;
  /** HDB blocks behind the pitch (the Singapore episodes) */
  hdb!: THREE.Group;
  lampBulb: THREE.Mesh;
  constructor() {
    const mk = () => new THREE.Group();
    this.groups = { pitch: mk(), bed: mk(), door: mk(), lounge: mk(), street: mk(), studio: mk() };
    for (const [k, g] of Object.entries(this.groups)) g.position.set(...ORIGIN[k as SetName]);
    // ---------------- pitch ----------------
    {
      const R = this.groups.pitch, b = new Batch();
      const pt = pitchTex();
      R.add(Object.assign(new THREE.Mesh(quad(V(-50, 0, 50), V(50, 0, 50), V(50, 0, -50), V(-50, 0, -50), 1, 1), texMat("pitchM", pt)), { receiveShadow: true }));
      const outer = grassHD(); const o2 = outer.clone(); o2.repeat.set(30, 30); o2.needsUpdate = true;
      const og = new THREE.Mesh(new THREE.PlaneGeometry(600, 600).rotateX(-Math.PI / 2), texMat("outerGrass", o2));
      og.position.y = -0.02; og.receiveShadow = true; R.add(og);
      // goal frame
      const W = col("goalWhite", "#f6f6f2");
      B(b, -3.72, 0, -20.06, -3.6, 2.5, -19.94, W); B(b, 3.6, 0, -20.06, 3.72, 2.5, -19.94, W); B(b, -3.72, 2.38, -20.06, 3.72, 2.5, -19.94, W);
      B(b, -3.68, 0, -21.9, -3.64, 0.04, -20, W); B(b, 3.64, 0, -21.9, 3.68, 0.04, -20, W); B(b, -3.68, 0, -21.9, 3.68, 0.04, -21.86, W);
      B(b, -3.68, 2.4, -20.6, -3.64, 2.44, -20, W); B(b, 3.64, 2.4, -20.6, 3.68, 2.44, -20, W);
      // stand (wooden steps) + rail
      const wood = texMat("standWood", planksHD());
      for (let i = 0; i < 4; i++) B(b, -24 - i * 0.9, 0, -28, -23.1 - i * 0.9, 0.45 + i * 0.45, 2, wood, 2);
      B(b, -27.8, 0, -28.2, -27.4, 3.4, 2.2, col("standBack", "#7a5235"));
      B(b, -28, 3.4, -28.4, -22.8, 3.55, 2.4, col("standRoof", "#3a6f9a"));
      // hedge + fence around the far end
      B(b, -40, 0, -36, 40, 1.4, -34.6, col("hedge", "#4a8a3f"));
      for (let x = -16; x <= 16; x += 2) B(b, x - 0.04, 0, 21, x + 0.04, 1, 21.08, col("fence", "#e9e3d2"));
      // burger van
      B(b, 22, 0.4, -33, 28, 3.0, -30.6, col("vanBody", "#f4f1ea"));
      b.build(R);
      const vside = draw("vanSide", 1400, 1000, burgerVan);
      const vm = new THREE.Mesh(quad(V(22, 0.2, -30.58), V(28, 0.2, -30.58), V(28, 3.2, -30.58), V(22, 3.2, -30.58)), texMat("vanSideM", vside, { alphaTest: 0.5 }));
      vm.rotation.y = 0; R.add(vm);
      // nets (no ink)
      const nt = netTex(), net = (rx: number, ry: number) => { const t = nt.clone(); t.repeat.set(rx, ry); t.needsUpdate = true; return new THREE.MeshBasicMaterial({ map: t, transparent: true, alphaTest: 0.3, side: THREE.DoubleSide, color: new THREE.Color(0.85, 0.85, 0.85) }); };
      const nets = [
        new THREE.Mesh(quad(V(-3.66, 0, -21.88), V(3.66, 0, -21.88), V(3.66, 2.44, -20.6), V(-3.66, 2.44, -20.6)), net(28, 10)),
        new THREE.Mesh(quad(V(-3.66, 2.44, -20.6), V(3.66, 2.44, -20.6), V(3.66, 2.44, -20), V(-3.66, 2.44, -20)), net(28, 3)),
        new THREE.Mesh(quad(V(-3.66, 0, -20), V(-3.66, 0, -21.88), V(-3.66, 2.44, -20.6), V(-3.66, 2.44, -20)), net(7, 10)),
        new THREE.Mesh(quad(V(3.66, 0, -21.88), V(3.66, 0, -20), V(3.66, 2.44, -20), V(3.66, 2.44, -20.6)), net(7, 10)),
      ];
      for (const n of nets) { n.layers.set(NOINK); R.add(n); }
      // trees and hills
      const spots: [number, number, number][] = [[-34, -40, 1.3], [-24, -44, 1.6], [-12, -42, 1.2], [4, -45, 1.5], [16, -42, 1.3], [30, -40, 1.6], [42, -30, 1.4],
        [44, -10, 1.2], [46, 10, 1.5], [-44, -20, 1.4], [-46, 4, 1.2], [-42, 24, 1.5], [38, 30, 1.3], [-20, 40, 1.4], [20, 44, 1.2]];
      spots.forEach(([x, z, s], i) => tree(R, x, z, s, i));
      for (const [x, z, r, h] of [[-120, -160, 90, 22], [40, -190, 110, 30], [160, -120, 80, 18], [-200, 20, 100, 20], [190, 60, 90, 16]] as const) {
        const g = new THREE.IcosahedronGeometry(1, 1); g.scale(r, h, r * 0.8);
        const m = new THREE.Mesh(g, col("hill", "#7fb35a")); m.position.set(x, -2, z); m.receiveShadow = true; R.add(m);
      }
      // HDB blocks: slab blocks in pastel paint with rows of windows and laundry poles (hidden unless an episode asks)
      this.hdb = new THREE.Group(); R.add(this.hdb);
      const hb = new Batch();
      const blocks: [number, number, number, number, string][] = [[-34, -66, 26, 34, "#f2d6a2"], [-4, -74, 30, 44, "#bfe0e6"], [28, -64, 24, 30, "#f3c1b6"], [56, -40, 20, 38, "#d6e8b8"], [-62, -44, 22, 28, "#e6d2ef"]];
      blocks.forEach(([x, z, w, h, c], i) => {
        B(hb, x - w / 2, 0, z - 6, x + w / 2, h, z + 6, col("hdbWall" + i, c));
        B(hb, x - w / 2 - 0.4, h, z - 6.4, x + w / 2 + 0.4, h + 1.0, z + 6.4, col("hdbRoof", "#e9e3d2"));
        const face = new THREE.Mesh(quad(V(x - w / 2, 0, z + 6.03), V(x + w / 2, 0, z + 6.03), V(x + w / 2, h, z + 6.03), V(x - w / 2, h, z + 6.03)),
          texMat("hdbFace" + i, draw("hdbFace" + i, 512, Math.round((512 * h) / w), (p) => hdbFacade(p, c, Math.round(h / 3), 100 + i * 37))));
        face.receiveShadow = true; this.hdb.add(face);
      });
      hb.build(this.hdb);
    }
    // ---------------- bedroom (night) ----------------
    {
      const R = this.groups.bed, b = new Batch();
      const floor = planksHD().clone(); floor.repeat.set(1.5, 1.5); floor.needsUpdate = true;
      B(b, -4, -0.1, -3, 4, 0, 3, texMat("bedFloor", floor));
      const wp = wallpaper("bedWall", "#40688a", "#456f93"); const wpr = wp.clone(); wpr.repeat.set(8, 3); wpr.needsUpdate = true;
      const wallM = texMat("bedWallM", wpr);
      B(b, -4, 0, -3.2, 4, 3, -3, wallM); B(b, -4.2, 0, -3.2, -4, 3, 3, wallM); B(b, 4, 0, -3.2, 4.2, 3, 3, wallM);
      B(b, -4, 0, -3.0, 4, 0.12, -2.96, col("skirting", "#e9e3d2"));
      // window (night sky) with a frame
      const sky = new THREE.Mesh(new THREE.PlaneGeometry(1.4, 1.1), new THREE.MeshBasicMaterial({ color: new THREE.Color("#1b2550") }));
      sky.position.set(2.2, 1.75, -2.99); sky.layers.set(NOINK); R.add(sky);
      const moon = new THREE.Mesh(new THREE.CircleGeometry(0.12, 24), new THREE.MeshBasicMaterial({ color: new THREE.Color(1.6, 1.5, 1.1) }));
      moon.position.set(2.5, 2.0, -2.985); moon.layers.set(NOINK); R.add(moon);
      const fr = col("winFrame", "#e9e3d2");
      B(b, 1.45, 1.15, -3.0, 2.95, 1.22, -2.9, fr); B(b, 1.45, 2.28, -3.0, 2.95, 2.35, -2.9, fr);
      B(b, 1.45, 1.15, -3.0, 1.52, 2.35, -2.9, fr); B(b, 2.88, 1.15, -3.0, 2.95, 2.35, -2.9, fr); B(b, 2.17, 1.15, -3.0, 2.23, 2.35, -2.9, fr);
      // desk: top at 0.75, Dave sits behind it (z ~ -2.6) facing +z
      const dw = col("desk", "#b07a4f");
      B(b, -0.9, 0.72, -2.25, 0.9, 0.78, -1.35, dw);
      B(b, -0.88, 0, -2.2, -0.8, 0.72, -1.4, dw); B(b, 0.8, 0, -2.2, 0.88, 0.72, -1.4, dw);
      B(b, 0.25, 0.42, -2.2, 0.8, 0.72, -1.38, col("deskDrawerFront", "#9c6a43"));
      B(b, 0.48, 0.55, -1.37, 0.58, 0.58, -1.33, col("knob", "#2b2d36"));
      // chair back behind Dave
      B(b, -0.35, 0, -2.95, 0.35, 0.48, -2.55, col("chair", "#d23b3b")); B(b, -0.35, 0.48, -3.0, 0.35, 1.25, -2.9, col("chair", "#d23b3b"));
      // memory card piles + sad plant
      for (let i = 0; i < 6; i++) B(b, -0.75 + i * 0.03, 0.78 + i * 0.012, -1.6 - (i % 2) * 0.03, -0.72 + i * 0.03 + 0.06, 0.79 + i * 0.012, -1.56 - (i % 2) * 0.03, col("cardPile", "#2f63c9"));
      B(b, 0.62, 0.78, -2.1, 0.76, 0.92, -1.96, col("pot", "#c25a3a"));
      const plant = new THREE.Mesh(new THREE.ConeGeometry(0.05, 0.22, 5), col("plant", "#7a9a4a")); plant.position.set(0.69, 1.02, -2.03); plant.rotation.z = 0.5; R.add(plant);
      // lamp: base, arm, shade, bulb (glows)
      const lm = col("lamp", "#f2c94c");
      B(b, -0.75, 0.78, -2.15, -0.55, 0.81, -1.95, lm); B(b, -0.67, 0.81, -2.07, -0.63, 1.25, -2.03, lm);
      const shade = new THREE.Mesh(new THREE.ConeGeometry(0.13, 0.16, 8, 1, true), twoTone(new THREE.MeshLambertMaterial({ color: "#f2c94c", side: THREE.DoubleSide })));
      shade.position.set(-0.58, 1.24, -2.02); shade.rotation.z = -0.5; shade.castShadow = true; R.add(shade);
      this.lampBulb = new THREE.Mesh(new THREE.SphereGeometry(0.045, 12, 8), new THREE.MeshBasicMaterial({ color: new THREE.Color(3, 2.4, 1.4) }));
      this.lampBulb.position.set(-0.55, 1.19, -2.02); this.lampBulb.layers.set(NOINK); R.add(this.lampBulb);
      // bed corner at the right
      B(b, 2.4, 0, -1.2, 4, 0.5, 2.5, col("bedBase", "#7a5235")); B(b, 2.45, 0.5, -1.15, 4, 0.66, 2.45, col("duvet", "#e8b462"));
      B(b, 2.6, 0.66, -1.05, 3.5, 0.8, -0.5, col("pillow", "#f4f1ea"));
      // poster
      const poster = draw("poster", 300, 420, (p) => { p.g.fillStyle = "#f4f1ea"; p.g.fillRect(0, 0, 300, 420); p.g.fillStyle = "#d23b3b"; p.g.fillRect(20, 20, 260, 300);
        p.g.fillStyle = "#ffffff"; p.g.beginPath(); p.g.arc(150, 170, 70, 0, 7); p.g.fill(); p.g.fillStyle = "#2b2d36"; p.g.font = "900 46px Inter"; p.g.textAlign = "center"; p.g.fillText("GOAL!", 150, 385); });
      const pm = new THREE.Mesh(new THREE.PlaneGeometry(0.6, 0.84), texMat("posterM", poster)); pm.position.set(0.9, 1.85, -2.98); R.add(pm);
      // wardrobe (left): carcass open at the front (z = -2.3), bakery inside, two hinged doors
      const wm = col("wardrobe", "#c99669");
      const X0 = -3.4, X1 = -2.2, Z0 = -2.95, Z1 = -2.3;
      B(b, X0, 0, Z0, X1, 0.08, Z1, wm); B(b, X0, 2.0, Z0, X1, 2.08, Z1, wm); B(b, X0, 0, Z0, X0 + 0.05, 2.08, Z1, wm); B(b, X1 - 0.05, 0, Z0, X1, 2.08, Z1, wm);
      B(b, X0, 0, Z0 - 0.04, X1, 2.08, Z0, wm);
      B(b, X0 + 0.05, 0.28, Z0, X1 - 0.05, 0.32, Z1 - 0.05, col("counter", "#8a5a3a")); // tiny counter
      const bk = draw("bakery", 1000, 700, bakery);
      const bm = new THREE.Mesh(new THREE.PlaneGeometry(1.1, 0.77), texMat("bakeryM", bk)); bm.position.set((X0 + X1) / 2, 1.05, Z0 + 0.01); R.add(bm);
      const bulb = new THREE.Mesh(new THREE.SphereGeometry(0.035, 10, 6), new THREE.MeshBasicMaterial({ color: new THREE.Color(3, 2.5, 1.5) }));
      bulb.position.set((X0 + X1) / 2, 1.92, (Z0 + Z1) / 2); bulb.layers.set(NOINK); R.add(bulb);
      const doorM = col("wardDoor", "#d9a877");
      const mkDoor = (hx: number, dir: number) => {
        const g = new THREE.Group(); g.position.set(hx, 0.04, Z1);
        const d = new THREE.Mesh(boxGeo(V(dir > 0 ? 0 : -0.6, 0, 0), V(dir > 0 ? 0.6 : 0, 2.0, 0.04)), doorM); d.castShadow = true; d.receiveShadow = true;
        const k = new THREE.Mesh(boxGeo(V(dir > 0 ? 0.5 : -0.54, 0.95, 0.04), V(dir > 0 ? 0.54 : -0.5, 1.1, 0.07)), col("knob", "#2b2d36"));
        g.add(d, k); R.add(g); return g;
      };
      this.wardL = mkDoor(X0, 1); this.wardR = mkDoor(X1, -1);
      // laptop on the desk, facing Dave (-z); hinge at the +z edge
      const lap = new THREE.Group(); lap.position.set(0, 0.78, -1.6); R.add(lap);
      const lb = new THREE.Mesh(boxGeo(V(-0.18, 0, -0.26), V(0.18, 0.02, 0)), col("laptop", "#c9ccd2")); lb.castShadow = true; lap.add(lb);
      this.laptopLid = new THREE.Group(); this.laptopLid.position.set(0, 0.02, 0); lap.add(this.laptopLid);
      const lid = new THREE.Mesh(boxGeo(V(-0.18, 0, -0.25), V(0.18, 0.014, 0)), col("laptop", "#c9ccd2")); lid.castShadow = true;
      const logo = new THREE.Mesh(new THREE.CircleGeometry(0.03, 16), new THREE.MeshBasicMaterial({ color: "#f4f1ea" }));
      logo.position.set(0, 0.0155, -0.125); logo.rotation.x = -Math.PI / 2; logo.layers.set(NOINK);
      this.laptopLid.add(lid, logo);
      // drawer pulled out (for the backup gag), a separate prop near the desk
      this.drawer = new THREE.Group(); this.drawer.position.set(1.6, 0.55, 0.6); R.add(this.drawer);
      const dm = col("drawerIn", "#c99669");
      this.drawer.add(new THREE.Mesh(boxGeo(V(-0.4, 0, -0.3), V(0.4, 0.02, 0.3)), dm));
      for (const [a, c] of [[V(-0.42, 0, -0.32), V(-0.4, 0.2, 0.32)], [V(0.4, 0, -0.32), V(0.42, 0.2, 0.32)], [V(-0.42, 0, -0.32), V(0.42, 0.2, -0.3)], [V(-0.42, 0, 0.3), V(0.42, 0.2, 0.32)]] as const)
        this.drawer.add(new THREE.Mesh(boxGeo(a, c), dm));
      b.build(R);
    }
    // ---------------- doorstep ----------------
    {
      const R = this.groups.door, b = new Batch();
      const bw = brickWall("doorBrick", 10, 6);
      B(b, -5, 0, -2.6, -0.65, 6, -2.0, texMat("doorWallL", bw)); B(b, 0.65, 0, -2.6, 5, 6, -2.0, texMat("doorWallR", bw));
      B(b, -0.65, 2.25, -2.6, 0.65, 6, -2.0, texMat("doorWallT", bw));
      B(b, -0.75, 2.25, -2.0, 0.75, 2.35, -1.9, col("lintel", "#e9e3d2"));
      B(b, -0.65, 0, -3.8, 0.65, 0.01, -2.0, col("hall", "#c99669")); B(b, -0.65, 0, -3.8, 0.65, 2.3, -3.6, col("hallWall", "#e8c97a"));
      const door = new THREE.Mesh(boxGeo(V(0, 0, 0), V(1.25, 2.22, 0.06)), col("frontDoor", "#2f63c9")); door.position.set(0.62, 0, -2.6); door.rotation.y = 1.9; R.add(door);
      B(b, -5, -0.05, -2.0, 5, 0.0, 8, col("pathStone", "#c8c2b4"), 1);
      B(b, -1, 0, -2.0, 1, 0.12, -1.5, col("step", "#a9a49a"));
      B(b, -5, 0, -1.6, -1.4, 0.8, -0.8, col("dhedge", "#4a8a3f")); B(b, 1.4, 0, -1.6, 5, 0.8, -0.8, col("dhedge", "#4a8a3f"));
      const lawn = grassHD().clone(); lawn.repeat.set(10, 10); lawn.needsUpdate = true;
      const lg = new THREE.Mesh(new THREE.PlaneGeometry(200, 200).rotateX(-Math.PI / 2), texMat("doorLawn", lawn)); lg.position.set(0, -0.06, 60); lg.receiveShadow = true; R.add(lg);
      tree(R, -6, 6, 1.3, 1); tree(R, 7, 9, 1.5, 2);
      b.build(R);
    }
    // ---------------- lounge ----------------
    {
      const R = this.groups.lounge, b = new Batch();
      const floor = planksHD().clone(); floor.repeat.set(1.5, 1.5); floor.needsUpdate = true;
      B(b, -4, -0.1, -3, 4, 0, 3, texMat("loungeFloor", floor));
      const wp = wallpaper("loungeWall", "#e8c97a", "#e2c070"); const w2 = wp.clone(); w2.repeat.set(8, 3); w2.needsUpdate = true;
      B(b, -4, 0, -3.2, 4, 3, -3, texMat("loungeWallM", w2)); B(b, -4.2, 0, -3.2, -4, 3, 3, texMat("loungeWallM", w2));
      const sofa = col("sofa", "#2b7a4b");
      B(b, -1.2, 0, -2.7, 1.2, 0.42, -1.8, sofa); B(b, -1.2, 0.42, -2.95, 1.2, 1.0, -2.6, sofa);
      B(b, -1.45, 0, -2.95, -1.2, 0.65, -1.8, sofa); B(b, 1.2, 0, -2.95, 1.45, 0.65, -1.8, sofa);
      B(b, -0.6, 0.42, -2.55, 0.6, 0.6, -2.35, col("cushion", "#e8b462"));
      B(b, -2.5, -0.001, -1.8, 2.5, 0.005, 1.2, col("rug", "#c25a3a"));
      B(b, 1.9, 0, -2.6, 2.4, 0.55, -2.1, col("sideTable", "#7a5235"));
      B(b, 2.1, 0.55, -2.4, 2.2, 1.2, -2.3, col("lamp2", "#2b2d36"));
      const shade = new THREE.Mesh(new THREE.CylinderGeometry(0.16, 0.24, 0.3, 8, 1, true), twoTone(new THREE.MeshLambertMaterial({ color: "#f4f1ea", side: THREE.DoubleSide })));
      shade.position.set(2.15, 1.3, -2.35); R.add(shade);
      for (const [x, c] of [[-1.6, "#3d7fd6"], [-0.4, "#d23b3b"], [0.8, "#2b7a4b"]] as const) {
        B(b, x, 1.6, -3.0, x + 0.7, 2.2, -2.95, col("frame", "#7a5235"));
        B(b, x + 0.06, 1.66, -2.95, x + 0.64, 2.14, -2.94, col("pic" + c, c));
      }
      b.build(R);
    }
    // ---------------- street + shop window ----------------
    {
      const R = this.groups.street, b = new Batch();
      B(b, -30, -0.15, -4, 30, 0, 3, col("pavement", "#cfc8bb"), 1);
      B(b, -30, -0.3, 3, 30, -0.15, 30, col("road", "#5a5f6e"));
      B(b, -30, -0.15, 2.9, 30, 0.0, 3.1, col("kerb", "#e9e3d2"));
      // the shop: dark frame, big window opening x -1.5..1.5, y 0.5..3.2
      const shop = col("shopFrame", "#23202a");
      B(b, -2.4, 0, -4.4, -1.5, 4.6, -4.0, shop); B(b, 1.5, 0, -4.4, 2.4, 4.6, -4.0, shop);
      B(b, -1.5, 0, -4.4, 1.5, 0.5, -4.0, shop); B(b, -1.5, 3.2, -4.4, 1.5, 4.6, -4.0, shop);
      B(b, -1.5, 0.5, -5.6, 1.5, 3.2, -5.5, col("shopInside", "#2f2973"));
      const fascia = draw("fascia", 1200, 240, (p) => { p.g.fillStyle = "#111113"; p.g.fillRect(0, 0, 1200, 240); p.g.fillStyle = "#f0ebe4"; p.g.font = "900 150px OTWordmark, Inter"; p.g.textAlign = "center"; p.g.textBaseline = "middle"; p.g.fillText("outtakes", 600, 128); });
      const fm = new THREE.Mesh(new THREE.PlaneGeometry(3.6, 0.72), new THREE.MeshBasicMaterial({ map: fascia })); fm.position.set(0, 3.9, -3.98); fm.layers.set(NOINK); R.add(fm);
      // neighbours
      const fa = facadeHD("streetA", 8, 9, { wall: "#e7d6b8", shutter: "#3a6f9a" }), fb = facadeHD("streetB", 8, 9, { wall: "#cfe0d8", shutter: "#c25a3a" });
      B(b, -10.4, 0, -4.6, -2.4, 9, -4.0, texMat("streetAM", fa)); B(b, 2.4, 0, -4.6, 10.4, 9, -4.0, texMat("streetBM", fb));
      B(b, -2.4, 4.6, -4.6, 2.4, 7.5, -4.0, col("shopUpper", "#d9cbb0"));
      for (let i = 0; i < 3; i++) B(b, -24 + i * 16, 3.2, -4.0, -18 + i * 16, 3.25, -3.0, col("awning" + i, ["#d23b3b", "#2b7a4b", "#e8b462"][i]));
      B(b, 3.4, 0, -1.0, 3.5, 3.2, -0.9, col("lampPost", "#2b2d36"));
      b.build(R);
    }
    // ---------------- studio backdrop ----------------
    {
      const R = this.groups.studio;
      this.studioMat = twoTone(new THREE.MeshLambertMaterial({ color: "#d9d2f0", side: THREE.DoubleSide })); // the cove is seen from its inside
      const fl = new THREE.Mesh(new THREE.PlaneGeometry(60, 60).rotateX(-Math.PI / 2), this.studioMat); fl.receiveShadow = true; R.add(fl);
      // curved cove: a quarter cylinder joining floor and wall (no visible seam)
      const cove = new THREE.Mesh(new THREE.CylinderGeometry(3, 3, 60, 16, 1, true, Math.PI, Math.PI / 2).rotateZ(Math.PI / 2), this.studioMat);
      cove.position.set(0, 3, -12); cove.receiveShadow = true; R.add(cove);
      const wall = new THREE.Mesh(new THREE.PlaneGeometry(60, 40), this.studioMat); wall.position.set(0, 23, -15); wall.receiveShadow = true; R.add(wall);
      cove.layers.set(NOINK); wall.layers.set(NOINK); fl.layers.set(NOINK);
    }
    for (const g of Object.values(this.groups)) g.traverse((o) => { const m = o as THREE.Mesh; if (m.isMesh && m.castShadow === false && !m.layers.isEnabled(NOINK)) m.castShadow = true; });
  }
}
