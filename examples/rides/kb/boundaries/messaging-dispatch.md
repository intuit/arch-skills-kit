---
content_type: mixed
state_as_of: 2026-10-01
---

# Boundary: Messaging ↔ Dispatch

## The question this settles
Something a rider or driver says in chat should change who gets offered a ride, or in what order. Where does that logic go?

## Ownership
| Concern | Owner | Not the owner | Why |
|---|---|---|---|
| Which driver is offered a request, and in what order | `dispatch-service` | `messaging-service` | Dispatch policy must live in one place, or no one can explain why a driver got a ride |
| What the rider needs from the ride (vehicle, accessibility, pickup notes) | `ride-request-service` | `messaging-service` | It is a property of the request, known before any chat exists |
| The conversation itself | `messaging-service` | anyone else | |

## The seam
> **CURRENT** — messaging-service publishes `message.sent.v1` with metadata only (thread, sender role, time). Nothing consumes it. Dispatch reads nothing from messaging.

> **DIRECTIONAL** — If a signal from chat must reach dispatch, it becomes structured data owned by the service that owns the concept (usually a field on the ride request), and dispatch-service reads it from there.

> **GAP** — There is no structured way to record a rider's needs after the request is created.

## Common mistakes
- Adding "if the rider mentions X, re-dispatch" inside messaging-service.
- Having dispatch-service read message bodies. Bodies are restricted data and never leave messaging-service.

## Precedent
None yet.
