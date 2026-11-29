# Assets and fonts — finding, approving, recording, shipping

Every file that ends up in a video has a recorded origin. The manifest is `<project>/edit/assets.json`
(`scripts/assets.py`, schema `<skill>/schema/assets.schema.json`); the library's `tools/license_scan.py --project <dir>`
reads the same file with the same rules, so project and library are checked by one rule set.

| Status | Meaning | In a final render? |
|---|---|---|
| `own` | shot or made by the user | yes |
| `generated` | from a script or service; a `<file>.provenance.json` sits next to it | yes, within that service's terms |
| `licensed` | third-party, licence and source page recorded | yes, as the licence allows |
| `reference-only` | for study, layout, mood — never shown | **no** |

## Search workflow (images, video, music, SFX)
1. **Order of sources:** the user's own material → their libraries (profile) → free/stock sites whose licence allows the use
   → generation (Higgsfield, ElevenLabs, `sfx_synth.py`) → build it (code/vector).
2. **Collect candidates, don't download yet.** Browse with the browser tools when available; keep page URL, author and the
   licence line of each candidate. Note anything that limits use (attribution, no resale of unmodified files, editorial only,
   no trademarks/people releases).
3. **Candidate contact sheet for approval.** Save previews into `<project>/edit/candidates/` (low-res is fine), tile them with
   `scripts/sheet.py`-style numbering (1…n, source under each tile) and ask the user to pick. Previews are `reference-only`.
4. **Download the full resolution** of the picks only, from the source page itself (no re-uploads, no thumbnails).
5. **Record it immediately:**
   `python3 scripts/assets.py add <file> --project <dir> --source <page url> --author "<name>" --licence "<licence>"`
   Generated files: `python3 scripts/assets.py scan --project <dir>` picks up every provenance file.
   Reference frames / competitor clips: `--use reference`.
6. **Before every delivery:** `python3 scripts/assets.py verify --project <dir> --final <render>` — fails if a
   reference-only asset or an unregistered media file is referenced by the project's code/data, or a licensed asset has no
   licence. `assets.py credits` prints the attribution lines (CC BY etc.) for the caption or description.

## Fonts
- `scripts/fonts.py find "bold display sans"` — free families only (OFL-1.1 / Apache-2.0) from the Fontsource catalogue,
  ranked by Google Fonts popularity, marked if already installed. Roles: display/hook/headline, caption, serif/editorial/accent,
  mono, script, condensed/caps.
- `scripts/fonts.py get "<Family>" --project <dir> --weights 400,800` — files from the official Fontsource distribution into
  `<project>/fonts/<id>/` with `LICENSE.txt`, plus `fonts.json` (hashes, URLs) and `fonts.css` (`@font-face`, `font-display: block`),
  and an entry in `assets.json`.
- `scripts/fonts.py check <project> [--client]` — every family used in CSS/TSX/JSON must resolve to a font file that opens;
  otherwise the render falls back without an error. Licence class per file comes from `<library>/licenses/rules.json`:
  `bundle` (free, may ship with LICENSE.txt), `user-download` (free to use, file not redistributable), `private`
  (licensed to one owner — client use only if that licence covers it), `review`. `--client` refuses personal-use-only fonts.
- After the first still of a render: `scripts/fonts.py width <font file> "<line>" --size <px>` gives the width the line must
  have; more than ~3 % off in the still means a fallback or another weight is drawn.
- Commercial fonts from the style menu stay on the user's machine; for anything shipped to others, offer the free alternative.
