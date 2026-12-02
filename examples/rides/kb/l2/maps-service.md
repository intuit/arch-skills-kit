---
content_type: current-state
state_as_of: 2026-10-01
confidence: declared
owner: maps-team
domain: 12 Maps and ETAs
---

# maps-service

## Purpose
Where things are and how long it takes to get there. Backs L1 capability 12.

## Owns
- Geocoding, routing, and ETAs, backed by an external map provider.
- The zone grid that pricing uses for surge. Each zone has a type: `city`, `airport`, or `event_venue`.

## Interfaces

### APIs
| Endpoint | Version | Callers | Notes |
|---|---|---|---|
| `POST /v1/eta` | v1 | dispatch-service, pricing-service | Batch: up to 50 origins to one destination. p99 120 ms |
| `POST /v1/route` | v1 | pricing-service, driver app | |
| `GET /v1/zones/{lat},{lng}` | v1 | pricing-service | Returns the zone ID and its type |

## Dependencies
| Depends on | Interface | Critical path | Retry / fallback |
|---|---|---|---|
| Map provider | REST | yes | None inside maps-service. **Callers own the fallback** |

## Gotchas
- When the map provider is down, maps-service returns errors; it does not estimate. dispatch-service and pricing-service each fall back to straight-line distance × 1.4.
