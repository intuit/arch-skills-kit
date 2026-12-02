# Evals

Three layers, from cheapest to most expensive. Run the first on every change.

| Layer | What it answers | Command | Needs a model? |
|---|---|---|---|
| **Judge tests** | Do the scorers accept right answers and reject wrong ones? | `python -m pytest -q` | No |
| **Benchmark** | Does the agent apply the rules on the demo KB? | `python run_benchmark.py` | Yes (`claude` CLI) |
| **Ablation** | Does a KB feature actually change answer quality? | `python -m ablation.run` then `python -m ablation.analyze <run>` | Yes |

Setup:

```bash
cd evals
python3 -m venv .venv && .venv/bin/pip install pyyaml pytest
.venv/bin/python -m pytest -q
```

## Evals for the evals

You need evals for your evals. Every benchmark case in `cases/` carries a **reference answer** and a **known-wrong answer**. `tests/test_judges.py` requires the reference to pass every judge, and the wrong answer to fail in the judge the case names. Every ablation question has a hand-written right and wrong answer in `tests/ablation_answers.yaml`.

A benchmark whose scorer has not been tested measures the scorer. Building this one, most failures were in the measurement, not the agent:

| # | Found by | Problem | Whose bug |
|---|---|---|---|
| 1 | Judge tests, before any model ran | Structure judge required a `Confidence` heading; answers use a `Confidence: X/10` line | Scorer |
| 2 | Judge tests | One case's rule checks accepted its own known-wrong answer | Case |
| 3 | First real run | "multi-service build" and "cross-service contract" flagged as invented services | Scorer |
| 4 | First real run | A design case was underspecified; the agent correctly asked clarifying questions and was scored as failing | Case |
| 5 | Reading answers | A `must_not` check fired on a rejected option in the decision log, and on "It does not hardcode…" | Scorer |
| 6 | Reading answers | Runs loaded the developer's own plugins and ~250 MCP tools; one answer offered help with a data platform the KB never mentions | Harness |
| 7 | Probing the agent | The persona never loaded: headless mode skips CLAUDE.md imports from outside the project | Harness |
| 8 | Reading answers | `--output-format json` returns only the final message, so Section 1 of a multi-step design was never scored | Harness |
| 9 | Reading answers | A capitalized service name at a sentence start ("Ride-…") was cut short and read as an invented service | Scorer |
| 10 | Reading answers | Unqualified table names (`JOIN drivers`) bypassed the data judge entirely, so a bad join would have passed | Scorer |
| 11 | First real run | The KB described itself as fictional, so the agent declined metric questions | KB |
| 12 | First real run | Ownership answers left out the team; metric answers stopped at "I don't have the data" | Agent (persona) |

Three lessons. Read the answers, not just the scores: half of these were found that way. Isolate the run from the machine it runs on. And when a judge disagrees with a good answer, fix the judge and re-score the saved answers (`--score-only`) instead of re-running the model.

## Judges (`judges/`)

| Judge | Checks |
|---|---|
| `structure` | The sections each skill's `SKILL.md` requires, a `Confidence: X/10` line, and short and long solve for `/design` |
| `grounding` | Every `*-service` named exists in the KB's L1 service index; skill answers label claims CURRENT / DIRECTIONAL / GAP |
| `rules` | Per-case `must` / `must_not` regexes tied to a rule. A `must_not` match is ignored when negated in the same sentence |
| `data` | SQL in the answer does not use a join marked `works: false` or `untested`, or a table under the wrong schema (R8) |

They are deliberately simple regex and registry checks: cheap, deterministic, and auditable. They catch rule violations, not every kind of wrong answer. Read a sample of answers yourself.

## Benchmark (`cases/`, `run_benchmark.py`)

One YAML file per case: `id`, the `rules` it tests, the `skill` it exercises, the `prompt`, the `checks`, a `reference`, and a `known_wrong` with the judges it must fail. Every rule R1–R9 has at least one case (`test_every_rule_has_a_case`).

`run_benchmark.py` sends each prompt to headless Claude Code (`claude -p`) from `examples/rides/`, with the kit loaded as a plugin and nothing else: no user settings, no installed plugins, no MCP servers. It records every assistant message, not only the last one, and scores the result.

Latest run: **14/14** cases passed (1 repetition, `claude-sonnet-5`, $2.46, 12 minutes). `--score-only <run dir>` re-scores saved answers after a judge fix, without calling the model again. Runs that error are reported as errors, never scored as wrong.

## Ablation (`ablation/`)

Tests whether removing one KB feature changes factual correctness.

| Variant | Removes |
|---|---|
| `full` | nothing |
| `no_labels` | CURRENT / DIRECTIONAL / GAP markers (the words around them stay) |
| `no_dep_graph` | `dependency-graph.yaml` |
| `no_negative_knowledge` | Recorded failures: `works: false` / `untested` joins, caveats, key traps, unreliable columns, Gotchas and Common-mistakes sections |

Ground truth is in `ablation/questions.yaml` (schema: `ablation/gt-schema.md`): 21 questions across facts, current-vs-planned state, dependencies, data joins, and abstention. Variants are built outside the kit so a run cannot read the original KB, and each one is checked to have actually lost what it should (`check_isolation`). Runs interleave variants within each question, and analysis averages repetitions per question, then bootstraps over questions for 95% confidence intervals. A difference whose interval includes zero is not evidence of an effect.

**What we found before:** on a production platform's KB, a 60-question study (540 runs) found that neither removing the labels nor removing the dependency-graph tool measurably changed factual correctness. An effect that appeared in the 21-question pilot did not replicate at full scale. Run the study on your own KB before believing either result.
