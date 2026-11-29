# Effect intensity by video type

How much motion a video can carry depends on what it has to earn: **trust and clarity** (corporate, explainer,
testimonial) or **attention in the first second** (hook reels, teasers). Pick the level from the table, write it into the
brief, then choose library transitions whose measured values sit inside that level. `qa.py` and `preview.py` measure the
result (cuts/min, speed peaks, stills, overshoot), so the level is checked, not just intended.

Numbers come from the approved, shareable entries of the library (`<library>/transitions/*.json`, measured at 60 fps,
px at 1080 wide) and the library's measured technique notes. Levels are guidance; the reference video, when there is
one, always wins — measure it with `ref_analyze.py` and match its numbers instead.

## The five levels

| Level | Feel | Cuts / min | Transitions | Seam speed peak | Overshoot (objects) | Blur | SFX density |
|---|---|---|---|---|---|---|---|
| **1 Calm** | trust, reading time | 6–15 | soft only: `camera-move` creeps, `mask-reveal`, `text-reveal` | ≤ 30 px/f | 0–3.5 % (`SETTLE_SOFT`) | none–3 px | music bed, ≤ 0.3 cues/s |
| **2 Clear** | guided, explanatory | 12–25 | + `land`, `pop-in`, `morph` (0.6–1.1 s) | ≤ 80 px/f | 3.5–8 % | ≤ 6 px | ≤ 0.7 cues/s |
| **3 Lively** | social default | 20–40 | + `push`, `swipe` (0.4–0.75 s), `punch-zoom` | ≤ 200 px/f | 8 % | ≤ 18 px, velocity-following | ≤ 1.5 cues/s |
| **4 Punchy** | hook reel, trailer | 35–70 | + `whip` (≈0.37 s), `zoom-through` (0.57–0.73 s), flashes at chapter borders only | ≤ 400 px/f | 8–9 % | ≤ 27 px swipe / zoom blur | ≤ 2 cues/s |
| **5 Maximal** | teaser sting, first 2 s of a hook only | 60+ | chains of zoom-throughs, camera rush 1.3→1.0 in ~20 f | any, but continuous | 8–9 % | strongest zoom blur | ≤ 2–3 cues/s, never one per frame |

The camera never overshoots at any level; overshoot belongs to objects. Above ~2 effects per second sound turns into
noise at every level (library negative `sfx-zu-dicht-slop`).

## Default level per video type

| Video type | Body | First 1.5 s | Why |
|---|---|---|---|
| Corporate / brand film | 1 | 2 | credibility; motion must never compete with the message |
| Explainer / tutorial | 2 | 3 | the eye follows one object per beat; seams carried by a morph or push |
| Testimonial / interview | 1–2 | 3 | the face carries it; short punches on key words (×1.03–1.15 in 6–15 f), nothing on the speaker's face |
| Talking head with graphics | 2–3 | 4 | graphics and punches on words, creep between them so the frame is never dead |
| Faceless niche / storytelling | 3 | 4 | cut to the words; marks (arrows, circles) are the motion |
| Product teaser / launch | 3–4 | 5 | object-led: every seam carried by the product (morph, zoom-through) |
| Hook reel / ad creative | 4 | 5 | the first frames decide the scroll; calm down after the promise is made |
| Listicle / ranking | 3 | 4 | one repeated transition family per item, varied in direction |
| Longform → clips | as source | 3 | keep the source's level; only the opener gets more |

## Rules for mixing levels
- Drop at most one level per 10 s inside a video, and drop after the hook, not before it.
- One level higher only on structure points: chapter borders, the number reveal, the last line.
- A higher level needs *more continuity*, not less: faster seams must hand over velocity (one shared progress
  variable, overlapping phases) — fast + gap reads as a glitch. `preview.py --expect T=<id>` checks the handover on the pixels.
- Lower levels need *creep*: at level 1–2 the frame still moves slowly between events (12–30 px/s or 0.3–2 %/s zoom),
  otherwise the still-frame check flags dead holds.

## Measured anchors (approved library entries)

| Family | approved | duration range (s) | max overshoot | max blur (px) |
|---|---|---|---|---|
| camera-move | 3 | 1.0–3.0 | 0 % | 0 |
| mask-reveal | 3 | 0.43–0.73 | 0 % | 3.4 |
| text-reveal | 2 | 0.17–0.43 | 0 % | 2.8 |
| land | 4 | 0.6–0.82 | 8 % | 12 |
| pop-in | 2 | 0.23–0.68 | 9 % | 0 |
| morph | 5 | 0.6–5.3 (median 1.1) | 8 % | 7.9 |
| punch-zoom | 3 | 0.7–2.0 | 0 % | 0 |
| push | 3 | 0.73–0.87 | 3.5 % | 18 |
| swipe | 5 | 0.4–0.77 | 1.8 % | 27 |
| whip | 1 | 0.37 | 0 % | 5.1 |
| zoom-through | 3 | 0.57–1.43 | 8 % | 16 |

Regenerate this table after the library grows: count `verdict: approved, shareable: true` per family and read
`duration_s`, `overshoot.pct`, `motion_blur.max_px`.
