Fix review: merge 9e1adb08f66c1661562a488c3a244f275340dee5

bus-nonce: 1b49f00835f50a0bb23741a1bf313b47
pending-ci: gate

Round: second review of #4179. It reviews the delta over the reviewed head 66b9d50cc3d1f745896a2d4ad3cf8475d522c4ea, the previous verdict having been `merge`.

## Evidence

- RESULT: `review_carry.py 66b9d50c 9e1adb08` printed FRESH-REVIEW, because 234921a238 is a hand-resolved main merge. `review_carry.py 16f883df 9e1adb08` printed CARRY: the body's `## Head` names 16f883df, and the head carries to it through one automatic `ci: merge main`. Running `git diff $(git merge-base origin/main HEAD)...origin/main -- dev/governance/roles/` at the head printed nothing, so this contract copy is current.
- RESULT: PR's own diff, old (merge base 2d1d24a4, three-dot to 66b9d50c) against new (merge base a5d3b17e, three-dot to 9e1adb08). For each file I compared the +/- lines. Only three files differ: `tests/closures.json` (a timing `seconds` field only), `tests/structure_budgets.json` (the same down-moves on main's newer values: class_excess_loc -11 and module_excess_loc -3) and the deletion of `tests/mutation_ledger/survivor_triage/optimizer.py/HeatPumpOptimizer._build_space_power_caps.CMP_BOUND.934404a3.json`. No production line of the PR's own diff changed.
- Ledger deletion (57845a6d). The mark's `old` line `if extra.size < n_steps:` is absent at the head (`grep -c` prints 0 in optimizer.py), because this PR's np.pad payment removed it. A mark on a mutant the tree no longer generates is stale, so removing it is earned by the change and not by the instrument.
- Hand resolution in 234921a2: this is the production delta, and I widened the review to exactly this code. In optimizer.py:4117-4118 at the head, `idle_caps = _idle_caps(h.power_caps_extra, _duty_floor(self))` and main's `source_report = fuel_report(h.source_cost, source_kw, h.dt)` are both present and are independent locals. The risk would be a lost line from either side. Both lines are present, and the plan seam passes at the head with main's source-report checks included.
- RESULT: `PYTHONPATH=tests/hastub python3 tests/features_plan.py` at 9e1adb08 printed ALL 241 FEATURE CHECKS (PLAN SEAM) PASSED, rc 0 (ev/features_plan.log).
- RESULT: `cloud-setup.sh --kernels env PYTHONPATH=tests/hastub python3 tests/features_plan.py` at the head printed `cloud-setup kernels: ran SkylakeX Haswell Sandybridge Nehalem; red on none; not run none`, and each kernel printed ALL 241 PASSED (ev/kernels.tail.log).
- RESULT: `vacuous_probe.py --head HEAD --base a5d3b17e` on the live body printed `FAIL ... rule A 0, B 0, C 3 (4 line revert(s), 0 hand-owed)` (ev/vacuous_probe.txt). The three C lines are optimizer.py:4174, 4183 and 5346. The body's PROOF lines key them at 4175, 4184 and 5347, one line off: the latest automatic main merge (16f883df) moved them, and it re-keyed `## Unpinned sites` but not the PROOF lines. I re-ran each line revert from the probe's `--spec-out` at the head (ev/mutant_L*.diff and .log), with tests/features_plan.py:
  - L4174 (space classifier `caps=h.power_caps_extra`): 1 of 241 FAILED, "a step capped under p_min publishes idle_fuse on both channels".
  - L4183 (`_dhw_reason_list` called without the caps): rc 1, TypeError missing 'caps'.
  - L5346 (`changed = False` without the floor): rc 1, NameError 'floor', which is the body's "call 2 raises".
  - All three are killed for the reasons the body states. The class is not vacuous, and the stale line keys are paperwork (Note below).
- RESULT: `git merge-tree --write-tree origin/main 9e1adb08` exits 0 at origin/main a05a8c1e, so there is no conflict (ev/mergetree.txt).
- RESULT: `tests/structure.py` printed STRUCTURE RATCHET PASSED, and `archscore/score.py --diff a5d3b17e` printed `Architecture score: dS +0.0000 NULL` (ev/).
- RESULT: `env_drift.py --all` printed NO UNCLAIMED DRIFT (56 scenarios) and NO STALE FIXTURE. Both claim files, tests/golden/, VERSION, the manifest and RELEASE_NOTES.md are untouched in the three-dot diff (ev/untouched.txt is empty).
- Previous verdict's one finding, the src-env on/off envelope Follow-up: its routing is unchanged (R11-D12-clamped-floor). The delta neither settles nor worsens it, and the packet's carry_audit reads 5 routed, 0 unrouted.
- D12 matrix: the production diff is unchanged since the reviewed head. Every matrix row passes within the 241 checks at this head, and the m1 to m4 kills recorded by the previous round still apply to unchanged code.
- CI: `merge_train.py classify 9e1adb08f66c1661562a488c3a244f275340dee5 --pr 4179` printed `WAIT 9e1adb08f66c1661562a488c3a244f275340dee5 pending: gate red: none` on every poll over about 40 minutes, with nothing red. I am returning with `pending-ci: gate` so the relay posts this verdict once CI is green at this head. The live head re-read before the push is 9e1adb08 (ev/live_head.txt).

## Notes

- Note: body-stale: the body's line-revert PROOF lines key optimizer.py:4175, 4184 and 5347, while the head's lines are 4174, 4183 and 5346 (moved by the automatic merge 16f883df), so `vacuous_probe.py` prints rule C 3 on the live body. I re-ran the three mutants at this head and each is killed, so this is paperwork, not a vacuous proof. The round note reads an unanswered probe line as a reviewer's mutation-vacuous block, but fix-review.md C5 limits blocks to code, tests and harness, so I record it as a note and that half is pending owner confirmation. Carry: dismissed: the re-key belongs to the body at the next head, and this verdict's evidence answers the three lines
