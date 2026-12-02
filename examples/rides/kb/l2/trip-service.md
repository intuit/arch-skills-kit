---
content_type: current-state
state_as_of: 2026-10-01
confidence: declared
owner: trips-team
domain: 4 Trips
---

# trip-service

## Purpose
Runs a ride from the moment a driver accepts until drop-off. Backs L1 capability 4, Trips.

## Owns
- The trip, its ID (`trip_id`, `trp_` + 12 base36 characters), and its status.
- The rider-facing receipt number.
- Applying the cancellation policy and deciding the cancellation fee.

## Does not own
- Moving money. It tells `payment-service` what to charge.
- The cancellation policy itself. That is a `config-service` entry.

## Interfaces

### APIs
| Endpoint | Version | Callers | Notes |
|---|---|---|---|
| `POST /v1/trips/{id}/arrived` | v1 | Driver app | |
| `POST /v1/trips/{id}/start` | v1 | Driver app | |
| `POST /v1/trips/{id}/end` | v1 | Driver app | |
| `POST /v1/trips/{id}/cancel` | v1 | Rider app, driver app | |

### Events published
| Event | Version | Consumers | Notes |
|---|---|---|---|
| `trip.started.v1` | v1 | messaging-service, supply-service | |
| `trip.completed.v1` | v1 | payment-service, payout-service, rating-service, supply-service | Carries the final fare |
| `trip.cancelled.v1` | v1 | payment-service, supply-service | Carries any cancellation fee |

### Events consumed
| Event | From | Why |
|---|---|---|
| `dispatch.offer-accepted.v1` | dispatch-service | Creates the trip |

## Data owned
| Table / entity | Store | Key columns | Lands in data lake as | Sensitivity | Retention |
|---|---|---|---|---|---|
| Trip | PostgreSQL | `trip_id`, `request_id`, `rider_id`, `driver_id` | `trips` | personal (route) | 7 years (financial record) |

## Dependencies
| Depends on | Interface | Critical path | Retry / fallback |
|---|---|---|---|
| pricing-service (`POST /v2/fares/final`) | REST | yes, at trip end | Retries for 10 minutes, then charges the quoted fare |

## Configuration
Cancellation policies (grace period, fee) are `config-service` entries.

## Current vs. target
> **CURRENT** — Status moves through `accepted → arrived → in_progress → completed`, or to `cancelled`.

## Gotchas
- **`completed` does not mean the ride happened.** A cleanup job marks any trip with no update for 4 hours as `completed` and sets `closed_by = 'cleanup'`. `closed_by` was only added on 2026-05-01, so older cleanup-closed trips cannot be told apart.
- A trip the driver ends early is also `completed`.
- `receipt_number` is 6 characters, unique only within a market and a calendar year. It is not an ID.
