# pyright: basic
"""Speaker notes: natural spoken script, one authoritative source for the notes deck and the audits.

Each slide: a list of blocks.  Blocks:
  ("p", "spoken paragraph")
  ("click", "what appears")      -> must match the Nth animation click of the slide
"""
import re
from pptx.util import Pt
from pptx.dml.color import RGBColor

SCRIPT = {
    1: [
        ("p", "Good morning, everyone."),
        ("p", "My name is Salaheddine Naslouby."),
        ("p", "Today, I will present our research on calibration poisoning in federated IoT anomaly detection."),
        ("p", "In this study, we look at how a single compromised device can affect a detection system, even after the model has been trained."),
    ],
    2: [
        ("p", "First, let's briefly look at how federated learning works."),
        ("p", "The idea is to allow several devices to train a shared model without sharing their raw data. Each device trains the model using its own data."),
        ("click", "Local model updates"),
        ("p", "The devices then send their model updates to a central server."),
        ("click", "Aggregated model"),
        ("p", "The server combines these updates and sends the shared model back to the devices."),
        ("p", "In our case, this model is used to detect unusual network traffic."),
    ],
    3: [
        ("p", "To detect unusual traffic, we use a type of model called an autoencoder."),
        ("p", "The model is trained on normal network traffic. It learns to reconstruct its input."),
        ("p", "As we can see here, normal traffic usually produces a small reconstruction error."),
        ("click", "Unusual traffic panel"),
        ("p", "With unusual traffic, the error is often larger."),
        ("p", "We use this error as an anomaly score. A higher score means that the traffic is more unusual, but not necessarily malicious."),
    ],
    4: [
        ("p", "Now that we have an anomaly score, how do we decide when to raise an alarm?"),
        ("p", "For this, we need a threshold."),
        ("click", "Alarm threshold"),
        ("p", "Each device calculates its initial threshold using normal calibration scores. Around ninety-five percent of these scores are at or below the threshold."),
        ("p", "During detection, any score above the deployed threshold is considered anomalous."),
        ("click", "Calibration stage and research question"),
        ("p", "An important point here is that calibration happens after training."),
        ("p", "The training defenses that we reviewed do not address these calibration inputs."),
        ("p", "This leads us to our main research question."),
        ("p", "Can a well-trained model still become vulnerable through its calibration stage?"),
    ],
    5: [
        ("p", "To answer this question, we consider three different ways of sharing thresholds."),
        ("p", "In all three cases, we use exactly the same trained model."),
        ("p", "The first policy is Global. We calculate the average of the individual thresholds, and all nine devices use that same threshold."),
        ("click", "Local policy"),
        ("p", "The second policy is Local. Here, each device keeps its own threshold."),
        ("click", "Cluster policy"),
        ("p", "The third policy is Cluster. We divide the devices into three groups based on the statistical properties of their calibration scores. Each group shares a threshold."),
        ("p", "This allows us to study how different sharing policies affect the impact of calibration poisoning."),
    ],
    6: [
        ("p", "So, how does calibration poisoning work?"),
        ("p", "Once the model has been trained, we consider one compromised device at a time."),
        ("p", "We replace some of its normal calibration scores with selected scores from the same device's normal traffic. We then calculate the threshold again."),
        ("p", "The trained model and the test scores remain unchanged."),
        ("click", "Threshold raising"),
        ("p", "If we raise the threshold, some attacks that were previously detected may now go unnoticed."),
        ("click", "Threshold lowering"),
        ("p", "If we lower the threshold, more normal traffic may trigger false alarms."),
        ("p", "Our experiments focus on the calibration scores themselves. We do not demonstrate an attack through actual network traffic."),
    ],
    7: [
        ("p", "For our experiments, we use the N-BaIoT dataset."),
        ("p", "It contains recorded network traffic from nine real IoT devices, including cameras, doorbells, a thermostat and a baby monitor."),
        ("p", "Each device represents one client in our federated system."),
        ("p", "Each record contains one hundred and fifteen traffic features. The dataset includes normal traffic and traffic from two botnets: Mirai and BASHLITE."),
        ("p", "We use existing traffic recordings, rather than a new hardware deployment."),
    ],
    8: [
        ("p", "Our experimental setup is designed to isolate the effect of calibration poisoning."),
        ("p", "For each training seed, we train a model and keep it fixed."),
        ("p", "We then compare clean and contaminated calibration, using exactly the same model and test scores."),
        ("p", "We evaluate three policies, four replacement levels and twenty training seeds. Each of the nine devices is compromised in turn."),
        ("click", "Matched-control finding"),
        ("p", "We also compare targeted score replacement with random replacement, using the same number of scores."),
        ("p", "In all eighteen main conditions with non-zero replacement, targeted replacement produced a larger threshold change in the expected direction."),
        ("p", "This result was consistent across all twenty seed averages."),
    ],
    9: [
        ("p", "Let's now look at the results, starting with the compromised device."),
        ("p", "The detection rate is the share of attack observations that are correctly detected."),
        ("p", "As we replace more calibration scores, the detection rate drops under all three policies."),
        ("p", "At forty percent replacement, the loss ranges from about five and a half to eight percentage points."),
        ("p", "The Local policy shows the largest loss on the compromised device."),
        ("click", "Practical interpretation"),
        ("p", "To better understand these numbers, imagine ten thousand attack observations."),
        ("p", "Depending on the policy, the average loss represents roughly five hundred and fifty to eight hundred additional missed detections."),
        ("p", "And all of this happens without changing the trained model."),
    ],
    10: [
        ("p", "But what happens to the other eight devices?"),
        ("p", "Here, we look at forty percent replacement, which raises the threshold."),
        ("p", "With Global, their average detection rate drops by almost four percentage points. This is because every device uses the same threshold."),
        ("click", "Local policy"),
        ("p", "With Local, the other devices are not affected, since each device keeps its own threshold."),
        ("click", "Cluster policy"),
        ("p", "With Cluster, we see a different result."),
        ("p", "The average detection rate increases slightly. However, this does not mean that every device benefits."),
        ("p", "Some devices perform better, while others perform worse."),
        ("p", "To understand why, we need to look at how the groups change."),
    ],
    11: [
        ("p", "Here, we can see a schematic example of how the devices are grouped before calibration poisoning."),
        ("click", "Recomputed groups and comparison"),
        ("p", "After poisoning, the calibration scores change, and the devices may move from one group to another."),
        ("p", "At forty percent replacement, the groups changed in nearly eighty-seven percent of the evaluations."),
        ("p", "When we keep the original groups fixed, the average detection rate on the other devices drops."),
        ("p", "But when we form the groups again using the new calibration scores, the average detection rate increases instead."),
        ("p", "This shows that changes in group membership play an important role in the results."),
    ],
    12: [
        ("p", "So far, we have looked at missed attacks. Now, let's look at false alarms."),
        ("p", "When the threshold is lowered, more normal traffic may be incorrectly detected as unusual."),
        ("p", "As we can see, the average false-positive rate across all nine devices increases under all three policies."),
        ("p", "The largest increase is observed with Cluster."),
        ("click", "Dispersion observation"),
        ("p", "With Global, the false-positive rates show less relative variation across devices, but the average still increases."),
        ("p", "In other words, less variation does not necessarily mean fewer false alarms."),
    ],
    13: [
        ("p", "To summarize, our study provides three main contributions."),
        ("p", "First, we show that a detection system can remain vulnerable even after its model has been trained."),
        ("p", "Second, we show that the impact of a single compromised device depends on how thresholds are shared."),
        ("p", "Third, we show how changes in group membership can affect the results on other devices."),
        ("p", "These findings are supported by repeated experiments, comparisons with random replacement and additional validation."),
        ("click", "Main implication"),
        ("p", "The main message is simple."),
        ("p", "Protecting the trained model is not enough. We also need to protect the calibration process and consider how thresholds are shared."),
    ],
    14: [
        ("p", "Thank you very much for your attention."),
        ("p", "I would be happy to answer any questions."),
    ],
}


def words(s):
    return len(re.findall(r"[A-Za-z0-9'’\-]+", s))


def slide_stats(n):
    blocks = SCRIPT[n]
    w = sum(words(b[1]) for b in blocks if b[0] == "p")
    c = sum(1 for b in blocks if b[0] == "click")
    p = sum(1 for b in blocks if b[0] == "p")
    return w, c, p


def estimate(wpm, click_s=2.0, para_pause_s=0.8, slide_s=1.0):
    rows, tot = [], 0.0
    for n in range(1, 15):
        w, c, p = slide_stats(n)
        t = w / wpm * 60 + c * click_s + p * para_pause_s + slide_s
        rows.append((n, w, c, p, t))
        tot += t
    return rows, tot


def render(n):
    blocks = SCRIPT[n]
    lines = []
    k = 0
    for b in blocks:
        if b[0] == "click":
            k += 1
            lines.append(("click", f"[CLICK {k} — {b[1]}]"))
        else:
            lines.append(("say", b[1]))
        lines.append(("", ""))
    return lines[:-1]


def set_notes(slide, lines):
    tf = slide.notes_slide.notes_text_frame
    tf.text = ""
    first = True
    for kind, txt in lines:
        p = tf.paragraphs[0] if first else tf.add_paragraph()
        first = False
        if not txt:
            continue
        r = p.add_run()
        r.text = txt
        if kind == "say":
            r.font.size = Pt(20)
        elif kind == "click":
            r.font.size = Pt(16); r.font.bold = True
            r.font.color.rgb = RGBColor(0xC2, 0x60, 0x3F)


def attach(prs, ctx):
    for n in range(1, 15):
        clicks_script = sum(1 for b in SCRIPT[n] if b[0] == "click")
        clicks_anim = len(ctx.anims[n - 1].clicks)
        assert clicks_script == clicks_anim, f"slide {n}: notes have {clicks_script} clicks, animation has {clicks_anim}"
        set_notes(prs.slides[n - 1], render(n))
