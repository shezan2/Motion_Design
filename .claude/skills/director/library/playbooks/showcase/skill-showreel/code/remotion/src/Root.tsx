// Bibliotheks-Kopie aus Skill Showreel (Stand 27.10.2026), Playbook playbooks/showcase/skill-showreel.
// Composition SkillReel (W/H/FPS aus theme.ts, Laenge aus cues.ts).
import {Composition} from 'remotion';
import {Reel} from './Reel';
import {FPS, DURATION, W, H} from './theme';

export const Root = () => (
  <Composition id="SkillReel" component={Reel} durationInFrames={DURATION} fps={FPS} width={W} height={H} />
);
