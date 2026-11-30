Fix review: merge b1e9a7bffbb566b30a82092b09eb43549a9f1138

bus-nonce: 24a385a9e45589ee8e950e7b0e30e06b
pending-ci: gate

## Scope

This round reviews the delta from `0449bbad15be1b3d2daee59ddd3975cd4bd1404e`, which `probe/rev-3805-a52c2d04` verdicted `merge`, to `b1e9a7bffbb566b30a82092b09eb43549a9f1138` (`fix-review.md` step 12). `review_carry.py 0449bbad15 b1e9a7bffb` printed `FRESH-REVIEW` (`ev/review_carry.txt`). At least the twelfth dispatch on this PR: eleven earlier verdict refs (`verdict/3805`, ten `probe/rev-3805-*`), three of them `blocked`.

The delta, three-dot against each head's own merge base:
- `custom_components/`: the PR's production diff at this head equals the one at `0449bbad15` line for line. The only differences are three hunk-header offsets that main's moves caused (`ev/production_delta_vs_0449bbad15.diff`). So the production review does not widen (step 12).
- `tests/golden/claimed_drift.txt`: differs only in main's own context lines.
- The test-side delta: `94c8bfecb9` moves the span to `tests/features_plan.py`, `d65faa1998` re-cuts the D5 scope, `ede587f669` splits two sentences, `2130f506a5` restores the `_CT_PRICES` copy, and two merges of main.

## Evidence

- RESULT merge-tree: `git merge-tree --write-tree origin/main b1e9a7bffb` exits 0, tree `343b0b0619` (`ev/merge_tree.txt`). No conflict.
- RESULT roles: `git diff $(git merge-base origin/main HEAD)...origin/main -- dev/governance/roles/` is empty, so the contract is current.
- RESULT version: `VERSION`, the manifest and `RELEASE_NOTES.md` are not in the three-dot diff.
- RESULT the seam script at the head: `PYTHONPATH=tests/hastub python3 tests/features_plan.py` printed `ALL 76 FEATURE CHECKS (PLAN SEAM) PASSED`, rc 0, in 67 s on Linux x86_64 with `OPENBLAS_CORETYPE=Haswell` (`ev/features_plan_head.log`). That is the body's count.
- RESULT targeted mutants: the reviewer built the driver, `ev/mutants_driver.py`. It applies each edit to a detached worktree at this head, runs `tests/features_plan.py` alone, then restores the tree (`git status` clean afterwards). Output is in `ev/mutants.json`.
  - `NULL`: rc 0, `ALL 76 ... PASSED`.
  - `M1` `_combi_flux_exchange` `kept ... <=` -> `<`: KILLED, 1 of 76. At `0449bbad15` only the full `tests/features.py` killed this mutant, so the move gives the exact-slack check a cheaper killer.
  - `M2` `_charge_runs` returns `None` always: KILLED, by an `IndexError` in the check's spy (`_hdr_x.commits[0]`), a kill by exception.
  - `M3` `whole_charges` returns `mask`: KILLED, 1 of 76.
  - `M4` `dhw_planner.py` drops the `running` argument to `commit_charges`: KILLED, 1 of 76. This is the hand-off whose gap `probe/rev-3805-0bf2753a` blocked on.
  - `M5` `commit_charges` returns `plan` first: KILLED, by an `IndexError` (`_hdr_h_seen[0]`), a kill by exception.
  - `M6` `runs.state_moves` ignores `may_start`: KILLED, 3 of 76.
  - `M7` the exchange's rounds built with the committing planner: KILLED, 2 of 76.
  - `M8` the exchange's acceptance removed (`return committed`): KILLED, 2 of 76.
- RESULT the move is faithful where it matters: the seam's `_CT_PRICES` (`tests/features_plan.py:733-735`) is `tests/features.py:12406-12408` line for line (`2130f506a5`).
  - The move commit `94c8bfecb9` is not a pure move. It also changes the combi slack check's float-short stepping, from stepping the sum to stepping the slack when the sum's step does not move it. Its commit message discloses this, and M1 above shows the check still separates `<=` from `<`.
- RESULT cheap checks at the head (`ev/cheap_checks.log`):
  - `check_scopes.py --repo .`: `ok D5 ... s7:1f/0loc/4404u, s8:51f/0loc/4239u`, rc 0.
  - `tests/structure.py`: `STRUCTURE RATCHET PASSED`.
  - `features_freeze.py --check`: `FEATURES FREEZE: HOLDS (0 refusal(s))`.
  - `comment_ratchet.py`: `comment_ratchet: OK`.
  - These are the body's figures.
- RESULT raises: the three-dot diff moves `tests/features_frozen_budgets.json` `lines` 105813 -> 105871 and `tests/structure_budgets.json` `module_excess_loc` 21419 -> 21468, the body's +58 and +49. `methods_over_200` falls from 7 to 6. The body files both raises under mandate 6893738184 with its payments, and neither raise is new to this round's delta. The `+58` was 105814 -> 105872 against the earlier base. The move's payment (106928 -> 105872) is the change that earns it, and it is real: the span is out of `tests/features.py`.
- RESULT carries: the `## Forward-carry` items `b2ce461c` and `d364f59d`, and `r11-repair-3805`'s item `1ecbd3b9`, are carries 3, 4 and 11 of group `R11-OUTSIDE-HONEST-DHW-RUNS` on `origin/handoff/audit-r11-roster` at `576124696c`. Each own-group carry names an orchestrator or owner decision, the `fixer.md` exception.
- RESULT review packet: `review_packet.py render --pr 3805 --head b1e9a7bffb` exits 3 with `UNAVAILABLE: git merge-base --is-ancestor b2ce461c origin/handoff/audit-r11-roster: fatal: Not a valid object name b2ce461c`, and writes no packet (`ev/review_packet_refusal.txt`). The live checks were read directly instead (below). Cause: under `## Findings`.
- RESULT CI: the head's runs (46371409712, 46371368695) were queued at 07:08 UTC. `merge_train.py classify b1e9a7bffbb566b30a82092b09eb43549a9f1138 --pr 3805` printed `WAIT b1e9a7bffbb566b30a82092b09eb43549a9f1138 pending: gate red: none` on every poll from 07:13:44 to 07:44:23 UTC, at least 60 s apart (`ev/classify.log`). No red was read at this head, so no `## Red checks` answer is owed by this review. `merge_train.py owed-reds` printed `tests / mutation`, `tests / typing`, `validate / validate-hacs` among its set. The verdict is returned `pending-ci: gate`. The figures this verdict did not re-derive (the body's `kernel`, `stores`, `tail` and `combi` harness arms, and the mutation-ledger rows) carry unchanged from `0449bbad15`'s review, since the production diff and the harness are unchanged.

## Findings

- Instrument: `tools/audit/seat/review_packet.py` refuses the whole packet when a body names a carry's item id after the word "landed". `LANDED` (line 353) reads `Carry 3 (... item b2ce461c, landed on this group's row): ... item b2ce461c` as a carry landed at commit `b2ce461c`. `is_ancestor` (line 439) then raises `Unavailable` on an object that does not exist, where it should return false, so the render exits 3 and writes nothing. Null control: the carry is on the roster as group carry 3. The packet's intended answer, had `is_ancestor` returned false, would have been a false `carry-landed` refusal, so the defect is the regex reading an item id as a sha, not only the raise. Carry: dismissed: an instrument defect off this PR's seam and blocking nothing; named here for the orchestrator, who owns the review instruments
- Note: kill-by-exception: M2 and M5 are killed by an `IndexError` inside the check's own spy, not by the check's verdict. That holds for those two edits; a subtler mutant on the same lines could leave the spy populated. The body's own drive pins them, so this is a note, not a gap. Carry: dismissed: both mutants are killed at this head; no surviving mutant to hand on

## Friction

- `review_packet.py` failing UNAVAILABLE left this seat with no packet. The checks were read live (`get_check_runs`) and classify by hand. Carry: dismissed: the same defect as the first finding
