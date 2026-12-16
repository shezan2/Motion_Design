# Bloom: 2027 dream planner

A one-page life planner in pink glass. It's a static site (one `index.html`), so any static host can serve it. It is set up for Vercel.

- **Today**: sleep dial (drag it), water glass, supplements, reading counter, steps ring, medals for the week, people I love
- **My week**: type plans as you'd say them (`dentist Tue 4pm`, `pilates every mon wed 8am`)
- **Goals**: a life wheel you tap to score, and a Top 10 for 2027
- **Notes**

Data is saved in the browser (localStorage) on each device. Undo works for every change.

## Run locally

Open `index.html` in a browser, or run `npx serve .` from this folder.

## Deploy

On Vercel, import the repo and set **Root Directory** to `dream-planner`. There is no build step.
