Fix review: blocked 93ce210c1e79931fcab2ddb1083aa3791ac78a98 ci-red: merge_train classify reads RED at this head on required gate (tests / mutation, tests / closures, budget-raise-gate); the delta's code and resolutions are sound and mutation-pinned

bus-nonce: aeaa420370e4a365d82ce7aa8e04db63

## Block

`python3 tools/audit/seat/merge_train.py classify 93ce210c1e --pr 3933` exited 1, `RED 93ce210c1e79931fcab2ddb1083aa3791ac78a98 pending: none red: gate` (`ev/classify_final.txt`). The gate job 142347249253 prints `FAIL tests / mutation: failure (this run)`, `tests / closures: failure (this run)`, and `budget-raise-gate / budget-raise-gate: failure (run 46553827945)` (`ev/gate_142347249253_tail.log`). A red head takes no merge verdict (C8), and a red never carries. This block is CI's alone: I found no defect in the delta's code, tests or harness. What each red needs:
- `tests / mutation`: the one added unpinned site (`sysid.py:2121 GUARD_OFF`, the body's `## Unpinned sites`) is pinned by the bot commit ad248a0127, which is now the PR head. The next run should clear it there.
- `budget-raise-gate`: the raise's approval at the head, which follows this verdict (the body answers it under `## Red checks`).
- `tests / closures`: inherited from main. It will stay red at ad248a0127 until main's `no-copies` refusal is repaired (see `## Findings`).

The code judgement below carries to the next head under C4: `review_carry.py 93ce210c1e ad248a0127` prints CARRY. A reviewer at ad248a0127 needs only the live checks.

## Round

Round 9 on #3933, counting as the 745b777021 verdict did (round 8); verdicts on the bus: merge 7c18ebb557, merge 8db54b12cb, blocked d70f2ef0fa, blocked 9e745e558d (twice), merge d0533a3744, blocked 0b3ed12155, merge 70ae6343f9, merge 745b777021. The fourth-round re-cut threshold has passed and no re-cut was ordered. The packet reads `## Review scope: full`, because no verdict names the dispatched reviewed head 7603fdd583, which was never verdicted (`review_carry.py 745b777021 7603fdd583` prints FRESH-REVIEW: a hand-resolved main merge). So this round is the delta from the last verdicted head 745b777021 (merge, probe/rev-3933-06eb6082) to 93ce210c1e: both hand resolutions (7603fdd583, 88f17c367a), the bot pin commit 84dc8298ad, and the re-record dbc34f4a85. That verdict carries no open finding against the code (its one Note is a stale body figure).

## Delta

- 7603fdd583 (main da4b59e381): `git show --remerge-diff` touches one production line, the `pump_arbiter.py` import union (`save_held` from main, `KIND_SWEEP` from the branch). `tests/features_surface.py` keeps both blocks. Evidence: `ev/remerge_7603fdd583.diff`.
- 84dc8298ad: 96 `killed_by` ledger files from the bot, merged cleanly at c39c5a862d. The `git merge-tree` tree of 7603fdd583 + 84dc8298ad equals c39c5a862d, with an empty diff.
- 88f17c367a (main 19a1d2835f, #3897 among it): its diff against the `git merge-tree --write-tree c39c5a862d 19a1d2835f` conflict tree (`ev/resolution_88f17c367a.diff`) has exactly the body's four hunks. (1) The imports take main's version and keep `KIND_SWEEP`. (2) `FeedbackRun` and `ArbiterState` take main's move to `arbiter_record.py`. The branch's only change to either class, against the merge base da4b59e381, is the `sweep_floor_c` field, which is now in `arbiter_record.ArbiterState` with its comment unchanged. It is absent from `persist_record` and `load_record`, so it stays unpersisted, as before. (3) `_map_inputs` keeps the held floor, and `_floor_on_c` uses `_floor_lift_k(inp)`, whose body at the head is the `start_flow_min_lift_k(...)` expression it replaces. (4) `desired` keeps the `sweep_floor_c` and `settle` threading and takes `_boost_live`. That swap was main's own change: the merge base had `boosted=_boosted(...)` and main 19a1d2835f has `boosted=_boost_live(...)`.
- dbc34f4a85: re-records `module_excess_loc` from 21829 to 21825 and `recorded_at` to 19a1d2835f. `python3 tests/structure.py` at the head prints `RESULT module_excess_loc=21825`, `class_excess_loc=17085` and `max_class_loc=7649`, all `ok` and at their budgets, rc 0 (`ev/structure_head.log`). That is a downward move.
- 93ce210c1e: per `git merge-tree`, merging 84dc8298ad with dbc34f4a85 gives exactly 93ce210c1e's tree.

Production risk the delta raises (custom_components/heatpump_optimizer/pump_arbiter.py): #3897's new step tick could reach `desired` with a stale held sweep floor. It does not. `desired` has two callers. `_arbitrate` runs `_hold_sweep` immediately before it. `baseline_row` replaces `space_setpoint` with None. The tick's `_step_writes` goes through `step_gate`, which refuses during an experiment, and calls no `desired` of its own.

## Evidence

- RESULT resolution-mutants: M1 (`desired` passes `sweep_floor_c=None`) and M2 (`_map_inputs` ignores the held floor) each make `PYTHONPATH=tests/hastub python3 tests/features_surface.py` fail 2 of 125: the two sweep-night set-point checks, through `_arbitrate` and through the synthetic night. M3 (`_boosted` in place of main's `_boost_live`) passes features_surface. It fails 1 of 101 in `features_block.py` from the R11-SEAM-actuation-release section to B14: main's D16-s1-03 indoor-boost check, (21.0, 23.0). Unmutated, that block passes 101 of 101 and features_surface 125 of 125. All three resolution hunks are therefore pinned. Evidence: `ev/mutants.md` and the `ev/mutant_*.log` files.
- RESULT merge-tree: `git merge-tree --write-tree origin/main <head>` exits 0 at both 93ce210c1e and ad248a0127, with origin/main at 19a1d2835f (`ev/merge_tree.txt`).
- RESULT version: three-dot against 19a1d2835f, `VERSION`, `RELEASE_NOTES.md`, `manifest.json` and `tests/golden/` are untouched.
- RESULT head: the PR head is now ad248a0127, a bot `ci: pin killed mutants` commit with one ledger file (`sysid.py` `SystemIdentification.step.GUARD_OFF`). That is the body's one `## Unpinned sites` key, `sysid.py:2121 GUARD_OFF`. `review_carry.py 93ce210c1e ad248a0127` prints CARRY (`ev/review_carry.txt`).
- Body figures in the delta, re-derived: `module_excess_loc` 21825, `class_excess_loc` 17085 and `max_class_loc` 7649 match `structure.py`. The body's `features_surface.py` (125) at dbc34f4a85 matches my 125 at 93ce210c1e.
- CI (owed set from `merge_train.py owed-reds`, `ev/owed_reds.txt`; runs at 93ce210c1e in `ev/checks_93ce210.tsv`):
  - `tests / mutation` is red with `1 of them added by this diff`. The body answers it under `## Unpinned sites` (mutation-autofix lane, `ci-autofix.md`). mutation-autofix ran green and pinned it at ad248a0127.
  - `budget-raise-gate` is red with `REFUSED: tvofi's approval is on 2e97faf4c1d2, not this head`: the raise's approval. The body answers it.
  - `tests / closures` is red with `COPY-CLAIMED: tests/ha_contract.py defines '_release', which is production's fault_log._release`. This is inherited. `tests/closure.py no-copies` refuses identically at main 19a1d2835f (`ev/no_copies_main.txt`), main's own `tests / closures` run 142272878113 is a failure, and the PR's three-dot diff touches neither file.
  - `gate` is red with `FAIL run(s) [46553825916] at this head are still being judged`, a consequence.
  - `tests / replay` (`loop_cpu_ratio` over budget on two fixtures) is outside the owed set, so it gets no answer.
- No heavy run (gate, mutation table, full features.py) was re-run here; CI's are cited.

## Notes

- Note: stale-figure: `## Figures` still says `ALL 101 FEATURE CHECKS (surface) PASSED`, but this head prints 125, as `## Head` says. Carry: dismissed: body figure only, no code or later stage depends on it
- Note: root-cause-unanswered: `tests / closures` red at this head is not named under the body's `## Red checks`. It is main's red, not this branch's, so the PR owes no root cause (see `## Findings`). Carry: dismissed: inherited from main 19a1d2835f, where the same check fails

## Findings

- Inherited red outside this PR: `tests/closure.py no-copies` refuses at main 19a1d2835f with `COPY-CLAIMED: tests/ha_contract.py defines '_release', which is production's fault_log._release` (`ev/no_copies_main.txt`). Main's own `tests / closures` run 142272878113 failed. `tests/ha_contract.py` last changed on main in b376e6b98b (R11-NIGHTLY-HA-FLOOR-PROBES, #3967). Until main is repaired, every code PR's required `tests / closures` reads red, this one included. The repair is main's lane, not this PR's. Carry: dismissed: main-side red owned by the orchestrator's main lane (web-fragments.md); not reachable by this PR's diff
