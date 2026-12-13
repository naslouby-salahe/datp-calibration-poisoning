# pyright: basic
"""Drawing helpers: palette, text, shapes, device icons. All geometry in inches."""
import math
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE, MSO_CONNECTOR
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR, MSO_AUTO_SIZE
from pptx.oxml.ns import qn
from lxml import etree

FONT = "Arial"
NAVY = "102A43"      # structure, text
GLOBAL = "1F4E79"    # Global policy
LOCAL = "0E8C8A"     # Local policy / benign activity
CLUSTER = "6B4FA3"   # Cluster policy
ORANGE = "C2603F"    # compromised client / contamination / harm
SLATE = "64748B"     # secondary text, neutral diagram strokes
GREY = "64748B"      # tertiary text (same as SLATE: keeps contrast on white)
RULE = "D3DBE4"      # separators
PALE = "E9EEF3"      # very light neutral
PALE_O = "FBEEE8"
PALE_T = "E6F4F3"
PALE_P = "F0EBF7"
PALE_B = "E3ECF5"
WHITE = "FFFFFF"
POLCOL = {"Global": GLOBAL, "Local": LOCAL, "Cluster": CLUSTER}
POLPALE = {"Global": PALE_B, "Local": PALE_T, "Cluster": PALE_P}

SW, SH = 13.333, 7.5
ML = 0.6  # side margin


def rgb(h):
    return RGBColor.from_string(h)


def _fill(shape, color):
    if color is None:
        shape.fill.background()
    else:
        shape.fill.solid()
        shape.fill.fore_color.rgb = rgb(color)


def _line(shape, color, w=1.0, dash=None):
    if color is None:
        shape.line.fill.background()
        return
    shape.line.color.rgb = rgb(color)
    shape.line.width = Pt(w)
    if dash:
        ln = shape.line._get_or_add_ln()
        for old in ln.findall(qn("a:prstDash")):
            ln.remove(old)
        d = etree.SubElement(ln, qn("a:prstDash"))
        d.set("val", dash)
        # schema order: fill, prstDash, ... ; move after solidFill
        fill = ln.find(qn("a:solidFill"))
        if fill is not None:
            ln.remove(d)
            fill.addnext(d)


def _noshadow(shape):
    """Drop the theme style reference (it injects shadows) and write an explicit empty effect list."""
    el = shape._element
    st = el.find(qn("p:style"))
    if st is not None:
        el.remove(st)
    sp = el.spPr
    if sp.find(qn("a:effectLst")) is None:
        etree.SubElement(sp, qn("a:effectLst"))


def shp(c, kind, x, y, w, h, fill=None, line=None, lw=1.0, dash=None, radius=None, name=None, rot=0, alpha=None):
    s = c.add_shape(kind, Inches(x), Inches(y), Inches(w), Inches(h))
    _fill(s, fill)
    _line(s, line, lw, dash)
    _noshadow(s)
    if radius is not None and len(s.adjustments):
        s.adjustments[0] = radius
    if rot:
        s.rotation = rot
    if name:
        s.name = name
    if alpha is not None and fill is not None:
        sf = s.fill._xPr.find(qn("a:solidFill"))
        clr = sf[0]
        a = etree.SubElement(clr, qn("a:alpha"))
        a.set("val", str(int(alpha * 100000)))
    # no text in plain shapes: keep empty txBody tidy
    return s


def rect(c, x, y, w, h, fill=None, line=None, lw=1.0, dash=None, name=None, alpha=None):
    return shp(c, MSO_SHAPE.RECTANGLE, x, y, w, h, fill, line, lw, dash, None, name, 0, alpha)


def rrect(c, x, y, w, h, fill=None, line=None, lw=1.0, dash=None, r=0.12, name=None, alpha=None):
    return shp(c, MSO_SHAPE.ROUNDED_RECTANGLE, x, y, w, h, fill, line, lw, dash, r, name, 0, alpha)


def oval(c, x, y, w, h, fill=None, line=None, lw=1.0, dash=None, name=None, alpha=None):
    return shp(c, MSO_SHAPE.OVAL, x, y, w, h, fill, line, lw, dash, None, name, 0, alpha)


def text(c, x, y, w, h, paras, size=20, bold=False, color=NAVY, align="l", anchor="t", name=None,
         italic=False, spacing=None, line_spacing=None, fill=None, line=None, inset=0.0, wrap=True):
    """paras: str | list of paragraph; paragraph: str | list of runs; run: str | (str, dict).
    run dict keys: size,bold,color,italic,sup,link"""
    tb = c.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    if name:
        tb.name = name
    if fill:
        _fill(tb, fill)
    if line:
        _line(tb, line, 1.0)
    tf = tb.text_frame
    tf.word_wrap = wrap
    tf.auto_size = MSO_AUTO_SIZE.NONE
    tf.margin_left = tf.margin_right = Inches(inset)
    tf.margin_top = tf.margin_bottom = Inches(inset * 0.6)
    tf.vertical_anchor = {"t": MSO_ANCHOR.TOP, "m": MSO_ANCHOR.MIDDLE, "b": MSO_ANCHOR.BOTTOM}[anchor]
    if isinstance(paras, str):
        paras = [paras]
    first = True
    for p in paras:
        para = tf.paragraphs[0] if first else tf.add_paragraph()
        first = False
        para.alignment = {"l": PP_ALIGN.LEFT, "c": PP_ALIGN.CENTER, "r": PP_ALIGN.RIGHT}[align]
        if line_spacing:
            para.line_spacing = line_spacing
        if spacing is not None:
            para.space_after = Pt(spacing)
        runs = [p] if isinstance(p, (str, tuple)) else p
        for r in runs:
            t, o = (r, {}) if isinstance(r, str) else r
            run = para.add_run()
            run.text = t
            f = run.font
            f.name = FONT
            f.size = Pt(o.get("size", size))
            f.bold = o.get("bold", bold)
            f.italic = o.get("italic", italic)
            f.color.rgb = rgb(o.get("color", color))
            if o.get("sup"):
                run._r.get_or_add_rPr().set("baseline", "30000")
            if o.get("link"):
                run.hyperlink.address = o["link"]
    return tb


def label_in(shape, paras, size=18, bold=True, color=WHITE, align="c", anchor="m"):
    """Put text inside an autoshape."""
    tf = shape.text_frame
    tf.word_wrap = True
    tf.auto_size = MSO_AUTO_SIZE.NONE
    tf.margin_left = tf.margin_right = Inches(0.06)
    tf.margin_top = tf.margin_bottom = Inches(0.03)
    tf.vertical_anchor = {"t": MSO_ANCHOR.TOP, "m": MSO_ANCHOR.MIDDLE, "b": MSO_ANCHOR.BOTTOM}[anchor]
    if isinstance(paras, str):
        paras = [paras]
    for i, p in enumerate(paras):
        para = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        para.alignment = {"l": PP_ALIGN.LEFT, "c": PP_ALIGN.CENTER, "r": PP_ALIGN.RIGHT}[align]
        runs = [p] if isinstance(p, (str, tuple)) else p
        for r in runs:
            t, o = (r, {}) if isinstance(r, str) else r
            run = para.add_run()
            run.text = t
            run.font.name = FONT
            run.font.size = Pt(o.get("size", size))
            run.font.bold = o.get("bold", bold)
            run.font.color.rgb = rgb(o.get("color", color))
    return shape


def line(c, x1, y1, x2, y2, color=NAVY, w=2.0, dash=None, head=False, tail=False, name=None, head_size="med"):
    cx = c.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(x1), Inches(y1), Inches(x2), Inches(y2))
    cx.line.color.rgb = rgb(color)
    cx.line.width = Pt(w)
    ln = cx.line._get_or_add_ln()
    if dash:
        d = etree.SubElement(ln, qn("a:prstDash"))
        d.set("val", dash)
    if tail:  # arrow at start
        e = etree.SubElement(ln, qn("a:headEnd"))
        e.set("type", "triangle"); e.set("w", head_size); e.set("len", head_size)
    if head:  # arrow at end
        e = etree.SubElement(ln, qn("a:tailEnd"))
        e.set("type", "triangle"); e.set("w", head_size); e.set("len", head_size)
    st = cx._element.find(qn("p:style"))
    if st is not None:
        cx._element.remove(st)
    if name:
        cx.name = name
    return cx


def poly(c, pts, fill=None, line_c=None, lw=1.0, closed=True, name=None, alpha=None):
    """pts in inches."""
    fb = c.build_freeform(Inches(pts[0][0]), Inches(pts[0][1]), scale=1.0)
    fb.add_line_segments([(Inches(px), Inches(py)) for px, py in pts[1:]], close=closed)
    s = fb.convert_to_shape()
    _fill(s, fill)
    _line(s, line_c, lw)
    _noshadow(s)
    if name:
        s.name = name
    if alpha is not None and fill is not None:
        clr = s.fill._xPr.find(qn("a:solidFill"))[0]
        a = etree.SubElement(clr, qn("a:alpha"))
        a.set("val", str(int(alpha * 100000)))
    return s


def group(slide_shapes, name=None):
    g = slide_shapes.add_group_shape()
    if name:
        g.name = name
    return g


# ------------------------------------------------------------------ devices
# Fixed client order used by every nine-device diagram (slides 5, 10, 11): the N-BaIoT order.
# Row-major 3x3, so group boundaries mix device categories on purpose.
DEVICES = [
    ("Danmini Doorbell", "doorbell"),
    ("Ecobee Thermostat", "thermostat"),
    ("Ennio Doorbell", "doorbell"),
    ("Philips B120N/10", "babymon"),
    ("Provision PT-737E", "camera"),
    ("Provision PT-838", "camera"),
    ("Samsung SNH-1011N", "webcam"),
    ("SimpleHome XCS7-1002", "camera"),
    ("SimpleHome XCS7-1003", "camera"),
]
VICTIM = 0   # the compromised client in every illustration


def device(shapes, kind, x, y, s, color=NAVY, tile=WHITE, name=None, line_c=None):
    """Draw one IoT device icon (native shapes) in an s x s tile at (x,y). Returns group."""
    g = group(shapes, name or f"device_{kind}")
    gs = g.shapes
    rrect(gs, x, y, s, s, fill=tile, line=line_c, lw=1.0, r=0.18, name='tile')
    u = s / 10.0

    def px(a):
        return x + a * u

    def py(b):
        return y + b * u

    if kind == "doorbell":
        rrect(gs, px(3.2), py(1.4), 3.6 * u, 7.2 * u, fill=color, r=0.22)
        oval(gs, px(4.15), py(2.3), 1.7 * u, 1.7 * u, fill=tile)  # camera eye
        oval(gs, px(4.55), py(2.7), 0.9 * u, 0.9 * u, fill=color)
        oval(gs, px(4.0), py(5.2), 2.0 * u, 2.0 * u, fill=None, line=tile, lw=2.0)  # button ring
        oval(gs, px(4.55), py(5.75), 0.9 * u, 0.9 * u, fill=tile)
    elif kind == "thermostat":
        oval(gs, px(1.8), py(1.8), 6.4 * u, 6.4 * u, fill=color)
        oval(gs, px(2.9), py(2.9), 4.2 * u, 4.2 * u, fill=tile)
        oval(gs, px(4.3), py(4.3), 1.4 * u, 1.4 * u, fill=color)
        for ang in (-60, -90, -120):
            a = math.radians(ang)
            line(gs, px(5) + 1.5 * u * math.cos(a), py(5) + 1.5 * u * math.sin(a), px(5) + 2.0 * u * math.cos(a), py(5) + 2.0 * u * math.sin(a), tile if False else color, 1.5)
    elif kind == "babymon":
        line(gs, px(6.9), py(1.0), px(7.9), py(2.4), color, 2.0)
        rrect(gs, px(1.8), py(2.6), 6.4 * u, 5.4 * u, fill=color, r=0.16)
        rect(gs, px(2.6), py(3.4), 4.8 * u, 2.7 * u, fill=tile)
        oval(gs, px(3.9), py(6.55), 0.7 * u, 0.7 * u, fill=tile)
        oval(gs, px(5.3), py(6.55), 0.7 * u, 0.7 * u, fill=tile)
        oval(gs, px(4.5), py(4.0), 1.0 * u, 1.0 * u, fill=color)
    elif kind == "camera":
        rrect(gs, px(1.4), py(2.8), 6.0 * u, 3.4 * u, fill=color, r=0.25)
        oval(gs, px(6.3), py(3.2), 2.5 * u, 2.6 * u, fill=color)
        oval(gs, px(6.9), py(3.9), 1.3 * u, 1.3 * u, fill=tile)
        line(gs, px(3.2), py(6.2), px(3.2), py(7.6), color, 2.5)
        rect(gs, px(2.2), py(7.4), 2.0 * u, 0.7 * u, fill=color)
    elif kind == "webcam":
        oval(gs, px(2.4), py(1.4), 5.2 * u, 5.2 * u, fill=color)
        oval(gs, px(3.4), py(2.4), 3.2 * u, 3.2 * u, fill=tile)
        oval(gs, px(4.3), py(3.3), 1.4 * u, 1.4 * u, fill=color)
        rect(gs, px(4.5), py(6.4), 1.0 * u, 1.3 * u, fill=color)
        rrect(gs, px(3.0), py(7.5), 4.0 * u, 0.9 * u, fill=color, r=0.45)
    return g


def device_grid(shapes, cx0, cy0, tile=0.74, pitch=0.98, victim=None, outline=None, hit=(), glyph=NAVY, maybe=()):
    """3x3 grid of the fixed device order.  victim: index drawn in muted orange; hit: indices outlined in orange
    (threshold also changed); outline: colour of the plain tile outline (None = no outline)."""
    out = []
    for i, (nm, kind) in enumerate(DEVICES):
        r, c = divmod(i, 3)
        x = cx0 + c * pitch
        y = cy0 + r * pitch
        if victim is not None and i == victim:
            g = device(shapes, kind, x, y, tile, color=ORANGE, tile=WHITE, line_c=ORANGE, name=f"client{i+1}_compromised")
            g.shapes[0].line.width = Pt(2.25)
        elif i in hit:
            g = device(shapes, kind, x, y, tile, color=glyph, tile=WHITE, line_c=ORANGE, name=f"client{i+1}_affected")
        elif i in maybe:
            g = device(shapes, kind, x, y, tile, color=glyph, tile=WHITE, line_c=ORANGE, name=f"client{i+1}_may_change")
            _line(g.shapes[0], ORANGE, 1.0, "sysDot")
        else:
            g = device(shapes, kind, x, y, tile, color=glyph, tile=WHITE, line_c=outline, name=f"client{i+1}")
        out.append(g)
    return out


def cell_xy(cx0, cy0, i, tile=0.74, pitch=0.98):
    r, c = divmod(i, 3)
    return cx0 + c * pitch, cy0 + r * pitch


def block_box(shapes, cx0, cy0, cells, tile=0.74, pitch=0.98, pad=0.07, color=CLUSTER, fill=None, dash="dash", lw=2.0, name=None):
    """Rounded box tightly around a rectangular block of grid cells."""
    xs = [cell_xy(cx0, cy0, i, tile, pitch) for i in cells]
    x0 = min(p[0] for p in xs) - pad
    y0 = min(p[1] for p in xs) - pad
    x1 = max(p[0] for p in xs) + tile + pad
    y1 = max(p[1] for p in xs) + tile + pad
    return rrect(shapes, x0, y0, x1 - x0, y1 - y0, fill=fill, line=color, lw=lw, dash=dash, r=0.08, name=name)


# threshold tag: small flag-like pill used to count thresholds
def tag(shapes, x, y, color, w=0.5, h=0.15, name=None):
    p = rrect(shapes, x, y, w, h, fill=color, r=0.5, name=name)
    return p


def server_icon(shapes, x, y, w=1.3, h=1.5, color=NAVY, name="server"):
    g = group(shapes, name)
    gs = g.shapes
    for k in range(3):
        yy = y + k * (h / 3.0)
        rrect(gs, x, yy + 0.03, w, h / 3.0 - 0.07, fill=color, r=0.18)
        oval(gs, x + w * 0.12, yy + h / 6.0 - 0.07, 0.14, 0.14, fill=LOCAL)
        oval(gs, x + w * 0.12 + 0.24, yy + h / 6.0 - 0.07, 0.14, 0.14, fill=WHITE)
        rect(gs, x + w * 0.58, yy + h / 6.0 - 0.025, w * 0.3, 0.05, fill=GREY)
    return g


def cyl(shapes, x, y, w, h, fill=PALE_T, line_c=LOCAL, name=None):
    s = shp(shapes, MSO_SHAPE.CAN, x, y, w, h, fill=fill, line=line_c, lw=1.5, name=name)
    return s


def curve_pts(fn, x0, x1, y_base, amp, n=80, xmin=0.0, xmax=1.0):
    pts = []
    for i in range(n + 1):
        t = xmin + (xmax - xmin) * i / n
        pts.append((x0 + (x1 - x0) * i / n, y_base - amp * fn(t)))
    return pts


def footer(slide, num):
    line(slide.shapes, ML, 6.98, SW - ML, 6.98, RULE, 1.0, name="footer_rule")
    text(slide.shapes, ML, 7.04, 9.0, 0.3, "Poisoning the Threshold-Calibration Stage in Federated IoT Anomaly Detection",
         size=12, color=SLATE, name="footer_text")
    tb = text(slide.shapes, SW - ML - 1.0, 7.02, 1.0, 0.3, "", size=14, bold=True, color=NAVY, align="r", name="footer_num")
    p = tb.text_frame.paragraphs[0]
    for r in list(p.runs):
        p._p.remove(r._r)
    fld = etree.SubElement(p._p, qn("a:fld"))
    fld.set("id", "{B6F15528-21DE-4FAA-801E-634DDDAF4B2B}")
    fld.set("type", "slidenum")
    rpr = etree.SubElement(fld, qn("a:rPr"))
    rpr.set("lang", "en-US"); rpr.set("sz", "1400"); rpr.set("b", "1")
    sf = etree.SubElement(rpr, qn("a:solidFill"))
    sc = etree.SubElement(sf, qn("a:srgbClr")); sc.set("val", SLATE)
    lat = etree.SubElement(rpr, qn("a:latin")); lat.set("typeface", FONT)
    t = etree.SubElement(fld, qn("a:t")); t.text = str(num)
    for e in p._p.findall(qn("a:endParaRPr")):
        p._p.remove(e)
        p._p.append(e)


def set_title(slide, title, subtitle=None, color=NAVY, size=30, y=0.45):
    t = slide.shapes.title
    t.left, t.top, t.width, t.height = Inches(ML), Inches(y), Inches(SW - 2 * ML), Inches(0.62)
    tf = t.text_frame
    tf.word_wrap = True
    tf.auto_size = MSO_AUTO_SIZE.NONE
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    tf.vertical_anchor = MSO_ANCHOR.TOP
    tf.text = ""
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.LEFT
    r = p.add_run()
    r.text = title
    r.font.name = FONT; r.font.size = Pt(size); r.font.bold = True; r.font.color.rgb = rgb(color)
    t.name = "Title"
    if subtitle:
        text(slide.shapes, ML, 1.12, SW - 2 * ML, 0.45, subtitle, size=20, color=SLATE, name="Subtitle")
    return t
