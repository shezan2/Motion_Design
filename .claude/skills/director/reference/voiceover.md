# Voice-over — writing a script that fits the first time

## 1. Budget before writing
`python3 scripts/vo_budget.py budget --length 30 --lang de --niche reddit-story [--speed 1.1]`
gives the word range for the target length. Tempo comes from the niche playbook in the library (`formats/**/playbook.md`),
else 150 wpm (German) / 160 wpm (English). TTS speed scales it. About a quarter second of pause per sentence is reserved.
The first 3 seconds hold roughly `wpm / 20` words — that is the hook's budget.

## 2. Writing rules
- Write for the ear: one thought per sentence, the key word at the end of the sentence, ≤ 22 words per sentence.
- The hook names the conflict or the promise in the first sentence; no greeting, no channel or brand name.
- Every sentence earns its seconds; cut adjectives before cutting facts.
- On-screen text is not narration: put it in `[screen: …]` — the checker removes it from the spoken text and lists it
  separately, so captions/graphics show it while the voice says something else (or nothing).
- End on one line that either loops back to the hook or asks one question.

## 3. Hook A / B
Hook A = your first sentence. Hook B keeps the same promise in a different form — question instead of statement, number
instead of image, "you" instead of "I" — within the same word budget. Both go through the same check; the user picks or
tests both (variant matrix).

## 4. Spelling for TTS
`python3 scripts/vo_budget.py check script.txt --length 30 --lang de --niche finance-faceless --write spoken.txt`
expands what TTS engines often misread and lists every change for approval:
numbers (47.000 € → "siebenundvierzigtausend Euro", 3,5 % → "drei Komma fünf Prozent", 10k → "zehntausend"),
years (1998 → "neunzehnhundertachtundneunzig"), ranges (2–3 → "zwei bis drei"), abbreviations (z. B., ca., d. h., e.g., vs.),
and flags acronyms (KI, CEO — spell or say as a word?), URLs and ordinals with a dot. `spoken.txt` is the copy-ready text for
`scripts/tts.py`; the original script stays the source for captions (captions show "47.000 €", the voice says the words).

## 5. After TTS
1. `scripts/transcribe.py` the result (no ElevenLabs: `--provider local`, free faster-whisper word times).
2. `python3 scripts/vo_budget.py diff script.txt words.json --lang de` — dropped, swapped and added words with their time.
   Any difference on a number or a name = regenerate that sentence (after approval) or fix the pronunciation in `spoken.txt`.
3. `scripts/tighten.py` for pauses and loudness; voice stays the spine, picture follows.

## 6. Voice Design — a voice made for this video (ElevenLabs)
Always mention it when there is no voice yet: ElevenLabs can **design a new voice from a text description**, and you write
that description. Good when no stock voice fits the brand, the character or the language.

**The voice prompt** (one paragraph, 2–5 sentences, English works best even for a German voice; name the language/accent):
`<age> <gender> <language + accent>, <timbre: deep/warm/raspy/bright/breathy>, <pace: slow/measured/fast>, <energy and
emotion>, <delivery: conversational/announcer/documentary/whispered>, <recording: close studio mic, no reverb>.`
Write **two** prompts (like the design variants) and say what each is for. Examples:
- Storytelling: "A man in his late 40s speaking German with a neutral standard accent. Deep, warm, slightly raspy voice,
  calm and measured pace, with quiet suspense. Documentary narrator, close studio microphone, no room echo."
- Talking-head ad: "A woman around 28 speaking German, bright and clear, fast but precise, upbeat and confident,
  conversational like a friend giving a tip. Clean close-mic studio recording."
Also give a **preview text** (the hook + one sentence of the script, ~100–300 characters) so the previews sound like the video.

**Where:** elevenlabs.io → Voices → *Voice Design* (paste prompt + preview text → 3 previews → save the best as a voice),
or the API (text-to-voice design endpoint). Both cost credits: dry run first — tell the user the prompt, the preview text
and that it uses credits; generate only on their yes. Save the chosen voice in the profile (`voices`, with `"designed":
true` and the prompt) so the brand or series keeps it. Never invent the voice ID; read it from the account (`GET /v1/voices`, free).

**Audio tags** (eleven_v3) for delivery inside the script: `[whispers]`, `[excited]`, `[sighs]`, `[laughs]`, `[pause]` —
sparingly, at most one per sentence, and only where the storyboard has the matching moment.

## 7. Without ElevenLabs — Voicebox (free, local)
Not everyone has ElevenLabs. **Voicebox** (voicebox.sh, open source, runs on the user's machine: Qwen3-TTS, Chatterbox,
LuxTTS, Kokoro, TADA; 23 languages incl. German) does voiceover, voice cloning and voice design without credits or uploads.
`doctor.py` shows `voicebox local TTS yes/no`; with neither ElevenLabs nor Voicebox, offer to install Voicebox (ask first).
- Check: `python3 scripts/voicebox.py status` (server, GPU, downloaded models) · `voicebox.py voices` (profiles; `--presets kokoro` etc.).
- **Voice:** clone from 10–30 s of clean speech **with the speaker's consent**: `voicebox.py clone "<name>" sample.wav --text "<exact words>" --language de`;
  or design one from your voice prompt (§6 works here too): `voicebox.py design "<name>" --prompt "…" --language de`.
- **Voiceover** (after `approve script`, same as ElevenLabs): `voicebox.py tts spoken.txt edit/vo/vo_v01.wav --voice "<name>" --language de
  [--instruct "calm, warm, a bit faster"] [--seed 7]`. Same seed = same take; change the seed for another take.
  The first run with an engine downloads its model (several GB) — tell the user before.
- **Word times:** Voicebox's own `/transcribe` returns text only, so use `transcribe.py <vo> words.json de --provider local`
  (faster-whisper, free; `--model medium` for harder audio), then §5 as usual (diff, tighten).
- Quality: local voices are good but less stable than ElevenLabs on long scripts — generate per paragraph if a take drifts,
  listen to every take, and regenerate a sentence rather than fixing it in the edit.

