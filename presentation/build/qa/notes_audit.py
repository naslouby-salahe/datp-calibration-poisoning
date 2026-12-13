"""Notes audit: structure, click-marker/animation parity, forbidden phrases, words, long sentences, timing."""
import re, sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1])); sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from pptx import Presentation
from anim_audit import parse_slide
ROOT = pathlib.Path(__file__).resolve().parents[2]
pr = Presentation(str(ROOT / "DATP_CP_Presentation_With_Notes.pptx"))
BAD = [r"\bDATP\b(?!-CP)", r"previous (work|study|research)", r"in our previous", r"first, the basics", r"no raw traffic", r"by design", r"devices move",
       r"beats it", r"is hurt", r"so what is new", r"rebuilt", r"strange traffic", r"protect calibration too", r"here is the full path", r"^now[ ,]"]
fail = []; tot = 0; tot_clicks = 0
for i, sl in enumerate(pr.slides, 1):
    txt = sl.notes_slide.notes_text_frame.text
    clicks, _ = parse_slide(sl._element)
    nums = [int(x) for x in re.findall(r"^\[CLICK (\d+)", txt, re.M)]
    if nums != list(range(1, len(clicks) + 1)):
        fail.append(f"slide {i}: notes clicks {nums} vs animation {len(clicks)}")
    if not re.match(r"Target: \d+ seconds", txt): fail.append(f"slide {i}: Target line missing")
    for b in BAD:
        if re.search(b, txt, re.I | re.M): fail.append(f"slide {i}: forbidden phrase /{b}/")
    spoken = [l for l in txt.splitlines() if l.strip() and not l.startswith(("[CLICK", "Target:"))]
    sp = " ".join(spoken)
    w = len(sp.split()); tot += w; tot_clicks += len(nums)
    longest = max((len(x.split()) for x in re.split(r"(?<=[.?!])\s+", sp)), default=0)
    if longest > 30: fail.append(f"slide {i}: long sentence {longest} words")
    print(f"slide {i:2d}: words={w:3d} clicks={len(nums)} longest_sentence={longest}")
print("spoken words:", tot, "| clicks:", tot_clicks)
if not 800 <= tot <= 950: fail.append(f"word count {tot} outside 800-950")
print("RESULT", "FAIL" if fail else "PASS", *fail, sep="\n  ")
sys.exit(1 if fail else 0)
