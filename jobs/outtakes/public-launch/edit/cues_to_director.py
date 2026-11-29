"""Turn the mix's cue table (edit/cues.json, written by edit/sfx/mix.py) into the director's cue schema for sfx_sync.py.
Beds (anchor "start": room tone, crowd) are not picture events and are left out.
    python3 edit/cues_to_director.py            -> edit/cues_director.json
    python3 edit/cues_to_director.py --vo       -> edit/cues_director_vo.json (from edit/cues_vo.json)
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
VO = "--vo" in sys.argv
KIND = {"whoosh_airy": "whoosh", "whoosh_big": "whoosh", "tap": "click", "key": "click", "shutter": "click",
        "chime": "ui", "boom": "impact", "msg_send": "ui", "msg_pop": "ui", "msg_dull": "ui"}
src = json.loads((HERE / ("cues_vo.json" if VO else "cues.json")).read_text())
out = {"fps": src["fps"], "latency_frames": 0, "cues": []}
for i, c in enumerate(src["cues"]):
    if c["anchor"] == "start":
        continue
    out["cues"].append({"id": f"c{i + 1:02d}", "t_s": c["t"], "kind": KIND[c["sound"]], "anchor": c["anchor"],
                        "file": f"edit/sfx/epidemic_v8/{c['sound']}.wav", "gain_db": c["gain_db"], "end_s": c.get("end_s"),
                        "why": c["what"]})
dst = HERE / ("cues_director_vo.json" if VO else "cues_director.json")
dst.write_text(json.dumps(out, indent=1))
print(f"{len(out['cues'])} picture cues -> {dst.name}")
