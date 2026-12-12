Fix review: merge 375437988cf50ea400542364115b889f09f33880

bus-nonce: 94238fb8a01bef87e2a61778dd8b7fc1
pending-ci: tests / closures, tests / coverage, tests / fast (3.14, 2/4), tests / fast (3.14, 3/4), tests / replay

## Round

This is the first verdict on this PR. No verdict or probe ref names the reviewed head 68cdfe15, so the packet's `## Review scope` reads `full`, and the whole three-dot diff against merge base cd983524 was reviewed at head 375437988cf50ea400542364115b889f09f33880. `review_carry.py 68cdfe15 3754379` prints CARRY: 3754379 is a `ci: merge main` with no hand resolution.

## Evidence

- RESULT head: `PYTHONPATH=tests/hastub python3 tests/features_plan.py` at 3754379: `ALL 287 FEATURE CHECKS (PLAN SEAM) PASSED`, rc 0 (ev/features_plan_head.txt).
- RESULT kernels: `cloud-setup.sh --kernels python3 tests/features_plan.py`: `ran SkylakeX Haswell Sandybridge Nehalem; red on none; not run none` (ev/kernels_features_plan.txt).
- RESULT step 1, mutation proof with this reviewer's own mutants (ev/mutant_m*.diff, ev/mutant_m*.txt). Each was run against `tests/features_plan.py` and each fails on the check for the reason the fix states:
  - m1, call 1 reverted (`off_steps = limits.off_steps`): KILLED. C0, C0n, silent-, fuse- and envelope-sourced fail with over=82 or 67 and breach 0.0. This is the fix reverted.
  - m2, call 2's zeroing replaced by `pass`: KILLED. The two V3 rows fail with 19 sub-floor repaired caps and over-repair 19.
  - m3, `_idle_caps` returning `caps` unchanged: KILLED. The reason row reads `space=['idle','idle_coasting']`.
  - m4, `off_under_floor` truncating to the shorter of mask and caps: KILLED. The padding unit row fails, and the solve raises.
  - m5, `_dhw_reason_list` reading `h.power_caps_extra` again: KILLED. The reason row's DHW channel loses `idle_fuse`.
- RESULT line reverts at this head. `vacuous_probe.py --base cd983524 --body <PR body>` printed rule C 4 UNMEASURED (ev/vacuous_probe.txt). These are the body's four line-revert proofs, recorded at 8a9b3375's line numbers (2607/4175/4184/5347), which the last main merge moved. This reviewer re-ran each at 3754379's numbers with `mutant_run.py --probe --diff cd983524...HEAD --mutant 'optimizer.py:<L> LINE_REVERT' --cmd 'python3 tests/features_plan.py'`. All four print `PROOF … killed by tests/features_plan.py, which the diff changed; green on the head and on an inert edit` for lines 2600, 4168, 4177 and 5340 (ev/line_revert_probes.txt). So rule C is measured, and the gap is only stale line numbers in the body.
- RESULT step 2, finder's harness. `dev/audit/rounds/round11/D12-survey-p3/silent_cap_onoff.py` is byte-identical (after whitespace strip) to the `python` block in the survey body at 66fcb7282b64's BODY.md. The same file was run at base cd983524 and at the head (ev/finder_harness_base.txt, ev/finder_harness_head.txt):
  - `over_cap_onoff_hi` 69 → 0; `over_cap_onoff_2p2` 70 → 0.
  - Controls flat: `onoff_lo` 0 → 0, `mod_hi` 0 → 0, `onoff_hi_nosilent` (no cap) 51 → 51.
- RESULT step 3, null control. `tests/env_drift.py --all` at the head: `NO UNCLAIMED DRIFT: 56 scenario(s) checked against origin/main`, `NO STALE FIXTURE: 56 committed fixture(s)`, rc 0 (ev/env_drift_all.txt). The null rows M, P-low, V4, L0 and F0 and the identity row are in the passing run.
- RESULT step 4: `git diff cd983524...HEAD -- tests/golden/` is empty. No fixture moved and nothing is claimed (ev/claims.txt).
- RESULT step 5: `VERSION`, `manifest.json` and `RELEASE_NOTES.md` are untouched in the three-dot diff.
- RESULT step 6, D12. The matrix in the body covers every axis the change reaches, each with a named test in the `# --- R11-D12-clamped-caps` span of tests/features_plan.py, all passing at the head:
  - covered: clamp/control surface (M, C0), buffer (B1, V2, V3), valve (V1–V4), DHW (C0 vs C0n, K1, F1/F0, P1/P2), legionella (L1/L0), secondary heat (X1), optional sensor (S1), emitters (E1), zones (Z1), and the cap's source (silent, fuse, envelope).
  - stated unreachable, with reasons: cooling, and the other optional sensors.
- RESULT step 6, class. The body's rule is `grep -n "power_caps_extra\|caps(" optimizer.py silent_mode.py`. Run at the head, it returns 34 lines (ev/enumeration_rule.txt). Every function seam they fall in is dispositioned in the body's sibling-seam list: `_dhw_build`'s scalar `p_run_cap` (carried), `_space_scope` headroom, `_space_breach_due`, the field declarations, `_build_space_power_caps`, the repair, `_settlement_caps`, the classifiers and `silent_mode.caps`. No open seam.
- RESULT downstream of the widened Off mask, read by this reviewer:
  - `off_steps` after `optimize` reaches only `_build_space_power_caps`, `_Horizon.off_steps` (the DHW planner's forced-off door and the legionella off mask) and `_publish_breach_reports`/`_space_breach_due`.
  - `quiet_actions` stays the unwidened window action, so no quiet-window publication changes.
  - No coordinator or actuator path reads the widened mask. Step 16 (a new refusal on an actuator write) is not reached: the change alters plan content, not a write path.
  - `_duty_floor` is raw `min_electrical_power`, the same p_min `_realize_draw` projects to on a clamped install, so the predicate and the projection agree.
- RESULT step 14:
  - `tests/structure_budgets.json` only decreases (`class_excess_loc` 16845 → 16834, `module_excess_loc` 21577 → 21574). `python3 tests/structure.py` at the head prints STRUCTURE RATCHET PASSED (ev/structure.txt).
  - The added `tests/replay_cost_draws.tsv` row leaves the budget equal to the rule's output: `derive_cost_classes(cost_draws(), "owner-2026-10-30-away.json")` returns `cpu_ratio` 802.1454 and `loop_cpu_ratio` 0.2275, equal to `COST_BUDGETS` (ev/replay_budget.txt).
  - The closures entries are the three harness files only.
  - The mutation-ledger moves delete pins whose lines the payment rewrote and add pins for the new sites.
- RESULT step 13: `git merge-tree --write-tree origin/main 3754379` exits 0 (ev/merge-tree.txt).
- RESULT step 11, red checks:
  - Live check runs at 3754379 are in ev/check_runs.txt, and the owed set is in ev/owed_reds.txt.
  - One `gate` run reads failure: job 150810449647, the `CI edit` workflow (`KIND: edit`). Its log says `FAIL run(s) [49026073526] at this head are still being judged; their gate decides`. That is the body-edit gate deferring to the head's run, not a code red. `merge_train.py classify … --pr 4179` reads `WAIT … pending: gate red: none`.
  - The body's `## Red checks` answers the earlier-head reds: `gate`/`tests / fast` at d5f41cff, `tests / closures` and `tests / mutation`.
- RESULT CI: classify was polled from 21:23 to 22:15 UTC (ev/classify_poll.log). Every poll exits 3 (WAIT), and it still prints WAIT at the last poll (ev/classify_last.txt), hence the `pending-ci` line. No owed red has concluded red at this head.
- RESULT step 7: the PR's live head (REST `pulls/4179`) is 375437988cf50ea400542364115b889f09f33880, the SHA measured here. The body's `## Head` names it.
- RESULT step 8: the base-vs-head figures in the body's optimizer-level matrix were not re-derived row by row. This reviewer's own mutants and the passing span pin the head side, and m1 (the fix reverted) reproduces the base side's over=82/67 and breach 0.0 on C0/C0n/sources. The coordinator-level `axes_probe.py` figures are wall-clock dependent and were not re-taken.

## Notes

- Note: stale-figure: the body's `## Mutation proof` items name line numbers from 8a9b3375 and earlier heads. Run at 3754379, `vacuous_probe.py` therefore reads rule C 4 UNMEASURED. All four line reverts are killed at this head's numbers (Evidence), so only the body's paperwork is stale. Carry: dismissed: re-measured killed at this head by the reviewer; paperwork only
- Note: figure: the body quotes the finder's harness at the base as 65 → 0. At cd983524 this reviewer reads 69 and 70 → 0. The harness builds prices from the wall clock (the body says so), and the head side reads 0 either way. Carry: dismissed: wall-clock-dependent base figure, the head side and the controls reproduce

## Findings

None beyond the three carries the body already routes to R11-D12-clamped-floor (`coordinator._capacity_caps` floor, the config-flow silent fraction, `_dhw_build`'s scalar `p_run_cap`). carry_audit at the head reads 6 routed, 0 unrouted.
