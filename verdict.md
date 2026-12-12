Fix review: merge 00ee011b5b4fd8215da293cdc90757f51bdfd879

bus-nonce: 7ec08ed1a3ffa5a62be97a037dcf0ec6
pending-ci: gate

## Scope

Round 5 of this PR's review: a later round over the reviewed head cf54d96f0b464049305c8be6a9a2b13a5ddd4bad, scope `delta` (packet `## Review scope`, fix-review.md step 12). `review_carry.py cf54d96f0b 00ee011b5b` prints `FRESH-REVIEW` because 255dfee77d is not the automatic merge of its parents (ev/review_carry.txt), so the delta is reviewed here: four merges of main (8a2ab9ebfe, c7f42a690d, d9bc1600f9 automatic; 255dfee77d hand-resolved on `docs/setup.md` and `tests/golden/claimed_drift.txt`) and the orchestrator's merge 00ee011b5b.

The PR's own `custom_components/` lines are identical at both heads, each against its own merge base (dc0facbae7 and cd983524fb): 0 differing lines (ev/prod_own_lines_compare.txt). Main's production changes brought in by the delta touch no peak-guard, `power_guard` or `has_lever` line, so nothing widens the scope.

## Notes

- Note: claim-conflict: at origin/main 13150561e3 (the v10.4.3 stamp, which empties the claim list) `git merge-tree --write-tree origin/main 00ee011b5b` exits 1 on `tests/golden/claimed_drift.txt` only, with `MERGE-CLAIM: refused tests/golden/claimed_drift.txt` (`CONFLICTING CLAIMS: both sides rewrote the same scenario's claims`, scenario `config_flow`). The driver refuses because the stamp deleted both `config_flow` lines while this branch carries them. This is the orchestrator's to hand-resolve, not the author's (step 13): keep this branch's R11-D12-peak-guard-lever `config_flow` line under `claims-for: 10.4.3` and drop #4159's line, which main has already released. `tests/structure_budgets.json` and `tests/closures.json` resolve by their drivers. No other path conflicts. The PR reads `mergeable_state: dirty`, so no CI run exists at this head (check-runs total 0). Carry: dismissed: orchestrator's hand-resolution per fix-review.md step 13, routed by this verdict

## Findings

- Friction: `review_packet.py` refuses `head-ready ... classify unreadable` because GraphQL is unavailable in cloud sessions. `merge_train.py classify` reads the head over REST and was used instead. Carry: dismissed: known cloud-session instrument noise, recorded in earlier rounds; no change owed by this PR

- Friction: a seat instrument run at 23:13 UTC (during `review_packet.py render`) wrote `hpo-unread.json` (`{}`) into an untracked directory named `.git` plus a trailing newline at the repository root. The path looks like it was built from unstripped `git rev-parse` output. I removed it and did not commit it. Carry: dismissed: one-off instrument artifact, not reproduced; no change owed by this PR

## Evidence

- RESULT previous verdict at cf54d96f0b: `merge`. Its one finding (Friction) was dismissed and owes nothing.
- RESULT hand-resolved hunks of 255dfee77d (ev/remerge_255dfee77d.diff):
  - `docs/setup.md`: main's footnotes [1]-[7] are kept, and this branch's `Live peak guard` row and footnote are renumbered [7] -> [8] with the text unchanged. At the head, the supported-installs block is byte-identical to `tools/audit/enumerate.py d12-installs --markdown` output (38 lines, ev/setup_table_vs_enumerate.diff: IDENTICAL).
  - `tests/golden/claimed_drift.txt`: the three-dot diff over the merge base cd983524fb adds exactly this branch's `config_flow` line under `claims-for: 10.4.2`, and head `VERSION` is 10.4.2. `card_claimed_drift.txt` is untouched by the three-dot diff.
- RESULT the delta's other differences in the PR's own lines, compared against each head's merge base: `tests/closures.json` re-timings; `tests/structure_budgets.json` re-based onto main's values with the same -7 movement (`class_excess_loc` 16845 -> 16838, `max_class_loc` 7558 -> 7551); `docs/setup.md` footnote [7] -> [8]. `dev/` and `tools/` have 0 differing lines.
- RESULT golden: `golden.py --only config_flow` prints `ALL 1 GOLDEN SCENARIOS UNCHANGED` (ev/golden_config_flow.txt). `env_drift.py` prints `NO UNCLAIMED DRIFT: 5 scenario(s)` and `NO STALE FIXTURE: 5` (ev/env_drift.txt). I did not run `--all`; that check is CI's.
- RESULT mutation, re-taken at the merged head in a worktree, with `tests/features_actuation.py` (`ALL 134 FEATURE CHECKS (ACTUATION SEAM) PASSED` unmutated, ev/features_actuation_head.txt):
  - `has_lever` -> `return True`: 6 of 134 FAILED, among them the 20-row and 16-row D12 matrices and the reviewer's row (ev/features_actuation_mutant_has_lever_true.txt).
  - Each of the three `CURVE_SURFACE_KEYS` entries deleted in turn kills: ECL110 displace topic 3 failed, ECL110 command topic 1 failed, heat-curve entity 1 failed (ev/features_actuation_mutant_drop_*.txt).
  - `CURVE_SURFACE_KEYS` still matches main's `heat_curve.commanded` sink set (`ecl110_displace_set_topic`, `ecl110_command_topic`, `heat_curve_displace_entity`).
- RESULT vacuous probe (round note) at the head against cd983524fb: `VACUOUS-PROBE: PASS -- 3 changed production file(s); rule A 0, B 0, C 0 (3 line revert(s), 0 hand-owed)` (ev/vacuous_probe.txt).
- RESULT D12: the delta reaches no new axis. The earlier rounds' matrices (20 lever rows, 16 peak-tariff rows) pass at the merged head.
- RESULT VERSION, manifest version and RELEASE_NOTES.md heading: the three-dot diff is empty (ev/version_untouched.txt, 0 bytes).
- RESULT head: the PR API reports head 00ee011b5b4fd8215da293cdc90757f51bdfd879 (ev/HEAD.txt), and the body's `## Head` names it.
- RESULT CI: no check run exists at this head. The PR is `dirty`; one Dependabot `startup_failure` is not a required check. `merge_train.py classify` was polled every 64 s from 23:14 to 23:45 UTC and printed `WAIT 00ee011b5b4fd8215da293cdc90757f51bdfd879 pending: gate red: none` (rc 3) each time (ev/classify.log). No owed red has concluded at this head (ev/owed.txt holds the set).
