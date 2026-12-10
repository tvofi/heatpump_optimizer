Title for the relay: `R11-MUTPIN-coordinator + R11-MUTPIN-repairs: pin the coordinator.py and repairs.py mutation survivors`

This pull request carries two groups, R11-MUTPIN-coordinator (#4153) and R11-MUTPIN-repairs (#4152), folded by the owner's order (tvofi, 2026-12-09 22:20Z). #4152 closes at this merge.

### R11-MUTPIN-coordinator

Mutation-test debt for `custom_components/heatpump_optimizer/coordinator.py` (R11-MUTPIN-coordinator), built to the approved design `design/r11-mutpin-coordinator` at 3184a6fdc8 (verdict 3c9e00ef427f, `Design review: approve`). Every coordinator.py site the inventory draws now carries a disposition: **kill rate 41 killed / 53 sites in scope; 12 equivalent; 0 gap**. The design projected 43 / 53 with 10 equivalent; the measured figure differs at three sites, under **Departures** below.

What lands:
- The 7 drained kills at 004f30d3f5 (`seats/coordinator` of 3148e34b06), applied with `mutation_table.apply_drained(<dir>, <HEAD>, drain_changed(...))` against this tree, which re-keyed all 7 (`changed`; none dropped): `tests/guard_pins.py` x4, `tests/typing_ruler.py`, `tests/entities.py`, `tests/features.py`.
- `tests/guard_pins.py` section `R11-MUTPIN-coordinator`: 26 checks killing 34 mutants on 29 anchors. Each drives the coordinator method itself (a live coordinator, or the unbound method on a host carrying only what that method reads), asserts the behaviour the mutant breaks as a literal or as the method's own output at a second input, and holds a null arm off the boundary. 29 `killed_by` rows.
- 12 `survivor_triage` `equivalent` rows, each reason written for its anchor and argued against the production readers and Home Assistant's `hass.states`, not the test fakes.
- `tests/mutation_survivors.json`: the module's 7 register rows removed (their sites now carry dispositions).
- One production line (design section 4, 10187): `_contract_comparison`'s `if kwh > 0 and len(costs) > 1:` becomes `if len(costs) > 1:`. `costs` starts with `hourly_spot` alone and each further contract is added only under `kwh > 0`, so `len(costs) > 1` implies `kwh > 0` and the outcome is identical on every input. The two rows naming the old line's text (`BOOLOP` and `GUARD_OFF` `8635e542`, both `tests/features.py`) are deleted, as their text is gone; the new line's `CMP_BOUND` and `GUARD_OFF` (`608c280e`) are killed and pinned here.

Departures from the design's per-site table (each a classification the code forces; raised here for the reviewer):
- **9584 GUARD_OFF (`_entity_state`, `if state is None:`), design K, measured E.** The design's killing argument (Home Assistant's `StateMachine.get(None)` raises) belongs to the guard one line above, `if not entity_id:` (anchor `84888766`, already in `killed_by`), which keeps `None` from ever reaching `hass.states.get`. At 9584 the mutant falls through to `getattr(None, "attributes", None) or {}` and returns `(getattr(None, "state", None), {})` = `(None, {})`, the original's value. The design's proposed check (`_entity_state(None)` returns `(None, {})` and records no lookup; `_resolve_away` completes with no presence entity) cannot fail under this mutant, because the earlier guard returns first.
- **8531 GUARD_OFF (`_on_power_event`, `if new_state is None:`), design K, measured E.** With no new state the mutant runs only reads (`_peak_guard.throttled`, which compares against `_last_event` that only `update()` writes; `_capacity_tariff()`; `_fuse_kw()`) and returns at `state_power_kw(None)`, which is `None` on its first line. No tracker, fold time or guard changes, and nothing raises.
- **8718 GUARD_OFF (`_maybe_run_fuse_advisor`, `if fuse is None:`), design K, measured E.** `_fuse_kw()` is `effective_config.fuse_kw()`, and `effective_config` is `ctx._config`; it is `None` exactly when `main_fuse_amperes <= 0`, and then no `FUSE_LADDER_A` rating (16 to 63 A) is below `amps`, so `smaller` is `None` and the method returns before any store read, advisor write or simulate call.
- **8800 CMP_BOUND (`_outage_dhw_hold`)**: the design's input (cold tank) returns `False` on both arms; the killing input is a warm tank at the hold's end instant.
- **7517 GUARD_OFF (`_command_valve_target`)**: under `tests/harness.py`'s `FakeStates` the mutant's `hass.states.get(None)` returns `None` and the mutant survived; the check drives upstream-shaped states (`StateMachine.get`'s miss retries `entity_id.lower()`, the `tests/ha_contract.py` contract "StateMachine.get(None) raises"), where it raises.

D12 combination matrix (the axes the 26 checks reach; each row is a named check's input):

| axis row | sites | check |
|---|---|---|
| DHW present, separate tank | 4362 x2, 4367, 8603, 8800, 9935 x2 | `5e696d34`, `8c38caee`, `4b51e9f6`, `936e7a6e`, `8a040c32 the DHW lead index bounds` |
| DHW absent / no trajectory | 9931 | equivalent (an empty trajectory files nothing) |
| DHW tank vs buffer | 5040, 5045 | `d7363c5c`, `9f0fd699` (both arms, `dhw` and `buffer`) |
| mixing valve smart_write, write entity absent / present | 7517 | `84888766 smart_write without a write entity writes nothing` |
| ECL110 control surface, displace above / below / inside bounds | 7449 | `f237d800` |
| external heat: forecast blocking | 5191 | `e55af298`; 5119 (override entity configured) equivalent |
| space circulation pump configured | 4491 | `ac0a742d` |
| capacity tariff on, fuse absent | 8550 x2 | `ff55e496`; 8718 (fuse absent) equivalent |
| one zone / two zones | 9974 x2, 5789 | `8a040c32 the room lead index bounds` (both flags), `16fff8db a NaN lower-floor residual is not oversized` (two-zone, lower-floor sensor) |
| solar-aperture learning on | 9131 x2, 9135, 9147 x2 | `aba82b00`, `97281aaf`, `13bad77a` |
| indoor-humidity sensor absent | 8914 | equivalent |
| presence sensor absent | 9584 | equivalent (above) |
| Open-Meteo humidity present | 7247 | `12b3aee4` |
| contract: hourly spot only / fixed price | 10186 (`_contract_comparison`) | `contract one priced contract names no cheapest` |

Cooling, emitters and zones beyond two: no site in scope reaches them. Null control for the axes: the production diff is the one line above, proved behaviour-identical, so every install, configured or not, behaves as before; goldens below.

### R11-MUTPIN-repairs (from #4152, head `21c80816983c3bb8d9ab6a9845fb5c4e6810174f`)

Mutation-test debt for `custom_components/heatpump_optimizer/repairs.py` (R11-MUTPIN-repairs). Kill rate **1/1** sites in scope killed and pinned; **0** equivalent, **0** gap. Sites in scope = the merge base's `UNPINNED` repairs.py rows of `tests/mutation_table.py --list` over every ratcheted operator: 1 BOOLOP (`DhwSetpointRepairFlow.async_step_confirm BOOLOP e2b4d39d`, `if entity_id and value is not None:` -> `or`). `repairs.py` is byte-identical between the drain's head 004f30d3f5 and this merge base (`mutation_table.drain_changed` lists it as unchanged), so the site has not moved and no other PR pinned it in between.

- The mutpin box's kill (`seats/repairs` of 831efd8b75) was landed by `mutation_table.apply_drained(<dir>, HEAD, drain_changed(<head>, HEAD))`, which returned `changed` and wrote the row with `killed_by: tests/typing_ruler.py`: the mutant lets `float(value)` take an `Optional`, which the type ruler refuses. That kill is static, not the behaviour, so this PR adds the behaviour's check and rewrites the row's `killed_by` to that check's script, its reason naming both kills. The check lives in `tests/features_surface.py`: `tests/features.py`, whose `_p8_noent` block holds the guard's other arm ("a repair with no entity id writes nothing"), is frozen at its recorded line count (`tests/features_frozen_budgets.json`; `tests/entities.py` refused the first cut placed there, `lines: tests/features.py has 106472 lines, above the 106452`), and `dev/audit/harnesses/features_freeze.py`'s `home` puts a span importing `repairs`, a module in no seam's table, in `surface`.
- New check "a DHW set-point Fix naming its entity but no value writes nothing and still closes the flow": a `DhwSetpointRepairFlow` confirmed on a notice naming `number.dhw_sp` with neither `value` nor `target`, and with both `None`, must call no service and return a `create_entry` result; the same notice with a value is its in-check null control and must write `number.set_value` 55 once, so an empty call list cannot come from a stub that records nothing. Under the mutant `float(None)` raises `TypeError` before the issue is cleared, so the flow never finishes and the notice stays open.
- Why the entity arm cannot carry the pin: with `entity_id` absent the mutant reaches `write_setpoint(hass, "None", ...)`, whose domain `None` has no set-point service, so it returns `False` with no call; the existing no-entity check reads that identically. Only the value arm separates the mutant.
- Register row `tests/mutation_survivors.json` `repairs.py:DhwSetpointRepairFlow.async_step_confirm BOOLOP e2b4d39d` (owner R11-MUTPIN-repairs for R11-MUTATION-SURVIVOR-ROUTING): left in the file, which only the nightly ledger push writes (`entities.py`, "the ledger writer may also rewrite the survivor record in place"); `record_survivors` retires a row whose anchor is pinned on its next run.

D12 combination matrix: n/a. The diff is `tests/features_surface.py` and one ledger file; no `custom_components/` or `www/` line changes, so no axis is reached and every golden is untouched by construction. The behaviour pinned is the existing one.

## Head

`32eff3ce2393d9aff5846c0424e09fb0bd1dd6a5` merges origin/main `d30c3c1c4c02b9b1fd23f88ea2d16907d6d38cfb` (committed 2026-12-10T03:44:58Z, read 2026-12-10T04:40Z) into `40eb3de48c7a767ae3e8344c9848829a5c6f4852`; resolution under `## Merge`. The code otherwise is `40eb3de4`'s, described below.

`40eb3de48c7a767ae3e8344c9848829a5c6f4852` merges the authored code head `153c4c855cb8f67ecce1d83993f909b86f6c4e5e` and then merges origin/main `44bcd60824` (an automatic merge by the orchestrator's script; any resolution inside the code head is described below) into this PR's previous head.

`153c4c855cb8f67ecce1d83993f909b86f6c4e5e`. Two merges and one repair commit on #4153's head `0f48fb0c84f0c540ab4cfe0c9b7ede44f6c85403`. The repository's merge drivers were on (`claimnotes`, `ledgermerge`). origin/main was `84b68dc994c068ca1a6516f5b3c12b2bb4f152ab` (committed 2026-12-09T22:01Z), read at 2026-12-09T23:39Z.

1. `ef19a419a5`: #4152's head `21c80816` merged `--no-ff` into `0f48fb0c`. Clean: `tests/closures.json` was resolved by LEDGER-MERGE, and every other file had no overlap.
2. `5cfbcfc145`: origin/main `84b68dc994` merged in. `tests/mutation_survivors.json`, `tests/closures.json`, `coordinator.py` and the ledger files auto-merged. Two files conflicted and were resolved as unions:
   - `tests/features_surface.py`: one hunk before the closing `sys.exit`. #4152's section `R11-MUTPIN-repairs: the DHW set-point Fix with no value to write` and main's section `R11-SEAM-product-text: layout and buffer text name what is configured` (#4196) were both inserted at the same place. Both are kept whole, #4152's first. Against origin/main, `git diff --numstat origin/main -- tests/features_surface.py` prints `37 0`, which is exactly #4152's section, and none of main's lines are removed.
   - `tests/guard_pins.py`: one hunk after `_sidE_pins`'s return. #4153's section `# >>> R11-MUTPIN-coordinator` ... `# <<< R11-MUTPIN-coordinator` and main's `_summary_sections` / `_topology_pins` (R11-MUTPIN-topology, #4146) were both inserted at the same place. Both are kept whole, #4153's first. Both `main()` loops (`_mpc_pins`, `_topology_pins`) auto-merged, and both run. No top-level name is defined twice: `grep -oE '^(def [A-Za-z0-9_]+|class [A-Za-z0-9_]+|[A-Za-z_][A-Za-z0-9_]* =)' tests/guard_pins.py | sort | uniq -d` prints nothing.
   - No pin was dropped. Main pins no mutant either PR pins: main's added sections pin `topology.py` sites and the product-text behaviour, while the PRs pin `coordinator.py` and `repairs.py` sites.
3. `153c4c855c` (`guard_pins: port two pins across main's semantic moves`): the merged tree printed `1 of 601 GUARD PIN CHECKS FAILED` once main's KeyError was repaired, and a KeyError before that. Main's own `tests/guard_pins.py` fails at origin/main `84b68dc994`: `KeyError: 'Buffer tank: 35 L'` at `_topology_pins`, a cross-merge between #4146 and #4196. Two pins are ported. Both changes are in test code; production is unpatched.
   - R11-MUTPIN-topology "a throttling valve is named with its mode and its slots". Since #4196, `render_text_summary` names a buffer that is not a store `System water: <N> L`. The one-zone setup's 35 L buffer is not a store (`ThermalParameters.buffer_is_store`), so the key becomes `System water: 35 L`. The check still asserts the same membership, the mixing valve's slot under the buffer heading.
   - R11-MUTPIN-coordinator "8a040c32 the room lead index bounds". On main, `_file_lead_predictions` reads `learner_room_unread(ctx._config, rooms.whole_since(self, ...))`. `rooms.whole_since` looks the host up in a `WeakKeyDictionary`, so the plain `SimpleNamespace` host raised `AttributeError` (`_config`), and then `TypeError` (no weak reference). The host is now `_MpcHost`, a `SimpleNamespace` subclass with `object.__hash__`. It carries `_config={CONF_INDOOR_TEMP_ENTITY: "sensor.indoor"}`, a configured indoor sensor, for which `learner_room_unread` returns `None` and no partial-room freeze withholds a lead. Null control, on the merged tree with `coordinator.py`'s `_file_lead_predictions` line `if 0 < idx < len(trajectory):` mutated in place and restored with `git checkout`: `0 <= idx` makes `_pin_mpc_8a040c32_room()` return `False`; `idx <= len` raises `IndexError`, which `_sidD_safe` reads as `False`; unmutated it returns `True`.
4. Per-file readback of what each side lost:
   - `git diff 0f48fb0c -- tests/guard_pins.py | grep '^-[^-]'` prints three lines: main's own rewrite of the `learner_room_unread` patch line, the old `host = SimpleNamespace(` line, and main's `Buffer tank: 35 L` line.
   - `git diff origin/main -- tests/guard_pins.py` prints `484 1`. The one deletion is the `Buffer tank` key.
5. `dev/programme/delivery/4152.md` (#4152's row) is kept. Main still uses per-PR rows: `dev/programme/delivery/` holds 2183 entries at origin/main. Nightly's `record-autofix` writes them, and `tools/release/stamp.py`'s flush and `--require-rows` read them (`delivery-status-tracking.md`, item 1). This seat wrote no row.
6. `tests/structure_budgets.json` is not re-recorded: `python3 tests/structure.py` prints `STRUCTURE RATCHET PASSED` at `153c4c855c`, so the merge moved no row past its cap. No raise.

The delta reviewer reviews from `0f48fb0c`. The record below is #4153's and #4152's heads as recorded then.

#4153, as recorded at `0f48fb0c`:


`0f48fb0c84f0c540ab4cfe0c9b7ede44f6c85403` merges the authored code head `663b9f245e085fd9ea88c41d52e7e268dbb4c1e9`.

`663b9f245e085fd9ea88c41d52e7e268dbb4c1e9` is `c9ff4baaecd94f4332585d7506a6101f675fe34f` plus one commit re-cutting D5's seats in `dev/audit/config/scopes.json` (`governance / instrument-self-tests` repair, below); the code and ledger evidence beneath was taken at c9ff4baa and that commit touches neither.

`c9ff4baaecd94f4332585d7506a6101f675fe34f` merges the authored code head `cf60515a9dfa2355b274609fe1244cb6c506b621` and then merges origin/main `d6da72aa8c` (an automatic merge by the orchestrator's script; any resolution inside the code head is described below) into this PR's previous head.

`cf60515a9dfa2355b274609fe1244cb6c506b621` merges origin/main `d6da72aa8c` (main's tip, committed 2026-12-09T11:55Z, read at 2026-12-09T12:39Z) into this PR's previous head `5616ffaf57a294fb836fc65a51c1d09d0a06cf58`; merge base `d6da72aa8cd948f5033e91d65ad52e43b4f6c1d4`. Conflict repair by the fixer seat, with the repository's merge drivers on (`claimnotes`, `ledgermerge`); every file but `tests/guard_pins.py` auto-merged. No verdict exists for this pull request yet, so the reviewer reads the full diff; the merge delta below is the part this repair added.

Merge delta (conflict repair):
- Conflicting file: `tests/guard_pins.py` only (`git merge-tree --write-tree origin/main 5616ffaf` exits 1 naming it). One hunk, after `_sidE_pins`'s return: this branch's section `# >>> R11-MUTPIN-coordinator` ... `# <<< R11-MUTPIN-coordinator` (ending in `_mpc_pins`) and main's section `# >>> R11-MUTPIN-optimizer` ... `# <<< R11-MUTPIN-optimizer` (ending in `_mpo_pins`, from #4189) were both inserted at the same place. Resolved as a union: this branch's section whole, two blank lines, then main's section whole. The two `main()` loops (`_mpc_pins` and `_mpo_pins`) auto-merged and both run. No pin line moved inside either section, so none was re-derived.
- Nothing dropped: `git diff --numstat origin/main -- tests/guard_pins.py` prints `475 0` (this branch's section, removing none of main's lines), and `git diff --numstat 5616ffaf -- tests/guard_pins.py` prints `645 0` (main's section, removing none of this branch's lines). No top-level name is defined twice (`grep -oE '^(def [A-Za-z0-9_]+|[A-Za-z_][A-Za-z0-9_]* =)' tests/guard_pins.py | sort | uniq -d` prints nothing).
- Null control at the merge: `PYTHONPATH=tests/hastub python3 tests/guard_pins.py` prints `ALL 594 GUARD PIN CHECKS PASSED`; main's tree at `d6da72aa8c` prints `ALL 568 GUARD PIN CHECKS PASSED` (594 = 568 + this branch's 26).
- Re-taken at `cf60515a` (`PYTHONPATH=tests/hastub GOLDEN_MODE=drift`): `python3 tests/closure.py select --diff d6da72aa8c` prints `MODE: SCOPED -- 29 script(s) run, 11 scoped out`, and every script `scope.run` names exits 0 (29 of 29 rc=0, run at 2026-12-09 from 12:40Z to 14:20Z); `python3 tests/structure.py` prints `STRUCTURE RATCHET PASSED`; `vacuous_probe.py --base d6da72aa8c` prints `VACUOUS-PROBE: PASS -- 1 changed production file(s); rule A 0, B 0, C 0 (1 line revert(s), 0 hand-owed)`.

Previous heads, as recorded then:
`5616ffaf57a294fb836fc65a51c1d09d0a06cf58` merges the authored code head `675f4f3de7e9691017b4add11e6e4112875a32af` and then merges origin/main `f2a3169d89` (an automatic merge by the orchestrator's script; any resolution inside the code head is described below) into this PR's previous head.

`675f4f3de7e9691017b4add11e6e4112875a32af` merges origin/main `11409a606b` (main's tip, committed 2026-12-09T05:46Z, read at 2026-12-09T08:09Z) into this PR's previous head `1e9d76005a7499973f88f6bc6a858622a5e91ebf` (commit `9ce2d9e9e0`), then drops survivor rows this branch pins (commit `675f4f3de7`); merge base `0f62c9d2cc74fede129f514a484e58f5d0f5da92`. Conflict repair by the fixer seat; `coordinator.py` and every other file auto-merged.

Merge delta (conflict repair, the reviewer judges this delta alone):
- Conflicting file: `tests/mutation_survivors.json` only (`git merge-tree --write-tree --name-only origin/main 1e9d7600` names it). Keyed three-way merge over `0f62c9d2cc`: this branch removed 10 rows and added none; main added 47 and removed 16; no key moved on both sides. The merge commit keeps every main row and drops this branch's 10 (252 rows).
- Stale rows: `mutation_table.record_survivors` keeps a row only while `(anchor, old)` is in `unpinned_sites(load_budgets(), inventory())`. At origin/main that rule finds 0 stale rows. At the merge it found 11, every one a coordinator anchor this branch pins or triages: 6 that main's nightly added (`16fff8db`, `ff55e496`, `936e7a6e`, `78b040fc`, `a184b139`; `8635e542` names the line this branch rewrote), and 5 already stale at `1e9d7600` that the previous repair kept (`cdf855f8`, `43fd1c3a` x2, `6deb0603`, `84888766` `_indoor_humidity_value`). Commit `675f4f3de7` writes `survivors_text()` of the filtered record: 241 rows, 0 stale. `git diff --numstat origin/main -- tests/mutation_survivors.json` prints `0 105` (21 five-line rows: the 10, the 6 and the 5 above), and `survivors_text(load_survivors()) == <file>` holds.
- Re-taken at the merged head (`PYTHONPATH=tests/hastub`): `tests/guard_pins.py` prints `ALL 532 GUARD PIN CHECKS PASSED`; `tests/structure.py` prints `STRUCTURE RATCHET PASSED`; `tests/entities.py` prints `ALL 2926 ENTITY CHECKS PASSED`; the scoped prepr (`PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1 tools/pr/prepr.sh`) ends `rc=0`, `PR-BODY: 0 error(s)`; `vacuous_probe.py --base 11409a606b` prints `VACUOUS-PROBE: PASS -- 1 changed production file(s); rule A 0, B 0, C 0 (1 line revert(s), 0 hand-owed)`.
- Pinned mutants re-run at the merged head's line numbers: block `Merged-head re-run` under `## Mutation proof`.

Previous heads, as recorded then:
`1e9d76005a7499973f88f6bc6a858622a5e91ebf` merges the authored code head `d7aa2878e06be079f409ef86808a6f27dd55429e` and then merges origin/main `0f62c9d2cc` (an automatic merge by the orchestrator's script; any resolution inside the code head is described below) into this PR's previous head.

`d7aa2878e06be079f409ef86808a6f27dd55429e` merges origin/main `2d1d24a48c` (main's tip, committed 2026-12-08T18:08Z, read at 2026-12-09T00:44Z) into this PR's previous head `36d26607ba32ce0c5c608dd22daaaf00160bb843`; merge base `2d1d24a48c9c99978c9cfd8a8a82f57d9ad1fabe`. Conflict repair by the fixer seat; `coordinator.py` auto-merged.

Merge delta (conflict repair, the reviewer judges this delta alone):
- `tests/guard_pins.py`: both sides appended a section after `_sidE_pins` (this branch `R11-MUTPIN-coordinator`, main `R11-MUTPIN-sysid`) and a loop at the same place in `main()` (this branch `_mpc_pins`, main `_sidM_pins`). Resolved as a union: this branch's section, then main's, and both loops. No top-level name is defined twice (an `ast` walk over the merged file). Lines the merged file drops against `36d26607` (`git diff --numstat 36d26607` prints `327 6`): all 6 are main's own edits since `356e7dca8c` (the `_format_day_selector` import and its two uses, which main removed with the function, and three sysid pin lines main rewrote); against `origin/main` it prints `475 0`, removing nothing.
- `tests/mutation_survivors.json`: main added survivor rows for `_confidence_margins CLAMP_DROP 38072755`, `_predicted_next_room_temp CLAMP_DROP 30397d3b` and `_pv_measured_production GUARD_OFF 84888766`, adjacent to the rows this branch removed (`_confidence_margins CMP_BOUND 789d92ca`, `async_publish_ecl110_command CLAMP_DROP f237d800`). All five anchors carry a `killed_by` row added by this branch, and `mutation_table.record_survivors` keeps a row only while its anchor is unpinned, so all five are dropped. Readback: `load_survivors()` returns 221 at the merge, 231 at origin/main and 156 at `36d26607`; `git diff --numstat origin/main` prints `0 50`, which is the 10 five-line rows (this branch's 7 plus main's 3, now pinned). `survivors_text(load_survivors()) == <file>` holds and the JSON loads, with each key once.
- Null control at the merge: `PYTHONPATH=tests/hastub python3 tests/guard_pins.py` prints `ALL 532 GUARD PIN CHECKS PASSED`, and main's copy of the script run at the merged tree prints `ALL 506 GUARD PIN CHECKS PASSED` (532 = 506 + this branch's 26). This branch's pre-merge copy cannot import at the merged tree (`ImportError: _format_day_selector`, the function main deleted), so the merged file follows main on those lines. `python3 tests/structure.py` prints `STRUCTURE RATCHET PASSED`. `python3 tests/closure.py select --diff 2d1d24a48c` prints `MODE: SCOPED -- 29 script(s) run, 11 scoped out`.
- The edited production line moved to coordinator.py:10198 with main's coordinator change, and `## Unpinned sites` names it there.

Previous heads, as recorded then:
`36d26607ba32ce0c5c608dd22daaaf00160bb843` merges the authored code head `d4fe3a271d8b9bdd10ac13f9a8b9ba1ac8cc3ec5` and then merges origin/main `356e7dca8c` (an automatic merge by the orchestrator's script; any resolution inside the code head is described below) into this PR's previous head.

`d4fe3a271d8b9bdd10ac13f9a8b9ba1ac8cc3ec5` merges origin/main `3deb75ef54` (main's tip at 2026-12-07T05:54Z, read at the merge) into the previous head `7c2aa907a8e79abb908aef46e84b36ef23a8ae56`; merge base `3deb75ef5484b98c6538d51ecb619c0946935181`. The figures below `## Mutation proof` were measured at f472f950 / merge base 4ef23b9b35 as stated there; this section re-takes what the merge reaches.

Merge delta (conflict repair, the reviewer judges this delta alone):
- Conflicting file: `tests/mutation_survivors.json` only (`git merge-tree --write-tree origin/main 7c2aa907` names it; `coordinator.py` auto-merged). Resolved by a keyed three-way merge over the old merge base f119b8260f: main added 37 and removed 4 entries, this branch removed its 7 pinned coordinator entries and added none, and no key changed on both sides (the set intersections of each side's adds, removes and edits are empty). Every main addition is kept, every branch removal stays removed; the file is in `mutation_table.survivors_text`'s canonical form.
- Read back: `mutation_table.load_survivors(<file>)` returns 156 entries at the merge, 163 at origin/main 3deb75ef54 and 123 at 7c2aa907 (163 - 7 = 123 + 37 - 4 = 156); `git diff --numstat origin/main -- tests/mutation_survivors.json` prints `0 35` (exactly the 7 five-line rows this branch removes) and `git diff --numstat 7c2aa907 -- tests/mutation_survivors.json` prints `185 20` (main's 37 rows in, its 4 out); `survivors_text(load_survivors()) == <file>` holds.
- Readers: `tests/closure.py` lists `tests/mutation_survivors.json` on `INERT` (no gate closure reads it; `tests/closures.json` names it in no closure); its readers are `mutation_table.load_survivors`/`record_survivors` (the nightly `drain_pool`), exercised above, and `tests/entities.py`'s pins of them on temporary files. Re-run at d4fe3a27: `PYTHONPATH=tests/hastub python3 tests/entities.py` prints `ALL 2899 ENTITY CHECKS PASSED`; `python3 tests/guard_pins.py` prints `ALL 484 GUARD PIN CHECKS PASSED`; `python3 tests/structure.py` prints `STRUCTURE RATCHET PASSED`; `python3 tests/closure.py select --diff 3deb75ef54` prints `MODE: SCOPED -- 29 script(s) run, 11 scoped out`.
- The edited production line moved from 10186 to 10185 with main's coordinator change; `## Unpinned sites` names it at the new line.

Earlier merge, at `8457e19b` (the figures below `## Mutation proof` were measured at that head and merge base 4ef23b9b35, except where this section re-takes them):

Merge delta (conflict repair, reviewer judges this delta alone):
- Conflicting file: `tests/guard_pins.py` only (`git merge-tree --write-tree --name-only origin/main f472f950` names it; `coordinator.py` and `tests/mutation_survivors.json` auto-merged). Main's `R11-MUTPIN-legionella` loop and this branch's `R11-MUTPIN-coordinator` loop sat at the same place in `main()`; both kept.
- Semantic conflict: main's `_file_lead_predictions` now calls `draw_range.received_schedule(self._accuracy.draw, ...)`, so `8a040c32 the room lead index bounds` raised `AttributeError` on its stub host. The stub's `_accuracy` now carries `draw=None`, which `received_schedule` accepts and, on the stub's empty `power_schedule`, returns before reading it; production is unpatched.
- Re-taken at 8457e19b: `PYTHONPATH=tests/hastub python3 tests/guard_pins.py` prints `ALL 484 GUARD PIN CHECKS PASSED` (before the stub line: `1 of 484 GUARD PIN CHECKS FAILED`, the room-lead pin). Null control for that pin on the merged tree: with `_file_lead_predictions`' `if 0 < idx < len(trajectory):` mutated to `0 <=` in a `git archive` copy, `_pin_mpc_8a040c32_room()` returns `False`.
- Re-taken at 8457e19b: `python3 tests/mutation_table.py --list <KIND> | grep 'heatpump_optimizer/coordinator.py' | grep -c UNPINNED` prints 0 for each of BOOLOP, CLAMP_DROP, CMP_BOUND, GUARD_OFF, RETURN_DEL, CONST, RAISE_DEL; `ledger_form_problems(load_budgets())` and `triage_problems(load_budgets()["survivor_triage"])` both print `[]`; `python3 tests/structure.py` prints `STRUCTURE RATCHET PASSED`; `python3 tests/closure.py select --diff dc1c8966a7` prints `MODE: SCOPED -- 29 script(s) run, 11 scoped out`.

#4152, as recorded at `21c80816`:


`21c80816983c3bb8d9ab6a9845fb5c4e6810174f` merges main `fadeb8c` into the previous head: an automatic merge by the orchestrator, no resolution (the governance / instrument-self-tests red at this head predates main's self-test absorb 2d1d24a48c). The reviewed code is unchanged.

`2f2d9eee7b7c8bac7cc7b28d8fdce020f1025d6e` merges the authored code head `3c1dca75b93e76ecbb1ecbe98b845ac0f924c3f7` and then merges origin/main `7a0615c593` (an automatic merge by the orchestrator's script; any resolution inside the code head is described below) into this PR's previous head.

`e7fa3711a5c55efd7bd2b05776fface21879f0aa` merges the authored code head `3c1dca75b93e76ecbb1ecbe98b845ac0f924c3f7` and then merges origin/main `7a0615c593` (an automatic merge by the orchestrator's script; any resolution inside the code head is described below) into this PR's previous head.

3c1dca75b93e76ecbb1ecbe98b845ac0f924c3f7, merge base 3deb75ef54 (origin/main 3deb75ef54 at `date -u` 2026-12-07T06:21Z; `git merge-tree --write-tree origin/main HEAD` clean). It is 70d5d55c86 plus a merge of origin/main 3deb75ef54, which resolved a conflict in `tests/features_surface.py`: main added the section `R11-MUTPIN-name-match: the name matcher's guards and bounds` at the same place this branch added `R11-MUTPIN-repairs`; the resolution keeps both sections, main's first, and `git diff origin/main -- tests/features_surface.py` at this head is exactly this branch's 37-line section. The diff against the merge base is unchanged: the same 4 files, 45 insertions. The authored handoff is c6c21090e1; 8529578769 (`record: the delivery row for #4152`) and the bot's 70d5d55c86 (`ci: re-record closures`) change no code a figure reads. The mutation proof's head end, the scope and the structure ratchet are re-taken at 3c1dca75b9; the base end of the proof and the unpinned-site count are from 0718b3c629, where `repairs.py` and the check's absence are as at 3deb75ef54.

## Merge

`git merge --no-ff origin/main` at `40eb3de4`, drivers on (`claimnotes`, `ledgermerge`; `tests/closures.json` resolved by LEDGER-MERGE). Two content conflicts, both resolved to main's side, because main's change in each re-did the change this PR had made to the same entry:

- `dev/audit/config/scopes.json`, D5 seat `s10` re-cut. Both sides moved one glob out of `s10` into `s2`'s second cell to fit `ledger.max_units`: this PR (663b9f245e) moved `tests/g*`, main's #4209 (c1a4f2e18e) moved `dev/audit/harnesses/**`. Kept main's: `s2/1/files = ["dev/audit/harnesses/**"]`, `s10/0/files` keeps `tests/g*`. `python3 tools/audit/check_scopes.py --repo . --ref HEAD` exits 0 at `32eff3ce23` (D5 included, no seat over its cap), so this PR's intent (s10 within the cap) holds; `--self-test` prints `SELF-TEST passed`. `git diff --numstat origin/main 32eff3ce23 -- dev/audit/config/scopes.json` prints nothing.
- `tests/guard_pins.py`, R11-MUTPIN-topology "a throttling valve is named with its mode and its slots". This PR had ported the key `Buffer tank: 35 L` to `System water: 35 L`; main's #4210 (1664b55c) repaired the same line as `tank_rows(one_sec, "System water")` and added the pin "a buffer run as a store heads Buffer tank, one that is not System water". Kept main's hunk whole; this PR's one-line port is dropped as superseded, and no pin of this PR's lies in the hunk. `git diff --numstat origin/main 32eff3ce23 -- tests/guard_pins.py` prints `483 0`: this PR's section, no line of main's removed.

Checks at `32eff3ce23`: `PYTHONPATH=tests/hastub python3 tests/guard_pins.py` prints `ALL 602 GUARD PIN CHECKS PASSED`; `python3 dev/audit/harnesses/owner_only_channel.py` prints `RESULT arms=48 failed=0` / `OWNER-ONLY CHANNEL HELD`; `python3 tests/structure.py` prints `STRUCTURE RATCHET PASSED`; `python3 tests/doc_claims.py` prints `ALL 462 checks PASSED`; `python3 tests/mutation_table.py --pin-killed --base origin/main` prints `PIN KILLED: nothing to pin`; `git merge-tree --write-tree origin/main 32eff3ce23` exits 0. No production line beyond what main brings; claim files are the driver's merge.

## Mutation proof

R11-MUTPIN-coordinator:


Merged-head re-run (at `675f4f3de7`, line numbers of the merged tree): every coordinator anchor whose `killed_by` row this branch adds (`load_budgets()["killed_by"]` at the head less origin/main's, 34 anchors), one mutant per `inventory()` site (39 mutants), `old` widened by preceding lines until it occurs once, grouped by the row's own `killed_by` script. `python3 tools/audit/seat/mutant_run.py --spec <37 mutants> --cmd 'env PYTHONPATH=tests/hastub python3 tests/guard_pins.py' --timeout 180`:

```
SURVIVED NULL
KILLED 4393:CMP_BOUND:5e696d34:if 40.0 - inlet <= 1.0:
KILLED 4393:GUARD_OFF:5e696d34:if False:
KILLED 4398:CMP_BOUND:8c38caee:if flow >= 0:
KILLED 4522:CLAMP_DROP:ac0a742d:dt_hours = (ctx._opt_config.dt_hours)
KILLED 5071:CLAMP_DROP:d7363c5c:thermal_kw = params.max_electrical_power
KILLED 5076:CMP_BOUND:9f0fd699:if capacity < 1e-6:
KILLED 5222:CMP_BOUND:e55af298:return arr if bool(np.any(arr >= 0.0)) e
KILLED 5345:CMP_BOUND:6deb0603:if modelled_cop < 0.1:
KILLED 5345:GUARD_OFF:6deb0603:if False:
KILLED 5685:GUARD_OFF:16fff8db:if False:
KILLED 5820:GUARD_OFF:16fff8db:if False:
KILLED 7260:CLAMP_DROP:12b3aee4:humidity[i] = float((rh))
KILLED 7462:CLAMP_DROP:f237d800:(displace_value)
KILLED 7530:GUARD_OFF:84888766:if False:
KILLED 8241:GUARD_OFF:dd098db5:if False:
KILLED 8563:CMP_BOUND:ff55e496:if 0.0 <= spacing <= 0.25:
KILLED 8563:CMP_BOUND:ff55e496:if 0.0 < spacing < 0.25:
KILLED 8584:BOOLOP:bbe3b0ca:if tariff.enabled or factor > 0.0:
KILLED 8616:CMP_BOUND:4b51e9f6:if params.dhw_enabled and state.dhw_temp
KILLED 8813:CMP_BOUND:936e7a6e:if self._outage_dhw_until is None or utc
KILLED 8912:CLAMP_DROP:38072755:dt_h = (ctx._opt_config.time_step_minute
KILLED 9110:GUARD_OFF:3fea1a1d:if False:
KILLED 9144:CMP_BOUND:aba82b00:if capacity < 1e-6 or dt_h <= 1e-6:
KILLED 9144:CMP_BOUND:aba82b00:if capacity <= 1e-6 or dt_h < 1e-6:
KILLED 9148:CMP_BOUND:97281aaf:if x < 1e-6 or not np.isfinite(y):
KILLED 9160:CMP_BOUND:13bad77a:if m["n"] > SOLAR_APERTURE_MIN_SAMPLES a
KILLED 9160:CMP_BOUND:13bad77a:if m["n"] >= SOLAR_APERTURE_MIN_SAMPLES 
KILLED 9946:CMP_BOUND:8a040c32:if 0 <= idx < len(trajectory):
KILLED 9946:CMP_BOUND:8a040c32:if 0 < idx <= len(trajectory):
KILLED 9985:CMP_BOUND:8a040c32:if 0 <= idx < len(trajectory):
KILLED 9985:CMP_BOUND:8a040c32:if 0 < idx <= len(trajectory):
KILLED 10016:CLAMP_DROP:278a1cc1:/ (ctx._opt_config.time_step_minutes)
KILLED 10021:CLAMP_DROP:30397d3b:idx = (steps)
KILLED 10084:CMP_BOUND:8a2d264d:if energy < 0:
KILLED 10198:CMP_BOUND:608c280e:if len(costs) >= 1:
KILLED 10198:GUARD_OFF:608c280e:if False:
KILLED 10256:GUARD_OFF:1e0eb2cb:if False:
```

`--spec <1 mutant> --cmd 'env PYTHONPATH=tests/hastub python3 tests/typing_ruler.py'`:

```
SURVIVED NULL
KILLED 9554:GUARD_OFF:84888766:if False:
```

`--in-place --spec <1 mutant> --cmd 'env PYTHONPATH=tests/hastub python3 tests/entities.py'` (`--in-place`: in a `git archive` copy the unedited script exits 1, `UNMEASURED NULL`, since it reads the repository):

```
SURVIVED NULL
KILLED 6239:CMP_BOUND:a306f8ef:if len(prices) <= 4:
```

The original run, at the first commit and its line numbers:

Every unpinned site, one mutant each, as `mutation_table.unpinned_sites` draws it at the head (spec built from `inventory()`; `old` widened by preceding lines until it occurs once): `python3 tools/audit/seat/mutant_run.py --spec <46 mutants> --cmd 'env PYTHONPATH=tests/hastub python3 tests/guard_pins.py' --timeout 120`:

```
SURVIVED NULL
KILLED 4362:CMP_BOUND:5e696d34:if 40.0 - inlet <= 1.0:
KILLED 4362:GUARD_OFF:5e696d34:if False:
KILLED 4367:CMP_BOUND:8c38caee:if flow >= 0:
KILLED 4491:CLAMP_DROP:ac0a742d:dt_hours = (ctx._opt_config.dt_hours)
KILLED 5040:CLAMP_DROP:d7363c5c:thermal_kw = params.max_electrical_power
KILLED 5045:CMP_BOUND:9f0fd699:if capacity < 1e-6:
KILLED 5191:CMP_BOUND:e55af298:return arr if bool(np.any(arr >= 0.0)) e
KILLED 5314:CMP_BOUND:6deb0603:if modelled_cop < 0.1:
KILLED 5314:GUARD_OFF:6deb0603:if False:
KILLED 5654:GUARD_OFF:16fff8db:if False:
KILLED 5789:GUARD_OFF:16fff8db:if False:
KILLED 7247:CLAMP_DROP:12b3aee4:humidity[i] = float((rh))
KILLED 7449:CLAMP_DROP:f237d800:(displace_value)
KILLED 8228:GUARD_OFF:dd098db5:if False:
KILLED 8550:CMP_BOUND:ff55e496:if 0.0 <= spacing <= 0.25:
KILLED 8550:CMP_BOUND:ff55e496:if 0.0 < spacing < 0.25:
KILLED 8603:CMP_BOUND:4b51e9f6:if params.dhw_enabled and state.dhw_temp
KILLED 8800:CMP_BOUND:936e7a6e:if self._outage_dhw_until is None or utc
KILLED 8899:CLAMP_DROP:38072755:dt_h = (ctx._opt_config.time_step_minute
KILLED 9131:CMP_BOUND:aba82b00:if capacity < 1e-6 or dt_h <= 1e-6:
KILLED 9131:CMP_BOUND:aba82b00:if capacity <= 1e-6 or dt_h < 1e-6:
KILLED 9135:CMP_BOUND:97281aaf:if x < 1e-6 or not np.isfinite(y):
KILLED 9147:CMP_BOUND:13bad77a:if m["n"] > SOLAR_APERTURE_MIN_SAMPLES a
KILLED 9147:CMP_BOUND:13bad77a:if m["n"] >= SOLAR_APERTURE_MIN_SAMPLES 
KILLED 9935:CMP_BOUND:8a040c32:if 0 <= idx < len(trajectory):
KILLED 9935:CMP_BOUND:8a040c32:if 0 < idx <= len(trajectory):
KILLED 9974:CMP_BOUND:8a040c32:if 0 <= idx < len(trajectory):
KILLED 9974:CMP_BOUND:8a040c32:if 0 < idx <= len(trajectory):
KILLED 10005:CLAMP_DROP:278a1cc1:/ (ctx._opt_config.time_step_minutes)
KILLED 10010:CLAMP_DROP:30397d3b:idx = (steps)
KILLED 10187:CMP_BOUND:608c280e:if len(costs) >= 1:
KILLED 10187:GUARD_OFF:608c280e:if False:
KILLED 10245:GUARD_OFF:1e0eb2cb:if False:
SURVIVED 2497:CMP_BOUND:78b040fc:if now_s <= starts[0]:
SURVIVED 5119:GUARD_OFF:1fcdcb9f:if False:
SURVIVED 7232:CMP_BOUND:d8d3b75d:while len(series) <= n_steps:
SURVIVED 8531:GUARD_OFF:38d80b68:if False:
SURVIVED 8718:GUARD_OFF:a184b139:if False:
SURVIVED 8771:CMP_BOUND:ddf2c5be:if breach >= 0.0 and base_cold is not No
SURVIVED 8897:CMP_BOUND:789d92ca:if damp < 1e-9:
SURVIVED 8914:GUARD_OFF:84888766:if False:
SURVIVED 9584:GUARD_OFF:9ebc2cb3:if False:
SURVIVED 9666:GUARD_OFF:cdf855f8:if False:
SURVIVED 9931:GUARD_OFF:43fd1c3a:if False:
SURVIVED 9966:GUARD_OFF:43fd1c3a:if False:
```

That run was at the first commit; 7517's line, `SURVIVED 7517:GUARD_OFF:84888766:if False:` there, was re-run after the check moved to upstream-shaped states: `SURVIVED NULL` / `KILLED 7517:GUARD_OFF:84888766:if False:`. The 12 survivors are the 12 `equivalent` rows. Two mutants on one line share an anchor, and every such pair above is killed.

The production line's own revert, `coordinator.py:10187 LINE_REVERT` (`if kwh > 0 and len(costs) > 1:` restored; the vacuous probe's `--spec-out` entry), run the same way: `SURVIVED NULL` / `SURVIVED coordinator.py:10187:LINE_REVERT`. It survives because it is behaviour-identical by construction (the implication above), so it proves nothing and is not claimed as a proof: the line is a refactor, pinned by the two kills on `608c280e`; disposition under `## Unpinned sites`.

R11-MUTPIN-repairs:


`PYTHONPATH=tests/hastub python3 tools/audit/seat/mutant_run.py --spec <spec> --cmd "python3 tests/features_surface.py"`, the full driver the pin names, the spec `[{"name": "BOOLOP_e2b4d39d", "file": "custom_components/heatpump_optimizer/repairs.py", "old": "        if entity_id and value is not None:", "new": "        if entity_id or value is not None:"}]`, run in its default git-archive copy at each end:

```
head 3c1dca75b9 (the check; re-taken after the merge):                       merge base 0718b3c629 (no check):
SURVIVED NULL                                                                 SURVIVED NULL
KILLED BOOLOP_e2b4d39d                                                        SURVIVED BOOLOP_e2b4d39d
```

Killed after, alive before. The kill's reason is the one the fix states: the check's failure line under the mutant reads `TypeError: float() argument must be a string or a real number, not 'NoneType'` for both no-value notices (the check prints its readings on failure; `res` is the exception text, not a `create_entry` dict).

Re-taken at `153c4c855c`: `PYTHONPATH=tests/hastub python3 tests/guard_pins.py` prints `ALL 601 GUARD PIN CHECKS PASSED`, `8a040c32 the room lead index bounds` included, and its two `CMP_BOUND` mutants still fail it (Head, item 3). `PYTHONPATH=tests/hastub python3 tests/features_surface.py` prints `ALL 614 FEATURE CHECKS (surface) PASSED`, with the R11-MUTPIN-repairs check `ok`.

## Null control

- At origin/main `84b68dc994`: `PYTHONPATH=tests/hastub python3 tests/guard_pins.py` exits 1, `KeyError: 'Buffer tank: 35 L'`. At `0f48fb0c` it prints `ALL 594 GUARD PIN CHECKS PASSED`. At `153c4c855c` it prints `ALL 601 GUARD PIN CHECKS PASSED`.
- At the merge before the port, `5cfbcfc145`, with the topology key repaired, it printed `1 of 601 GUARD PIN CHECKS FAILED`: `FAIL R11-MUTPIN-coordinator 8a040c32 the room lead index bounds`.

R11-MUTPIN-coordinator, as recorded:


- The NULL mutant survived both runs above, so each kill is its edit's.
- Unmutated head: `PYTHONPATH=tests/hastub python3 tests/guard_pins.py` prints `ALL 470 GUARD PIN CHECKS PASSED` (444 at base plus these 26), and under every kernel CI draws: `bash tools/audit/seat/cloud-setup.sh --kernels python3 tests/guard_pins.py` prints `ran SkylakeX Haswell Sandybridge Nehalem; red on none; not run none`.
- Alive before: the 32 killed mutants outside the edited line, run the same way against `tests/guard_pins.py` at the merge base (a detached worktree of 4ef23b9b35): 29 SURVIVED and 3 KILLED (`8550 ... < 0.25`, `9147 ... n > MIN`, `9974 ... <= len`), each the line-mate of a mutant that survived there (`8550 0.0 <= spacing`, `9147 var >= 1e-6`, `9974 0 <= idx`), which is why those anchors were unpinned. Every anchor pinned here thus had a living mutant at base.

R11-MUTPIN-repairs, as recorded:


The NULL mutant SURVIVED both runs above. Unmutated head 3c1dca75b9: `PYTHONPATH=tests/hastub python3 tests/features_surface.py` prints `ALL 515 FEATURE CHECKS (surface) PASSED` (505 at c6c21090e1; main's name-match section adds 10), the new check `ok`, its with-a-value row writing once. The drain's null control, `repairs.py:48 NULL_COMMENT`, survived every driver (`seats/repairs/drain.log`).

## Figures

At `153c4c855cb8f67ecce1d83993f909b86f6c4e5e` (`PYTHONPATH=tests/hastub`; origin/main `84b68dc994`, `date -u` 2026-12-09T23:39Z):
- `python3 tests/closure.py select --diff $(git merge-base origin/main HEAD)` prints `MODE: SCOPED -- 29 script(s) run, 11 scoped out`. Every script `scope.run` names exits 0 (29 of 29). Summaries:
  - `tests/guard_pins.py` `ALL 601 GUARD PIN CHECKS PASSED`
  - `tests/features_surface.py` `ALL 614 FEATURE CHECKS (surface) PASSED`
  - `tests/entities.py` `ALL 2926 ENTITY CHECKS PASSED`
  - `tests/features.py` `ALL 6462 FEATURE CHECKS PASSED`
  - `tests/doc_claims.py` `ALL 462 checks PASSED`
  - `tests/golden.py` `NO STALE FIXTURE: 56 committed fixture(s) still match what this tree computes`
  - `tests/structure.py` `STRUCTURE RATCHET PASSED`
- `python3 tests/mutation_table.py --pin-killed --base origin/main` prints `PIN KILLED -- 0 new unpinned site(s) against 84b68dc994c068ca1a6516f5b3c12b2bb4f152ab to drive` / `PIN KILLED: nothing to pin`, and `git status --short` is empty after it. Its inventory line reads `599 unpinned site(s) of 9071 candidate sites, 651 at the ratchet base`.
- Sentence check (`tests/doc_claims.py`'s comment ratchet, which covers `tests/features_plan.py`): `ALL 462 checks PASSED`, nothing to shorten.
- `PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1 tools/pr/prepr.sh BODY.md` prints `PRE-PR: 153c4c855cb8f67ecce1d83993f909b86f6c4e5e 00000000000000000 rc=0`.
- `tests/mutation_survivors.json` loads. `grep -c repairs.py tests/mutation_survivors.json` reads 1, #4152's register row, which `record_survivors` retires on its next run.

R11-MUTPIN-coordinator, as recorded:


- coordinator.py unpinned sites, base 53 -> head 0: `python3 tests/mutation_table.py --list <KIND> | grep 'heatpump_optimizer/coordinator.py' | grep -c UNPINNED`, per operator base/head: BOOLOP 2/0, CLAMP_DROP 7/0, CMP_BOUND 26/0, GUARD_OFF 17/0, RETURN_DEL 1/0, CONST 0/0, RAISE_DEL 0/0. The base reading is the count's null control (a rule missing the sites would read 0 at both ends).
- Kill rate: 41 killed / 53 in scope (7 drained + 34 here); 12 equivalent; 0 gap. Sites in scope = the head's `unpinned_sites` before the rows (46, `inventory()` filtered by `unpinned_sites(load_budgets(), ...)`) plus the 7 drained pins. The scope rule: no site moved between the measured head 004f30d3f5 and the merge base (`git diff 004f30d3f5 4ef23b9b35 -- coordinator.py` touches no site line; lines past 5141 net zero shift), and no other PR pinned one.
- Mutation proof: 33 KILLED, 13 SURVIVED of 46 + NULL, then 7517 KILLED on re-run (block above).
- Ledger: 29 `killed_by` + 12 `survivor_triage` rows added, 7 drained `killed_by` rows added, 2 stale `8635e542` rows removed; `mutation_table.ledger_form_problems(load_budgets())` and `triage_problems(...)` both print `[]`.
- Scope: `python3 tests/closure.py select --diff 4ef23b9b35` prints `MODE: SCOPED -- 29 script(s) run, 11 scoped out`; `GATE_SCOPE=auto GOLDEN_MODE=drift GOLDEN_REF=4ef23b9b35 ./tests/run.sh`: 30 of 31 scripts ok at a head whose only later change is the comment split; `tests/doc_claims.py` was red there on its comment ratchet (`tests/guard_pins.py: long units 2 -> 3`), and after the split prints `ALL 449 checks PASSED`. Goldens: `tests/env_drift.py --all` prints `NO UNCLAIMED DRIFT: 56 scenario(s) checked`, 37 `byte-identical` and the 19 may-drift fixtures `did not move here`.
- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED`.
- Vacuous probe (round note): `python3 vacuous_probe.py --repo . --head HEAD --base 4ef23b9b35 --body BODY.md` (proto/vacuous-probe) prints `VACUOUS-PROBE: PASS -- 1 changed production file(s); rule A 0, B 0, C 0 (1 line revert(s), 0 hand-owed)`; its one rule-C revert is answered above and under `## Unpinned sites`
- `governance / instrument-self-tests` (job 148379921928, red at c9ff4baa): this branch adds 44 D5 comment units to `tests/guard_pins.py` (660 -> 704, `text_ledger.units_of`), taking D5 seat s10 (`tests/g*` among its globs) over `ledger.max_units` 4500. `python3 -I tools/audit/check_scopes.py --repo .` prints `s10:440f/0loc/4482u`, rc 0 at merge base d6da72aa8c; `FAIL D5 ... s10:440f/0loc/4526u` / `over ledger.max_units 4500: s10 holds 4526 units`, rc 1 at c9ff4baa; `s2:20f/0loc/987u ... s10:437f/0loc/3618u`, rc 0 at `663b9f245e`. The two failing steps read that live verdict: `python3 -I tools/audit/check_scopes.py --self-test --repo .` reads `SELF-TEST passed` at d6da72aa8c, `SELF-TEST FAILED` at c9ff4baa (arms `the default verdict passes the live scopes`, `the default invocation exits 0 on the live scopes`, the D5 ledger and comment-line live arms False), `SELF-TEST passed` at the fix; `python3 -I dev/audit/harnesses/owner_only_channel.py` reads `RESULT arms=48 failed=0` at d6da72aa8c, `failed=1` (`FAIL SCOPES null`) at c9ff4baa, `failed=0` / `OWNER-ONLY CHANNEL HELD` at the fix. The fix follows the ledger's own `_rule` (a seat grown past the cap is re-cut, never sampled): `tests/g*` moves from s10 to s2, the seat with the most headroom (79 units), as a block owning all four steps. Alternatives: deleting `guard_pins.py` comment units to fit would cut the checks' stated reasons, not improve the code; raising `max_units` breaks the owner's finishable-cell rule. The reverted state, c9ff4baa, is the red run above.

R11-MUTPIN-repairs, as recorded:


- repairs.py unpinned sites, base 1 -> head 0: `for k in BOOLOP CLAMP_DROP CMP_BOUND CONST GUARD_OFF RAISE_DEL RETURN_DEL; do python3 tests/mutation_table.py --list $k | grep -c 'UNPINNED custom_components/heatpump_optimizer/repairs\.py:'; done`: base BOOLOP 1, every other operator 0; head every operator 0. The base reading of 1 is the count's null control.
- Kill rate: 1 killed / 1 in scope; equivalent 0; gap 0.
- Survivor rows: `grep -c heatpump_optimizer/repairs.py tests/mutation_survivors.json` reads 1 at base and head (the row above).
- Scope at 3c1dca75b9: `python3 tests/closure.py select --diff 3deb75ef54` prints `MODE: SCOPED -- 3 script(s) run, 37 scoped out`: `tests/doc_claims.py` (`ALL 449 checks PASSED`), `tests/entities.py` (`ALL 2899 ENTITY CHECKS PASSED`), `tests/features_surface.py` (`ALL 515 FEATURE CHECKS (surface) PASSED`).
- `python3 tests/structure.py` at 3c1dca75b9: `STRUCTURE RATCHET PASSED`.

## Unpinned sites


- custom_components/heatpump_optimizer/coordinator.py:10197 LINE_REVERT (`_contract_comparison`; 10198 at 40eb3de4, 10187 at f472f950, 10186 at 7c2aa907, 10185 at d4fe3a27): equivalent -- restoring `kwh > 0 and` changes no outcome, because `costs` holds `hourly_spot` alone unless a branch guarded by `kwh > 0` adds a second contract, so `len(costs) > 1` already implies `kwh > 0`; the line's drawn sites (`CMP_BOUND`, `GUARD_OFF` `608c280e`) are killed and pinned above. No `survivor_triage` row can hold it: `LINE_REVERT` is not one of `mutation_table`'s operators.

## Red checks

- `tests / closures` (#4152's commit, carried by this merge; job 146123480184 at 8529578769, run 47662397944): introduced by #4152's branch, repaired in it by the bot's `ci: re-record closures` (70d5d55c86); `tests / closures` at 70d5d55c86 is green (job 146134927623). Cause: `UNDER-SCOPED: tests/features_surface.py really reads 1 file(s) the committed closure does not list: tests/hastub/homeassistant/components/repairs.py`. c6c21090e1 moved the value-arm check into `tests/features_surface.py` with a top-level `from heatpump_optimizer import repairs`; `repairs.py` imports `homeassistant.components.repairs`, so the script now executes that stub. At the merge base `tests/features_surface.py` contains no `repairs` import and its closure lists `custom_components/heatpump_optimizer/repairs.py` (read as text) but no `tests/hastub/homeassistant/components/repairs.py`. Repair: the autofix's one-line add of that stub to the closure, the same as `./tests/derive_closures.sh --single tests/features_surface.py` on Linux (26 s in that job's recording lane).
  Cheaper detector: `tools/pr/ci_predict.py`'s `under-scoped` arm, which `prepr.sh` step 6d and `body_push.sh` already run (the whole predictor: 4.0 s wall at c6c21090e1), exists and missed it, so the process state is (c), followed and wrong. Two reasons, each measured at c6c21090e1 against the merge base with main's predictor (origin/main f119b8260f): (1) `top_imports` resolves `from custom_components.heatpump_optimizer import repairs` to `custom_components/heatpump_optimizer/{__init__,repairs}.py` but `from heatpump_optimizer import repairs`, the spelling the tests use, to nothing, so the new edge is not seen (28 `tests/*.py` files at origin/main use the alias at top level, 3 the full name); (2) with the import rewritten to the full spelling as the perturbation, `--only under-scoped` still prints `no closures, fast, governance or instrument red predicted`, because `executed_new_imports` drops every reached `tests/hastub/` file on the premise that a script importing the package already lists the stub, which fails when the script first imports a package module that pulls a stub it never loaded. Repairing both adds no measurable standing cost to the 4.0 s run (two in-memory lookups per new edge). Not built here: this seat owes no code change; the countermeasure goes to the root-cause seat with this measurement as its control.
- `tests / nightly-status`: main's known red, owned by #4183. The check is not required, and this diff touches none of its reporter inputs.

## Forward-carry

none

## Friction

- merge-semantic: stale: origin/main `84b68dc994` is red on `tests/guard_pins.py` (`KeyError: 'Buffer tank: 35 L'`), because #4146's topology pin and #4196's heading rename merged without re-running each other. #4210 (1664b55c) repaired main's copy; this PR's port gave way to it at the merge (`## Merge`). Carry: dismissed: repaired on main by #4210.
- seat-identity: contradiction: the seat preamble pins the commit identity to `hpo-fixer`, while the brief's standing terms name `tvofi`. Commits carry `hpo-fixer <70032254+tvofi@users.noreply.github.com>`, per the preamble's "before any commit" instruction. Carry: dismissed: the orchestrator's dispatch text, no code.

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none

