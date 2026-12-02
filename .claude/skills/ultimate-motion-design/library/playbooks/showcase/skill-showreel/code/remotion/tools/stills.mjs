// Bibliotheks-Kopie aus Skill Showreel (Stand 27.10.2026), Playbook playbooks/showcase/skill-showreel.
// QA-Standbilder: node tools/stills.mjs <out_dir> <frame...> (Composition-ID "SkillReel" anpassen). gl angle fuer WebGL.
// Einmal bundeln, dann beliebig viele Standbilder: node tools/stills.mjs out_dir f1 f2 ...
import {bundle} from '@remotion/bundler';
import {renderStill, selectComposition} from '@remotion/renderer';
import path from 'node:path';
const [out, ...frames] = process.argv.slice(2);
const serveUrl = await bundle({entryPoint: path.resolve('src/index.ts')});
const composition = await selectComposition({serveUrl, id: "SkillReel", chromiumOptions: {gl: "angle"}});
for (const f of frames) {
  await renderStill({serveUrl, composition, frame: Number(f), output: path.join(out, `f${String(f).padStart(4, '0')}.png`), chromiumOptions: {gl: 'angle'}});
  process.stdout.write(f + ' ');
}
