---
content_type: current-state
state_as_of: 2026-10-01
confidence: declared
owner: supply-team
domain: 9 Driver supply
---

# supply-service

## Purpose
Knows which drivers are online, where they are, and whether they are free. Backs L1 capability 9, Driver supply.

## Owns
- Driver online status and online periods.
- Live driver location (a ping every 4 seconds while online).
- Driver state: `available`, `offered`, `on_trip`.

## Does not own
- Who the driver is or what they may serve. That is `driver-service`.

## Interfaces

### APIs
| Endpoint | Version | Callers | Notes |
|---|---|---|---|
| `GET /v1/nearby-drivers` | v1 | dispatch-service | Available drivers near a point. p99 40 ms |
| `POST /v1/drivers/{driver_num}/online` | v1 | Driver app | Keyed by the legacy driver number |
| `POST /v1/drivers/{driver_num}/location` | v1 | Driver app | |

### Events published
| Event | Version | Consumers | Notes |
|---|---|---|---|
| `supply.driver-state-changed.v1` | v1 | pricing-service | |

### Events consumed
| Event | From | Why |
|---|---|---|
| `dispatch.offer-sent.v1`, `dispatch.offer-accepted.v1` | dispatch-service | State changes |
| `trip.started.v1`, `trip.completed.v1`, `trip.cancelled.v1` | trip-service | State changes |
| `driver.eligibility-changed.v1` | driver-service | Removes ineligible drivers from nearby results |

## Data owned
| Table / entity | Store | Key columns | Lands in data lake as | Sensitivity | Retention |
|---|---|---|---|---|---|
| Online period | PostgreSQL | `driver_num`, `online_at` | `online_periods` | internal | 2 years |
| Location pings | In-memory grid + object store | `driver_num` | not landed (raw files, 30 days) | personal | 30 days |

## Dependencies
None on the request path.

## Current vs. target
> **CURRENT** — Everything is keyed by the legacy `driver_num`.

> **DIRECTIONAL** — Key by `driver_id` (see `decisions/D-002`).

> **GAP** — No migration has started. The driver app still sends `driver_num`.

## Gotchas
- `online_periods` has no `driver_id` column. To join it to anything else, go through `drivers.driver_num`.
