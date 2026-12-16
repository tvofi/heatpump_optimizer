Design review: revise 108352785e210dc5da6d4c749db4d96519fb9789 privacy

Round 4, reviewed from a detached worktree at 108352785e. The change since 200aab2d16 is to design.md only. Mocks 1 and 2 were rendered headless in Chromium and compared with mock H (f135ae34) and with the reference hydraulics (d34445d9a6, process-view-REFERENCE.md "Owner's hydraulics"). There is no code, so vacuous_probe does not apply.

## Revise point

- privacy: design.md:398. The note says no install-specific value enters the tree, then quotes two of them: "47.97 kWh" and "750 L". The note sits on a pushed ref of a public repository. The owner acceptance (22:38Z/23:05Z order, binding on this seat) says to revise a note that copies any install-specific value. Fix: name the values by kind, not by value. For example, "the prototype's stored-energy figure, its tank volumes, its building-model constants, its burn-window times and any place name". Then make the (a) null-control scan load that list from the out-of-tree reference at test time, or state it as kinds, so no literal is committed. The same sentence was already in 200aab2d16 and 4a7a894f25, so the approval at 4d36349c56 missed it. No other entity id or install value is in the note: a scan for HA entity-id patterns found none, and the mock values are synthetic.

## Owner acceptance, checked against the note

- 22:38Z, SCADA-like plant overview with real symbols in the integration's voice: met.
  - Mock 1 draws P&ID valves: a 4-way and a 3-way diverter, each with an actuator.
  - It draws domed tanks with strata and front ports, a boiler cabinet with flue and fire window, an outdoor unit, pumps with run rings, radiators and an underfloor serpentine.
  - Paint is `--hpo-*` only. The extractor found no hex outside the theme blocks. §2b, §6(4).1-3 and C1's symbol-presence rule pin all of this.
- 23:05Z, "heavily inspired by H": met. The plant room is left and the house section with floors is right. Pipes are fat, ramp-coloured and carry dots, with few large figures and `--hpo-ok` rings (§2b canvas template, mock 1).
- 23:05Z, KPI strip: met. §2b's tile table is derived from `plant`, reuses `.tile`, and keeps `tilesHtml` byte-identical as the null control.
- "No grid": met. There is one `--hpo-surface` rect and no `<pattern>`. §6(4).8 asserts it with a `<pattern>` perturbation. Neither mock has a pattern element.
- 23:05Z, the owner's hydraulics render correctly: met. Every reference bullet maps to an assertion in §6(a) 1-9, and mock 1 draws each:
  - both U-shaped coupling pipes on the front faces;
  - the 4-way drawing both mid ports plus a bottom-pipe T, feeding both floors in parallel through one T;
  - diverter A teeing into the buffer mid-port pipe between the port and the valve, and B to the jacket;
  - the HP inlet at a bottom-pipe T;
  - the zone and jacket returns joined by a T into the bottom pipe;
  - cold in through the wood coil to the DHW tank;
  - the boiler loop top-in and bottom-out through its charging pump.

  Six perturbations pin it. The jacket-against-coil fact gets a display-only plumbing answer (§2, alternative 5), routed to the coupling group by carry.
- 23:05Z, fully generalised: met. Geometry is a function of `plant` alone. Three tests pin it: (b1) locality over every enumerated cell, (b2) the owner fixture byte-equal to its enumerated cell, and (b3) a source check refusing `layout`, entity-id and part-id literals and free numerics. Each test has a perturbation. Alternative 11 records why a hand-placed owner drawing loses.

## Steps 1-6

- Seam: P1 is additive `plant` in topology.py, and P2 is card-only and reads `setup_topology` and `hass.states`. Unchanged since 200aab2d16.
- D12 matrix §5: it gains the exchanger row and the KPI-strip row, and every other row stands. Unreached rows are named with reasons: masonry heater, potable draw and valve position feedback.
- Evidence: the (a) assertions can fail today because the view does not exist. The previous note's motion contradiction is resolved: design.md:178 animates every pipe with |ṁ| ≥ 0.01, measured included, and §6(4).6 has the perturbation for it.
- Siblings and cost: unchanged. `after:` names both predecessors (§7), and the orchestrator decides the M + L split.

## Notes for the fixer

- The owner's reference install has its valve actuator offline, at a manual position. Mock 1 labels the valve "42 % set". Under §2a, `set` means a commanded position from `mixing_valve_write_entity`. While the online entity reads offline, show the position as unknown or manual and the state as offline, not as a set value. Add an assertion beside §6(a) 3. Carry: R11-OWNER-SETUP-PROCESS-VIEW (item valve-offline-set)

## Decisions

- Packaging is in-card, and no owner ruling is owed before the fixer.
- The M + L split stays with the orchestrator.
