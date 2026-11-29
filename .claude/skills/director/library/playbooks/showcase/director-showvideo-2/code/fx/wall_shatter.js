// [Bibliothek] Projizierte Wand + radialer Wanddurchbruch (Director Showvideo 2, html/scene3.js setup/buildShards/placeShards,
// F36/F39, L0093/L0094). Herausgelöst und parametrisiert, Zahlen 1:1 aus dem abgenommenen Code.
//
// Idee: Die Folgeszene ist ein fertiger Render (hier: Game Boy aus Blender). Dessen Hintergrund-Frame wird aus der END-Pose der
// Kamera auf die 3D-Wand projiziert (unbeleuchteter Shader, NoColorSpace) -> im letzten Frame deckt sich die Wand pixelgenau
// mit dem Render (gemessen: Median-Abweichung 1,7/255). Beim Einschlag zerbricht genau diese Wand in Scherben, die ihr Wandstück
// mitnehmen; hinter den Scherben läuft der Render (pro Unterbild komponiert, siehe subframe_blur.js).
//
//   import * as THREE from 'three'; import { projectedMaterial, buildShards, placeShards } from './wall_shatter.js';
//   const vp = new THREE.Matrix4().multiplyMatrices(cam.projectionMatrix, cam.matrixWorldInverse);   // Kamera in END-Pose!
//   wall.material = projectedMaterial(THREE, bgTexture, vp);
//   const shards = buildShards(THREE, scene, bgTexture, vp, { wallX: 7.2, impact });   // Wand mit Normale -x bei x = wallX
//   placeShards(shards, t, tBreak, cam);
// bgTexture: THREE.Texture, colorSpace = THREE.NoColorSpace, wrap MirroredRepeat, LinearFilter, ohne Mipmaps.

const H = (n) => { const x = Math.sin(n * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };

export function projectedMaterial(THREE, map, vp, opacity = 1) {
  return new THREE.ShaderMaterial({ uniforms: { map: { value: map }, vp: { value: vp }, op: { value: opacity } }, transparent: true, depthWrite: false,
    vertexShader: 'varying vec3 wp; void main(){ vec4 w = modelMatrix * vec4(position,1.0); wp = w.xyz; gl_Position = projectionMatrix * viewMatrix * w; }',
    fragmentShader: 'uniform sampler2D map; uniform mat4 vp; uniform float op; varying vec3 wp; void main(){ vec4 p = vp * vec4(wp,1.0); vec2 uv = p.xy / p.w * 0.5 + 0.5; gl_FragColor = vec4(texture2D(map, uv).rgb, op); }' });
}

// Ringe: 12 Radien (Welt-Einheiten) x 16 Segmente, Ringe gegeneinander verdreht (+0.17 rad je Ring), Radius ±8 % Zufall,
// Scherbendicke TH 0.07. Ergebnis im Video: 336 Scherben.
export function buildShards(THREE, scene, map, vp, { wallX, impact, RR = [0, 0.22, 0.5, 0.85, 1.3, 1.85, 2.5, 3.3, 4.3, 5.5, 7.0, 9.6], NS = 16, TH = 0.07, light = [-0.7, 0.6, -0.4] } = {}) {
  const v = [];
  for (let k = 0; k < RR.length; k++) { v.push([]); for (let j = 0; j < NS; j++) { const a = (j + (k ? 0.4 * (H(k * 31 + j * 7) - 0.5) : 0)) / NS * Math.PI * 2 + k * 0.17, r = RR[k] * (k ? 1 + 0.16 * (H(k * 13 + j * 3) - 0.5) : 0); v[k].push([impact.z + Math.cos(a) * r, impact.y + Math.sin(a) * r]); } }
  const tris = [];
  for (let j = 0; j < NS; j++) tris.push([v[0][0], v[1][j], v[1][(j + 1) % NS]]);
  for (let k = 1; k < RR.length - 1; k++) for (let j = 0; j < NS; j++) { const a = v[k][j], b = v[k][(j + 1) % NS], c = v[k + 1][(j + 1) % NS], d = v[k + 1][j];
    if (H(k * 5 + j) > 0.5) tris.push([a, b, c], [a, c, d]); else tris.push([a, b, d], [b, c, d]); }
  const L = light.map((x) => x / Math.hypot(...light));
  const mat = new THREE.ShaderMaterial({ uniforms: { map: { value: map }, vp: { value: vp } }, side: THREE.DoubleSide,
    vertexShader: 'attribute vec3 aRest; attribute float aSide; varying vec3 vR; varying float vS; varying vec3 vN; void main(){ vR = aRest; vS = aSide; vN = normalize(mat3(modelMatrix) * normal); gl_Position = projectionMatrix * modelViewMatrix * vec4(position,1.0); }',
    // Scherbe trägt ihr Wandstück (Projektion der RUHE-Position), Lambert-Abschattung relativ zur Wandnormale, Kanten 66 % dunkler
    fragmentShader: `uniform sampler2D map; uniform mat4 vp; varying vec3 vR; varying float vS; varying vec3 vN; void main(){ vec4 p = vp * vec4(vR,1.0); vec2 uv = p.xy / p.w * 0.5 + 0.5; vec3 L = vec3(${L.join(',')}); float sh = 1.0 + 0.6 * (dot(vN, L) - dot(vec3(-1.0,0.0,0.0), L)); vec3 c = texture2D(map, uv).rgb * clamp(sh, 0.45, 1.25) * mix(1.0, 0.66, vS); gl_FragColor = vec4(c, 1.0); }` });
  const shards = [];
  tris.forEach((tr, i) => {
    const P3 = tr.map(([a, b]) => new THREE.Vector3(wallX, b, a)), C = P3[0].clone().add(P3[1]).add(P3[2]).multiplyScalar(1 / 3);
    const pos = [], nor = [], rest = [], side = [];
    const add = (p, n, sd) => { pos.push(p.x - C.x, p.y - C.y, p.z - C.z); nor.push(n.x, n.y, n.z); rest.push(p.x, p.y, p.z); side.push(sd); };
    const back = P3.map((p) => p.clone().add(new THREE.Vector3(TH, 0, 0)));
    P3.forEach((p) => add(p, new THREE.Vector3(-1, 0, 0), 0)); back.forEach((p) => add(p, new THREE.Vector3(1, 0, 0), 1));
    for (let e = 0; e < 3; e++) { const a = P3[e], b = P3[(e + 1) % 3], a2 = back[e], b2 = back[(e + 1) % 3]; const m = a.clone().add(b).multiplyScalar(0.5);
      const n = new THREE.Vector3(0, b.y - a.y, b.z - a.z).cross(new THREE.Vector3(1, 0, 0)).normalize(); if (n.dot(m.clone().sub(C)) < 0) n.negate();
      [a, b, b2, a, b2, a2].forEach((p) => add(p, n, 1)); }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(nor, 3));
    g.setAttribute('aRest', new THREE.Float32BufferAttribute(rest, 3)); g.setAttribute('aSide', new THREE.Float32BufferAttribute(side, 1));
    const m = new THREE.Mesh(g, mat); m.position.copy(C); m.visible = false; scene.add(m);
    const da = C.z - impact.z, db = C.y - impact.y, r = Math.hypot(da, db) + 1e-4;
    shards.push({ m, C, r, da: da / r, db: db / r, h: H(i * 1.7), ax: new THREE.Vector3(H(i * 2.3) - 0.5, H(i * 3.7) - 0.5, H(i * 5.1) - 0.5).normalize() });
  });
  return shards;
}

// Flug: Verzögerung 0.018 s pro Welt-Einheit Abstand vom Einschlag (Bruch läuft radial), Richtung zur Kamera (-x) 7..19 schnell,
// innen schneller; radial 1.8 + 0.95 r + 2.5 e^(-r/2); Schwerkraft 4.5 (0.5 g u^2 mit g = 9); Drehung (3..10)*(1+e^(-r/2.5)) rad/s,
// in den ersten 1/8 s eingeblendet. Scherben hinter der Kamera (x < cam.x + 1.2) werden ausgeblendet.
export function placeShards(shards, t, tBreak, cam) {
  const on = t > tBreak - 0.001;
  for (const s of shards) {
    const u = Math.max(0, t - tBreak - s.r * 0.018); s.m.visible = on;
    if (!on) continue;
    const vx = (7 + 12 * Math.exp(-s.r / 2)) * (0.7 + 0.6 * s.h), vo = (1.8 + 0.95 * s.r + 2.5 * Math.exp(-s.r / 2)) * (0.65 + 0.7 * s.h), sp = (3 + 7 * s.h) * (1 + Math.exp(-s.r / 2.5));
    s.m.position.set(s.C.x - vx * u, s.C.y + vo * s.db * u - 4.5 * u * u, s.C.z + vo * s.da * u);
    s.m.quaternion.setFromAxisAngle(s.ax, sp * u * Math.min(1, u * 8));
    if (s.m.position.x < cam.position.x + 1.2) s.m.visible = false;
  }
}
