## What changes in the agent's behavior

<!-- Describe the behavior, not only the files. Keep each PR to one concern. -->

## Checks

Run from `evals/`. See "Testing standards" in CONTRIBUTING.md.

- [ ] `.venv/bin/python -m pytest -q`
- [ ] `python3 ../tools/lint_kb.py ../examples/rides/kb`
- [ ] `.venv/bin/python -m ablation.variants`
- [ ] `.venv/bin/ruff check ..`
- [ ] Coverage at or above `fail_under`: `.venv/bin/python -m coverage run -m pytest -q && .venv/bin/python -m coverage run -a -m ablation.variants && .venv/bin/python -m coverage report`
- [ ] Benchmark, if you changed `core/`, `skills/`, `hooks/`, or the demo KB: the pass count, repetitions, model, and any case you think failed unfairly, with the answer

<!-- Paste the test output and, when required, the benchmark summary. -->
