# Changelog

Notable changes to arch-skills-kit. The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and versions follow [Semantic Versioning](https://semver.org/).

## [0.1.0] — Unreleased

First public release.

### Added

- `core/`: the persona (answers at the right altitude, loads L2 and L3 knowledge only when needed), rules R1–R9, and the CURRENT / DIRECTIONAL / GAP labeling conventions.
- Three skills: `/design`, `/impact`, `/review`.
- A SessionStart hook that loads `core/` when a session starts next to a `kb/`.
- `.claude-plugin/marketplace.json`, so the plugin installs straight from GitHub.
- `templates/`: blank KB files, including the data-lake registry.
- `examples/rides/`: a fictional ride-hailing marketplace KB with a deliberate trap for each rule.
- `tools/lint_kb.py`: checks a KB is consistent with itself.
- `evals/`: deterministic judges, tests for the judges, a benchmark run through Claude Code, and an ablation harness.
