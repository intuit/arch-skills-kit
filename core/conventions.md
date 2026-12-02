---
purpose: How to write and label architecture knowledge so an agent can tell what exists from what is planned
applies_to: every file under kb/
---

# KB Conventions

An architecture agent is only as trustworthy as its ability to separate **what the system does today** from **what someone intends it to do**. Architecture discussions mix the two all the time. When an agent does, it produces a confident design built on capabilities that do not exist.

These conventions make the difference explicit in the files themselves.

---

## 1. Label every claim

| Label | Meaning | Use when |
|---|---|---|
| **CURRENT** | Implemented and running today | Describing APIs, data, events, and behavior in deployed code |
| **DIRECTIONAL** | Target state, not built yet | Describing planned capabilities or the intended design |
| **GAP** | A known missing piece between today and the target | Naming something that must be built for the target to work |

In a mixed document, use blockquote callouts:

```markdown
> **CURRENT** — dispatch-service offers each request to the eligible driver with the lowest pickup ETA.

> **DIRECTIONAL** — Dispatch will also weight driver rating.

> **GAP** — dispatch-service does not receive driver ratings today.
```

For a section that is entirely one kind, label the heading: `## Target State — Rating-Weighted Dispatch _(Directional)_`.

**What the labels are for.** They make the state of the system legible to the humans reading an answer. In a controlled ablation on a production platform's KB, removing the labels did not measurably change factual correctness. `evals/ablation/` lets you rerun that experiment on your own KB. We keep them for communication. We do not claim they make the model more accurate.

---

## 2. Frontmatter

Every KB file starts with frontmatter that says what kind of knowledge it holds and how fresh it is.

```yaml
---
content_type: current-state      # current-state | arch-direction | mixed | proposal
state_as_of: 2026-10-01          # the date this was last checked against running code
confidence: code-read            # code-read | declared | derived | stub
owner: dispatch-team             # L2 files only
---
```

| `confidence` | Meaning |
|---|---|
| `code-read` | The author read the code; the content reflects observed behavior |
| `declared` | Taken from docs or the owning team, not checked against code |
| `derived` | Inferred from related facts. The weakest form of evidence |
| `stub` | A placeholder. The agent must say it has no reliable knowledge |

`state_as_of` decays. Treat anything older than six months as unverified.

---

## 3. Record what does not work

Documentation almost always describes the paths that work. The expensive mistakes come from the paths that look like they should work and don't: a join on the right ID in the wrong format, a column that looks like a key and is always null, an endpoint that exists but is not wired to anything.

Write those down as first-class facts:

- In the data-lake registry, a join is `works: true | false | partial | untested`. A `false` entry is as valuable as a `true` one.
- In `keys.yaml`, every identifier lists its `traps`: look-alike columns that silently return zero rows.
- In an L2, a `## Gotchas` section holds behavior a reasonable engineer would get wrong.

## 4. Date observed behavior, not just documents

Facts about runtime behavior (match rates, null rates, value sets) go stale faster than facts about code. Any entry that records observed behavior carries where and when it was observed:

```yaml
verified: {date: 2026-10-01, source: "live query, 1 day sample"}
schema_checked: 2026-10-01   # last DESCRIBE, for table entries
```

An entry with no `verified` block is `untested`. Say so rather than guessing.

---

## 5. Directory intent

| Path | `content_type` | Holds |
|---|---|---|
| `kb/l1-capability-map.md` | current-state | Every capability, grouped by domain, with owning services. Always loaded |
| `kb/l2/<service>.md` | current-state | One file per service: purpose, interfaces, data owned, dependencies, gotchas |
| `kb/l3/` | current-state | Contracts, schemas, and code excerpts. Loaded only for novel integrations |
| `kb/dependency-graph.yaml` | current-state | Service-to-service and service-to-table edges. Search it; never load it whole |
| `kb/data-lake/` | current-state | Physical tables, keys, and joins, including the ones that fail |
| `kb/boundaries/` | mixed | Who owns what at a seam between domains |
| `kb/decisions/` | mixed | Decision records: the rationale (direction) and what was built (current) |
| `kb/principles/` | arch-direction | Platform-specific rules that extend `core/rules.md` |
| `docs/` | proposal | Drafts. **Never cite as fact or as a decision** |

**Rule:** never cite `principles/` as current implementation, and never cite `docs/` as a decision.

---

## 6. Anti-patterns

| Anti-pattern | Problem | Fix |
|---|---|---|
| "pricing-service gives upfront fares for scheduled rides" with no label | Reads as implemented when it is not | Add a `> **GAP**` callout |
| A planned capability described in present tense | The agent treats it as available | Use `> **DIRECTIONAL**` or future tense |
| "As of last quarter…" in prose | Decays silently | Put the date in `state_as_of` |
| A principle ("dispatch should own all driver-selection logic") inside an L2 | L2s describe what is, not what should be | Move it to `kb/principles/` |
| Documenting only the joins that work | The next person tries the broken one | Add a `works: false` entry |
