#!/usr/bin/env python3
# pyright: basic
"""Single authoritative generator.

Builds the full deck (with speaker notes) once, saves it, then derives the notes-free file from that
same package by dropping the notes parts.  Both outputs therefore share identical slides.

    python build_deck.py            # builds both pptx files into presentation/
"""
import copy
import json
import sys
from pathlib import Path

from pptx import Presentation
from pptx.util import Inches
from pptx.oxml.ns import qn

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import lib  # noqa: E402
import anim as anim_mod  # noqa: E402
import slides  # noqa: E402
import notes as notes_mod  # noqa: E402

OUT = HERE.parent
ASSETS = OUT / "assets"
CLAIMS = json.load(open(HERE / "claims.json"))

PRES_NOTES = OUT / "DATP_CP_Presentation_With_Notes.pptx"
PRES_PLAIN = OUT / "DATP_CP_Presentation.pptx"

PALETTE_THEME = {"dk2": lib.NAVY, "lt2": lib.PALE, "accent1": lib.GLOBAL, "accent2": lib.LOCAL, "accent3": lib.CLUSTER,
                 "accent4": lib.ORANGE, "accent5": lib.SLATE, "accent6": lib.GREY, "hlink": "1F4E79", "folHlink": "6B4FA3"}


class Ctx:
    def __init__(self, prs):
        self.prs = prs
        self.layout = [l for l in prs.slide_layouts if l.name == "Title Only"][0]
        self.anims = []
        self.slides = []
        self.claims = CLAIMS

    def new(self, title, subtitle=None):
        sl = self.prs.slides.add_slide(self.layout)
        a = anim_mod.Anim(sl)
        self.anims.append(a)
        self.slides.append(sl)
        if title is not None:
            lib.set_title(sl, title, subtitle)
            lib.footer(sl, len(self.slides))
        return sl, a


def patch_theme(prs):
    """Make the theme palette/fonts match the deck so edits in PowerPoint pick up the right colours."""
    master = prs.slide_masters[0]
    for rel in master.part.rels.values():
        if rel.reltype.endswith("/theme"):
            part = rel.target_part
            root = part._element if hasattr(part, "_element") else None
            blob = part.blob.decode("utf8")
            import re
            for key, hexv in PALETTE_THEME.items():
                blob = re.sub(rf"(<a:{key}>)(.*?)(</a:{key}>)", rf'\1<a:srgbClr val="{hexv}"/>\3', blob, flags=re.S)
            blob = re.sub(r'(<a:(?:major|minor)Font>\s*<a:latin typeface=")[^"]*(")', r"\1Arial\2", blob)
            part._blob = blob.encode("utf8")


def build(with_notes_path, plain_path, only=None):
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    patch_theme(prs)
    ctx = Ctx(prs)
    slides.ASSETS = ASSETS
    builders = [getattr(slides, f"s{n:02d}") for n in range(1, 15)]
    for b in builders:
        if only and b.__name__ not in only:
            continue
        b(ctx)
    for a in ctx.anims:
        a.commit()
    plan = [{"slide": i + 1, "clicks": [lbl for lbl, _ in a.clicks]} for i, a in enumerate(ctx.anims)]
    json.dump(plan, open(HERE / "qa" / "animation_plan.json", "w"), indent=2)
    notes_mod.attach(prs, ctx)
    prs.core_properties.title = "Poisoning the Threshold-Calibration Stage in Federated IoT Anomaly Detection"
    prs.core_properties.author = "Salaheddine Naslouby"
    prs.core_properties.subject = "I2COMSAPP 2026"
    prs.core_properties.keywords = "DATP-CP; federated learning; IoT anomaly detection; threshold calibration"
    prs.core_properties.comments = ""
    prs.core_properties.last_modified_by = "Salaheddine Naslouby"
    import datetime as _dt
    _now = _dt.datetime(2026, 12, 13, 12, 0, 0)
    prs.core_properties.created = _now
    prs.core_properties.modified = _now
    prs.save(with_notes_path)
    # derive the notes-free file from the same saved package
    strip_notes(with_notes_path, plain_path)


def strip_notes(src, dst):
    prs = Presentation(str(src))
    for sl in prs.slides:
        for rid, rel in list(sl.part.rels.items()):
            if rel.reltype.endswith("/notesSlide"):
                sl.part.drop_rel(rid)
    # drop the notes master as well so no presenter template remains
    pres_part = prs.part
    for rid, rel in list(pres_part.rels.items()):
        if rel.reltype.endswith("/notesMaster"):
            pres_part.drop_rel(rid)
    el = prs.part._element
    nm = el.find(qn("p:notesMasterIdLst"))
    if nm is not None:
        el.remove(nm)
    prs.save(str(dst))


if __name__ == "__main__":
    only = set(sys.argv[1:]) or None
    build(PRES_NOTES, PRES_PLAIN, only)
    print("built", PRES_PLAIN.name, PRES_NOTES.name)
