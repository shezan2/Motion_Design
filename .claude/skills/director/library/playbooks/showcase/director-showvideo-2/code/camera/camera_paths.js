// [Bibliothek] Kamerakurven aus Director Showvideo 2, als reine Funktionen ohne three.js (Vektoren = [x,y,z]-Arrays).
// Jede Funktion ist aus einer abgenommenen Szene herausgelöst; Default-Werte = Werte im Video. Quelle steht dabei.
// Grundregel aller Fahrten (L0053/L0085): Geschwindigkeit an jeder Naht stetig – nie auf 0 bremsen, wenn danach weitergefahren wird.

const cl = (x) => Math.max(0, Math.min(1, x));
const P = (t, a, d) => cl((t - a) / d);
const lerp = (a, b, u) => a + (b - a) * u;
const v3 = { add: (a, b) => a.map((x, i) => x + b[i]), sub: (a, b) => a.map((x, i) => x - b[i]), mul: (a, k) => a.map((x) => x * k),
  lerp: (a, b, u) => a.map((x, i) => x + (b[i] - x) * u), len: (a) => Math.hypot(...a), norm: (a) => { const l = Math.hypot(...a) || 1; return a.map((x) => x / l); } };
export const eio = (x) => 0.5 - 0.5 * Math.cos(Math.PI * cl(x));               // easeInOutSine – Standard-Kamerakurve
export const eioCubic = (u) => (u < 0.5 ? 4 * u * u * u : 1 - Math.pow(-2 * u + 2, 3) / 2);
// Hermite-Basis
export const h00 = (u) => 2 * u ** 3 - 3 * u * u + 1, h10 = (u) => u ** 3 - 2 * u * u + u, h01 = (u) => -2 * u ** 3 + 3 * u * u, h11 = (u) => u ** 3 - u * u;

// 1) Engine-Übergabe (Blender -> three.js), scene2.js camAt/hand(), F23/F30, L0080/L0085.
//    Die Blender-Kamera endet MIT Restgeschwindigkeit; die Folgeszene startet auf der exportierten Pose (hookcam.json) und
//    addiert einen Versatz (Pose0 - Zielpose) * h00 + v0 * h10 * HD, der über HD = 0,95 s abklingt -> gleiche Position UND Tempo.
//    p0/v0: letzte exportierte Position + Geschwindigkeit (Finite Differenz der letzten zwei Frames * fps); target(t): eigener Zielpfad.
export function handoff(t, tb, p0, v0, target, HD = 0.95) {
  const u = P(t, tb, HD), tg = target(t), off = v3.sub(p0, target(tb));
  return v3.add(v3.add(tg, v3.mul(off, h00(u))), v3.mul(v0, h10(u) * HD));
}
//    Blender-Seite (hook_build.py): Dive über d = 0..1 (DIVE 4.95 -> DV1 5.80 s, Hook endet 5.767 s):
//    erste Hälfte k = 4 d^3 (beschleunigt), zweite Hälfte Hermite 0.5 -> 1.0 mit m0 = 1.5, m1 = 0.5 * SEND (SEND = 0.05)
export function blenderDiveK(d, SEND = 0.05) {
  if (d <= 0.5) return 4 * d ** 3;
  const u = (d - 0.5) / 0.5; return h00(u) * 0.5 + h10(u) * 1.5 + h01(u) * 1.0 + h11(u) * (0.5 * SEND);
}

// 2) Orbit-Landung auf einen Kernsatz ("started as A LINE OF CODE", scene2.js, F27/F28/F29, L0082–L0084):
//    w = eio über SW0 7.78 -> SW1 8.84 s (startet VOR dem ersten Wort des Satzes, landet auf dem Schlüsselwort).
//    Distanz log-interpoliert, Richtung von nO zur Landerichtung nL (yaw -0.72, pitch 0.05) + Bogen sin(pi w) * (0.05, 0.12, 0).
export function orbitLand(w, aim0, n0, d0, aimL, dL, yaw = -0.72, pitch = 0.05, bow = [0.05, 0.12, 0]) {
  const nL = [Math.sin(yaw) * Math.cos(pitch), Math.sin(pitch), Math.cos(yaw) * Math.cos(pitch)];
  const n = v3.norm(v3.add(v3.lerp(n0, nL, w), v3.mul(bow, Math.sin(Math.PI * w))));
  const d = Math.exp(lerp(Math.log(d0), Math.log(dL), w)), aim = v3.lerp(aim0, aimL, w);
  return { pos: v3.add(aim, v3.mul(n, d)), aim };
}

// 3) Vorlauf + Swipe in derselben Richtung (scene2.js, F30/F32, L0086/L0088):
//    ab SW1-0.15 s zieht die Kamera an der Zeile entlang an: x = ur^2 (ur<=1), danach linear 1 + 2(ur-1) – Tempo stetig.
//    Swipe DV0 9.46 -> T1 10.06 s: e = dv^2.6 (ease-in, endet in VOLLER Fahrt), Ziel um SWX = 24 Welt-Einheiten seitlich.
export const preMove = (ur) => (ur <= 0 ? 0 : ur <= 1 ? ur * ur : 1 + 2 * (ur - 1));
export const swipeEase = (dv, pow = 2.6) => Math.pow(cl(dv), pow);

// 4) Ankunft aus dem Swipe (scene3.js orbit): gleiche Seitwärtsgeschwindigkeit V0, exponentiell ausgebremst + Restdrift.
//    x(dt) = -(V0/KD) e^(-KD dt) + drift dt ; V0 = 290 (Welt/s, ~25 Bildbreiten/s), KD = 9, drift 0.22.
//    Gleichzeitig Neigung von oben: lift = (1 - eio(dt/1.25)) * 0.32 rad (F43: 1,25 s statt 0,75 s, sonst ruckelt es).
export const arriveX = (dt, V0 = 290, KD = 9, drift = 0.22) => -(V0 / KD) * Math.exp(-KD * dt) + drift * dt;
export const arriveLift = (dt, dur = 1.25, amp = 0.32) => (1 - eio(dt / dur)) * amp;

// 5) Weiterdrehen mit übernommenem Winkeltempo (scene3.js camAt nach T4, F36/F39, L0095): reine Drehung, Hermite auf yaw
//    von yaw0 nach yawE über TT s mit Start-Steigung = gemessene Winkelgeschwindigkeit w0; Position läuft mit tau 0.35 aus.
export function continueYaw(u, TT, yaw0, w0, yawE = Math.PI / 2) {
  const s = Math.min(1, u / TT), m0 = (w0 * TT) / (yawE - yaw0);
  return yaw0 + (yawE - yaw0) * ((s ** 3 - 2 * s * s + s) * m0 + (-2 * s ** 3 + 3 * s * s));
}
export const coastPos = (p0, v0, u, tau = 0.35) => v3.add(p0, v3.mul(v0, tau * (1 - Math.exp(-u / tau))));

// 6) Bullet-Time (scene3.js placeVoxels, F35 -> L0091): Szenenzeit bremst ab FZ exponentiell fast auf 0, Rest-Drift 0.02.
export const bulletTime = (t, FZ = 12.86, k = 3.5, drift = 0.02) => (t <= FZ ? t : FZ + (1 - Math.exp(-k * (t - FZ))) / k + drift * (t - FZ));

// 7) Log-Zoom in ein Display eines gerenderten Videos (scene8.js cam, F42): L = LEND * p^PW, p über TA 22.4 -> TE 24.32 s,
//    PW = 3.0 (Code; Kommentar sagt 3.5), LEND = ln(1920 / Displaybreite * 1.02). Roll und Mittelpunkt folgen q = L/LEND,
//    nach TE: Endtempo M = PW*LEND/DUR wird mit TAU 0.18 s ausgebremst, danach 0.03 log/s Weiterdriften.
export function logZoomInto(t, TA, TE, LEND, PW = 3.0, TAU = 0.18, drift = 0.03) {
  const DUR = TE - TA, M = PW * LEND / DUR;
  const L = t <= TE ? LEND * Math.pow(P(t, TA, DUR), PW) : LEND + M * TAU * (1 - Math.exp(-(t - TE) / TAU)) + drift * (t - TE);
  return { zoom: Math.exp(L), q: Math.min(1, L / LEND) };
}

// 8) Bogen-Flug in einen 3D-Monitor (office3d.js, F44 -> L0099): quadratische Bezier P0 -> FC -> FP, FC liegt auf der
//    Bildschirmachse (+1.2 über Mitte, 40 Einheiten davor); Parameter h(sd) = Hermite mit m0 = 0.6 und m1 = M1 (Endtempo);
//    Blick: look0 -> Bildschirmmitte mit 1-(1-sd)^3 (früh auf die Mitte). TD 31.26 -> TE 32.12 s.
export function arcDive(sd, P0, FC, FP, m0 = 0.6, m1 = 0.25) {
  const h = (sd ** 3 - 2 * sd ** 2 + sd) * m0 + (-2 * sd ** 3 + 3 * sd ** 2) + (sd ** 3 - sd ** 2) * m1;
  const a = (1 - h) ** 2, b = 2 * (1 - h) * h, c = h * h;
  return { pos: [0, 1, 2].map((i) => P0[i] * a + FC[i] * b + FP[i] * c), h, lookW: 1 - Math.pow(1 - sd, 3) };
}
//    m1 im Original: M1 = 0.5 * FD * (TE - TD) / (2 * |FC - FP|) (FD = Abstand, bei dem der Bildschirm das Bild füllt).
//    Danach in 2D weiter (scene10.js camZ): z = exp(RATE*TAU*(1 - e^(-u/TAU)) + 0.02 u), RATE 0.5 log/s, TAU 0.35 s.
export const zoom2DContinue = (u, RATE = 0.5, TAU = 0.35, creep = 0.02) => Math.exp(RATE * TAU * (1 - Math.exp(-Math.max(0, u) / TAU)) + creep * Math.max(0, u));

// 9) Einstellungs-Kette mit Punch (office3d.js update): Punch = eo(min(0.3 s)) * 0.85 + 0.15 * linear über die Einstellung
//    ("schnell rein, dann kriechen"); Einstieg eo, Totale eio.
export const punchCreep = (t, ta, tb) => { const eo = (x) => 1 - Math.pow(1 - cl(x), 3); return eo(P(t, ta, Math.min(0.3, tb - ta))) * 0.85 + 0.15 * P(t, ta, tb - ta); };

// Feder (scene10–13.js): spr(dt, zeta, omega) – NICHT dieselbe Signatur wie typo.spr(dt, f, z)!
export function sprZ(dt, z, om) { if (dt <= 0) return 0; const od = om * Math.sqrt(1 - z * z); return 1 - Math.exp(-z * om * dt) * (Math.cos(od * dt) + z * om / od * Math.sin(od * dt)); }
