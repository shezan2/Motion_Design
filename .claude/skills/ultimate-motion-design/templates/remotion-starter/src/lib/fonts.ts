// Explicit font loading: delayRender until every FontFace is loaded and usable; cancelRender on failure.
// A font that silently falls back to a system face is a known failure mode, so a missing file stops the render.
import {cancelRender, continueRender, delayRender, staticFile} from 'remotion';
import {PROJECT} from '../project';

let started = false;

export const loadFonts = () => {
  if (started || PROJECT.fonts.length === 0) return;
  started = true;
  const handle = delayRender(`loading ${PROJECT.fonts.length} font(s)`, {timeoutInMilliseconds: 30000});
  Promise.all(
    PROJECT.fonts.map(async (f) => {
      const face = new FontFace(f.family, `url(${staticFile(f.file)})`, {weight: f.weight ?? 'normal', style: f.style ?? 'normal'});
      try {
        await face.load();
      } catch (e) {
        throw new Error(`font "${f.family}" failed to load from public/${f.file}: ${(e as Error).message ?? e}`);
      }
      document.fonts.add(face);
      const probe = `${f.style ?? 'normal'} ${f.weight ?? 'normal'} 64px "${f.family}"`;
      if (!document.fonts.check(probe)) throw new Error(`font "${f.family}" loaded but not usable (${probe})`);
    }),
  )
    .then(() => document.fonts.ready)
    .then(() => continueRender(handle))
    .catch((err) => cancelRender(err));
};

export const fontStack = (): string =>
  (PROJECT.fonts[0] ? `"${PROJECT.fonts[0].family}", ` : '') + PROJECT.fallbackStack;
