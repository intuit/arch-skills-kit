"""Run the ablation study: every variant x question x repetition through Claude Code.

  python -m ablation.run --reps 3                   # full study
  python -m ablation.run --reps 1 --question S-01   # one question
  python -m ablation.run --variants full,no_labels

Needs the `claude` CLI on PATH, signed in. Results go to ablation/runs/<timestamp>/.
"""

import argparse
import json
import subprocess
import time
from datetime import datetime
from pathlib import Path

from ablation import scoring, variants
from run_benchmark import parse_stream

HERE = Path(__file__).parent


def ask(question, cwd, model=None, timeout=600):
    cmd = ["claude", "-p", question, "--allowedTools", "Read,Grep,Glob", "--output-format", "stream-json", "--verbose",
           # Isolation: no user settings, installed plugins, or MCP servers.
           "--setting-sources", "project,local", "--strict-mcp-config"]
    if model:
        cmd += ["--model", model]
    started = time.time()
    proc = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, timeout=timeout, stdin=subprocess.DEVNULL)
    row = {"seconds": round(time.time() - started, 1)}
    answer, out = parse_stream(proc.stdout)
    if not out:
        return {**row, "error": (proc.stderr or proc.stdout).strip()[-2000:]}
    if proc.returncode != 0 or out.get("is_error"):
        return {**row, "error": str(out.get("result", proc.stderr))[:2000]}
    return {**row, "answer": answer, "cost_usd": out.get("total_cost_usd"),
            "model": ",".join(out.get("modelUsage", {}))}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--variants", default=",".join(variants.VARIANTS))
    ap.add_argument("--question", action="append")
    ap.add_argument("--reps", type=int, default=3)
    ap.add_argument("--model")
    args = ap.parse_args()

    root = variants.build()
    questions = scoring.load_questions()
    qids = args.question or list(questions)
    names = args.variants.split(",")

    run_dir = HERE / "runs" / datetime.now().strftime("%Y-%m-%dT%H-%M-%S")
    run_dir.mkdir(parents=True)
    (run_dir / "manifest.json").write_text(json.dumps(
        {"variants": names, "questions": qids, "reps": args.reps, "model": args.model or "CLI default"}, indent=2))
    total = len(names) * len(qids) * args.reps
    n = 0
    with open(run_dir / "raw.jsonl", "w") as f:
        # Interleave variants within each question and repetition so drift over
        # the run (model, rate limits) does not line up with one variant.
        for rep in range(1, args.reps + 1):
            for qid in qids:
                for name in names:
                    n += 1
                    print(f"[{n}/{total}] {name} {qid} rep {rep}", flush=True)
                    row = {"variant": name, "question": qid, "rep": rep, **ask(questions[qid]["question"], root / name, args.model)}
                    if "answer" in row:
                        row["score"] = scoring.score(questions[qid], row["answer"])
                    f.write(json.dumps(row) + "\n")
                    f.flush()
    print(f"\nRaw results: {run_dir / 'raw.jsonl'}\nAnalyze with: python -m ablation.analyze {run_dir}")


if __name__ == "__main__":
    main()
