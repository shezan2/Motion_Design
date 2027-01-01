// The one pay app the whole film follows. Every figure on screen is computed here,
// so the sheet really ties out, and the build fails if it stops doing so.
export type Line = { n: string; desc: string; C: number; D: number; E: number; F: number };
export const LINES: Line[] = [
  { n: "01", desc: "Mobilization & permits", C: 24000, D: 24000, E: 0, F: 0 },
  { n: "02", desc: "Temporary power", C: 48000, D: 30000, E: 12000, F: 0 },
  { n: "03", desc: "Rough-in electrical", C: 100000, D: 45000, E: 15000, F: 5000 },
  { n: "04", desc: "Switchgear", C: 180000, D: 0, E: 0, F: 72000 },
  { n: "05", desc: "Feeders & branch circuits", C: 140000, D: 14000, E: 38000, F: 0 },
  { n: "06", desc: "Lighting fixtures", C: 95000, D: 0, E: 0, F: 24000 },
  { n: "07", desc: "Fire alarm", C: 60000, D: 0, E: 0, F: 0 },
  { n: "08", desc: "Testing & closeout", C: 18000, D: 0, E: 0, F: 0 },
];
export const BAD = 2; // index of the line with the wrong retainage
// The contractor's rule: hold 10% until a line is half done, then 5%.
const rate = (done: number, C: number) => (done / C >= 0.5 ? 0.05 : 0.1);
export const calc = (l: Line) => {
  const G = l.D + l.E + l.F;
  return { G, pct: (G / l.C) * 100, H: l.C - G, I: G * rate(G, l.C), Iprev: l.D * rate(l.D, l.C) };
};
export const WRONG = LINES[BAD].D + LINES[BAD].E + LINES[BAD].F;
export const WRONG_RET = WRONG * 0.1;
export const RIGHT_RET = calc(LINES[BAD]).I;
const due = (badRet: number) =>
  LINES.reduce((s, l, i) => {
    const c = calc(l);
    return s + (c.G - (i === BAD ? badRet : c.I)) - (l.D - c.Iprev);
  }, 0);
export const DUE_BILLED = due(WRONG_RET);
export const DUE_RIGHT = due(RIGHT_RET);
if (WRONG_RET !== 6500 || RIGHT_RET !== 3250 || Math.round(DUE_BILLED) !== 150000 || Math.round(DUE_RIGHT) !== 153250)
  throw new Error("The pay app no longer ties out");

export const usd = (n: number, cents = true) =>
  n.toLocaleString("en-US", { minimumFractionDigits: cents ? 2 : 0, maximumFractionDigits: cents ? 2 : 0 });
