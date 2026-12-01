# Ozen Digital / logo sting "The Ease" / v1

Idea: the Ö is one S-shaped stroke wound around a four-point star with two slanted dashes, i.e. an eased bezier curve, a
keyframe and two handles, so the film builds the mark out of a motion designer's tools. Only ÖZEN can own this (cover the
logo and the build no longer makes sense).

Beats:
- 0.0-0.9 s Linear: a keyframe slides at constant speed (even ghosts and spacing dots) and stops dead; buys "mechanical motion".
- 0.9-2.7 s Shape the ease: a cursor drags handle 1, then handle 2; the path becomes an S and the dots bunch at the ends; buys "a designer makes motion feel right".
- 2.7-4.1 s The curve is the mark: the keyframe glides with that ease, the S winds into the Ö, the diamond grows into the star, the handles land as the umlaut; buys the payoff.
- 4.1-6.6 s ÖZEN: camera pulls back, Z E N cascade in, the site's hero gradient floods the ground, "Motion design videos"; brand resolve with a 1.17 s hold.

Real: the logo (ozendigital.co/ozen-title-logo.png, split into exact layers, drawn white as on the site; final frame
matches the source at IoU 0.997 in all formats), the site's hero gradient, the site fonts Geist and Radley (OFL), the
rate-card line "Motion design videos".
Illustrative: the motion-path editor (stylised pen/graph UI, no product named) and the cursor.

Music: none (SFX only, as chosen). SFX: 7 CC0 recordings (edit/sfx/CREDITS.md): tick, click, whoosh, one riser into the
reveal, one low hit under the logo, triangle shimmer; -62 dBFS room-tone floor.   Voice: none.

look.py (9:16): length 6.60 s (198 frames), G0 PASS, G2 PASS, G3 end hold 1.17 s, final shot 24 %, -14.2 LUFS, -3.8 dBTP,
hit synced to the flood (1 of 1 within 80 ms). 16:9 and 1:1: same audio, G0/G2/G3 PASS (1:1 end hold 1.03 s).
project.py show: ok to show for all three; accepted spots: cursor parks 4 f before each press, the press squash and knob
answer, and pixel-estimator artefacts on small objects (ground-truth probe: no speed jumps except the deliberate stop at f14).
qa.py: 0 FAIL in all formats (WARNs = the same small-object artefacts). Safe zone (9:16): logo + line at x 175-903,
y 779-1085.

Frames (9:16, every ~8 f): straight path with the keyframe sliding; keyframe at the end, cursor entering; cursor parked on
handle 1; knob pressed (cobalt); path bending; cursor moving to handle 2; handle 2 pressed; S forming; S complete, cursor
leaving; keyframe gliding; keyframe resting at the centre; the S winding up, handles flying; star blooming, stroke drawing
on; Ö complete, Z entering; ZEN settling; cobalt flare; gradient flooding; "Motion" rising; resolved logo and line holding.

Still to improve:
- The logo is a 1024 px raster, so it is never drawn above native size (camera zoom is capped). A 4K or larger version
  needs the vector wordmark from the Figma "Ozen" file (Branding Package).
- The line sits at 3.6:1 contrast on the lightest part of the gradient behind it (passes 3:1 for display type, same as the
  site's OG image); a darker crop of the gradient would lift it to about 4.5:1.
- The open is near-silent for 0.42 s (room tone only) by choice; a soft sound on frame 0 is an option.
- A logo-only cut (no line) is a one-line change if you want a version for website and software posts.
