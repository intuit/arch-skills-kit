---
content_type: current-state
state_as_of: 2026-10-01
confidence: declared
owner: payments-team
domain: 10 Payouts
---

# payout-service

## Purpose
Pays drivers for their trips. Backs L1 capability 10, Payouts.

## Owns
- Payout lines (one per trip) and payouts (weekly batches, or an instant cash-out).

## Does not own
- The fare. It uses the final fare on `trip.completed.v1`.

## Interfaces

### APIs
| Endpoint | Version | Callers | Notes |
|---|---|---|---|
| `POST /v1/cash-out` | v1 | Driver app | Instant cash-out, fee applies |

### Events consumed
| Event | From | Why |
|---|---|---|
| `trip.completed.v1` | trip-service | Creates a payout line: fare minus service fee |
| `payment.captured.v1` | payment-service | Releases the line for payout |

## Data owned
| Table / entity | Store | Key columns | Lands in data lake as | Sensitivity | Retention |
|---|---|---|---|---|---|
| Payout line | PostgreSQL | `payout_line_id`, `trip_id`, `driver_id`, `payout_id` | `payout_lines` | internal | 7 years |

## Dependencies
| Depends on | Interface | Critical path | Retry / fallback |
|---|---|---|---|
| Bank transfer provider | REST | no | Retries daily |

## Gotchas
- Trips closed by trip-service's cleanup job get a payout line with `status = 'held'` until someone reviews them.
