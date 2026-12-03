R11-RECUT-sysid (learners seam, `sysid.py`). Three items.

(1) Carry 0 is built here. At the merge base it re-measured as stated: the check's probe arm read `'an open window'` on a noon cycle nothing stood down. An armed fit's or probe's hold is now the cycle's own, as a sweep's already was. `stand_down` writes `held` and, for the fit and probe kinds, only a start cleared it, so a cycle nothing stood down still published an earlier reason. `_may_start` re-derives every kind's hold; the sweep's start gate alone sets it again. The clear at the start in `SystemIdentification.step` is now redundant and goes. Alternatives: clearing `held` in the coordinator before `stand_down` lost, because it puts experiment state in `coordinator.py` and leaves `_may_start` describing only the sweep; a per-kind branch in `_may_start` lost, because it keeps two clearing paths where one predicate covers all kinds.

(2) #3767 (P5). Nothing is built. The refusal of the unlearned intercept width was re-measured at the merge base and is put to the owner below. The issue stays open until the owner confirms.

(3) #3921: the six D3 sysid survivors this group lists are pinned in `tests/guard_pins.py`, in R11-D3-PINS-sysid's shape. Each has its ledger row and its spec entry under `dev/audit/rounds/round11/D3/pins-recut-sysid/`.

This PR closes no issue: the group's roster `fixes` list is empty. #3921 covers six of these findings and more, and #3767 waits on the owner.

## Head

`401d23b6ddee6cdf4ae0a8e562a29354455e4351` is this PR's head, unchanged. This pass adds no code and measures the `tests / mutation` red at that head, with `origin/main` at 180261f94a (2026-12-03T21:00Z). `git merge-tree --write-tree origin/main HEAD` reports no conflict, so no merge was taken.

bac895f5d15dad0bc92591e0c54f31197afdff78 (merge base 2bccf085c1, `origin/main` at measurement) is where the code figures below were taken.

## Mutation proof

Item (1): hand mutants of the clearing predicate in `_may_start`, each run with `PYTHONPATH=tests/hastub:tests python3 tests/features_actuation.py`:
- `if sweep_gated else None` -> `if sweep_gated else experiment.held` (the stale hold kept): FAIL "an armed sweep's hold is the cycle's own ..." and FAIL "through the coordinator's cycle: an armed sweep on warm water waits ...". 2 of 101 failed.
- `sweep_gated = ok and experiment.kind == KIND_SWEEP` -> `sweep_gated = ok` (the sweep's gate applied to every kind): FAIL "an armed sweep's hold is the cycle's own ...". 1 of 101 failed. The check's 03:00 probe arm kills this mutant.
- `sweep_gated = ok and ...` -> `sweep_gated = experiment.kind == KIND_SWEEP`: the same two FAILs. 2 of 101 failed.
- The diff's one new mutation-table site, `_may_start BOOLOP 42bafd80` (`and` -> `or`), is killed by tests/features_actuation.py (`python3 tests/mutation_table.py --anchor "custom_components/heatpump_optimizer/sysid.py:_may_start BOOLOP 42bafd80" --scripts tests/features_actuation.py`). Its row is `tests/mutation_ledger/killed_by/sysid.py/_may_start.BOOLOP.42bafd80.json`.

Item (3): `bash dev/audit/rounds/round11/D3/pins-recut-sysid/run.sh` runs `mutant_run.py` over the spec with `tests/guard_pins.py`. Output: `SURVIVED NULL`; `KILLED` 6e67f128730b3ecd, 20e001c48fb19330, 0baef4e86433b225, b3c0e51c511b2618, 9dd0547496b091b0 and 8840eb67a646cd97. Each ledger anchor was driven with `python3 tests/mutation_table.py --anchor '<anchor>' --scripts tests/guard_pins.py`, and each printed `killed by tests/guard_pins.py`:
- `SystemIdentification.conditions_met CMP_BOUND 56d3a582`: both bounds. The pin covers the `max_outdoor_temp` edge too, because one anchor holds both comparisons.
- `SystemIdentification.step GUARD_OFF aec1053b`.
- `SystemIdentification.step CLAMP_DROP 07b8a4e6`.
- `SystemIdentification.step CLAMP_DROP 81525776`.
- `SystemIdentification.step RETURN_DEL b2994929#2`: the settle abort's `return None`, the second identical line in `step`. The existing `b2994929` row (#1) is unchanged.

20e001c4's anchor (`_in_night CMP_BOUND 7570054a`) already holds a `killed_by` row naming tests/features.py. The new pin adds a second killer, so no new row was written for it.

## Null control

- Item (1), failing test first: at the merge base, tests/features_actuation.py prints `1 of 101 FEATURE CHECKS (ACTUATION SEAM) FAILED`. That check reports the probe's noon hold as `'an open window'` and the fit's as `'an open window'`. At the head it prints `ALL 101 FEATURE CHECKS (ACTUATION SEAM) PASSED`. The check's null arm is a probe stood down again after the clearing cycle; it holds that cycle's reason, `'a defrost'`.
- Item (3): every pin carries its own control in the same function. They are: 0.1 K past each outdoor bound refused; the hour before the window's end inside the window; COP 3 recording 6.0 kW; a 2.0 kW plan recording 6.0 kW; and a settle cycle inside the excursion beginning the step. mutant_run's `SURVIVED NULL` line is tests/guard_pins.py passing on the unedited tree.

## Figures

- Item (1) at the base and the head: `PYTHONPATH=tests/hastub:tests python3 tests/features_actuation.py`. Base 2bccf085c1: 1 of 101 failed. Head: 0 of 101 failed.
- Item (2), the intercept-width refusal at the merge base, from a `git archive` of 2bccf085c1: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round11/D7/s2/m2_sysid_plant.py` (sha1 f1167d8e55a7b8380cce4959c691dcd70302f0f6) prints `cells=57`, `biased_admitted=3` and `biased_admitted_first_order=0`. The three cells are heavy_old gains+0.8, typical_slab gains+0.5 and typical_slab gains+0.8, all `adopted`. This matches the harness docstring's baseline 92d38ecb64, so the refusal recorded in design/R11-SEAM-learners section 3.3 still describes main. The perturbation `--perturb` widens SLAB_INTERCEPT_PRIOR_SD_KW from 0.1 to 0.3 kW and prints `biased_admitted=0`, so the metric moves under its own perturbation.
- Item (3), relocation: the enumerator is `python3 -I d3_fnstate.py D3-FOLD.json 2bccf085c1 --group R11-D3-PINS-sysid --ids`, with both files taken from e8aefbb452 (sha1 12167cf457102840685558bc28c9c6833e3aae11 and 25231ce450a8ddf169b7b56f7f6f3b05b6944900). It lists all six as `changed`: 6e67f128 and 20e001c4 in `SystemIdentification.conditions_met`, and 0baef4e8, b3c0e51c, 9dd05474 and 8840eb67 in `SystemIdentification.step`. Each was re-located by its patch text. 20e001c4's text, `hour < cfg.end_hour` in the wrapped branch, now lives in `_in_night`, which `conditions_met` reaches through `_hour_price_refusal`.
- Pins: `PYTHONPATH=tests/hastub python3 tests/guard_pins.py` prints `ALL 402 GUARD PIN CHECKS PASSED`. Six of those checks carry the `R11-RECUT-sysid` prefix.
- Ledger: `python3 tests/mutation_table.py --list <KIND>` for CMP_BOUND, GUARD_OFF, CLAMP_DROP and RETURN_DEL reads `pinned` at all six sites (sysid.py lines 1501, 1910, 2098, 2123, 2127 and 2130 at the head). Before this diff, 1910 CMP_BOUND, 2098 GUARD_OFF, 2123 CLAMP_DROP, 2127 CLAMP_DROP and 2130 RETURN_DEL read `UNPINNED`. The `_may_start GUARD_OFF 32f9d0d0` row is deleted because its line (`if experiment.kind != KIND_SWEEP:`) is gone; `mutation_table.py` refused the ledger until it was deleted.
- Structure: `python3 tests/structure.py` showed class_excess_loc 17046 -> 17045 and module_excess_loc 21798 -> 21797. Both were recorded, and the commit names the rows.
- Architecture: `python3 tools/audit/archscore/score.py --diff 2bccf085c1` prints `Architecture score: dS +0.0000 NULL`.
- Gate scope: `python3 tests/closure.py select --diff 2bccf085c1` prints `MODE: SCOPED -- 27 script(s) run, 11 scoped out`. Every script `scope.run` names was run locally with `PYTHONPATH=tests/hastub GOLDEN_MODE=drift` and exited 0.
- `python3 tools/pr/ci_predict.py --apply-inert` prints: no closures, fast, governance or instrument red predicted.

## Red checks

- `tests / closures` (job 144326174892) at a271572f84, the orchestrator's delivery-row commit on this branch: `INERT READS UNDER-APPROXIMATED`, naming `tests/harness_headers.py: dev/audit/rounds/round11/D3/pins-recut-sysid/run.sh`. The file is this diff's own: the new pin harness, which tests/harness_headers.py's recording opened while the committed `inert_reads` did not list it. closures-autofix re-recorded `tests/closures.json` at 401d23b6dd, and `tests / closures` is green there (job 144357947873). The cheaper detector is prepr.sh's closures step, which this seat skips under the scoped-prepr ruling (`PREPR_SKIP_CLOSURES=1`, tvofi 2026-11-15); its standing cost is a closure re-derivation per run. The repair belongs to closures-autofix by design (`ci-autofix.md`), so nothing is built.
- `tests / mutation`, jobs 144357183166 and 144519690123 at 401d23b6dd (the second is a rerun) and job 144325282384 at a271572f84, all print `MUTATION TABLE REFUSED -- nothing was measured: 0 mutant(s) timed out, 1 not started for --budget-minutes`. The one site is `NOT RUN custom_components/heatpump_optimizer/sysid.py:1598 BOOLOP`. No mutant ran. Job 144519690123 finished its table step in about 5.5 minutes of a 120-minute `--budget-minutes`.
  - Cause. This is the admission rule in `drive_pool` (`tests/mutation_table.py`). A mutant starts only if its whole survivor sweep fits before the deadline. The sweep is every shared driver at its cost, plus each EXCLUSIVE driver at 3 x its seconds. The cost is the larger of the `tests/closures.json` recording and the nightly's pool seconds, overwritten by a measured baseline. This site reaches 24 drivers. From the `recorded` table at the head, the 22 shared drivers recorded there sum to 5814.2 s: `tests/entities.py` 2481.5 and `tests/features.py` 2235.0 are most of it. `env_drift.py` is charged its measured 304 s baseline, which brings the shared sweep to 6118 s. `tests/harness_headers.py` is charged 3 x 443.6 = 1330.8 s. Together that is about 7449 s, more than the roughly 6870 s left after the baseline, so the cut is decided before any run. Without this branch's closure re-record (`block_duty`, `finite_boundary` and `manual_plan` at their base seconds) the estimate is 7299 s and is still cut. So the re-record did not cause the red, and a rerun gives the same red. Other pull requests' mutation lanes are green because their sites reach fewer drivers. The cut charges a survivor's full sweep even though this site's first driver kills it in 2 s.
  - Measured, by a manual lane run. At 401d23b6dd, with origin/main at 180261f94a, the lane's own command was run with only the budget raised: `python3 tests/mutation_table.py --scope changed --base origin/main --max 10 --jobs 3 --budget-minutes 600`. It printed `ok    custom_components/heatpump_optimizer/sysid.py:1598 BOOLOP  -- killed by tests/features_actuation.py`, `0 survivor(s) of 1 evaluated = 0.0%, cap 20.0%`, `PIN RE-VERIFICATION: 1 reproduced, 0 not reproduced, 0 not re-verified` and `MUTATION TABLE PASSED`, exit 0.
  - Controls in that run. The null control `sysid.py:68 NULL_COMMENT` survived every driver, and survived `tests/features_actuation.py` after its 2 s baseline (`rc=0 failed=0`). The `env_drift.py` baseline was `rc=0 failed=0 273s`. The ratchet line reads `1066 unpinned site(s) of 8742 candidate sites, 1072 at the ratchet base`, so the diff adds no unpinned site. The site's `killed_by` row is on this branch (`tests/mutation_ledger/killed_by/sysid.py/_may_start.BOOLOP.42bafd80.json`).
  - Root cause, state (c). The lane ran as designed, and its worst-case admission estimate refused a mutant whose first driver kills it in 2 s. The cheaper detector would be a pre-run admission estimate in `prepr.sh`. This seat does not build it: it is the mutation lane instrument's seam, not this group's. The red is answered by the manual run above.

- `gate` (jobs 144357909265 and 144326396684 at a271572f84; 144400225617 at 401d23b6dd): `FAIL tests / mutation` and `FAIL pr-contract / pr-contract`. These are the reds above and below, and it has no failing input of its own.
- `pr-contract / pr-contract` (job 144399122111) at 401d23b6dd, and job 144356467711 at a271572f84: the body names neither `tests / mutation` nor `tests / closures` under its Red checks heading, each red at the time. This body is the repair. The cheaper detector is `prepr.sh --body-check`, run at the handoff before either red existed. A red that appears after the handoff can only be answered after it, so nothing is built.
- `tests / nightly-status` (job 144357183185) reports main's scheduled run, which this diff does not touch. It is outside the set `python3 tools/audit/seat/merge_train.py owed-reds` prints, so it is not owed an answer.

## Forward-carry

- #3767, to the owner: the regressor-noise term was built by R11-SEAM-learners part 1 (#4009, 95e30c6d40). The told COP and outdoor widths are 0 and 0 under the orchestrator's ruling, which design revision 3 records and which is pending in dev/programme/RULINGS.md. The unlearned intercept width is refused, by the table in design/R11-SEAM-learners section 3.3. At the merge base that refusal leaves `biased_admitted=3` of 57 cells: two-state fits the adoption gate admits with |UA bias| over 10 %. A 0.3 kW width (`--perturb`) takes the count to 0. The issue closes on the owner's confirmation of the ruling and the refusal. A ruling that asks for a width is a design stop, not a build. Carry: #3767
- Carry 1 of this group's brief (the house learner's 03:00 swing) binds no part of this diff. The diff neither touches the learner nor judges a freeze or tail against a daily row. Carry: dismissed: no learner or daily-row bound in this diff

## Friction

brief-citations: stale: this group's brief and roster `files` place the check "an armed sweep's hold is the cycle's own" in tests/features_surface.py, but at 2bccf085c1 it is in tests/features_actuation.py, where this diff changes it. Carry: dismissed: the check is changed where it lives, and the body names its file

