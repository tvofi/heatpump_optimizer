# BLOCKED: r11-repair-3930 (PR #3930)

Question: The merge of origin/main `b0a4ae22de` that the PR needs brings the `tests/features.py` freeze (`62d50e9990`, `94d05d861c`), and `tests/entities.py` then refuses this PR's section. Main is itself over the freeze's `lines` cap. So which comes first: main repairing its own manifest, or this PR creating the first seam script `tests/features_inputs.py`? The second means moving the R11-SEAM-inputs-freshness section there, adding a `tests/run.sh` lane, a closure, a `case_select.SCRIPTS` entry and re-keying the ledger pins this section kills. It also means a `tests/ci_budgets.json` raise: `script_runs_per_push` +2 and `script_runs_full_case_pr` +2. Should that raise go under mandate 6893738184?

## What is done (pushed on this ref, below this commit)

The mutation repair is complete at `332ee30cfc`, which is tests and the ledger only:
- `6cd5a6cf65`: a block check on the live outdoor hold's edges through `_weather_series` (next-hour boundary, series past its starts, no starts, no live reading).
- `36680ddc1b`: `tests/solar_alignment.py` reads `_forecast_arrays`' outdoor series with no live reading, plus the two CMP_BOUND pins (`--pin-killed`, killed by `tests/features.py`).
- `077c0dba0e`: the GUARD_OFF pin, killed by `tests/solar_alignment.py`. Under `tests/features.py` it reads `skip-timed-out`, the reason the lane never pinned it.
- `332ee30cfc`: comment split for `tests/doc_claims.py`'s 40-word sentence ratchet.
- At `077c0dba0e`, `PYTHONPATH=tests/hastub python3 tests/mutation_table.py --pin-killed --base ac9045c2` reads `1392 unpinned site(s) of 8257 candidate sites, 1392 at the ratchet base` and `PIN KILLED: nothing to pin`.
- Null control: `CMP_BOUND i <= len(starts)` survives 30577b51's block and is killed by the head's.
- `--anchor "custom_components/heatpump_optimizer/plan_step.py:hold_current_hour GUARD_OFF cac248f8" --scripts tests/solar_alignment.py` reads `LIVES` in a worktree at 30577b51 and `killed by tests/solar_alignment.py` at the head.
- GUARD_OFF and `timestamp() <= end` were already killed in 30577b51's block, so for those two the step-4 premise does not hold.

`7c6fcd8998` merges origin/main `b0a4ae22de`. `git merge-tree --write-tree origin/main 332ee30cfc` exits 0 only through the local `ledgermerge` driver. With `-c merge.ledgermerge.driver=false` it reports `CONFLICT (content): Merge conflict in tests/structure_budgets.json`. `tools/pr/ci_predict.py --base origin/main` predicted `governance / wave-script AGREEMENT UNMERGED`, so without the merge GitHub's merge conflicts and CI runs nothing. `tests/structure.py` passes on the merged tree, with the same +20 `module_excess_loc` and +2 `seam_cut_total` raise as before.

## What refuses

`GATE_SCOPE=auto GOLDEN_MODE=drift GOLDEN_REF=b0a4ae22de ./tests/run.sh` at `7c6fcd8998` exits with `1 TEST SCRIPT(S) FAILED`. The one script is `tests/entities.py`, `5 of 2801 ENTITY CHECKS FAILED`, all of them the freeze section, led by:

`FAIL tests/features.py keeps the freeze ... [span: tests/features.py has span "R11-SEAM-inputs-freshness: the entry's reader, its clock, and live-input expiry", which tests/features_frozen_budgets.json does not list; ... lines: tests/features.py has 105567 lines, above the 104695 tests/features_frozen_budgets.json records ...]`

The other four are the manifest-shape check and its three null controls, which carry the same refusal.

- `python3 dev/audit/harnesses/features_freeze.py --seam tests/features.py` names the section's home `inputs`, so the destination is `tests/features_inputs.py`.
- A worktree at origin/main `b0a4ae22de` running `python3 dev/audit/harnesses/features_freeze.py --check` prints `lines: tests/features.py has 105273 lines, above the 104695 tests/features_frozen_budgets.json records` and `FEATURES FREEZE: REFUSED (1 refusal(s))`. Main fails its own freeze on `lines`.
- Moving this PR's section out leaves `tests/features.py` above 104695 at any head. The PR cannot pass `tests/entities.py` on its own.
- No seam script exists on main. Per `features_freeze.py`'s docstring, the first PR that needs one creates it with its `run.sh` line, its closure and its `case_select.SCRIPTS` entry. That costs the `tests/ci_budgets.json` raise named above.
- Of the 33 ledger files this branch adds or changes against the merge base, 17 read `"killed_by": "tests/features.py"`. Moving the section re-keys the ones it kills.

No `prepr.sh` run was taken, because it would refuse on the `tests/entities.py` red above. No handoff ref was pushed.
