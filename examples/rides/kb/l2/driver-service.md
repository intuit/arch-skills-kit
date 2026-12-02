---
content_type: current-state
state_as_of: 2026-10-01
confidence: declared
owner: driver-team
domain: 8 Driver onboarding and eligibility
---

# driver-service

## Purpose
The system of record for drivers: who they are, what they drive, and which products they may serve. Backs L1 capability 8.

## Owns
- The driver and their ID (`driver_id`, `drv_` + 10 base36 characters).
- The legacy driver number (`driver_num`, an integer), still issued for every new driver because supply-service keys on it.
- Documents, vehicles, and product eligibility.
- The driver's current rating, as received from rating-service.

## Does not own
- Whether a driver is online or where they are. That is `supply-service`.
- Which rides a driver is offered. That is `dispatch-service`.

## Interfaces

### APIs
| Endpoint | Version | Callers | Notes |
|---|---|---|---|
| `GET /v2/drivers/{id}/eligibility` | v2 | dispatch-service | Products the driver may serve right now |
| `GET /v2/drivers/{id}` | v2 | Driver app, support tooling | |

### Events published
| Event | Version | Consumers | Notes |
|---|---|---|---|
| `driver.eligibility-changed.v1` | v1 | supply-service | |

### Events consumed
| Event | From | Why |
|---|---|---|
| `driver.rating-updated.v1` | rating-service | Stores the current rating |

## Data owned
| Table / entity | Store | Key columns | Lands in data lake as | Sensitivity | Retention |
|---|---|---|---|---|---|
| Driver | PostgreSQL | `driver_id`, `driver_num`, `account_id` | `drivers` | personal | life of account + 7 years |
| Vehicle | PostgreSQL | `vehicle_id`, `driver_id` | not landed | internal | same |

## Dependencies
| Depends on | Interface | Critical path | Retry / fallback |
|---|---|---|---|
| Background-check vendor | REST | no (onboarding only) | Manual review queue |

## Configuration
Each product's vehicle requirements (minimum seats, maximum vehicle age) come from `config-service`.

## Current vs. target
> **CURRENT** — Eligibility is computed from the vehicle's seat count and age against each product's requirements.

> **DIRECTIONAL** — Driver tiers, based on rating and trip count.

> **GAP** — Vehicle attributes are a fixed list in code (seats, age, fuel type). A product that needs a new attribute, such as a wheelchair ramp, needs a code change here before configuration can use it.

## Gotchas
- `driver_num` exists only for supply-service. Everything else uses `driver_id`. Stopping `driver_num` breaks supply data (see `decisions/D-002`).
