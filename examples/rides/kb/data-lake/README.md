---
content_type: current-state
state_as_of: 2026-10-01
confidence: declared
---

# Data Lake — Rides Marketplace

Start here for any data question. This directory records what is true when you actually query a table: its grain, its partition, which ID each column holds and in what format, and above all **how tables join, and which joins do not work**.

| File | Answers |
|---|---|
| [`joins.yaml`](joins.yaml) | How do I join A to B, and does that join work? Includes joins that fail (`works: false`) |
| [`keys.yaml`](keys.yaml) | Which column holds this ID, in what format, and which look-alikes to avoid |
| [`tables/`](tables/) | Grain, partition, producer, consumers, and unreliable columns for each table |

## How to answer a data question

1. **Find the IDs** in `keys.yaml`. Read each one's `traps`.
2. **Find the route** in `joins.yaml` by chaining `works: true` entries. If the only route goes through a `false` or `untested` join, say so instead of guessing (rule R8).
3. **Check each table** in `tables/` for its partition filter and unreliable columns.
4. **Query each hop by its own key**, then assemble the results. One large join across the chain multiplies rows where a hop is one-to-many.

## Table aliases

| Alias | Physical table | Produced by |
|---|---|---|
| `ride_requests` | `rides.ride_requests` | ride-request-service |
| `dispatch_offers` | `rides.dispatch_offers` | dispatch-service |
| `trips` | `rides.trips` | trip-service |
| `payments` | `rides.payments` | payment-service |
| `payout_lines` | `rides.payout_lines` | payout-service |
| `ratings` | `rides.ratings` | rating-service |
| `messages` | `rides.messages` | messaging-service |
| `drivers` | `rides.drivers` | driver-service |
| `online_periods` | `supply.online_periods` | supply-service |

