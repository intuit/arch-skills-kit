# arch-skills-kit

> **Status: early release (0.1.0). Expect breaking changes before 1.0.**

An enterprise architecture agent should not just retrieve documentation. It should encode how experienced architects reason: at the right altitude, within platform constraints, with explicit uncertainty, and with measurable correctness.

`arch-skills-kit` is a Claude Code plugin that packages that method. There is no server to run. It has three parts:

- **An architecture knowledge base format.** An L1 capability map, then L2 service and L3 code knowledge loaded only when needed. Claims are labeled CURRENT, DIRECTIONAL or GAP, and every service is linked to the data it owns.
- **Encoded judgment.** One persona that answers at the right altitude, one rules file, and three skills: `/design`, `/impact`, `/review`.
- **Evaluation.** Deterministic judges, tests that check the judges themselves, and an ablation harness for testing whether a KB feature actually changes answer quality.

## Layout

```
core/            persona.md, rules.md (R1–R9), conventions.md
hooks/           SessionStart hook that loads core/ when a session starts next to a kb/
skills/          design, impact, review
templates/       blank KB files, including the data-lake registry
examples/rides/  a fictional ride-hailing marketplace KB used for the demos
evals/           judges, benchmark cases, ablation harness, and tests for the judges
tools/           lint_kb.py: checks a KB is consistent with itself
```

## Install

There is nothing to build or deploy. You need the [Claude Code](https://claude.com/claude-code) CLI.

**From GitHub.** Inside Claude Code, run:

```text
/plugin marketplace add intuit/arch-skills-kit
/plugin install arch-skills-kit@arch-skills-kit
```

**From a clone.** To run the demo, the KB linter or the evaluation harness, clone the repository and point Claude Code at it with `--plugin-dir`, as in the Quickstart:

```bash
git clone https://github.com/intuit/arch-skills-kit.git
cd arch-skills-kit
```

The KB linter and the evaluation harness also need Python 3.10 or later and PyYAML.

## Quickstart

From the root of your clone, run the demo against the fictional ride-hailing platform in `examples/rides/`:

```bash
cd examples/rides
claude --plugin-dir ../..
```

Then try, in order:

1. **Navigation, no skill:** "What capabilities take part when a rider requests a ride?"
2. **Impact:** `/arch-skills-kit:impact driver-service stops issuing legacy numeric driver numbers`
3. **Design:** `/arch-skills-kit:design let riders request a wheelchair-accessible vehicle`

## Using it on your own platform

1. Build a `kb/` from `templates/`. Start with the L1 map, then add L2s for the services you are asked about most.
2. Start Claude Code from the directory that contains `kb/`, with the plugin installed, or run `claude --plugin-dir <kit>` there, where `<kit>` is your clone.
3. When a session starts in a directory with `kb/l1-capability-map.md`, the plugin's SessionStart hook tells the agent to load `core/persona.md`, `core/rules.md` and `core/conventions.md` first. Elsewhere the plugin stays quiet.
4. Put rules specific to your platform in `kb/principles/`, in the same shape as `core/rules.md`.
5. Check the KB with `python3 <kit>/tools/lint_kb.py kb`.

## Evaluating it

```bash
cd evals && python3 -m venv .venv && .venv/bin/pip install pyyaml pytest
.venv/bin/python -m pytest -q          # tests for the judges; no model needed
.venv/bin/python run_benchmark.py      # the benchmark, through Claude Code
.venv/bin/python -m ablation.run       # the ablation study
```

See [evals/README.md](evals/README.md).

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md) for setup and testing standards, and [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md). To report a security issue, follow [SECURITY.md](SECURITY.md) rather than opening a public issue.

## License

Apache-2.0. See [LICENSE](LICENSE).
