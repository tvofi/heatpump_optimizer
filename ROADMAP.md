# Roadmap

Where the integration is heading, by what it will do. Each entry names what has
to exist before it can start. Nothing here is a commitment to a date or an order.

For what the integration does today and what it does not, see the
[README](./README.md) and its [Known limitations](./README.md#known-limitations).

## Zone groups (Stage A — round 12 plan)

Split a house into indexed zone groups — for example a ground floor, an upper
floor, and an annex — where each group holds one or more rooms from the room
list. Each group has its own thermal state, comfort targets, and emitter share
in the model, and the number of groups is not fixed at two.

In Stage A the integration still writes only to the heat pump: it does not yet
write room thermostats or zone valves. Every Stage A contract is built so Stage
B extends it in place — a single-room group uses the same schema with zero
migration, inter-zone heat transfer stays topology-derived rather than fitted
online, the K-state thermal step is unconditionally stable up to 32 rooms on
Raspberry-Pi-class hardware, compressor electrical draw is separated from
per-group heat allocation, and diagnostics report per-group identifiability,
collinearity, and call share from live installs.

**Needs first:**

- Learning each group's thermal and solar response from the 14 days of
  half-hour room readings the integration already records and reports in
  diagnostics, gated on the room separability and identifiability checks from
  round 11 so collinear groups are held at topology priors rather than
  over-fitted.
- Generalising the two-zone physics, solver objective, configuration flow,
  published payload, and dashboard card to `K` indexed groups while keeping
  single-zone and legacy two-zone behaviour unchanged.

## One zone per room (Stage B — round 13 plan)

Give each controlled room its own single-room zone group without migrating
stored configuration, allocate heat across rooms through an analytic-adjoint or
convex per-room subproblem, and let the integration write, read back, hold, and
restore each room's thermostat (`climate`) or valve target alongside the heat
pump as part of the plan.

**Needs first:**

- Stage A (`Zone groups`), whose indexed group schema, reserved actuation slot,
  unconditionally stable K-state physics boundary, and parameterised actuation
  and restore seams Stage B builds on directly.
- Live per-group identifiability, collinearity, and call-share diagnostics from
  Stage A installs showing when individual rooms are thermally separable enough
  for active per-room control.
