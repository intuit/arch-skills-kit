---
content_type: mixed
status: accepted
date: 2026-04-15
deciders: rider-team, platform architecture
---

# D-001: Freeze ride-request v1; retire it by adoption, not by date

## Context
Scheduled rides and rider preferences need a richer request than v1 can carry. v2 was built for them. Rider app versions below 6.0 cannot be upgraded remotely and still send about 18% of requests through v1.

## Options
| Option | For | Against |
|---|---|---|
| Retire v1 on a fixed date | Clear deadline | Strands riders who cannot update their app |
| Keep v1 in step with v2 | No riders lost | Every change done twice |
| Freeze v1; retire it when its share falls below 2% | No riders stranded; no new work on v1 | Features on v2 only, so v1 riders miss them |

## Decision
Freeze v1: no new fields or behavior. New features go into v2 only, and each design must say what v1 riders get instead. Retire v1 when it carries under 2% of requests for four consecutive weeks.

## Consequences
Every new request field needs a statement of what happens to v1 traffic (rule R5). v1 requests are recorded with product 'standard' in the data lake.

## What was built
> **CURRENT** — v1 is frozen. v2 carries about 82% of requests.

> **GAP** — There is no dashboard tracking v1's share against the 2% threshold.
