"""Spoken-word count and duration estimates for the speaker script (no rehearsal is simulated)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import notes

tot = 0
print("slide words clicks paragraphs target_s")
for n in range(1, 15):
    w, c, p = notes.slide_stats(n)
    tot += w
    print(f"{n:>5} {w:>5} {c:>6} {p:>10} {notes.TARGETS[n]:>8}")
print("total spoken words:", tot, "| sum of targets:", sum(notes.TARGETS.values()), "s")
for wpm in (130, 150, 170, 190):
    rows, t = notes.estimate(wpm)
    print(f"{wpm} wpm: {int(t//60)}:{int(t%60):02d} total (incl. 2 s per click, 0.8 s per paragraph, 1 s per slide change)")
