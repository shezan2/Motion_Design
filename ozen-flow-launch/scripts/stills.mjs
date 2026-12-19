// Render review stills at given times (seconds) and a contact sheet:
//   node scripts/stills.mjs 0,1.5,4.5 [scale] [prefix]
import { bundle } from "@remotion/bundler";
import { renderStill, selectComposition } from "@remotion/renderer";
import path from "node:path";
import { execFileSync } from "node:child_process";

const times = (process.argv[2] ?? "0").split(",").map(Number);
const scale = Number(process.argv[3] ?? 0.5);
const prefix = process.argv[4] ?? "s";
const browserExecutable = process.env.REMOTION_CHROME ?? null;
const inputProps = { audio: "none" };
const serveUrl = await bundle({ entryPoint: path.resolve("src/index.ts") });
const composition = await selectComposition({ serveUrl, id: "OzenFlow-16x9-SFX", inputProps, browserExecutable });
const outs = [];
for (const s of times) {
  const frame = Math.min(composition.durationInFrames - 1, Math.round(s * composition.fps));
  const output = `out/stills/${prefix}_${s.toFixed(2).padStart(5, "0")}.jpg`;
  await renderStill({ composition, serveUrl, output, frame, scale, inputProps, browserExecutable, imageFormat: "jpeg", jpegQuality: 88 });
  outs.push(output);
  console.log(output);
}
execFileSync("python3", ["scripts/sheet.py", `out/stills/${prefix}_sheet.jpg`, ...outs], { stdio: "inherit" });
