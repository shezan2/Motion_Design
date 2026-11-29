// Bibliotheks-Kopie aus Skill Showreel (Stand 27.10.2026), Playbook playbooks/showcase/skill-showreel.
// TEILBAR. Laedt Inter (OFL) per FontFace aus public/fonts/Inter-{Regular,Medium,SemiBold,Bold}.ttf (Fonts NICHT enthalten, von rsms.me/inter oder Google Fonts holen).
import {continueRender, delayRender, staticFile} from 'remotion';
import {INTER} from './theme';

let loaded = false;

// Ohne FontFace faellt der Browser still auf eine Systemschrift zurueck.
export const loadFonts = () => {
  if (loaded || typeof document === 'undefined') return;
  loaded = true;
  const handle = delayRender('Fonts laden');
  const faces = [
    new FontFace(INTER, `url(${staticFile('fonts/Inter-Regular.ttf')})`, {weight: '400'}),
    new FontFace(INTER, `url(${staticFile('fonts/Inter-Medium.ttf')})`, {weight: '500'}),
    new FontFace(INTER, `url(${staticFile('fonts/Inter-SemiBold.ttf')})`, {weight: '600'}),
    new FontFace(INTER, `url(${staticFile('fonts/Inter-Bold.ttf')})`, {weight: '700'}),
  ];
  Promise.all(faces.map((f) => f.load()))
    .then((list) => {
      list.forEach((f) => (document.fonts as unknown as {add: (f: FontFace) => void}).add(f));
      continueRender(handle);
    })
    .catch((e) => {
      console.error(e);
      continueRender(handle);
    });
};
