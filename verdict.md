Fix review: merge 023de896632f531bcb4737739ddf8ae7f8349a49

bus-nonce: 50567db281ce682fbad4c8218dd0da86
pending-ci: gate

Round: 4. This is a later round over the reviewed head 1b7b57fc874d6a7c388fac5bd3f759f9d5fd39ca, with scope delta (`git diff 1b7b57fc87 023de89663`). Rounds count review returns on this PR, previous ones at 83b46847 (blocked), 1b7b57fc (merge); the fourth-round re-cut obligation in fix-review.md attaches to a re-cut of a blocked fix, and this round's delta holds no fix change.

## Evidence

- RESULT: the previous verdict at 1b7b57fc87 was `merge` with no `## Findings` and only `pending-ci: gate`; nothing is left to resolve.
- RESULT: the delta is two commits: `4ebeb1d814 ci: re-record closures` (github-actions[bot], `tests/closures.json` only) and `023de89663`, a merge of origin/main at `dc0facbae7`.
- RESULT: the merge resolution is exactly the automatic one. `git merge-tree --write-tree 4ebeb1d814 dc0facbae7` (claim and ledger drivers installed; `LEDGER-MERGE: resolved tests/closures.json`) writes tree `c16ba0e78a`, and `git diff c16ba0e78a 023de89663` is empty (`ev/merge_resolution_vs_auto.diff`, 0 lines).
- RESULT: the PR's own diff is unchanged. `git diff <merge-base> <head>` minus `tests/closures.json` at 1b7b57fc87 (base faedc1c7cf) and at 023de89663 (base dc0facbae7) differ only in `index` and `@@` lines (`ev/own_diff_interdiff.txt`, 0 lines). Against main, `tests/closures.json` differs only in six `recorded.*.seconds` timings that the ledger merge driver chose, with no closure membership change (`ev/own_diff_stat.txt`).
- RESULT: `review_carry.py 1b7b57fc87 023de89663` prints `FRESH-REVIEW`, because `tests/closures.json` is not byte-equal to the driver output or the bot commit (`ev/review_carry.txt`). The only difference is the timing fields above, so this round reviews the delta.
- RESULT: widening check, production delta. Main's `custom_components/` delta `faedc1c7cf..dc0facbae7` has 20 files (hybrid second source, external-heat unit reading, sysid arm cause, valve store). No `+`/`-` line in it names `on_threshold_kw`, `ran_kw`, `meter_on_kw`, `draw_range`, `running_signal`, `threshold_kw` or `min_electrical_power`.
  - Main's hunks in the two files both sides touch are `coordinator.py:5130` (`extheat.reading_of` for the external-heat probe), `coordinator.py:10778` (a return annotation) and `thermal_model.py:3093` (`second_source=` on `WeatherSeries`). None of them reaches the PR's running-signal seam at `coordinator.py:3582` or `thermal_model.on_threshold_kw`.
  - No non-obvious risk is found, so the review was not widened.
- RESULT: `bash tools/audit/seat/cloud-setup.sh --kernels env PYTHONPATH=tests/hastub python3 tests/features_actuation.py` at the head prints `ALL 128 FEATURE CHECKS (ACTUATION SEAM) PASSED` and `ran SkylakeX Haswell Sandybridge Nehalem; red on none; not run none` (`ev/features_actuation_kernels.txt`).
- RESULT: mutation proof re-run at the merged head. `uncapped` (`return max(threshold, IDLE_MARGIN * idle)` in `draw_range.meter_on_kw`) gives rc 1 with `2 of 128 FEATURE CHECKS (ACTUATION SEAM) FAILED`. The failures are the `_MS_MATRIX` check and the fold census, for the reason the fix states (`ev/mut_uncapped.txt`). The worktree was restored to clean afterwards.
- RESULT: `vacuous_probe.py` (proto/vacuous-probe) at the head prints `VACUOUS-PROBE: PASS -- 6 changed production file(s); rule A 0, B 0, C 0 (4 line revert(s), 0 hand-owed)` (`ev/vacuous_probe.txt`).
- RESULT: `git merge-tree --write-tree origin/main 023de89663` gives rc 0, tree `c16ba0e78a`, so there is no conflict. origin/main is `dc0facbae7`, so the head is current (`ev/merge_tree.txt`).
- RESULT: the three-dot diff from merge base dc0facbae7 leaves `VERSION`, the manifest, `RELEASE_NOTES.md` and both claim files untouched (`ev/untouched.txt`, empty).
- RESULT: the D12 matrix (`_MS_MATRIX`, `_MS_FOLD`) is unchanged from the reviewed head, with its null control. The delta adds no reachable axis.
- RESULT: REST `pulls/4226` reads head `023de896632f531bcb4737739ddf8ae7f8349a49`, state open. `review_packet.py` could not read the live head (GraphQL 403 from this session), but `merge_train.py classify --pr` did read it.
- RESULT: CI at 023de89663. After about 30 minutes of polling, `merge_train.py classify 023de89663 --pr 4226` still prints `WAIT 023de896632f531bcb4737739ddf8ae7f8349a49 pending: gate red: none`, rc 3 (`ev/classify_log.txt`).
  - The owed-reds set (`tests / mutation`, `tests / typing`, `validate / validate-hacs`) concluded success, as did `governance / instrument-self-tests` (`ev/check_runs_final.txt`).
  - `tests / closures`, `tests / coverage`, one `tests / fast` shard and `tests / replay` were still running.
  - The `gate` failure at 13:38 is the aggregate, posted before the test jobs; classify reads it as pending.
  - The PR head is unchanged at return (REST `pulls/4226`).
