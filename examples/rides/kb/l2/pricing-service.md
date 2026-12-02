---
content_type: current-state
state_as_of: 2026-10-01
confidence: declared
owner: pricing-team
domain: 2 Pricing
---

# pricing-service

## Purpose
Tells a rider what a ride will cost before they request it. Backs L1 capability 2, Pricing.

## Owns
- Fare quotes and their IDs (`quote_id`). A quote is valid for 5 minutes.
- The surge multiplier for each zone.

## Does not own
- Fare rates, products, and surge caps. Those are `config-service` entries.
- The final charge. `payment-service` charges what trip-service reports.

## Interfaces

### APIs
| Endpoint | Version | Callers | Notes |
|---|---|---|---|
| `POST /v2/quotes` | v2 | Rider app | Pickup, drop-off, product → fare range and `quote_id` |
| `POST /v2/quotes/{id}/validate` | v2 | ride-request-service | Rejects expired quotes |
| `POST /v2/fares/final` | v2 | trip-service | Computes the final fare from the actual route |

### Events published
| Event | Version | Consumers | Notes |
|---|---|---|---|
| `pricing.surge-updated.v1` | v1 | Rider app (via push), marketplace-health-dashboard | Every 2 minutes per zone |

### Events consumed
| Event | From | Why |
|---|---|---|
| `ride.requested.v1` | ride-request-service | Demand for surge |
| `supply.driver-state-changed.v1` | supply-service | Supply for surge |

## Data owned
| Table / entity | Store | Key columns | Lands in data lake as | Sensitivity | Retention |
|---|---|---|---|---|---|
| Quotes | Redis | `quote_id` | **not landed** | internal | 7 days |
| Surge history | PostgreSQL | `zone_id`, `computed_at` | not landed | internal | 90 days |

## Dependencies
| Depends on | Interface | Critical path | Retry / fallback |
|---|---|---|---|
| maps-service (route and ETA) | REST | yes | Straight-line distance × 1.4 |
| config-service (fare rates) | config | yes | Last known version, cached in memory |

## Configuration
Fare rates, minimum fares, surge caps, and the zones each market uses are `config-service` entries. Adding a product or changing rates needs no code.

## Current vs. target
> **CURRENT** — Immediate rides get an upfront quote. Scheduled rides are priced when the trip starts.

> **DIRECTIONAL** — Upfront fares for scheduled rides.

> **GAP** — Quotes are not in the data lake, so the quoted fare cannot be compared with the final fare.

## Gotchas
- The surge multiplier on a quote is the one at quote time. A rider who waits 4 minutes still pays the old multiplier.
