"""Download ElevenLabs generations listed in a creative_get_flow_run_status JSON dump.

    python3 scripts/fetch_el.py status.json sfx-src/
Names each file from a keyword map on its prompt (falls back to the generation id).
"""
import json, re, subprocess, sys
from pathlib import Path

NAMES = [
    ("Smartphone camera shutter", "phone_shutter"),
    ("burst mode", "dslr_burst"),
    ("lens snapping into focus", "focus_whoomp"),
    ("UI swipe tick", "swipe_tick"),
    ("strike-through", "strike"),
    ("counter tick", "digit_tick"),
    ("impact hit with a bright click", "price_hit"),
    ("keyboard key tap", "key_tap"),
    ("bubbly UI pop", "card_pop"),
    ("button tap click", "ui_tap"),
    ("notification ping", "notif"),
    ("Payment success", "pay_chime"),
    ("message received pop", "chat_pop"),
    ("sub boom", "sub_hit"),
    ("tension riser", "riser"),
    ("air whoosh pass", "whoosh"),
    ("kick drum", "kick"),
    ("finger snap clap", "clap"),
    ("hi-hat", "hat"),
    ("crowd cheering", "crowd"),
    ("Single crisp professional DSLR", "dslr"),
]

data = json.loads(Path(sys.argv[1]).read_text())
out = Path(sys.argv[2]); out.mkdir(parents=True, exist_ok=True)
links = {g["generation_id"]: g["fallback_download_url"] for g in data["generation_links"]}
seen = {}
for g in data["generations"]:
    name = next((n for k, n in NAMES if k.lower() in g["prompt"].lower()), None) or g["id"]
    if g.get("modality") == "audio" and "[" in g["prompt"]:
        name = "vo"
    seen[name] = seen.get(name, 0) + 1
    if seen[name] > 1:
        name = f"{name}_{seen[name]}"
    dst = out / f"{name}.mp3"
    subprocess.run(["curl", "-sS", "-m", "60", "-o", str(dst), links[g["id"]]], check=True)
    print(f"{name:16s} {g.get('duration_secs')}")
