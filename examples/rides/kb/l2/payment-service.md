---
content_type: current-state
state_as_of: 2026-10-01
confidence: declared
owner: payments-team
domain: 6 Payments
---

# payment-service

## Purpose
Charges riders and refunds them when owed. Backs L1 capability 6, Payments.

## Owns
- Payments (authorizations, captures, refunds) and their IDs (`payment_id`).
- The relationship with the external payment provider.

## Does not own
- How much to charge. trip-service decides the fare and any cancellation fee.
- Driver pay. That is `payout-service`.

## Interfaces

### APIs
| Endpoint | Version | Callers | Notes |
|---|---|---|---|
| `POST /v1/refunds` | v1 | Support tooling | |

### Events published
| Event | Version | Consumers | Notes |
|---|---|---|---|
| `payment.captured.v1` | v1 | payout-service | |
| `payment.failed.v1` | v1 | account-service | Blocks the rider until they update their card |

### Events consumed
| Event | From | Why |
|---|---|---|
| `dispatch.offer-accepted.v1` | dispatch-service | Authorizes the quoted fare |
| `trip.completed.v1` | trip-service | Captures the final fare |
| `trip.cancelled.v1` | trip-service | Captures any cancellation fee, releases the rest |

## Data owned
| Table / entity | Store | Key columns | Lands in data lake as | Sensitivity | Retention |
|---|---|---|---|---|---|
| Payment | PostgreSQL | `payment_id`, `trip_id`, `provider_ref` | `payments` | restricted (card metadata), internal | 7 years |

## Dependencies
| Depends on | Interface | Critical path | Retry / fallback |
|---|---|---|---|
| Payment provider | REST | yes | Authorization failure: the ride proceeds and the capture is retried for 72 hours |

## Current vs. target
> **CURRENT** — One trip has one or more payment rows: an authorization, a capture, and any refunds.

## Gotchas
- `provider_ref` is the payment provider's charge ID. It is **not** the trip's receipt number, and the two never match.
- `customer_ref` is the provider's customer ID, not the `rider_id`.
