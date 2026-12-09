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

## Head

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

## Mutation proof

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

## Null control

- The NULL mutant survived both runs above, so each kill is its edit's.
- Unmutated head: `PYTHONPATH=tests/hastub python3 tests/guard_pins.py` prints `ALL 470 GUARD PIN CHECKS PASSED` (444 at base plus these 26), and under every kernel CI draws: `bash tools/audit/seat/cloud-setup.sh --kernels python3 tests/guard_pins.py` prints `ran SkylakeX Haswell Sandybridge Nehalem; red on none; not run none`.
- Alive before: the 32 killed mutants outside the edited line, run the same way against `tests/guard_pins.py` at the merge base (a detached worktree of 4ef23b9b35): 29 SURVIVED and 3 KILLED (`8550 ... < 0.25`, `9147 ... n > MIN`, `9974 ... <= len`), each the line-mate of a mutant that survived there (`8550 0.0 <= spacing`, `9147 var >= 1e-6`, `9974 0 <= idx`), which is why those anchors were unpinned. Every anchor pinned here thus had a living mutant at base.

## Figures

- coordinator.py unpinned sites, base 53 -> head 0: `python3 tests/mutation_table.py --list <KIND> | grep 'heatpump_optimizer/coordinator.py' | grep -c UNPINNED`, per operator base/head: BOOLOP 2/0, CLAMP_DROP 7/0, CMP_BOUND 26/0, GUARD_OFF 17/0, RETURN_DEL 1/0, CONST 0/0, RAISE_DEL 0/0. The base reading is the count's null control (a rule missing the sites would read 0 at both ends).
- Kill rate: 41 killed / 53 in scope (7 drained + 34 here); 12 equivalent; 0 gap. Sites in scope = the head's `unpinned_sites` before the rows (46, `inventory()` filtered by `unpinned_sites(load_budgets(), ...)`) plus the 7 drained pins. The scope rule: no site moved between the measured head 004f30d3f5 and the merge base (`git diff 004f30d3f5 4ef23b9b35 -- coordinator.py` touches no site line; lines past 5141 net zero shift), and no other PR pinned one.
- Mutation proof: 33 KILLED, 13 SURVIVED of 46 + NULL, then 7517 KILLED on re-run (block above).
- Ledger: 29 `killed_by` + 12 `survivor_triage` rows added, 7 drained `killed_by` rows added, 2 stale `8635e542` rows removed; `mutation_table.ledger_form_problems(load_budgets())` and `triage_problems(...)` both print `[]`.
- Scope: `python3 tests/closure.py select --diff 4ef23b9b35` prints `MODE: SCOPED -- 29 script(s) run, 11 scoped out`; `GATE_SCOPE=auto GOLDEN_MODE=drift GOLDEN_REF=4ef23b9b35 ./tests/run.sh`: 30 of 31 scripts ok at a head whose only later change is the comment split; `tests/doc_claims.py` was red there on its comment ratchet (`tests/guard_pins.py: long units 2 -> 3`), and after the split prints `ALL 449 checks PASSED`. Goldens: `tests/env_drift.py --all` prints `NO UNCLAIMED DRIFT: 56 scenario(s) checked`, 37 `byte-identical` and the 19 may-drift fixtures `did not move here`.
- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED`.
- Vacuous probe (round note): `python3 vacuous_probe.py --repo . --head HEAD --base 4ef23b9b35 --body BODY.md` (proto/vacuous-probe) prints `VACUOUS-PROBE: PASS -- 1 changed production file(s); rule A 0, B 0, C 0 (1 line revert(s), 0 hand-owed)`; its one rule-C revert is answered above and under `## Unpinned sites`
- `governance / instrument-self-tests` (job 148379921928, red at c9ff4baa): this branch adds 44 D5 comment units to `tests/guard_pins.py` (660 -> 704, `text_ledger.units_of`), taking D5 seat s10 (`tests/g*` among its globs) over `ledger.max_units` 4500. `python3 -I tools/audit/check_scopes.py --repo .` prints `s10:440f/0loc/4482u`, rc 0 at merge base d6da72aa8c; `FAIL D5 ... s10:440f/0loc/4526u` / `over ledger.max_units 4500: s10 holds 4526 units`, rc 1 at c9ff4baa; `s2:20f/0loc/987u ... s10:437f/0loc/3618u`, rc 0 at `663b9f245e`. The two failing steps read that live verdict: `python3 -I tools/audit/check_scopes.py --self-test --repo .` reads `SELF-TEST passed` at d6da72aa8c, `SELF-TEST FAILED` at c9ff4baa (arms `the default verdict passes the live scopes`, `the default invocation exits 0 on the live scopes`, the D5 ledger and comment-line live arms False), `SELF-TEST passed` at the fix; `python3 -I dev/audit/harnesses/owner_only_channel.py` reads `RESULT arms=48 failed=0` at d6da72aa8c, `failed=1` (`FAIL SCOPES null`) at c9ff4baa, `failed=0` / `OWNER-ONLY CHANNEL HELD` at the fix. The fix follows the ledger's own `_rule` (a seat grown past the cap is re-cut, never sampled): `tests/g*` moves from s10 to s2, the seat with the most headroom (79 units), as a block owning all four steps. Alternatives: deleting `guard_pins.py` comment units to fit would cut the checks' stated reasons, not improve the code; raising `max_units` breaks the owner's finishable-cell rule. The reverted state, c9ff4baa, is the red run above.

## Unpinned sites

- custom_components/heatpump_optimizer/coordinator.py:10198 LINE_REVERT (`_contract_comparison`; 10187 at f472f950, 10186 at 7c2aa907, 10185 at d4fe3a27): equivalent -- restoring `kwh > 0 and` changes no outcome, because `costs` holds `hourly_spot` alone unless a branch guarded by `kwh > 0` adds a second contract, so `len(costs) > 1` already implies `kwh > 0`; the line's drawn sites (`CMP_BOUND`, `GUARD_OFF` `608c280e`) are killed and pinned above. No `survivor_triage` row can hold it: `LINE_REVERT` is not one of `mutation_table`'s operators.

## Red checks

- `tests / nightly-status`: main's own scheduled nightly red (run 48199695425), unrelated to this diff; the check is not required, and its repair is owned by #4183, outside this pull request.

## Forward-carry

none

## Friction

- design-reclassification: contradiction: the approved design's per-site table read 8531, 8718 and 9584 as killable; the code admits no separating input (Departures above), so they land as `equivalent` with the reason per row. Carry: dismissed: decided in this PR, reviewer judges the three rows.

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none







