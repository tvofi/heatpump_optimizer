# Process view: owner reference install and prototype (out of tree)

Folded into round 11 by owner order 2026-12-15 (groups R11-OWNER-TOPOLOGY-ROLE-SLOTS and
R11-OWNER-SETUP-PROCESS-VIEW). Private material: read it, and copy no entity id, address
or other install-specific value into the repository.

## Prototype

`process-view-prototype.js` (v4.0.0, the `vedpanna-card` custom card on the owner's Home
Assistant). It is a working single-install mimic: a hand-laid SVG at 1200x700, driven by
`setup_topology` (edges, slots, volumes, `zone_emitters`). Study it for the visual language
and the flow model. It is not the generalized design: its geometry is fixed to one plant,
and its presence switches (wood, DHW tank, coil, A/B, valve, two zones) are a partial cover.

The owner accepted, iteratively in one session:
- Equipment drawn as equipment: a wood boiler with a firebox (flames only while burning) and
  a flue; vessels with domed ends filled by a vertical temperature gradient, with a level sight
  glass; a jacketed hot-water tank; the heat pump as an outdoor unit whose fan turns when it
  runs; pump symbols with a run ring; a 4-way valve symbol with an actuator; A/B diverter
  ports lit by position; radiators and an underfloor loop drawn by emitter type.
- Pipes coloured by temperature on one warm ramp (light and dark variants), with a dark casing.
  Flow dashes run only where water moves, at a speed proportional to the mass flow and in its
  direction. Junctions are marked with a dot; crossings that are not junctions get a bridge gap.
- Tag plates for values; an annunciator strip of status lamps; a flows readout saying whether
  each flow is measured, set, assumed or calculated.
- Nothing overlaps: no pipe through a label, no box over another, checked by measuring the
  rendered DOM (bounding boxes and pipe paths sampled along their length), not by eye.
- Phone: the mimic keeps its detail and pans sideways inside the card.

## Owner's hydraulics (reference install, two_tank_4way)

- The wood tank and the heat-pump buffer tank are coupled in parallel: a top pipe (up from both
  front top ports, across, down) and a bottom pipe (down from both front bottom ports, across,
  up), both clearly U-shaped.
- All tank ports used here are on the FRONT face of the tanks (top, middle, bottom).
- The 4-way mixing valve sits between the tanks. It draws from the middle port of each tank,
  and through a T from the bottom pipe (its return/bypass leg). It is motorised but its
  actuator is offline (manual position). It feeds both floors in parallel (upper floor on
  radiators, lower floor on underfloor heating in the slab).
- The heat pump's flow goes through an A/B diverter: port A tees into the buffer tank's middle
  port (the same port the 4-way valve draws from); port B goes to the jacket of the separate
  hot-water tank.
- The heat pump's inflow comes from a T on the bottom pipe.
- The house return and the hot-water jacket return (joined by a T) go into the bottom pipe.
- Cold water passes through a coil in the wood tank (preheat), then into the hot-water tank.
- The wood boiler charges the wood tank (top in, bottom out) through a charging pump.

## Flow model in the prototype (to re-derive, not to copy)

Measured values override every estimate where a sensor exists (flow meters, return
temperatures, valve position, duty sensor, pump state). Otherwise: heat-pump loop m = Q/(cp*dT)
(Q the thermal output, dT supply-return, 5 K assumed when dT < 2 K); house loop constant (a
fixed-speed pump); the 4-way valve's tank share f = (T_out - T_ret)/(T_tank - T_ret); wood
first between the tanks; boiler loop from the wood tank's rise rate at about 10 K over the
boiler; every pipe segment from mass conservation at each T (wood tank, buffer tank, each T
on the bottom pipe and the valve all balance to 1e-6 kg/s in the prototype's checks).

## Pre-work (2026-12-15)

Read `process-view-PREWORK.md` next: the 41-cell population, what the topology cannot express,
the live prototype measured against every cell (`process-view-matrix-test.js`), and a suggested
renderer shape. The prototype file here is now v4.1.1 (entities resolved from the optimizer).
