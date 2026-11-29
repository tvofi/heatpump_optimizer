Fix review: merge ce7aa7ceb0e3a391aeb5590e266e2403c3782b71

bus-nonce: 3cb1cc65330c49917f8a485646417290

## Scope

Round 3. The two earlier blocks are verdict/3956 32a15ae2db (mutation-vacuous at 12c87ed6ff) and e89f62ec5a (ci-red at 7f41ba584d). This round reviews the delta from 7f41ba584d to the head: 82998df80b, which adds `_write_mod` to tests/case_select.py and a baseline control to the harness's `mutants` arm, and then two merges of main (a43ab86579 and ce7aa7ceb0). `git diff 7095f4ac45...origin/main -- dev/governance/roles/` is empty, so the role contract is current. Head re-read from `refs/pull/3956/head`: ce7aa7ceb0e3a391aeb5590e266e2403c3782b71, the SHA measured here.

## Evidence

- RESULT mutation (fix-review step 1): deleting the line `Path(importlib.util.cache_from_source(path)).unlink(missing_ok=True)` and running `env -u PYTHONDONTWRITEBYTECODE python3 tests/case_select.py --self-test` gives `2 FAILED (62 checks)` on 4 of 4 runs. In 3 runs the failing pair is the two "sampled: ... failing span returns the script's exit status 1" rows. In 1 run it is the "CLI:" and "CLI null:" pair, the restore race. Restored, 3 of 3 runs print `PASSED (62 checks)`. Evidence: ev/mutant_unlink_deleted.txt and ev/selftest_head_bytecode_on.txt.
- RESULT null control: with the mutant applied and `PYTHONDONTWRITEBYTECODE=1`, the self-test prints `PASSED (62 checks)`. So the rows fail only through stale bytecode, and the fix works by removing it. Evidence: ev/mutant_unlink_deleted.txt.
- RESULT harness baseline control: run as `PYTHONDONTWRITEBYTECODE=1 python3 dev/audit/harnesses/ci3885_sampling.py mutants`, the arm prints `BASELINE: the unmutated self-test passes`, then `MUTANTS: 23 of 23 killed` with 0 SURVIVED, rc 0. With the unlink line deleted it prints `BASELINE RED: ... 2 failing` and exits 1. The variable is set in the caller in both runs, so the arm does strip it. Evidence: ev/harness_mutants_head.txt and ev/harness_mutants_unlink_deleted.txt.
- RESULT routes: `ci3885_sampling.py routes` prints `ROUTES at the tree: PASS (2)` and `ROUTE MUTANTS: 3 of 3 killed`, rc 0. Evidence: ev/harness_routes_head.txt.
- RESULT merge: `git merge-tree --write-tree origin/main ce7aa7ceb0` against origin/main da9dee363d exits 0. Its stderr reads `LEDGER-MERGE: resolved tests/closures.json`, and there is no conflict.
- RESULT version: `git diff 7095f4ac45...<head>` on VERSION, the manifest, RELEASE_NOTES.md and tests/golden/ is empty.
- RESULT carry: dev/programme/carries/carry-3885.json at the head holds the item-2 carry. It has its control (the 61 of 65 null) and a remeasure instruction. `brief_lint.mjs` passes.
- RESULT CI: `merge_train.py classify ce7aa7ceb0 --pr 3956` prints `RED ce7aa7ceb0e3a391aeb5590e266e2403c3782b71 pending: none red: gate`. Evidence: ev/classify.txt. `gate` is red only through `tests / fast (3.14, 2/4)`, job 141480277541. Its log has `1 of 2823 ENTITY CHECKS FAILED`, and the one failure is "RUN_PART=fast skips the arch pair ... (U5, null control)" with `ran []`. Evidence: ev/fast2of4_failing_lines.txt and the log tail in ev/fast2of4_job_tail.log. This PR touches tests/run.sh, which that check drives, so I ran it at both trees. `run_part.py` with `HPO_FAST_SHARD=2/4` gives `RESULT FAIL (2 failed)` / `ran []` at the head and at origin/main da9dee363d alike. With the variable unset it gives `RESULT PASS` at both. Evidence: ev/u5_head.txt and ev/u5_main.txt. So this is main's red (hotfix #3974), and the body names it in `## Red checks`. The dispatch's owner rule (tvofi 2026-11-29) says it is no block. `tests / nightly-status` is red too, but it is not in the owed-reds set.
- RESULT exit status in CI: in that same job, `tests/case_select.py run tests/entities.py --sample` printed `CASES: FULL tests/entities.py -- 66 of 66 spans (.github/workflows/tests.yml changes how every span runs)` and the lane recorded FAILED. The span runner therefore passes a failing span's status through to the gate on CI. The scoped path did not run on CI at this head, because tests.yml in the diff forces FULL. Only the self-test rows cover it.

## Notes

- Note: figure: the body's `PASSED (61 checks)` is 62 at this head. The main merge added `tests/features_surface.py` to `SCRIPTS`, which adds one span-count row. The mutant figures above are counted out of 62. Carry: dismissed: evidence, not a finding
- Note: policy: the `.github/workflows/tests.yml` `HPO_CASE_SEED` line is a gate-file and policy change. As the body says, it merges only on the owner's approving review. Carry: dismissed: evidence, not a finding

## Findings

none

## Friction

none
