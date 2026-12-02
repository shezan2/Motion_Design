# Design board in Figma — design together, then build what the user changed

The HTML board (`scripts/board.py`, A/B with `--compare`) is always made and stays the source of truth: it plays the
measured library transitions, works offline and needs no account. Figma is offered on top when the user has it
connected, for what Figma is better at: comments, editing colours/fonts/text by hand, sharing with a client or team.
Figma cannot play the measured curves, so transitions appear there as annotation cards that point back to the HTML board.

The loop: the director builds the designs in Figma → the user changes anything there by hand (colours, fonts, text,
move/resize/rotate elements, add or delete layers) → the director reads the file back and builds exactly that.

## When to offer it — always, in the design round
- **Offer it actively in every design round** (and once in onboarding Round C), in one line: "I can also build the two
  designs in Figma: you change whatever you like there (colours, text, move or add elements), I read it back and build it
  exactly like that. HTML only, or also Figma?" Store the answer as a standing `preference` lesson and do not ask again.
- Connected (Figma MCP tools beyond `authenticate`, or Figma skills such as `figma:figma-use`) → go. Only `authenticate`
  listed → call it and give the user the login link. No Figma tools at all → say the Figma connector/plugin has to be added
  once (claude.ai settings → connectors, or the Figma plugin in Claude Code) and continue with HTML meanwhile.
- Uploading = sharing material with an external service: say what goes up (palette, font names, hook text, no footage) and
  wait for the yes. Never upload reference footage or private library entries (`shareable: false`).

## Build
1. `python3 scripts/figma_board.py spec edit/style_A.json --compare edit/style_B.json --out edit/figma_spec.json`
2. Load the Figma skill (`figma:figma-use`, for whole screens `figma:figma-generate-design`) and follow its rules. From the spec:
   - a new file named `file_name` (or a page in a file the user names),
   - per look one variable collection (`variables.collection`) with the colours as COLOR variables, named `role/name`,
   - text styles per font role (`text_styles`); a font Figma does not have is substituted by Figma: list it as a warning,
   - per look two frames (`frames`, 1080×1920) side by side, A left, B right, fills and text bound to the variables/styles,
   - a hidden `safe zones` layer per frame (`safe_zone_layer`),
   - below each look the `transition_cards` (name, family, duration, curve, verdict) + a link/file name of the HTML board.
3. Screenshot the Figma frames and compare with the HTML board stills (`board.html#t=<s>` pauses the HTML board at a
   time): same colours, same fonts, same text break. Fix differences before sending the user the Figma link.
4. Give the user both: the HTML board (motion) and the Figma link (edit/comment).

## Read back — everything the user changed
When the user says they changed something in Figma (or asks "take it from Figma"): read the variables, text styles, the
hook text AND every visible layer of every board frame (node tree: name, type, absolute x/y relative to its frame, width,
height, rotation, opacity, solid fill hex, text content, font size/family, image fills as `image: <layer name>`). Layers are
matched by frame name + layer name — keep the role names from the spec; a layer the user added gets its own name.
Also screenshot each frame (that is what the build must look like). Write `edit/figma_tokens.json`
(`{"palette": [{name, hex}], "fonts": [{role, family, weight}], "key_scene": {headline, sub}, "layout": [{frame, name,
type, x, y, w, h, rotation, opacity, fill, text, font_size, font_family, image}]}`),
then `python3 scripts/figma_board.py merge edit/style_A.json edit/figma_tokens.json --out edit/style_A_figma.json`.
Show the printed diff (`+` added, `~` moved/resized/recoloured/retexted, `-` deleted), rebuild the HTML board from the new
file (it draws the layout at its exact coordinates) and compare it with the Figma screenshots, and only after the user's
yes `project.py lock-style`. From then on `style.layout` is binding for the build: every element sits at those frame
coordinates (px of the 1080×1920 frame, scale for other formats), added layers are built as new elements, deleted ones
stay out. Images the user placed in Figma: export them (asset, `assets.py add`) before building.
A font family changed in Figma needs its font file again (`fonts.py check`) — the merge clears the old file on purpose.
Read Figma comments too and treat them like chat feedback (one-off → brief, lasting → `lessons.py add`).
