// Review stills at given SECONDS for both formats:
//   node scripts/stills.mjs 0,2.5,4.6 [Book-16x9,Book-9x16] [scale] [outdir]
import { bundle } from "@remotion/bundler";
import { renderStill, selectComposition } from "@remotion/renderer";
import path from "node:path";

const secs = (process.argv[2] ?? "0").split(",").map(Number);
const ids = (process.argv[3] ?? "Book-16x9,Book-9x16").split(",");
const scale = Number(process.argv[4] ?? 0.5);
const outDir = process.argv[5] ?? "out/stills";
const browserExecutable = process.env.REMOTION_CHROME ?? null;
const serveUrl = await bundle({ entryPoint: path.resolve("src/index.ts") });
for (const id of ids) {
  const comp = await selectComposition({ serveUrl, id, browserExecutable });
  for (const s of secs) {
    const frame = Math.min(comp.durationInFrames - 1, Math.round(s * comp.fps));
    const output = `${outDir}/${id.includes("16x9") ? "l" : "p"}_${s.toFixed(2)}.jpg`;
    await renderStill({ composition: comp, serveUrl, output, frame, scale, browserExecutable, imageFormat: "jpeg", jpegQuality: 85 });
    console.log(output);
  }
}
