Fix review: merge 326fd8f0a97648de7a28771591399b2d2e59b702

bus-nonce: 442c54d5a9e1195289b857fc006991d3
pending-ci: arch-score / arch-score,budget-raise-gate / budget-raise-gate,codeql / Analyze (actions),codeql / Analyze (javascript-typescript),codeql / Analyze (python),governance / env-matrix,governance / policy-docs,governance / wave-script,hassfest / hassfest,tests / briefs,tests / closure-scope,tests / mutation,validate / validate-hacs

## Evidence

Round 1 (first review; no `--reviewed-head`). Measured at head `326fd8f0a97648de7a28771591399b2d2e59b702` (PR head read live by REST at start), merge base `3fe682eb283976047bcb9c9900f2a87886bb389a`; `dev/governance/roles/` unchanged between merge base and origin/main.

- Step 1, mutation proof, reviewer-run (`ev/mutation_proof.txt`, runner `ev/section_runner.sh`: features_plan.py lines 1-52 + the `R11-MUTPIN-silent-mode` section through the close). The guard line in `silent_mode.py` replaced by each mutant in turn: NULL passes; `fraction > 1.0` FAIL (grid built on the 1.0 case); `p_max < 0.0` FAIL (grid built on the 0.0 case); `n_steps < 0` FAIL (grid built on the 0-step case); `if False:` FAIL (grids built on three cases, ValueError on -1). Each mutant fails the check on exactly the boundary case it moves, for the reason the body states. Worktree restored, `git status` clean.
- Null control: full `tests/features_plan.py` unmutated at the head, `ALL 202 FEATURE CHECKS (PLAN SEAM) PASSED` (`ev/null_unmutated.log`); matches the body's 202.
- Kernels: `cloud-setup.sh --kernels` over the section runner: `ran SkylakeX Haswell Sandybridge Nehalem; red on none; not run none` (`ev/kernels.txt`).
- Vacuous probe (`proto/vacuous-probe`) at the head: `VACUOUS-PROBE: PASS -- 0 changed production file(s); rule A 0, B 0, C 0` (`ev/vacuous_probe.txt`); the production delta is a comment line.
- Step 2: no finder's harness named (mutation-debt group); the harness is the mutation table, whose killing check I re-ran above. Unpinned sites in `silent_mode.py`/`flow_limit.py` over the seven `--list` kinds at the head: 0 (`ev/unpinned_after.txt` empty).
- Step 4: `tests/env_drift.py --all` at the head: `NO UNCLAIMED DRIFT: 56 scenario(s)`, `NO STALE FIXTURE: 56`, rc 0 (`ev/env_drift_all.txt`); no claim file in the diff.
- Step 5: `VERSION`, manifest, `RELEASE_NOTES.md`, `tests/golden/` absent from the three-dot diff (`ev/version_untouched.txt` empty).
- Step 6: D12 not reached: the only production line added is a comment; the null control (goldens unmoved) is the env_drift run above. Class rule re-derived: `null_control(p) is None` over `custom_components/heatpump_optimizer/**/*.py` prints `117 ['.../flow_limit.py']` at the head (`ev/class_rule.txt`), matching the body's 117 and its disposition of `flow_limit.py`.
- Step 13: `git merge-tree --write-tree origin/main <head>` exit 0.
- Step 14: the two `killed_by` ledger rows are earned: removing the new check's guard observable (the mutants) turns it red, see step 1. `tests/features.py` byte-identical to the merge base (`ev/features_identical.txt`); `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED`; `features_freeze.py --seam tests/features_plan.py` lists the section as `plan` (`ev/features_freeze_seam.txt`).
- Step 11: the previous head's `tests/entities.py` red (frozen-file growth) is answered in the body's `## Red checks` with its cheaper detector named; owed-reds set in `ev/owed_reds.txt`. CI at this head: see `ev/classify.log`.
- CI: `merge_train.py classify` polled from 22:52Z to 23:22Z printed only `WAIT ... pending: gate red: none` (rc 3), no context named; the head's check-runs (`ev/check_runs.txt`, REST) show no failure, the contexts on `pending-ci:` queued or in progress. Heavy lanes (gate, `tests / mutation`, `tests/entities.py`) are CI's, cited not re-run.
