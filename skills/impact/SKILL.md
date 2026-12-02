---
name: impact
description: Assess the blast radius of a change to a service, API, event, config, or table — the services that depend on it, the data path it touches (tables, joins, reports), and how to roll it out safely. Use when someone asks "what breaks if we change X", "blast radius of", "what depends on", "who calls", "impact of", or is about to modify or deprecate a service.
argument-hint: "<the change, e.g. 'driver-service stops issuing legacy driver numbers'>"
---

# /impact

Say what breaks, for whom, and how to ship the change without breaking it.

## Before you start

Read `core/persona.md` and `core/rules.md` from this plugin (two directories above this skill's directory). R5–R8 drive this skill.

Then read the L2 for the service that is changing.

## Steps

### 1. Pin down the change

Classify what is changing: an API, an event, a data store or table, behavior behind an unchanged interface, configuration, or infrastructure. Then classify it as **breaking** (callers must change) or **additive** (backward-compatible). A semantic change behind an unchanged interface is breaking; say so even though no signature changes.

If the change is described too loosely to classify, ask.

### 2. Walk the service path

Search `kb/dependency-graph.yaml`:

- **Direct dependents:** every service whose `depends_on` lists the changed service, event, or table.
- **One hop further:** the dependents of each direct dependent. Stop at two hops unless asked for more.
- **Critical path:** mark any service on a user-blocking path (someone is waiting on the result: a buyer checking out, a provider accepting work, a live transaction).
- **Shared resources:** if the change is to a shared topic, store, or platform service, every consumer is affected at once. Say so.

For each direct dependent, read its L2 and check whether it uses the interface that is changing, whether it has a retry or fallback for this dependency, and whether a feature flag gates the integration.

Report only what the graph and the L2s say. A dependency that is not in the graph is an **unknown**, not "no impact".

### 3. Walk the data path

Required (R7). Service dependency graphs show who calls whom. They miss the report that breaks weeks later.

1. Find the tables the changed service writes: its `writes` in `dependency-graph.yaml`, and entries in `kb/data-lake/tables/` whose `produced_by` names it.
2. For each table, find the joins in `kb/data-lake/joins.yaml` that use its columns. For each join, decide whether the change keeps it working. An ID-format change on either side breaks a `works: true` join unless a `transform` absorbs it.
3. For each table, list its `consumed_by`: reports, dashboards, models, other services.
4. Check `kb/data-lake/keys.yaml` for any identifier the change touches, and whether it creates a new look-alike that belongs in `traps`.
5. Decide whether history will mix old and new formats after the change, and who needs a backfill.

### 4. Check for a second path

Check the L2s for a legacy path, a v1/v2 split, or a dual-write that the change also has to cover (R5).

### 5. Plan the rollout

For each affected service and consumer: can the change ship behind a flag, can old and new versions coexist, and who owns the dependent (the `owner` in its L2 frontmatter)? Propose a deploy order when order matters.

## Output

Use these headings exactly. The evaluation harness checks for them.

### Impact summary
One paragraph: what changes, breaking or additive, how many services and data consumers are directly affected, and whether any are on a critical path.

### Service dependency chain
```
<changed service>
  ← direct dependents
      - service-a  [REST, critical path]
      - service-b  [event]
          ← service-c  [REST]
  → shared resources
      - topic-x → also consumed by service-d
```

### Data path
```
<changed service>
  writes → table_a
      join <joins.yaml id> → still works? yes / breaks / partial
      consumed_by → report-x (owner), model-y (owner)
```

### Per-dependent impact
| Dependent | Kind | Owner | Interface | Breaks if deployed? | Flag-gated? | Action |
|---|---|---|---|---|---|---|
| | service / report / model / join | | | Yes / No / Degraded | | None / Update / Coordinate |

### Rollout recommendation
Deploy order, whether to gate behind a flag, which owners need advance notice, and the backfill plan for mixed history.

### Unknowns
Services or tables missing from the graph, L2s marked `stub`, joins marked `untested`. Each one lowers confidence.

### Confidence
`Confidence: X/10 — <reason>`. Not calibrated.
