# Ablation pilot — rides demo KB

**Run:** 2026-09-30, `claude-sonnet-5` through Claude Code (isolated: no user settings, plugins, or MCP servers). 21 questions × 4 variants × 3 repetitions = 252 runs; 250 scored, 2 infrastructure errors excluded (laptop sleep, settings load). Cost $25.19. Scores below are after the scorer fixes described at the end, applied to the saved answers with `analyze.py --rescore`; no answer was regenerated.

## Results

| Variant | Correctness | 95% CI | Strict (all facts, no forbidden claim) |
|---|---|---|---|
| full | 0.984 | 0.960–1.000 | 0.968 |
| no_labels | 0.976 | 0.937–1.000 | 0.952 |
| no_dep_graph | 0.960 | 0.913–1.000 | 0.921 |
| no_negative_knowledge | 0.921 | 0.841–0.984 | 0.841 |

Paired difference from `full`, averaged over repetitions per question, bootstrapped over questions:

| Variant | Mean difference | 95% CI | Reading |
|---|---|---|---|
| no_labels | −0.008 | −0.024 to 0.000 | No evidence of an effect |
| no_dep_graph | −0.024 | −0.048 to 0.000 | No evidence of an effect |
| no_negative_knowledge | **−0.063** | **−0.127 to −0.016** | Answers got worse, mostly on data questions (−0.133) |

## What it means

- **Labels did not change correctness.** This matches the earlier study on a production platform's KB. The labels are for the humans reading answers; we do not claim they make the model more accurate.
- **The dependency graph did not change correctness here.** On this KB every L2 also lists its dependencies, so the graph is redundant. Do not read this as "graphs don't matter" on a 300-service platform.
- **Removing recorded failures did make answers worse.** Without the gotchas, failed joins, and key traps, the agent no longer knew that a cleanup job marks stale trips `completed`, that `customer_ref` is a provider ID, or that maps-service's callers own the fallback. It said so honestly rather than inventing an answer, but it could not give the right one. The negative knowledge is information that the positive facts do not contain.

## Caveats

- **Small and near the ceiling.** 21 questions on a 13-service KB, with `full` at 0.984. A ceiling this high leaves little room to detect effects.
- **One borderline result among three comparisons.** The `no_negative_knowledge` interval only just excludes zero, with no correction for testing three variants. Treat it as a hypothesis to confirm at a larger scale. An effect seen in an earlier 21-question pilot on a production KB did not replicate at 60 questions.
- **One model.** Results may differ with other models.
- **Leakage through the rules.** `core/rules.md` uses some KB facts as examples, such as the cleanup job in R9. In the `no_negative_knowledge` variant the agent saw that example and correctly declined to treat it as a fact about the platform. That likely made the variant score a little better than true removal would.
- **Regex scoring.** Facts are checked by authored patterns, not by reading. See the scorer fixes below.

## Scorer fixes found by reading the answers

Before the re-score, `no_labels` appeared to hurt abstention (−0.222) and `no_dep_graph` appeared to produce a forbidden claim. Neither was real:

1. **Abstention phrasings.** The answers correctly declined ("the KB doesn't name a specific database technology", "I can't give you a specific surge cap"), but the abstention pattern did not cover those phrasings.
2. **Rejecting a quoted claim.** An answer that quoted the broken join to say it is marked `works: false` was scored as asserting it. The negation check only looked before the quote. It now also looks for a disavowal later in the same sentence.

Both fixes have tests in `tests/test_ablation_scoring.py`.
