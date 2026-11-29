// outfit.ts — the poor golfer's clothes (around 1900): tweed flat cap, worn knitted argyle vest with a darned patch over a
// cream shirt with an open collar (no tie), two-tone golf shoes. Rig-local units (head centre 0,0, head radius 100, +y down),
// same torso silhouette as the stickman rig so arms/shoulders still sit right.
import type {Op, P} from '../rig/stick_geo';
import {pts2d, smoothD, ellipseD, arcBandD, circleD} from '../rig/stick_geo';

const INK = '#38262b';
// rig torso silhouette (stick.tsx torsoOps, measured)
const T: P[] = [[-42, 84], [-47, 96], [-53, 118], [-58.5, 136], [-61.5, 158], [-63, 190], [-60, 225], [-48, 252], [-24, 264], [0, 267], [24, 264], [48, 252], [58, 225], [60, 190], [58, 158], [54, 136], [49, 118], [44, 96], [40, 84], [0, 78]];
const SIL = smoothD([...T, T[0], T[1]]);

export const golferTorsoOps = (): Op[] => {
  const vest: P[] = [[-56, 124], [-38, 92], [-26, 86], [-2, 170], [24, 86], [36, 92], [54, 124], [70, 160], [70, 300], [-70, 300], [-70, 160]];
  const vestClip = SIL;
  const o: Op[] = [];
  // shirt (cream, slightly worn), lit from above
  o.push({d: SIL, fill: {x1: 0, y1: 80, x2: 0, y2: 260, stops: [[0, '#f1e9da'], [1, '#d9cdb8']]}});
  // vest body
  o.push({d: pts2d(vest), fill: {x1: -50, y1: 0, x2: 50, y2: 0, stops: [[0, '#6c7c4e'], [0.55, '#66764a'], [1, '#55643e']]}, clip: vestClip});
  // argyle: diamond lattice (alternating darker diamonds) + thin mustard cross lines
  const dia: string[] = [];
  for (let r = 0; r < 5; r++) for (let c = -2; c <= 2; c++) {
    if ((r + c) % 2 !== 0) continue;
    const cx = c * 36, cy = 130 + r * 34;
    dia.push(pts2d([[cx, cy - 17], [cx + 18, cy], [cx, cy + 17], [cx - 18, cy]]));
  }
  o.push({d: dia.join(''), fill: '#56653d', clip: SIL, clip2: pts2d(vest)}); // inside the body AND the vest (was: vest only -> pattern stuck out past the outline)
  const cross: string[] = [];
  for (let k = -6; k <= 6; k++) {
    cross.push(`M${k * 36 - 120} ${113 - 120 * 0.944}L${k * 36 + 120} ${113 + 120 * 0.944}`);
    cross.push(`M${k * 36 + 120} ${113 - 120 * 0.944}L${k * 36 - 120} ${113 + 120 * 0.944}`);
  }
  o.push({d: cross.join(''), stroke: '#c9a25c', sw: 1.6, op: 0.55, clip: SIL, clip2: pts2d(vest)});
  // ribbed hem + ribbed V-neck band
  o.push({d: 'M-70 238L70 238L70 300L-70 300Z', fill: '#58673f', clip: vestClip});
  const ribs: string[] = [];
  for (let x = -66; x <= 66; x += 7) ribs.push(`M${x} 240L${x} 268`);
  o.push({d: ribs.join(''), stroke: '#475433', sw: 2, clip: vestClip});
  o.push({d: 'M-70 238L70 238', stroke: '#475433', sw: 2.4, clip: vestClip});
  o.push({d: 'M-28 87L-2 166L22 87', stroke: '#4c5a36', sw: 7, cap: 'round'});
  o.push({d: 'M-28 87L-2 166L22 87', stroke: '#7d8d5c', sw: 2.4, cap: 'round'});
  // darned patch (he is broke): brown square, stitched with cream thread
  o.push({d: pts2d([[-50, 146], [-24, 142], [-21, 168], [-47, 172]]), fill: '#8a5a3c', stroke: INK, sw: 2});
  o.push({d: 'M-46 150L-26 147M-44 157L-25 154M-43 164L-24 161', stroke: '#e8dcc4', sw: 1.6, op: 0.9});
  o.push({d: pts2d([[-47, 149], [-26, 145], [-24, 165], [-44, 169]]), stroke: '#e8dcc4', sw: 1.4, op: 0.8});
  // a frayed hole + loose thread on the other side
  o.push({d: ellipseD(38, 184, 5, 3.5, 20), fill: '#efe6d6', stroke: '#475433', sw: 1.5});
  o.push({d: 'M42 187Q48 194 45 202', stroke: '#6c7c4e', sw: 1.6});
  // open shirt collar (two points) + a hint of chest in the open neck
  o.push({d: pts2d([[-9, 92], [5, 92], [-2, 110]]), fill: '#e7d9d8'});
  o.push({d: pts2d([[-27, 84], [-8, 90], [-2, 108], [-20, 104]]), fill: '#f7f1e6', stroke: INK, sw: 2.4});
  o.push({d: pts2d([[23, 84], [4, 90], [-2, 108], [16, 104]]), fill: '#f7f1e6', stroke: INK, sw: 2.4});
  // soft side shade (form) + outline
  o.push({d: SIL, fill: {x1: -64, y1: 0, x2: 64, y2: 0, stops: [[0, 'rgba(40,25,45,0.18)'], [0.35, 'rgba(40,25,45,0)'], [0.8, 'rgba(40,25,45,0)'], [1, 'rgba(40,25,45,0.22)']]}});
  o.push({d: SIL, stroke: INK, sw: 4.5});
  return o;
};

// tweed flat cap: low crown pulled forward, short brim, top button; lit from above (bulb)
export const capOps = (look: P = [0, 0]): Op[] => {
  const dx = look[0] * 0.4, dy = look[1] * 0.25;
  const crown: P[] = [[-106, -38], [-108, -62], [-96, -92], [-64, -116], [-18, -128], [32, -124], [76, -106], [102, -78], [108, -50], [104, -36],
    [80, -44], [40, -52], [0, -54], [-40, -52], [-80, -44]].map(([x, y]) => [x + dx, y + dy] as P);
  const brim: P[] = [[-74, -50], [-40, -56], [0, -58], [40, -56], [76, -50], [70, -38], [36, -31], [0, -28], [-36, -31], [-70, -38]].map(([x, y]) => [x + dx * 1.4, y + dy * 1.4] as P);
  const o: Op[] = [];
  o.push({d: smoothD([...crown, crown[0], crown[1]]), fill: {x1: 0, y1: -130, x2: 0, y2: -36, stops: [[0, '#8a6a4c'], [0.6, '#6f5440'], [1, '#5a4333']]}, stroke: INK, sw: 4.5});
  // herringbone hint
  const hb: string[] = [];
  for (let x = -90; x <= 90; x += 14) hb.push(`M${x + dx} ${-104 + dy}L${x + 6 + dx} ${-60 + dy}`);
  o.push({d: hb.join(''), stroke: '#5a4333', sw: 1.4, op: 0.5, clip: smoothD([...crown, crown[0], crown[1]])});
  // highlight band on top where the bulb hits
  o.push({d: arcBandD(10 + dx, -10 + dy, 112, 236, 316, 7, 0.5), fill: '#b58e63', clip: smoothD([...crown, crown[0], crown[1]]), op: 0.85});
  // brim (darker underside line) + stitching
  o.push({d: smoothD([...brim, brim[0], brim[1]]), fill: '#5e4635', stroke: INK, sw: 4});
  o.push({d: `M${-60 + dx * 1.4} ${-41 + dy * 1.4}Q${0 + dx * 1.4} ${-34 + dy * 1.4} ${60 + dx * 1.4} ${-41 + dy * 1.4}`, stroke: '#a88466', sw: 1.6, op: 0.8});
  o.push({d: circleD(-14 + dx, -125 + dy, 6), fill: '#5a4333', stroke: INK, sw: 2});
  return o;
};

// two-tone golf shoe (cream body, brown saddle, dark sole), toe pointing slightly outward (s = -1 left, +1 right)
export const shoeOps = (x: number, y: number, s: number): Op[] => [
  {d: ellipseD(x + s * 8, y - 6, 31, 13), fill: '#2a1d21'},
  {d: ellipseD(x + s * 8, y - 10, 29, 12), fill: '#efe6d6', stroke: INK, sw: 2.6},
  {d: ellipseD(x + s * 4, y - 11, 11, 11.5), fill: '#7a4a2c'},
  {d: ellipseD(x + s * 24, y - 9, 9, 8), fill: '#7a4a2c'},
  {d: `M${x + s * 8 - 18} ${y - 18}Q${x + s * 8} ${y - 24} ${x + s * 8 + 18} ${y - 18}`, stroke: '#fffaf0', sw: 2.4, cap: 'round'},
];

// ------------------------------------------------------------------ BACK VIEW (scene 3: golfers seen from behind on the practice ground)
// same rig units + torso silhouette; colours per golfer so the three on the tee are not clones
export type BackLook = {vest: [string, string, string]; dia: string; line: string; cap: [string, string, string]; hair: string};
export const BACK_LOOKS: BackLook[] = [
  {vest: ['#45577a', '#3f5070', '#35445f'], dia: '#36466a', line: '#e2d3a8', cap: ['#7c7f86', '#62656c', '#50535a'], hair: '#3a2a20'}, // navy argyle, grey tweed cap
  {vest: ['#6c7c4e', '#66764a', '#55643e'], dia: '#56653d', line: '#c9a25c', cap: ['#8a6a4c', '#6f5440', '#5a4333'], hair: '#2e1c1c'}, // the green argyle (like our hero)
  {vest: ['#84443e', '#7a3d38', '#663330'], dia: '#6a3430', line: '#e8d9b0', cap: ['#5d5246', '#4b4138', '#3c342c'], hair: '#5a3a22'}, // burgundy, dark cap
];
export const backTorsoOps = (L: BackLook): Op[] => {
  const vest: P[] = [[-46, 96], [-28, 88], [28, 88], [44, 96], [50, 124], [70, 160], [70, 300], [-70, 300], [-70, 160], [-52, 124]];
  const o: Op[] = [];
  o.push({d: SIL, fill: {x1: 0, y1: 80, x2: 0, y2: 260, stops: [[0, '#f1e9da'], [1, '#d9cdb8']]}});
  o.push({d: pts2d(vest), fill: {x1: -50, y1: 0, x2: 50, y2: 0, stops: [[0, L.vest[0]], [0.55, L.vest[1]], [1, L.vest[2]]]}, clip: SIL});
  const dia: string[] = [];
  for (let r = 0; r < 5; r++) for (let c = -2; c <= 2; c++) {
    if ((r + c) % 2 !== 0) continue;
    const cx = c * 36, cy = 130 + r * 34;
    dia.push(pts2d([[cx, cy - 17], [cx + 18, cy], [cx, cy + 17], [cx - 18, cy]]));
  }
  o.push({d: dia.join(''), fill: L.dia, clip: SIL, clip2: pts2d(vest)});
  const cross: string[] = [];
  for (let k = -6; k <= 6; k++) {
    cross.push(`M${k * 36 - 120} ${113 - 120 * 0.944}L${k * 36 + 120} ${113 + 120 * 0.944}`);
    cross.push(`M${k * 36 + 120} ${113 - 120 * 0.944}L${k * 36 - 120} ${113 + 120 * 0.944}`);
  }
  o.push({d: cross.join(''), stroke: L.line, sw: 1.6, op: 0.5, clip: SIL, clip2: pts2d(vest)});
  o.push({d: 'M-70 238L70 238L70 300L-70 300Z', fill: L.vest[2], clip: SIL});
  const ribs: string[] = [];
  for (let x = -66; x <= 66; x += 7) ribs.push(`M${x} 240L${x} 268`);
  o.push({d: ribs.join(''), stroke: 'rgba(0,0,0,0.25)', sw: 2, clip: SIL});
  // armhole edges (the shirt shows at the shoulders), back neck rib
  o.push({d: 'M-46 96Q-56 112 -52 124M44 96Q54 112 50 124', stroke: 'rgba(0,0,0,0.3)', sw: 3, cap: 'round'});
  o.push({d: 'M-28 88Q0 96 28 88', stroke: 'rgba(0,0,0,0.3)', sw: 4, cap: 'round'});
  // shirt collar band at the back of the neck + shoulder creases
  o.push({d: 'M-30 84Q0 74 28 84L25 95Q0 87 -27 95Z', fill: '#f7f1e6', stroke: INK, sw: 2.4});
  o.push({d: 'M-38 104Q-44 110 -47 118M36 104Q42 110 45 118', stroke: 'rgba(120,100,80,0.45)', sw: 1.6});
  o.push({d: SIL, fill: {x1: -64, y1: 0, x2: 64, y2: 0, stops: [[0, 'rgba(40,25,45,0.18)'], [0.35, 'rgba(40,25,45,0)'], [0.8, 'rgba(40,25,45,0)'], [1, 'rgba(40,25,45,0.22)']]}});
  o.push({d: SIL, stroke: INK, sw: 4.5});
  return o;
};
// back of the head: ears, short hair under the cap with a clean nape, tweed cap crown (the brim points away, not visible)
export const backHeadOps = (L: BackLook, tilt = 0): Op[] => {
  const o: Op[] = [];
  const head = ellipseD(0, 0, 100, 100);
  for (const s of [-1, 1]) o.push({d: ellipseD(s * 96, 8, 13, 21), fill: '#e7d9d8', stroke: INK, sw: 3});
  o.push({d: head, fill: {x1: 0, y1: -100, x2: 0, y2: 100, stops: [[0, '#e7d9d8'], [1, '#d4c3c4']]}});
  o.push({d: `M-112 -130L112 -130L112 ${34 + tilt}Q60 ${58 + tilt} 0 ${62 + tilt}Q-60 ${58 + tilt} -112 ${34 + tilt}Z`, fill: L.hair, clip: head});
  const st: string[] = [];
  for (let x = -80; x <= 80; x += 16) st.push(`M${x} ${20 + tilt}Q${x + 4} ${40 + tilt} ${x + 2} ${54 + tilt - Math.abs(x) * 0.25}`);
  o.push({d: st.join(''), stroke: 'rgba(255,230,200,0.18)', sw: 2, clip: head});
  o.push({d: `M-60 ${70 + tilt}Q0 ${84 + tilt} 60 ${70 + tilt}`, stroke: 'rgba(150,110,110,0.35)', sw: 3, clip: head}); // nape crease
  o.push({d: head, stroke: INK, sw: 4.5});
  const crown: P[] = [[-106, -30], [-108, -58], [-96, -90], [-64, -114], [-18, -126], [32, -122], [76, -104], [102, -76], [108, -46], [104, -28],
    [80, -24], [40, -20], [0, -19], [-40, -20], [-80, -24]].map(([x, y]) => [x, y + tilt * 0.4] as P);
  const cd = smoothD([...crown, crown[0], crown[1]]);
  o.push({d: cd, fill: {x1: 0, y1: -130, x2: 0, y2: -20, stops: [[0, L.cap[0]], [0.6, L.cap[1]], [1, L.cap[2]]]}, stroke: INK, sw: 4.5});
  const hb: string[] = [];
  for (let x = -90; x <= 90; x += 14) hb.push(`M${x} -104L${x + 6} -30`);
  o.push({d: hb.join(''), stroke: L.cap[2], sw: 1.4, op: 0.5, clip: cd});
  o.push({d: 'M-100 -34Q0 -20 100 -34', stroke: 'rgba(0,0,0,0.3)', sw: 3, clip: cd}); // back band seam
  o.push({d: arcBandD(-10, -10, 112, 220, 290, 7, 0.5), fill: 'rgba(255,235,200,0.5)', clip: cd});
  o.push({d: ellipseD(-6, -122, 6, 6), fill: L.cap[2], stroke: INK, sw: 2});
  return o;
};
// golf shoe seen from behind: heel counter (brown saddle), cream upper, dark sole; heelUp 0..1 = rolled onto the toe (finish)
export const backShoeOps = (x: number, y: number, heelUp = 0): Op[] => {
  const yy = y - heelUp * 18, sq = 1 - heelUp * 0.35;
  return [
    {d: ellipseD(x, yy - 5, 21, 10 * sq), fill: '#2a1d21'},
    {d: ellipseD(x, yy - 10, 19, 11 * sq), fill: '#efe6d6', stroke: INK, sw: 2.6},
    {d: ellipseD(x, yy - 8, 12, 7 * sq), fill: '#7a4a2c'},
  ];
};
