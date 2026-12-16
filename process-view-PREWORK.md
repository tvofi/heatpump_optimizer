# Process view: pre-work for R11-OWNER-SETUP-PROCESS-VIEW (owner order 2026-12-15)

Read after `process-view-REFERENCE.md`. Private and out of tree: copy no entity id from here
or from the prototype into the repository. Measured against the installed optimizer v10.4.11
and the owner's live prototype card v4.1.1 (`process-view-prototype.js`).

## 1. The population the view must draw (from topology.py, v10.4.11)

Place-level edges come from `topology.layout_edges(key, two_zone, wood, dhw_coil, dhw, combi)`;
validity from `const.topology_layout_valid` (two_tank_4way: valve + two zones + wood probe;
valve_upper_direct_slab: valve + two zones + no wood probe; slab_shunt: never selectable,
drawable only). Enumerating flags under those rules gives 41 cells:

| layout | cells | what is distinctive |
|---|---|---|
| no_valve | 14 | no valve; the tank is a pass-through; wood folds into the buffer (`wood_tank -> buffer_tank`) |
| single_tank_valve | 14 | one valve on one shared flow; wood folds into the buffer |
| two_tank_4way | 4 | wood tank beside the buffer, a 4-way valve drawing both, both floors from the valve; optional coil `wood_tank -> dhw_tank` |
| valve_upper_direct_slab | 3 | valve on the upper floor only; `buffer_tank -> lower_zone` direct |
| slab_shunt | 6 | a second shunt place `slab_shunt` on the lower floor (drawable, not modelled) |

Hot water on every layout: `heat_pump -> dhw_tank` (separate tank via diverter), or
`buffer_tank -> dhw_tank` when the store is a combi. Places: heat_pump, buffer_tank, wood_tank,
mixing_valve, slab_shunt, dhw_tank, upper_zone, lower_zone, outdoor, floor_loop (slot homes,
`POSITION_PLACES`). Emitters per zone: `setup_topology.zone_emitters`.

## 2. What the published topology does NOT say (the design must decide)

Edges are place-to-place. They carry no ports, no pipe junctions, no pumps, no diverter.
The owner's install has port-level facts no edge encodes: tanks joined in parallel by a top
and a bottom pipe; all ports on the tank fronts; the 4-way valve drawing each tank's middle
port plus the bottom pipe through a T; the HP inlet as a T on the bottom pipe; port A teeing
into the buffer's middle port; house and jacket returns into the bottom pipe. Two options:
(a) a small set of per-layout default plumbing templates, honest about being typical; or
(b) optional "plumbing detail" answers in the config (tank coupling: separate | parallel top
and bottom; HP inlet: buffer bottom | bottom pipe; DHW heat: jacket | coil | combi), which
R11-OWNER-TWO-TANK-COUPLING-COP also needs for its coupling term. Recommend (b) with (a)
as each answer's default, so the model and the drawing read one declaration. OWNER RULING
2026-12-15: these answers are edited in the card's setup tab (ease of use), saved through
apply_topology like the layout and positions; see carry-pipework-in-card.txt.

Also missing from what a frontend can read (R11-OWNER-TOPOLOGY-ROLE-SLOTS fixes this): the
HP supply, return and thermal power, the flow meters, house return, duty, pumps, valve
command and position. The prototype carries these as card-config `fallback_entities` until
they are published. The DHW set-point value is published (`dhw_temperature` sensor attribute
`dhw_setpoint`); the optimizer's own entities are findable by platform + translation_key.

## 3. Live prototype against the population (`process-view-matrix-test.js`)

Run in the browser on the dashboard: it injects each cell's topology into the live card.
Result 2026-12-15: 41/41 cells render without error; presence is right (wood, valve, DHW,
A/B diverter, zones appear and disappear with the edges). Geometry is NOT generalized: every
cell is drawn with the owner's plumbing. Concrete wrong drawings found:
- no_valve with wood: draws the parallel pipes and "wood tank middle port -> 4-way valve"
  although there is no valve; should be the wood chain into the buffer, emitters off the tank.
- single_tank_valve / any combi: the `buffer_tank -> dhw_tank` edge is not drawn (only cold in
  and hot out); the single valve is labelled a 4-way valve.
- valve_upper_direct_slab: the lower floor is fed from the valve; the edge says buffer direct.
- slab_shunt: the shunt place is never drawn (6 cells).
- two_zone=false hides the lower floor correctly; emitter type per zone is honoured.
The flow model (`process-view-flow-test.js`, 8 run-state scenarios) balances mass at every
junction on the owner's geometry only; its junction list is hard-coded to that geometry.

## 4. Suggested shape of the generalized renderer

- Compose the drawing from the declaration, not from a picture: a place grid (sources left,
  stores centre, valves, zones right, DHW below) and a router that draws each edge between
  named ports, inserting Ts where several edges meet one port and bridges where routes cross.
- Derive the flow network from the same graph: nodes = ports and Ts, branches = pipes; solve
  mass conservation per node with measured flows pinned and the documented estimates for the
  rest (prototype's model, REFERENCE.md); animate each branch from its solved flow. One graph
  for drawing, flows and tests means a new layout is a new declaration, nothing else.
- Run state from what the pump does (duty sensor > pump mode > outlet clearly above both
  stores), never from `dhw_heating_active` alone: it stays true while the pump serves space
  heating (measured 2026-12-15).
- Tests: the matrix in section 1 headless (render, no overlap, every edge drawn, no extra
  device), mass balance per cell and run state, the owner's install pinned as a golden.

## 5. Live dashboard (owner's own, not the repository)

The prototype re-reads `setup_topology` on every state push and re-renders when its signature
changes, so an options change in the optimizer reaches the dashboard without a reload. Until
this group lands it stays a one-install drawing for other layouts (section 3).

## 6. Population gap (owner, 2026-12-15)

The 41 cells above are only what `layout_edges` can express. The supported-installs registry
and the D12 axes are wider: no or small buffer, generic external heat without a wood tank, PV,
cooling, the hybrid series source, a masonry heater, combi types, room lists and port-level
plumbing have no place or edge today. Folded into this group as a carry
(`carry-setup-population.txt`): extend the setup vocabulary first, then draw from it.
