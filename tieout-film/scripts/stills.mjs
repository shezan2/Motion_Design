// Review stills: node scripts/stills.mjs 1.2,4.4,11.6 [scale]   (times in film seconds)
import { bundle } from "@remotion/bundler";
import { openBrowser, renderStill, selectComposition } from "@remotion/renderer";
import path from "node:path";
const times = process.argv[2].split(",").map(Number), scale = Number(process.argv[3] ?? 0.5);
const browserExecutable = process.env.REMOTION_CHROME ?? null, inputProps = { audio: false };
const serveUrl = await bundle({ entryPoint: path.resolve("src/index.ts") });
const puppeteerInstance = await openBrowser("chrome", { browserExecutable });
const composition = await selectComposition({ serveUrl, id: "Film", inputProps, browserExecutable, puppeteerInstance });
const q = [...times];
await Promise.all([0, 1, 2, 3].map(async () => {
  for (let s; (s = q.shift()) !== undefined; )
    await renderStill({ composition, serveUrl, frame: Math.round(s * composition.fps), scale, inputProps, browserExecutable, puppeteerInstance, imageFormat: "jpeg", jpegQuality: 88, output: `out/stills/${s.toFixed(2).padStart(5, "0")}.jpg` });
}));
await puppeteerInstance.close({ silent: true });
