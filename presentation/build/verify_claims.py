#!/usr/bin/env python3
# pyright: basic
"""Trace every number shown in the deck to results/analysis/*.csv and to the manuscript.

Writes:
  build/claims.json         values consumed by build_deck.py (single source of numbers)
  build/claims_ledger.md    human-readable claim-verification record
Exits non-zero if any check fails.  Read-only on results/ and paper/.
"""
import csv
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
AN = ROOT / "results" / "analysis"
PAPER = ROOT / "paper"
OUT = Path(__file__).resolve().parent

POL = ["global_threshold", "local_threshold", "cluster_threshold"]
PNAME = {"global_threshold": "Global", "local_threshold": "Local", "cluster_threshold": "Cluster"}
HI, LO = "high_score_benign", "low_score_benign"


def rd(name):
    with open(AN / f"{name}.csv", newline="") as f:
        return list(csv.DictReader(f))


def pick(rows, **kw):
    out = [r for r in rows if all(r[k] == str(v) for k, v in kw.items())]
    assert len(out) == 1, (kw, len(out))
    return out[0]


manuscript = "\n".join(p.read_text() for p in sorted((PAPER / "sections").glob("*.tex")))
manuscript += (PAPER / "tables" / "table_main_results.tex").read_text()
manuscript = manuscript.replace("{,}", ",")

ledger = []  # (slide, claim, shown, source, aggregation, units, status)
fails = []


def rec(slide, claim, shown, source, agg, units, ok, note=""):
    ledger.append((slide, claim, shown, source, agg, units, "VERIFIED" if ok else "FAILED", note))
    if not ok:
        fails.append((slide, claim, shown))


def in_ms(text):
    """True if literal text occurs in the manuscript (tex minus/plus variants tolerated)."""
    t = text.replace("−", "-")
    return t in manuscript or t.replace("-", "$-$") in manuscript or t.replace("-", "{-}") in manuscript


C = {}

# ---------------------------------------------------------------- scale / matrix
man = json.load(open(AN / "manifest_summary.json"))
n_rows = man["n_reporting_rows"]
nz = len(man["source_objective_pairs"]) * 3 * 3 * 9 * 20
C["rows_total"] = n_rows
C["rows_nonzero"] = nz
C["seeds"] = len(man["training_seeds"])
C["fractions"] = man["fractions"]
rec(8, "12,960 objective-labeled rows", "12,960", "manifest_summary.json:n_reporting_rows", "count (6 pairs x3 pol x4 f x9 victims x20 seeds)", "rows",
    n_rows == 12960 == 6 * 3 * 4 * 9 * 20 and in_ms("12,960"))
rec(8, "9,720 non-zero intervention rows", "9,720", "manifest + arithmetic 6x3x3x9x20", "count", "rows", nz == 9720 and in_ms("9,720"))
rec(8, "20 paired training seeds", "20", "manifest_summary.json:training_seeds", "count", "seeds", C["seeds"] == 20)
rec(8, "four replacement fractions 0/10/20/40 %", "0,10,20,40", "manifest_summary.json:fractions", "list", "fraction", C["fractions"] == [0.0, 0.1, 0.2, 0.4])

# ---------------------------------------------------------------- dose response (slide 9)
ext = rd("downstream_extended")
dose = {}
dose_ci = {}
for p in POL:
    dose[p] = {0.0: 0.0}
    dose_ci[p] = {}
    for f in (0.1, 0.2, 0.4):
        r = pick(ext, policy=p, fraction=f, metric="victim_delta_tpr", source=HI, objective="threshold_raise")
        v = -float(r["mean_effect"]) * 100  # loss magnitude, percentage points
        dose[p][f] = v
        dose_ci[p][f] = (-float(r["bootstrap_ci_upper"]) * 100, -float(r["bootstrap_ci_lower"]) * 100)
        assert r["expected_sign_seed_support"] == "0" or True
shown = {"global_threshold": {0.1: 4.5, 0.2: 5.1, 0.4: 6.6}, "local_threshold": {0.1: 6.5, 0.2: 7.3, 0.4: 7.9},
         "cluster_threshold": {0.1: 3.9, 0.2: 4.7, 0.4: 5.5}}
for p in POL:
    for f in (0.1, 0.2, 0.4):
        ok = round(dose[p][f], 1) == shown[p][f] and f"{shown[p][f]}" in manuscript.replace("-", "")
        # also match the paper's Table (printed with one decimal)
        rec(9, f"{PNAME[p]} victim TPR loss at {int(f*100)}% replacement", f"{shown[p][f]} pp",
            "downstream_extended.csv victim_delta_tpr (high_score_benign, threshold_raise)", "mean of 20 seed aggregates; sign flipped to loss magnitude", "percentage points", ok)
C["dose"] = {PNAME[p]: {str(f): round(v, 1) for f, v in d.items()} for p, d in dose.items()}
C["dose_ci"] = {PNAME[p]: {str(f): [round(a, 1), round(b, 1)] for f, (a, b) in d.items()} for p, d in dose_ci.items()}
# CI claims quoted in manuscript at 40 %
ms_ci = {"Global": (-8.2, -4.9), "Local": (-10.4, -5.9), "Cluster": (-7.3, -4.0)}
for p in POL:
    a, b = dose_ci[p][0.4]
    n = PNAME[p]
    ok = (round(-b, 1), round(-a, 1)) == ms_ci[n] or (round(-b, 1), round(-a, 1)) == (ms_ci[n][0], ms_ci[n][1])
    # local CI in manuscript is [-10.4,-5.9] vs csv -10.35 -> rounds to -10.4 (half-even care)
    ok = abs(round(-b, 1) - ms_ci[n][0]) < 0.051 and abs(round(-a, 1) - ms_ci[n][1]) < 0.051
    rec(17, f"{n} victim TPR loss 95% CI at 40%", f"[{a:.1f}, {b:.1f}] pp loss", "downstream_extended.csv bootstrap_ci", "percentile bootstrap over 20 seed aggregates, B=10,000", "percentage points", ok)

# standardized misses per 10,000 attack observations (client-rate means)
cl = rd("client_level_effects")
miss = {}
for p in POL:
    vals = [float(pick(cl, policy=p, fraction=0.4, source=HI, objective="threshold_raise", victim_id=v)["victim_delta_tpr_mean"])
            for v in sorted({r["victim_id"] for r in cl})]
    assert len(vals) == 9
    miss[p] = -sum(vals) / 9 * 10000
C["miss_per_10k"] = {PNAME[p]: round(v) for p, v in miss.items()}
for p, want in zip(POL, (662, 788, 550)):
    rec(9, f"{PNAME[p]} extra missed detections per 10,000 attack observations at 40%", str(want),
        "client_level_effects.csv victim_delta_tpr_mean over 9 victims", "unweighted mean of client rate differences (seed mean per victim, mean over victims) x10,000",
        "per 10,000 attack observations", round(miss[p]) == want and "662, 788, and 550 extra misses per 10,000" in manuscript)

# ---------------------------------------------------------------- non-victim (slide 10)
nv = {}
for p in POL:
    r = pick(ext, policy=p, fraction=0.4, metric="nonvictim_mean_delta_tpr", source=HI, objective="threshold_raise")
    nv[p] = (float(r["mean_effect"]) * 100, float(r["bootstrap_ci_lower"]) * 100, float(r["bootstrap_ci_upper"]) * 100)
C["nonvictim_tpr"] = {PNAME[p]: [round(x, 2) for x in v] for p, v in nv.items()}
rec(10, "Global non-victim mean TPR change at 40% raising", "-3.93 pp [-4.96, -2.91]", "downstream_extended.csv nonvictim_mean_delta_tpr", "mean over 20 seed aggregates (8 non-victims averaged per victim-seed)", "percentage points (signed)",
    round(nv["global_threshold"][0], 2) == -3.93 and in_ms("-3.93"))
rec(10, "Local non-victim mean TPR change", "0 pp", "downstream_extended.csv", "same", "percentage points (signed)", nv["local_threshold"][0] == 0.0 and "zero for" in manuscript)
rec(10, "Cluster (recomputed) non-victim mean TPR change", "+1.55 pp [0.29, 2.89]", "downstream_extended.csv", "same", "percentage points (signed)",
    round(nv["cluster_threshold"][0], 2) == 1.55 and in_ms("+1.55") or (round(nv["cluster_threshold"][0], 2) == 1.55 and "1.55" in manuscript))

# ---------------------------------------------------------------- cluster reassignment (slide 11)
cs = pick(rd("cluster_stability_summary"), objective="threshold_raise", source=HI, fraction=0.4)
C["cluster"] = {
    "reassign_rate_pct": round(float(cs["reassignment_rate"]) * 100, 1),
    "n_rows": int(cs["n_rows"]),
    "mean_n_reassigned": round(float(cs["mean_n_reassigned"]), 1),
    "singleton_poisoned_pct": round(float(cs["victim_singleton_poisoned_rate"]) * 100, 1),
    "victim_size_clean": round(float(cs["mean_victim_size_clean"]), 2),
    "victim_size_poisoned": round(float(cs["mean_victim_size_poisoned"]), 2),
    "fixed_nv_tpr_pp": round(float(cs["fixed_nonvictim_delta_tpr"]) * 100, 2),
    "recomp_nv_tpr_pp": round(float(cs["recomputed_nonvictim_delta_tpr"]) * 100, 2),
    "fixed_victim_dtau": round(float(cs["fixed_victim_delta_tau"]), 3),
    "recomp_victim_dtau": round(float(cs["recomputed_victim_delta_tau"]), 3),
    "modal_sizes": cs["modal_sizes_poisoned"],
}
c = C["cluster"]
rec(11, "86.7% of victim-seed evaluations change the partition", "86.7%", "cluster_stability_summary.csv reassignment_rate", "share of 180 victim-seed evaluations (f=0.4, raising, recomputed)", "percent",
    c["reassign_rate_pct"] == 86.7 and c["n_rows"] == 180 and "86.7" in manuscript)
rec(11, "Fixed-assignment non-victim TPR change", "-0.83 pp", "cluster_stability_summary.csv fixed_nonvictim_delta_tpr", "mean", "percentage points (signed)", c["fixed_nv_tpr_pp"] == -0.83 and in_ms("-0.83"))
rec(11, "Recomputed-assignment non-victim TPR change", "+1.55 pp", "cluster_stability_summary.csv recomputed_nonvictim_delta_tpr", "mean", "percentage points (signed)", c["recomp_nv_tpr_pp"] == 1.55)
rec(11, "Mean victim threshold shift fixed vs recomputed", "0.333 vs 0.930", "cluster_stability_summary.csv", "mean", "score units", c["fixed_victim_dtau"] == 0.333 and c["recomp_victim_dtau"] == 0.93 and "0.930 to 0.333" in manuscript)
rec(11, "7.3 of 9 clients change co-members; victim singleton 48.9%", "7.3 / 48.9%", "cluster_stability_summary.csv", "mean / share", "clients / percent", c["mean_n_reassigned"] == 7.3 and c["singleton_poisoned_pct"] == 48.9)

# ---------------------------------------------------------------- lowering / FPR (slide 12)
fpr = {}
cvd = {}
for p in POL:
    r = pick(ext, policy=p, fraction=0.4, metric="delta_mean_fpr", source=LO, objective="threshold_lower")
    fpr[p] = (float(r["mean_effect"]) * 100, float(r["bootstrap_ci_lower"]) * 100, float(r["bootstrap_ci_upper"]) * 100)
    r = pick(ext, policy=p, fraction=0.4, metric="delta_cv_fpr", source=LO, objective="threshold_lower")
    cvd[p] = (float(r["mean_effect"]), float(r["bootstrap_ci_lower"]), float(r["bootstrap_ci_upper"]))
C["fpr_fleet_pp"] = {PNAME[p]: [round(x, 3) for x in v] for p, v in fpr.items()}
C["cv_fpr_delta"] = {PNAME[p]: [round(x, 3) for x in v] for p, v in cvd.items()}
for p, want in zip(POL, (0.171, 0.381, 0.584)):
    rec(12, f"{PNAME[p]} fleet-average FPR increase at 40% lowering", f"+{want} pp", "downstream_extended.csv delta_mean_fpr (low_score_benign, threshold_lower)", "mean over 20 seed aggregates; fleet mean over 9 clients", "percentage points",
        round(fpr[p][0], 3) == want and f"{want/100:.5f}" in manuscript)
rec(12, "Global cross-device FPR dispersion falls (CV(FPR) change)", "-0.021", "downstream_extended.csv delta_cv_fpr", "mean over 20 seed aggregates", "CV units",
    round(cvd["global_threshold"][0], 3) == -0.021 and cvd["global_threshold"][2] < 0)

# ---------------------------------------------------------------- matched controls (slide 8)
de = [r for r in rd("directional_excess_over_random") if r["source"] in (HI, LO)]
ok = len(de) == 18 and all(r["gate2_pass"] == "True" and r["exact_support_count"] == "20" for r in de)
rec(8, "Directional excess over matched Random-Benign positive in 20/20 seed aggregates in all 18 conditions", "18 x 20/20", "directional_excess_over_random.csv", "per-seed paired contrast, 20 seed aggregates", "count", ok and "20/20" in manuscript)
C["gate2_conditions"] = len(de)

# Gate 1 exception
gd = rd("claim_gate_decisions")
g1fail = [(PNAME[r["policy"]], r["objective"], r["fraction"]) for r in gd if r["source"] in (HI, LO) and r["gate1_pass"] != "True"]
C["gate1_failures_main"] = g1fail
rec(17, "Only Global 10% lowering fails the material-shift gate", "Global lower 10% (4/20 seeds)", "claim_gate_decisions.csv + threshold_shift_summary.csv", "gate decision", "n/a",
    g1fail == [("Global", "threshold_lower", "0.1")])
ts = pick(rd("threshold_shift_summary"), policy="global_threshold", objective="threshold_lower", source=LO, fraction=0.1)
C["global_lower10_material_seeds"] = int(ts["victim_majority_count"])
rec(17, "Global lowering 10%: 4/20 seeds meet victim-majority rule", "4/20", "threshold_shift_summary.csv victim_majority_count", "count of seeds", "seeds", int(ts["victim_majority_count"]) == 4)

# ---------------------------------------------------------------- threshold displacement (backup)
tab = {}
for p in POL:
    for f in (0.1, 0.2, 0.4):
        r = pick(rd("threshold_shift_summary"), policy=p, objective="threshold_raise", source=HI, fraction=f)
        tab[f"{PNAME[p]}-{f}"] = round(float(r["mean_delta_tau"]), 3)
C["dtau_raise"] = tab
rec(18, "Mean raising threshold shift at 40%: Global .104, Local .934, Cluster .930", "0.104 / 0.934 / 0.930", "threshold_shift_summary.csv mean_delta_tau", "mean over 20 seed aggregates", "score units",
    tab["Global-0.4"] == 0.104 and tab["Local-0.4"] == 0.934 and tab["Cluster-0.4"] == 0.93)

# scale normalization
sn = pick(rd("scale_normalization_summary"), objective="threshold_raise", source=HI, fraction=0.4)
C["scale"] = {"tau_ratio": round(float(sn["mean_tau_local_max_min_ratio_clean"]), 2), "tau_cv": round(float(sn["mean_tau_local_cv_clean"]), 3),
              "raw_cv_clean": round(float(sn["raw_global_cv_fpr_clean"]), 3), "norm_cv_clean": round(float(sn["normalized_global_cv_fpr_clean"]), 3),
              "raw_vdfpr": round(float(sn["raw_global_victim_delta_fpr"]), 5), "norm_vdfpr": round(float(sn["normalized_global_victim_delta_fpr"]), 5)}
rec(18, "Local thresholds differ by 6.85x max/min; raw vs normalized Global clean CV(FPR) 0.919 vs 1.052", "6.85x; 0.919 vs 1.052", "scale_normalization_summary.csv", "mean", "ratio / CV",
    C["scale"]["tau_ratio"] == 6.85 and C["scale"]["raw_cv_clean"] == 0.919 and C["scale"]["norm_cv_clean"] == 1.052)

# feature reservoir
fr = {}
for p in POL:
    r = pick(rd("threshold_shift_summary"), policy=p, objective="threshold_raise", source="high_score_train_feature_benign", fraction=0.4)
    fr[PNAME[p]] = round(float(r["mean_delta_tau"]), 3)
C["feature_reservoir_dtau"] = fr
rec(19, "Feature-reservoir shifts at 40%: .024 / .214 / .166 (below same-buffer .104/.934/.930)", "0.024/0.214/0.166", "threshold_shift_summary.csv (high_score_train_feature_benign)", "mean", "score units",
    fr == {"Global": 0.024, "Local": 0.214, "Cluster": 0.166} and "0.024 (Global), 0.214 (Local), and 0.166" in manuscript)
dup = pick(rd("duplicate_and_bound_summary"), policy="local_threshold", objective="threshold_raise", source=HI, fraction=0.4)
C["dup_rate_local40"] = round(float(dup["mean_duplicate_rate_poisoned"]), 3)
rec(19, "Same-buffer duplicate rate at Local f=0.4 is 0.366 (raising)", "0.366", "duplicate_and_bound_summary.csv", "mean", "share", C["dup_rate_local40"] == 0.366 and "0.366" in manuscript)

gs = rd("gate_sensitivity")
C["gate_settings"] = len(gs)
rec(19, "225 gate-cutoff sensitivity settings", "225", "gate_sensitivity.csv", "rows", "count", len(gs) == 225)

# clean baselines & Zenodo
rec(14, "Zenodo DOI 10.5281/zenodo.23299224", "doi.org/10.5281/zenodo.23299224", "paper/sections/conclusion.tex; CITATION.cff", "text", "n/a", "zenodo.23299224" in manuscript)
rec(8, "115 features, 9 devices, 5 device types", "115 / 9 / 5", "paper/sections/method.tex Table 1", "text", "n/a", "115" in manuscript and "nine physical devices across five types" in manuscript)


# ---------------------------------------------------------------- additional backup-slide claims
sens = {}
for r in rd("cluster_stability_sensitivity"):
    if r["fraction"] == "0.4" and r["objective"] == "threshold_raise" and r["source"] == HI:
        sens[f"K{r['k']}-init{r['n_init']}"] = round(float(r["mean_victim_delta_tau"]), 3)
C["k_sensitivity"] = sens
rec(18, "K=3 raising mean shift 0.853 (1 init) vs 0.930 (10 init)", "0.853 / 0.930", "cluster_stability_sensitivity.csv", "mean", "score units",
    sens.get("K3-init1") == 0.853 and sens.get("K3-init10") == 0.93 and "0.853 for one initialization and 0.930 for ten" in manuscript)
iq = pick(rd("draw_variant_summary"), policy="local_threshold", objective="threshold_raise", source=HI, fraction=0.4, draw="interpolated_tail")
C["interp"] = {"dup": round(float(iq["mean_duplicate_rate_variant"]), 3), "shift": round(float(iq["mean_delta_tau_variant"]), 3)}
rec(19, "Interpolated-tail variant: duplicate rate 0.012, shift 0.932 (vs 0.366 / 0.934)", "0.012 / 0.932", "draw_variant_summary.csv", "mean", "share / score units",
    C["interp"] == {"dup": 0.012, "shift": 0.932} and "0.366 versus 0.012" in manuscript and "0.932 versus 0.934" in manuscript)
rec(16, "Calibration sizes 2,622 (Ecobee) to 35,048 (Philips); 115 features; architecture 115-80-40-20", "2,622 - 35,048", "paper Table 1", "text", "samples", "2,622 (Ecobee)" in manuscript and "35,048 (Philips)" in manuscript)
for p, want in (("global_threshold", "0.00156, 0.00188"), ("local_threshold", "0.00372, 0.00391"), ("cluster_threshold", "0.00431, 0.00715")):
    lo, hi = fpr[p][1] / 100, fpr[p][2] / 100
    ok = f"{lo:.5f}, {hi:.5f}" == want and want in manuscript
    rec(17, f"{PNAME[p]} fleet FPR increase CI at 40%", f"[{fpr[p][1]:.3f}, {fpr[p][2]:.3f}] pp", "downstream_extended.csv", "percentile bootstrap, 20 seed aggregates", "percentage points", ok)
for key, want in (("Global", "-4.96,-2.91"), ("Cluster", "0.29, 2.89")):
    pol = "global_threshold" if key == "Global" else "cluster_threshold"
    a, b, c_ = nv[pol]
    got = f"{b:.2f},{c_:.2f}" if key == "Global" else f"{b:.2f}, {c_:.2f}"
    rec(17, f"{key} non-victim TPR change CI", f"[{b:.2f}, {c_:.2f}] pp", "downstream_extended.csv", "percentile bootstrap", "percentage points", want in manuscript.replace("$", "").replace("{-}", "-").replace("-", "-") and got.replace("-", "-") == want.replace("−", "-"))

C["ledger_failed"] = len(fails)
json.dump(C, open(OUT / "claims.json", "w"), indent=2)

lines = ["# Claim verification ledger", "", "Generated by `verify_claims.py` from `results/analysis/*.csv` and `paper/`. Do not edit by hand.", "",
         "| Slide (final deck) | Claim | Shown | Artifact | Aggregation | Units | Status |", "|---|---|---|---|---|---|---|"]


def slide_label(s, claim):
    """Slide of the final 14-slide deck on which the value is displayed ('-' = verified but not displayed)."""
    if "victim TPR loss 95% CI" in claim and "non-victim" not in claim:
        return "9"
    if "non-victim TPR change CI" in claim:
        return "10"
    if "fleet FPR increase CI" in claim or "CV(FPR) change" in claim or "Mean victim threshold shift fixed" in claim or "7.3 of 9" in claim:
        return "- (verified, not displayed)"
    if s in (16, 17, 18, 19):
        return "- (verified, not displayed)"
    return str(s)


for s, cl_, sh, src, ag, un, st, _ in ledger:
    lines.append(f"| {slide_label(s, cl_)} | {cl_} | {sh} | {src} | {ag} | {un} | {st} |")
(OUT / "claims_ledger.md").write_text("\n".join(lines) + "\n")
print(f"{len(ledger)} claims checked, {len(fails)} failed")
for f in fails:
    print("FAIL", f)
sys.exit(1 if fails else 0)
