"""Recompute numbers in final_report.qmd from committed result files.

Run from anywhere: python report/check_numbers.py
Uses only the standard library. Exits non-zero on any mismatch. The supplement (supplement.qmd) is
submitted separately and is not in the repository. If it sits beside the paper its text is checked too;
otherwise values that the paper does not state are recomputed and counted at the end.
"""

import csv
import json
import re
import sys

sys.stdout.reconfigure(encoding="utf-8")
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PUB = ROOT / "results" / "published"
PAPER = (ROOT / "report" / "final_report.qmd").read_text(encoding="utf-8")
SUPP_PATH = ROOT / "report" / "supplement.qmd"
SUPP = SUPP_PATH.read_text(encoding="utf-8") if SUPP_PATH.exists() else ""
QMD = SUPP + PAPER  # a number must appear in at least one of the two

failures = []
count = 0
unstated = set()


def rows(path):
    with open(ROOT / path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def load(path):
    return json.loads((ROOT / path).read_text(encoding="utf-8"))


def check(label, ok, detail=""):
    global count
    count += 1
    if not ok:
        failures.append(f"{label}: {detail}")


def stated(text):
    """`text` is in the paper or the supplement. Values missing from the paper are counted at the end."""
    if text not in PAPER:
        unstated.add(text)
    return text in QMD or not SUPP


def quoted(label, computed, text):
    """`computed` formats to `text`, and `text` appears in the paper or the supplement."""
    check(label, computed == text and stated(text), f"computed {computed!r}, expected {text!r}")


def signed(x, d=3):
    s = f"{x:.{d}f}"
    return s.replace("-", "−")


# --- RQ1 ---------------------------------------------------------------
s = load("results/published/rq1/summary.json")
check("rq1 cases", s["cases"] == 624 and s["h12_misses"] == 0 and s["d2_misses"] == 5, s)
check("rq1 new routes", s["new_route_cases"] == s["new_route_crossed"] == 156, s)
check("rq1 identity", f"{s['max_identity_residual']:.1e}" == "8.9e-16", s["max_identity_residual"])
land = rows("results/published/rq1/landing.csv")
miss = [(r["size"], r["case"]) for r in land if r["d2_landed"] != r["trials"]]
check("rq1 D2 misses are 6x6 b_param", miss == [("6x6", "b_param")], miss)
sens = rows("results/published/rq1/sensitivity.csv")
b = [int(r["h12_landed"]) for r in sens if r["case"].startswith("b_") and float(r["c"]) in (3, 5)]
check("rq1 reweighting lands 0 at c=3,5", b and not any(b), b)

planted = {"Pure sharpening": ("a_per", "a_seq"), "Compounded sharpening": ("ap_per", "ap_seq"),
           "Reweighting": ("b_param", "b_direct"), "Capability": ("c_param", "c_direct")}
for name, cases in planted.items():
    cells = [sum(int(r["h12_landed"]) for r in sens if r["case"] in cases and float(r["c"]) == c) for c in (0.5, 1, 3, 5)]
    line = f"| {name} | " + " | ".join(map(str, cells)) + " |"
    check(f"rq1 threshold table {name}", line in PAPER, line)

landed = {}
for r in land:
    for rule in ("h12", "d2"):
        landed[r["case"], rule] = landed.get((r["case"], rule), 0) + int(r[f"{rule}_landed"])
for name, cases, n in (("nothing crosses", ("a_per", "a_seq"), 156), ("a solution crosses", ("ap_per", "ap_seq"), 156),
                       ("raised, by logits", ("b_param",), 78), ("raised, directly", ("b_direct",), 78),
                       ("raised, either way", ("c_param", "c_direct"), 156)):
    cells = " | ".join(f"{sum(landed[c, rule] for c in cases)} of {n}" for rule in ("h12", "d2"))
    line = next((x for x in QMD.splitlines() if name in x), None)
    check(f"rq1 table {name}", stated(cells) and (line is None or line.endswith(f"| {cells} |")), cells)
missed = [float(r["delta_cap"]) for r in rows("results/published/rq1/trials.csv") if r["d2_label"] != r["expected"]]
quoted("rq1 D2 miss gains", f"{min(missed):.3f} to {max(missed):.3f}", "0.011 to 0.017")
at5 = {c: sum(int(r["h12_landed"]) for r in sens if r["case"] == c and float(r["c"]) == 5) for c in ("a_per", "a_seq")}
quoted("rq1 sharpening at c=5", f"{at5['a_per']} of 78 cases tempered per step and {at5['a_seq']} of 78",
       "47 of 78 cases tempered per step and 64 of 78")
check("rq1 capability at every c", all(r["h12_landed"] == r["trials"] for r in sens if r["case"].startswith("c_")), "")

# --- RQ2 ---------------------------------------------------------------
arm_a = {float(r["q0_target"]): int(r["updates"]) for r in rows("results/published/rq2/tables/arm_a.csv")
         if float(r["lr"]) == 1.0}
for q, text in ((1e-2, "63"), (1e-4, "2,358"), (1e-6, "148,409")):
    quoted(f"rq2 updates at {q}", f"{arm_a[q]:,}", text)
robust = rows("results/published/rq2/tables/robust.csv")
r1 = {r["draw"]: float(r["fitted_slope_of_draw"]) for r in robust if r["condition"] == "R1"}
r2 = {float(r["fitted_slope_of_draw"]) for r in robust if r["condition"] == "R2"}
check("rq2 R1 draws", len(r1) == 20, len(r1))
check("rq2 R1 slope range", (f"{min(r1.values()):.3f}", f"{max(r1.values()):.3f}") == ("-0.855", "-0.846"), r1)
check("rq2 R2 slope", [f"{x:.3f}" for x in r2] == ["-0.874"], r2)
arm_b = [r for r in rows("results/published/rq2/tables/arm_b.csv") if float(r["lr"]) == 1.0]
frac = {(r["world"], float(r["ratio"])): float(r["fraction_crossing_primary"]) for r in arm_b}
check("rq2 W2 fractions", (frac["W2", 0.5], frac["W2", 0.01]) == (0.25, 0.10), frac)
check("rq2 disjoint none cross", all(frac[w, x] == 0 for w in ("W1", "W3") for x in (0.5, 0.1, 0.01)), frac)
sampled = [r for r in rows("results/published/rq2/tables/sampled.csv")
           if r["arm"] == "A" and float(r["q0_target"]) == 1e-4][0]
check("rq2 sampled", (sampled["crossed"], float(sampled["median_updates"]),
                      float(sampled["median_episodes"])) == ("20", 4395, 140640), sampled)

# --- RQ3 tabular -------------------------------------------------------
cross = {(r["arm"], r["layout"], r["level"]): int(r["seeds_crossing"])
         for r in rows("results/published/rq3_phase1/report/tables/crossings.csv")
         if r["step"] == "400" and r["n"] == "64" and float(r["c"]) == 1}
for arm, want in (("rloo", (0, 0)), ("entropy_low", (0, 0)), ("entropy_high", (1, 1)), ("teacher", (20, 20))):
    got = (cross[arm, "D0", "unseen"], cross[arm, "D0", "seen"])
    check(f"rq3p1 {arm}", got == want, got)
high = {k: v for k, v in cross.items() if k[0] == "entropy_high"}
check("rq3p1 3 of 120 lasting", sum(high.values()) == 3 and len(high) == 6, high)
check("rq3p1 teacher everywhere", all(v == 20 for k, v in cross.items() if k[0] == "teacher"), cross)
mech = rows("results/published/rq3_phase1/report/tables/mechanism.csv")
check("rq3p1 no crossing without a sample",
      all(int(r["crossing_without_rare_sample"]) == 0 for r in mech), "")

index = load("results/published/rq3_phase1/index.json")
never = {0: 0, 1: 0}  # prompt 0 is D0 unseen, prompt 1 is D0 seen
seen_runs = 0
for run in index["runs"]:
    if run["arm"] != "rloo":
        continue
    seen_runs += 1
    log = load("results/published/rq3_phase1/" + run["files"]["training"])
    for pid in never:
        counts = [v["400"] for v in log["prompts"][str(pid)]["route_samples_by_checkpoint"].values()]
        never[pid] += (sum(counts) - max(counts)) == 0
check("rq3p1 never-sampled seeds", seen_runs == 20 and never == {0: 20, 1: 14}, (seen_runs, never))

# --- RQ3 sequence task -------------------------------------------------
main = {(r["arm"], r["factors"].split("=")[1], r["group"], r["metric"]): r
        for r in rows("results/published/experiment_main/tables/main.csv")}
table = {"RLOO": "rloo", "GRPO-style": "grpo", "RLOO + entropy": "rl_entropy",
         "Supervised (SFT)": "sft", "Hints, length 1": "hints_h1",
         "Hints, length 3": "hints_h3", "SFT then RLOO": "sft_then_rl"}
for name, arm in table.items():
    cells = [signed(float(main[arm, k, g, "delta_cap"]["mean"]))
             for g in ("hard_train", "hard_heldout") for k in "024"]
    line = f"| {name} | " + " | ".join(cells) + " |"
    check(f"table seq {arm}", stated(line), line)


def m(arm, k, group, metric="j1"):
    return float(main[arm, k, group, metric]["mean"])


quoted("seq easy base", f"{m('none', '0', 'easy_train'):.3f}", "0.274")
quoted("seq easy sft", f"{m('sft', '0', 'easy_train'):.3f}", "0.030")
quoted("seq easy sft_then_rl", f"{m('sft_then_rl', '0', 'easy_train'):.3f}", "0.911")
quoted("seq heldout easy base", f"{m('none', '0', 'easy_heldout'):.3f}", "0.275")
quoted("seq heldout easy rloo", f"{m('rloo', '0', 'easy_heldout'):.3f}", "0.186")
check("seq all arms lower held-out easy at k=0",
      all(m(a, "0", "easy_heldout") < m("none", "0", "easy_heldout") for a in table.values()), "")
check("seq SFT about 0.99 trained", all(m("sft", k, "hard_train", "delta_cap") > 0.985 for k in "024"), "")
check("seq held-out below 0.02",
      all(m(a, k, "hard_heldout", "delta_cap") < 0.02 for a in table.values() for k in "024"), "")
path = {(r["group"], r["metric"], r["step"]): float(r["mean"])
        for r in rows("results/published/experiment_main/tables/trajectory.csv")
        if r["arm"] == "rloo" and r["factors"] == "task.shared_prefix=0"}
for step, rel, cap in (("25", "0.182", "0.001"), ("1000", "0.226", "0.193")):
    quoted(f"seq rloo reliability at {step}", f"{path['all', 'delta_rel', step]:.3f}", rel)
    quoted(f"seq rloo capability at {step}", f"{path['all', 'delta_cap', step]:.3f}", cap)
check("seq rloo held-out capability never above zero",
      all(x <= 0 for (g, metric, _), x in path.items() if (g, metric) == ("hard_heldout", "delta_cap")), "")
v = (PUB / "experiment_main" / "verdicts.md").read_text(encoding="utf-8")
for needle in ("0.0060", "0.0040", "0.0081"):
    check(f"seq H2 {needle}", needle in v and stated(needle), needle)
quoted("seq H2 secondary", f"{m('rloo', '4', 'hard_train', 'delta_cap') - m('rloo', '0', 'hard_train', 'delta_cap'):.3f}", "0.367")
diffs = [m(a, "4", "hard_heldout", "delta_cap") - m(a, "0", "hard_heldout", "delta_cap")
         for a in ("sft", "hints_h1", "hints_h3")]
check("seq H3 transfer range", (f"{min(diffs):.3f}", f"{max(diffs):.3f}") == ("0.008", "0.015"), diffs)

# --- RQ4 ---------------------------------------------------------------
units = rows("results/published/rq4/tables/units.csv")
final = {"phase2": "1000", "phase1": "400"}
prim = {p: [u for u in units if u["phase"] == p and u["step"] == s and u["group"] == "heldout"]
        for p, s in final.items()}
check("rq4 unit counts", (len(prim["phase2"]), len(prim["phase1"])) == (210, 60),
      {p: len(x) for p, x in prim.items()})


def agrees(u):
    return (u["rule"] == "capability") == (u["label"] == "capability") and u["rule"] != "undetermined"


for p, text in (("phase2", "0.986"), ("phase1", "0.550")):
    quoted(f"rq4 agreement {p}", f"{sum(map(agrees, prim[p])) / len(prim[p]):.3f}", text)
for p, want in (("phase2", (3, 3)), ("phase1", (12, 16))):
    cap = [u for u in prim[p] if u["label"] == "capability"]
    got = (sum(u["rule"] == "sharpening" for u in cap), len(cap))
    check(f"rq4 capability missed {p}", got == want, got)
check("rq4 phase 2 all sharpening", all(u["rule"] == "sharpening" for u in prim["phase2"]), "")
rw = [u for u in prim["phase1"] if u["label"] == "reweighting"]
check("rq4 reweighting", (sum(u["rule"] == "capability" for u in rw), len(rw)) == (10, 15), len(rw))
late = [u for u in prim["phase1"] if int(u["seed"]) >= 5]
quoted("rq4 seeds 5-19", f"{sum(map(agrees, late)) / len(late):.3f}", "0.622")
check("rq4 seeds 5-19 count", len(late) == 45, len(late))
pooled = prim["phase1"] + prim["phase2"]
for label, text in (("capability", "0.789"), ("reweighting", "0.588"), ("compounded_sharpening", "0.030")):
    cell = [u for u in pooled if u["label"] == label]
    quoted(f"rq4 disagreement {label}", f"{1 - sum(map(agrees, cell)) / len(cell):.3f}", text)
rq4 = load("results/published/rq4/verdicts.json")
check("rq4 CIs", [f"{x:.3f}" for x in rq4["Q1"]["ci"] + rq4["Q2"]["ci"]]
      == ["0.962", "1.000", "0.383", "0.717"], (rq4["Q1"]["ci"], rq4["Q2"]["ci"]))
srr = (ROOT / "results/published/rq4/verdicts.md").read_text(encoding="utf-8")
by_question = []
for phase in ("phase2", "phase1"):
    seen = [(float(r["j0"]) > 1 / 64, float(r["j1"]) > 1 / 64) for r in rows("results/published/rq4/tables/unit_j.csv") if r["phase"] == phase]
    kept, lost, new = seen.count((True, True)), seen.count((True, False)), seen.count((False, True))
    by_question += [f"{kept / (kept + lost):.3f}", f"{new / (kept + new):.3f}"]
quoted("rq4 question-level scores", "{} and {} on the sequence units and {} and {} on the grid units".format(*by_question),
       "0.649 and 0.080 on the sequence units and 0.759 and 0.012 on the grid units")
check("rq4 SRR/NDR", "SRR 0.422, NDR 0.061" in srr and "SRR 0.459, NDR 0.259" in srr, "")

# --- Language model ----------------------------------------------------
LM = "results/published/lm_main/report/tables/"
null = {r["group"]: r for r in rows(LM + "null_check.csv")}
for g, passed in (("all", "false"), ("train", "false"), ("heldout", "true")):
    r = null[g]
    check(f"lm null {g} result", r["passed"] == passed, r)
    for key in ("total_est", "total_lo", "total_hi"):
        text = f"{float(r[key]):.4f}"  # written in math mode, ASCII minus
        check(f"lm null {g} {key}", stated(text), text)
split = rows(LM + "split.csv")
for name, arm in (("RL", "rl"), ("SFT", "sft"), ("SFT then RL", "sft_then_rl")):
    cells = []
    for g in ("all", "train", "heldout"):
        x = [float(r["total_est"]) for r in split if r["arm"] == arm and r["group"] == g]
        check(f"lm seeds {arm} {g}", len(x) == 3, len(x))
        cells.append(f"{signed(min(x))} to {signed(max(x))}")
    line = f"| {name} | " + " | ".join(cells) + " |"
    check(f"table lm {arm}", stated(line), line)
x = [float(r["total_est"]) for r in split if r["arm"] == "none" and r["group"] == "all"]
check("lm control range", stated(f"from {signed(min(x))} to {signed(max(x))}"), x)
base = [r for r in rows(LM + "base_classes.csv") if r["key"] == "all"][0]
check("lm base classes", [base[k] for k in ("reachable", "unreachable", "ambiguous", "total")]
      == ["104", "73", "3", "180"], base)
vm = (PUB / "lm_main/report/verdicts.md").read_text(encoding="utf-8")
for needle in ("+0.0232 [+0.0000, +0.0536]", "+0.0197 [+0.0007, +0.0417]",
               "+0.0300 [+0.0001, +0.0695]", "-0.0790 [-0.1201, -0.0412]",
               "| L1 | **SUPPORTED**", "| L2 | **INCONCLUSIVE**", "| L3 | **SUPPORTED**"):
    check(f"lm verdicts {needle}", needle in vm, needle)

# --- Language model: follow-up analyses (discovery, KL, tail) --------------
disc = (ROOT / "docs/results/language-model.md").read_text(encoding="utf-8")
check("lm discovery pooled", "| unreachable | 141 | 18 | 20.10 |" in disc, "")
check("lm discovery pA=0", "| 105 | 0 |" in disc, "")
for t in ("Over 141 pairs", "18 discoveries against 20.10 predicted", "On the 105 pairs"):
    check(f"lm discovery text {t}", stated(t), t)
KL = "results/published/lm_main/kl/tables/"
k2 = {(r["arm"], r["group"]): r for r in rows(KL + "k2_groups.csv")}
r = k2["rl", "train_unreachable_never"]
quoted("kl rl never", f"{float(r['kl']):.2f} nats $[{float(r['kl_lo']):.2f}, {float(r['kl_hi']):.2f}]$",
       "2.86 nats $[2.46, 3.30]$")
check("kl rl never no gain", abs(float(r["delta_p"])) < 0.005, r["delta_p"])
quoted("kl rl reachable", f"{float(k2['rl', 'train_reachable']['kl']):.2f} nats", "0.25 nats")
quoted("kl sft unreachable", f"{float(k2['sft', 'train_unreachable_never']['kl']):.2f} nats", "9.51 nats")
k1 = {r["arm"]: r for r in rows(KL + "k1.csv")}
quoted("kl K1 pooled", f"{100 * float(k1['pooled']['fraction']):.1f}% of cells", "18.5% of cells")
quoted("kl K1 posthoc", f"{k1['pooled']['violations_posthoc']} failure in {int(k1['pooled']['n']):,}", "1 failure in 1,620")
viol = [r for r in rows(KL + "per_problem.csv") if r["violation"] == "true"]
quoted("kl K1 causes", f"Of these {len(viol)} failures, {sum(r['degenerate'] == 'true' for r in viol)} come from",
       "Of these 300 failures, 230 come from")
TL = PUB / "lm_main" / "tail"
pred = load(TL / "tail.json")["predictions"]["P1_mine"]
quoted("tail tight", f"Of the {pred['targets']} problems not classified reachable, {pred['tight']} have",
       "Of the 76 problems not classified reachable, 30 have")
bc = rows("results/published/lm_main/tail/tables/budget_curve.csv")
first_none = min(int(r["N"]) for r in bc if r["n_unreachable"] == "0")
check("tail no unreachable from N", first_none == 8192 and stated("by $N = 8192$ no problem"), first_none)
dz = rows("results/published/lm_main/tail/tables/discovery.csv")[0]
quoted("tail discovery bracket",
       f"from {float(dz['p_a_zero_predicted_lo']):.1f} to {float(dz['p_a_zero_predicted_hi']):.1f} discoveries",
       "from 1.1 to 54.6 discoveries")
check("tail discovery observed 0", dz["p_a_zero_discovered"] == "0", dz)

# --- Paper against supplement ------------------------------------------
if SUPP:
    sections = set(re.findall(r"\bS(\d+)\b", PAPER))
    headings = [x for x in SUPP.splitlines() if x.startswith("# ") and ".unnumbered" not in x]
    check("paper cites real supplement sections", all(1 <= int(x) <= len(headings) for x in sections), sections)

# A number that changes in the paper alone shows up here as one more value the paper does not state.
check("values stated only in the supplement", len(unstated) == 28, sorted(unstated))
print(f"{count} checks, {len(failures)} failures")
for f in failures:
    print("FAIL", f)
sys.exit(1 if failures else 0)
