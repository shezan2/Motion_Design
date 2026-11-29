// Bibliotheks-Kopie aus Skill Showreel (Stand 27.10.2026), Playbook playbooks/showcase/skill-showreel.
// TEILBAR. Weiche Zeitachsen-Beschleunigung nach gekuerzter VO-Pause. CUT/WA/WL auch in tools/sfx.py und tools/sound_v4.py eintragen.
// VO-Pause nach "skill" von 1.4 auf 0.5 s gekuerzt (27.10.): der Hook laeuft auf seiner alten Zeitachse,
// zwischen g 76 und 196 weich um 54 (= 0.9 s) beschleunigt (Smoothstep, Spitzentempo ×1.68).
const CUT = 54, WA = 76, WL = 120;
export const hookTime = (g: number) => {
  const x = Math.min(1, Math.max(0, (g - WA) / WL));
  return g + CUT * x * x * (3 - 2 * x);
};
