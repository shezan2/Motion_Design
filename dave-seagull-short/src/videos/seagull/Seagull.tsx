// "Dave Got Paid in Seagull": a ~66 s vertical short for Outtakes in the flat-characters-in-a-3D-toon-world style.
// One three.js world (world.ts) posed per frame from the timeline (film.ts), the bridge template's post chain
// (ink -> lens blur -> bloom + Neutral tone map + grade), one-word captions and the Outtakes end card on top.
import React, { useEffect, useMemo, useRef, useState } from "react";
import * as THREE from "three";
import { AbsoluteFill, continueRender, delayRender, getInputProps, interpolate, staticFile, useCurrentFrame } from "remotion";
import { ThreeCanvas } from "@remotion/three";
import { useThree } from "@react-three/fiber";
import { EffectComposer } from "@react-three/postprocessing";
import { BlendFunction, BloomEffect, ToneMappingEffect, ToneMappingMode } from "postprocessing";
import { InkPass, noInkFallback } from "../bridge/ink";
import { LensBlur } from "../bridge/lensblur";
import { GradeEffect, GRADES, GRADE_STRENGTH, gradeFor } from "../bridge/grade";
import { World, gradeOf } from "./world";
import { Film, FPS } from "./kit";
import { SEAGULL } from "./film";
import { DUMPED } from "./dumped";

export const SEAGULL_FRAMES = SEAGULL.total;
export const DUMPED_FRAMES = DUMPED.total;
const BG = "#111113", CREAM = "#f0ebe4", GREEN = "#74f260";

// ---------------- fonts (brand display + wordmark), loaded before anything draws ----------------
let fontsReady: Promise<void> | null = null;
const loadFonts = () => {
  if (!fontsReady) {
    const faces = [
      new FontFace("OTDisplay", `url(${staticFile("fonts/ot-display.ttf")})`),
      new FontFace("OTWordmark", `url(${staticFile("fonts/ot-wordmark.ttf")})`),
      new FontFace("OTBody", `url(${staticFile("fonts/ot-body-medium.ttf")})`),
    ];
    fontsReady = Promise.all(faces.map((f) => f.load().then((ff) => { document.fonts.add(ff); }))).then(() => undefined);
  }
  return fontsReady;
};
const useFonts = () => {
  const [ok, setOk] = useState(false);
  const [h] = useState(() => delayRender("fonts"));
  useEffect(() => { loadFonts().then(() => { setOk(true); continueRender(h); }); }, [h]);
  return ok;
};

type Post = { ink: boolean; lens: boolean; bloom: boolean; grade: boolean; dpr?: number; audio: boolean };
const post = (): Post => ({ ink: true, lens: true, bloom: true, grade: true, audio: true, ...((getInputProps() as { post?: Partial<Post> }).post ?? {}) });

const makeBloom = () => {
  const b = new BloomEffect({ blendFunction: BlendFunction.ADD, intensity: 0.5, luminanceThreshold: 1.0, luminanceSmoothing: 0.2, mipmapBlur: true, levels: 6, radius: 0.6 });
  const mip = b.mipmapBlurPass, setSize = mip.setSize.bind(mip);
  mip.setSize = (w: number, h: number) => setSize(Math.round((1920 * w) / Math.max(h, 1)), 1920);
  return b;
};
const fwd = new THREE.Vector3();

const Inner: React.FC<{ film: Film }> = ({ film }) => {
  const f = useCurrentFrame();
  const { camera, scene, advance } = useThree();
  // software WebGL: the composer outputs nothing on a tab's first frame, so warm it with two extra renders
  const warm = useRef(false);
  useEffect(() => {
    if (warm.current) return;
    warm.current = true;
    const h = delayRender("warm up the composer");
    requestAnimationFrame(() => { advance(performance.now()); requestAnimationFrame(() => { advance(performance.now()); continueRender(h); }); });
  }, [f, advance]);
  const world = useMemo(() => new World(film), [film]);
  const on = useMemo(post, []);
  const fx = useMemo(() => ({
    ink: new InkPass(scene, camera as THREE.PerspectiveCamera),
    lens: new LensBlur({ maxCoC: 24, nearScale: 1.2 }),
    bloom: makeBloom(),
    tone: new ToneMappingEffect({ mode: ToneMappingMode.NEUTRAL }),
    grade: new GradeEffect(GRADES.day, GRADE_STRENGTH.day),
  }), [camera, scene]);
  useEffect(() => () => fx.ink.dispose(), [fx]);
  const chain = useMemo(() => (
    <EffectComposer multisampling={4}>
      {on.ink ? <primitive object={fx.ink} dispose={null} /> : null}
      {on.lens ? <primitive object={fx.lens.pre} dispose={null} /> : null}
      {on.lens ? <primitive object={fx.lens.main} dispose={null} /> : null}
      {on.bloom ? <primitive object={fx.bloom} dispose={null} /> : null}
      <primitive object={fx.tone} dispose={null} />
      {on.grade ? <primitive object={fx.grade} dispose={null} /> : null}
    </EffectComposer>
  ), [fx, on]);
  const cam = camera as THREE.PerspectiveCamera;
  const { shot, focus, light } = world.update(f, cam, scene);
  noInkFallback(world.root);
  cam.getWorldDirection(fwd);
  fx.lens.focus = Math.max(0.2, focus.clone().sub(cam.position).dot(fwd));
  fx.lens.cInf = shot.dof ?? 0;
  gradeFor(fx.grade, gradeOf(light));
  return (
    <>
      <primitive object={world.root} dispose={null} />
      {chain}
    </>
  );
};

// ---------------- captions: one word at a time, bold, low centre ----------------
const clean = (s: string) => s.replace(/["“”]/g, "").replace(/[.,:;]+$/g, "").replace(/…$/, "...");
const Caption: React.FC<{ f: number; film: Film }> = ({ f, film }) => {
  const t = f / FPS, W = film.words;
  let i = -1;
  for (let k = 0; k < W.length; k++) if (t >= W[k].s - 1 / FPS) i = k;
  if (i < 0) return null;
  const nx = i + 1 < W.length ? W[i + 1].s - 1 / FPS : Infinity;
  if (t > Math.min(nx, W[i].e + 0.45)) return null;
  const age = t - (W[i].s - 1 / FPS), s = interpolate(age, [0, 0.07, 0.14], [0.82, 1.08, 1], { extrapolateRight: "clamp" });
  const word = clean(W[i].w);
  const hot = film.hot.test(word);
  return (
    <AbsoluteFill style={{ justifyContent: "flex-start", alignItems: "center", top: "70%" }}>
      <div style={{
        fontFamily: "OTDisplay, Inter, sans-serif", fontWeight: 900, fontSize: 112, lineHeight: 1, letterSpacing: 1,
        color: hot ? GREEN : "#ffffff", transform: `scale(${s})`, textTransform: "uppercase",
        WebkitTextStroke: "14px #111113", paintOrder: "stroke fill", textShadow: "0 8px 0 rgba(17,17,19,0.55)",
      }}>{word}</div>
    </AbsoluteFill>
  );
};

// ---------------- end card ----------------
const EndCard: React.FC<{ f: number; film: Film }> = ({ f, film }) => {
  const t = f / FPS - film.voiceEnd, a = interpolate(t, [0, 0.35], [0, 1], { extrapolateRight: "clamp" });
  const up = interpolate(t, [0.15, 0.6], [40, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const b = interpolate(t, [0.5, 0.9], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  return (
    <AbsoluteFill style={{ background: BG, opacity: a, justifyContent: "center", alignItems: "center", flexDirection: "column" }}>
      <div style={{ fontFamily: "OTWordmark, Inter", fontSize: 190, color: CREAM, transform: `translateY(${up}px)`, letterSpacing: -2 }}>outtakes</div>
      <div style={{ fontFamily: "OTDisplay, Inter", fontSize: 64, color: CREAM, opacity: b, marginTop: 36, textAlign: "center", lineHeight: 1.15 }}>
        Get found, booked<br />and <span style={{ color: GREEN }}>paid.</span>
      </div>
    </AbsoluteFill>
  );
};

const dprOverride = () => (getInputProps() as { post?: { dpr?: number } }).post?.dpr;
const Short: React.FC<{ film: Film }> = ({ film }) => {
  const f = useCurrentFrame();
  const fonts = useFonts();
  const t = f / FPS;
  if (!fonts) return null;
  let flash = 0;
  for (const [t0, n] of film.flashes) { const k = f - Math.round(t0 * FPS); if (k >= 0 && k < n) flash = 1 - k / n; }
  const end = t >= film.voiceEnd;
  return (
    <AbsoluteFill style={{ background: BG }}>
      {!end || t < film.voiceEnd + 0.4 ? (
        <AbsoluteFill>
          <ThreeCanvas width={1080} height={1920} {...(dprOverride() ? { dpr: dprOverride() } : {})} shadows
            gl={{ antialias: false, stencil: false, powerPreference: "high-performance", toneMappingExposure: 1.0 }} camera={{ fov: 40, near: 0.05, far: 1500 }}>
            <Inner film={film} />
          </ThreeCanvas>
        </AbsoluteFill>
      ) : null}
      {flash > 0 && <AbsoluteFill style={{ background: "#ffffff", opacity: flash }} />}
      {!end && <Caption f={f} film={film} />}
      {end && <EndCard f={f} film={film} />}
    </AbsoluteFill>
  );
};
export const SeagullShort: React.FC = () => <Short film={SEAGULL} />;
export const DumpedShort: React.FC = () => <Short film={DUMPED} />;
