// Bibliotheks-Kopie aus Skill Showreel (Stand 27.10.2026), Playbook playbooks/showcase/skill-showreel.
// TEILBAR. 1920x1080, FPS 60, Szenen rechnen in g = 60stel Sekunden. Palette ref-keynote-ui-keynote.
import {TOTAL_S} from './cues';
export const W = 1920;
export const H = 1080;
export const CX = W / 2;
export const CY = H / 2;
// Ausgabe 24 fps (wie die ref-keynote-ui-Referenz). Szenen rechnen intern in 60stel-Sekunden: g = frame * 2.5
export const FPS = 60; // war 24: schnelle Moves ruckelten (ref-keynote-ui 30). Szenen rechnen in 60steln, Timing unveraendert
export const G = 60 / FPS;
export const DURATION = Math.round(TOTAL_S * FPS); // Laenge kommt aus plan/beats.json
export const sec = (s: number) => Math.round(s * FPS);

export const INTER = 'InterReel';

// ref-keynote-ui keynote: heller Verlauf, Grau-Tinte, eine Akzentfarbe pro Szene
export const C = {
  bgTop: '#D8D6D7',
  bgBot: '#F3F2EE',
  ink: '#3A3940',
  grey: '#9A9A9A',
  light: '#C9C8CC',
  box: '#F7F7F7',
  hair: '#DDDCE0',
  amber: '#E8AC15',
  amberHandle: '#E4A728',
  amberSel: 'rgba(231,217,181,0.6)',
  blue: '#1F56E8',
  blueDeep: '#0549EC',
  blueGlow: '#448EF9',
  btn: '#3D3B41',
  btnHover: '#747277',
  lime: '#4BDC0C',
  green: '#5BE41B',
};

// Chip-Paletten (Fuellung / Text) aus ref-keynote-ui S9
export const TINT = {
  indigo: ['#E2DDF8', '#5B3FD6'],
  blue: ['#DCE6FA', '#2F5BE0'],
  green: ['#C6EAC0', '#3DB83D'],
  orange: ['#FBE0CF', '#E8742E'],
  red: ['#F8D2D6', '#E23B4E'],
} as const;
