Fix review: merge e407d2bc72bd1a67047dd59767f5eaa7aaf33947

bus-nonce: 1652db7a747409b3493e96528b8123e1
pending-ci: gate

Round: second review of #4179. It is a delta round over the reviewed head 66b9d50cc3d1f745896a2d4ad3cf8475d522c4ea, and its scope is the delta (fix-review.md step 12).

## Evidence

- RESULT: the live head is e407d2bc72bd1a67047dd59767f5eaa7aaf33947 (`gh api repos/tvofi/heatpump_optimizer/pulls/4179` .head.sha), and the body's `## Head` names it. The roles and rules directories are unchanged from the merge base edae518476 to origin/main.
- RESULT: `review_carry.py 66b9d50c e407d2bc` printed FRESH-REVIEW, because 234921a238 is a hand-resolved merge (ev/review_carry.txt). So this round reviews the delta.
- Delta. The PR's own three-dot diff has the same production `+`/`-` lines at both heads (ev/prod_delta.txt, rc 0). The only production change is context: the hand-resolved hunk keeps `idle_caps = _idle_caps(h.power_caps_extra, _duty_floor(self))` beside main's `source_report = fuel_report(h.source_cost, source_kw, h.dt)`. These are independent locals: idle_caps feeds the two reason classifiers, and source_report feeds `source_kw_schedule`/`source_fuel_cost`. Read at optimizer.py:4118-4119 at the head.
- Non-production delta: `tests/closures.json` re-derived on main's file, and the `CMP_BOUND 934404a3` survivor_triage mark deleted. The deletion is correct because the line it names (`if extra.size < n_steps:`) is gone at the head, replaced by `np.pad` at optimizer.py:5063, so the mutant is no longer generated. `tests/structure_budgets.json` still moves only down, by the same amounts as the reviewed head (class_excess_loc 16947 to 16936, module_excess_loc 21578 to 21575, against the new merge base).
- Widening check (step 12): main's merged hybrid-source P2 code (#4001) reads `source_kw` from the plan walk, and the walk is not capped by the PR's Off mask. The PR's sub-floor Off steps therefore leave a priced second source free to cover them. This is not a non-obvious risk that CI misses: the source checks of tests/features_plan.py (part 2, #4001) and the PR's S1 row run on the merged code and pass below. No widening.
- RESULT: `cloud-setup.sh --kernels python3 tests/features_plan.py` at the head printed `ran SkylakeX Haswell Sandybridge Nehalem; red on none; not run none`, each with ALL 240 FEATURE CHECKS (PLAN SEAM) PASSED (ev/kernels.log).
- The reviewer's mutants were re-run at this head, each in its own worktree with tests/features_plan.py (ev/mutant_m*.diff and .log):
  - m1 (off_steps = limits.off_steps): 19 of 240 FAILED, every capped clamped row (for example E1/K1 over=82).
  - m2 (the buffer repair's zeroing changed to `if False:`): 2 of 240 FAILED (V3: sub-floor repaired=19, and the row reaching the zeroing).
  - m3 (`< floor - _SLACK` changed to `<= floor`): 4 of 240 FAILED (the identity row, the slack row, the padding row, F1/F0).
  - m4 (`idle_caps = h.power_caps_extra`): 1 of 240 FAILED (the idle_fuse reason row).
  - These counts are the same as at the reviewed head. Each mutant fails for the reason the fix states.
- RESULT: `vacuous_probe.py --head e407d2bc --base edae518476` printed `VACUOUS-PROBE: PASS -- 2 changed production file(s); rule A 0, B 0, C 0` (ev/vacuous_probe.txt).
- RESULT: CI `tests / mutation` at the head concluded success: `0 survivor(s) of 6 evaluated = 0.0%, cap 20.0%`, MUTATION TABLE PASSED, and no INCONCLUSIVE (job 150598292802). I cited this run and did not re-run it.
- RESULT: `tests/structure.py` printed STRUCTURE RATCHET PASSED, and `archscore/score.py --diff edae518476` printed dS +0.0000 NULL (ev/structure.txt, ev/archscore.txt).
- RESULT: `git merge-tree --write-tree origin/main e407d2bc` (origin/main edae518476) exits 0, so there is no conflict.
- Null control: `VERSION`, the manifest, `RELEASE_NOTES.md`, both claim files and `tests/golden/` are untouched in the three-dot diff.
- The previous verdict's one finding (the opt-in envelope on an on/off pump) is unchanged by the delta. It stays carried to R11-D12-clamped-floor, which the head's carry_audit reads as resolved on origin/handoff/audit-r11-roster.
- CI at this head: `tests / replay` concluded failure on `synthetic-dhw-only.json: cycle_cost` (cpu_ratio 2.275 over its budget 2.022), job 150598843421. It is not in `merge_train.py owed-reds`, so it is neither answered nor a block here. The `gate` placeholder red (job 150599120356) printed `FAIL run(s) ... are still being judged; their gate decides` and is re-judged by classify. The CI state is the classify line in ev/classify.log.

## Findings

- Follow-up: `tests / replay` is red at this head on `synthetic-dhw-only.json: cycle_cost` (cpu_ratio 2.275 over the 2.022 budget, loop_cpu_ratio 0.1553 over 0.1527). Main skipped replay at edae518476, so this head is the first replay run over main's merged hybrid-source P2 code and this PR's Off steps together. This review did not establish which one moves the DHW-only cost. The lane is not required and owes no answer, but the next replay run on main will show whether the budget needs re-deriving. Carry: dismissed: a non-required lane's red at the head; the orchestrator reads it from main's next replay run, and it is not a defect this review established
