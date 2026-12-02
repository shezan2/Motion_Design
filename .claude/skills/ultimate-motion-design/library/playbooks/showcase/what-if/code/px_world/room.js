/* Office room around the pinboard (Nutzer 08.11.), voxel style like a 3D-world creator's desk scene, all geometry in code.
 * Board-local units (1 u ~ 5.5 cm): pinboard centre (0,0,0) on the back wall (z = 0), +z towards the viewer.
 *   desk top y = -16 (z 0.5..15), monitor screen centre SCREEN (front face z = 6.9), voxel Nutzer sits right of it
 *   (x ~ 4.5, z ~ 21) with his back to the camera, types "make me a cool motion video" into Claude Code.
 * The screen is a 1600x900 canvas texture; the same canvas is drawn full-frame after the camera dives in.
 */
import * as THREE from 'three';
const C = window.Curves;

export const SCREEN = { x: -3, y: -9.6, z: 6.92, w: 15, h: 8.4375 };
const DESK_Y = -16;

function box(w, h, d, color, opts = {}) {
  const m = new THREE.Mesh(new THREE.BoxGeometry(w, h, d),
    new THREE.MeshStandardMaterial({ color, roughness: opts.rough ?? 0.8, metalness: opts.metal ?? 0, emissive: opts.emissive ?? 0x000000, emissiveIntensity: opts.ei ?? 1 }));
  m.castShadow = opts.cast ?? true; m.receiveShadow = true; return m;
}
const at = (m, x, y, z) => { m.position.set(x, y, z); return m; };

function canvasTex(w, h, paint) {
  const cv = document.createElement('canvas'); cv.width = w; cv.height = h; paint(cv.getContext('2d'), w, h);
  const t = new THREE.CanvasTexture(cv); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t;
}

export function buildRoom(parent) {
  const R = { parts: {} };
  // ---- back wall (dark warm plaster) + floor
  const wallTex = canvasTex(1024, 1024, (g, w, h) => {
    g.fillStyle = '#3a2219'; g.fillRect(0, 0, w, h);
    for (let i = 0; i < 26000; i++) { g.fillStyle = `rgba(${C.hash(i) > 0.5 ? '255,220,190' : '0,0,0'},${0.035 * C.hash(i * 1.3)})`; g.fillRect(C.hash(i * 2.1) * w, C.hash(i * 3.7) * h, 2, 2); }
  });
  wallTex.wrapS = wallTex.wrapT = THREE.RepeatWrapping; wallTex.repeat.set(4, 2);
  const wall = new THREE.Mesh(new THREE.PlaneGeometry(220, 110), new THREE.MeshStandardMaterial({ map: wallTex, roughness: 0.95 }));
  wall.position.set(0, -10, -0.45); wall.receiveShadow = true; parent.add(wall);
  const floorTex = canvasTex(1024, 1024, (g, w, h) => {
    for (let r = 0; r < 16; r++) { g.fillStyle = r % 2 ? '#3b2116' : '#432619'; g.fillRect(0, r * h / 16, w, h / 16);
      g.fillStyle = 'rgba(0,0,0,0.35)'; g.fillRect(0, r * h / 16, w, 2); }
  });
  floorTex.wrapS = floorTex.wrapT = THREE.RepeatWrapping; floorTex.repeat.set(3, 3);
  const floor = new THREE.Mesh(new THREE.PlaneGeometry(220, 120), new THREE.MeshStandardMaterial({ map: floorTex, roughness: 0.85 }));
  floor.rotation.x = -Math.PI / 2; floor.position.set(0, -29.6, 50); floor.receiveShadow = true; parent.add(floor);

  // ---- pinboard frame (wood) around the 24 x 14 cork
  const wood = 0x6b3f22;
  parent.add(at(box(25.4, 0.7, 0.9, wood), 0, 7.35, 0.1), at(box(25.4, 0.7, 0.9, wood), 0, -7.35, 0.1),
    at(box(0.7, 14, 0.9, wood), -12.35, 0, 0.1), at(box(0.7, 14, 0.9, wood), 12.35, 0, 0.1));

  // ---- desk
  const deskCol = 0xa4582e;
  parent.add(at(box(42, 0.9, 15, deskCol, { rough: 0.6 }), -2, DESK_Y - 0.45, 7.8));
  for (const [x, z] of [[-22, 1.5], [18, 1.5], [-22, 14], [18, 14]]) parent.add(at(box(1.2, 13.2, 1.2, 0x5a2f18), x, DESK_Y - 7.5, z));

  // ---- monitor (voxel: dark bezel, stand, base) with the Claude Code screen
  const S = SCREEN;
  parent.add(at(box(S.w + 1.0, S.h + 1.0, 0.8, 0x1b1b1d, { rough: 0.5 }), S.x, S.y, S.z - 0.42));
  parent.add(at(box(1.6, 3.2, 0.9, 0x2a2a2d), S.x, DESK_Y + 1.6, S.z - 1.4), at(box(6, 0.4, 3.5, 0x2a2a2d), S.x, DESK_Y + 0.2, S.z - 1.2));
  const scv = document.createElement('canvas'); scv.width = 1600; scv.height = 900;
  const stex = new THREE.CanvasTexture(scv); stex.colorSpace = THREE.SRGBColorSpace; stex.anisotropy = 8;
  const screen = new THREE.Mesh(new THREE.PlaneGeometry(S.w, S.h), new THREE.MeshBasicMaterial({ map: stex, toneMapped: false }));
  screen.position.set(S.x, S.y, S.z + 0.01); parent.add(screen);
  R.screenCanvas = scv; R.screenTex = stex;
  const glow = new THREE.PointLight(0xcfd8ff, 30, 26, 2); glow.position.set(S.x, S.y, S.z + 5); parent.add(glow);

  // ---- keyboard (voxel keys), mouse, red speaker, mug, lamp, plant
  const kb = new THREE.Group(); kb.add(at(box(11, 0.5, 3.8, 0xe8e2d6), 0, 0.25, 0));
  for (let r = 0; r < 4; r++) for (let c = 0; c < 14; c++) kb.add(at(box(0.6, 0.35, 0.6, (r + c) % 7 === 0 ? 0xe2553f : 0x2b2622), -4.9 + c * 0.75, 0.65, -1.2 + r * 0.8));
  kb.position.set(0.8, DESK_Y, 11.6); kb.rotation.y = 0.3; parent.add(kb);
  parent.add(at(box(1.1, 0.5, 1.7, 0xe8e2d6), 7.8, DESK_Y + 0.25, 12.6));
  const spk = new THREE.Group(); spk.add(at(box(2.8, 3.8, 2.6, 0xc61f2a), 0, 1.9, 0)); spk.add(at(box(1.2, 1.2, 0.2, 0x5a0b10), 0, 2.2, 1.35));
  spk.position.set(-12.5, DESK_Y, 9.5); spk.rotation.y = 0.25; parent.add(spk);
  parent.add(at(box(1.6, 2.0, 1.6, 0xeee6da), 9, DESK_Y + 1.0, 11), at(box(0.5, 1.0, 0.4, 0xeee6da), 10.0, DESK_Y + 1.2, 11));
  const lamp = new THREE.Group();
  lamp.add(at(box(3.4, 0.5, 3.4, 0xe07a1f), 0, 0.25, 0), at(box(0.6, 4.2, 0.6, 0xe07a1f), 0, 2.6, 0));
  const shadeMat = { emissive: 0xffb22e, ei: 1.6, rough: 0.5 };
  lamp.add(at(box(5.2, 0.9, 5.2, 0xffc23a, shadeMat), 0, 4.9, 0), at(box(4.0, 0.9, 4.0, 0xffc23a, shadeMat), 0, 5.8, 0), at(box(2.6, 0.7, 2.6, 0xffc23a, shadeMat), 0, 6.6, 0));
  lamp.position.set(-17, DESK_Y, 6.5); parent.add(lamp);
  const lampLight = new THREE.PointLight(0xffa64a, 420, 60, 2); lampLight.position.set(-17, DESK_Y + 4, 7); lampLight.castShadow = true;
  lampLight.shadow.mapSize.set(1024, 1024); lampLight.shadow.bias = -0.002; parent.add(lampLight);
  const plant = new THREE.Group(); plant.add(at(box(2.8, 2.6, 2.8, 0xb5532b), 0, 1.3, 0));
  for (let i = 0; i < 26; i++) { const a = C.hash(i * 1.7) * 6.28, r = C.hash(i * 2.9) * 2.2, y = 3 + C.hash(i * 4.1) * 4;
    plant.add(at(box(0.9, 0.9, 0.9, C.hash(i) > 0.5 ? 0x3f8a2e : 0x2f6d24), Math.cos(a) * r, y, Math.sin(a) * r)); }
  plant.position.set(13, DESK_Y, 5); parent.add(plant);

  // ---- wall decor: bookshelf (left), red/teal stripes (right) - a 3D-world creator's room language
  const shelf = new THREE.Group();
  for (const y of [0, 6]) shelf.add(at(box(16, 0.6, 3.2, 0x4a2a17), 0, y, 0));
  const bookCols = [0xc0392b, 0x2e86ab, 0xe1b12c, 0x6d4c41, 0x8e44ad, 0x16a085, 0xd35400, 0xecf0f1];
  for (const y of [0, 6]) { let x = -7.4; let i = 0; while (x < 7.2) { const w = 0.6 + C.hash(i * 3.1 + y) * 0.6, h = 3.2 + C.hash(i * 5.3 + y) * 1.8;
    shelf.add(at(box(w, h, 2.4, bookCols[(i + y) % bookCols.length]), x + w / 2, y + 0.3 + h / 2, 0)); x += w + 0.08; i++; } }
  shelf.position.set(-31, 3, 1.6); parent.add(shelf);
  for (let i = 0; i < 9; i++) parent.add(at(box(10, 0.7, 0.3, i % 2 ? 0x18a39a : 0xc8283a, { emissive: i % 2 ? 0x0a4a46 : 0x5a0c14, ei: 0.6, cast: false }), 30, 5 - i * 1.5, -0.2));

  // ---- chair + voxel Nutzer (from behind): orange hair, black cap backwards with red band, black tee, dark jeans
  const fig = new THREE.Group();
  fig.add(at(box(8, 1, 7, 0x2b1a12), 0, -19.5, 0));                           // seat
  fig.add(at(box(8, 10, 1, 0x2b1a12), 0, -14, 3.6));                         // backrest (towards camera)
  for (const [x, z] of [[-3.5, -3], [3.5, -3], [-3.5, 3], [3.5, 3]]) fig.add(at(box(0.8, 9.6, 0.8, 0x1d120c), x, -24.8, z));
  fig.add(at(box(6.2, 7.2, 3.8, 0x151515), 0, -15.3, 0.6));                  // torso (black tee)
  fig.add(at(box(6.4, 1.2, 4.0, 0x1f2b3a), 0, -19.0, 0.4));                  // jeans at the seat
  fig.add(at(box(2.6, 1.6, 7, 0x1f2b3a), -1.6, -18.6, -3.3), at(box(2.6, 1.6, 7, 0x1f2b3a), 1.6, -18.6, -3.3));   // thighs
  const head = new THREE.Group(); head.position.set(0, -8.6, 0.4);
  head.add(at(box(6.4, 6.0, 6.0, 0xe8a77c), 0, 0, 0));                        // skin block
  head.add(at(box(6.8, 4.6, 6.4, 0xd8641e), 0, 0.9, 0.2));                    // orange hair (back + sides)
  for (let i = 0; i < 10; i++) head.add(at(box(1.1, 1.1, 1.1, C.hash(i) > 0.5 ? 0xe5752a : 0xc4561a), -3 + C.hash(i * 2.2) * 6, -1.6 + C.hash(i * 3.3) * 2, 3.3));   // hair tufts at the neck
  head.add(at(box(7.0, 1.8, 6.6, 0x111111), 0, 3.6, 0), at(box(7.1, 0.7, 6.7, 0xc61f2a), 0, 2.6, 0));   // cap + red band
  head.add(at(box(3.6, 0.5, 2.6, 0x111111), 0, 2.8, 4.4));                    // brim, backwards
  fig.add(head);
  const armL = new THREE.Group(), armR = new THREE.Group();
  for (const [arm, x] of [[armL, -3.6], [armR, 3.6]]) {
    arm.add(at(box(1.8, 1.8, 6.5, 0x151515), 0, 0, -2.6), at(box(1.6, 1.6, 1.8, 0xe8a77c), 0, -0.2, -6.4));
    arm.position.set(x, -13.6, 0); arm.rotation.x = 0.35; fig.add(arm);
  }
  head.scale.setScalar(0.8); head.position.y = -9.2;
  fig.position.set(3.5, 0, 22.5); fig.rotation.y = 0.36;                   // Nutzer 08.11. (3): right of the screen, turned to it
  parent.add(fig);
  // warm ceiling fill over the chair + a soft key on the figure from the right (he must read from behind)
  const fill = new THREE.PointLight(0xffc49a, 900, 90, 2); fill.position.set(4, 6, 40); parent.add(fill);
  const back = new THREE.SpotLight(0xffd7b0, 1400, 0, 0.5, 0.6, 2); back.position.set(-6, 14, 50); back.target.position.set(3.5, -12, 20);
  back.castShadow = true; back.shadow.mapSize.set(2048, 2048); back.shadow.bias = -0.0008; parent.add(back, back.target);
  R.parts = { fig, head, armL, armR };
  return R;
}

// ---------------------------------------------------------------- screen (Claude Code look, typed prompt, output)
const PROMPT = 'make me a cool motion video';
function rr(g, x, y, w, h, r) { g.beginPath(); g.roundRect(x, y, w, h, r); }

// Claude desktop app, Code tab - rebuilt after Nutzer's screenshots (08.11.): macOS menu bar, dark sidebar
// (New / Search / Artifacts / Customize / More, Remote Control, one session, "Nutzer · Max"), empty "New session"
// with the pixel mascot + two cards, input bar at the bottom with the model row underneath.
export const UI = { barX: 390, barY: 790, barW: 1120, barH: 48, textX: 446, font: '400 19px "InterR"' };
const UIC = { bg: '#1a1a1a', side: '#1f1f1f', line: '#2c2c2c', card: '#1d1d1d', cardLine: '#2e2e2e', text: '#ececec', dim: '#9a9a9a', faint: '#6f6f6f', blue: '#5aa2ff', orange: '#d97757' };
export function promptCursorX(g, n) {               // canvas x of the cursor after n (fractional) typed chars
  g.font = UI.font; const i = Math.floor(n), a = g.measureText(PROMPT.slice(0, i)).width;
  const b = i < PROMPT.length ? g.measureText(PROMPT.slice(0, i + 1)).width : a;
  return UI.textX + a + (b - a) * (n - i);
}
function icon(g, kind, x, y, s = 1, col = UIC.text) {
  g.save(); g.translate(x, y); g.scale(s, s); g.strokeStyle = col; g.fillStyle = col; g.lineWidth = 1.6; g.lineCap = 'round'; g.lineJoin = 'round';
  g.beginPath();
  if (kind === 'plus') { g.moveTo(-7, 0); g.lineTo(7, 0); g.moveTo(0, -7); g.lineTo(0, 7); }
  if (kind === 'search') { g.arc(-1.5, -1.5, 6, 0, 7); g.moveTo(3, 3); g.lineTo(7.5, 7.5); }
  if (kind === 'artifacts') { g.roundRect(-6, -4, 10, 12, 2); g.moveTo(-2, -4); g.lineTo(-2, -7); g.lineTo(8, -7); g.lineTo(8, 5); g.lineTo(4, 5); }
  if (kind === 'bag') { g.roundRect(-8, -4, 16, 11, 2); g.moveTo(-3, -4); g.lineTo(-3, -7); g.lineTo(3, -7); g.lineTo(3, -4); }
  if (kind === 'dots') { g.stroke(); g.beginPath(); for (const dx of [-5, 0, 5]) { g.moveTo(dx + 1.3, 0); g.arc(dx, 0, 1.3, 0, 7); } g.fill(); g.restore(); return; }
  if (kind === 'monitor') { g.roundRect(-7, -6, 14, 9, 1.5); g.moveTo(-3, 6); g.lineTo(3, 6); }
  if (kind === 'chev') { g.moveTo(-3.5, -1.5); g.lineTo(0, 2); g.lineTo(3.5, -1.5); }
  if (kind === 'folder') { g.moveTo(-8, -5); g.lineTo(-3, -5); g.lineTo(-1, -3); g.lineTo(8, -3); g.lineTo(8, 6); g.lineTo(-8, 6); g.closePath(); }
  if (kind === 'laptop') { g.roundRect(-6, -6, 12, 8, 1.5); g.moveTo(-8.5, 5); g.lineTo(8.5, 5); }
  if (kind === 'mic') { g.roundRect(-3, -8, 6, 10, 3); g.moveTo(-6, -1); g.quadraticCurveTo(-6, 5, 0, 5); g.quadraticCurveTo(6, 5, 6, -1); g.moveTo(0, 5); g.lineTo(0, 8); }
  if (kind === 'enter') { g.moveTo(7, -6); g.lineTo(7, 2); g.lineTo(-6, 2); g.moveTo(-3, -1.5); g.lineTo(-6.5, 2); g.lineTo(-3, 5.5); }
  if (kind === 'gear') { g.arc(0, 0, 3, 0, 7); g.moveTo(8, 0); for (let k = 0; k <= 16; k++) { const a = k / 16 * 6.283, r = k % 2 ? 8 : 6.2; g.lineTo(Math.cos(a) * r, Math.sin(a) * r); } }
  if (kind === 'term') { g.moveTo(-7, -5); g.lineTo(-2, 0); g.lineTo(-7, 5); g.moveTo(0, 6); g.lineTo(7, 6); }
  if (kind === 'globe') { g.arc(0, 0, 8, 0, 7); g.moveTo(-8, 0); g.lineTo(8, 0); g.ellipse(0, 0, 3.5, 8, 0, 0, 7); }
  if (kind === 'side') { g.roundRect(-8, -6.5, 16, 13, 2.5); g.moveTo(-3, -6.5); g.lineTo(-3, 6.5); }
  if (kind === 'code') { g.moveTo(-4, -5); g.lineTo(-8, 0); g.lineTo(-4, 5); g.moveTo(4, -5); g.lineTo(8, 0); g.lineTo(4, 5); g.moveTo(1.5, -7); g.lineTo(-1.5, 7); }
  if (kind === 'chat') { g.roundRect(-8, -7, 14, 11, 4); g.moveTo(-1, 4); g.arc(4, 4, 4, 0, 7); }
  if (kind === 'back') { g.moveTo(3, -6); g.lineTo(-3, 0); g.lineTo(3, 6); }
  if (kind === 'fwd') { g.moveTo(-3, -6); g.lineTo(3, 0); g.lineTo(-3, 6); }
  g.stroke(); g.restore();
}
function mascot(g, x, y, px) {          // the little pixel creature above the cards
  const M = ['.XXXXXX.', 'XX.XX.XX', 'XXXXXXXX', '.X.XX.X.', '.X....X.'];
  g.fillStyle = UIC.orange;
  M.forEach((row, r) => [...row].forEach((c, k) => { if (c === 'X') g.fillRect(x + k * px, y + r * px, px + 0.5, px + 0.5); }));
}
function paintApp(g, t, T) {          // the app window in app coords (0..1600 x 30..900)
  const W = 1600, H = 900;
  g.textBaseline = 'middle'; g.textAlign = 'left';
  // window
  g.fillStyle = UIC.bg; g.fillRect(0, 30, W, H - 30);
  g.fillStyle = UIC.side; g.fillRect(0, 30, 300, H - 30); g.fillStyle = UIC.line; g.fillRect(300, 30, 1, H - 30);
  [['#ff5f57', 22], ['#febc2e', 44], ['#28c840', 66]].forEach(([c, x]) => { g.fillStyle = c; g.beginPath(); g.arc(x, 56, 6.5, 0, 7); g.fill(); });
  icon(g, 'side', 104, 56, 1, UIC.dim); icon(g, 'back', 136, 56, 1, UIC.dim); icon(g, 'fwd', 160, 56, 1, UIC.faint);
  g.fillStyle = '#2c2c2c'; g.beginPath(); g.roundRect(228, 41, 62, 30, 8); g.fill(); g.fillStyle = '#3a3a3a'; g.beginPath(); g.roundRect(260, 43, 28, 26, 7); g.fill();
  icon(g, 'chat', 244, 57, 0.9, UIC.dim); icon(g, 'code', 274, 56, 0.85, UIC.text);
  // sidebar items
  g.fillStyle = '#2d2d2d'; g.beginPath(); g.roundRect(10, 84, 280, 34, 8); g.fill();
  g.font = '400 17px "InterR"';
  [['plus', 'New', 101], ['search', 'Search', 140], ['artifacts', 'Artifacts', 176], ['bag', 'Customize', 212], ['dots', 'More', 248]].forEach(([ic, label, y]) => {
    icon(g, ic, 34, y, 0.95, UIC.text); g.fillStyle = UIC.text; g.fillText(label, 58, y + 1); });
  g.fillStyle = UIC.dim; g.font = '400 14px "InterR"'; g.fillText('Remote Control', 22, 302); icon(g, 'monitor', 140, 302, 0.85, UIC.dim); icon(g, 'chev', 162, 302, 0.9, UIC.dim);
  g.fillStyle = UIC.text; g.font = '400 16px "InterR"'; g.fillText('Hook v20 camera pass', 22, 340);
  g.fillStyle = UIC.line; g.fillRect(0, 852, 300, 1);
  g.fillStyle = '#3a3a3a'; g.beginPath(); g.arc(34, 876, 11, 0, 7); g.fill();
  g.fillStyle = UIC.text; g.font = '500 12px "InterM"'; g.textAlign = 'center'; g.fillText('T', 34, 877); g.textAlign = 'left';
  g.font = '400 16px "InterR"'; g.fillText('Nutzer', 54, 877); g.fillStyle = UIC.dim; g.font = '400 14px "InterR"'; g.fillText('·  Max', 86, 877); icon(g, 'chev', 136, 877, 0.9, UIC.dim);
  icon(g, 'gear', 272, 876, 0.95, UIC.dim);
  // header
  const sent = t >= T.enter;
  g.fillStyle = UIC.dim; g.font = '400 16px "InterR"'; g.fillText(sent ? 'Cool motion video' : 'New session', 332, 57);
  g.fillStyle = UIC.blue; g.textAlign = 'right'; g.fillText("What's new", 1494, 57); g.textAlign = 'left';
  icon(g, 'term', 1524, 57, 0.9, UIC.text); icon(g, 'globe', 1566, 57, 0.95, UIC.text);
  // input bar + model row
  const n = C.clamp((t - T.type0) / (T.type1 - T.type0), 0, 1) * PROMPT.length;
  const typed = sent ? '' : PROMPT.slice(0, Math.floor(n));
  g.fillStyle = '#262626'; g.strokeStyle = '#363636'; g.lineWidth = 1.2; g.beginPath(); g.roundRect(UI.barX, UI.barY, UI.barW, UI.barH, 14); g.fill(); g.stroke();
  const by = UI.barY + UI.barH / 2;
  icon(g, 'plus', 418, by, 0.85, UIC.dim);
  g.font = UI.font;
  if (typed) { g.fillStyle = UIC.text; g.fillText(typed, UI.textX, by + 1); }
  else { g.fillStyle = UIC.faint; g.fillText('Describe a task or ask a question', UI.textX, by + 1); }
  if (!sent && t > T.type0 - 0.4 && Math.floor(t * 2.4) % 2 === 0) { const cx = typed ? UI.textX + g.measureText(typed).width + 1 : UI.textX; g.fillStyle = UIC.text; g.fillRect(cx, by - 11, 1.6, 22); }
  if (typed) icon(g, 'enter', 1452, by, 0.95, UIC.text);
  icon(g, 'mic', 1486, by, 0.95, UIC.text);
  const ry = 866; g.font = '400 16px "InterR"'; g.fillStyle = UIC.text;
  icon(g, 'laptop', 412, ry, 0.95); g.fillText('This computer', 432, ry); icon(g, 'chev', 556, ry, 0.9, UIC.dim);
  icon(g, 'folder', 586, ry, 0.9); g.fillText('Choose folder', 604, ry); icon(g, 'chev', 722, ry, 0.9, UIC.dim);
  g.textAlign = 'right'; g.fillStyle = UIC.dim; g.fillText('Auto', 1474, ry); g.fillText('Medium', 1428, ry); g.fillStyle = UIC.text; g.fillText('Opus 5.5', 1362, ry); g.textAlign = 'left';
  g.strokeStyle = UIC.blue; g.lineWidth = 2; g.beginPath(); g.arc(1496, ry, 7, -1.2 + t * 4, 3.6 + t * 4); g.stroke();
  if (!sent) {
    // empty session: mascot + two cards
    mascot(g, 1056, 356, 6);
    for (const [y, ic, label] of [[392, null, 'Select environment'], [448, 'folder', 'Choose a folder to work in']]) {
      g.fillStyle = UIC.card; g.strokeStyle = UIC.cardLine; g.lineWidth = 1; g.beginPath(); g.roundRect(780, y, 340, 44, 9); g.fill(); g.stroke();
      g.fillStyle = UIC.text; g.font = '400 17px "InterR"';
      if (ic) { icon(g, ic, 802, y + 22, 0.9); g.fillText(label, 822, y + 23); } else { g.fillText(label, 796, y + 23); icon(g, 'chev', 796 + g.measureText(label).width + 14, y + 23, 0.9, UIC.dim); }
    }
    g.textBaseline = 'alphabetic'; return null;
  }
  // conversation: the user's message (right), Claude's answer with the video player
  g.font = '400 18px "InterR"'; const mw = g.measureText(PROMPT).width;
  g.fillStyle = '#2c2c2c'; g.beginPath(); g.roundRect(1440 - mw - 36, 108, mw + 36, 46, 14); g.fill();
  g.fillStyle = UIC.text; g.fillText(PROMPT, 1440 - mw - 18, 132);
  mascot(g, 404, 186, 3.2);
  g.fillStyle = UIC.text; g.font = '400 18px "InterR"'; g.fillText("Sure! Here's your cool motion video:", 440, 196);
  g.textBaseline = 'alphabetic';
  return { x: 404, y: 228, w: 960, h: 540 };
}

// ---- desktop around the app (Nutzer 08.11. (4)): the Claude window is smaller, wallpaper + menu bar + Dock visible
export const WIN = { x: 320, y: 128, s: 0.6 };                 // app window (app coords 0..1600 x 30..900) on the desktop
const toC = (x, y) => [WIN.x + x * WIN.s, WIN.y + (y - 30) * WIN.s];
// the input bar in desktop-canvas px (the camera zooms onto it)
export const BAR = (() => { const [x, y] = toC(UI.barX, UI.barY); return { x, y, w: UI.barW * WIN.s, h: UI.barH * WIN.s }; })();
export function promptCursorC(g, n) { return WIN.x + promptCursorX(g, n) * WIN.s; }
export function wallpaper(g, ext) {
  const X0 = ext ? -1600 : 0, Y0 = ext ? -900 : 0, WW = ext ? 4800 : 1600, HH = ext ? 2700 : 900;
  const lg = g.createLinearGradient(0, 0, 1600, 900); lg.addColorStop(0, '#0b1a4a'); lg.addColorStop(0.55, '#2a3fb0'); lg.addColorStop(1, '#0d1338');
  g.fillStyle = lg; g.fillRect(X0, Y0, WW, HH);
  // soft macOS-like light waves
  const blob = (x, y, r, c) => { const rg = g.createRadialGradient(x, y, 0, x, y, r); rg.addColorStop(0, c); rg.addColorStop(1, 'rgba(0,0,0,0)'); g.fillStyle = rg; g.fillRect(X0, Y0, WW, HH); };
  blob(1250, 160, 620, 'rgba(120,170,255,0.55)'); blob(260, 820, 700, 'rgba(160,90,255,0.45)'); blob(1500, 900, 520, 'rgba(255,150,110,0.35)');
  g.save(); g.globalAlpha = 0.18; g.strokeStyle = '#cfe0ff'; g.lineWidth = 60;
  for (let i = 0; i < 3; i++) { g.beginPath(); g.moveTo(-200, 520 + i * 120); g.bezierCurveTo(400, 220 + i * 140, 1000, 900 + i * 60, 1800, 300 + i * 150); g.stroke(); }
  g.restore();
}
function menuBar(g) {
  // macOS Tahoe: transparent menu bar, white text with a soft shadow
  g.save(); g.shadowColor = 'rgba(0,0,0,0.35)'; g.shadowBlur = 6; g.shadowOffsetY = 1;
  g.fillStyle = '#ffffff'; g.textBaseline = 'middle'; g.textAlign = 'left';
  g.beginPath(); g.arc(24, 14, 6.5, 0, 7); g.fill();                                   // apple stand-in
  g.font = '600 14px "InterSB"'; g.fillText('Claude', 46, 14);
  g.font = '400 14px "InterR"'; let mx = 112; for (const m of ['File', 'Edit', 'View', 'Go', 'Window', 'Help']) { g.fillText(m, mx, 14); mx += g.measureText(m).width + 22; }
  g.textAlign = 'right'; g.fillText('Sun Nov 8  14:52', 1582, 14);
  g.strokeStyle = '#ffffff'; g.lineWidth = 1.5;
  g.beginPath(); g.roundRect(1428, 8, 23, 12, 3.5); g.stroke(); g.fillRect(1430.5, 10.5, 15, 7);                    // battery
  g.beginPath(); g.arc(1402, 19, 9, -2.4, -0.74); g.stroke(); g.beginPath(); g.arc(1402, 19, 5, -2.4, -0.74); g.stroke();   // wifi
  g.beginPath(); g.arc(1376, 13, 5, 0, 7); g.moveTo(1380, 17); g.lineTo(1384, 21); g.stroke();                 // spotlight
  g.beginPath(); g.roundRect(1346, 8, 18, 12, 6); g.stroke();                                                   // control centre
  g.restore(); g.textAlign = 'left';
}
// Dock in Liquid Glass (macOS 26): frosted pill that refracts the wallpaper (blurred, saturated, brighter),
// bright specular rim on top, darker rim below, soft drop shadow; glassy icons with a top sheen
function dock(g, t) {
  const n = 12, sz = 50, gap = 9, padX = 10, w = n * sz + (n - 1) * gap + 2 * padX, h = sz + 18, x0 = 800 - w / 2, y0 = 812, r = 24;
  const pill = () => { g.beginPath(); g.roundRect(x0, y0, w, h, r); };
  g.save(); g.shadowColor = 'rgba(0,0,0,0.35)'; g.shadowBlur = 30; g.shadowOffsetY = 10; g.fillStyle = 'rgba(255,255,255,0.02)'; pill(); g.fill(); g.restore();
  g.save(); pill(); g.clip();
  g.filter = 'blur(16px) saturate(1.7) brightness(1.18)';
  g.save(); g.translate(800, y0 + h / 2); g.scale(1.06, 1.25); g.translate(-800, -(y0 + h / 2)); wallpaper(g, false); g.restore();   // refraction: slightly magnified
  g.filter = 'none';
  const sheen = g.createLinearGradient(0, y0, 0, y0 + h); sheen.addColorStop(0, 'rgba(255,255,255,0.30)'); sheen.addColorStop(0.45, 'rgba(255,255,255,0.10)'); sheen.addColorStop(1, 'rgba(255,255,255,0.16)');
  g.fillStyle = sheen; g.fillRect(x0, y0, w, h);
  g.restore();
  const rim = g.createLinearGradient(0, y0, 0, y0 + h); rim.addColorStop(0, 'rgba(255,255,255,0.85)'); rim.addColorStop(0.5, 'rgba(255,255,255,0.18)'); rim.addColorStop(1, 'rgba(255,255,255,0.45)');
  g.strokeStyle = rim; g.lineWidth = 1.4; pill(); g.stroke();
  g.strokeStyle = 'rgba(255,255,255,0.25)'; g.lineWidth = 1; g.beginPath(); g.roundRect(x0 + 2.5, y0 + 2.5, w - 5, h - 5, r - 2.5); g.stroke();
  const tile = (i, draw, run) => { const x = x0 + padX + i * (sz + gap), y = y0 + 9;
    g.save(); g.shadowColor = 'rgba(0,0,0,0.28)'; g.shadowBlur = 8; g.shadowOffsetY = 3; g.fillStyle = '#000'; g.beginPath(); g.roundRect(x, y, sz, sz, 12); g.fill(); g.restore();
    g.save(); g.beginPath(); g.roundRect(x, y, sz, sz, 12); g.clip(); draw(x, y);
    const gl = g.createLinearGradient(0, y, 0, y + sz); gl.addColorStop(0, 'rgba(255,255,255,0.35)'); gl.addColorStop(0.5, 'rgba(255,255,255,0)'); g.fillStyle = gl; g.fillRect(x, y, sz, sz * 0.5);
    g.restore();
    g.strokeStyle = 'rgba(255,255,255,0.35)'; g.lineWidth = 1; g.beginPath(); g.roundRect(x + 0.5, y + 0.5, sz - 1, sz - 1, 11.5); g.stroke();
    if (run) { g.fillStyle = 'rgba(255,255,255,0.85)'; g.beginPath(); g.arc(x + sz / 2, y0 + h - 4, 1.8, 0, 7); g.fill(); } };
  const grad = (x, y, a, b) => { const lg = g.createLinearGradient(x, y, x, y + sz); lg.addColorStop(0, a); lg.addColorStop(1, b); g.fillStyle = lg; g.fillRect(x, y, sz, sz); };
  const mid = (x, y) => [x + sz / 2, y + sz / 2];
  tile(0, (x, y) => { grad(x, y, '#7fd0ff', '#1d6fe6'); g.fillStyle = '#eaf4ff'; g.beginPath(); g.moveTo(x + 27, y); g.bezierCurveTo(x + 22, y + 18, x + 30, y + 30, x + 25, y + sz); g.lineTo(x + sz, y + sz); g.lineTo(x + sz, y); g.fill();
    g.fillStyle = '#16304f'; g.fillRect(x + 14, y + 16, 3, 9); g.fillRect(x + 33, y + 16, 3, 9); g.lineWidth = 2.2; g.strokeStyle = '#16304f'; g.beginPath(); g.arc(x + 25, y + 26, 13, 0.5, 2.64); g.stroke(); }, true);   // finder-like
  tile(1, (x, y) => { grad(x, y, '#ffffff', '#e2e8f0'); const [cx, cy] = mid(x, y); const cg = g.createLinearGradient(0, y + 6, 0, y + 44); cg.addColorStop(0, '#36c6ff'); cg.addColorStop(1, '#1462f0'); g.fillStyle = cg; g.beginPath(); g.arc(cx, cy, 19, 0, 7); g.fill();
    g.fillStyle = '#ff3b30'; g.beginPath(); g.moveTo(cx + 11, cy - 11); g.lineTo(cx + 3, cy + 3); g.lineTo(cx - 3, cy - 3); g.fill(); g.fillStyle = '#fff'; g.beginPath(); g.moveTo(cx - 11, cy + 11); g.lineTo(cx + 3, cy + 3); g.lineTo(cx - 3, cy - 3); g.fill(); });
  tile(2, (x, y) => { grad(x, y, '#7cf68a', '#16b13a'); const [cx, cy] = mid(x, y); g.fillStyle = '#fff'; g.beginPath(); g.ellipse(cx, cy - 1, 16, 12.5, 0, 0, 7); g.fill(); g.beginPath(); g.moveTo(cx - 12, cy + 6); g.lineTo(cx - 16, cy + 14); g.lineTo(cx - 5, cy + 10); g.fill(); }, true);
  tile(3, (x, y) => { grad(x, y, '#6cc0ff', '#1769ea'); g.fillStyle = '#fff'; g.beginPath(); g.roundRect(x + 10, y + 15, 30, 21, 3); g.fill(); g.strokeStyle = '#2a7cf0'; g.lineWidth = 2; g.beginPath(); g.moveTo(x + 11, y + 16); g.lineTo(x + 25, y + 27); g.lineTo(x + 39, y + 16); g.stroke(); });
  tile(4, (x, y) => { g.fillStyle = '#fff'; g.fillRect(x, y, sz, sz); g.fillStyle = '#ff3b30'; g.font = '600 10px "InterSB"'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText('NOV', x + sz / 2, y + 10); g.fillStyle = '#1d1d1f'; g.font = '400 27px "InterR"'; g.fillText('8', x + sz / 2, y + 31); g.textAlign = 'left'; }, true);
  tile(5, (x, y) => { grad(x, y, '#fff6c8', '#ffd84d'); g.fillStyle = '#fff'; g.fillRect(x, y + 17, sz, sz - 17); g.strokeStyle = 'rgba(0,0,0,0.12)'; g.lineWidth = 1; for (let k = 0; k < 4; k++) { g.beginPath(); g.moveTo(x + 8, y + 25 + k * 6); g.lineTo(x + 42, y + 25 + k * 6); g.stroke(); } });
  tile(6, (x, y) => { grad(x, y, '#ff7a8e', '#f0213f'); const [cx, cy] = mid(x, y); g.fillStyle = '#fff'; g.fillRect(cx + 3, cy - 13, 3, 19); g.fillRect(cx + 3, cy - 13, 9, 3); g.beginPath(); g.ellipse(cx - 1, cy + 7, 6, 4.5, -0.3, 0, 7); g.fill(); });
  tile(7, (x, y) => { grad(x, y, '#b5bcc4', '#6d747c'); const [cx, cy] = mid(x, y); g.strokeStyle = '#f2f4f6'; g.lineWidth = 3.5; g.beginPath(); g.arc(cx, cy, 12, 0, 7); g.stroke();
    for (let k = 0; k < 8; k++) { const a = k / 8 * 6.283; g.beginPath(); g.moveTo(cx + Math.cos(a) * 14, cy + Math.sin(a) * 14); g.lineTo(cx + Math.cos(a) * 18, cy + Math.sin(a) * 18); g.stroke(); } g.beginPath(); g.arc(cx, cy, 4.5, 0, 7); g.stroke(); }, true);
  tile(8, (x, y) => { grad(x, y, '#2e2e33', '#0d0d10'); g.fillStyle = '#f0f0f0'; g.font = '400 17px "DepartureMono"'; g.textBaseline = 'middle'; g.fillText('>_', x + 9, y + 18); }, true);
  tile(9, (x, y) => { grad(x, y, '#e8896a', '#c4603f'); const [cx, cy] = mid(x, y); g.strokeStyle = '#fff6f0'; g.lineWidth = 3.6; g.lineCap = 'round'; for (let k = 0; k < 6; k++) { const a = k / 6 * Math.PI + 0.26; g.beginPath(); g.moveTo(cx - Math.cos(a) * 13, cy - Math.sin(a) * 13); g.lineTo(cx + Math.cos(a) * 13, cy + Math.sin(a) * 13); g.stroke(); } }, true);   // claude
  tile(10, (x, y) => { grad(x, y, '#fafafa', '#e6e6ea'); const [cx, cy] = mid(x, y); const cols = ['#ff9f0a', '#ffd60a', '#34c759', '#0a84ff', '#bf5af2', '#ff375f'];
    cols.forEach((c, k) => { const a = k / 6 * 6.283; g.fillStyle = c; g.globalAlpha = 0.85; g.beginPath(); g.ellipse(cx + Math.cos(a) * 8, cy + Math.sin(a) * 8, 9, 5, a, 0, 7); g.fill(); }); g.globalAlpha = 1; });
  // separator + trash
  const sx = x0 + padX + 11 * (sz + gap) - gap / 2 - 0.5; g.fillStyle = 'rgba(255,255,255,0.35)'; g.fillRect(sx, y0 + 12, 1, h - 24);
  tile(11, (x, y) => { grad(x, y, 'rgba(235,240,248,0.7)', 'rgba(190,200,215,0.7)'); g.strokeStyle = 'rgba(255,255,255,0.95)'; g.lineWidth = 2; g.beginPath(); g.moveTo(x + 15, y + 14); g.lineTo(x + 18, y + 40); g.lineTo(x + 32, y + 40); g.lineTo(x + 35, y + 14); g.stroke(); g.beginPath(); g.moveTo(x + 12, y + 14); g.lineTo(x + 38, y + 14); g.stroke(); });
}
// player rect (app coords) -> desktop coords
export function paintScreen(g, t, T, ext = false) {
  wallpaper(g, ext);
  menuBar(g);
  dock(g, t);
  // window shadow
  const ww = 1600 * WIN.s, wh = 870 * WIN.s;
  g.save(); g.shadowColor = 'rgba(0,0,0,0.6)'; g.shadowBlur = 50; g.shadowOffsetY = 18; g.fillStyle = '#1a1a1a';
  g.beginPath(); g.roundRect(WIN.x, WIN.y, ww, wh, 14); g.fill(); g.restore();
  g.save(); g.beginPath(); g.roundRect(WIN.x, WIN.y, ww, wh, 14); g.clip();
  g.translate(WIN.x, WIN.y); g.scale(WIN.s, WIN.s); g.translate(0, -30);
  const r = paintApp(g, t, T);
  g.restore();
  g.strokeStyle = 'rgba(255,255,255,0.12)'; g.lineWidth = 1; g.beginPath(); g.roundRect(WIN.x, WIN.y, ww, wh, 14); g.stroke();
  if (!r) return null;
  const [x, y] = toC(r.x, r.y); return { x, y, w: r.w * WIN.s, h: r.h * WIN.s };
}

// the slop: generic template motion - purple gradient, rainbow Comic text bouncing linearly, clip-art stars, lens flare
export function paintSlop(g, x, y, w, h, t) {
  g.save(); g.beginPath(); g.rect(x, y, w, h); g.clip();
  const gr = g.createLinearGradient(x, y, x + w, y + h); gr.addColorStop(0, '#6a3df0'); gr.addColorStop(1, '#2cb5e8');
  g.fillStyle = gr; g.fillRect(x, y, w, h);
  const k = w / 820;
  // cheap spinning stars
  for (let i = 0; i < 7; i++) {
    const sx = x + w * (0.1 + 0.8 * C.hash(i * 3.3)), sy = y + h * (0.15 + 0.7 * C.hash(i * 5.1)), r = (18 + 14 * C.hash(i)) * k;
    g.save(); g.translate(sx, sy); g.rotate(t * 2 + i); g.fillStyle = i % 2 ? '#ffe600' : '#ffffff'; g.beginPath();
    for (let j = 0; j < 10; j++) { const a = j * Math.PI / 5, rr2 = j % 2 ? r * 0.45 : r; g.lineTo(Math.cos(a) * rr2, Math.sin(a) * rr2); }
    g.fill(); g.restore();
  }
  // lens flare
  const fx = x + w * (0.2 + 0.6 * ((t * 0.5) % 1)), fg = g.createRadialGradient(fx, y + h * 0.25, 0, fx, y + h * 0.25, 160 * k);
  fg.addColorStop(0, 'rgba(255,255,255,0.8)'); fg.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = fg; g.fillRect(x, y, w, h);
  // the title: linear bounce, rainbow fill, hard drop shadow
  const s = 1 + 0.08 * Math.abs(Math.sin(t * 5));
  g.save(); g.translate(x + w / 2, y + h * 0.36); g.scale(s, s);
  g.font = `700 ${Math.round(74 * k)}px "Comic Sans MS", "Arial Black", sans-serif`; g.textAlign = 'center'; g.textBaseline = 'middle';
  const tg = g.createLinearGradient(-300 * k, 0, 300 * k, 0);
  ['#ff0000', '#ff9900', '#ffee00', '#33dd00', '#0099ff', '#cc00ff'].forEach((c, i) => tg.addColorStop(i / 5, c));
  g.fillStyle = 'rgba(0,0,0,0.6)'; g.fillText('MY COOL VIDEO!!', 6 * k, 6 * k);
  g.fillStyle = tg; g.fillText('MY COOL VIDEO!!', 0, 0);
  g.font = `700 ${Math.round(30 * k)}px "Comic Sans MS", sans-serif`; g.fillStyle = '#fff'; g.fillText('✨ Amazing Motion ✨', 0, 70 * k);
  g.restore();
  // subscribe button
  g.fillStyle = '#ff0000'; rr(g, x + w - 190 * k, y + h - 70 * k, 160 * k, 44 * k, 8 * k); g.fill();
  g.fillStyle = '#fff'; g.font = `700 ${Math.round(22 * k)}px Arial, sans-serif`; g.textAlign = 'center'; g.fillText('SUBSCRIBE', x + w - 110 * k, y + h - 41 * k); g.textAlign = 'left';
  g.restore();
}
