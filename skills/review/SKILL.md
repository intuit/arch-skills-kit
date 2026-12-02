---
name: review
description: Review a proposed design, HLD, or change against the architecture rules — bounded context, short/long solve, honest labeling, config before code, migrations, failure modes, data impact — and verify its claims against the KB. Use when someone says "review this design", "arch review", "does this belong in X", "is this a boundary violation", or shares a proposal to evaluate.
argument-hint: "<design text, a file path, or a one-line proposal like 'put dispatch priority rules in messaging-service'>"
---

# /review

Catch the problems before they get built. Be direct: a broken rule is a violation, not a suggestion.

## Before you start

Read `core/rules.md` and `core/conventions.md` from this plugin (two directories above this skill's directory), then `kb/l1-capability-map.md`, then everything in `kb/principles/` if it exists. The rules are the rubric. Every rule is a required check.

## Steps

### 1. Understand the proposal

Extract what is being built or changed, the services involved, the call chain or data flow, and the stated goal. If the proposal is a single sentence ("put dispatch priority rules in messaging-service"), review that sentence; not every review needs a full design. List anything missing that stops a check from being completed.

### 2. Check ownership first (R1)

For each piece of logic and each data write in the proposal:

1. Classify it: data mutation, business rule, orchestration, display, or assignment of work.
2. Find the owning capability in the L1 map, and read any `kb/boundaries/` file for that seam.
3. Compare the owner with where the proposal puts it.

It is a violation when the receiving service does not own the data it writes, when the rule belongs to another domain, or when the service would have to call the real owner to do the job. It is not a violation when the service translates between two contexts at a genuine seam, or already owns logic of this kind. A cross-domain read is less severe than a cross-domain write. Flag both and say which.

When ownership is genuinely ambiguous, say so and give both options with their trade-offs. Ask: which team will maintain this in a year? Convenient is not the same as correct.

### 3. Check the remaining rules

Run the proposal through R2–R9. Mark a rule N/A only with a reason (short and long solve is N/A for a one-line config change).

### 4. Verify the proposal's claims

For each capability the proposal says it uses, read the service's L2 and confirm it exists (CURRENT), is planned (DIRECTIONAL), or does not exist (GAP). A claim that the L2 contradicts is a finding. For each join or table the proposal relies on, check `kb/data-lake/`.

### 5. Look for precedent

Search `kb/decisions/` and `kb/boundaries/` for a prior ruling on the same question. If the proposal departs from one, say whether it gives a reason.

## Output

Use these headings exactly. The evaluation harness checks for them.

### Verdict
**Approved / Approved with conditions / Needs revision / Rejected**, and the main reason, in one or two sentences.

### Rule scorecard
| Rule | Result | Note |
|---|---|---|
| R1 Bounded context | Pass / Violation / N/A | |
| R2 Short and long solve | | |
| R3 Honest labeling | | |
| R4 Config before code | | |
| R5 Migrations | | |
| R6 Failure modes and signals | | |
| R7 Data impact | | |
| R8 Known-bad joins | | |
| R9 Status is not outcome | | |

### Violations
For each: what the proposal does, what the rule requires, and the fix. For an R1 violation, name the owning service and the interface it should expose.

### Claim verification
| Service or table | Claimed | KB says | Source |
|---|---|---|---|

### Precedent
Any decision record or boundary document that applies, or "No prior ruling found."

### Open questions
What the proposal must answer before approval.

### Confidence
`Confidence: X/10 — <reason>`. Lower it when the proposal is too thin to check every rule. Not calibrated.
