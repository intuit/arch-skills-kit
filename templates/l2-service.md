---
content_type: current-state
state_as_of: YYYY-MM-DD
confidence: stub          # code-read | declared | derived | stub
owner: <team>
domain: <L1 domain>
---

# <service-name>

## Purpose
<Two or three sentences: what it does and which L1 capability it backs.>

## Owns
<The decisions and data this service is the authority for. Anything not listed here, it does not own.>

## Does not own
<The nearby things people wrongly put here, and who owns them instead.>

## Interfaces

### APIs
| Endpoint | Version | Callers | Notes |
|---|---|---|---|

### Events published
| Event | Version | Consumers | Notes |
|---|---|---|---|

### Events consumed
| Event | From | Why |
|---|---|---|

## Data owned
| Table / entity | Store | Key columns | Lands in data lake as | Sensitivity | Retention |
|---|---|---|---|---|---|

## Dependencies
| Depends on | Interface | Critical path | Retry / fallback |
|---|---|---|---|

## Configuration
<What behavior is configurable, and where the configuration lives.>

## Current vs. target
> **CURRENT** — <what exists>

> **DIRECTIONAL** — <what is planned>

> **GAP** — <what is missing>

## Gotchas
<Behavior a reasonable engineer would get wrong: legacy paths still carrying traffic, fields that mean something other than their name, status values that do not mean what they say.>

## L3 pointers
<Paths to contracts or code excerpts under kb/l3/, if any.>
