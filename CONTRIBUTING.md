# Contributing to arch-skills-kit

Thanks for helping. This kit is a method (persona, rules, skills, KB conventions) plus an evaluation harness that keeps the method honest. Contributions to either are welcome.

## Ways to contribute

- **Fix or sharpen a rule, skill, or convention.** Open an issue first if the change alters what the agent does, so we can agree on the behavior before the wording.
- **Add a benchmark case** that catches a rule violation the current cases miss.
- **Improve a judge** in `evals/judges/`, especially one that scored a good answer as wrong or a wrong answer as good.
- **Extend the demo KB** in `examples/rides/` when a new case needs a fact or a trap.
- **Report a bug**, including answers you think were scored unfairly. Paste the answer.
- **Report a security issue** privately, as [SECURITY.md](SECURITY.md) describes, not in a public issue.

## Setup

```bash
git clone https://github.com/intuit/arch-skills-kit.git
cd arch-skills-kit/evals
python3 -m venv .venv
.venv/bin/pip install pyyaml pytest ruff coverage
.venv/bin/python -m pytest -q
python3 ../tools/lint_kb.py ../examples/rides/kb
.venv/bin/ruff check ..
```

The benchmark and the ablation also need the [Claude Code](https://claude.com/claude-code) CLI on your PATH, signed in.

## Testing standards

Every pull request must keep these green. CI runs the first five.

| Check | Command (from `evals/`) | Required when |
|---|---|---|
| Judge and scorer tests | `.venv/bin/python -m pytest -q` | Always |
| KB lint | `python3 ../tools/lint_kb.py ../examples/rides/kb` | Always |
| Code lint | `.venv/bin/ruff check ..` | Always |
| Ablation variants build and pass isolation checks | `.venv/bin/python -m ablation.variants` | Always |
| Test coverage at or above `fail_under` in `pyproject.toml` | `.venv/bin/python -m coverage run -m pytest -q && .venv/bin/python -m coverage run -a -m ablation.variants && .venv/bin/python -m coverage report` | Always |
| Benchmark | `.venv/bin/python run_benchmark.py` | You changed `core/`, `skills/`, `hooks/`, or the demo KB |

Rules for changes to the evaluation:

1. **Every benchmark case has a reference answer and a known-wrong answer.** `tests/test_judges.py` requires the reference to pass every judge, and the known-wrong answer to fail in the judges listed under `known_wrong.fails`.
2. **Every rule R1–R9 keeps at least one case.** `test_every_rule_has_a_case` enforces this.
3. **A judge fix comes with a test** reproducing the answer it got wrong. Then re-score saved answers with `run_benchmark.py --score-only <run dir>`; do not re-run the model to make a number go up.
4. **Every ablation question has a right and a wrong test answer** in `tests/ablation_answers.yaml`.
5. **Runs stay isolated.** Do not remove the isolation flags from `run_benchmark.py` or `ablation/run.py`. Without them, runs see your own plugins and MCP servers.
6. **Report benchmark results honestly in the PR:** the pass count, repetitions, model, and any case you think failed unfairly, with the answer. Errors are errors, never failures.
7. **Coverage does not go down.** CI fails below `fail_under` in `evals/pyproject.toml`. When your tests raise coverage, raise the number in the same PR. Never lower it to get a PR through.

Rules for changes to the method:

- **Rules** (`core/rules.md`) keep the shape Rule / Why / Check / Violation / Test, and the Test line names real case ids.
- **Skills** keep their output headings exactly; `evals/judges/structure.py` checks them. If you rename a heading, change the judge in the same PR.
- **Demo KB** content is fictional. Never add names, schemas, or facts from a real company's systems.

## Pull requests

- Keep each PR to one concern.
- Describe what changed in the agent's behavior, not only in the files.
- Include the test output and, when required, the benchmark summary.
- By contributing, you agree that your contributions are licensed under the [Apache License 2.0](LICENSE).

## Code of conduct

This project follows the [Code of Conduct](CODE_OF_CONDUCT.md). By participating, you agree to uphold it.
