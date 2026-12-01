Fix review: blocked d83fb66a5c6ad4029aec7658b5374fbe5267f4af carry-missing: own-group

bus-nonce: 435e6fd7eb1c2f935f8585cf19b9dac8
pending-ci: gate

Round 1 of this PR's review. Measured at head d83fb66a5c6ad4029aec7658b5374fbe5267f4af (the body's head), merge base 39c91a61a1, from a detached worktree.

## Block

Two `## Forward-carry` lines route findings to the PR's own group under a split part that does not exist: `Carry: #3916 (R11-D3-PINS-fabric part 2)` on (a) the four `coordinator.py` anchors left without a `killed_by` row because a sibling CMP_BOUND site survives (8a040c32, 13bad77a, ff55e496, e00915fb), and (b) the held `fabric_learning.py:learned_zone_temperature GUARD_OFF 3e72e988` row that still names `tests/features.py`. `fixer.md` (section "carry what you found forward") allows `Carry: <own group>` only for a pending owner or orchestrator ruling, or a split part the approved plan names. The architect note (fabdb28000 §7, "Split") names Part 2 as "the low part-C pins, cut as `R11-D3-PINS-fabric-p2`", and only if the window runs out. This PR builds all 34 part-C pins, so that split was not taken. No `R11-D3-PINS-fabric-p2` group exists on origin/main, on `handoff/audit-r11-roster`, or as a ref, and the fixer's dispatch payload names no such split. The two items are not part-2 content either. So these carries name neither exception (fix-review.md step 10).
Remedy, a body-only change at this head: route (a) as sibling seams under `finding-propagation.md` ("A sibling seam in the same stage", meaning a new issue filed by this PR or a carry file), or to the I1 survivor register #3755. Route (b) to #3755 beside the `features-null-red` friction it depends on. Code, tests and harness need no change. Every measurement below holds at this head.

## Findings

- Four sibling CMP_BOUND sites survive `tests/guard_pins.py` at this head under anchors whose judged site the pins kill: `8a040c32.CMP_BOUND.1` (`_file_lead_predictions`), `13bad77a.CMP_BOUND.2` (`_fold_solar_aperture`), `ff55e496.CMP_BOUND.1` (`_on_power_event`), `e00915fb.CMP_BOUND.2` (`_track_curve_comfort`). Re-measured with `bash dev/audit/rounds/round11/D3/pins-fabric/run.sh ledger_guard_pins` (ev/runsh_all.log). They are outside the 47 judged findings, and no carry in the tree yet receives them (see Block). Carry: #3755
- The `fabric_learning.py:learned_zone_temperature GUARD_OFF 3e72e988` row still names `tests/features.py`. Its site SURVIVES `tests/features_surface.py` at this head (`run.sh ledger_features_surface`: `SURVIVED learned_zone_temperature.3e72e988.GUARD_OFF`), and the body reports that `tests/features.py` fails on an unedited copy-tree. So the row's kill is unmeasurable either way. Carry: #3755

## Evidence

- RESULT mutation proof (step 1), at this head: `run.sh guard_pins` reads SURVIVED NULL and 34 of 34 KILLED, rc=0 (ev/runsh_all.log).
- RESULT before arm, at this head with only `tests/guard_pins.py` reverted to the merge base (a local unpushed commit eb3d2b27cc, because `mutant_run.py` archives HEAD, not the working tree): SURVIVED NULL and 34 of 34 SURVIVED, rc=0 (ev/before_arm_guard_pins.log). The added block is what kills each site.
- RESULT finder's patches (step 2): every one of the 34 `guard_pins.json` entries is a one-line edit equal to its finding's `patch` in `D3-FOLD.json` at e8aefbb452, and occurs once in `coordinator.py` at this head. Every part-F entry of `features_surface.json` is the finding's patch re-located into `fabric_learning.py`. 74dbcc2e and 72fbe692 are textual re-locations after the move (`self._buffer_cooling_rate` becomes `rate`; the clamp expression is split across lines). ev/spec_vs_finder.txt has the check.
- RESULT part F and controls: `run.sh features_surface` reads 12 of 13 KILLED, SURVIVED 74dbcc2e, SURVIVED CTRL_eqconst and CTRL_comment, SURVIVED NULL. This matches the body.
- RESULT ledger: `ledger_guard_pins` reads 38 sites, 34 KILLED, 4 SURVIVED (the four siblings above). `ledger_features_surface` reads 41 sites, 40 KILLED, 1 SURVIVED (3e72e988). `ledger_features_plan` reads 2 of 2 KILLED. NULL SURVIVED in each. An independent enumeration through `mutation_table.inventory()` of every anchor the 68 changed `killed_by` rows (28 added, 40 modified) name gives 72 inventory sites, 0 not covered by a spec entry (ev/ledger_site_coverage.txt). No row sits on a surviving anchor. The 13bad77a and e00915fb rows are the BOOLOP anchors, KILLED. The re-pointed rows change only `killed_by` and `reason`.
- RESULT figures (step 8): `env PYTHONPATH=tests/hastub python3 tests/guard_pins.py` gives rc=0 and 285 `ok` lines, 34 of them `R11-D3-PINS-fabric` (ev/guard_pins_head.log). `python3 tests/closure.py select --diff origin/main` gives `MODE: SCOPED -- 3 script(s) run` (doc_claims, entities, guard_pins). All six body figures were re-derived under their own commands.
- Null control (step 3): each pin asserts its probe's null input in the same function (read in the diff). NULL SURVIVED in every driver run above. CTRL_eqconst and CTRL_comment SURVIVED.
- Claims (step 4): `python3 tests/env_drift.py --all` reads `NO UNCLAIMED DRIFT: 56 scenario(s)` and `NO STALE FIXTURE`. The diff touches no claim file and no golden fixture.
- Step 5: the three-dot diff touches no `VERSION`, `custom_components/` (manifest included), `RELEASE_NOTES.md` or `*budgets.json`.
- Step 6 class: the class is the group's 47 judged findings. 34 are pinned, 12 are returned as non-findings killed at this base (re-measured), and 74dbcc2e is returned as equivalent at the tie. The sibling sites are dispositioned in the body, but to an invalid destination (Block).
- Step 14: the only moved instrument is the mutation ledger. The before arm shows each new row is earned by the added pins, and each re-point by a measured kill.
- Step 15/16: the diff only adds tests. The pins drive live coordinator entry points, recompile no production method, and add no actuator refusal.
- Merge (step 13): `git merge-tree --write-tree origin/main d83fb66a5c` exits 0 with tree 57cd679474. There is no conflict.
- Role currency: `git diff $(merge-base)...origin/main -- dev/governance/roles/` is empty.
- Red checks (step 11): the branch range's reds, at 0ca71954a8, are `gate`, `pr-contract / pr-contract`, `tests / closures`, `tests / closures-autofix` and `tests / fast (3.14, 3/3)`. Each is named and answered under the body's `## Red checks` (ev/branch_reds.txt, ev/owed_reds.txt). No other branch commit has a red.
- CI at this head: `merge_train.py classify` still read `WAIT d83fb66a5c6ad4029aec7658b5374fbe5267f4af pending: gate red: none` after 31 min of polling (ev/classify.log). `tests / closures` and `tests / coverage` were still in progress (ev/head_checks_open.txt). The block does not depend on CI. review_packet refused `introduced-red: unreadable` at render because `instrument-self-tests` was in progress.
