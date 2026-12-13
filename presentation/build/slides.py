# pyright: basic
"""The 14 slides.  Restrained academic style: white, navy text, thin slate strokes, selective colour."""
import math
from pptx.util import Inches
from pptx.enum.shapes import MSO_SHAPE
from lib import *  # noqa
from lib import _fill, _line  # noqa
from lib import footer as lib_footer  # noqa

ASSETS = None  # set by build_deck
MINUS = "−"
BARFILL = "B7C3D1"     # neutral light slate for histogram bars


def pic(shapes, path, x, y, w=None, h=None, name=None):
    p = shapes.add_picture(str(path), Inches(x), Inches(y), Inches(w) if w else None, Inches(h) if h else None)
    if name:
        p.name = name
    return p


def gauss(t, mu, sd):
    return math.exp(-0.5 * ((t - mu) / sd) ** 2)


def curve(shapes, x0, x1, yb, amp, mu, sd, color, fill_alpha=0.18, name=None, lw=2.25):
    pts = [(x0 + (x1 - x0) * i / 120.0, yb - amp * gauss(i / 120.0, mu, sd)) for i in range(121)]
    poly(shapes, pts + [(x1, yb), (x0, yb)], fill=color, line_c=None, alpha=fill_alpha, name=(name or "curve") + "_fill")
    poly(shapes, pts, fill=None, line_c=color, lw=lw, closed=False, name=(name or "curve") + "_line")


def curve_band(shapes, x0, x1, yb, amp, mu, sd, ta, tb, color, alpha=0.45, name=None):
    """filled area under a curve between thresholds ta<tb (fractions of the panel width)."""
    n = 40
    pts = [(x0 + (x1 - x0) * (ta + (tb - ta) * i / n), yb - amp * gauss(ta + (tb - ta) * i / n, mu, sd)) for i in range(n + 1)]
    poly(shapes, pts + [(x0 + (x1 - x0) * tb, yb), (x0 + (x1 - x0) * ta, yb)], fill=color, line_c=None, alpha=alpha, name=name)


def vline(shapes, x, y0, y1, color, w=2.5, dash=None, name=None):
    return line(shapes, x, y0, x, y1, color, w, dash=dash, name=name)


def chevrons(shapes, labels, x0, y, h, gap=-0.05, size=18):
    n = len(labels)
    w = (SW - 2 * x0 - gap * (n - 1)) / n
    out = []
    for i, lab in enumerate(labels):
        x = x0 + i * (w + gap)
        kind = MSO_SHAPE.PENTAGON if i < len(labels) - 1 else MSO_SHAPE.RECTANGLE
        b = shp(shapes, kind, x, y, w, h, fill=WHITE, line=SLATE, lw=1.25, name=f"step_{i+1}")
        label_in(b, lab, size=size, bold=False, color=NAVY)
        out.append((x, w))
    return out


def server(shapes, x, y, w, h, name="aggregation_server"):
    g = group(shapes, name)
    gs = g.shapes
    rrect(gs, x, y, w, h, fill=WHITE, line=NAVY, lw=1.75, r=0.06)
    n = 3
    for k in range(n):
        yy = y + 0.2 + k * (h - 0.4) / n
        hh = (h - 0.4) / n - 0.15
        rrect(gs, x + 0.2, yy, w - 0.4, hh, fill=None, line=SLATE, lw=1.0, r=0.2)
        oval(gs, x + 0.38, yy + hh / 2 - 0.06, 0.12, 0.12, fill=SLATE)
        oval(gs, x + 0.62, yy + hh / 2 - 0.06, 0.12, 0.12, fill=SLATE)
    return g


def sub_size(sl, pt):
    for sh in sl.shapes:
        if sh.name == "Subtitle":
            for p in sh.text_frame.paragraphs:
                for r in p.runs:
                    r.font.size = Pt(pt)


def tbl_text(shapes, x, y, w, h, s, size=18, bold=False, color=NAVY, align="l", anchor="m", **kw):
    return text(shapes, x, y, w, h, s, size=size, bold=bold, color=color, align=align, anchor=anchor, **kw)


# ====================================================================== 1
def s01(ctx):
    sl, A = ctx.new(None)
    s = sl.shapes
    t = sl.shapes.title
    cy = 1.0
    pic(s, ASSETS / "logos/uh1.png", 0.8, cy - 0.62, h=1.24, name="logo_hassan_first_university")
    cw = 1.14
    pic(s, ASSETS / "logos/i2comsapp.png", (SW - cw) / 2, cy - cw / 2, w=cw, name="logo_i2comsapp")
    ew = 2.8
    eh = ew * 312 / 1144
    pic(s, ASSETS / "logos/ensa_berrechid.png", SW - 0.8 - ew, cy - eh / 2, w=ew, name="logo_ensa_berrechid")
    t.left, t.top, t.width, t.height = Inches(0.9), Inches(2.0), Inches(SW - 1.8), Inches(1.5)
    tf = t.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    tf.vertical_anchor = MSO_ANCHOR.TOP
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    p.line_spacing = 0.95
    r = p.add_run()
    r.text = "Poisoning the Threshold-Calibration Stage in Federated IoT Anomaly Detection"
    r.font.name = FONT; r.font.size = Pt(40); r.font.bold = True; r.font.color.rgb = rgb(NAVY)
    t.name = "Title"
    text(s, 0.9, 3.6, SW - 1.8, 0.55, "A Policy-Differentiated Vulnerability Analysis", size=26, color=SLATE, align="c", name="Subtitle")
    line(s, SW / 2 - 0.8, 4.3, SW / 2 + 0.8, 4.3, RULE, 2.0, name="title_rule")
    text(s, 0.9, 4.55, SW - 1.8, 0.45,
         [[("Salaheddine Naslouby", {}), ("1", {"sup": True}), (" (presenter)", {"bold": False, "size": 15, "color": SLATE}), ("   ·   ", {"color": SLATE}), ("Mohamed Lachgar", {}), ("2", {"sup": True}),
           ("   ·   ", {"color": SLATE}), ("Hamid Hrimech", {}), ("1", {"sup": True})]], size=22, bold=True, align="c", name="Authors")
    text(s, 0.9, 5.1, SW - 1.8, 0.7,
         [[("1", {"sup": True}), (" Hassan First University, National School of Applied Sciences (ENSA), LAMSAD Laboratory, Berrechid, Morocco", {})],
          [("2", {"sup": True}), (" Cadi Ayyad University, Higher Normal School (ENS), L2IS Laboratory, Marrakech, Morocco", {})]],
         size=15, color=SLATE, align="c", spacing=2, name="Affiliations")
    text(s, 0.9, 6.15, SW - 1.8, 0.4, [[("I2COMSAPP 2026", {}), ("   ·   3rd Edition   ·   Nouakchott, Mauritania   ·   14–16 December 2026", {"bold": False, "color": SLATE})]],
         size=17, bold=True, align="c", name="Conference")
    return sl, A


# ====================================================================== 2
def s02(ctx):
    sl, A = ctx.new("Understanding Federated Learning", "Devices collaboratively train a shared model while keeping their raw data local.")
    s = sl.shapes
    rows = [("camera", "Security camera"), ("thermostat", "Thermostat"), ("doorbell", "Smart doorbell")]
    ycs = [2.95, 4.3, 5.65]
    bx, bw, bh = 0.6, 5.35, 1.1
    ax0, ax1 = 6.15, 9.05
    for (kind, nm), yc in zip(rows, ycs):
        g = group(s, f"client_{kind}")
        gs = g.shapes
        rrect(gs, bx, yc - bh / 2, bw, bh, fill=None, line=SLATE, lw=1.0, r=0.08)
        device(gs, kind, bx + 0.25, yc - 0.4, 0.8, line_c=SLATE)
        text(gs, bx + 1.3, yc - 0.42, bw - 1.4, 0.84, [[(nm, {"bold": True, "size": 20})], [("Local traffic · local training", {"size": 17, "color": SLATE})]],
             size=18, color=NAVY, anchor="m")
    server(s, 9.2, 2.3, 1.7, 4.0)
    text(s, 11.1, 3.9, 1.65, 0.8, ["Aggregation", "server"], size=20, bold=True, anchor="m")
    up = group(s, "model_updates_to_server")
    for yc in ycs:
        line(up.shapes, ax0, yc - 0.14, ax1, yc - 0.14, NAVY, 2.5, head=True)
    text(up.shapes, ax0, 2.15, ax1 - ax0, 0.35, "Local model updates", size=18, bold=True, color=NAVY, align="c")
    dn = group(s, "shared_model_to_clients")
    for yc in ycs:
        line(dn.shapes, ax1, yc + 0.14, ax0, yc + 0.14, LOCAL, 2.5, head=True)
    text(dn.shapes, ax0, 6.0, ax1 - ax0, 0.35, "Aggregated model", size=18, bold=True, color=LOCAL, align="c")
    A.click("Local model updates travel to the server", A.fx(up, "fade", dur=0.4))
    A.click("Aggregated model returns to the devices", A.fx(dn, "fade", dur=0.4))
    return sl, A


# ====================================================================== 3
def _feature_bars(shapes, x, yb, h, inp, rec, bw=0.17, gap=0.1, color=NAVY):
    for i, (a, b) in enumerate(zip(inp, rec)):
        bx = x + i * (bw + gap)
        rect(shapes, bx, yb - a * h, bw, a * h, fill=BARFILL)
        # reconstruction: thin navy outline bar drawn over the input bar
        rect(shapes, bx - 0.02, yb - b * h, bw + 0.04, b * h, fill=None, line=color, lw=1.75)
    line(shapes, x - 0.1, yb, x + len(inp) * (bw + gap), yb, SLATE, 1.0)


def s03(ctx):
    sl, A = ctx.new("From Network Traffic to Anomaly Detection", "A shared autoencoder trained on benign traffic turns each observation into an anomaly score.")
    s = sl.shapes
    labels = [("Network traffic", "benign traffic for training"), ("Autoencoder", "reconstructs its input"), ("Anomaly score", "reconstruction error")]
    xs = [0.6, 4.97, 9.33]
    for i, ((a, b), x) in enumerate(zip(labels, xs)):
        g = group(s, f"pipeline_{i+1}")
        gs = g.shapes
        rrect(gs, x, 1.8, 3.4, 1.05, fill=WHITE, line=SLATE, lw=1.25, r=0.08)
        text(gs, x + 1.05, 1.8, 2.3, 1.05, [[(a, {"bold": True, "size": 20})], [(b, {"size": 15, "color": SLATE})]], color=NAVY, anchor="m")
        ix, iy = x + 0.22, 2.0
        if i == 0:
            for k, hh in enumerate([0.35, 0.6, 0.25, 0.5, 0.4]):
                rect(gs, ix + k * 0.15, iy + 0.65 - hh, 0.09, hh, fill=SLATE)
        elif i == 1:
            poly(gs, [(ix, iy), (ix + 0.38, iy + 0.26), (ix + 0.38, iy + 0.4), (ix, iy + 0.65)], fill=None, line_c=NAVY, lw=1.75)
            poly(gs, [(ix + 0.76, iy), (ix + 0.38, iy + 0.26), (ix + 0.38, iy + 0.4), (ix + 0.76, iy + 0.65)], fill=None, line_c=NAVY, lw=1.75)
        else:
            rect(gs, ix, iy + 0.22, 0.55, 0.2, fill=NAVY)
            rect(gs, ix, iy + 0.22, 0.76, 0.2, fill=None, line=SLATE, lw=1.0)
    for x0 in (4.1, 8.47):
        line(s, x0, 2.33, x0 + 0.75, 2.33, NAVY, 2.25, head=True)
    text(s, 0.6, 3.05, 12.1, 0.4, "The model learns to reconstruct benign traffic well. Compare the reconstruction with the original input:", size=19, color=NAVY, name="statement")

    def panel(x, title, inp, rec, caption, score, key):
        g = group(s, f"panel_{key}")
        gs = g.shapes
        text(gs, x, 3.6, 5.8, 0.4, title, size=21, bold=True, color=NAVY)
        _feature_bars(gs, x + 0.1, 5.35, 1.3, inp, rec)
        rect(gs, x + 3.1, 4.12, 0.18, 0.18, fill=BARFILL)
        text(gs, x + 3.35, 4.04, 0.8, 0.3, "input", size=15, color=SLATE)
        rect(gs, x + 4.0, 4.12, 0.18, 0.18, fill=None, line=NAVY, lw=1.75)
        text(gs, x + 4.25, 4.04, 1.5, 0.3, "reconstruction", size=15, color=SLATE)
        text(gs, x + 3.25, 4.6, 2.5, 0.3, "Anomaly score", size=15, bold=True, color=SLATE)
        rect(gs, x + 3.25, 4.95, 2.4, 0.22, fill=None, line=SLATE, lw=1.0)
        rect(gs, x + 3.25, 4.95, 2.4 * score, 0.22, fill=NAVY)
        text(gs, x, 5.5, 5.8, 0.4, caption, size=18, color=NAVY)
        return g
    benign_in = [0.55, 0.8, 0.45, 0.7, 0.6, 0.85, 0.5, 0.65, 0.4, 0.75]
    benign_rec = [0.5, 0.78, 0.48, 0.66, 0.62, 0.8, 0.52, 0.6, 0.42, 0.72]
    odd_in = [0.55, 0.8, 0.95, 0.7, 0.9, 0.85, 0.5, 1.0, 0.4, 0.75]
    odd_rec = [0.5, 0.78, 0.5, 0.66, 0.45, 0.8, 0.52, 0.5, 0.42, 0.72]
    panel(0.6, "Benign traffic", benign_in, benign_rec, "Small reconstruction error: low anomaly score.", 0.18, "benign")
    ga = panel(6.9, "Unusual traffic", odd_in, odd_rec, "Larger reconstruction error: higher anomaly score.", 0.82, "unusual")
    # the benign panel is visible on entry: pull it out of the click group (ga only is animated)
    note = text(ga.shapes, 6.9, 6.1, 5.8, 0.4, "Unusual traffic is not necessarily malicious.", size=16, color=SLATE, italic=True)
    A.click("Compare unusual traffic with benign traffic", A.fx(ga, "fade", dur=0.4))
    return sl, A


# ====================================================================== 4
def s04(ctx):
    sl, A = ctx.new("Threshold Calibration: A Security Gap", "The decision threshold determines when an anomaly score triggers an alarm.")
    s = sl.shapes
    heights = [3, 8, 14, 17, 15, 11.5, 8.5, 6, 4.5, 3.2, 2.1, 1.4, 0.9, 0.5]   # upper four bins = ~5% of the area
    bw, x0, yb, hs = 0.43, 0.8, 4.05, 0.105
    text(s, 0.6, 1.7, 6.6, 0.35, "Benign calibration scores (conceptual)", size=18, bold=True, color=SLATE)
    for i, h in enumerate(heights):
        rect(s, x0 + i * bw, yb - h * hs * 1.0, bw - 0.04, h * hs, fill=BARFILL, name=f"hist_bin{i+1}")
    line(s, x0 - 0.05, yb, x0 + len(heights) * bw + 0.05, yb, SLATE, 1.25)
    text(s, x0, yb + 0.05, 5.9, 0.3, "anomaly score →", size=14, color=SLATE, align="r")
    tx = x0 + 10 * bw - 0.02
    thr = group(s, "calibrated_threshold")
    vline(thr.shapes, tx, 2.2, yb, LOCAL, 3.0)
    text(thr.shapes, tx - 2.5, 2.1, 2.4, 0.5, [[("Alarm threshold", {"bold": True, "color": LOCAL})]], size=17, align="r")
    for i in range(10, len(heights)):
        rect(thr.shapes, x0 + i * bw, yb - heights[i] * hs, bw - 0.04, heights[i] * hs, fill=SLATE, name=f"tail_bin{i+1}")
    text(thr.shapes, tx + 0.1, 2.75, 2.2, 0.9, ["about 5% of", "calibration scores", "lie above"], size=15, color=NAVY)
    # right-hand explanation
    text(s, 7.5, 1.75, 5.2, 2.6,
         [[("Calibration. ", {"bold": True}), ("Each device sets its threshold so that about 95% of its benign calibration scores are at or below it.", {})],
          [("Detection. ", {"bold": True}), ("Observations above the deployed threshold are classified as anomalous.", {})]],
         size=20, color=NAVY, spacing=10, name="rule_text")
    chev = chevrons(s, ["Federated training", "Shared model", "Calibration", "Detection"], 0.6, 4.85, 0.62, size=18)
    cx_, cw_ = chev[2]
    hl = group(s, "calibration_highlight")
    shp(hl.shapes, MSO_SHAPE.PENTAGON, cx_, 4.85, cw_, 0.62, fill=None, line=LOCAL, lw=3.5, name="calibration_outline")
    text(hl.shapes, 0.6, 5.58, 12.1, 0.4, "Calibration takes place after training. The surveyed training-side defenses do not address this input.", size=17, color=SLATE)
    line(hl.shapes, 0.6, 6.05, SW - 0.6, 6.05, RULE, 1.0)
    text(hl.shapes, 0.6, 6.12, 12.1, 0.75, "Can a successfully trained federated detector still become vulnerable through its calibration stage?", size=22, bold=True, color=NAVY, anchor="m")
    A.click("Calibrated threshold", A.fx(thr, "fade", dur=0.4))
    A.click("Calibration stage and research question", A.fx(hl, "fade", dur=0.4))
    return sl, A


# ====================================================================== 5
GRID = dict(tile=0.6, pitch=0.84)
BEFORE = [[0, 1, 3, 4], [2, 5, 8], [6, 7]]        # schematic partitions (row-major 3x3 blocks)
AFTER = [[0], [1, 2], [3, 4, 5, 6, 7, 8]]


def s05(ctx):
    sl, A = ctx.new("Threshold-Sharing Policies", "One shared model. Three threshold-sharing policies.")
    s = sl.shapes
    cols = [0.6, 4.75, 8.9]
    cw = 3.83
    spec = [
        ("Global", "1", "threshold", "One threshold for all nine clients, obtained by averaging their individual thresholds.", GLOBAL),
        ("Local", "9", "thresholds", "Each client keeps its own calibrated threshold.", LOCAL),
        ("Cluster", "3", "thresholds", "Clients with similar calibration-score statistics form groups; each group shares one threshold.", CLUSTER),
    ]
    groups = []
    for (pol, n, unit, cap, col), x0 in zip(spec, cols):
        g = group(s, f"policy_{pol}")
        gs = g.shapes
        text(gs, x0, 1.75, cw, 0.5, pol, size=26, bold=True, color=NAVY, align="c")
        text(gs, x0, 2.25, cw, 0.6, [[(n, {"size": 30, "bold": True, "color": col}), ("  " + unit, {"size": 20, "color": SLATE})]], align="c", anchor="m")
        gx = x0 + (cw - (2 * GRID["pitch"] + GRID["tile"])) / 2
        gy = 3.0
        if pol == "Global":
            device_grid(gs, gx, gy, **GRID)
            rrect(gs, gx - 0.14, gy - 0.14, 2 * GRID["pitch"] + GRID["tile"] + 0.28, 2 * GRID["pitch"] + GRID["tile"] + 0.28, fill=None, line=SLATE, lw=1.75, r=0.05)
        elif pol == "Local":
            device_grid(gs, gx, gy, outline=SLATE, **GRID)
        else:
            device_grid(gs, gx, gy, **GRID)
            for cells in BEFORE:
                block_box(gs, gx, gy, cells, pad=0.09, color=SLATE, dash="dash", lw=1.75, **GRID)
        text(gs, x0 + 0.05, 5.5, cw - 0.1, 1.0, cap, size=17, color=NAVY, align="c")
        groups.append(g)
    text(s, 0.6, 6.58, 12.1, 0.3, "The shared autoencoder is identical in all three policies. Client placement and group boundaries are schematic.", size=13, color=SLATE, align="c", name="schematic_note")
    A.click("Local policy", A.fx(groups[1], "fade", dur=0.4))
    A.click("Cluster policy", A.fx(groups[2], "fade", dur=0.4))
    return sl, A


# ====================================================================== 6
def s06(ctx):
    sl, A = ctx.new("DATP-CP: Calibration Poisoning", "The intervention takes place after training and changes only the calibration input.")
    s = sl.shapes
    flow = [("Calibration scores", "One client's benign scores", NAVY),
            ("Contamination", "Part replaced by selected scores", ORANGE),
            ("Threshold changes", "Recomputed from the new scores", NAVY)]
    for k, (h, b, col) in enumerate(flow):
        x = 0.6 + k * 4.15
        text(s, x, 1.68, 3.55, 0.8, [[(h, {"bold": True, "size": 20, "color": col})], [(b, {"size": 16, "color": SLATE})]], spacing=2, name=f"flow_{k+1}")
        if k < 2:
            line(s, x + 3.6, 2.0, x + 4.05, 2.0, SLATE, 2.0, head=True, name=f"flow_arrow_{k+1}")
    text(s, 0.6, 2.5, 12.1, 0.35, "The model is already trained: model weights and test scores remain unchanged.", size=16, color=NAVY, name="unchanged_note")
    line(s, 0.6, 3.0, SW - 0.6, 3.0, RULE, 1.0)
    px = [0.6, 6.9]
    pw = 5.8
    yb, amp = 5.3, 1.1
    clean = 0.5
    cases = [
        ("Threshold raising", "Conceptual: the decision boundary moves toward higher scores", 0.66, "raise",
         [("More attacks are classified as normal:", " missed detections increase.")]),
        ("Threshold lowering", "Conceptual: the decision boundary moves toward lower scores", 0.34, "lower",
         [("More benign observations are flagged:", " false alarms increase.")]),
    ]
    for (title, sub, mod, key, cons), x0 in zip(cases, px):
        x1 = x0 + pw
        X = lambda f: x0 + pw * f
        text(s, x0, 3.1, pw, 0.4, title, size=22, bold=True, color=NAVY, name=f"{key}_title")
        text(s, x0, 3.48, pw, 0.3, sub, size=14, color=SLATE, name=f"{key}_sub")
        curve(s, x0, x1, yb, amp, 0.27, 0.12, SLATE, 0.16, name=f"{key}_benign")
        curve(s, x0, x1, yb, amp, 0.74, 0.11, NAVY, 0.10, name=f"{key}_attack")
        line(s, x0, yb, x1, yb, SLATE, 1.25)
        text(s, x0 + 0.05, yb + 0.04, 2.0, 0.3, "benign scores", size=14, color=SLATE)
        text(s, x1 - 2.05, yb + 0.04, 2.0, 0.3, "attack scores", size=14, color=NAVY, align="r")
        vline(s, X(clean), 3.95, yb, SLATE, 2.0, dash="dash", name=f"{key}_clean_threshold")
        if key == "raise":
            text(s, X(clean) - 1.85, 3.88, 1.8, 0.3, "clean threshold", size=14, color=SLATE, align="r", name=f"{key}_clean_label")
        else:
            text(s, X(clean) + 0.08, 3.88, 1.8, 0.3, "clean threshold", size=14, color=SLATE, name=f"{key}_clean_label")
        g = group(s, f"{key}_effect")
        gs = g.shapes
        if key == "raise":
            curve_band(gs, x0, x1, yb, amp, 0.74, 0.11, clean, mod, ORANGE, 0.45, name="missed_attacks_region")
        else:
            curve_band(gs, x0, x1, yb, amp, 0.27, 0.12, mod, clean, ORANGE, 0.45, name="false_alarm_region")
        vline(gs, X(mod), 3.95, yb, ORANGE, 3.0, name=f"{key}_modified_threshold")
        if key == "raise":
            text(gs, X(mod) + 0.08, 3.88, 1.9, 0.3, "modified threshold", size=14, bold=True, color=ORANGE)
        else:
            text(gs, X(mod) - 1.98, 3.88, 1.9, 0.3, "modified threshold", size=14, bold=True, color=ORANGE, align="r")
        text(gs, x0, 5.7, pw, 0.45, [[(cons[0][0], {"bold": True}), (cons[0][1], {})]], size=18, color=NAVY)
        A.click_targets = getattr(A, "click_targets", {})
        A.click_targets[key] = g
    A.click("Threshold raising", A.fx(A.click_targets["raise"], "fade", dur=0.4))
    A.click("Threshold lowering", A.fx(A.click_targets["lower"], "fade", dur=0.4))
    text(s, 0.6, 6.38, 12.1, 0.4, "Calibration-score vulnerability analysis; a network-packet attack is not demonstrated.", size=17, color=SLATE, italic=True, align="c", name="scope_statement")
    return sl, A


# ====================================================================== 7
DATASET = [("Danmini", "", "Doorbell", "doorbell"), ("Ecobee", "", "Thermostat", "thermostat"), ("Ennio", "", "Doorbell", "doorbell"),
           ("Philips", "B120N/10", "Baby monitor", "babymon"), ("Provision", "PT-737E", "Security camera", "camera"),
           ("Provision", "PT-838", "Security camera", "camera"), ("Samsung", "SNH-1011N", "Webcam", "webcam"),
           ("SimpleHome", "XCS7-1002", "Security camera", "camera"), ("SimpleHome", "XCS7-1003", "Security camera", "camera")]


def s07(ctx):
    sl, A = ctx.new("Dataset: Nine Real IoT Devices", "N-BaIoT: recorded network traffic from nine physical devices. Each device is one federated client.")
    s = sl.shapes
    tile, pitch = 0.9, 1.35
    x0 = (SW - (8 * pitch + tile)) / 2
    for i, (brand, model, cat, kind) in enumerate(DATASET):
        x = x0 + i * pitch
        device(s, kind, x, 1.95, tile, line_c=SLATE, name=f"{brand} {model}".strip())
        nm = [brand] + ([model] if model else [])
        text(s, x - 0.22, 2.95, tile + 0.44, 0.6, nm, size=15, bold=True, color=NAVY, align="c", name=f"label_{i+1}")
        text(s, x - 0.22, 3.62, tile + 0.44, 0.3, cat, size=12, color=SLATE, align="c")
    facts = [("9", "physical devices, each one a federated client"), ("115", "statistical traffic features per record"), ("2", "botnet families, Mirai and BASHLITE, plus benign traffic")]
    for k, (big, lab) in enumerate(facts):
        fx_ = 0.6 + k * 4.1
        if k:
            line(s, fx_ - 0.15, 4.4, fx_ - 0.15, 5.4, RULE, 1.0)
        text(s, fx_, 4.35, 1.3, 1.1, big, size=44, bold=True, color=NAVY, anchor="m")
        text(s, fx_ + 1.25 if len(big) < 3 else fx_ + 1.6, 4.35, 2.55 if len(big) < 3 else 2.25, 1.1, lab, size=17, color=NAVY, anchor="m")
    text(s, 0.6, 5.75, 12.1, 0.45, [[("Recorded traffic from physical devices, ", {"bold": True}), ("not a new live hardware deployment.", {})]], size=21, color=NAVY, name="recorded_not_live")
    text(s, 0.6, 6.4, 12.1, 0.3, "Dataset: Meidan et al., N-BaIoT, IEEE Pervasive Computing 17(3), 12–22, 2018. Device icons are schematic, not photographs.", size=13, color=SLATE, name="source_attribution")
    return sl, A


# ====================================================================== 8
def s08(ctx):
    sl, A = ctx.new("Experimental Methodology and Validation", "A paired design: one trained model, evaluated under clean and contaminated calibration.")
    s = sl.shapes
    chevrons(s, ["Train", "Freeze", "Calibrate", "Evaluate"], 0.6, 1.75, 0.6, size=20)
    text(s, 0.6, 2.42, 12.1, 0.3, "One federated model per training seed, reused for that seed's clean and contaminated conditions, with identical test scores.", size=15, color=SLATE, name="pairing_note")
    cfg = [("9", "clients, each compromised in turn"), ("20", "training seeds"), ("3", "threshold policies"), ("4", "replacement levels: 0%, 10%, 20%, 40%")]
    cw = 12.13 / 4
    for k, (n, lab) in enumerate(cfg):
        x = 0.6 + k * cw
        if k:
            line(s, x - 0.1, 3.1, x - 0.1, 3.9, RULE, 1.0)
        text(s, x, 3.0, cw - 0.2, 0.6, n, size=36, bold=True, color=NAVY, anchor="m", name=f"config_{k+1}")
        text(s, x, 3.58, cw - 0.25, 0.5, lab, size=16, color=NAVY, name=f"config_label_{k+1}")
    text(s, 0.6, 4.35, 12.1, 0.3, "Benign traffic is split in time order; attack-labelled traffic is used only for evaluation.", size=15, color=SLATE, name="split_note")
    total = SW - 2 * 0.6
    parts = [("Training 60%", 60, "C5CFDB", NAVY), ("", 1, None, None), ("Calibration 20%", 20, LOCAL, WHITE), ("", 1, None, None), ("Test 18%", 18, SLATE, WHITE)]
    x, by, bh = 0.6, 4.72, 0.45
    for nm, pc, col, tc in parts:
        w = total * pc / 100
        if col:
            b = rect(s, x, by, w, bh, fill=col, name=f"split_{nm.split()[0].lower()}")
            label_in(b, nm, size=16, bold=True, color=tc)
        x += w
    text(s, 0.6, by + bh + 0.03, 6.0, 0.28, "The two gaps between the portions are 1% each.", size=13, color=SLATE, name="gap_note")
    ctrl = group(s, "matched_control_validation")
    line(ctrl.shapes, 0.6, 5.78, SW - 0.6, 5.78, RULE, 1.0)
    text(ctrl.shapes, 0.6, 5.84, 12.1, 1.05,
         [[("Matched control: ", {"bold": True, "color": ORANGE}), ("random replacement with the same budget, without targeted score selection.", {"bold": True})],
          [("Targeted contamination produced a larger threshold shift in the intended direction in all 18 non-zero main conditions, consistently across all 20 seed aggregates.", {})]],
         size=16, color=NAVY, anchor="m")
    A.click("Matched-control finding", A.fx(ctrl, "fade", dur=0.4))
    return sl, A


# ====================================================================== 9
def s09(ctx):
    cl = ctx.claims
    sl, A = ctx.new("Results: Missed Attack Detection", "Detection rate: the proportion of attack observations correctly detected.")
    s = sl.shapes
    x0, x1, yb, yt = 1.5, 7.0, 5.55, 2.1
    ymax = 9.0
    X = lambda f: x0 + (x1 - x0) * f / 0.4
    Y = lambda v: yb - (yb - yt) * v / ymax
    for v in range(0, 10, 2):
        line(s, x0, Y(v), x1 + 0.15, Y(v), RULE if v else SLATE, 1.0 if v else 1.5)
        text(s, x0 - 0.6, Y(v) - 0.16, 0.5, 0.32, str(v), size=16, color=SLATE, align="r")
    for f in (0.0, 0.1, 0.2, 0.4):
        line(s, X(f), yb, X(f), yb + 0.08, SLATE, 1.25)
        text(s, X(f) - 0.4, yb + 0.1, 0.8, 0.3, f"{int(round(f * 100))}%", size=16, color=SLATE, align="c")
    text(s, x0, yb + 0.45, x1 - x0, 0.32, "Calibration replacement fraction", size=17, bold=True, color=NAVY, align="c")
    ylab = text(s, 0.0, 3.6, 2.9, 0.34, "Detection-rate loss (pp)", size=17, bold=True, color=NAVY, align="c")
    ylab.rotation = -90
    ylab.left, ylab.top = Inches(-0.85), Inches(3.45)
    fr = [0.0, 0.1, 0.2, 0.4]
    for pol in ("Cluster", "Global", "Local"):
        col = POLCOL[pol]
        vals = [cl["dose"][pol][str(f)] for f in fr]
        pts = [(X(f), Y(v)) for f, v in zip(fr, vals)]
        for a, b in zip(pts, pts[1:]):
            line(s, a[0], a[1], b[0], b[1], col, 3.0, name=f"{pol}_line")
        for (px_, py_) in pts:
            oval(s, px_ - 0.07, py_ - 0.07, 0.14, 0.14, fill=col, name=f"{pol}_pt")
        text(s, X(0.4) + 0.14, Y(vals[-1]) - 0.17, 1.2, 0.34, pol, size=17, bold=True, color=col)
    # table: 40% replacement only (the chart carries the other fractions)
    rx = 8.05
    text(s, rx, 1.8, 4.7, 0.6, [[("Compromised client, threshold raising", {"size": 14, "color": SLATE, "bold": False})], [("At 40% calibration-score replacement", {"bold": True})]], size=17, color=NAVY)
    text(s, rx + 1.2, 2.55, 1.75, 0.3, "Detection-rate loss", size=14, color=SLATE, align="c")
    text(s, rx + 3.0, 2.55, 1.75, 0.3, "95% CI at 40%", size=14, color=SLATE, align="c")
    line(s, rx, 2.88, SW - 0.6, 2.88, RULE, 1.0)
    for r_, pol in enumerate(["Global", "Local", "Cluster"]):
        yy = 2.95 + r_ * 0.45
        text(s, rx, yy, 1.2, 0.4, pol, size=18, bold=True, color=POLCOL[pol], anchor="m")
        text(s, rx + 1.2, yy, 1.75, 0.4, f"{cl['dose'][pol]['0.4']:.1f} pp", size=19, bold=True, color=NAVY, align="c", anchor="m")
        lo, hi = cl["dose_ci"][pol]["0.4"]
        text(s, rx + 3.0, yy, 1.75, 0.4, f"{lo:.1f}\u2013{hi:.1f}", size=17, color=SLATE, align="c", anchor="m")
    interp = group(s, "practical_interpretation")
    ig = interp.shapes
    line(ig, rx, 4.45, SW - 0.6, 4.45, RULE, 1.0)
    text(ig, rx, 4.55, 4.7, 0.65, "Additional missed detections per 10,000 attack observations at 40% replacement:", size=16, bold=True, color=NAVY)
    for k, pol in enumerate(["Global", "Local", "Cluster"]):
        xx = rx + k * 1.6
        text(ig, xx, 5.25, 1.5, 0.6, str(cl["miss_per_10k"][pol]), size=34, bold=True, color=NAVY, anchor="m")
        text(ig, xx, 5.8, 1.5, 0.3, pol, size=16, bold=True, color=POLCOL[pol])
    text(ig, rx, 6.2, 4.7, 0.6, "Standardized mean client rates, not counts of real attack incidents.", size=14, color=SLATE)
    A.click("Practical interpretation at 40% replacement", A.fx(interp, "fade", dur=0.4))
    return sl, A


# ====================================================================== 10
def s10(ctx):
    sl, A = ctx.new("Results: Cross-Device Propagation", "Mean detection-rate change on the other eight devices at 40% score replacement (threshold raising)")
    sub_size(sl, 18)
    s = sl.shapes
    cols = [0.6, 4.75, 8.9]
    cw = 3.83
    g_ = dict(tile=0.54, pitch=0.7)
    spec = [
        ("Global", f"{MINUS}3.93 pp", f"95% interval {MINUS}4.96 to {MINUS}2.91", ["The changed shared threshold", "affects every client."], set(range(1, 9))),
        ("Local", "0 pp", "zero by construction", ["The effect stays on the", "compromised client."], set()),
        ("Cluster", "+1.55 pp", "95% interval +0.29 to +2.89", ["Group membership can change, so", "effects vary: some gain, others lose."], {1, 3, 4}),
    ]
    groups = []
    for (pol, num, ci, cap, hit), x0 in zip(spec, cols):
        g = group(s, f"policy_{pol}")
        gs = g.shapes
        text(gs, x0, 1.6, cw, 0.45, pol, size=24, bold=True, color=NAVY, align="c")
        gx = x0 + (cw - (2 * g_["pitch"] + g_["tile"])) / 2
        gy = 2.15
        device_grid(gs, gx, gy, victim=0, hit=hit, maybe=(set(range(1, 9)) - hit) if pol == "Cluster" else (), outline=SLATE if pol == "Local" else None, **g_)
        if pol == "Global":
            rrect(gs, gx - 0.12, gy - 0.12, 2 * g_["pitch"] + g_["tile"] + 0.24, 2 * g_["pitch"] + g_["tile"] + 0.24, fill=None, line=SLATE, lw=1.5, r=0.05)
        if pol == "Cluster":
            for cells in BEFORE:
                block_box(gs, gx, gy, cells, pad=0.08, color=SLATE, dash="dash", lw=1.5, **g_)
        text(gs, x0, 4.27, cw, 0.65, num, size=36, bold=True, color=NAVY, align="c", anchor="m")
        text(gs, x0, 4.92, cw, 0.3, ci, size=14, color=SLATE, align="c")
        text(gs, x0 - 0.1, 5.3, cw + 0.2, 0.6, cap, size=16, color=NAVY, align="c")
        groups.append(g)
    line(s, 0.6, 6.05, SW - 0.6, 6.05, RULE, 1.0)
    text(s, 0.6, 6.1, 12.1, 0.4, "Threshold sharing changes how contamination effects spread across the federation.", size=20, bold=True, color=NAVY, align="c", anchor="m", name="takeaway")
    rrect(s, 0.6, 6.62, 0.2, 0.2, fill=None, line=ORANGE, lw=2.25, r=0.2, name="legend_compromised")
    text(s, 0.88, 6.57, 1.9, 0.3, "compromised client", size=13, color=SLATE, name="legend_compromised_text")
    rrect(s, 2.9, 6.62, 0.2, 0.2, fill=None, line=ORANGE, lw=1.0, r=0.2, name="legend_changed")
    text(s, 3.18, 6.57, 2.3, 0.3, "threshold also changed", size=13, color=SLATE, name="legend_changed_text")
    rrect(s, 5.3, 6.62, 0.2, 0.2, fill=None, line=ORANGE, lw=1.0, r=0.2, dash="sysDot", name="legend_maybe")
    text(s, 5.58, 6.57, 3.2, 0.3, "may change after reassignment", size=13, color=SLATE, name="legend_maybe_text")
    text(s, 9.2, 6.57, 3.53, 0.3, "Schematic client and group layout.", size=13, color=SLATE, align="r", name="schematic_note")
    A.click("Local policy", A.fx(groups[1], "fade", dur=0.4))
    A.click("Cluster policy", A.fx(groups[2], "fade", dur=0.4))
    return sl, A


# ====================================================================== 11
def s11(ctx):
    cl = ctx.claims
    sl, A = ctx.new("Results: Cluster Reassignment", "Under Cluster, contaminated calibration can change which clients share a threshold.")
    s = sl.shapes
    g_ = dict(tile=0.6, pitch=0.8)

    def diagram(shapes, x, parts):
        device_grid(shapes, x, 2.5, victim=0, outline=None, **g_)
        for cells in parts:
            block_box(shapes, x, 2.5, cells, pad=0.08, color=SLATE, dash="dash", lw=1.75, **g_)

    text(s, 0.6, 1.8, 3.6, 0.5, "Clean calibration", size=20, bold=True, color=NAVY, align="c", name="before_title")
    diagram(s, 1.0, BEFORE)
    aft = group(s, "recomputed_groups")
    gs = aft.shapes
    line(gs, 4.1, 3.6, 4.85, 3.6, NAVY, 2.25, head=True)
    text(gs, 5.2, 1.8, 3.6, 0.5, "Contaminated calibration", size=20, bold=True, color=ORANGE, align="c")
    diagram(gs, 5.6, AFTER)
    text(gs, 5.2, 4.8, 3.6, 0.5, "Clusters recomputed (schematic)", size=14, color=SLATE, align="c")
    text(gs, 9.4, 1.85, 3.3, 1.0, "86.7%", size=54, bold=True, color=NAVY, anchor="m")
    text(gs, 9.4, 2.85, 3.3, 1.3, "of 180 victim–seed evaluations changed the cluster partition.", size=19, color=NAVY)
    text(gs, 9.4, 4.15, 3.3, 0.8, "40% calibration-score replacement (threshold raising), clusters recomputed.", size=14, color=SLATE)
    line(gs, 0.6, 5.35, SW - 0.6, 5.35, RULE, 1.0)
    text(gs, 0.6, 5.45, 12.1, 0.35, "Mean detection-rate change on the other eight devices", size=16, bold=True, color=SLATE)
    text(gs, 0.6, 5.85, 5.6, 0.45, [[("Fixed cluster assignments:  ", {"color": NAVY}), (f"{MINUS}0.83 pp", {"bold": True, "size": 24})]], size=19, color=NAVY, anchor="m")
    text(gs, 6.4, 5.85, 6.3, 0.45, [[("Recomputed cluster assignments:  ", {"color": NAVY}), ("+1.55 pp", {"bold": True, "size": 24})]], size=19, color=NAVY, anchor="m")
    text(s, 0.6, 4.8, 3.6, 0.5, "Initial groups (schematic)", size=14, color=SLATE, align="c", name="before_note")
    text(s, 0.6, 6.4, 12.1, 0.4, "The result concerns the evaluated configuration: it does not mean that every device benefits.", size=16, color=SLATE, italic=True, name="caveat")
    A.click("Recomputed groups and comparison", A.fx(aft, "fade", dur=0.4))
    return sl, A


# ====================================================================== 12
def s12(ctx):
    cl = ctx.claims
    sl, A = ctx.new("Results: False-Alarm Burden", "Fleet-average increase in false-positive rate at 40% score replacement (threshold lowering)")
    sub_size(sl, 18)
    s = sl.shapes
    x0, x1, yb, yt = 1.5, 7.1, 5.55, 2.0
    ymax = 0.7
    Y = lambda v: yb - (yb - yt) * v / ymax
    for v in (0.0, 0.2, 0.4, 0.6):
        line(s, x0, Y(v), x1, Y(v), RULE if v else SLATE, 1.0 if v else 1.5)
        text(s, x0 - 0.7, Y(v) - 0.16, 0.6, 0.32, f"{v:.1f}", size=16, color=SLATE, align="r")
    ylab = text(s, 0.0, 3.6, 2.6, 0.34, "FPR increase (pp)", size=17, bold=True, color=NAVY, align="c")
    ylab.rotation = -90
    ylab.left, ylab.top = Inches(-0.85), Inches(3.5)
    bw = 1.3
    for k, pol in enumerate(["Global", "Local", "Cluster"]):
        v = cl["fpr_fleet_pp"][pol][0]
        bx = x0 + 0.45 + k * 1.75
        rect(s, bx, Y(v), bw, yb - Y(v), fill=POLCOL[pol], name=f"{pol}_bar")
        text(s, bx - 0.2, Y(v) - 0.42, bw + 0.4, 0.38, f"+{v:.3f}", size=20, bold=True, color=NAVY, align="c")
        text(s, bx - 0.2, yb + 0.08, bw + 0.4, 0.35, pol, size=18, bold=True, color=POLCOL[pol], align="c")
    text(s, x0, yb + 0.5, x1 - x0, 0.3, "Average over all nine devices; not the compromised client alone", size=14, color=SLATE, align="c")
    rx = 8.0
    text(s, rx, 1.9, 4.7, 1.6,
         [[("False-positive rate", {"bold": True}), (": the proportion of benign observations incorrectly classified as anomalous.", {})]],
         size=20, color=NAVY, name="fpr_definition")
    obs = group(s, "dispersion_observation")
    line(obs.shapes, rx, 3.7, SW - 0.6, 3.7, RULE, 1.0)
    text(obs.shapes, rx, 3.85, 4.7, 1.8,
         [[("Under Global, ", {"bold": True}), ("the average false-positive rate increases despite lower relative dispersion across devices.", {})]],
         size=20, color=NAVY)
    A.click("False-positive dispersion observation", A.fx(obs, "fade", dur=0.4))
    return sl, A


# ====================================================================== 13
def s13(ctx):
    sl, A = ctx.new("Scientific Contributions", "From training integrity to calibration integrity.")
    s = sl.shapes
    items = [("Identifying a post-training vulnerability",
              "Demonstrating how calibration contamination affects detection without changing the trained model."),
             ("Characterizing cross-device propagation",
              "Establishing how threshold-sharing policies influence the impact on compromised and uncompromised devices."),
             ("Revealing the role of cluster reassignment",
              "Showing how changes in group membership can alter the direction and magnitude of detection outcomes.")]
    for i, (h, b) in enumerate(items):
        y = 1.62 + i * 1.12
        if i:
            line(s, 0.6, y - 0.1, SW - 0.6, y - 0.1, RULE, 1.0)
        text(s, 0.6, y, 0.7, 0.9, str(i + 1), size=40, bold=True, color=NAVY, anchor="t")
        text(s, 1.45, y, 11.2, 1.1, [[(h, {"bold": True, "size": 23})], [(b, {"size": 16, "color": SLATE})]], color=NAVY, spacing=3, name=f"contribution_{i+1}")
    text(s, 0.6, 5.12, 12.1, 0.35, "Evidence: paired experiments, matched controls, multiple training seeds, uncertainty estimates and sensitivity analyses.", size=15, color=SLATE, name="evidence")
    imp = group(s, "implication")
    line(imp.shapes, 0.6, 5.65, SW - 0.6, 5.65, NAVY, 1.5)
    text(imp.shapes, 0.6, 5.7, 12.1, 0.7, "Security depends not only on model integrity, but also on calibration integrity and threshold-sharing decisions.", size=20, bold=True, color=NAVY, anchor="m")
    text(imp.shapes, 0.6, 6.45, 12.1, 0.3, "This study characterizes the vulnerability and motivates protecting calibration inputs; it does not propose a defense.", size=15, color=SLATE)
    A.click("Main implication", A.fx(imp, "fade", dur=0.4))
    return sl, A


# ====================================================================== 14
def s14(ctx):
    sl, A = ctx.new(None)
    s = sl.shapes
    t = sl.shapes.title
    t.left, t.top, t.width, t.height = Inches(0.9), Inches(2.15), Inches(SW - 1.8), Inches(0.9)
    tf = t.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    r = p.add_run()
    r.text = "Thank you for your attention."
    r.font.name = FONT; r.font.size = Pt(40); r.font.bold = True; r.font.color.rgb = rgb(NAVY)
    t.name = "Title"
    line(s, SW / 2 - 0.8, 3.3, SW / 2 + 0.8, 3.3, RULE, 2.0, name="closing_rule")
    text(s, 0.9, 3.6, SW - 1.8, 0.5, "Salaheddine Naslouby", size=24, bold=True, color=NAVY, align="c", name="presenter")
    text(s, 0.9, 4.15, SW - 1.8, 0.4, "naslouby.salahe@gmail.com", size=19, color=SLATE, align="c", name="email")
    text(s, 0.9, 4.62, SW - 1.8, 0.35, [[("Research artifact: ", {"color": SLATE}), ("doi.org/10.5281/zenodo.23299224", {"color": NAVY, "link": "https://doi.org/10.5281/zenodo.23299224"})]], size=16, align="c", name="artifact_link")
    pic(s, ASSETS / "qr/artifact_doi.png", (SW - 1.15) / 2, 5.2, w=1.15, name="qr_artifact_doi")
    lib_footer(sl, 14)
    return sl, A
