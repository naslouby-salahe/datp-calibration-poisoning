"""Spoken-word count and duration estimates for the speaker script (no rehearsal is simulated)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import notes

tot = 0
print("slide words clicks paragraphs")
for n in range(1, 15):
    w, c, p = notes.slide_stats(n)
    tot += w
    print(f"{n:>5} {w:>5} {c:>6} {p:>10}")
print("total spoken words:", tot)
for wpm in (90, 100, 110, 120, 130):
    rows, t = notes.estimate(wpm)
    raw = tot / wpm * 60
    print(f"{wpm} wpm: speech only {int(raw//60)}:{int(raw%60):02d} | with pauses {int(t//60)}:{int(t%60):02d} (2 s per click, 0.8 s per paragraph, 1 s per slide change)")
