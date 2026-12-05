import fs from "node:fs";
import { Config } from "@remotion/cli/config";
// In the cloud container: use the preinstalled headless Chromium and software WebGL.
// Elsewhere (e.g. a Mac): Remotion's own browser and the GPU.
const CLOUD_CHROME = "/opt/pw-browsers/chromium_headless_shell";
if (fs.existsSync(CLOUD_CHROME)) {
  Config.setBrowserExecutable(CLOUD_CHROME);
  Config.setChromiumOpenGlRenderer("swangle");
} else {
  Config.setChromiumOpenGlRenderer("angle");
}
Config.setConcurrency(1);
