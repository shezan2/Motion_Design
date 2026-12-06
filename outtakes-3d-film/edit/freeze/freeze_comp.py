"""Finishing pass for "Freeze.": ../comp/comp.py (grade, bloom, flash, shake, grain, CTA, encode) driven by this film's timeline.

  python freeze_comp.py --format portrait --frames DIR --audio sound/sfx_mix.wav --out ../../final/outtakes-freeze-9x16.mp4
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "comp"))
import comp  # noqa: E402

comp.TL = json.load(open(os.path.join(HERE, "timeline.json")))

if __name__ == "__main__":
    comp.main()
