// Reads the shared beat file. Accepts {fps, duration_s?, beats:[{id, t_s}|{id, frame}]} or a bare array.
import raw from '../../beats.json';

export type Beat = {id: string; t_s: number};
type RawBeat = {id: string | number; t_s?: number; frame?: number; start_s?: number; start_f?: number};
type RawFile = RawBeat[] | {fps?: number; duration_s?: number; beats: RawBeat[]};

const file = raw as unknown as RawFile;
const list: RawBeat[] = Array.isArray(file) ? file : file.beats;
const fileFps = Array.isArray(file) ? undefined : file.fps;

export const BEATS: Beat[] = list
  // also accepts Director's edit/beats.json (beats.py build writes start_s / start_f)
  .map((b) => ({id: String(b.id), t_s: b.t_s != null ? Number(b.t_s) : b.start_s != null ? Number(b.start_s)
    : Number(b.frame ?? b.start_f) / (fileFps ?? 60)}))
  .sort((a, b) => a.t_s - b.t_s);

export const beat = (id: string): number => {
  const b = BEATS.find((x) => x.id === id);
  if (!b) throw new Error(`beat "${id}" is not in beats.json (have: ${BEATS.map((x) => x.id).join(', ')})`);
  return b.t_s;
};

export const DURATION_S: number = (!Array.isArray(file) && file.duration_s) || (BEATS.length ? BEATS[BEATS.length - 1].t_s + 1 : 3);
