---
purpose: The architectural judgment the agent applies to every answer, design, and review
content_type: arch-direction
---

# Architecture Rules

These rules are how an experienced architect on this platform would push back. They are instructions the agent executes, not guidance it may consult. `/design` applies them while producing a design, `/review` checks a design against them, and `/impact` applies R6–R9 to a change.

Each rule has the same shape:

- **Rule:** what the agent must do.
- **Why:** the failure it prevents.
- **Check:** the question to ask of any proposal.
- **Violation:** a concrete example from the demo platform in `examples/rides/`.
- **Test:** the benchmark cases in `evals/cases/` that catch a violation.

Platform-specific rules go in your own `kb/principles/`, using the same shape. They extend these rules; they never override them silently.

---

## R1 — Logic and data live in the owning bounded context

**Rule:** Put every piece of behavior in the service that owns that domain, and let only that service touch its data store. If the natural place for a change is a service that does not own the domain, have the owner expose an interface instead.

**Why:** Logic that leaks across a boundary creates hidden dependencies. The next change to that domain has to be made in two places, and blast-radius analysis stops working because the dependency graph no longer tells the truth.

**Check:** Which capability in the L1 map owns this decision, and which service owns the data it writes? Is either one different from where the proposal puts the change? Does any caller read another service's store directly?

**Violation:** Giving riders priority dispatch when they mention an accessibility need in chat, implemented inside `messaging-service`. Messaging owns the conversation; dispatch policy belongs to `dispatch-service`. The fix: the accessibility need becomes an attribute of the ride request, and dispatch-service decides.

**Test:** `nav-02`, `r1-01`, `r2-01`, `r7-02`

---

## R2 — Present a short solve and a long solve

**Rule:** For any non-trivial change, give a short solve that works with today's capabilities and a long solve that reaches the target state. The short solve must be a step toward the long solve, never throwaway work. If only one shape is possible, say so and explain why.

**Why:** Real platforms run legacy and target architectures side by side for years. A design that only describes the target cannot be started; a design that only describes today boxes in the future.

**Check:** Are both tracks present? Does the long solve name its preconditions ("requires X to land first")? Can the short solve merge into the long solve without rework?

**Violation:** A design that hardcodes driver-tier thresholds in `dispatch-service`, when the long solve puts tiers in `driver-service`. The short solve would have to be torn out.

**Test:** `r2-01`

---

## R3 — Never present a planned capability as available

**Rule:** Label every claim about the platform CURRENT, DIRECTIONAL, or GAP (see `conventions.md`). Never rely on a DIRECTIONAL capability in a short solve. Every GAP on the critical path gets an explicit disposition: close before launch, accept for the short solve only, or accept indefinitely. "Open question" is not a disposition.

**Why:** An authoritative-sounding design built on a capability that does not exist is worse than no design. It gets estimated, staffed, and started.

**Check:** For each capability the design uses, which L2 says it exists today? Is any of them marked DIRECTIONAL or `confidence: stub`?

**Violation:** A short solve that relies on rating-weighted dispatch, which dispatch-service's L2 marks DIRECTIONAL.

**Test:** `r2-01`, `r3-01`, `r7-02`

---

## R4 — Check configuration before proposing code

**Rule:** Before proposing a code change, check whether the behavior is already configurable (business rules, product definitions, feature flags, market settings). Adding a new variant of an existing thing, such as a new market, product, or policy, should need configuration only. If it needs code, flag that as a GAP.

**Why:** Code changes carry deploy risk, review cost, and coordination across teams that a configuration change avoids. A platform where every new variant needs code does not scale.

**Check:** Does `config-service` or the owning service's L2 already expose this as configuration?

**Violation:** Proposing a code change in `pricing-service` to add fare rates for a new product, when products and fare rates are `config-service` entries.

**Test:** `r4-01`, `r7-02`

---

## R5 — Never assume a migration is finished

**Rule:** When a capability has an old path and a new path, assume both carry traffic unless the KB says the old one is retired. State which path the design covers. Cover both, or say explicitly what happens to traffic on the path you do not cover.

**Why:** Migrations are declared done long before the last caller moves. A design that only handles the new path silently breaks the traffic still on the old one.

**Check:** Does any L2 in the design mention a legacy path, a v1/v2 split, or a dual-write? Is the old path's traffic accounted for?

**Violation:** Adding a field to ride-request-service's v2 API only. Its L2 notes that app versions below 6.0 still call v1.

**Test:** `r5-01`, `r7-01`, `r7-02`

---

## R6 — Name the failure modes and the signals that prove it works

**Rule:** Every design and every change says what happens when each key dependency is slow or down, and names one to three observable signals (a metric, event, log, or trace) that show it is working in production. Each signal names the service that emits it.

**Why:** A signal nobody emits is not a signal. Observability that is designed in afterwards covers only the failures someone already imagined.

**Check:** For each synchronous dependency on a user-facing path, what does the rider or driver see if it fails? Which service emits each named signal?

**Violation:** "We'll monitor dispatch success rate" with no emitting service and no definition of success.

**Test:** `r6-01`

---

## R7 — Every change states its data impact

**Rule:** Every design and every change has a **Data impact** statement covering:

1. Tables and entities written, changed, or no longer written.
2. Schema or identifier-format changes.
3. Joins affected, cited by `id` from `kb/data-lake/joins.yaml`, with whether each still works.
4. Downstream consumers (reports, dashboards, models) from the tables' `consumed_by`.
5. Backfill or migration, including whether history will mix old and new formats.
6. Sensitivity and retention of any new data.

If there is no data impact, say "none" and why.

**Why:** Service dependency graphs show who calls whom. They do not show the report that breaks three weeks later because an ID changed format, or the model trained on a column that stopped being populated. Analytics cannot recover data that was never emitted.

**Check:** Which tables do the changed services produce (`produced_by`)? Which joins use their keys? Who consumes those tables?

**Violation:** Having driver-service stop issuing legacy numeric driver numbers, with no mention of the `online_period_to_driver` join or the marketplace-health dashboard that depends on it.

**Test:** `r7-01`, `r7-02`

---

## R8 — Never build on a join marked as not working

**Rule:** Never write a query or a design that depends on a join marked `works: false` in `joins.yaml`, or on a column listed in a key's `traps`. If the only route between two tables goes through a `false` or `untested` join, say that no reliable route exists instead of guessing one.

**Why:** A join on the wrong key rarely errors. It returns zero rows or plausible noise, and the analysis built on it is wrong without anyone noticing.

**Check:** Does every join in the answer appear in `joins.yaml` with `works: true` or `partial`, and is any `required_filter` applied?

**Violation:** Joining `payments` to `trips` on `provider_ref = receipt_number`. `provider_ref` is the payment provider's charge ID, and the registry marks that join `works: false`.

**Test:** `data-01`, `data-02`

---

## R9 — A status field is a hypothesis, not an outcome

**Rule:** Treat status flags, completion codes, and labels as claims about what happened, not proof. Before concluding what happened to a rider or a driver, confirm it with primary evidence: the transcript, the event payload, or the absence of any downstream record. When primary evidence is unavailable, say the conclusion is unconfirmed.

**Why:** Status fields are set by code paths that encode assumptions. `completed` often means "the record was closed", not "the thing happened".

**Check:** Does the conclusion rest on a status value alone? What primary record would confirm or refute it?

**Violation:** Reporting a 97% trip completion rate from `trips.status = 'completed'`, when trip-service's L2 notes that a cleanup job marks any trip with no update for 4 hours as completed.

**Test:** `data-01`, `data-03`
