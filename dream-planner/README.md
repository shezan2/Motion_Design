# Ifru's planner

An all-in-one planner for one person: Ifru, a Year 3 medical student. It is pink glass, with a heart-and-ECG theme.

## What it does

- **Today**: the day's plan, current placement, exam countdown, sleep dial, water, study (questions, Anki, minutes), focus timer, habits, to do, weight, mood and a line of reflection, supplements, steps, spending, medals, people. Choose, hide and reorder these cards in Me & settings.
- **Calendar**: type plans the way you'd say them (`ward round tue 8am`, `teaching every thu 2pm`), or tap an empty slot. Events are colour-coded: placement, teaching, on call, study, exam, personal.
- **Study**: exams with countdowns, a question bank chart, topic confidence from 1 to 3, and "revise next".
- **Placement**: rotations, an anonymous case log, and a clinical skills logbook with sign-offs.
- **To do, Habits** (with streaks and a 12-week heatmap), **Body & weight** (chart, goal, BMI, sleep and steps, workouts), **Money**, **Goals** (life wheel and Top 10), **Journal** and **Insights** (year in pixels, week against last week, mood).
- Undo works for every change. You can export and import a JSON backup.

## Accounts and sync

The planner has one owner. The first person to create an account becomes the owner, and sign-up then closes. Her data is saved on the device straight away and synced to her account, so it follows her to every device she signs in on. When two devices change things at the same time, the changes are merged.

There is no password-reset email. If the password is lost, delete `meta/owner.json` and the user file from the Blob store and sign up again. Her data file stays in the store.

Without the environment variables below, the site still works, but everything is saved only on the device.

## Deploy on Vercel

1. Set **Root Directory** to `dream-planner`. There is no build step.
2. Under Storage, create a **Blob** store with **private** access and connect it to the project. This adds `BLOB_STORE_ID` (or, for older stores, `BLOB_READ_WRITE_TOKEN`). Either works.
3. Add `AUTH_SECRET`, a long random string, for Production and Preview.
4. Redeploy.

## Run locally

```
npm install
npm run dev
```

Then open http://localhost:3000. Locally, accounts are stored as files in `.data/`.
