// SHIM (Bibliothek): index.tsx des motionbyemile-Nachbaus ist privat (Referenz-Ausschnitte). Das Motion Showvideo braucht
// daraus nur LINE_A / LINE_W / fracAtX — hier wortgleich herauskopiert (Original: remotion/src/replicas/motionbyemile/index.tsx Z. 461-473).
import {catmull, clamp, P} from './kit';
// centre line measured on the original (skeleton, f160-169; hidden middle behind the phone interpolated)
export const LINE_A: P[] = catmull([[-40, 0], [40, 10], [120, 17], [200, 28], [280, 60], [360, 141], [440, 260], [520, 379], [600, 468], [700, 545], [800, 592], [900, 604], [1000, 606], [1100, 618], [1170, 645], [1240, 695], [1320, 748], [1400, 801], [1480, 851], [1560, 895], [1640, 931], [1720, 960], [1800, 979], [1880, 987], [1960, 990], [2040, 988]], 8);
// the whip: line A and its continuation live in one WORLD line ("frame-178 coordinates"); the camera pans it left
// (screen = world + pan) while tail and head run along it by world x, the head parks where the dot appears (orig 172-189)
// world line = line A (screen - 1196) + the rest measured at f176-180 where the pan is known (rigid to +-5 px)
export const LINE_W: P[] = catmull([[-1236, 0], [-1156, 10], [-1076, 17], [-996, 28], [-916, 60], [-836, 141], [-756, 260], [-676, 379], [-596, 468], [-496, 545], [-396, 592], [-296, 604], [-196, 606], [-96, 618], [-26, 645], [44, 696], [104, 736], [164, 774], [224, 812], [284, 849], [344, 882], [404, 911], [464, 936], [524, 955], [584, 970], [644, 978], [704, 981], [764, 979], [824, 971], [884, 957], [944, 935], [1004, 907], [1064, 874], [1124, 832], [1184, 786], [1244, 732], [1304, 672], [1364, 605], [1410, 550], [1440, 533]], 8);
const LW_LEN = (() => { const L = [0]; for (let i = 1; i < LINE_W.length; i++) L.push(L[i - 1] + Math.hypot(LINE_W[i][0] - LINE_W[i - 1][0], LINE_W[i][1] - LINE_W[i - 1][1])); return L; })();
export const fracAtX = (x: number) => {
  let i = 1;
  while (i < LINE_W.length - 1 && LINE_W[i][0] < x) i++;
  const s = clamp((x - LINE_W[i - 1][0]) / Math.max(1e-6, LINE_W[i][0] - LINE_W[i - 1][0]));
  return (LW_LEN[i - 1] + s * (LW_LEN[i] - LW_LEN[i - 1])) / LW_LEN[LW_LEN.length - 1];
};
