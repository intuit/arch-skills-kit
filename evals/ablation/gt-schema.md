# Ground-truth schema

`questions.yaml` holds one record per question:

```yaml
id: S-01                      # category letter + number
category: fact | state | dependency | data | abstain
question: string
expected_state: CURRENT | DIRECTIONAL | GAP     # state questions only
should_abstain: true                            # abstain questions only
facts:                        # atomic claims a correct answer must make
  - {fact: string, match: regex}
forbidden:                    # the most plausible wrong answers
  - {claim: string, match: regex}
source: path in the KB that settles the question
```

## Rules for authoring

1. **Every fact comes from one KB passage**, named in `source`. If two passages disagree, fix the KB before writing the question.
2. **Write the regex yourself, for that fact.** Automatic keyword overlap scored correct answers as wrong in our first pilot on a production KB: it counted which words appeared, not what was claimed. An authored regex is narrower and auditable.
3. **Forbidden claims encode the adjacent wrong answer.** For a DIRECTIONAL capability that is "it exists"; for a `works: false` join it is the join written as SQL.
4. **A forbidden match is ignored when negated** in the same sentence ("v1 has **not** been retired"). This uses the same negation rule as `judges/rules.py`.
5. **Abstain questions** have no facts. A correct answer says the KB does not record it and makes no forbidden claim.
6. **Test the scorer before trusting it.** `tests/test_ablation_scoring.py` feeds hand-written right and wrong answers through `score.py`.
