# pyright: basic
"""Native PowerPoint animation (p:timing) and transition writer.

Usage:
    A = Anim(slide)
    A.click("label", A.fx(shape, "fade"), A.fx(shape2, "wipe", mode="after"), ...)
    A.commit()

effects: appear | fade | wipe (dir=left|up) | pulse | motion (path=(dx,dy) inches) | exit
mode:   "with" (default, starts together with the click effect) | "after" (starts when previous finished)
Every click group is advanced by the presenter; no automatic slide advance is written.
"""
from lxml import etree
from pptx.oxml.ns import qn

NS_P = "http://schemas.openxmlformats.org/presentationml/2006/main"
SW_IN, SH_IN = 13.333, 7.5

PRESET = {  # id, class, subtype
    "appear": (1, "entr", 0),
    "fade": (10, "entr", 0),
    "wipe_left": (22, "entr", 8),
    "wipe_up": (22, "entr", 1),   # PowerPoint "From Top" == filter wipe(up)
    "wipe_down": (22, "entr", 4),
    "wipe_right": (22, "entr", 2),
    "pulse": (6, "emph", 0),
    "motion": (0, "path", 0),
    "exit": (10, "exit", 0),
}


def _ms(sec):
    return int(round(sec * 1000))


class Anim:
    def __init__(self, slide):
        self.slide = slide
        self.clicks = []
        self._ensure_entrance()
        self._id = 2
        self._grp_ctr = {}
        self._bld_keys = []

    def nid(self):
        self._id += 1
        return self._id

    @staticmethod
    def fx(target, kind="fade", dur=0.35, delay=0.0, mode="with", path=None, scale=1.12, direction="left"):
        return dict(target=target, kind=kind, dur=dur, delay=delay, mode=mode, path=path, scale=scale, direction=direction)

    def click(self, label, *items):
        flat = []
        for it in items:
            flat.extend(it if isinstance(it, list) else [it])
        self.clicks.append((label, flat))

    # ------------------------------------------------------------ xml pieces
    def _spid(self, target):
        return str(target.shape_id)

    @staticmethod
    def _is_sp(target):
        return target._element.tag == qn("p:sp")

    def _tgt(self, target):
        return f'<p:tgtEl><p:spTgt spid="{self._spid(target)}"/></p:tgtEl>'

    def _set_vis(self, target, val):
        return (f'<p:set><p:cBhvr><p:cTn id="{self.nid()}" dur="1" fill="hold"><p:stCondLst><p:cond delay="0"/></p:stCondLst></p:cTn>'
                f'{self._tgt(target)}<p:attrNameLst><p:attrName>style.visibility</p:attrName></p:attrNameLst></p:cBhvr>'
                f'<p:to><p:strVal val="{val}"/></p:to></p:set>')

    def _effect_xml(self, it, node_type, start_delay):
        kind = it["kind"]
        key = kind
        if kind == "wipe":
            key = "wipe_" + it["direction"]
        pid, pcls, psub = PRESET[key]
        tgt = it["target"]
        dur = _ms(it["dur"])
        grp = ""
        if self._is_sp(tgt):
            g = self._grp_ctr.get(tgt.shape_id, 0)     # one build group per effect on the same shape
            self._grp_ctr[tgt.shape_id] = g + 1
            self._bld_keys.append((tgt, g))
            grp = f' grpId="{g}"'
        b = []
        if kind == "appear":
            b.append(self._set_vis(tgt, "visible"))
        elif kind == "fade":
            b.append(self._set_vis(tgt, "visible"))
            b.append(f'<p:animEffect transition="in" filter="fade"><p:cBhvr><p:cTn id="{self.nid()}" dur="{dur}"/>{self._tgt(tgt)}</p:cBhvr></p:animEffect>')
        elif kind == "wipe":
            filt = {"left": "wipe(left)", "up": "wipe(up)", "down": "wipe(down)", "right": "wipe(right)"}[it["direction"]]
            b.append(self._set_vis(tgt, "visible"))
            b.append(f'<p:animEffect transition="in" filter="{filt}"><p:cBhvr><p:cTn id="{self.nid()}" dur="{dur}"/>{self._tgt(tgt)}</p:cBhvr></p:animEffect>')
        elif kind == "pulse":
            s = int(it["scale"] * 100000)
            b.append(f'<p:animScale><p:cBhvr><p:cTn id="{self.nid()}" dur="{dur}" autoRev="1" fill="hold"/>{self._tgt(tgt)}</p:cBhvr><p:by x="{s}" y="{s}"/></p:animScale>')
        elif kind == "motion":
            dx, dy = it["path"]
            fx_, fy_ = dx / SW_IN, dy / SH_IN
            path = f"M 0 0 L {fx_:.5f} {fy_:.5f} E"
            b.append(f'<p:animMotion origin="layout" path="{path}" pathEditMode="relative" ptsTypes="AA"><p:cBhvr><p:cTn id="{self.nid()}" dur="{dur}" fill="hold"/>'
                     f'{self._tgt(tgt)}<p:attrNameLst><p:attrName>ppt_x</p:attrName><p:attrName>ppt_y</p:attrName></p:attrNameLst></p:cBhvr>'
                     f'<p:rCtr x="{int(round(fx_ / 2 * 100000))}" y="{int(round(fy_ / 2 * 100000))}"/></p:animMotion>')
        elif kind == "exit":
            b.append(f'<p:animEffect transition="out" filter="fade"><p:cBhvr><p:cTn id="{self.nid()}" dur="{dur}"/>{self._tgt(tgt)}</p:cBhvr></p:animEffect>')
            b.append(f'<p:set><p:cBhvr><p:cTn id="{self.nid()}" dur="1" fill="hold"><p:stCondLst><p:cond delay="{max(dur - 1, 0)}"/></p:stCondLst></p:cTn>'
                     f'{self._tgt(tgt)}<p:attrNameLst><p:attrName>style.visibility</p:attrName></p:attrNameLst></p:cBhvr><p:to><p:strVal val="hidden"/></p:to></p:set>')
        cid = self.nid()
        return (f'<p:par><p:cTn id="{cid}" presetID="{pid}" presetClass="{pcls}" presetSubtype="{psub}" fill="hold"{grp} nodeType="{node_type}">'
                f'<p:stCondLst><p:cond delay="{start_delay}"/></p:stCondLst><p:childTnLst>{"".join(b)}</p:childTnLst></p:cTn></p:par>')

    def _click_xml(self, items):
        # group into time-slots: 'after' starts a new slot at end of previous slot
        slots = []  # list of (offset_ms, [(item, node_type, delay_ms)])
        offset = 0
        cur = []
        cur_end = 0
        for i, it in enumerate(items):
            d = _ms(it["delay"])
            end = d + _ms(it["dur"])
            if i == 0:
                cur = [(it, "clickEffect", d)]
                cur_end = end
            elif it["mode"] == "after":
                slots.append((offset, cur))
                offset += cur_end
                cur = [(it, "afterEffect", d)]
                cur_end = end
            else:
                cur.append((it, "withEffect", d))
                cur_end = max(cur_end, end)
        slots.append((offset, cur))
        inner = []
        for off, effs in slots:
            pars = "".join(self._effect_xml(it, nt, d) for it, nt, d in effs)
            inner.append(f'<p:par><p:cTn id="{self.nid()}" fill="hold"><p:stCondLst><p:cond delay="{off}"/></p:stCondLst><p:childTnLst>{pars}</p:childTnLst></p:cTn></p:par>')
        return (f'<p:par><p:cTn id="{self.nid()}" fill="hold"><p:stCondLst><p:cond delay="indefinite"/></p:stCondLst>'
                f'<p:childTnLst>{"".join(inner)}</p:childTnLst></p:cTn></p:par>')

    def _ensure_entrance(self):
        """A shape whose first effect is emphasis/motion would be visible from slide start: give it an entrance."""
        seen = set()
        for _, items in self.clicks:
            for k, it in enumerate(list(items)):
                tid = id(it["target"]._element)
                if tid in seen:
                    continue
                seen.add(tid)
                if it["kind"] in ("pulse", "motion", "exit"):
                    if it["kind"] == "exit":
                        continue  # visible on slide entry by design
                    if it["kind"] == "pulse" and not self._anim_first_is_entrance(it):
                        continue  # emphasis on an always-visible shape
                    raise ValueError("shape %s starts with %s but has no entrance" % (it["target"].name, it["kind"]))

    @staticmethod
    def _anim_first_is_entrance(it):
        return False

    def commit(self):
        sld = self.slide._element
        for old in sld.findall(qn("p:timing")) + sld.findall(qn("p:transition")):
            sld.remove(old)
        # no slide-to-slide transition (user preference): slides cut instantly
        if not self.clicks:
            return
        self._ensure_entrance()
        self._id = 2
        body = "".join(self._click_xml(items) for _, items in self.clicks)
        bld = []
        for t, g in self._bld_keys:
            sp_pr = t._element.spPr
            has_fill = sp_pr.find(qn("a:solidFill")) is not None
            is_txbox = t._element.nvSpPr.cNvSpPr.get("txBox")
            anim_bg = ' animBg="1"' if (has_fill or (sp_pr.find(qn("a:ln")) is not None and not is_txbox)) and not is_txbox else ""
            bld.append(f'<p:bldP spid="{t.shape_id}" grpId="{g}"{anim_bg}/>')
        xml = (f'<p:timing xmlns:p="{NS_P}"><p:tnLst><p:par><p:cTn id="1" dur="indefinite" restart="never" nodeType="tmRoot"><p:childTnLst>'
               f'<p:seq concurrent="1" nextAc="seek"><p:cTn id="2" dur="indefinite" nodeType="mainSeq"><p:childTnLst>{body}</p:childTnLst></p:cTn>'
               f'<p:prevCondLst><p:cond evt="onPrev" delay="0"><p:tgtEl><p:sldTgt/></p:tgtEl></p:cond></p:prevCondLst>'
               f'<p:nextCondLst><p:cond evt="onNext" delay="0"><p:tgtEl><p:sldTgt/></p:tgtEl></p:cond></p:nextCondLst></p:seq>'
               f'</p:childTnLst></p:cTn></p:par></p:tnLst>' + (f'<p:bldLst>{"".join(bld)}</p:bldLst>' if bld else "") + '</p:timing>')
        tree = etree.fromstring(xml)
        for n, ctn in enumerate(tree.iter("{%s}cTn" % NS_P), 1):   # parent-first ids, as PowerPoint writes them
            ctn.set("id", str(n))
        sld.append(tree)
        # ids must be unique per timing tree: nid() continued after reset => verify
