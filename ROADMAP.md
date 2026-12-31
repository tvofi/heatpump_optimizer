# Roadmap

Where the integration is heading, by what it will do. Each entry names what has
to exist before it can start. Nothing here is a commitment to a date or an order.

For what the integration does today and what it does not, see the
[README](./README.md) and its [Known limitations](./README.md#known-limitations).

## Zone groups

Split a house into a few zone groups, for example a ground floor and an upper
floor. Each group has its own thermal state in the model, and the number of
groups is not fixed at two: groups are indexed, so a house can have as many as
it needs.

This is stage A, the work of development round 12. The model, the solver, the
learners and the setup form to define zone groups are in place. What is still
missing is around them:

**Needs first:**
- The groups shown in Home Assistant, each with its own temperature.
- Evidence from real houses that each group's own heat loss can be told apart
  from the others' using its room history. A group whose heating cannot be told
  apart keeps its share of the house's heat loss.

## One zone per room

Give each room its own zone, and let the integration write each room's
thermostat target as part of the plan. This is stage B, planned for round 13.

**Needs first:**

- The same room-level history and identifiability evidence as zone groups.
- Zone groups, which this builds on.
