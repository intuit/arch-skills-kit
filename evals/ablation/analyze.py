"""Analyze an ablation run: mean correctness per variant with bootstrap 95% CIs,
and the paired difference from `full` per question.

  python -m ablation.analyze ablation/runs/<timestamp> [--rescore]

--rescore re-applies scoring.py to the saved answers, so a scorer fix can be
applied without re-running the model.
"""

import argparse
import json
import random
import statistics
from collections import defaultdict
from pathlib import Path

from ablation import scoring

ITERATIONS = 5000
SEED = 20261001


def bootstrap_ci(values, iterations=ITERATIONS, seed=SEED):
    if not values:
        return (None, None)
    rng = random.Random(seed)
    means = sorted(statistics.fmean(rng.choices(values, k=len(values))) for _ in range(iterations))
    return (means[int(0.025 * iterations)], means[int(0.975 * iterations) - 1])


def fmt(x):
    return "—" if x is None else f"{x:.3f}"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("run_dir")
    ap.add_argument("--rescore", action="store_true")
    args = ap.parse_args()
    run_dir = Path(args.run_dir)
    rows = [json.loads(line) for line in (run_dir / "raw.jsonl").read_text().splitlines()]
    questions = scoring.load_questions()

    errors = [r for r in rows if "error" in r]
    rows = [r for r in rows if "answer" in r]
    if args.rescore:
        for r in rows:
            r["score"] = scoring.score(questions[r["question"]], r["answer"])

    # Average repetitions within each (variant, question), then treat questions as the unit.
    per_q = defaultdict(list)
    for r in rows:
        per_q[(r["variant"], r["question"])].append(r["score"])
    mean_q = {k: {m: statistics.fmean(float(s[m]) if m != "forbidden" else float(bool(s[m])) for s in v)
                  for m in ("correctness", "strict", "forbidden")} for k, v in per_q.items()}

    variants = sorted({v for v, _ in mean_q}, key=lambda v: (v != "full", v))
    lines = [f"# Ablation results — {run_dir.name}", "",
             f"{len(rows)} scored answers, {len(errors)} errors (errors are excluded, never scored as wrong).", "",
             "## Per variant", "",
             "| Variant | Questions | Correctness | 95% CI | Strict | Forbidden-claim rate |", "|---|---|---|---|---|---|"]
    for v in variants:
        qs = [q for (vv, q) in mean_q if vv == v]
        c = [mean_q[(v, q)]["correctness"] for q in qs]
        lo, hi = bootstrap_ci(c)
        s = statistics.fmean(mean_q[(v, q)]["strict"] for q in qs)
        f = statistics.fmean(mean_q[(v, q)]["forbidden"] for q in qs)
        lines.append(f"| {v} | {len(qs)} | {fmt(statistics.fmean(c))} | {fmt(lo)}–{fmt(hi)} | {fmt(s)} | {fmt(f)} |")

    lines += ["", "## Paired difference from `full` (variant − full, correctness)", "",
              "| Variant | Category | Questions | Mean difference | 95% CI |", "|---|---|---|---|---|"]
    for v in variants:
        if v == "full":
            continue
        by_cat = defaultdict(list)
        for (vv, q), m in mean_q.items():
            if vv == v and ("full", q) in mean_q:
                d = m["correctness"] - mean_q[("full", q)]["correctness"]
                by_cat[questions[q]["category"]].append(d)
                by_cat["all"].append(d)
        for cat in ["all"] + sorted(c for c in by_cat if c != "all"):
            lo, hi = bootstrap_ci(by_cat[cat])
            lines.append(f"| {v} | {cat} | {len(by_cat[cat])} | {fmt(statistics.fmean(by_cat[cat]))} | {fmt(lo)}–{fmt(hi)} |")
    lines += ["", "A difference whose CI includes 0 is not evidence of an effect."]

    report = "\n".join(lines)
    (run_dir / "RESULTS.md").write_text(report + "\n")
    print(report)


if __name__ == "__main__":
    main()
