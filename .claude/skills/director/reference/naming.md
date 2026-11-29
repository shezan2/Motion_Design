# Project layout, naming, versions, cleanup

`python3 "<skill>/scripts/project.py" init <project>` creates this layout (existing files are never touched):

```
<project>/
  edit/                 everything that DEFINES the video (small, text, worth keeping)
    brief.md            the order (approved = binding)
    script.md           approved script (if there is a voice)
    cues.txt|json       storyboard as data -> beats.py
    beats.json/.ts/.js  the one timing source (reference/beats.md)
    plan.json           ffmpeg build plan (build_story.py)
    ref/                reference breakdown (ref_analyze.py output)
    .director/          project memory: state.json, style.lock.json, log.jsonl (project.py)
  cache/                regenerable intermediates: frames, proxies, raw transcripts, analysis scratch — safe to delete
  preview/vNN/          one folder per review round: v01, v02, v03-hook ... never reused, never overwritten
  final/                deliveries only
  logs/                 render logs, check reports, doctor output
  .gitignore            keeps .env, cache/ and logs out of version control
```

## Names
- Deliveries: `final/<Name>_rawcut.mp4` (no captions/graphics) and `final/<Name>_final.mp4`. Variants add a short tag
  before the suffix: `<Name>_mirror_final.mp4`, `<Name>_16x9_final.mp4`.
- A re-delivery of the same file gets `_v02`, `_v03` … (`build_story.py` does this automatically; `config.out_path(..., version=True)`
  for own scripts). The first delivery has no suffix. Never overwrite a file the user has seen.
- Review renders go into the NEXT `preview/vNN/` (`project.py new-preview [--label hook]` creates it and logs it). Inside a
  preview folder: `<Name>_preview.mp4`, `sheet.png` (contact sheet), `marks.png`, `notes.md` (what changed vs. the previous round).
- `<Name>`: letters, digits, `-`; no spaces in delivery names (platform uploads and other tools handle them badly). Folder
  names may contain spaces; every script quotes paths.

## Versions and approvals
- Gates in order: brief → script → design (style lock) → rough → preview → final. `project.py approve <gate> --note "..."`
  records who, when, which file and its SHA-256. A gate that does not apply is `skip`ped with a reason.
- `project.py status` re-hashes every approved file: an approved brief/script/preview that was edited afterwards shows as
  **STALE** and must be re-approved (or reverted) before the next step.
- Changing an approved style value needs `lock-style ... --unlock --reason "..."`; the design gate drops back to pending.

## Cleanup
- Only after the **final** gate is approved and its file is unchanged: `project.py cleanup` (dry run) lists what would go —
  `cache/*` and every `preview/vNN` except the approved and the newest one. `project.py cleanup --yes` (after the user agreed)
  MOVES them to the OS trash (macOS `~/.Trash`, Linux freedesktop trash). Nothing is deleted permanently; on systems
  without a known trash folder the command refuses and the user deletes by hand.
- `edit/`, `final/` and the project memory are never cleaned.
