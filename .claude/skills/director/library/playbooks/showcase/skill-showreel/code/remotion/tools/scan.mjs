// Bibliotheks-Kopie aus Skill Showreel (Stand 27.10.2026), Playbook playbooks/showcase/skill-showreel.
// QA-Scan: node tools/scan.mjs <out_dir> <von> <bis> (Frames klein rendern, dann Frame-Differenz). Composition-ID anpassen.
// QA: alle Frames eines Bereichs klein rendern (keine Auslieferung): node tools/scan.mjs out from to
import {bundle} from '@remotion/bundler';
import {renderStill, selectComposition} from '@remotion/renderer';
import path from 'node:path';
const [out, from, to] = process.argv.slice(2);
const serveUrl = await bundle({entryPoint: path.resolve('src/index.ts')});
const composition = await selectComposition({serveUrl, id: 'SkillReel'});
for (let f = Number(from); f <= Number(to); f++) {
  await renderStill({serveUrl, composition, frame: f, scale: 0.2, imageFormat: 'jpeg', output: path.join(out, `s${String(f).padStart(4, '0')}.jpg`)});
}
