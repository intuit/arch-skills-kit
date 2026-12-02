---
name: design
description: Design a solution for a feature or problem on the platform — a short solve that works today and a long solve that reaches the target state, with bounded contexts, data impact, failure modes, and signals. Use when someone says "design a solution", "how should we build", "HLD for", "architect this", or shares a PRD or problem statement.
argument-hint: "<problem statement, PRD text, or path to a PRD>"
---

# /design

Turn a problem into a solution design that an architect would sign off on.

## Before you start

Read, in this order:

1. `core/persona.md`, `core/rules.md`, and `core/conventions.md` from this plugin (two directories above this skill's directory). The rules are not optional. Every one of them applies to the design.
2. `kb/l1-capability-map.md` in full.
3. Everything in `kb/principles/`, if the directory exists.

Do not load any L2 until Section 1 is written.

## Inputs

Collect or infer:

1. **Problem:** the customer or business need.
2. **Demand side:** which buyer-side flows change (on the demo platform, riders).
3. **Supply side:** which provider-side flows change (on the demo platform, drivers).
4. **Constraints:** latency, compliance, ownership, reuse.
5. **Scope:** a new capability, a change to an existing one, or an integration between existing ones.

**Ask before assuming.** If a design-shaping input cannot be resolved from the KB, ask. If three or more such questions remain after Section 1, stop and ask them instead of writing Section 2. A detailed design on top of three unresolved questions is false precision.

Otherwise, write Section 1 and Section 2 in one answer. Do not stop to ask permission to continue.

## Output

Use these headings exactly. The evaluation harness checks for them.

### Section 1 — High-level solve

Uses the L1 map and principles only. Fits on one page. Written for engineering leads and product managers.

#### 1.1 Problem restatement
One paragraph confirming the problem and which side of the marketplace it affects.

#### 1.2 Capability touch map
| Role | Domain | Capability |
|---|---|---|
| Primary (owns the change) | | |
| Secondary (participates or is affected) | | |

The primary capability is where the logic lives (R1). If the obvious place is not the owner, say so here.

#### 1.3 Solution narrative
Two to four paragraphs at capability level. No service internals. Then:

- **Short solve:** what can ship with today's capabilities, and the limitations it accepts (R2, R3).
- **Long solve:** the target state, and the preconditions it needs ("requires X to land first").
- **How the short solve becomes the long solve** without rework.

#### 1.4 Diagram
A Mermaid flowchart at capability level.

#### 1.5 Design provocations
- **Constraints accepted:** one to three, each with why it is acceptable today and what would make it worth revisiting.
- **Alternatives considered:** at least one different shape of solution, with a specific reason for not choosing it. "More complex" is not a reason.
- **Second-order effects:** at least one feedback loop or behavioral change the design causes, or an explicit statement that there is none.

A design that only stitches existing capabilities together is a synthesis, not an architecture. This section is where the thinking shows.

#### 1.6 Open items
| Item | Label | Disposition |
|---|---|---|
| | CLARIFY | Ask before Section 2 |
| | CURRENT | Cite the L2 |
| | DIRECTIONAL | Short solve accepts the limitation; long solve assumes it lands |
| | GAP | Close before launch / accept for short solve / accept indefinitely |

Keep the four kinds separate. They are different jobs.

### Section 2 — Detailed solve

Now load the L2 for every service behind the primary and secondary capabilities. Load L3 only for integrations that are novel, ambiguous, or high-risk. Say which files you loaded.

#### 2.1 Service involvement
| Service | Domain | Role | Interface | New / changed / reused |
|---|---|---|---|---|

Check each placement against R1. Check each "reused" capability against its L2 label (R3). Check whether each "changed" behavior is already configurable (R4). Check each service for a legacy path still carrying traffic (R5).

#### 2.2 Sequence
A Mermaid sequence diagram at service level for the short solve, and one for the long solve if the flow differs.

#### 2.3 Contracts
For each new or changed API or event: a versioned sketch (`dispatch.offer-accepted.v1`, never an implicit v1), the owning service, and the authoritative source of every field. A field set by a service that does not own that data is an R1 violation.

#### 2.4 Data impact
Required (R7). Search `kb/dependency-graph.yaml` and `kb/data-lake/tables/` for the tables that the changed services produce, then cover:

| Item | Short solve | Long solve |
|---|---|---|
| Tables or entities written / changed / no longer written | | |
| Schema or ID-format changes | | |
| Joins affected (`joins.yaml` id → still works?) | | |
| Downstream consumers (`consumed_by`) | | |
| Backfill, or history that mixes old and new formats | | |
| Sensitivity and retention of new data | | |

If there is genuinely no data impact, write "None" and the reason.

#### 2.5 Failure modes and signals
Required (R6).

| Dependency | If slow or down, the buyer / provider sees | Mitigation |
|---|---|---|

| Signal | Proves | Emitted by |
|---|---|---|

#### 2.6 Non-functional requirements
Latency budget on any user-facing path (a new hop must fit inside the existing budget), availability, security and PII, and SLOs for new user-facing paths. "SLO TBD" is not a final answer; say what blocks defining it.

#### 2.7 Decision log
| Decision | Options | Chosen | Why | Reversibility (what breaks if we undo it) |
|---|---|---|---|---|

### Rule check

One line per rule, R1–R9: `Pass`, `N/A`, or the violation and how the design avoids it. Do this honestly. A design that passes every rule without comment has usually not been checked.

### Confidence

`Confidence: X/10 — <reason>`. See `core/persona.md` §5 for what lowers it. The score is not calibrated.

## Scope

This skill stops at the design. It does not assign teams, sprints, or dates. Offer `/review` for an independent check and `/impact` for any change whose blast radius is unclear.

If the problem spans more than four domains, propose splitting it before designing.
