---
content_type: mixed
state_as_of: 2026-10-01
---

# Boundary: Trips ↔ Payments

## The question this settles
Who decides how much a rider owes, and who moves the money?

## Ownership
| Concern | Owner | Not the owner | Why |
|---|---|---|---|
| The final fare | `trip-service` (from `pricing-service`) | `payment-service` | The trip knows what happened |
| Cancellation fees | `trip-service`, applying policy from `config-service` | `payment-service` | Deciding a fee is a trip decision |
| Charging, capturing, refunding | `payment-service` | `trip-service` | Only payment-service talks to the payment provider |
| Driver pay | `payout-service` | `payment-service` | |

## The seam
> **CURRENT** — trip-service publishes the amount on `trip.completed.v1` and `trip.cancelled.v1`; payment-service charges it.

> **GAP** — Refunds issued by support tooling go straight to payment-service. trip-service does not learn about them, so a trip's recorded fare can differ from what the rider paid.

## Common mistakes
- Computing a fee or discount inside payment-service.
- Reconciling payments to trips on the receipt number (see `data-lake/joins.yaml`, `payment_to_trip_by_receipt`).

## Precedent
None yet.
