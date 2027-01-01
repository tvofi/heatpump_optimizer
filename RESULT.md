Fix review: merge 99502b7ddffa1e2bcbb0abe0f29607369b8720ac

Round 1. Head 99502b7ddffa1e2bcbb0abe0f29607369b8720ac, compared with 26a3af7748 (main 080843615d merged with 6e0756b625, left out of the delta). Main has not moved; the merge with main is clean.

## What was measured

| question | result |
|---|---|
| Finder's harness (`emitters_multi.py`, unmodified, from the finder's branch), base to head | two-kind installs without a plan 20 of 30 to 0 of 30; its perturbation (one kind a floor) 0 of 18 and its controls 0 of 3 at both ends |
| Houses that solved before, own matrix, every result field compared as hex with the clock pinned | 448 houses: 352 the same, 96 planned for the first time, 0 moved, 0 lost |
| The fixer's null harness, re-run | 68 houses, planned 44 to 68, moved 0, sees a 1e-12 nudge in 64 |
| `env_drift.py --all` against 6e0756b625 | no unclaimed drift, no stale fixture, 57 scenarios |

The own matrix: one and two floors; 5 and 9 emitter lists; valve none, manual, smart_read, smart_write; two-tank with wood, direct slab, layered combi, and buffer at evidence 1; hot water on and off. The plain buffer and no-buffer houses ran in a first matrix without a pinned clock: there the schedules, costs and trajectories were the same, and only `run_why` and `predictive_info` differed, by the time of day they hold.

## The five attacks

1. **The new plan is right.** The steady house was handed to the plant's own step: in 2160 cases (6 emitter mixes, 4 layouts, evidence 0 and 1, 3 weathers, 15 tank levels) and 2916 more with a standing fan or a stopped floor, no air or slab moves faster than 1e-10 K/h. Two kinds that both heat the air, against one of the same total: the reference's start, power and end agree to 1e-12. Plan cost for the day differs by up to 1.7 %; a 1e-12 nudge of the one-kind house moves its own plan by 0.6 %. Floors over the day: upper 18.5 to 21.1, lower 19.3 to 21.4 degC, as in the twins.
2. **Nothing else moved.** See the table.
3. **The sibling copies hold.** `_flow_balance` is given conductances already summed by floor; `_nzone_top_equilibrium` and `sysid._held_groups` map each circuit to its floor. Called for the same mixes in all four valve modes, 576 experiment starts balance to 4e-15 kW, `zone_emitter_heat_kw` agrees with them, 0 errors. Setup, 84 entities and the diagnostics download: no error for these houses.
4. **First hour of control.** smart_write at 06:00 to 07:00: pump on, curve displacement 2, 3, -3, valve target 23. The one-kind twin writes 3, -3 and the same valve target; base already wrote that target without a plan. With the first cycles made to fail as at base and then planning, the two-kind house and its twin make the same writes and hold the same parameters; comfort evidence is 0. This failure was injected in one process over three hours: a store written by the older release and then loaded was not tested.
5. **Solve time.** CPU for a 24 h horizon: G+R with floor 53.9 s against 48.1 s for its twin, G+R on both 79.3 s against 60.1 s. Solver work, a count: +9 % and +2 %. CPU times are from a loaded box; the count is the firmer figure.

## Mutants

Own mutants at head, each against `features_model.py` and `guard_pins.py`; the unmutated tree passes both. Failing as wanted: slab flag read by zone, slab taking all circuits, heat booked against air only, flow not summed by floor. Two pass, and both are equivalent on any house the code can build:
- `into_slab` replaced by `ua`: a kind named twice in a zone is read as one, so a slab has one circuit.
- the open/shut test read against the air for a slab circuit: with one unbent circuit, the slab lies between air and water.

The fixer's mutation table and gate were not re-run and had not been published when this was written.

## Notes

- Note: body-missing: BODY.md and RESULT.md are not on probe/pre-t-hotfix-r13-two-floor-valve (the ref does not exist), so no quoted figure, class rule or carry of the fixer could be checked. The class was opened here instead: no other place in production combines per-circuit with per-floor values without the map.
  Carry: #5138
- Note: gate-unread: the scoped gate for this head was still running. Its result and the mutation table are to be read before the merge.
  Carry: #5138
- Note: simplicity: the shared-slab sum in `_zone_balance` has no reachable house with two circuits on one slab. It is correct and costs nothing.
  Carry: dismissed: correct and harmless
- Note: search-spread: the plan's cost moves by 0.1 to 1.7 % between equal houses, before and after this fix alike.
  Carry: dismissed: existing solver behaviour, not this diff

Instruments under ev/probes are the reviewer's own, except that the live probes drive the finder's plantlib.
