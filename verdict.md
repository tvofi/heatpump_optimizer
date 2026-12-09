Fix review: merge 66b9d50cc3d1f745896a2d4ad3cf8475d522c4ea

bus-nonce: a17a9850919d846ea2b147451430ed64

Round: first review of #4179 at this head.

## Evidence

- RESULT: head reviewed is 66b9d50cc3d1f745896a2d4ad3cf8475d522c4ea (`gh api repos/tvofi/heatpump_optimizer/pulls/4179` .head.sha), and the body's `## Head` names it. The roles directory is unchanged between merge base 2d1d24a48c9c and origin/main (the diff is empty).
- RESULT: `git merge-tree --write-tree origin/main 66b9d50cc3d1f745896a2d4ad3cf8475d522c4ea` (origin/main 8eb2873be393) exits 0, so there is no conflict.
- RESULT: `merge_train.py classify 66b9d50cc3d1f745896a2d4ad3cf8475d522c4ea --pr 4179` printed `GREEN 66b9d50cc3d1f745896a2d4ad3cf8475d522c4ea pending: none red: none`. The packet's digest shows `tests / nightly-status` failure. That is main's nightly lane, it is not in `merge_train.py owed-reds`, and it is owed no answer.
- RESULT: `PYTHONPATH=tests/hastub python3 tests/features_plan.py` at the head printed ALL 189 FEATURE CHECKS (PLAN SEAM) PASSED.
- RESULT: under every BLAS kernel (`cloud-setup.sh --kernels python3 tests/features_plan.py`): `cloud-setup kernels: ran SkylakeX Haswell Sandybridge Nehalem; red on none; not run none`, each ALL 189 PASSED (ev/kernels.log).
- Reviewer's own mutants (ev/mutant_m*.log), each run with tests/features_plan.py at the head and then restored:
  - m1 is call 1 reverted (`off_steps = limits.off_steps`, which reverts the fix): 19 of 189 FAILED, every capped clamped row, with base figures matching the body's table (C0 over=82 breach=0.0, DHW 14.25 kWh; C0n over=67).
  - m2 is call 2's zeroing changed to `if False:`: 2 of 189 FAILED, V3 (sub-floor repaired=19, over-repair=19, matching the body).
  - m3 is the predicate's `< floor - _SLACK` changed to `<= floor`: 4 of 189 FAILED (the slack row, the identity row, the padding row and F0).
  - m4 is `idle_caps = h.power_caps_extra` (the classifier fix reverted): 1 of 189 FAILED, the idle_fuse reason row.
  - Each fails for the reason the fix states, and none is vacuous.
- RESULT: `vacuous_probe.py --head 66b9d50cc3d1f745896a2d4ad3cf8475d522c4ea --base 2d1d24a48c9c` on the live body printed `VACUOUS-PROBE: PASS -- 2 changed production file(s); rule A 0, B 0, C 0 (4 line revert(s), 0 hand-owed)` (ev/vacuous_probe.txt).
- D12 matrix: every row the body lists (C0, C0n, src-silent, src-fuse, src-env, M, P-low, V1, V2, B1, V3, V4, Z1, X1, S1, E1, K1, L1/L0, F1/F0, P1, P2, R) has a named check in tests/features_plan.py (ev/d12_rows.txt; P2 at features_plan.py:3982-3984), and all of them pass at the head. Cooling and the control-surface axis are dispositioned as unreachable, with the reasons given in code. Null rows M, P-low, V4, L0 and F0 pass. The m1 mutant confirms that the non-null rows fail with the fix reverted.
- Null control: both claim files and every golden fixture are untouched in the three-dot diff. VERSION, the manifest and RELEASE_NOTES.md are untouched.
- Replay budget (step 14). `derive_cost_classes(cost_draws(), "owner-2026-10-30-away.json")` at the head returns cpu_ratio 659.8715 and loop_cpu_ratio 0.2267, equal to COST_BUDGETS. The same rule over `bcff7a1046^:tests/replay_cost_draws.tsv` (the new row removed) returns 589.6842 and 0.2154, the old budget (ev/replay_budget.txt). The added draw is job 146685971237 (`tests / replay`, head_sha f12b9a61, a commit of this PR, conclusion failure over the old budget). Its 601.6 is above the earlier owner draws' 361.9-480.5 range, which is consistent with the Off steps the fix adds to the clamped owner install. I did not re-run replay at both ends, which would be a heavy run; I cite CI. `tests / replay` is green at this head.
- RESULT: `tools/audit/archscore/score.py --diff 2d1d24a48c9c` printed dS +0.0000 NULL. `tests/structure.py` printed STRUCTURE RATCHET PASSED, and the budget file moves only down (class_excess_loc 16930 to 16919, module_excess_loc 21483 to 21480). The payment in `_build_space_power_caps` (one ceiling build, np.pad) preserves behaviour: m1 to m4 and the full plan seam pass at the head, and the external-cap clip is killed per the body's o4996 mutant.
- `tests/closure.py select --diff` prints MODE: FULL, because the diff touches .github/workflows/tests.yml (replay timeout 60 to 65). I cite CI's runs rather than re-running the gate.
- Step 16: the diff adds plan Off steps, not a refusal of a write the plan demands. The Off steps end when the cap at that step rises to p_min or above (the window ends, the fuse headroom returns, or the envelope rises). F1 drives a force-on pin into a sub-floor step, and F0 shows that the pin runs again once the cap equals p_min.
- Forward-carry (step 10): R11-D12-clamped-floor is in `dev/programme/rosters/wave-r11-groups.json` on origin/handoff/audit-r11-roster. Its brief states the precondition (this PR's ruling on main first, figures re-measured at its own merge base), the matrix and its null control (a modulating install's plan unchanged).
- Not re-derived by me: the coordinator-level `axes_probe.py` table and `silent_cap_onoff.py` figures (wall-clock dependent; the body records them at named SHAs). The optimizer-level rows cover the same claims and were re-run.

## Findings

- Follow-up: on an on/off install with *Plan within measured heat pump capacity* on, any learned envelope cap under the compressor floor now plans the pump off at those steps (row src-env, over 82 to 0, breach reported). On an on/off pump p_min sits near p_max, so in practice this is any trim at all, and the coldest steps are where the envelope trims most. The design rules that the ceiling wins, and the body measures and carries this. Until the group's `_capacity_caps` floor item lands, an opt-in envelope user on an on/off pump gets comfort breaches where the base ran at p_min. That item should merge before the next stamp that would release this, or that stamp's notes should state the behaviour. Carry: R11-D12-clamped-floor
