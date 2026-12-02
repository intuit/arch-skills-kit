---
content_type: current-state
state_as_of: 2026-10-01
confidence: declared
owner: rider-team
domain: 1 Ride requests
---

# ride-request-service

## Purpose
Captures what a rider wants: pickup, drop-off, product, and optionally a scheduled time. Backs L1 capability 1, Ride requests.

## Owns
- The ride request and its ID (`request_id`, `req_` + 12 base36 characters).
- The rider's product choice and scheduled pickup time.

## Does not own
- The fare. It validates a quote from `pricing-service`; it never computes a price.
- The driver. `dispatch-service` picks the driver.
- The trip. `trip-service` creates it after a driver accepts.

## Interfaces

### APIs
| Endpoint | Version | Callers | Notes |
|---|---|---|---|
| `POST /v1/ride-requests` | v1 | Rider app below 6.0 | Immediate rides only. No scheduled time, no product options beyond the product code |
| `POST /v2/ride-requests` | v2 | Rider app 6.0 and later, web | Immediate and scheduled rides; accepts `rider_preferences` |
| `GET /v2/ride-requests/{id}` | v2 | Rider app, trip-service | |
| `DELETE /v2/ride-requests/{id}` | v2 | Rider app | Rider cancels before a driver accepts |

### Events published
| Event | Version | Consumers | Notes |
|---|---|---|---|
| `ride.requested.v1` | v1 | dispatch-service, pricing-service | Pricing uses it as demand for surge |
| `ride.cancelled-by-rider.v1` | v1 | dispatch-service, trip-service | |

### Events consumed
| Event | From | Why |
|---|---|---|
| `dispatch.no-driver-found.v1` | dispatch-service | Marks the request unfulfilled and tells the rider |

## Data owned
| Table / entity | Store | Key columns | Lands in data lake as | Sensitivity | Retention |
|---|---|---|---|---|---|
| Ride request | PostgreSQL | `request_id`, `rider_id` | `ride_requests` | personal (pickup and drop-off locations) | 3 years |

## Dependencies
| Depends on | Interface | Critical path | Retry / fallback |
|---|---|---|---|
| pricing-service (`POST /v2/quotes/{id}/validate`) | REST | yes | None. The request fails and the rider is asked to refresh the fare |
| account-service (rider status) | REST | yes | Cached for 5 minutes |

## Configuration
Which products each market offers comes from `config-service`.

## Current vs. target
> **CURRENT** — v1 and v2 both carry traffic. v1 is about 18% of requests.

> **DIRECTIONAL** — Retire v1 once app versions below 6.0 fall under 2% of requests (see `decisions/D-001`).

## Gotchas
- **v1 is still live.** Any new request field must say what happens to v1 traffic. v1 requests are translated to v2 internally, with the new field left empty.
- `rider_preferences` is a free-form JSON object in v2. Nothing downstream reads it today.
