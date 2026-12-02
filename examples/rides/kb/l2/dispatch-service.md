---
content_type: current-state
state_as_of: 2026-10-01
confidence: declared
owner: dispatch-team
domain: 3 Dispatch
---

# dispatch-service

## Purpose
Picks the driver for each ride request. Backs L1 capability 3, Dispatch.

## Owns
- **All dispatch policy**: which drivers are eligible for a request, in what order they are offered it, and when to give up.
- Dispatch offers and their outcomes.

## Does not own
- Driver eligibility facts (vehicle, documents, products). It reads them from `driver-service`.
- Driver location and state. It reads them from `supply-service`.
- The trip. It publishes an accepted offer; `trip-service` creates the trip.

## Interfaces

### APIs
| Endpoint | Version | Callers | Notes |
|---|---|---|---|
| `POST /v1/offers/{id}/respond` | v1 | Driver app | Accept or decline |

### Events published
| Event | Version | Consumers | Notes |
|---|---|---|---|
| `dispatch.offer-sent.v1` | v1 | supply-service | Moves the driver to `offered` |
| `dispatch.offer-accepted.v1` | v1 | trip-service, messaging-service, supply-service | |
| `dispatch.no-driver-found.v1` | v1 | ride-request-service | After 8 offers or 3 minutes |

### Events consumed
| Event | From | Why |
|---|---|---|
| `ride.requested.v1` | ride-request-service | Starts dispatch |
| `ride.cancelled-by-rider.v1` | ride-request-service | Stops dispatch |

## Data owned
| Table / entity | Store | Key columns | Lands in data lake as | Sensitivity | Retention |
|---|---|---|---|---|---|
| Dispatch offer | PostgreSQL | `offer_id`, `request_id`, `driver_id` | `dispatch_offers` | internal | 2 years |

## Dependencies
| Depends on | Interface | Critical path | Retry / fallback |
|---|---|---|---|
| supply-service (`GET /v1/nearby-drivers`) | REST | yes | None. Dispatch retries every 5 seconds until the 3-minute limit |
| maps-service (pickup ETA for each candidate) | REST | yes | Straight-line distance × 1.4 |
| driver-service (product eligibility) | REST | yes | Cached for 10 minutes |

## Configuration
Offer timeout (15 seconds), maximum offers (8), and search radius per market are `config-service` entries.

## Current vs. target
> **CURRENT** — Each request is offered to one driver at a time: the eligible available driver with the lowest pickup ETA. An offer expires after 15 seconds.

> **DIRECTIONAL** — Rating-weighted dispatch: weigh driver rating alongside ETA.

> **GAP** — dispatch-service does not receive driver ratings today. `driver.rating-updated.v1` goes only to driver-service.

## Gotchas
- `dispatch_offers.response = 'expired'` has only been written since 2026-03-01. Before that, expired offers have a null response.
- Eligibility is cached for 10 minutes, so a driver whose documents lapse can still be offered rides for up to 10 minutes.
