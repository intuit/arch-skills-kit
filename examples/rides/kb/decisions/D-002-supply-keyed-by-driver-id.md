---
content_type: mixed
status: accepted
date: 2026-06-10
deciders: supply-team, driver-team, platform architecture
---

# D-002: Key supply data by driver_id

## Context
supply-service predates driver-service's `driver_id` and keys everything by the legacy integer `driver_num`. Every analysis that combines supply with trips, offers, or payouts has to go through `drivers.driver_num`, and driver-service must keep issuing `driver_num` for every new driver.

## Options
| Option | For | Against |
|---|---|---|
| Leave it | No work | driver_num lives forever; supply joins stay indirect |
| Dual-key supply-service (driver_num and driver_id) | Gradual; old data still joins | A period of two keys |
| Switch supply-service to driver_id in one release | Simple end state | Needs a driver app release; breaks history joins |

## Decision
Dual-key. supply-service writes both keys for at least one year, then drops `driver_num`. driver-service keeps issuing `driver_num` until supply-service stops reading it.

## Consequences
Until the migration finishes, stopping `driver_num` in driver-service breaks `online_period_to_driver` and everything that depends on it.

## What was built
> **GAP** — Nothing yet. supply-service and the driver app still use `driver_num` only.
