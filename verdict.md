Fix review: blocked f0b3699d7d5de7e45ec8020c63ea4b08ed47d008 prior-finding-open: entry_reader's one-place docstring is false beside pump_arbiter._reader, and the two out-of-tree harness ports are still unlanded

bus-nonce: 07ed3a37474b352f62661aa9f4275488

## Block

Round 2. The previous verdict was `blocked bc071aa672` `mutation-vacuous`. That block is resolved: Evidence has the details. Step 12 requires each prior finding to be resolved, and the previous verdict routed two findings to this PR's next round. The only authored commit since then, `3e97067239`, changes `tests/features.py` alone and settles neither finding.

- **Code (C5: paperwork on `custom_components/` blocks).** The docstring of `custom_components/heatpump_optimizer/inputs.py:1015-1018` says `entry_reader` is "The one place those two options reach a reader". That is false at this head. `pump_arbiter._reader` (`custom_components/heatpump_optimizer/pump_arbiter.py:741-748`) also builds an `InputReader` with `enabled=cfg.staleness_watchdog_enabled` and `scale=cfg.staleness_max_age_scale`, and it passes no `now=`. `grep -rn 'InputReader(' custom_components/` returns exactly those two constructors (`ev/reader_constructions.txt`). The PR body repeats the same claim. Owed: either move the arbiter onto `entry_reader`, adapting its `Mapping` config to an `EntryConfig` where needed, or correct the docstring and the body to name both constructors. Moving the arbiter also hands it the caller's clock that ADR-002 part 2 gives the other readers.
- **Harness (fix-review step 9, fixer.md step 18).** Two body figures still come from out-of-tree probes. `$SCRATCH/probes/current_weather_port.py` (sha1 52feb315) gives `wind_mismatch_hours` 72 -> 0 and `booked_planned_wind_h30` 10.0 -> 40.0. `$SCRATCH/probes/outdoor_companion.py` (sha1 594947b9) gives `step0_outdoor_spread_K` 0.000 -> 35.000. Both rebuild a round harness for a rerun that a later round or seat must repeat, so each lands in this PR, classified. Neither is in the tree: the three-dot diff touches nothing under `dev/audit/` or `tools/audit/` (`ev/ports_landed.txt`). The body's `## Forward-carry` dismissal ("the ports are cited by sha1") does not land them: a sha1 of a file outside the tree cannot be rerun.

## Findings

none beyond the block above

## Evidence

- Round: 2 (delta review, step 12). Reviewed head: `bc071aa672`. `review_carry.py bc071aa672 f0b3699d7d` prints `FRESH-REVIEW`; the branch's own commit `3e97067239` changed the content (`ev/review_carry.txt`). The production own-diff is byte-identical between the reviewed head and this head (`git diff <base>...<head> -- custom_components`, index lines excepted). The non-test delta is the main merge's re-record of `tests/structure_budgets.json`: `module_excess_loc` 21598 -> 21618, the same +20 as before, and `class_excess_loc` 17187 -> 17177.
- Authored delta `git diff ef8b6ad0db 3e97067239`: `tests/features.py` +7/-7. The watchdog-switch and age-scale checks now build their reader through `inputs_mod.entry_reader(..., EntryConfig.from_mapping({**CONFIG, <option>: <value>}))`, at age 600 min (`ev/authored_delta.diff`).
- Mutation proof, re-run with full `tests/features.py` (`PYTHONPATH=tests/hastub`) in a detached worktree at the head and in two tree copies:
  - Unmutated: `ALL 6415 FEATURE CHECKS PASSED`, rc 0, 881 s.
  - R1, `scale=config.staleness_max_age_scale,` deleted: `FAIL the age limit can be relaxed`, rc 1.
  - R2, `enabled=config.staleness_watchdog_enabled,` deleted: `FAIL the watchdog can be switched off entirely` and `FAIL the humidity read obeys the entry's watchdog switch (D1-s2-52)`, rc 1.
  - Both mutant runs also fail `the path that proceeds still stamps a resolvable recorded_at (#363)`. That failure comes from the copies having no `.git`, not from the mutant. The head worktree passes it.
  - The previous block's survivor is killed. Logs and diffs: `ev/features_full_{wt,R1,R2}.txt`, `ev/R1.diff`, `ev/R2.diff`.
- Finder's harness `dev/audit/rounds/round11/D1/leads/humidity_reader_settings.py`: `config_arms_disagree=0` at the head and `config_arms_disagree=1` under R1, through `arm scale_3: age 540 min production=None`. `null_disagree=0` and `fresh_disagree=0` in both trees (`ev/humidity_harness_head_R1.txt`).
- Metrics at the head: `STRUCTURE RATCHET PASSED`; `FEATURES FREEZE: HOLDS (0 refusal(s))` (`ev/metrics_head.txt`).
- Merge with main: `git merge-tree --write-tree origin/main f0b3699d7d` exits 0 at origin/main `456613c0cf` (`ev/merge_tree.out`).
- Role contracts: `git diff $(git merge-base origin/main HEAD)...origin/main -- dev/governance/roles/` is empty.
- Version and claims: the three-dot diff contains no `VERSION`, `manifest.json`, `RELEASE_NOTES.md` or claim file.
- CI: `merge_train.py classify f0b3699d7d --pr 3930` printed `WAIT f0b3699d7d5de7e45ec8020c63ea4b08ed47d008 pending: gate red: none` (rc 3) on every poll from about 15:30 to 15:45 UTC. The verdict is blocked, so I stopped waiting. The owed-reds set is in `ev/owed_reds.txt`.
- review_packet refused `introduced-red: unreadable` because `governance / instrument-self-tests` was still queued at render time. It was unconcluded when I stopped polling.
