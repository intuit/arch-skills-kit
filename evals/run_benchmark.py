"""Run the benchmark cases through Claude Code and score the answers.

Each case's prompt is sent to headless Claude Code (`claude -p`) from the demo
KB directory, with this kit loaded as a plugin. Answers are saved, then scored
by the deterministic judges.

  python run_benchmark.py                       # all cases, 1 repetition
  python run_benchmark.py --reps 3 --case r7-01 # one case, 3 repetitions
  python run_benchmark.py --score-only runs/2026-10-01T12-00-00

Needs the `claude` CLI on PATH, signed in.
"""

import argparse
import json
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path

import score

EVALS = Path(__file__).parent
KIT = EVALS.parent
ISOLATION = ["--setting-sources", "project,local", "--strict-mcp-config"]


def parse_stream(stdout):
    """Join every assistant text block in a stream-json transcript.

    `--output-format json` returns only the final message. A skill that writes
    Section 1, reads files, then writes Section 2 would be scored on Section 2
    alone. Found by the first clean benchmark run.
    """
    texts, result = [], {}
    for line in stdout.splitlines():
        try:
            ev = json.loads(line)
        except json.JSONDecodeError:
            continue
        if ev.get("type") == "assistant":
            for block in ev.get("message", {}).get("content", []):
                if block.get("type") == "text" and block.get("text", "").strip():
                    texts.append(block["text"])
        elif ev.get("type") == "result":
            result = ev
    return "\n\n".join(texts), result


def ask(prompt, kb_dir, model=None, timeout=600):
    cmd = [
        "claude", "-p", prompt,
        "--plugin-dir", str(KIT),
        "--add-dir", str(KIT),
        "--allowedTools", "Read,Grep,Glob,Skill",
        "--output-format", "stream-json", "--verbose",
        # Isolation: no user-level settings or installed plugins, no MCP servers.
        # Without these, runs see the developer's own plugins and tools.
        *ISOLATION,
    ]
    if model:
        cmd += ["--model", model]
    started = time.time()
    proc = subprocess.run(cmd, cwd=kb_dir.parent, capture_output=True, text=True, timeout=timeout, stdin=subprocess.DEVNULL)
    elapsed = round(time.time() - started, 1)
    if proc.returncode != 0:
        return {"error": (proc.stderr or proc.stdout).strip()[:2000], "seconds": elapsed}
    answer, out = parse_stream(proc.stdout)
    if not out:
        return {"error": "no result event in CLI output", "raw": proc.stdout[-2000:], "seconds": elapsed}
    if out.get("is_error"):
        return {"error": str(out.get("result", "CLI reported an error")), "seconds": elapsed}
    return {"answer": answer, "seconds": elapsed, "cost_usd": out.get("total_cost_usd"),
            "model": ",".join(out.get("modelUsage", {}))}


def report(rows):
    ok = [r for r in rows if "answer" in r]
    errors = [r for r in rows if "error" in r]
    print(f"\n{len(ok)} answered, {len(errors)} errors")
    for r in errors:
        print(f"  ERROR {r['case']} rep {r['rep']}: {r['error'][:200]}")
    by_case = {}
    for r in ok:
        by_case.setdefault(r["case"], []).append(r)
    total = sum(r["passed"] for r in ok)
    print(f"{total}/{len(ok)} answers passed every judge\n")
    for cid, rs in sorted(by_case.items()):
        print(f"{cid:8} {sum(r['passed'] for r in rs)}/{len(rs)}")
        for r in rs:
            for f in r["failures"]:
                print(f"           rep {r['rep']}: {f}")
    if errors and len(errors) == len(rows):
        print("\nEvery run errored. Treat this as a harness failure, not a score.")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--kb", default=str(score.DEFAULT_KB), help="KB directory (default: the rides demo)")
    ap.add_argument("--case", action="append", help="case id to run (repeatable); default all")
    ap.add_argument("--reps", type=int, default=1)
    ap.add_argument("--model", help="model passed to claude --model")
    ap.add_argument("--score-only", help="re-score the answers in an earlier run directory")
    args = ap.parse_args()

    kb_dir = Path(args.kb).resolve()
    kb = score.kb(kb_dir)
    cases = {c["id"]: c for c in score.load_cases()}
    selected = [cases[c] for c in args.case] if args.case else list(cases.values())

    if args.score_only:
        run_dir = Path(args.score_only)
        rows = [json.loads(line) for line in (run_dir / "answers.jsonl").read_text().splitlines()]
    else:
        run_dir = EVALS / "runs" / datetime.now().strftime("%Y-%m-%dT%H-%M-%S")
        run_dir.mkdir(parents=True)
        rows = []
        with open(run_dir / "answers.jsonl", "w") as f:
            for case in selected:
                for rep in range(1, args.reps + 1):
                    print(f"{case['id']} rep {rep} ...", flush=True)
                    row = {"case": case["id"], "rep": rep, **ask(case["prompt"], kb_dir, args.model)}
                    f.write(json.dumps(row) + "\n")
                    f.flush()
                    rows.append(row)

    for r in rows:
        if "answer" in r:
            verdicts = score.score(cases[r["case"]], r["answer"], kb)
            r["passed"] = score.passed(verdicts)
            r["failures"] = [f"{v.judge}: {x}" for v in verdicts for x in v.failures]
    (run_dir / "scores.json").write_text(json.dumps(rows, indent=2))
    report(rows)
    print(f"\nResults: {run_dir}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
