# Round 12 Intake Re-verification: `R12V-D7-1` (21 findings)

Re-verify every r12pre intake finding listed below by running its own harness against the clean, unplanted Round 12 baseline `3b7bae2f984dbdc4b29666e326816db30af4c2ce` (owner ruling 2(a)).

## Setup & Return Protocol
1. Fetch the baseline (always `--no-tags`): `git fetch origin --no-tags 3b7bae2f984dbdc4b29666e326816db30af4c2ce`.
2. Create a clean detached worktree at `3b7bae2f984dbdc4b29666e326816db30af4c2ce` (do NOT edit production code, tests, or baseline files).
3. Fetch harness source refs (`--no-tags`): `git fetch origin --no-tags refs/heads/r12pre/find/D7-k1 refs/heads/r12pre/find/D7-k3`.
   Extract any harness scripts referenced via `<ref ...>` (or missing from the baseline checkout) from the fetched ref into a temporary scratch directory outside the repo worktree. Treat any `prework/r12/<n>` ref's `PREWORK.md` strictly as a lead, NEVER as the R12 baseline reading.
4. Run each issue's harness (replacing `<HOME>/wt` with your detached baseline worktree path and `<ref ...>` with the extracted ref directory) using `PYTHONPATH=tests/hastub` (and `tools/audit/seat/seat_venv.sh` if the interpreter lacks pins).
   Run perturbation / `--null` controls when listed so you distinguish real open defects from broken/stale harnesses.
5. Classify every row into exactly one status: `STILL_OPEN`, `FIXED`, or `HARNESS_BROKEN` (include exact measured number or error line).
6. Write TWO files (orphan commit, ZERO host-absolute paths, ZERO private entity IDs, ZERO `Co-Authored-By` trailers):
   - `REVERIFY-REPORT.json`: `{"seat": "R12V-D7-1", "baseline": "3b7bae2f984dbdc4b29666e326816db30af4c2ce", "counts": {"STILL_OPEN": N, "FIXED": N, "HARNESS_BROKEN": N}, "results": [{"issue": int, "dimension": str, "severity": str, "finding_ids": str, "status": str, "command": str, "exit_code": int, "measurement": str, "perturbation": str, "notes": str}]}`.
   - `REVERIFY-REPORT.md`: summary counts + compact Markdown table covering all 21 issues with verbatim key measurements.
7. Push orphan commit holding `REVERIFY-REPORT.json` and `REVERIFY-REPORT.md` to `refs/heads/handoff/audit-r12-reverify-r12v-d7-1`.
8. Push concise `BODY.md` (seat, baseline, counts) to `refs/heads/handoff-body/audit-r12-reverify-r12v-d7-1`.
9. Remove your detached worktree and temp extracted harness directory (`WT_EXISTS=no`).

## Findings to Re-verify (21 rows)

| #issue | sev | finding_ids | prework | harness_source | harness |
|---|---|---|---|---|---|
| #4672 | medium | D7-k1-1,D7-k3-4,D7-k1-9,D7-k1-2,D7-k1-7,D7-k1-11,D7-k1-12 |  | refs/heads/r12pre/find/D7-k1 refs/heads/r12pre/find/D7-k3 | `PYTHONPATH=tests/hastub python3 harnesses/m1_counter_holes.py --case ha_convention_by_name ;; PYTHONPATH=tests/hastub python3 harness/M6_reach.py ; PYTHONPATH=tests/hastub python3 tests/structure.py \| grep '^RESULT dead_' ;; PYTHONPATH=tests/hastub python3 harnesses/a2_dead_by_reference.py ;; PYTHONPATH=tests/hastub python3 harnesses/m1_counter_holes.py --case scope_blind_name_load ;; PYTHONPATH=tests/hastub python3 harnesses/m1_counter_holes.py --case member_kept_by_external_type_name ;; PYTHONPATH=tests/hastub python3 harnesses/a2_tuple_bound_unused.py ;; PYTHONPATH=tests/hastub python3 harnesses/a2_nested_def_uncensused.py` |
| #4673 | low | D7-k1-4,D7-k1-3 |  | refs/heads/r12pre/find/D7-k1 | `PYTHONPATH=tests/hastub python3 harnesses/m1_counter_holes.py --case import_edges_not_from_dot_module ;; PYTHONPATH=tests/hastub python3 harnesses/m1_counter_holes.py --case unloaded_import_named_in_any_string` |
| #4674 | low | D7-k3-3,D7-k1-8,D7-k3-5 |  | refs/heads/r12pre/find/D7-k1 refs/heads/r12pre/find/D7-k3 | `PYTHONPATH=tests/hastub python3 harness/M6_reach.py --list ; PYTHONPATH=tests/hastub python3 harness/M6_sentinel.py tests/config_flow_steps.py ; PYTHONPATH=tests/hastub python3 harness/M6_sentinel.py tests/entities.py ; PYTHONPATH=tests/hastub python3 harness/M6_sentinel.py [--perturb] harness/M6_drive.py ;; PYTHONPATH=tests/hastub python3 harnesses/m1_name_kept_dead.py ;; PYTHONPATH=tests/hastub python3 harness/M6_reach.py --list ; PYTHONPATH=tests/hastub python3 harness/M6_sentinel.py [--perturb] harness/M6_drive.py ; pip download homeassistant==2025.6.0 --no-deps -d $(mktemp -d) then grep -rl _enable_turn_on_off_backwards_compat over homeassistant/ (0 framework files)` |
| #4675 | medium | D7-k1-10 |  | refs/heads/r12pre/find/D7-k1 | `PYTHONPATH=tests/hastub python3 harnesses/a2_keepalive_respelled.py` |
| #4676 | low | D7-k1-5,D7-k1-6 |  | refs/heads/r12pre/find/D7-k1 | `PYTHONPATH=tests/hastub python3 harnesses/m1_counter_holes.py --case private_reach_role_not_bound ;; PYTHONPATH=tests/hastub python3 harnesses/m1_counter_holes.py --case private_reach_ctx_slot_write` |
| #4677 | low | D7-k1-28,D7-k1-17,D7-k1-29 |  | refs/heads/r12pre/find/D7-k1 | `PYTHONPATH=tests/hastub python3 harnesses/m1_reflective_writes_hole.py ;; PYTHONPATH=tests/hastub python3 harnesses/m7_hub_vars_update.py ;; PYTHONPATH=tests/hastub python3 harnesses/m1_seam_spelling_hole.py` |
| #4678 | low | D7-k1-13,D7-k1-14,D7-k1-15,D7-k1-16 |  | refs/heads/r12pre/find/D7-k1 | `PYTHONPATH=tests/hastub python3 harnesses/m7_hub_indirect_call.py ;; PYTHONPATH=tests/hastub python3 harnesses/m7_hub_held_off_path.py ;; PYTHONPATH=tests/hastub python3 harnesses/m7_hub_yielded.py ;; PYTHONPATH=tests/hastub python3 harnesses/m7_hub_event_lambda.py` |
| #4679 | low | D7-k1-18,D7-k1-19,D7-k1-26 |  | refs/heads/r12pre/find/D7-k1 | `PYTHONPATH=tests/hastub python3 harnesses/m7_payload_unfollowed_expr.py ;; PYTHONPATH=tests/hastub python3 harnesses/m7_payload_any_import_alias.py ;; PYTHONPATH=tests/hastub python3 harnesses/m7_payload_second_producer.py` |
| #4680 | low | D7-k1-20,D7-k1-21 |  | refs/heads/r12pre/find/D7-k1 | `PYTHONPATH=tests/hastub python3 harnesses/m7_family_languages.py ;; PYTHONPATH=tests/hastub python3 harnesses/m7_family_orphan_nonliteral.py` |
| #4681 | low | D7-k1-22,D7-k1-23 |  | refs/heads/r12pre/find/D7-k1 | `PYTHONPATH=tests/hastub python3 harnesses/m7_unused_boundary_respelled.py ;; PYTHONPATH=tests/hastub python3 harnesses/m7_unused_boundary_respelled.py` |
| #4682 | low | D7-k1-24,D7-k1-25 |  | refs/heads/r12pre/find/D7-k1 | `PYTHONPATH=tests/hastub python3 harnesses/m7_card_dead_respelled.py ;; PYTHONPATH=tests/hastub python3 harnesses/m7_card_dead_respelled.py` |
| #4683 | low | D7-k1-27 |  | refs/heads/r12pre/find/D7-k1 | `PYTHONPATH=tests/hastub python3 harnesses/m1_mixin_hole.py` |
| #4684 | low | D7-k1-30 |  | refs/heads/r12pre/find/D7-k1 | `PYTHONPATH=tests/hastub python3 harnesses/m1_const_fanout_hole.py` |
| #4685 | low | D7-k1-31 |  | refs/heads/r12pre/find/D7-k1 | `PYTHONPATH=tests/hastub python3 harnesses/m1_dup_annotation_hole.py` |
| #4686 | low | D7-k1-32 |  | refs/heads/r12pre/find/D7-k1 | `PYTHONPATH=tests/hastub python3 harnesses/m7_patch_metric.py harnesses/m7_comfort_band_pair.patch params_over_10` |
| #4687 | low | D7-k1-33 |  | refs/heads/r12pre/find/D7-k1 | `PYTHONPATH=tests/hastub python3 harnesses/m7_patch_metric.py harnesses/m7_known_prices_total.patch private_cross_module` |
| #4688 | low | D7-k1-34 |  | refs/heads/r12pre/find/D7-k1 | `PYTHONPATH=tests/hastub python3 harnesses/m7_patch_metric.py harnesses/m7_background_tasks_clear.patch shared_inplace_writes` |
| #4689 | low | D7-k1-35 |  | refs/heads/r12pre/find/D7-k1 | `PYTHONPATH=tests/hastub python3 harnesses/m7_prototype.py harnesses/m7_p1_live_reader.patch` |
| #4690 | low | D7-k1-36 |  | refs/heads/r12pre/find/D7-k1 | `PYTHONPATH=tests/hastub python3 harnesses/m7_prototype.py harnesses/m7_p2_grid_draw.patch` |
| #4691 | low | D7-k1-37 |  | refs/heads/r12pre/find/D7-k1 | `PYTHONPATH=tests/hastub python3 harnesses/m7_prototype.py harnesses/m7_p3_inputs_recorded_begin.patch` |
| #4692 | low | D7-k1-38 |  | refs/heads/r12pre/find/D7-k1 | `PYTHONPATH=tests/hastub python3 harnesses/m7_prototype.py harnesses/m7_p4_tariff_kernels.patch` |
