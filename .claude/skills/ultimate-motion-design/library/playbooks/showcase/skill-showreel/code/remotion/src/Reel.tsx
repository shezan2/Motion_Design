// Bibliotheks-Kopie aus Skill Showreel (Stand 27.10.2026), Playbook playbooks/showcase/skill-showreel.
// Braucht public/vo_master.wav, public/sfx_track.wav, public/music_track.wav (nicht enthalten). Jede Szene bekommt die globale Frame-Nummer g.
import {AbsoluteFill, Audio, staticFile, useCurrentFrame} from 'remotion';
import {loadFonts} from './fonts';
import {Hook} from './scenes/Hook';
import {Montage, MONTAGE_END, MONTAGE_START} from './scenes/Montage';
import {Part3} from './scenes/Part3';
import {Part4, PART4_START} from './scenes/Part4';
import {hookTime} from './hookTime';
import {Background, Finish} from './ui';
import {G} from './theme';

loadFonts();


// Jede Szene bekommt die GLOBALE Frame-Nummer g; Zeiten kommen aus dem VO-Transkript.
export const Reel = () => {
  const g = useCurrentFrame() * G;
  return (
    <AbsoluteFill>
      <Background />
      {g < MONTAGE_START && <Hook g={hookTime(g)} />}
      {g >= MONTAGE_START && g < MONTAGE_END && <Montage g={g} />}
      {g >= MONTAGE_END && g < PART4_START + 16 && <Part3 g={g} />}
      {g >= PART4_START && <Part4 g={g} />}
      <Finish g={g} />
      <Audio src={staticFile('vo_master.wav')} />
      <Audio src={staticFile('sfx_track.wav')} />
      <Audio src={staticFile('music_track.wav')} />
    </AbsoluteFill>
  );
};
