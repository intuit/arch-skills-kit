---
content_type: current-state
state_as_of: 2026-10-01
confidence: declared
owner: platform-team
domain: 13 Configuration
---

# config-service

## Purpose
Lets behavior change without a deploy. Backs L1 capability 13, Configuration.

## Owns
- Markets and their currencies.
- Products (standard, XL, comfort) and each product's vehicle requirements.
- Fare rates, minimum fares, and surge caps per market and product.
- Cancellation policies.
- Dispatch parameters (offer timeout, maximum offers, search radius).
- Feature flags.

## Does not own
- The logic that uses the configuration. Each owning service interprets its own entries.

## Interfaces

### APIs
| Endpoint | Version | Callers | Notes |
|---|---|---|---|
| `GET /v1/config/{namespace}` | v1 | Every service | Services cache it and refresh every 60 seconds |

## Configuration
Changes are versioned and promoted from dev to staging to production. A change reaches production services within 60 seconds of promotion.

## Current vs. target
> **CURRENT** — A new product is a configuration entry: product code, fare rates, and vehicle requirements expressed in the attributes driver-service already knows.

## Gotchas
- A product's vehicle requirements can only use attributes driver-service already models (see its GAP).
