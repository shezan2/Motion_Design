// The film's three.js world: sets, sky, the sun rig and the cast cards, posed per frame from film.ts (a pure
// function of the frame). Lighting, card shading and post come from the bridge template (shade.ts, cardshade.ts).
import * as THREE from "three";
import { Pool, Actor, Fx } from "../bridge/cast";
import { LIGHTS, LOOK, LightPreset } from "../bridge/lights";
import { TONE, CHAR, untone } from "../bridge/shade";
import { NOINK } from "../bridge/ink";
import { Sets, ORIGIN } from "./sets";
import { Film, Shot, LightName, FPS, Cam } from "./kit";
import { Stage, V3, contactDraw } from "./stage";

const LP: Record<LightName, LightPreset> = {
  day: LIGHTS.day,
  night: { ...LIGHTS.golden, az: -55, el: 34, lit: [1.5, 1.02, 0.6], shade: [0.16, 0.17, 0.34], lift: [0.04, 0.05, 0.13], term: 0.15, lambert: 0.4,
    charTint: [1.0, 0.84, 0.66], charShade: 0.84, sideTint: [0.82, 0.82, 0.98], actorShadow: false, fog: "#1b2550", fogNear: 60, fogFar: 500, sunCol: "#ffcf9e" },
  indoor: { ...LIGHTS.day, az: 50, el: 42, lit: [1.5, 1.38, 1.15], shade: [0.4, 0.36, 0.44], lift: [0.05, 0.05, 0.08], charTint: [1.0, 0.96, 0.9], fogNear: 60, fogFar: 500 },
  studio: { ...LIGHTS.day, az: 35, el: 52, lit: [1.42, 1.4, 1.34], shade: [0.55, 0.53, 0.64], lift: [0.04, 0.04, 0.06], charTint: [1.0, 0.98, 0.96], fogNear: 80, fogFar: 600 },
  /** softer, warmer shade so saturated backdrops (yellow, pink) do not band blue on the cove */
  studio2: { ...LIGHTS.day, az: 35, el: 52, lit: [1.3, 1.28, 1.24], shade: [0.86, 0.82, 0.82], lift: [0.05, 0.04, 0.04], charTint: [1.0, 0.98, 0.96], fogNear: 80, fogFar: 600 },
};
/** unlit prop cards are multiplied by this per light (screens are not) */
const TINT: Record<LightName, [number, number, number]> = { day: [1, 1, 1], night: [0.9, 0.78, 0.64], indoor: [0.98, 0.95, 0.9], studio: [1, 1, 1], studio2: [1, 1, 1] };
export const gradeOf = (l: LightName): "day" | "golden" => (l === "night" ? "golden" : "day");

const UNIT = (() => { const g = new THREE.PlaneGeometry(1, 1); g.translate(0, 0.5, 0); return g; })();
const add = (a: V3, o: [number, number, number]): V3 => [a[0] + o[0], a[1] + o[1], a[2] + o[2]];

export class World {
  root = new THREE.Group();
  sets = new Sets();
  private pool = new Pool();
  private actors: Actor[] = [];
  private fxs: Fx[] = [];
  private sun = new THREE.DirectionalLight("#fff0d6", 2.6);
  private hemi = new THREE.HemisphereLight("#dcecff", "#b49a78", 0.5);
  private fog = new THREE.Fog("#bccbec", 25, 420);
  private sky: THREE.Mesh; private skyMat: THREE.ShaderMaterial;
  private sunCache = new Map<string, THREE.Vector3>();
  private v = new THREE.Vector3();

  constructor(private film: Film) {
    const R = this.root;
    for (const g of Object.values(this.sets.groups)) R.add(g);
    this.skyMat = new THREE.ShaderMaterial({
      uniforms: { c0: { value: new THREE.Color() }, c1: { value: new THREE.Color() }, c2: { value: new THREE.Color() }, c3: { value: new THREE.Color() }, c4: { value: new THREE.Color() }, e: { value: new THREE.Vector4() } },
      vertexShader: "varying vec3 vP; void main(){ vP = normalize(position); gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }",
      fragmentShader: `uniform vec3 c0, c1, c2, c3, c4; uniform vec4 e; varying vec3 vP;
        void main(){ float el = asin(clamp(normalize(vP).y, -1.0, 1.0));
          vec3 c = mix(c0, c1, smoothstep(0.0, e.x, el)); c = mix(c, c2, smoothstep(e.x, e.y, el));
          c = mix(c, c3, smoothstep(e.y, e.z, el)); c = mix(c, c4, smoothstep(e.z, e.w, el)); gl_FragColor = vec4(c, 1.0); }`,
      side: THREE.BackSide, depthWrite: false, fog: false,
    });
    this.sky = new THREE.Mesh(new THREE.SphereGeometry(1100, 48, 24), this.skyMat);
    this.sky.renderOrder = -1; this.sky.frustumCulled = false; this.sky.layers.set(NOINK);
    R.add(this.sky);
    this.sun.castShadow = true; this.sun.shadow.mapSize.set(2048, 2048);
    R.add(this.sun, this.sun.target, this.hemi);
  }

  private camOf(s: Shot, t: number): Cam {
    const c = s.cam(t), o = this.originOf(s), a = this.film.kickAt(t);
    let look = add(c.look, o), roll = c.roll ?? 0;
    const pos = add(c.pos, o);
    if (a) {
      const d: V3 = [look[0] - pos[0], look[1] - pos[1], look[2] - pos[2]];
      const Ld = Math.hypot(...d), h = Math.hypot(d[0], d[2]) || 1, m = (4 / 640) * Math.tan((c.fov * Math.PI) / 360) * Ld * a;
      look = [look[0] - (d[2] / h) * m, look[1] + 0.6 * m, look[2] + (d[0] / h) * m]; roll += a * 0.005;
    }
    return { pos, look, fov: c.fov, roll };
  }
  private originOf(s: Shot) { return ORIGIN[s.set]; }
  /** camera-relative sun, frozen per shot: mean view direction turned by az toward screen right, lifted by el */
  private shotSun(s: Shot, L: LightPreset) {
    const id = this.film.id + "|" + s.name;
    let v = this.sunCache.get(id);
    if (v) return v;
    let fx = 0, fz = 0;
    const t1 = this.film.shotEnd(s);
    for (let i = 0; i <= 6; i++) { const c = s.cam(s.t0 + ((t1 - s.t0) * i) / 6); const x = c.look[0] - c.pos[0], z = c.look[2] - c.pos[2], n = Math.hypot(x, z) || 1; fx += x / n; fz += z / n; }
    const n = Math.hypot(fx, fz) || 1; fx /= n; fz /= n;
    const az = THREE.MathUtils.degToRad(L.az), el = THREE.MathUtils.degToRad(L.el);
    const hx = fx * Math.cos(az) - fz * Math.sin(az), hz = fz * Math.cos(az) + fx * Math.sin(az);
    v = new THREE.Vector3(hx * Math.cos(el), Math.sin(el), hz * Math.cos(el)).normalize();
    this.sunCache.set(id, v);
    return v;
  }
  private actor(i: number) { while (this.actors.length <= i) this.actors.push(new Actor(this.root, UNIT)); return this.actors[i]; }
  private fx(i: number) { while (this.fxs.length <= i) this.fxs.push(new Fx(this.root)); return this.fxs[i]; }

  /** pose the world for frame f; returns the shot and the focus point for the lens */
  update(f: number, cam: THREE.PerspectiveCamera, scene: THREE.Scene) {
    const t = f / FPS, s = this.film.shotAt(t), L = LP[s.light], o = this.originOf(s);
    // ---- sets ----
    for (const [k, g] of Object.entries(this.sets.groups)) g.visible = k === s.set;
    this.sets.laptopLid.rotation.x = s.lid ? s.lid(t) : 1.75;
    const dr = s.doors ? s.doors(t) : 0;
    this.sets.wardL.rotation.y = -dr; this.sets.wardR.rotation.y = dr;
    this.sets.drawer.visible = !!s.drawer;
    this.sets.hdb.visible = this.film.id !== "seagull";
    if (s.studio) this.sets.studioMat.color.set(s.studio);
    // ---- camera ----
    const c = this.camOf(s, t);
    cam.position.set(...c.pos); cam.up.set(0, 1, 0); cam.lookAt(...c.look); cam.rotateZ(c.roll ?? 0);
    cam.fov = c.fov; cam.near = 0.05; cam.far = 1500; cam.updateProjectionMatrix(); cam.updateMatrixWorld();
    cam.layers.enable(NOINK);
    const focus = s.focus ? new THREE.Vector3(...add(s.focus(t), o)) : new THREE.Vector3(...c.look);
    const dist = cam.position.distanceTo(focus);
    // ---- light rig ----
    const sunDir = this.shotSun(s, L);
    this.sun.color.set(L.sunCol); this.sun.intensity = L.sunI;
    const Rr = THREE.MathUtils.clamp(dist * 1.2 + 4, 5, 70);
    this.sun.position.copy(focus).addScaledVector(sunDir, 120); this.sun.target.position.copy(focus);
    const sc = this.sun.shadow.camera;
    sc.left = -Rr; sc.right = Rr; sc.top = Rr; sc.bottom = -Rr; sc.near = 20; sc.far = 260; sc.updateProjectionMatrix();
    this.sun.shadow.bias = L.bias; this.sun.shadow.normalBias = L.normalBias * (Rr / 12);
    TONE.uLitCol.value.set(...L.lit); TONE.uShadeCol.value.set(...L.shade); TONE.uShadeLift.value.set(...L.lift);
    TONE.uLambert.value = L.lambert; TONE.uSideK.value = L.sideK; TONE.uTerm.value = L.term; TONE.uBounce.value.set(0, 0, 0); TONE.uSat.value = 1.08;
    CHAR.uCharTint.value.set(...L.charTint); CHAR.uCharShade.value = L.charShade; CHAR.uGrad.value = L.charGrad;
    CHAR.uBodyGrad.value = L.bodyGrad; CHAR.uSideTint.value.set(...L.sideTint);
    const K = LOOK.day, su = this.skyMat.uniforms;
    K.sky.c.forEach((h, i) => untone(h, su["c" + i].value));
    const e = K.sky.e.map((d) => THREE.MathUtils.degToRad(d));
    su.e.value.set(e[1], e[2], e[3], e[4]);
    this.sky.position.copy(cam.position);
    untone(L.fog, this.fog.color); this.fog.near = L.fogNear; this.fog.far = L.fogFar;
    scene.fog = this.fog; scene.background = null;
    // ---- cast ----
    const lc: V3 = [c.pos[0] - o[0], c.pos[1] - o[1], c.pos[2] - o[2]];
    const st = new Stage(lc, t);
    s.stage(st, t);
    for (const cd of [...st.cards]) if (cd.blob) {
      const sc2 = cd.w / 1.296;
      st.cards.push({ key: "blob|contact", cw: 128, ch: 128, draw: contactDraw, x: cd.x, y: cd.y + 0.012, z: cd.z, w: 0.6 * sc2, h: 0.42 * sc2, face: "flat", anchor: "center" });
    }
    const tint = TINT[s.light];
    let ai = 0, fi = 0;
    const usedA: Actor[] = [], usedF: Fx[] = [];
    for (const cd of st.cards) {
      const wx = cd.x + o[0], wy = cd.y + o[1], wz = cd.z + o[2];
      const face = cd.face ?? "cam";
      if (cd.lit) {
        const a = this.actor(ai++);
        a.r = this.pool.req(cd.key, cd.cw, cd.ch, 1, cd.draw);
        a.mesh.visible = true;
        a.mesh.position.set(wx, wy + (cd.yOff ?? 0), wz);
        const yaw = typeof face === "number" ? face : Math.atan2(cam.position.x - wx, cam.position.z - wz);
        a.mesh.rotation.set(0, yaw, cd.rot ?? 0);
        a.mesh.scale.set(cd.mirror ? -cd.w : cd.w, cd.h, 1);
        a.mesh.castShadow = false;
        usedA.push(a);
      } else {
        const e = this.fx(fi++);
        e.r = this.pool.req(cd.key, cd.cw, cd.ch, 1, cd.draw);
        e.use(!!cd.soft);
        e.mesh.visible = true;
        e.mesh.position.set(wx, wy + (cd.anchor === "bottom" ? cd.h / 2 : 0), wz);
        if (face === "flat") e.mesh.rotation.set(-Math.PI / 2, 0, cd.rot ?? 0);
        else if (typeof face === "number") e.mesh.rotation.set(0, face, cd.rot ?? 0);
        else if (face === "cam") e.mesh.rotation.set(0, Math.atan2(cam.position.x - wx, cam.position.z - wz), cd.rot ?? 0);
        else { e.mesh.quaternion.copy(cam.quaternion); e.mesh.rotateZ(cd.rot ?? 0); }
        e.mesh.scale.set(cd.mirror ? -cd.w : cd.w, cd.h, 1);
        const k = cd.glow ? [1, 1, 1] : tint;
        e.mat.color.setRGB(k[0], k[1], k[2]); e.soft.color.setRGB(k[0], k[1], k[2]);
        e.mat.fog = false; e.soft.fog = false;
        usedF.push(e);
      }
    }
    for (let i = ai; i < this.actors.length; i++) this.actors[i].mesh.visible = false;
    for (let i = fi; i < this.fxs.length; i++) this.fxs[i].mesh.visible = false;
    this.pool.flush();
    for (const a of usedA) a.bind();
    for (const e of usedF) e.bind();
    return { shot: s, focus, light: s.light };
  }
}
