Fix review: merge e701b6899d0baf41085b267484109ee4c5381ff5

bus-nonce: 1dbf4c8ed2b0f9161ec712abb31eb915

Round: 4 (delta review over a1d773fa36ec4a8a53c2fc2276dc61d6dc71d52e).

## Findings

- None owed by this delta. The previous verdict's one block (unpinned mutation sites) is closed by e701b689. Its one note (the 0.125 kW guard-pin fixture) was dismissed there. The delta touches neither, so neither reopens.

## Evidence

- Head: REST `pulls/4276` reads head e701b6899d0baf41085b267484109ee4c5381ff5, state open (ev/HEAD.txt). Scope: delta, per the packet's `## Review scope` line. `git log a1d773fa..e701b689` is one commit, the github-actions bot's `ci: pin killed mutants`. `git diff --name-only a1d773fa e701b689` shows 12 new files, all under `tests/mutation_ledger/killed_by/`, and 0 files outside it. The delta has no production change, so nothing widens the review (fix-review.md step 12).
- Prior block (tests / mutation red, 12 sites added unpinned): resolved. At this head `tests / mutation` (job 151215170764) concluded success: `481 unpinned site(s) of 9447 candidate sites, 483 at the ratchet base 448d4ad1...; the ledger agrees with the deterministic inventory` and `MUTATION TABLE PASSED` (ev/mutation_head.txt). The count is below the base, with no ADDED UNPINNED line.
- Each pinned site is killed by the check it names. I re-ran every mutant by hand, each in its own detached worktree at the head. The ledger's `old` line occurs exactly once in its file and was replaced by the mutant text from the pin's `reason` (ev/mut_<n>.diff). The named script ran with `PYTHONPATH=tests/hastub` (ev/results_snapshot.txt, ev/mut_<n>.log):
  - 0 config_flow `_silent_window_errors` RETURN_DEL: tests/config_flow_steps.py rc=1, `5 of 889 checks FAILED` (the silent-window refusals now return None).
  - 1 config_flow `_silent_schedule_errors` BOOLOP: tests/config_flow_steps.py rc=1, `23 of 891 checks FAILED`.
  - 2 config_flow `_silent_schedule_errors` CMP_BOUND: tests/config_flow_steps.py rc=1, `4 of 891`, including `a kept schedule at fraction 1.0 is refused on the fraction`.
  - 3 coordinator `_capacity_caps` CLAMP_DROP: tests/features_plan.py rc=1, `3 of 326`, including `clamped floor: the envelope cap is floored at a clamped pump's p_min`.
  - 4 coordinator `_capacity_caps` CMP_BOUND: tests/guard_pins.py rc=1, `FAIL R11-SEAM-cycle-reporting-p2 9c82d861 capacity 1e-9 kW under nameplate caps nothing`, `1 of 602`.
  - 5 coordinator `_capacity_caps` RETURN_DEL: tests/guard_pins.py rc=1, `2 of 602`.
  - 6 dhw_charges `run_levels` CLAMP_DROP: tests/manual_plan.py rc=1, `10 of 144`, including `forcing hot water on adds a DHW run [step 88: 0.000 -> 0.100]`.
  - 7 dhw_charges `run_levels` GUARD_OFF: tests/features_plan.py rc=1, `3 of 326`, including `clamped caps: a clamped pump whose floor is under the cap keeps running at it`.
  - 8 silent_mode `ceiling_kw` CLAMP_DROP: tests/features.py rc=1, including `FAIL a derate below the floor caps at CAPACITY_FLOOR_FRACTION of nameplate [1.5]`.
  - 9 silent_mode `ceiling_kw` RETURN_DEL: tests/features.py rc=1, 13 FAIL lines, including `inside the window the cap is the fraction of nameplate, outside it nameplate [None]`.
  - 10 and 11 silent_mode `no_level_left` CMP_BOUND (5b08361d, f2c06d84): tests/config_flow_steps.py rc=1, `FAIL the silent-floor rule reads its whole domain right (9 rows ...)`, `1 of 891`.
  - Each failure is an assertion on the mutated behaviour, not a crash on import.
- Null controls at the unmutated head: tests/config_flow_steps.py `ALL 891 checks PASSED`; tests/features_plan.py `ALL 326 FEATURE CHECKS (PLAN SEAM) PASSED`; tests/guard_pins.py `ALL 602 GUARD PIN CHECKS PASSED`; tests/manual_plan.py `ALL 144 manual plan checks PASSED`. Each rc=0 (ev/base_*.log). tests/features.py run alone: rc=0, 0 `FAIL` lines, last line `ALL 6489 FEATURE CHECKS PASSED` (ev/base_features_solo.log). Its first run, in parallel with the others, hit my 900 s timeout (ev/base_features.log, rc=124); that was the time limit, not a failure.
- Body at this head: `## Unpinned sites` says each site is "pinned by `mutation-autofix`", and `## Red checks` answers the ec0ef573 mutation red the same way. At e701b689 both now hold, which they did not at a1d773fa: the bot's pin commit landed and `tests / mutation` is green. `pr-contract / pr-contract` passed at this head (job 151236871540).
  - The body's per-site "killed by" names come from the fixer's hand proof. For sites 4 and 5 (guard_pins.py vs features_plan.py), 6 (manual_plan.py vs features_plan.py) and 8 and 9 (features.py vs config_flow_steps.py), the ledger names a different killing script than the body does. A ledger records one killer per site, and the check it names is the one re-proved above, so this is not a defect.
- CI: `merge_train.py classify e701b689 --pr 4276` reads `GREEN e701b6899d0baf41085b267484109ee4c5381ff5 pending: none red: none`, rc=0 (ev/classify.log). Every completed check run at the head is success or skipped (ev/checks_at_verdict.txt).
- Round-note probe: `vacuous_probe.py --repo . --head HEAD --base <merge-base> --body <PR body>` gives `VACUOUS-PROBE: PASS -- 6 changed production file(s); rule A 0, B 0, C 0 (7 line revert(s), 0 hand-owed)` (ev/vacuous_probe.log).
- D12: the delta is ledger-only and reaches no D12 axis. The round-2 matrix review stands.
- Step 5: the delta touches no VERSION, manifest, RELEASE_NOTES.md or claim file.
- Head re-read before the push (step 12): the PR head moved from e701b689 to 8e679af4e46d38dfd0f0f4bb1a84358f62de09f5. That commit is the github-actions bot's `ci: merge main` of 4ab505525293485e2ab0d97ff3fe009e02d25bfd into e701b689. Its tree, 733b2dec116c04bfda90e6f64bf2bfefddd3763e, is byte-identical to the tree my `git merge-tree --write-tree origin/main e701b689` produced. `tools/audit/seat/review_carry.py e701b689 8e679af4` prints `review_carry: CARRY` (0 non-merge branch-only commits; ev/review_carry.txt). So this verdict attaches to e701b689 and carries to 8e679af4, where the PR's own diff is unchanged. Every figure above was taken at e701b689. I did not re-take CI at 8e679af4: a red there never carries, and the relay re-proves the head.
- Step 13: `git merge-tree --write-tree origin/main e701b689` returns rc=0 with no conflict (`LEDGER-MERGE: resolved tests/structure_budgets.json` from the merge driver). origin/main was 4ab505525293485e2ab0d97ff3fe009e02d25bfd (ev/merge_tree.txt).

## Friction

- `review_packet.py render` again created an untracked `.git\n/hpo-unread.json` at the checkout root. That is the same issue the round-3 verdict recorded. I deleted it and did not commit it. Its classify subcall again reached GraphQL first (`REFUSE head-ready ... HTTP 403`), and the standalone `merge_train.py classify` read the head through REST.
- My first mutant runner recorded `$?` after a command substitution. I stopped it by PID before reading any result and re-ran all 12 with the exit code captured directly.
