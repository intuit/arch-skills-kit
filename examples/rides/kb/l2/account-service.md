---
content_type: current-state
state_as_of: 2026-10-01
confidence: stub
owner: identity-team
domain: 11 Accounts
---

# account-service

> **Stub.** Only what other L2s rely on is recorded here. Do not infer anything else about this service.

## Purpose
Sign-in and identity for riders and drivers. Backs L1 capability 11, Accounts.

## Owns
- Accounts (`account_id`) and rider IDs (`rider_id`, `rdr_` + 12 base36 characters).

## Interfaces

### APIs
| Endpoint | Version | Callers | Notes |
|---|---|---|---|
| `GET /v1/riders/{id}/status` | v1 | ride-request-service | Active, blocked for payment, suspended |

### Events consumed
| Event | From | Why |
|---|---|---|
| `payment.failed.v1` | payment-service | Blocks the rider |
