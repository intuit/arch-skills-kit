---
content_type: current-state
state_as_of: 2026-10-01
confidence: declared
---

# L1 Capability Map — Rides Marketplace

> A ride-hailing marketplace. Riders (demand side) request rides; drivers (supply side) go online and accept them; dispatch matches the two in real time. Always loaded.

The platform has two planes and shared capabilities:

- **Rider plane** (domains 1–7): a rider requests a ride and gets a fare, dispatch finds a driver, the trip runs, and afterwards the rider pays and rates.
- **Driver plane** (domains 8–10): a driver is onboarded, goes online, and is paid.
- **Shared** (domains 11–13): accounts, maps and ETAs, and configuration.

Every service's data lands in the data lake. Tables, identifiers, and joins are in `data-lake/`.

---

## Rider plane

### 1. Ride requests
**Purpose:** Capture what the rider wants: pickup, drop-off, product, and when.

| Capability | Service | Notes |
|---|---|---|
| Ride request creation | `ride-request-service` | Owns the ride request. Two API versions carry traffic (see its L2) |
| Scheduled rides | `ride-request-service` | v2 API only |

### 2. Pricing
**Purpose:** Tell the rider what the ride will cost before they request it.

| Capability | Service | Notes |
|---|---|---|
| Fare quotes | `pricing-service` | Base + distance + time, times the zone's surge multiplier. A quote is valid for 5 minutes |
| Surge | `pricing-service` | Recomputed per zone every 2 minutes from open requests and available drivers |
| Products, fare rates, surge caps | `config-service` | Per market. Configuration, not code |
| Upfront fares for scheduled rides | `pricing-service` | **DIRECTIONAL** — scheduled rides are priced at pickup today |

### 3. Dispatch
**Purpose:** Pick the driver for a ride request.

| Capability | Service | Notes |
|---|---|---|
| Driver selection and offers | `dispatch-service` | **Owns all dispatch policy.** Offers the request to the eligible driver with the lowest pickup ETA |
| Rating-weighted dispatch | `dispatch-service` | **DIRECTIONAL** — not built |

### 4. Trips
**Purpose:** Run the ride from acceptance to drop-off.

| Capability | Service | Notes |
|---|---|---|
| Trip lifecycle | `trip-service` | Owns the trip: accepted, arrived, in progress, completed, cancelled |
| Cancellation fees | `trip-service` | Applies the cancellation policy from `config-service`; `payment-service` charges it |

### 5. Rider–driver messaging
**Purpose:** Let the rider and driver reach each other during a ride.

| Capability | Service | Notes |
|---|---|---|
| In-ride chat and masked calling | `messaging-service` | Owns messages. Does **not** own dispatch or trip decisions |

### 6. Payments
**Purpose:** Charge the rider and refund them when owed.

| Capability | Service | Notes |
|---|---|---|
| Authorize, capture, refund | `payment-service` | Uses an external payment provider |

### 7. Ratings
**Purpose:** Let riders and drivers rate each other after a trip.

| Capability | Service | Notes |
|---|---|---|
| Two-way ratings | `rating-service` | A driver's rating is the average of their last 500 rated trips |

---

## Driver plane

### 8. Driver onboarding and eligibility
**Purpose:** Who each driver is, what they drive, and which products they may serve.

| Capability | Service | Notes |
|---|---|---|
| Driver profiles, documents, vehicles | `driver-service` | System of record for drivers and their IDs |
| Product eligibility | `driver-service` | Which products (standard, XL, …) a driver's vehicle qualifies for |
| Driver tiers | `driver-service` | **DIRECTIONAL** — planned here; not built |

### 9. Driver supply
**Purpose:** Which drivers are online, where they are, and whether they are free.

| Capability | Service | Notes |
|---|---|---|
| Online status and location | `supply-service` | Drivers send a location ping every 4 seconds while online |
| Driver state | `supply-service` | Available, offered, on trip |

### 10. Payouts
**Purpose:** Pay drivers for completed trips.

| Capability | Service | Notes |
|---|---|---|
| Weekly payouts and instant cash-out | `payout-service` | One payout line per trip |

---

## Shared

### 11. Accounts
**Purpose:** Sign-in and identity for riders and drivers.

| Capability | Service | Notes |
|---|---|---|
| Rider and driver accounts | `account-service` | One person can hold both a rider and a driver account |

### 12. Maps and ETAs
**Purpose:** Where things are and how long it takes to get there.

| Capability | Service | Notes |
|---|---|---|
| Geocoding, routes, ETAs | `maps-service` | Uses an external map provider |

### 13. Configuration
**Purpose:** Let behavior change without a deploy.

| Capability | Service | Notes |
|---|---|---|
| Markets, products, fare rates, surge caps, cancellation policies, feature flags | `config-service` | Versioned, and promoted through environments |

---

## Data consumers

These read the data lake, not the services. They appear in `data-lake/tables/` under `consumed_by`.

| Consumer | Kind | Owner | Reads |
|---|---|---|---|
| `marketplace-health-dashboard` | dashboard | operations-team | ride requests, dispatch offers, trips, online periods |
| `driver-earnings-reconciliation` | report | finance-team | trips, payments, payout lines |
| `dispatch-model-training` | model | dispatch-team | dispatch offers, trips, ratings |

---

## Service index

| Service | Domain | Owner |
|---|---|---|
| `ride-request-service` | 1 Ride requests | rider-team |
| `pricing-service` | 2 Pricing | pricing-team |
| `dispatch-service` | 3 Dispatch | dispatch-team |
| `trip-service` | 4 Trips | trips-team |
| `messaging-service` | 5 Messaging | comms-team |
| `payment-service` | 6 Payments | payments-team |
| `rating-service` | 7 Ratings | trips-team |
| `driver-service` | 8 Driver onboarding | driver-team |
| `supply-service` | 9 Driver supply | supply-team |
| `payout-service` | 10 Payouts | payments-team |
| `account-service` | 11 Accounts | identity-team |
| `maps-service` | 12 Maps and ETAs | maps-team |
| `config-service` | 13 Configuration | platform-team |
