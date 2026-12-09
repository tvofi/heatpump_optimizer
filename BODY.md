What each new check reads, through the production symbols (`describe_setup`, `render_text_summary`, `rank_sensor_gaps`, `outdoor_cop_miss_sek`, `suggest_house_power_entity`), against literal or production-derived expected values:
- `_slot_lines`' place filter (726 GUARD_OFF): the `Outside` and `Heat pump` sections list exactly the slots `describe_setup` places there. Mutant: every slot under every heading.
- `_slot_lines`' manual-setpoint arm (729 GUARD_OFF): a valve target with no entity and `mixing_valve_target: 21.0` renders `21 °C`. Mutant: `not configured`.
- `render_text_summary`'s two-zone branch (772 GUARD_OFF): a two-zone house lists upper, lower and floor-loop slots; a one-zone house lists the upper slot only. Mutant: the lower zone and floor loop vanish.
- `render_text_summary`'s valve branch (793 GUARD_OFF): a manual valve renders `* Mixing valve: manual` with its slots and no "not throttled" line; a valveless install names the valve under its buffer heading. Mutant: the manual install reads "none (delivery is not throttled)".
- `render_text_summary`'s gap panel (833 GUARD_OFF): a house-meter gap priced by `rank_sensor_gaps` (hourly house peak 4 kW against a 2 kW heat-pump-only peak: (4 - 2) kW × 90 per kW over 3 peaks = 60) adds the panel with `Whole-house power: 60`; the unpriced setup has no panel. Mutant: the panel never renders.
- `outdoor_cop_miss_sek`'s COP guard (875 GUARD_OFF and both 875 CMP_BOUND): a zero or negative true or guessed COP prices 0.0; 3.2 against 2.6 prices above 0. Mutants: `ZeroDivisionError` at a zero COP (each `<` mutant on its own operand).
- `suggest_house_power_entity`'s blank-id skip (997 GUARD_OFF): a Pulse-shaped candidate with `entity_id: ""` ahead of `sensor.pulse_power` yields `sensor.pulse_power`. Mutant: `""`.

Equivalents (both `survivor_triage/topology.py/_window_peak.GUARD_OFF.*.json`, reason in the record):
- 843 `if not series:`: off, an empty series reaches `tariff.metering_windows`, which returns a size-0 input unchanged, and the next guard returns the same 0.0. Only a numpy array of size > 1 separates the two, and no production caller passes one: `SensorGapAdvisorSensor._gaps` passes `sensor._numeric_samples`' list, and `describe_setup` passes the empty-tuple default.
- 848 `if windows.size == 0:`: reached only with a non-empty series, and `metering_windows` returns a non-empty array for every non-empty input (the input itself at one step per window, else head + full windows + tail, else `[mean]`). Deleting it would leave `windows.max()` relying on that cross-module contract with no local guard, so the guard stays and is triaged. Deleting the 843 guard instead would put a production edit into a tests-only diff to remove one equivalent site, with no behaviour gained.

The gap panel is reachable only for a setup that carries measured gaps: the config-flow overview (`config_flow._setup_overview_form`) builds its setup through `describe_setup`, whose `rank_sensor_gaps(config, language=...)` call has no probe history, so every row prices 0.0 there. The pin covers `render_text_summary`'s own contract for any caller, as `tests/features.py`'s `_sensor_gap_lines` check already does one level down.

D12 combination matrix: the diff changes no `custom_components/` or `www/` line, so no axis's behaviour changes and every golden is untouched by construction. The checks still drive the axes the pinned lines read. Zones: one and two (772, 726). Mixing valve: manual (throttling) and none (793, 729). Optional sensors: house power meter absent with a priced gap, outdoor probe present (833), and a Pulse candidate with and without an id (997). Buffer, DHW, secondary heat, emitters, control surface and cooling are read by no pinned line on these paths.

## Head

`3f9578b0de5c5142f18b3e407d2c1d8fc1e3c3db` (fixer seat r11-mutpin-topology-4146-conflict3, `date -u` 2026-12-09T12:41:17Z) is a two-parent merge of the previous handoff `f780666f55133ace6c0ef509591ee3bcafaad53f` and origin/main `d6da72aa8cd948f5033e91d65ad52e43b4f6c1d4`. A plain `git merge origin/main` in the fixer's worktree, with the clone's claimnotes driver configured. Review it as a delta: `git diff f780666f 3f9578b0`. The delta from the reviewed head starts at `--reviewed-head 79812ef9`. No production line, `killed_by` or `survivor_triage` record of this PR changed, and main did not move `topology.py`.

The one conflict was `tests/guard_pins.py`, in two hunks:
- The definitions hunk: this branch's `_summary_sections` and `_topology_pins()` and main's `R11-MUTPIN-optimizer` block (`_mpo_*` helpers and `_mpo_pins()`) were both appended after `_sidE_pins`. Resolved as a union: this branch's block whole, then main's block whole, both unchanged.
- The `main()` loop hunk: this branch's `_topology_pins()` loop and main's `_mpo_pins()` loop. Both are kept, topology first.

In the same merge commit, `_topology_pins`' seven site comments are re-derived to `topology.py`'s current lines: 726 → 766, 729 → 769, 772 → 812, 793 → 833, 833 → 873, 875 → 915 and 997 → 1037, the map `## Mutation proof` already used. They had stood 40 lines short since the `2dbbce10` merge. Each line was checked against its anchor text (`if slot["place"] != place:` at 766 … `if not entity_id:` at 1037).

Resolution checks at `3f9578b0`:
- `git diff origin/main -- tests/guard_pins.py | grep -c '^-[^-]'` prints 0. `git diff f780666f -- tests/guard_pins.py | grep -c '^-[^-]'` prints 7, which are the seven comment lines re-derived above, and with them filtered out (`grep -vc '# .*([0-9]\+)$'`) it prints 0. Had a side been dropped, a count would be non-zero. No `def` name is duplicated: `grep -oE '^def [A-Za-z_0-9]+' tests/guard_pins.py | sort | uniq -d` prints nothing.
- `python3 tests/closure.py select --diff $(git merge-base origin/main HEAD)` prints `MODE: SCOPED -- 3 script(s) run, 37 scoped out`. With `PYTHONPATH=tests/hastub`: `tests/doc_claims.py` prints `ALL 461 checks PASSED`, `tests/entities.py` prints `ALL 2926 ENTITY CHECKS PASSED`, and `tests/guard_pins.py` prints `ALL 575 GUARD PIN CHECKS PASSED`, each rc 0. Main's own `tests/guard_pins.py`, run at this tree in a scratch worktree, prints `ALL 568 GUARD PIN CHECKS PASSED`, rc 0. That is the null control: 575 − 568 = this PR's 7 checks, and both the topology and the optimizer families run. `python3 tests/structure.py` prints `STRUCTURE RATCHET PASSED`. The round's `vacuous_probe.py --head HEAD --base $(git merge-base origin/main HEAD)` prints `PASS -- 0 changed production file(s); rule A 0, B 0, C 0`.
- The nine pinned mutants were re-proved at this head (`## Mutation proof`): all nine read `PROOF`, rc 0.

`f780666f55133ace6c0ef509591ee3bcafaad53f` (fixer seat r11-mutpin-topology-4146-conflict2, `date -u` 2026-12-09T08:57:48Z) is the previous head `ff19255f7a676c28cc0165ac670458e1120dd81a` merged with origin/main `11409a606b93b5972910688360c0a1b252dcc870` (`1de9535e25`), then one commit on `tests/mutation_survivors.json`. Review it as a delta: `git diff ff19255f f780666f`, `--reviewed-head 79812ef9`. No pin, check, `killed_by` or `survivor_triage` record of this PR changed.

The merge is a plain `git merge origin/main` in the fixer's worktree, with the clone's claimnotes driver configured (`remerge_main.sh` pushes the PR head, which a fixer seat does not). The one conflict was `tests/mutation_survivors.json`: main's nightly (runs 48199695425, 47457229117, measured on main without this PR) added three topology.py rows next to rows this PR had deleted. Resolution rule: a main row whose anchor this PR's ledger records (`killed_by` or `survivor_triage`) leaves the list; every other main row stays. Main's own file holds 262 rows, of which 0 carry a `killed_by` or `survivor_triage` record on main (computed over `git ls-tree` of both ledger maps); had the rule been wrong for main, that count would be non-zero. Applied to this PR's records, the rule removes five main rows:
- `_slot_lines GUARD_OFF 19d00597` (`killed_by/topology.py/_slot_lines.GUARD_OFF.19d00597.json`) and `outdoor_cop_miss_sek CMP_BOUND d3739792` (`killed_by/…/outdoor_cop_miss_sek.CMP_BOUND.d3739792.json`): the conflict hunk.
- `_window_peak GUARD_OFF e2ff8077` (`survivor_triage/topology.py/_window_peak.GUARD_OFF.e2ff8077.json`): the conflict hunk; triaged equivalent, so it leaves as main's file keeps no triaged row.
- `suggest_house_power_entity GUARD_OFF 84888766`: deleted by this PR since its first head, unchanged.
- `render_text_summary GUARD_OFF a97a8002` (`killed_by/…/render_text_summary.GUARD_OFF.a97a8002.json`): kept by the `dc9a6879` resolution, now dropped in `f780666f` by the same rule, as `record_survivors` would at the next nightly.

Resolution checks at `f780666f`:
- `git diff origin/main -- tests/mutation_survivors.json` deletes exactly those five rows and adds no line; `mutation_table.load_survivors` reads 257 rows (262 less 5), and `survivors_text` of that record equals the file byte for byte.
- `python3 tests/closure.py select --diff $(git merge-base origin/main HEAD)` prints `MODE: SCOPED -- 3 script(s) run, 37 scoped out`. With `PYTHONPATH=tests/hastub`: `tests/doc_claims.py` `ALL 461 checks PASSED`, `tests/entities.py` `ALL 2926 ENTITY CHECKS PASSED`, `tests/guard_pins.py` `ALL 513 GUARD PIN CHECKS PASSED`, each rc 0; main's own `tests/guard_pins.py` at this tree prints `ALL 506 GUARD PIN CHECKS PASSED` (the null control: 513 − 506 = this PR's 7 checks). `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED`. The round's `vacuous_probe.py --head HEAD --base $(git merge-base origin/main HEAD)`: `PASS -- 0 changed production file(s); rule A 0, B 0, C 0`.
- The pinned mutants, re-keyed to the merged `topology.py` line numbers (main moved them; this PR changes no production line): see `## Mutation proof`, all nine `PROOF`.

`ff19255f7a676c28cc0165ac670458e1120dd81a` merges the authored code head `2dbbce10a067b10bad8795932deaf2388b4b4b0d` and then merges origin/main `0f62c9d2cc` (an automatic merge by the orchestrator's script; any resolution inside the code head is described below) into this PR's previous head.

`2dbbce10a067b10bad8795932deaf2388b4b4b0d` is a two-parent merge of the previous head `545cb0ae594e172ce43d3251937feb52c281aa57` and origin/main `2d1d24a48c9c99978c9cfd8a8a82f57d9ad1fabe` (`date -u` 2026-12-09T00:46:32Z). Review it as a delta: `git diff 545cb0ae 2dbbce10a0`. Two files conflicted:
- `tests/guard_pins.py`: this PR appended `_summary_sections` and `_topology_pins()` (7 checks); main appended the `R11-MUTPIN-sysid` block, `_sidM_*` checks and `_sidM_pins()` (and its other pin families), at the same place. Resolved as a union: this PR's block, closed by its own `}`, then main's block unchanged. Both loops in `main()` merged cleanly and run both families.
- `tests/mutation_survivors.json`: this PR deletes the two topology.py rows its pins retire (`outdoor_cop_miss_sek CMP_BOUND d3739792`, `suggest_house_power_entity GUARD_OFF 84888766`); main added `wear.py:wear_price_per_start CMP_BOUND cbef328b` beside the second. Resolved as main's file minus those two rows.

Resolution checks at the merged head:
- `git diff origin/main -- tests/guard_pins.py` removes no line; `git diff origin/main -- tests/mutation_survivors.json` removes exactly the two topology.py rows above. Every `^-` line of `git diff 545cb0ae -- <file>` is also a `^-` line of `git diff $(git merge-base 545cb0ae origin/main) origin/main -- <file>` for both files (`comm -23` prints nothing), so the merge drops none of this PR's lines.
- `mutation_table.load_survivors` reads 229 rows (main's 231 less 2), unique keys, and `survivors_text` of that record equals the file byte for byte.
- `python3 tests/closure.py select --diff $(git merge-base origin/main HEAD)` prints `MODE: SCOPED -- 3 script(s) run, 37 scoped out` (`tests/doc_claims.py`, `tests/entities.py`, `tests/guard_pins.py`): `PYTHONPATH=tests/hastub python3 tests/doc_claims.py` prints `ALL 461 checks PASSED` and `tests/entities.py` `ALL 2926 ENTITY CHECKS PASSED`, both rc 0. `PYTHONPATH=tests/hastub python3 tests/guard_pins.py` prints `ALL 513 GUARD PIN CHECKS PASSED`, rc 0; main's own `tests/guard_pins.py` run at the merged tree prints `ALL 506 GUARD PIN CHECKS PASSED`, rc 0, so the merge adds exactly this PR's 7 checks. `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED`. The round's `vacuous_probe.py`: `PASS -- 0 changed production file(s); rule A 0, B 0, C 0`.

Head `545cb0ae594e172ce43d3251937feb52c281aa57`: the orchestrator re-issued `c4d5951818ee0e1dac30bf562f4b5604c69bf0ca` with the same tree and parents and tvofi's numbered identity, its Cursor Agent author removed, and dropped the stale first copy of this body that the fixer's update had left above this one. It re-cuts D5 s6 under its unit cap on top of 9d768418, whose review was blocked introduced-red. This head has no review yet; one is owed through `bus.sh dispatch`.

`c4d5951818ee0e1dac30bf562f4b5604c69bf0ca` re-cuts D5 seats s6, s8 and s10 to the split already on origin/main (`2c22955e7d`, `7d28869eee`, resolved in `d9ca51fd8d`). `python3 -I tools/audit/check_scopes.py --repo . --ref 7a0615c593` and the same command with `--ref 9d768418` both refuse D5: seat s6 holds 4504 of `text_ledger`'s D5 units against `ledger.max_units` 4500. The branch diff does not move s6 (s10 moves 4093 to 4103, still under the cap). `python3 -I tools/audit/check_scopes.py --repo . --ref HEAD` at `c4d5951818` prints `ok D5` with s6 3824, s8 3741 and s10 4339. The two `tests/mutation_survivors.json` rows stay deleted.

The two steps job 146518408211 failed, re-run at this head:
- `python3 -I dev/audit/harnesses/owner_only_channel.py` prints `OWNER-ONLY CHANNEL HELD` and `RESULT arms=48 failed=0`, rc 0.
- The `self-tests-outside-seat` block in `.github/workflows/governance.yml` (from `python3 -I tools/audit/archscore/gate.py --self-test` through `python3 -I tools/policy/agreement_py.py --restore`) exits 0. Inside it, `python3 -I tools/audit/check_scopes.py --self-test --repo .` prints `SELF-TEST passed (every perturbed scope refused)`. The `FAIL D1 mode=cells seats=3 universe=115` and `FAIL D2 mode=cells seats=3 universe=115` lines are that self-test's planted owned-twice and emptied-seat perturbations; the exit is 0.

`9d76841836672c92d431edf4008ff252c11ee278` merges the authored code head `dc9a68793f4cdb9a388a27dcba49acdf9c5bbf45` and then merges origin/main `7a0615c593` (an automatic merge by the orchestrator's script; any resolution inside the code head is described below) into this PR's previous head.

`783c0cd4434c8def66664802f35b7115e961af6e` merges the authored code head `dc9a68793f4cdb9a388a27dcba49acdf9c5bbf45` and then merges origin/main `9cd3b1e48e` (an automatic merge by the orchestrator's script; any resolution inside the code head is described below) into this PR's previous head.

`dc9a68793f4cdb9a388a27dcba49acdf9c5bbf45` is a two-parent merge of the previous head `79812ef908502e624bc8e22b814004ea48f789af` and origin/main `3deb75ef5484b98c6538d51ecb619c0946935181` (`date -u` 2026-12-07). Review it as a delta: `git diff 79812ef9 dc9a6879`, `--reviewed-head 79812ef9`. The one conflict was `tests/mutation_survivors.json`: main added 37 rows and removed 4; this branch removed the two topology.py rows its pins retire (`outdoor_cop_miss_sek CMP_BOUND d3739792`, `suggest_house_power_entity GUARD_OFF 84888766`) and added none. Resolved as a union of both sides' changes: main's file minus those two rows, written in `mutation_table.survivors_text`'s canonical form. No pin, survivor triage, killed_by record, check or claim of this PR changed, and main did not move `topology.py` or `tests/guard_pins.py` since the previous head.

Main's new row `topology.py:render_text_summary GUARD_OFF a97a8002` (run 47725304194, measured on main without this PR) names an anchor this PR pins (`killed_by/topology.py/render_text_summary.GUARD_OFF.a97a8002.json`). It is kept, as the union requires; `record_survivors` drops it at the first nightly push after merge, since a row stays only while its anchor is unpinned. `load_survivors` reads it as an ordinary row, and only `drain_pool` reads the file (`tests/closure.py` INERT entry), so it changes no gate script's outcome.

Resolution checks at the merged head:
- `git diff origin/main -- tests/mutation_survivors.json` deletes exactly the two topology.py rows above and adds nothing: the same `^[-+]` lines as this PR's own diff against its earlier merge base.
- Read-back through the production reader: `mutation_table.load_survivors(Path("tests/mutation_survivors.json"))` returns 161 rows (main's 163 less 2), and `survivors_text` of that record equals the file byte for byte.
- No gate script's closure reads the file (it is on `tests/closure.py`'s `INERT` list; its reader and writer are pinned in `tests/entities.py` on temporary files, left to CI). The scripts the diff selects: `python3 tests/closure.py select --diff $(git merge-base origin/main HEAD)` prints `MODE: SCOPED -- 3 script(s) run, 37 scoped out`; `PYTHONPATH=tests/hastub python3 tests/guard_pins.py` prints `ALL 465 GUARD PIN CHECKS PASSED`, rc 0, all 7 `R11-MUTPIN-topology` checks `ok` (465 as at the previous head: main added no guard pin since). `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED`. The round's `vacuous_probe.py` over the merge base: `PASS -- 0 changed production file(s); rule A 0, B 0, C 0`.

The previous merge (`67baa25aae`, resolving `tests/guard_pins.py` against main's `_lgm_pins()` loop) and its checks are unchanged; its head note is in this PR's history.

The reviewed head's own measurement, kept: 896341d665ca7cc9aa1437855314e1977b21a3c3, merge base 8a9c9a5e54b9a42fcc70d0baab4f765bfbeaee3a.

## Mutation proof

Re-proved at `3f9578b0` (and before it at `f780666f`, with identical lines): `PYTHONPATH=tests/hastub python3 tools/audit/seat/mutant_run.py --probe --diff "$(git merge-base origin/main HEAD)...HEAD" --spec <spec> --cmd 'python3 tests/guard_pins.py'`, the spec being the nine killed mutants below with each `old` taken as its whole line (newline-delimited, one occurrence) at the merged head; rc 0:

```
PROOF 766_GUARD_OFF_place: killed by tests/guard_pins.py, which the diff changed; green on the head and on an inert edit
PROOF 769_GUARD_OFF_manual_setpoint: killed by tests/guard_pins.py, which the diff changed; green on the head and on an inert edit
PROOF 812_GUARD_OFF_two_zone: killed by tests/guard_pins.py, which the diff changed; green on the head and on an inert edit
PROOF 833_GUARD_OFF_valve: killed by tests/guard_pins.py, which the diff changed; green on the head and on an inert edit
PROOF 873_GUARD_OFF_gap_lines: killed by tests/guard_pins.py, which the diff changed; green on the head and on an inert edit
PROOF 915_GUARD_OFF_cop: killed by tests/guard_pins.py, which the diff changed; green on the head and on an inert edit
PROOF 915_CMP_BOUND_cop_true: killed by tests/guard_pins.py, which the diff changed; green on the head and on an inert edit
PROOF 915_CMP_BOUND_cop_guess: killed by tests/guard_pins.py, which the diff changed; green on the head and on an inert edit
PROOF 1037_GUARD_OFF_entity_id: killed by tests/guard_pins.py, which the diff changed; green on the head and on an inert edit
```

Each also prints `ADVISORY … rule C` (the mutant edits no line the diff added): this is a tests-only diff pinning existing production lines, as above. Line map, previous measurement → merged head: 726 → 766, 729 → 769, 772 → 812, 793 → 833, 833 → 873, 875 → 915, 997 → 1037; the two triaged equivalents 843 and 848 are not re-run (no kill is claimed for them).

The reviewed head's measurement, kept:

`PYTHONPATH=tests/hastub python3 tools/audit/seat/mutant_run.py --spec <spec> --cmd 'python3 tests/guard_pins.py'`, the spec being the box's 11 survivors' `old`/`new` from `mutation_table.inventory()` (each `old` occurs once). At the head (killed after):

```
SURVIVED NULL
KILLED 726_GUARD_OFF_place
KILLED 729_GUARD_OFF_manual_setpoint
KILLED 772_GUARD_OFF_two_zone
KILLED 793_GUARD_OFF_valve
KILLED 833_GUARD_OFF_gap_lines
SURVIVED 843_GUARD_OFF_series
SURVIVED 848_GUARD_OFF_size
KILLED 875_GUARD_OFF_cop
KILLED 875_CMP_BOUND_cop_true
KILLED 875_CMP_BOUND_cop_guess
KILLED 997_GUARD_OFF_entity_id
```

The same spec and command at the merge base 8a9c9a5e54 (alive before): `SURVIVED` on NULL and on all eleven.

Each kill fails the check written for it (`guard_pins.py` run on a copy with one mutant applied, `FAIL` lines counted): 726 fails the place check and the two-zone check (its sections gain every slot); 729 the setpoint check; 772 the two-zone check; 793 the valve check and the setpoint check (the valve target slot renders only under a throttling valve); 833 the gap-panel check; each 875 mutant the COP check; 997 the Pulse check. Each is rc 0 failed 0 → rc 1 failed 1 or 2, recorded in its `killed_by` reason. The nine drained pins are the box's measurement, re-keyed: `tests/env_drift.py` ×3, `tests/features.py` ×3, `tests/entities.py`, `tests/guard_pins.py` and `tests/typing_ruler.py` one each, from `seats/topology/pins.json`.

## Null control

The NULL mutant (no edit) SURVIVED at both ends, so each kill comes from the mutant's edit. On the unmutated head, `PYTHONPATH=tests/hastub python3 tests/guard_pins.py` prints `ALL 451 GUARD PIN CHECKS PASSED`, rc 0, with all seven new checks `ok`. Each check carries a row the guard must leave alone: the one-zone house (772), the valveless install (793), the unpriced setup with no panel (833), the 3.2/2.6 COP pair pricing above 0 (875), and the id-bearing Pulse candidate (997).

## Figures

- topology.py unpinned sites, base 20 → head 0: `python3 tests/mutation_table.py --list <OP> | grep 'heatpump_optimizer/topology.py' | grep -c UNPINNED`, run per operator at each end: GUARD_OFF 14 → 0, RETURN_DEL 4 → 0, CMP_BOUND 2 → 0; BOOLOP, CLAMP_DROP, CONST and RAISE_DEL read 0 at both ends. If the rule missed the sites, the base would read 0.
- Kill rate: 18 killed / 20 in scope (in scope = the base's UNPINNED topology.py rows over every LISTED operator); 2 equivalent, 0 gap. Same count from `mutation_table.unpinned_sites(load_budgets(), inventory(None, LISTED))` filtered to topology.py: 20 at the base, 11 after `apply_drained`, 0 at the head.
- D5 s6 units: `python3 -I tools/audit/check_scopes.py --repo . --ref 7a0615c593` and `--ref 9d768418` both print `over ledger.max_units 4500: s6 holds 4504 units`. `python3 -I tools/audit/check_scopes.py --repo . --ref HEAD` at `c4d5951818` prints `ok D5` with s6 3824, s8 3741, s10 4339. If the re-cut had not moved the globs, s6 would still print 4504.
- Survivor register rows for topology.py: `grep -c heatpump_optimizer/topology.py tests/mutation_survivors.json` reads 2 at the base and 0 at the head; `git diff 8a9c9a5e54 -- tests/mutation_survivors.json` deletes those two rows only.
- Scope: `python3 tests/closure.py select --diff 8a9c9a5e54` prints `MODE: SCOPED -- 3 script(s) run, 37 scoped out`, naming `tests/doc_claims.py` (`ALL 449 checks PASSED`), `tests/entities.py` (`ALL 2896 ENTITY CHECKS PASSED`) and `tests/guard_pins.py` (`ALL 451 GUARD PIN CHECKS PASSED`).
- `python3 dev/audit/harnesses/features_freeze.py --check`: `FEATURES FREEZE: HOLDS (0 refusal(s))`.
- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED`.

## Red checks

- `tests / nightly-status`: main's scheduled nightly red (run 48199695425), which reads the last concluded scheduled nightly on main, not this diff. It is not a required check: `merge_train.py owed-reds` does not list it. The fix for main's nightly `slow` lane is owned by #4183, outside this pull request.

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none



