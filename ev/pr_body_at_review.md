R11-D12-cooling-writers (D12 survey pass 2, gap P2-G3, at `handoff-body/r11-d12-survey-p2` 3a1d949694). While the pump's mode reads cooling, three space-circuit writers kept writing, against the policy `supply_hold`'s docstring states ("every other writer keeps its hands off it"): the space circulation pump (switched off on a warm idle step, stopping the circuit that carries the cooling), the heat-curve displace (ECL110 topics and the curve entity, through `async_publish_current_action`) and the mixing-valve `smart_write` target.

**The fix.** One predicate, `pump_arbiter.cooling_mode`, the one the supply switch and the space set-point already read, now gates every space-circuit writer through one coordinator gate, `coordinator._space_let_go` (the plan let go, or cooling). It replaces `_plan_let_go` at the three writers' guards: `_space_pump_to_drive`, `async_publish_current_action` (the displace's one coordinator path: the cycle, the step tick, the climate entity and the peak guard all publish through it) and `_command_valve_target`. Without a hand-back, a pump the heating season had idled off would stay off for the whole cooling season, so what these writers armed is handed back once: `off_restore.register_consumer` takes a `cooling` flag beside `stale`, `off_restore.async_cycle` restores the `cooling=True` keys, and `supply_hold.cycle_pass` (the cycle's cooling pass, the cooling module's own) runs it while `note_cooling` reads cooling, unless the fault hold latches, as the stale hand-back does. The pump goes back on (its neutral), the displace to 0 (ECL110 topic, offset curve) or to the captured baseline (persistent curve), and the valve to the value read before its first write. `docs/configuration.md` ("A pump in cooling is left alone") says so.

**Alternatives and why each lost.** (1) A cooling check in each writer (`heat_curve.publish`, `circulation.command`, `ValveTarget.command`): three copies of one predicate, and the modules have no `ArbiterInputs`; the brief refuses a per-writer copy. (2) Folding cooling into `_plan_let_go`: that predicate also cuts the supply write and the frequency and drives the stale restore of `SUPPLY`; in cooling it would write the supply switch, which the cooling guard forbids, and stop the frequency writer under Cooling + DHW, which the brief leaves a lead. (3) Hands off with no hand-back: the survey's high-severity harm (the circuit carrying the cooling stopped) persists whenever the heating season left the pump off. (4) The hand-back in `_apply_action`: it worked, but cost three coordinator lines and a seam cut; `supply_hold.cycle_pass` already owns the cycle's cooling pass.

**The enumeration rule** (`grep -n register_consumer custom_components/heatpump_optimizer/*.py`, the brief's) returns nine keys (`circulation._register` registers two, `number_restore._register_number_restore` two). Each key's disposition is pinned by the census check in `tests/features_actuation.py`, which compares the disposition table with `off_restore`'s whole registry, so a key added without one refuses:

| key | writer | disposition |
|---|---|---|
| `circulation.SPACE` | space circulation pump | closed here: gated, `cooling=True` |
| `heat_curve.CONSUMER` | curve entity displace | closed here: gated (publish), `cooling=True` |
| `heat_curve.MQTT_CONSUMER` | ECL110 topics | closed here: gated (publish), `cooling=True` |
| `number_restore.VALVE_RESTORE` | valve target | closed here: gated, `cooling=True` |
| `pump_arbiter.SUPPLY` | supply switch | already guarded: `supply_hold.supply_write` |
| `pump_arbiter.CONSUMER` | space set-point | already guarded: `pump_arbiter.desired` returns the baseline row in cooling |
| `pump_arbiter.ROW` (a release) | the arbiter's row | already guarded: `pump_arbiter.desired`, `_mode_for` |
| `circulation.DHW` | hot-water circulation (VVC) | left: it follows the tap-water window schedule, no season's; `cooling=False` |
| `number_restore.FREQUENCY_RESTORE` | compressor frequency | left: the brief's out-of-scope lead (Cooling + DHW serves hot water; `_commanded_split` zeroes space in cooling); `cooling=False` |

**D12 combination matrix** (owner order 2026-12-04/05), each row driven through the production writers (`_update_current_state`, then `_async_step_tail`, the cycle's and the step tick's step writers) at a warm idle step, counting the service calls production sent per surface: the mode slot (Heating, Cool, Cool + DHW, Auto, unmapped) x hot water (off, on) x zones (one, two) x curve surfaces (absent, present) x space circulation pump (absent, mapped) x mixing valve (absent, smart_write) = 160 rows, one check. Expected per row: one write per configured space writer outside cooling, none in cooling, and none to the supply switch. Each row asserts its own preconditions (`two_zone_enabled` and `dhw_enabled` as configured). "Auto" is a label `pump_mode` does not know, so it reads as not cooling, `cooling_mode`'s own decision, not changed here. Further rows: the hand-back (heating arms, cooling restores each once, a second cooling pass writes nothing, the supply switch untouched, back in Heating the writers write again), and the hand-back under the fault hold (held while latched, landing once it clears). Out of the matrix by the brief: an install with no mode entity cannot see cooling (the unmapped rows read as heating, as before).

**D12 gaps outside this scope, by the brief** (none needs a later stage's brief changed, so none is a forward-carry):

- The frequency writer under Cooling + DHW: the brief keeps it a lead (READ only in the survey); its off-restore key is dispositioned `cooling=False` in the census above, so a later fix flips one flag and the census row. Carry: dismissed: the brief routes it as a lead, out of scope
- An install with no mode entity cannot see cooling (`pump_arbiter.cooling_mode` reads no slot): the brief's product request. Carry: dismissed: the brief rules it a product request, out of scope

## Head

`16a625321ea1d15422ffda9eb21319f54525954c` is this PR's head, unchanged: its code was already in it and main merged cleanly, so the orchestrator's script set this body without a push.

3b2cdf007476c1ec00816ee7a2f368efbea25afb is the head, over the merge base 3d17024009 (origin/main at 2026-12-05T16:50Z). The survey harnesses, `tests/features_actuation.py`, `tests/structure.py` and the architecture score were re-run at it. The mutation proofs ran at 19c0b95c41, whose production differs from the head only by the `_COOLING` -> `_COOLING_RESTORES` rename and one docstring sentence; the unpinned-site probes ran at f05a520771. The scoped gate ran at f05a520771, which differs from the head by the triage record and the release keys' explicit `_COOLING_RESTORES` entry (`off_restore.register_release`, re-checked by `tests/features_actuation.py` and the diff-mutant pass at the head): `GATE_SCOPE=auto GOLDEN_MODE=drift bash tests/run.sh` printed `MODE: SCOPED -- 31 script(s) run, 9 scoped out.` and `33 TEST SCRIPT(S) PASSED; 8 SCOPED OUT AND NOT RUN`, rc 0 (golden fixtures compared by `env_drift.py` against origin/main, so the goldens are unchanged). `tools/pr/prepr.sh` ran with `PREPR_SKIP_CLOSURES=1`, the scoped default (`fixer.md` step 5); an earlier full run's closures step re-recorded for 24 minutes and refused on `tests/doc_claims.py` and `tests/features.py`, both repaired here and green in the gate above.

**Test-side edits beyond the new span.** `tests/features.py`'s space-pump fixture (`_r11ar_space_drive`) gains, on its existing line, the arbiter inputs `_space_let_go` reads: a mode slot left unmapped, so it reads not cooling (`features_freeze.py --check`: `FEATURES FREEZE: HOLDS (0 refusal(s))`, no line added). The seven ledger pins whose lines this diff rewrote (`_space_pump_to_drive`, `async_publish_current_action`, `_command_valve_target` GUARD_OFF; `async_cycle` GUARD_OFF and RETURN_DEL; `async_restore` GUARD_OFF and BOOLOP) are dropped; their new lines are listed under `## Unpinned sites`. The cooling table in `off_restore` is `_COOLING_RESTORES`, since `tests/features.py` binds `_COOLING` (`closure.py no-copies`).

## Mutation proof

`python3 tools/audit/seat/mutant_run.py --probe --diff 3d17024009...HEAD --mutant '<m>' --cmd 'env PYTHONPATH=tests/hastub python3 tests/features_actuation.py'`, one call per LINE_REVERT the `--list` draws:

```
PROOF custom_components/heatpump_optimizer/coordinator.py:7471 LINE_REVERT: killed by tests/features_actuation.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/coordinator.py:7515 LINE_REVERT: killed by tests/features_actuation.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/heat_curve.py:180 LINE_REVERT: killed by tests/features_actuation.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/off_restore.py:380 LINE_REVERT: killed by tests/features_actuation.py, which the diff changed; green on the head and on an inert edit
```

The first two revert the displace and valve guards to `_plan_let_go`: the matrix check goes red on the Cool rows. `heat_curve.py:180` drops the ECL110 topic's `cooling` flag: the hand-back and census checks go red. `off_restore.py:380` restores `if not (off or stale)`: the hand-back checks go red. (`circulation.py:84 LINE_REVERT` is also killed, but by a `TypeError` at import, `_register` now taking `cooling`, so it is not counted as a proof.)

The multi-line hunks, mutated by hand through the same instrument, `--probe --spec <spec.json>` (spec sha1 d7449bd5a1682290b4d81758dc9f635ea2c1290f, each `{name, file, old, new}` below), all seven `PROOF ... killed by tests/features_actuation.py, which the diff changed; green on the head and on an inert edit`:

| mutant | edit | checks red |
|---|---|---|
| `space_pump_gate_revert` | `_space_pump_to_drive`: `_space_let_go` -> `_plan_let_go` | matrix, hand-back, fault hold |
| `space_let_go_no_cooling` | `_space_let_go` returns `_plan_let_go(coord)` | matrix, hand-back, fault hold |
| `handback_fault_guard_off` | `cycle_pass` drops `and not fault_hold.held(entry)` | fault hold |
| `handback_deleted` | `cycle_pass`'s `async_cycle` call -> `pass` | hand-back, fault hold |
| `valve_flag_off` | `VALVE_RESTORE` registered `cooling=False` | hand-back, fault hold, census |
| `curve_entity_flag_off` | `heat_curve.CONSUMER` registered `cooling=False` | hand-back, fault hold, census |
| `cooling_filter_ignored` | `async_cycle`'s filter `(cooling and True)` (every key) | hand-back (the supply switch restored), fault hold |

## Null control

- **Failing first.** HEAD's `tests/features_actuation.py` run against the merge base's production (a worktree at 3d17024009 with only that script copied in): the matrix check FAILs with `bad_by_mode={'Heating': 0, 'Cool': 28, 'Cool + DHW': 28, 'Auto': 0, None: 0}`: 56 failing rows, every cooling row with at least one space writer configured (2 modes x 2 x 2 x 7 surface sets), and 0 of the 104 heating, Auto and unmapped rows. Those 104 rows pass at the base: under heating every writer's writes are unchanged. Both hand-back checks FAIL, and the census raises `AttributeError: ... no attribute '_COOLING'`.
- **Goldens.** No golden install configures a mode entity reading cooling, so no fixture's writes move; the scoped gate's `GOLDEN_MODE=drift` run (below) is the measurement.

## Figures

- The survey's harness, `cooling_writers.py` from `handoff-body/r11-d12-survey-p2` 3a1d949694 BODY.md Appendix A (sha1 69fd8399a239ca03ce8a6bf057edf1ebc4a8ac0e), `PYTHONPATH=tests/hastub python3 <dir>/cooling_writers.py`: base 3d17024009 `RESULT writers_acting_in_cooling=3 count` (space pump 1/1, ECL110 topic 2/2, valve 1/1 as cool/heat); head 3b2cdf0074 `RESULT writers_acting_in_cooling=0 count`, the heat column unchanged at both ends (space pump 1, ECL110 topic 2, valve 1, set-point 1, supply 2; curve offset and frequency 0/0 in that plant, which the survey marked unproven).
- `cooling_space_pump.py` (same source, sha1 87d7de5829a00a342a2032cb8e9b3c523ad9bfb8): base `off_writes[cool]=1`, `off_writes[heat]=1`, `off_writes[cool_nocirc]=1`; head `off_writes[cool]=0`, `off_writes[heat]=1`, `off_writes[cool_nocirc]=0`. The null control (heat) is unchanged.
- `python3 tests/structure.py` at the head, against budgets recorded at 3d17024009: `class_excess_loc` 16995 -> 16992, `module_excess_loc` 21671 -> 21670, recorded in `tests/structure_budgets.json`; the rest unchanged.
- `PYTHONPATH=tests/hastub python3 tests/features_actuation.py` at the head: `ALL 105 FEATURE CHECKS (ACTUATION SEAM) PASSED`.

## Unpinned sites

Each killing check below is `mutant_run.py --probe --diff 3d17024009...HEAD --cmd 'env PYTHONPATH=tests/hastub python3 tests/features_actuation.py'` with `--mutant` (GUARD_OFF, RETURN_DEL) or `--spec` (the two BOOLOP rows, `and` -> `or`, spec sha1 2a06fc93d06a270e6a6f04fdbd4f0fe8ee0bfd14), each `PROOF`. The four `stale` CONST_SWAP rows (the stale flags already on main, on lines this diff rewrote) survive `tests/features_actuation.py` and are killed by `tests/features.py`'s R11-SEAM-actuation-release block, `--spec` (sha1 9abc41ef4d3fab68923baebbe2fe9550519075e6) with `--cmd` running `tools/audit/seat/features_block.py --prelude "exec(open(PRELUDE).read())"` over that block, from the marker `R.section("R11-SEAM-actuation-release: one restore owner` to `R.section("N-service-clamp/P1`, PRELUDE written by `features_block.py --emit-prelude` over the same markers: four `PROOF ... killed by tests/features.py`. A `--report-only` pass of every drawn diff mutant against `tests/features_actuation.py` at the head leaves only those four and the triaged one below.

- custom_components/heatpump_optimizer/coordinator.py:3404 GUARD_OFF: killed by tests/features_actuation.py; pinned by mutation-autofix
- custom_components/heatpump_optimizer/coordinator.py:3423 RETURN_DEL: killed by tests/features_actuation.py; pinned by mutation-autofix
- custom_components/heatpump_optimizer/coordinator.py:7471 GUARD_OFF: killed by tests/features_actuation.py; pinned by mutation-autofix
- custom_components/heatpump_optimizer/coordinator.py:7515 GUARD_OFF: killed by tests/features_actuation.py; pinned by mutation-autofix
- custom_components/heatpump_optimizer/off_restore.py:330 BOOLOP: killed by tests/features_actuation.py; pinned by mutation-autofix
- custom_components/heatpump_optimizer/off_restore.py:330 GUARD_OFF: killed by tests/features_actuation.py; pinned by mutation-autofix
- custom_components/heatpump_optimizer/off_restore.py:381 GUARD_OFF: survived; equivalent, triaged in `tests/mutation_ledger/survivor_triage/off_restore.py/async_cycle.GUARD_OFF.4e85e78b.json` (the no-op fast path: with no flag set the `only` map restores nothing)
- custom_components/heatpump_optimizer/off_restore.py:384 RETURN_DEL: killed by tests/features_actuation.py; pinned by mutation-autofix
- custom_components/heatpump_optimizer/circulation.py:84 CONST_SWAP (`stale=True` -> False): killed by tests/features.py; pinned by mutation-autofix
- custom_components/heatpump_optimizer/circulation.py:85 CONST_SWAP (`stale=False` -> True): killed by tests/features.py; pinned by mutation-autofix
- custom_components/heatpump_optimizer/number_restore.py:37 CONST_SWAP (`stale=True` -> False): killed by tests/features.py; pinned by mutation-autofix
- custom_components/heatpump_optimizer/off_restore.py:121 CONST_SWAP (`stale: bool = False` -> True): killed by tests/features.py; pinned by mutation-autofix
- custom_components/heatpump_optimizer/supply_hold.py:268 BOOLOP: killed by tests/features_actuation.py; pinned by mutation-autofix
- custom_components/heatpump_optimizer/supply_hold.py:268 GUARD_OFF: killed by tests/features_actuation.py; pinned by mutation-autofix

## Architecture score

- `coord_footprint` 2472 -> 2473: the one statement of `_space_let_go`, the single gate the three space-circuit writers read in place of three copies of the cooling read; the hand-back itself sits in `supply_hold`, outside the coordinator.

## Red checks

- `tests / mutation`: job 145787133008 (run 47556200427) printed `MUTATION TABLE REFUSED -- 998 unpinned site(s) against 989 at the ratchet base 004f30d3, 9 of them added by this diff`. The cause is the nine new sites this diff adds with no recorded pin, each listed under `## Unpinned sites` with the check that kills it; the four `stale` CONST_SWAP rows and the triaged equivalent are answered there too. `mutation-autofix` pins killed sites by contract (`ci-autofix.md`), and `tests / mutation-pins (1)` is running. The cheaper detector predicted it: `prepr.sh` step 6d (`ci_predict.py`), already in every fixer's path at no added standing cost. The red is the pin step's, not a defect, so no countermeasure is built.
- `gate`: job 145797416820 (edit-triggered run) printed `FAIL run(s) [47556200427] at this head are still being judged; their gate decides`. That run is still in progress, so this red defers to it and names no defect of its own.

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none


