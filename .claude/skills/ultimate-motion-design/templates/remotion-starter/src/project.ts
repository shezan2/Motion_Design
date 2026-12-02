// Project settings in ONE place. Fonts: put the files in public/fonts/ and list them here; every font is loaded
// explicitly before the first frame and the render aborts if one fails (no silent fallback).
export type FontSpec = {family: string; file: string; weight?: string; style?: string};

export const PROJECT = {
  width: 1080,
  height: 1920,
  fps: 60,
  platform: 'reels' as 'reels' | 'tiktok' | 'shorts' | 'none',
  fonts: [] as FontSpec[], // e.g. [{family: 'Display', file: 'fonts/Display.woff2', weight: '800'}]
  fallbackStack: 'system-ui, -apple-system, Helvetica, Arial, sans-serif',
};
