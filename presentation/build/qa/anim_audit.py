"""Animation audit + click-state simulator.
Parses real p:timing XML of the plain deck, checks structure, and (with --render) writes one
single-slide pptx per click state (hidden shapes removed, motion shapes moved) for rendering."""
import sys, re, copy, zipfile, json, pathlib
from lxml import etree
from pptx import Presentation
from pptx.util import Emu
NS = {"p": "http://schemas.openxmlformats.org/presentationml/2006/main",
      "a": "http://schemas.openxmlformats.org/drawingml/2006/main"}
ROOT = pathlib.Path(__file__).resolve().parents[2]
DECK = ROOT / "I2COMSAPP2026_Paper48_Naslouby.pptx"

def X(el, q):
    return etree.XPath(q, namespaces=NS)(el)

def parse_slide(sld):
    """returns list of clicks; each click = list of effects dict(spid, cls, preset, node, kind, path)"""
    clicks = []
    tm = sld.find("p:timing", NS)
    if tm is None:
        return clicks, tm
    main = X(tm, './/p:cTn[@nodeType="mainSeq"]')[0]
    for outer in X(main, "./p:childTnLst/p:par"):
        effs = []
        for c in X(outer, './/p:cTn[@presetClass]'):
            spid = X(c, './/p:spTgt/@spid')
            path = X(c, './/p:animMotion/@path')
            effs.append(dict(spid=int(spid[0]), cls=c.get("presetClass"), preset=c.get("presetID"),
                             node=c.get("nodeType"), path=path[0] if path else None,
                             dur=[int(d) for d in X(c, './/p:cTn/@dur') if d != "indefinite"]))
        clicks.append(effs)
    return clicks, tm

def audit(pres):
    rep = []; ok = True
    for i, slide in enumerate(pres.slides, 1):
        sld = slide._element
        ids = {int(x) for x in X(sld, './/p:cNvPr/@id')}
        clicks, tm = parse_slide(sld)
        trans = sld.find("p:transition", NS)
        problems = []
        if trans is not None and (trans.get("advTm") or trans.get("advClick") == "0"):
            problems.append("auto-advance")
        if trans is not None: problems.append("slide transition present (not wanted)")
        if tm is not None and X(sld, './/p:cond[@delay!="indefinite" and @delay!="0" and not(ancestor::p:cTn)]'):
            pass
        if tm is not None:
            pass
            for sp in X(sld, './/p:spTgt/@spid'):
                if int(sp) not in ids: problems.append(f"missing target {sp}")
            tn = [int(x) for x in X(sld, './/p:cTn/@id')]
            if len(tn) != len(set(tn)): problems.append("duplicate cTn ids")
            for sp in X(sld, './/p:bldP/@spid'):
                if int(sp) not in ids: problems.append(f"bldP missing {sp}")
            durs = [d for c in clicks for e in c if e["cls"] != "path" for d in e["dur"]]
            if durs and (max(durs) > 600): problems.append(f"long duration {max(durs)}ms")
        kinds = sorted({(e["cls"], e["preset"]) for c in clicks for e in c})
        rep.append(dict(slide=i, clicks=len(clicks), effects=sum(len(c) for c in clicks), kinds=kinds, problems=problems))
        ok &= not problems
    return rep, ok

def simulate(pptx_path, outdir):
    outdir = pathlib.Path(outdir); outdir.mkdir(parents=True, exist_ok=True)
    jobs = []
    n = len(Presentation(str(pptx_path)).slides)
    for s in range(1, n + 1):
        pr = Presentation(str(pptx_path))
        clicks, _ = parse_slide(pr.slides[s - 1]._element)
        if not clicks: continue
        for k in range(len(clicks) + 1):
            pr = Presentation(str(pptx_path))
            SW, SH = pr.slide_width, pr.slide_height
            # drop other slides
            lst = pr.slides._sldIdLst
            for j, sid in reversed(list(enumerate(list(lst)))):
                if j != s - 1:
                    pr.part.drop_rel(sid.rId); lst.remove(sid)
            slide = pr.slides[0]; sld = slide._element
            clicks, tm = parse_slide(sld)
            tree = slide.shapes._spTree
            byid = {int(X(e, './*[1]/p:cNvPr/@id')[0]): e for e in tree.iterchildren()
                    if e.tag.endswith(("}sp", "}grpSp", "}pic", "}cxnSp", "}graphicFrame"))}
            for ci, effs in enumerate(clicks, 1):
                for e in effs:
                    el = byid.get(e["spid"])
                    if el is None: continue
                    if e["cls"] == "entr" and ci > k:
                        tree.remove(el)
                    elif e["cls"] == "exit" and ci <= k:
                        tree.remove(el)
                    elif e["cls"] == "path" and ci <= k and e["path"]:
                        m = re.match(r"M 0 0 L ([-\d.]+) ([-\d.]+) E", e["path"])
                        dx, dy = float(m.group(1)) * SW, float(m.group(2)) * SH
                        xf = X(el, './/a:xfrm | .//p:xfrm')[0]
                        off = xf.find("a:off", NS)
                        off.set("x", str(int(int(off.get("x")) + dx))); off.set("y", str(int(int(off.get("y")) + dy)))
            if tm is not None: sld.remove(tm)
            out = outdir / f"s{s:02d}_k{k}.pptx"
            pr.save(str(out)); jobs.append(out)
    return jobs

if __name__ == "__main__":
    pres = Presentation(str(DECK))
    rep, ok = audit(pres)
    tot = 0
    for r in rep:
        tot += r["clicks"]
        print(f"slide {r['slide']:2d}: clicks={r['clicks']} effects={r['effects']} kinds={r['kinds']} {r['problems'] or ''}")
    print("TOTAL clicks", tot, "| audit", "PASS" if ok else "FAIL")
    if "--render" in sys.argv:
        jobs = simulate(DECK, sys.argv[sys.argv.index("--render") + 1])
        print(len(jobs), "state files")
    sys.exit(0 if ok else 1)
