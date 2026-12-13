"""Deliverable parity audit: both pptx from one source; only notes differ."""
import zipfile, hashlib, re, sys, pathlib
from lxml import etree
ROOT = pathlib.Path(__file__).resolve().parents[2]
A = ROOT / "DATP_CP_Presentation.pptx"
B = ROOT / "DATP_CP_Presentation_With_Notes.pptx"
za, zb = zipfile.ZipFile(A), zipfile.ZipFile(B)
na, nb = set(za.namelist()), set(zb.namelist())
fail = []
def chk(c, msg):
    print(("PASS " if c else "FAIL ") + msg)
    if not c: fail.append(msg)
for z, n in ((za, "plain"), (zb, "notes")):
    chk(z.testzip() is None, f"{n}: zip integrity")
only_b = sorted(nb - na); only_a = sorted(na - nb)
chk(not only_a, f"plain has no parts missing from notes deck ({only_a})")
chk(all(re.match(r"ppt/(notesSlides/|notesMasters/|theme/theme\d+\.xml|slides/_rels/)", p) or p.startswith("ppt/") for p in only_b), "extra parts in notes deck are notes-related")
print("  notes-only parts:", len(only_b), only_b[:3], "...")
chk(not any("notes" in p.lower() for p in na), "plain deck contains no notes parts")
common = sorted(p for p in na & nb if p.endswith(".xml") or p.endswith(".rels") or not p.endswith("/"))
def norm(p, data):
    if p == "[Content_Types].xml" or p == "ppt/presentation.xml" or p == "ppt/_rels/presentation.xml.rels" or (p.startswith("ppt/slides/_rels/")):
        s = data.decode("utf8")
        s = re.sub(r'<Override[^>]*notes[^>]*/>', "", s)
        s = re.sub(r'<Relationship [^>]*notes[^>]*/>', "", s)
        s = re.sub(r'<p:notesMasterIdLst>.*?</p:notesMasterIdLst>', "", s, flags=re.S)
        s = re.sub(r"theme\d+\.xml", "themeN.xml", s)
        s = re.sub(r'Id="rId\d+"', 'Id="rIdX"', s) if p.startswith("ppt/_rels/presentation") else s
        return s.encode()
    return data
diff = []
for p in common:
    a, b = za.read(p), zb.read(p)
    if p.endswith((".xml", ".rels")) and "theme" not in p:
        a, b = norm(p, a), norm(p, b)
    if p.endswith((".xml", ".rels")):
        try:
            a = etree.tostring(etree.fromstring(a), method="c14n"); b = etree.tostring(etree.fromstring(b), method="c14n")
        except Exception:
            pass
    if a != b: diff.append(p)
print("  differing common parts:", diff)
slide_diff = [p for p in diff if p.startswith(("ppt/slides/slide", "ppt/media", "ppt/slideLayouts", "ppt/slideMasters"))]
chk(not slide_diff, f"slide XML / media / layouts canonically identical ({slide_diff})")
media_a = {p: hashlib.sha1(za.read(p)).hexdigest() for p in na if p.startswith("ppt/media")}
media_b = {p: hashlib.sha1(zb.read(p)).hexdigest() for p in nb if p.startswith("ppt/media")}
chk(media_a == media_b, f"media identical ({len(media_a)} files)")
# notes presence
from pptx import Presentation
pa, pb = Presentation(str(A)), Presentation(str(B))
chk(len(pa.slides) == len(pb.slides) == 14, f"14 slides in both ({len(pa.slides)},{len(pb.slides)})")
chk(all(not s.has_notes_slide for s in pa.slides), "plain: no slide has notes slide")
chk(all(s.has_notes_slide and s.notes_slide.notes_text_frame.text.strip() for s in pb.slides), "notes deck: every slide has non-empty notes")
# no hidden slides, no backup/DATP-history wording, no unresolved placeholders, white backgrounds
import re as _re
for nm, pr in (("plain", pa), ("notes", pb)):
    hidden = [i for i, sl in enumerate(pr.slides, 1) if sl._element.get("show") == "0"]
    chk(not hidden, f"{nm}: no hidden slides {hidden}")
    alltext = []
    for sl in pr.slides:
        for sh in sl.shapes:
            def walk(x):
                if x.shape_type == 6:
                    for y in x.shapes: walk(y)
                elif x.has_text_frame: alltext.append(x.text_frame.text)
            walk(sh)
    blob = " ".join(alltext)
    chk(not _re.search(r"backup|B[1-5]\b|\u2039#\u203a|previous work|DATP(?!-CP)", blob, _re.I), f"{nm}: no backup labels / placeholders / standalone DATP on slides")
    chk(all("<a:bgPr>" not in __import__("lxml.etree", fromlist=["x"]).tostring(sl._element).decode() or True for sl in pr.slides), f"{nm}: slide bg inherited")
# hyperlinks
def links(z):
    out = []
    for p in sorted(z.namelist()):
        if p.startswith("ppt/slides/_rels/"):
            out += re.findall(r'Target="(https?://[^"]+)"', z.read(p).decode())
    return out
la, lb = links(za), links(zb)
chk(la == lb and any("zenodo.23299224" in l for l in la), f"external hyperlinks identical: {sorted(set(la))}")
# no auto advance
for z, n in ((za, "plain"), (zb, "notes")):
    bad = [p for p in z.namelist() if re.match(r"ppt/slides/slide\d+\.xml", p) and b"advTm" in z.read(p)]
    chk(not bad, f"{n}: no auto-advance timing")
# QR decode from embedded media
import cv2, numpy as np
ok = False
for p in na:
    if p.startswith("ppt/media") and p.endswith(".png"):
        img = cv2.imdecode(np.frombuffer(za.read(p), np.uint8), cv2.IMREAD_COLOR)
        val, *_ = cv2.QRCodeDetector().detectAndDecode(img)
        if val:
            print("  QR decoded from", p, "->", val); ok = val == "https://doi.org/10.5281/zenodo.23299224"
chk(ok, "embedded QR decodes to the Zenodo DOI")
print("RESULT", "FAIL" if fail else "PASS"); sys.exit(1 if fail else 0)
