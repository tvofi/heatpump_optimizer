Fix review: blocked 716a96c053dd724e03fd86e3c9c951366815fe0c test-red: tests/harness_headers.py fails at the head; the main merge left the D6 register at 111 links where the tree has 112

bus-nonce: 6f3d58b8a725ded2d986cac148ff81b4

## Block

This is a later round over the reviewed head d2ebe16d24, and the scope is the delta (fix-review.md step 12). The delta is the bot's main merge 716a96c053 (parents 300341d255 and eb3ee676dd). Measured from each head's merge base, the PR's own +/- lines are identical on every path that stays in the diff. Two paths dropped out of the PR's diff: dev/audit/rounds/round4/D6/claims.json and claims.md (ev/delta_paths.txt, ev/delta_lines.txt). At d2ebe16d24 the PR moved C108 from 106 to 107 links. The merge resolved both files to main's text, `every relative link resolves (111 links)`. Main counts 111 links without this PR, and the PR's docs/setup.md adds one link, `[heat-curve.md](heat-curve.md)`, so the tree at the head has 112.

- RESULT: at the head, `PYTHONPATH=tests/hastub python3 tests/harness_headers.py` prints `FAIL the executed harnesses leave their committed output byte-identical [uncommitted: M dev/audit/rounds/round4/D6/claims.json; M dev/audit/rounds/round4/D6/claims.md]` and `1 of 112 HARNESS HEADER CHECKS FAILED`, exit 1 (ev/harness_headers.txt). The script runs on every gate (tests/run.sh), so the gate will go red at this head.
- RESULT: running `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` alone at the head rewrites only C108, from 111 to 112 links (ev/d6_register_regen.diff).
- Remedy: re-run claims.py on the merged tree and commit its output. After any further main merge, run it again, because main's own link count moves.

## Evidence

- RESULT carry: `review_carry.py d2ebe16d24 716a96c053` prints `FRESH-REVIEW` because b6de46da1c resolves tests/golden/claimed_drift.txt by hand, so this seat reviewed the delta.
- RESULT production delta: the PR's lines in custom_components/ (config_flow.py, coordinator.py, heat_curve.py) are unchanged from the reviewed head, so nothing widens the scope.
- RESULT kernels: `cloud-setup.sh --kernels env PYTHONPATH=tests/hastub python3 tests/features_model.py` prints `ran SkylakeX Haswell Sandybridge Nehalem; red on none; not run none` and `ALL 159 FEATURE CHECKS (MODEL SEAM) PASSED` (ev/kernels.txt).
- RESULT line-revert mutants at the head: reverting the `_track_curve_comfort` guard to `if not ctx._config.curve_learning_enabled:`, and the `_load_t4b_learners` guard to `if isinstance(raw_curve, dict):`, each give `1 of 159 FEATURE CHECKS (MODEL SEAM) FAILED`. The failing check is R11-D12-curve-learner-surface: with the first revert the learner is tracked with no sink, and with the second a stored bias is kept with no sink. Both fail for the reason the fix states (ev/mut_line_revert.txt).
- RESULT vacuous probe (round note), `--base eb3ee676dd --body <PR body>`: `VACUOUS-PROBE: PASS -- 3 changed production file(s); rule A 0, B 0, C 0` (ev/vacuous_probe.txt). This resolves the previous verdict's body-stale note.
- RESULT claims: `env_drift.py --claims-only eb3ee676dd` prints `claims hygiene: ... ok` (ev/claims.txt).
- RESULT merge-tree: `git merge-tree --write-tree origin/main 716a96c053` against main faedc1c7cf exits 0 (ev/merge_tree.txt).
- RESULT version: VERSION, the manifest version and the RELEASE_NOTES.md heading are absent from the three-dot diff. No `*_budgets.json` file is in the three-dot diff.
- RESULT CI: `merge_train.py classify 716a96c053 --pr 4159` read `WAIT ... pending: gate red: none` (exit 3) from 23:36 to 23:38Z (ev/classify.txt). Polling stopped once the local red above was reproduced.
- Note: review_packet render refused `head-ready` only because GraphQL is unavailable from this session.
