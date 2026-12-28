# 2026 recap

A 24 second vertical recap: four objects for four projects, the chrome Ö, then a receipt that hints at a 2027 app.

- `recap.py OUTDIR TEXDIR FONT.ttf`: the objects, sets and storyboard stills (needs `SHAPES=shapes.npz` from `../ozen-six-materials/shapes.py`). TEXDIR holds phone captures of each site (`resq`, `cp`, `out`), a still of the intelli8 film (`film`), three photos (`p1c`, `p2c`, `p3c`) and `receipt`, all PNG.
- `storyboard/`: the page, `captions.js` (words on the stills) and `receipt.js` (the paper).
- `beats.py`: when everything happens. `anim.py`: one PNG per frame, resumable (also needs `cptall` and `film/001.png`… in TEXDIR, plus `rugby`, `hoop`, `boots`, `blur`, `back`). `labels.js`: captions. `sound.py`: effects. `finish.py`: puts it together.
