---
content_type: current-state
state_as_of: 2026-10-01
confidence: declared
owner: comms-team
domain: 5 Rider–driver messaging
---

# messaging-service

## Purpose
Lets a rider and driver reach each other during a ride, by chat or by a masked phone call. Backs L1 capability 5.

## Owns
- Message threads and messages.
- Masked calling sessions with the telephony provider.

## Does not own
- **Dispatch or trip decisions.** Nothing in this service may change who gets a ride, in what order, or at what price. If something said in chat should change dispatch, it has to become data that `dispatch-service` owns (see `boundaries/messaging-dispatch.md`).

## Interfaces

### APIs
| Endpoint | Version | Callers | Notes |
|---|---|---|---|
| `POST /v1/threads/{id}/messages` | v1 | Rider app, driver app | |
| `POST /v1/threads/{id}/call` | v1 | Rider app, driver app | Starts a masked call |

### Events published
| Event | Version | Consumers | Notes |
|---|---|---|---|
| `message.sent.v1` | v1 | none today | Metadata only: thread, sender role, timestamp. Never the message body |

### Events consumed
| Event | From | Why |
|---|---|---|
| `dispatch.offer-accepted.v1` | dispatch-service | Opens a thread keyed by `request_id` |
| `trip.started.v1` | trip-service | Attaches `trip_id` to the thread |

## Data owned
| Table / entity | Store | Key columns | Lands in data lake as | Sensitivity | Retention |
|---|---|---|---|---|---|
| Message | DynamoDB | `thread_id`, `request_id`, `trip_id` | `messages` (no body) | restricted (body), internal (metadata) | 90 days |

## Dependencies
| Depends on | Interface | Critical path | Retry / fallback |
|---|---|---|---|
| Telephony provider | REST | yes, for calls | Show the rider "call unavailable, use chat" |

## Current vs. target
> **CURRENT** — A thread opens when a driver accepts and closes 30 minutes after the trip ends.

## Gotchas
- **Most messages have no `trip_id`.** It is attached at pickup, and most messages are sent before pickup ("I'm outside"). Earlier messages are not back-filled. Join by `request_id`.
- Message bodies never reach the data lake.
