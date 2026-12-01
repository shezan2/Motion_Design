# Brand sheet: Ozen Digital (from ozendigital.co, captured 2026-12-01)

| Item | Value | Source |
|---|---|---|
| Logo | ÖZEN wordmark, 1024x264 RGBA PNG, ink #141414 on transparent, 5 alpha levels (hard edges) | `/ozen-title-logo.png` |
| Logo on dark/blue | white (site applies `brightness-0 invert`, header `opacity-95`) | site header + hero, OG image |
| Mark | Ö alone, 500x500 RGBA | `/icon.png` |
| Ground (light) | #faf9f6 warm off-white | CSS `--background` |
| Ground (dark) | #161616 page, #1c1c1c surface | CSS dark tokens |
| Ink | #141414 (light), #ededed (dark) | CSS `--ink` |
| Accent | cobalt #2748c0 (also #2d56c0, #2c52bc) | CSS `--primary` |
| Brand light | hero gradient: royal ~#2346b5, azure ~#2f7fe0, periwinkle ~#b9c6e3 | `/hero-gradient.webp`, OG image |
| Rate-card look (Ozen's own videos) | near-black navy #0a0b14-#12162e, electric-blue card, serif accent word | skill `taste.md` |
| Fonts | Geist (sans, variable 100-900, OFL), Radley (serif 400, OFL) | the site's `_next/static/media/` font files |
| Voice | short, confident, friendly; site: "We build digital platforms" | OG image |

## Logo shapes (measured, logo px)
- Ö = one continuous Z-handed S-stroke: top-right terminal T1 (205,36) -> clockwise right arc -> bottom junction Jb (110,235) -> straight italic axis through the star centre (146,146) -> top junction Jt (182,57) -> anticlockwise left arc -> bottom-left terminal T2 (88,256). Stroke 11-58 px, centerline 853 px long.
- Star: four arms at 0, 113, 180, 293 degrees; the horizontal arms merge into the ring at r=85.
- Umlaut: two slanted parallelogram dashes, 56x17 px, ~43 degree end slant (not round dots).
- ZEN: high-contrast wedge-serif italic, letters touch at serifs (split along 20 degree cuts for animation; reassembly is pixel-exact).

## Contrast
- White logo on navy #0b0d1a: about 18:1. White on the hero gradient's darkest blue (~#2346b5): about 7.5:1; on the lightest periwinkle corner: low, so the logo never sits on that corner.

## Core gesture
Easing: the bezier handle, the motion path, a keyframe. The mark itself is an S-curve wound around a keyframe star.

## Never
Redraw or recolour the logo beyond white/ink; stock imagery; hype words; invented clients or numbers.
