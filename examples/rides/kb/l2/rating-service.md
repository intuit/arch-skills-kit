---
content_type: current-state
state_as_of: 2026-10-01
confidence: declared
owner: trips-team
domain: 7 Ratings
---

# rating-service

## Purpose
Lets riders and drivers rate each other after a trip. Backs L1 capability 7, Ratings.

## Owns
- Ratings (1–5 stars, optional tags) in both directions.
- Each driver's current rating: the average of their last 500 rated trips.

## Does not own
- What a rating is used for. driver-service stores the current rating; dispatch does not use it today.

## Interfaces

### Events published
| Event | Version | Consumers | Notes |
|---|---|---|---|
| `driver.rating-updated.v1` | v1 | driver-service | |

### Events consumed
| Event | From | Why |
|---|---|---|
| `trip.completed.v1` | trip-service | Opens rating for 7 days |

## Data owned
| Table / entity | Store | Key columns | Lands in data lake as | Sensitivity | Retention |
|---|---|---|---|---|---|
| Rating | PostgreSQL | `trip_id`, `author_role` | `ratings` | internal | 3 years |

## Dependencies
None on the request path.

## Gotchas
- Trips that the cleanup job marks `completed` still open ratings. Some one-star ratings are for rides that never happened.
