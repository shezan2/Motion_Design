"""Plates for the LinkedIn explainer: re-used from the two guide reels' plate folders (both made from the user's own
recordings of outtakes.sg, with the account's email, phone and bank digits already blurred there). Run their plate
scripts first if those folders are missing:
    python3 ../how-to-book/edit/plates.py ; python3 ../telegram-bot/edit/plates.py ; python3 edit/plates.py
"""
import shutil
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "html" / "plates"
HTB = HERE.parent.parent / "how-to-book" / "html" / "plates"
TGB = HERE.parent.parent / "telegram-bot" / "html" / "plates"
if OUT.exists():
    shutil.rmtree(OUT)
(OUT / "tg").mkdir(parents=True)
for src, dst in [(HTB / "grid_long.jpg", "grid_long.jpg"), (HTB / "profile_long.jpg", "profile_long.jpg"),
                 (HTB / "checkout_long.jpg", "checkout_long.jpg"), (HTB / "sheet" / "0045.jpg", "sheet_45.jpg"),
                 (HTB / "sheet" / "0100.jpg", "sheet_100.jpg"), (TGB / "dash" / "0001.jpg", "dash.jpg")]:
    shutil.copy(src, OUT / dst)
for n in range(140, 201):                                   # the bot's reply sliding in (151-163) and settled
    shutil.copy(TGB / "tg" / f"{n:04d}.jpg", OUT / "tg" / f"{n:04d}.jpg")
print("plates:", sorted(p.name for p in OUT.iterdir()))
