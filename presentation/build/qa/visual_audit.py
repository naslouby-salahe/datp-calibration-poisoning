"""Render both decks, check white backgrounds and pixel-identical rendering of plain vs notes deck. Usage: visual_audit.py <workdir>"""
import subprocess, sys, pathlib
import numpy as np
from PIL import Image
ROOT = pathlib.Path(__file__).resolve().parents[2]
work = pathlib.Path(sys.argv[1]); work.mkdir(parents=True, exist_ok=True)
out = {}
for tag, f in (("plain", "DATP_CP_Presentation.pptx"), ("notes", "DATP_CP_Presentation_With_Notes.pptx")):
    d = work / tag
    subprocess.run([str(pathlib.Path(__file__).parent / "render.sh"), str(ROOT / f), str(d), "80"], check=True)
    out[tag] = sorted(d.glob("slide-*.png"))
fail = []
print("slides rendered:", len(out["plain"]), len(out["notes"]))
if len(out["plain"]) != 14 or len(out["notes"]) != 14: fail.append("slide count")
for i, (a, b) in enumerate(zip(out["plain"], out["notes"]), 1):
    A, B = np.array(Image.open(a).convert("RGB")), np.array(Image.open(b).convert("RGB"))
    h, w, _ = A.shape
    edge = np.concatenate([A[:6].reshape(-1, 3), A[-6:].reshape(-1, 3), A[:, :6].reshape(-1, 3), A[:, -6:].reshape(-1, 3)])
    white = (edge == 255).all(axis=1).mean()
    same = np.array_equal(A, B)
    print(f"slide {i:2d}: edge-white={white:.4f} identical_render={same}")
    if white < 0.995: fail.append(f"slide {i}: background not white")
    if not same: fail.append(f"slide {i}: render differs")
print("RESULT", "FAIL" if fail else "PASS", *fail, sep="\n  ")
sys.exit(1 if fail else 0)
