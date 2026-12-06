Mutation-test debt for `custom_components/heatpump_optimizer/battery.py` (R11-MUTPIN-battery). Every unpinned site of the module at the merge base is now killed and pinned: kill rate **10/10** sites in scope, 0 equivalent, 0 gap. Three of them are the mutpin box's drain at 004f30d3f5 (`seats/battery` of df0658e4bc), applied with `mutation_table.apply_drained` against this tree, which re-keyed both anchors unchanged (`changed`; the CLAMP_DROP anchor covers two sites). The seven the box left alive are killed by a new section of `tests/features_plan.py`, the `plan` seam script (`features_freeze.py --seam` reads its home as `plan`; `tests/features.py` is frozen). The register row `battery.py:VirtualBattery.hours_of_autonomy GUARD_OFF e40d56fc` in `tests/mutation_survivors.json` is retired, since its anchor is now pinned (`record_survivors` keeps a row only while its anchor is unpinned). No site moved and no other PR pinned one between the measured head and the merge base: `mutation_table.drain_changed` applied both drained pins, and the base's `--list` draws exactly the 10 sites below.

What each new check pins, all through the production symbols (`battery.build`, `StorageComponent`, `VirtualBattery`), compared with literal expected values:
- `hours_of_autonomy`'s rate guard (136 GUARD_OFF): a summer house, outdoors warmer than every zone, with no tank store has zero standing loss, so autonomy is `None`, single- and two-zone. Mutant: `ZeroDivisionError`.
- `VirtualBattery.soc`'s span guard (112 GUARD_OFF): a zero-width comfort band with the slab cap at its floor has no usable span but still holds heat, so SOC is 0, single- and two-zone. Mutant: `ZeroDivisionError`.
- The inclusive tolerances (67, 112, 148 CMP_BOUND at 1e-9 kWh; 136 CMP_BOUND at 1e-6 kW): a store exactly at each tolerance reads empty (SOC 0, round trip 0, autonomy `None`). Mutant `<`: SOC 1.0, round trip 1.0, autonomy 1e6 h.
- `build`'s slab ceiling clamp (316 CLAMP_DROP): a 531 °C cap (the unclamped settlement cap at the schema's minimum transfer, from the battery.py comment) reports the plant rating, at 70 °C and at a 45 °C rating, single- and two-zone. Mutant: 531 °C. This clamp is unreachable through the coordinator today, because `optimizer.slab_settlement_cap` already bounds its return by `buffer_max_temp`. The pin covers `build`'s own contract for any caller.

D12 combination matrix: the diff changes no `custom_components/` or `www/` line, so no axis's behaviour changes and every golden is untouched by construction. The checks still drive the axes the pinned lines read. Zones: single and two-zone on every guard. Buffer and DHW stores: absent rows hit the zero-loss guard; present rows (`dhw_enabled`, a 750 L valved buffer) are the null rows with a finite autonomy. Emitter, secondary heat, mixing valve beyond the buffer-store signal, control surface, optional sensors and cooling are read by no pinned line (`battery.py` reads none of them on these paths).

## Head

a755642bc0852f85330f286b103611ebc6e297db, merge base 8a9c9a5e54b9a42fcc70d0baab4f765bfbeaee3a (= origin/main at 2026-12-06T10:40Z).

Resolution delta since a8e9b788083a649af2e4de3fdd8f17a6fdac9899 (the reviewed head), the only thing to check: a755642 is `git merge origin/main` into a8e9b788 (not a rebase), with one conflict, in `tests/mutation_survivors.json`. Main added 24 register rows (120 lines, nightly run 47590023953) beside the row this PR retires; this PR deletes the 5 lines of `battery.py:VirtualBattery.hours_of_autonomy GUARD_OFF e40d56fc`. The resolution is the union: the merged file equals main's file with that one row removed (`json.load` equality checked, and `diff <(git show 8a9c9a5e:tests/mutation_survivors.json) tests/mutation_survivors.json` prints only those 5 lines); every row of a8e9b788's file is present unchanged (107 rows ⊂ 131 merged; main 132). No other file was edited by hand; every other path merged without conflict. `python3 tests/mutation_table.py --carry-rows 8a9c9a5e HEAD` reports `CARRIED` with no refusal and leaves the tree clean. The earlier code head was dcdccb293a2f20993a64aefb759769a7e57cfbf0, merge base 3f27f27d600a4427b574d282377658979ecb700f; the evidence below was measured there and the merge changes no line it reads.

## Mutation proof

`PYTHONPATH=tests/hastub python3 tools/audit/seat/mutant_run.py --spec <spec> --cmd 'python3 tests/features_plan.py'`, the spec being the seven sites' `old`/`new` from `mutation_table.inventory()`. The two `if usable <= 1e-9:` lines carry their two preceding lines so each `old` occurs once. Run at the head (killed after):

```
mutant_run: per-mutant timeout 342s = max(60, 3 x max(tests/features_plan.py recorded 77s, this host's baseline 114.2s))
SURVIVED NULL
KILLED battery.py:67 CMP_BOUND
KILLED battery.py:112 CMP_BOUND
KILLED battery.py:112 GUARD_OFF
KILLED battery.py:136 CMP_BOUND
KILLED battery.py:136 GUARD_OFF
KILLED battery.py:148 CMP_BOUND
KILLED battery.py:316 CLAMP_DROP
```

The same spec and command at the merge base 3f27f27d60 (alive before):

```
SURVIVED NULL
SURVIVED battery.py:67 CMP_BOUND
SURVIVED battery.py:112 CMP_BOUND
SURVIVED battery.py:112 GUARD_OFF
SURVIVED battery.py:136 CMP_BOUND
SURVIVED battery.py:136 GUARD_OFF
SURVIVED battery.py:148 CMP_BOUND
SURVIVED battery.py:316 CLAMP_DROP
```

The three drained pins are the box's measurement, re-keyed: 151 CLAMP_DROP ×2 by `tests/env_drift.py` (rc 0 → 1, 5 failed) and 148 GUARD_OFF by `tests/entities.py` (rc 0 → 1, 1 failed), from `seats/battery/pins.json`.

## Null control

The NULL mutant (no edit) SURVIVED at both ends, so each kill is the edit's. On the unmutated head, `PYTHONPATH=tests/hastub python3 tests/features_plan.py` prints `ALL 121 FEATURE CHECKS (PLAN SEAM) PASSED`, rc 0, with every new check `ok`. Each guard check has an in-section null row that the guard must not swallow: a tank store with a finite autonomy, a comfort band with 0 < SOC < 1, a store at twice each tolerance (SOC 1.0, round trip 1.0, autonomy 5e5 h), and a 27 °C cap passing the clamp unchanged.

## Figures

- battery.py unpinned sites, base 10 → head 0: `python3 tests/mutation_table.py --list <OP> | grep 'heatpump_optimizer/battery.py' | grep -c UNPINNED`, run per operator: CMP_BOUND 4 → 0, GUARD_OFF 3 → 0, CLAMP_DROP 3 → 0; RETURN_DEL, RAISE_DEL, BOOLOP and CONST read 0 at both ends. A rule that missed the sites would read 0 at the base.
- Kill rate: 10 killed / 10 in scope (in scope = the base's UNPINNED battery.py rows over every LISTED operator); 0 equivalent, 0 gap. Same count from `mutation_table.unpinned_sites(load_budgets(), inventory())` filtered to battery.py: 10 at the base, 7 after `apply_drained`, 0 at the head.
- Survivor register rows for battery.py: `grep -c heatpump_optimizer/battery.py tests/mutation_survivors.json` reads 1 at the base and 0 at the head. The pre-existing `survivor_triage/battery.py/VirtualBattery.charge_rate_kw.CLAMP_DROP.b403cdd2.json` is unchanged and was never unpinned.
- Scope: `python3 tests/closure.py select --diff 3f27f27d60` prints `MODE: SCOPED -- 3 script(s) run, 37 scoped out`, naming `tests/doc_claims.py` (`ALL 449 checks PASSED`), `tests/entities.py` (`ALL 2896 ENTITY CHECKS PASSED`) and `tests/features_plan.py` (`ALL 121 FEATURE CHECKS (PLAN SEAM) PASSED`).
- `python3 dev/audit/harnesses/features_freeze.py --check`: `FEATURES FREEZE: HOLDS (0 refusal(s))`.
- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED`.

## Red checks

- `pr-contract / pr-contract`: red in two earlier attempts at a8e9b788 (jobs 145966572536 at 02:48Z and 145966568017 at 04:19Z), both on step 8 `Wait for code scanning and list its open alerts`: `FAIL closed: no run at this head owns a finished codeql unit for base 'main' after 600 s`. That is the codeql wait timing out while runners were held by the CI-priority cancel, not a defect of this branch; job 145965621474 at 05:23Z passed at the same head. No cheaper detector exists, because the step waits on CI's own codeql run.
- `gate`: red because the gate found no completed `CI code` run at a8e9b788 judged against base `main` (`FAIL prelude: cancelled`): run 47593299229 was cancelled, so nothing was judged. Not a defect of this branch; no cheaper detector exists, because no failure occurred: the answer is a re-run of run 47593299229. Carry: dismissed: a cancelled run, not a failure on this branch.
- `prelude`: cancelled, not failed, at a8e9b788: runs 47593299229, 47592744838 and 47592744104 were cancelled at 2026-12-06T01:35Z by the CI-priority cancel; the gate reads `FAIL prelude: cancelled`. Not a defect of this branch; no cheaper detector exists, because no failure occurred: the answer is a re-run. Carry: dismissed: a cancelled run, not a failure on this branch.

## Forward-carry

- `battery.py`'s comment above `build`'s slab `max_temperature` says the optimizer "settles against the unclamped cap exactly as before" and that the unboundedness is "still open against the optimizer itself". `optimizer.slab_settlement_cap` now returns `min(..., params.buffer_max_temp)` (issue #87), and `tests/features.py`'s "the raw cap is itself bounded at the schema's minimum transfer" pins that. Correcting it would put a production comment edit into a tests-only mutpin diff. No group in this round owns battery.py prose, and the clamp's behaviour is pinned here. Carry: dismissed: comment-only staleness with no behaviour; the clamp it describes is pinned by this PR and the optimizer-side bound by tests/features.py

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none



