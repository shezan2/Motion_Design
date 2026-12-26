# Ozen Flow launch film: storyboard

A product-reveal film for Ozen Flow, Ozen Digital's motion design studio. 41 s, 11 shots, 16:9 and 9:16 from one timeline.

**Idea:** everything looks good now, and almost nothing moves you. A huge, unidentifiable object is lit in the dark. It turns out to be the Ö in the ÖZEN logo.

**Material:** the logo is blade-cut chrome everywhere it appears: a ridge down every stroke, a thin bright rim, hard strip lights in a black room, and narrow colour fringes. Sharp and technical, never soft or melted.

Open `storyboard/index.html` to play the animatic. `storyboard/film.js` draws every frame with `draw(ctx, width, height, seconds)`. `storyboard/chrome.js` shades the metal live in WebGL2 from `chrome-data.js`, which `tools_sdf.py` bakes from the website logo PNGs. Browsers without WebGL2 get a flat white logo.

| # | Time (s) | Shot | On screen (characters, minimum seconds at 17 characters a second) | Voice | Sound |
| --- | --- | --- | --- | --- | --- |
| 1 | 0–3.5 | Two slits of light open into chrome blades | Everything looks good now. (26, 1.5) | Everything looks good now. | Held low note, slow pulse |
| 2 | 3.5–7.5 | One cold light runs along a giant curve of dark chrome | Almost nothing moves you. (25, 1.5) | Almost nothing moves you. | Pulse tightens |
| 3 | 7.5–10.5 | The blade-cut star at the core, cold light turning to gold | So we made something that does. (31, 1.8) | So we made something that does. | Heartbeat, unresolved chord |
| 4 | 10.5–12 | Two hairlines, everything stops | None | None | Silence |
| 5 | 12–16.5 | Flash, the chrome Ö swings to face us, dashes land, ÖZEN Flow | Introducing ÖZEN Flow (21, 1.2) | Introducing Ozen Flow. | Full chord, two-note sound logo |
| 6 | 16.5–19.5 | Grey product screen fades in all at once | Your product. (13, 1) | This is your product. | One dull tick |
| 7 | 19.5–24 | Same screen, built part by part; the chrome dashes become the button and the chart line | Your product, in Flow. (22, 1.3) | This is your product, in Flow. | Rising scale, one note a part |
| 8 | 24–29.5 | Four pieces of work, full frame, then a wall; the last is the chrome Ö | Four labels, once the wall settles | Launch films. Product videos. Ads. Logos that live. | Four climbing hits |
| 9 | 29.5–33 | Three words, each moving the way it means; sets up the question | Calm. / Bold. / Alive. (one at a time, 1 s or more each) | Calm. Bold. Alive. | Soft swell, heavy hit, bouncing run |
| 10 | 33–36.5 | The question, a chrome dash as the cursor | What do you want people to feel? (32, 1.9) | What do you want people to feel? | Near silence |
| 11 | 36.5–41 | Chrome end card with one slow reflection, then the dashes narrow back to slits and loop | Bring your brand to life. ozendigital.co (40, 2.4) | Ozen Flow. Bring your brand to life. | Chord and sound logo |

## Release

1. Three days before: a 12 s teaser, shots 1 to 4, with the launch date and no name.
2. Launch day: 16:9 on the Ozen Flow page and LinkedIn, 9:16 as the Reel.
3. The two weeks after: "Two dashes", one feeling per post.

## Before the final build

- Use the original logo from Figma. `storyboard/logo.js` is a trace of the website PNGs.
- The final build lives in `film/` (see its README): voice and sound effects only, no music, with and without the metal.
- The sunrise gradient is matched by eye to earlier Ozen frames. Check it against the Branding Package.
- The product screen is a made-up sample, and the sound is a rough browser synth.
- An AI voice needs Instagram's AI label.
