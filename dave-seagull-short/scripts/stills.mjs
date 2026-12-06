// usage: node stills.mjs <outdir> <scale> frame1 frame2 ...
import { bundle } from "@remotion/bundler";
import { renderStill, selectComposition } from "@remotion/renderer";
import path from "node:path";
const [out, scale, ...frames] = process.argv.slice(2);
const root = path.resolve(path.dirname(new URL(import.meta.url).pathname), "..");
import fs from "node:fs";
const CLOUD = "/opt/pw-browsers/chromium_headless_shell", cloud = fs.existsSync(CLOUD);
const serveUrl = await bundle({ entryPoint: path.join(root, "src/index.ts"), publicDir: path.join(root, "public") });
const inputProps = { post: { dpr: Number(scale) } };
const opts = { serveUrl, id: process.env.COMP ?? "SeagullShort", inputProps, ...(cloud ? { browserExecutable: CLOUD } : {}), chromiumOptions: { gl: cloud ? "swangle" : "angle" }, timeoutInMilliseconds: 240000 };
const composition = await selectComposition(opts);
for (const f of frames) {
  const t0 = Date.now();
  await renderStill({ ...opts, composition, frame: Number(f), output: path.join(out, `f${String(f).padStart(4, "0")}.png`), scale: Number(scale), overwrite: true });
  console.log(f, ((Date.now() - t0) / 1000).toFixed(1) + "s");
}
