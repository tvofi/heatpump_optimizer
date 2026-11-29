r11-hotfix-codeql-python-hang: main is red because `codeql / Analyze (python)` was cancelled at its 120-minute cap (main b34a7a2386, run 46255570387, job 141324298875). The gate reads `FAIL codeql / Analyze (python): cancelled (this run)`. PR #3960's leg (job 141317323697, run 46239737928) hit the same cap.

Cause, from the job logs. This is growth, not a hang. All four logs compared show the same runner image (ubuntu-26.04 20261122.9.1), CodeQL CLI 2.27.6, Python 3.14.4 and Python extractor 7.2.1:

- main 2026-11-26, job 139978198098: 110.5 min, success. Extraction took 1928 s (tests/features.py 1882 s) and evaluation took 76m44s.
- main 2026-11-27, job 140636018010: 103.3 min, success.
- main 2026-11-28, job 141087910754: 117.3 min, success. Extraction took 2033 s (tests/features.py 2029 s) and evaluation took 81m39s.
- main 2026-11-29, job 141324298875: cancelled at 120.0 min. Extraction took 2599 s (tests/features.py 2500 s, tests/entities.py 559 s). The evaluation had been running 75.8 min with 6 of 52 queries done.

Six of 52 queries done does not mean a stall. On successful runs the remaining 46 security queries share one dataflow stage and all finish together at 76-82 min; the last is CleartextLogging. tests/features.py was 105810 lines at b34a7a2386. Its single-threaded extraction makes up about 96% of the extraction time.

PR #3960's CI ran as a `workflow_dispatch` with ci.yml's `pr` input set to 3960, which is how a bot head's CI arrives. The tests/ and dev/ ignore (r10-codeql-pr-paths) was keyed on `github.event_name == 'pull_request'` alone, so this pull request's leg extracted the full set. Its log shows `paths-ignore: [".claude/workflows/*.js"]` and tests/features.py extracted in 2380 s.

The fix:

- `.github/workflows/codeql.yml`: the python cap goes from 120 to 165, which is the censored bound plus 45, by the rule the file already states. The paths-ignore guard now also admits a dispatch whose `pr` input is non-empty. Main's push run and a dispatch without `pr` (a train proof, a run on main) still analyze the full set.
- `tests/entities.py`: the cap floor goes from 76 to 121, the first whole minute past the old cap. The guard check now evaluates the guard text on every (event, dispatch `pr`, leg) row against an independent expectation table, so it no longer restates its own predicate.

The structural cure is still an owner ruling, as the workflow's comment already says: split tests/features.py, or narrow what main's push leg extracts. This cap is the second stopgap in eight days (75 to 120 on 2026-11-21). A CI workflow change (tests/entities.py classifies codeql.yml as not a gate file). Approval is the orchestrator's under mandate 6893738184.

## Head

`8c8e37e3d0893804f7e77f01fd11656295f5aaa6` adds one commit to the previous head, containing only this PR's own row, `dev/programme/delivery/3966.md`. The authored code head is `71fb5903477c0d2c1cc3240c7e58f72980cbdd91`.

`92681f2115686759088dd6b07e2906e4426d69dd` merges origin/main `456613c0cf` into the authored code head `71fb5903477c0d2c1cc3240c7e58f72980cbdd91` (an automatic merge by the orchestrator's script; any resolution inside the code head is described below).

71fb5903477c0d2c1cc3240c7e58f72980cbdd91, measured on origin/main b34a7a2386fce8a0d095fdcbfb2768c8f36d2356 at 2026-11-29T15:01Z. origin/main then moved to 456613c0cf (#3949, merge_train self-tests only). That change touches neither file here, and `git merge-tree --write-tree origin/main HEAD` reports no conflict, so the head was not merged.

## Mutation proof

Each mutant is applied to the head tree and runs the full `PYTHONPATH=tests/hastub python3 tests/entities.py`:

- Workflow restored to origin/main's (cap 120, event-only guard), with the head's tests/entities.py: `2 of 2821 ENTITY CHECKS FAILED`. The failures are `FAIL codeql.yml's analyze cap is per leg: python clears the measured worst case, the others stay at 45` and `FAIL codeql.yml: tests/ and dev/ are ignored on a pull request's python leg only (pull_request, or a dispatch with pr); a full run ignores workflow scripts alone`.
- Mutant A, cap 165 to 120 only: `1 of 2821 ENTITY CHECKS FAILED`, the one being `FAIL codeql.yml's analyze cap is per leg: python clears the measured worst case, the others stay at 45`.
- Mutant B, the dispatch clause dropped from both the workflow guard and `_CODEQL_GUARD`, so the shape still matches and only the evaluation can see the change: `1 of 2821 ENTITY CHECKS FAILED`, the one being `FAIL codeql.yml: tests/ and dev/ are ignored on a pull request's python leg only (pull_request, or a dispatch with pr); a full run ignores workflow scripts alone`. The row ('workflow_dispatch', '3960', 'python') selects the full list.

## Null control

Unmodified origin/main b34a7a2386: `ALL 2821 ENTITY CHECKS PASSED` (13m50s). The head gives `ALL 2821 ENTITY CHECKS PASSED`.

## Figures

- The job durations, step times and versions above come from `get_job_logs` / `get_workflow_job` on jobs 139978198098, 140636018010, 141087910754, 141324298875 and 141317323697. Duration is completed_at minus started_at.
- `tests/closure.py select --diff $(git merge-base origin/main HEAD)`: `MODE: SCOPED -- 3 script(s) run, 32 scoped out` (doc_claims, entities, harness_headers). All three pass at the head. `layout.py`, `closure.py selftest` and `env_drift.py --claims-only` also pass.
- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED`.

## Red checks

The red on main is `codeql / Analyze (python)` (cancelled at the cap) and therefore `gate`. No cheaper detector exists. The leg's duration is only measured by running the leg, and nothing local reproduces a 2-hour CodeQL run. It was reachable earlier only as a trend: 103 to 117 minutes against a 120 cap over three days. Nothing reads that trend today. Process state (d): the cap was derived from a snapshot of an input that grows monotonically (tests/features.py, 95999 lines on 2026-11-18 and 105810 at b34a7a2386). Recording the countermeasure is left to the owner's ruling on the structural cure. See Forward-carry.

## Forward-carry

- The structural cure, an owner ruling: split tests/features.py, or narrow what main's push python leg extracts. Total job time rose 110.5 to 117.3 minutes from 2026-11-26 to 2026-11-28, then passed 120. 165 is a stopgap of the same kind as 120 was. The evidence is on ref seat-report/fixer-codeql-python-hang. Carry: #3885
- A dispatch without `pr` (a train proof over a batch/ ref that analyzes python) still extracts the full set and costs about 2 hours. Carry: #3885

## Friction

none

