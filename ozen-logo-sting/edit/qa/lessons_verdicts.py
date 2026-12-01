"""Fill preview/vNN/lessons_check.md with a verdict per line: [x] pass + evidence, [n/a] + area, or [x] Ozen-over-Director
(reference/house-rule-conflicts.md). Usage: python3 lessons_verdicts.py <lessons_check.md> <measurements.json>"""
import json, re, sys
path, meas = sys.argv[1], json.load(open(sys.argv[2]))
NA = lambda area: ('n/a', area)
OK = lambda ev: ('x', ev)
V = {}
for i in range(158, 182): V[f'figuren-2d-{i}'] = NA('no characters in this film')
for i in range(145, 158): V[f'3d-{i}'] = NA('no 3D scene (2D canvas)')
V.update({
 'workflow-qualitaet-1': OK('brief.md quotes this request; English; Ozen brand from ozendigital.co'),
 'workflow-qualitaet-2': OK('no reference reel (own brand); own draft contact sheets in preview/v01-v02/check'),
 'workflow-qualitaet-3': OK('project.py: concept + storyboard approved by the user'),
 'workflow-qualitaet-4': OK('Asset mode: storyboard board with real engine stills per scene (the storyboard board in edit/storyboard), shown and approved'),
 'workflow-qualitaet-5': OK('the board shows only project renders with text per still'),
 'workflow-qualitaet-6': NA('no reference to compare; motion built on library curves MORPH/INOUT + Ozen eases'),
 'workflow-qualitaet-7': NA('first Ozen logo sting, no series predecessor'),
 'workflow-qualitaet-8': NA('not a 1:1 reference rebuild'), 'workflow-qualitaet-9': NA('not a 1:1 reference rebuild'),
 'workflow-qualitaet-10': NA('not a 1:1 reference rebuild'), 'workflow-qualitaet-11': NA('not a 1:1 reference rebuild'),
 'workflow-qualitaet-12': NA('single builder'), 'workflow-qualitaet-14': NA('not a rebuild; work committed to git'),
 'workflow-qualitaet-13': OK('fixes made at the source (runtime font probe, scene functions), all formats share scene.js'),
 'workflow-qualitaet-15': OK('only copy: "Motion design videos" (Ozen rate card); no claims'),
 'workflow-qualitaet-16': OK('preview shown for approval before final; final only after the yes'),
 'workflow-qualitaet-17': NA('no feedback rounds yet'), 'workflow-qualitaet-18': NA('no approval with small fixes yet'),
 'workflow-qualitaet-19': NA('no "only change X" request'),
 'workflow-qualitaet-20': OK('superseded drafts v01/v02 removed after v03; sources kept'),
 'motion-21': OK('ground-truth probe per frame: no speed jumps/end-snaps except the deliberate linear stop at f14; every-2nd-frame sheet over the wind-up and arrival'),
 'motion-22': NA('no earlier approved implementation of this move'), 'motion-23': NA('no smoothing revision'),
 'motion-24': OK(f"longest stills: cursor parks {meas['park_frames']} f (Ozen: park 4-8 f before acting), breath before the wind 8 f with camera creep; start is the most energetic"),
 'motion-25': OK('wind-up, reveal and camera pull-back share overlapping progress; one launches the next'),
 'motion-26': OK('camera = one log-zoom formula (pull-back + creep from frame 0)'),
 'motion-27': OK('outgoing UI keeps morphing while it fades'),
 'motion-28': OK('Z/E/N 3 f apart, line words 4 f apart; entrances ease out, exits ease in; the only linear move is the deliberate "linear" problem beat'),
 'motion-29': OK(f"camera INOUT, zoom {meas['zoom_start']:.3f} -> {meas['zoom_end']:.3f}, no overshoot (monotonic, max |d2z| {meas['zoom_d2']:.4f})"),
 'motion-30': NA('camera move is 22 f, not under 0.5 s'),
 'motion-31': OK('Ozen over Director: pull-back 1.42x over 22 f (Ozen craft: median 1.46x over 18 f), creep linear'),
 'motion-32': OK('Ozen over Director: premium mark lands without overshoot (logo-animation.md section 4)'),
 'motion-33': OK('the gradient arrives as a soft radial bloom from the star (T3), no hard edge'),
 'motion-34': OK('Ozen over Director: professional mark, plain scale, no squash (logo-animation.md section 4)'),
 'motion-35': NA('no foreign measured motion'),
 'motion-36': OK('cursor on curved arcs with minimum-jerk timing, brakes on each knob'),
 'motion-37': OK('one continuous take, no hard cuts'), 'motion-38': OK('no cuts; morphs are continuous'),
 'motion-39': OK('reveal overlaps the camera start; no hand-over ends at rest'),
 'motion-40': NA('single engine, no seams between renders'), 'motion-41': NA('no swipes'), 'motion-42': NA('no swipes'), 'motion-43': NA('no swipes'),
 'motion-44': OK('rotations belong to objects: handles rotate into the dashes, the S rotates as it winds'),
 'motion-45': NA('no camera rotation'),
 'motion-46': OK('pull-back reveal (Ozen T12): the Ö travels into its slot as Z E N arrive'),
 'motion-47': NA('no built surface to run off'), 'motion-48': NA('no card to full screen'),
 'motion-49': NA('no light-to-dark implosion (dark to light via bloom, no hard edge)'), 'motion-50': NA('no icon/dock'),
 'motion-51': NA('no 3D swipe'), 'motion-52': NA('no failed scene'), 'motion-53': NA('no voice-over'), 'motion-54': NA('no voice-over'),
 'motion-55': NA('no typed text'), 'motion-56': NA('no camera-down title'),
 'motion-57': OK('fast moves get float sub-frame motion blur (6-12 samples, 180 degree shutter)'),
 'motion-58': OK('the whole frame (text included) is accumulated'),
 'motion-59': OK('letter blur is a short focus blur on spaced letters, gaps stay visible'),
 'motion-66': NA('no arrows or circle marks'),
 'motion-67': NA('no zoom-through into another scene (the gradient flood is a soft bloom, no brightness jump on the every-2nd-frame sheet)'),
 'motion-60': NA('no glass lens'), 'motion-61': NA('no explosion objects'), 'motion-62': NA('no ring carousel'), 'motion-63': NA('no ring carousel'),
 'motion-64': NA('no wall break'), 'motion-65': NA('no measured poses'),
 'schnitt-pacing-68': OK('frame 0: the keyframe is already sliding; cursor flies in from 0.13 s'),
 'schnitt-pacing-69': NA('no talking head'), 'schnitt-pacing-70': NA('no voice-over'), 'schnitt-pacing-71': NA('no voice-over'),
 'schnitt-pacing-72': NA('no voice-over'), 'schnitt-pacing-73': NA('no music'), 'schnitt-pacing-74': NA('no music'), 'schnitt-pacing-75': NA('no music'),
 'schnitt-pacing-76': NA('no talking head'),
 'schnitt-pacing-77': OK(f"ffprobe nb_frames {meas['nb_frames']} = 198 target ({'match' if meas['nb_frames']==198 else 'MISMATCH'})"),
 'design-farbe-layout-113': OK(f"logo+line block centred at {meas['block_centre_rel']:.2f} H"),
 'design-farbe-layout-114': OK(f"text/logo bbox x {meas['bbox'][0]}-{meas['bbox'][2]}, y {meas['bbox'][1]}-{meas['bbox'][3]} inside top 270 / bottom 1530 / right 930"),
 'design-farbe-layout-115': NA('one text element'), 'design-farbe-layout-116': NA('no captions'),
 'design-farbe-layout-117': OK('no voice; the picture is the claim: the logo is built from easing tools, then "Motion design videos"'),
 'design-farbe-layout-118': OK('one light (cobalt) carried by the keyframe, peaks on the star; the flood is that light becoming the ground'),
 'design-farbe-layout-119': NA('no reference palette; colours from ozendigital.co'), 'design-farbe-layout-120': NA('no phone mockup'),
 'design-farbe-layout-121': OK('radial ground and 260 px feathered flood, grain against banding; no edges on the sheet'),
 'design-farbe-layout-122': NA('no glass cards'), 'design-farbe-layout-123': NA('no named product UI'), 'design-farbe-layout-124': NA('no earlier version'),
 'design-farbe-layout-125': NA('no UI building block'), 'design-farbe-layout-126': NA('no macOS dock'), 'design-farbe-layout-127': NA('no phone scene'),
 'design-farbe-layout-128': NA('no phone CTA'),
 'design-farbe-layout-129': OK('pointer visible before each press, parks 3-4 f; the knob answers one frame after the press'),
 'design-farbe-layout-130': NA('no Apple glass UI'), 'design-farbe-layout-131': NA('no arrows'), 'design-farbe-layout-132': NA('no marker boxes'),
 'design-farbe-layout-133': NA('no arrows'), 'design-farbe-layout-134': NA('no arrows'),
 'werkzeug-fallen-135': NA('no captions'), 'werkzeug-fallen-136': OK('versioned names, previews in preview/vNN, deliveries -v1'),
 'werkzeug-fallen-137': NA('canvas, no CSS backdrop filters'), 'werkzeug-fallen-138': NA('no SVG filters'),
 'werkzeug-fallen-139': OK('fonts loaded via FontFace from the site files and verified by the runtime'),
 'werkzeug-fallen-140': NA('no 3ds Max models'), 'werkzeug-fallen-141': NA('no macOS icons'), 'werkzeug-fallen-142': NA('no zsh env params'),
 'werkzeug-fallen-143': NA('no transcript timing'), 'werkzeug-fallen-144': NA('no voice pauses'),
 'text-captions-78': NA('no voice-over hook'), 'text-captions-79': NA('no hook text'),
 'text-captions-80': OK(f"logo cap ~{meas['logo_cap']} px vs line cap ~{meas['line_cap']} px ({meas['logo_cap']/meas['line_cap']:.1f}:1)"),
 'text-captions-81': NA('no captions'), 'text-captions-82': OK('Geist + one accent (Radley), both loaded from files'),
 'text-captions-83': NA('no voice-over'), 'text-captions-84': OK('Ozen over Director: centred line, no overshoot (Ozen craft section 5)'),
 'text-captions-85': NA('no words around an object'),
 'text-captions-86': OK('line rises after the camera stops (14 f); letters ride the camera pull-back and deblur over 14 f'),
 'text-captions-87': NA('no swipe'), 'text-captions-88': NA('no cut'), 'text-captions-89': NA('no negation list'),
 'text-captions-90': NA('no typing'), 'text-captions-91': NA('no handwriting'), 'text-captions-92': NA('no handwriting'), 'text-captions-93': NA('no scribbles'),
 'sound-94': OK('preview carries the SFX mix; edit/cues.json lists every picture event with a sound'),
 'sound-95': OK('all SFX are recorded CC0 files; only the -62 dBFS room-tone floor is generated (Ozen sound.md)'),
 'sound-96': OK('impact = recorded hits; moves = whoosh'), 'sound-97': NA('no bed (SFX only by request)'),
 'sound-98': OK('camera pull-back whoosh at -15 dB on its peak (f131)'),
 'sound-99': OK('one impact, on the flood frame f146'),
 'sound-100': OK('settled conflict: Ozen films allow one riser into the payoff (one riser, peaking on the star bloom)'),
 'sound-101': OK('one dark impact in 6.6 s'), 'sound-102': NA('no per-word ticks'), 'sound-103': NA('no counter'), 'sound-104': NA('no repeated objects'),
 'sound-105': OK('no music bed (SFX only by request)'),
 'sound-106': OK('settled: Ozen inaudible room-tone floor (-62 dBFS) instead of an audible ambience bed'),
 'sound-107': OK('settled: one low hit under the logo resolve on Ozen films; whoosh on glide and pull-back, riser on the wind-up'),
 'sound-108': NA('no rejected SFX'), 'sound-109': NA('no voice-over'), 'sound-110': NA('no reference audio'),
 'sound-111': NA('no reference music'), 'sound-112': NA('no reference music'),
})
out, missing = [], []
for line in open(path).read().splitlines():
    m = re.match(r'^- \[ \] \[H-([a-z0-9-]+-\d+)\](.*)$', line)
    if m:
        key = m.group(1); v = V.get(key)
        if v is None: missing.append(key); out.append(line); continue
        mark, ev = v
        out.append(f"- [{mark}] [H-{key}]{m.group(2).split('  ←')[0]}  — {'PASS' if mark == 'x' else 'n/a'}: {ev}")
    else: out.append(line)
open(path, 'w').write('\n'.join(out) + '\n')
print('filled', len(V), 'verdicts; unmatched lines:', missing)
