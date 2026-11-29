# Fixer seat report: codeql / Analyze (python) cancelled at its cap

Date: 2026-11-29 (UTC). Seat: cloud fixer. The code is on ref `handoff/r11-hotfix-codeql-python-hang` at 71fb5903477c0d2c1cc3240c7e58f72980cbdd91. The body is on ref `handoff-body/r11-hotfix-codeql-python-hang` at 78365e664c. No PR was opened, no rerun was triggered and nothing was written to GitHub except these refs.

## Cause

The cause is in the repository. It is not the runner or the CodeQL service.

1. **Main (run 46255570387, job 141324298875): growth past the 120-minute cap, not a hang.** These logs were compared:

| job | date | result | runner image | CodeQL | Python | extraction | evaluation |
|---|---|---|---|---|---|---|---|
| 139978198098 | 11-26 | success, 110.5 min | ubuntu-26.04 20261122.9.1 | 2.27.6 | 3.14.4 | 1928 s (tests/features.py 1882 s) | 76m44s |
| 140636018010 | 11-27 | success, 103.3 min | (not read) | | | | |
| 141087910754 | 11-28 | success, 117.3 min | same | 2.27.6 | 3.14.4 | 2033 s (tests/features.py 2029 s) | 81m39s |
| 141324298875 | 11-29 | cancelled, 120.0 min | same | 2.27.6 | 3.14.4 | 2599 s (tests/features.py 2500 s, tests/entities.py 559 s) | unfinished at 75.8 min |

   Every run had the same image, the same CodeQL bundle (downloaded, not taken from the toolcache) and the same extractor 7.2.1, so nothing changed in the environment.

   Only 6 of 52 queries finished in 75 minutes, which looks like a hang but is normal for this leg. On the successful runs the other 46 security queries share one dataflow stage and all finish together at 76-82 minutes; the last is CleartextLogging.

   Nearly all of the time is the single-threaded extraction of tests/features.py: 105810 lines at b34a7a2386, up from 95999 on 2026-11-18. The evaluation grows along with it. The cap was raised from 75 to 120 on 2026-11-21 and was outgrown eight days later.

2. **PR #3960 (job 141317323697, run 46239737928): its CI ran as a `workflow_dispatch` with `pr=3960`,** which is how a bot head's CI arrives. The paths-ignore that drops tests/ and dev/ for a pull request's python leg (r10-codeql-pr-paths) was keyed on `github.event_name == 'pull_request'` only. This pull request's leg therefore analyzed the full set: its log shows `paths-ignore: [".claude/workflows/*.js"]` and tests/features.py extracted in 2380 s, and it ran into the same cap. The 2-3 minutes a pull request's leg normally takes applies only to `pull_request` events.

Run 46260874634 (a workflow_dispatch for fix/r11-owner-fault-hold) was not read. It is presumably the same shape as item 2.

## What I did

- `.github/workflows/codeql.yml`: the python cap goes from 120 to 165, which is the censored bound plus 45, by the rule the file already states. The paths-ignore guard is now `matrix.language == 'python' && (github.event_name == 'pull_request' || (github.event_name == 'workflow_dispatch' && github.event.inputs.pr != ''))`. Main's push run and a dispatch without `pr` still analyze the full set.
- `tests/entities.py`: the python cap floor goes from 76 to 121. The guard check now evaluates the guard text on (event, dispatch `pr`, leg) rows against an independent expectation table. Before, it restated the predicate it was meant to check.
- Failing first, then passing. Each run below is the full `PYTHONPATH=tests/hastub python3 tests/entities.py`:
  - origin/main as it stands: `ALL 2821 ENTITY CHECKS PASSED`.
  - The new test against the old workflow: `2 of 2821 ENTITY CHECKS FAILED`, namely the cap check and the guard check.
  - The head: `ALL 2821 ENTITY CHECKS PASSED`.
  - Mutant A (cap back to 120): fails only the cap check, 1 of 2821.
  - Mutant B (dispatch clause removed from both the workflow and `_CODEQL_GUARD`): fails only the guard check, 1 of 2821.
- Other checks:
  - The scoped gate printed `MODE: SCOPED -- 3 script(s) run`. doc_claims, entities and harness_headers all pass. doc_claims first refused three comment sentences over 40 words; I split them.
  - layout, `closure.py selftest`, `env_drift.py --claims-only` and `structure.py` all pass.
- Commit identity: tvofi, with no trailers. The environment sets `GIT_AUTHOR_NAME=hpo-fixer`, so I overrode it per the task.

## Not done / open

- **165 is a stopgap.** The structural cure is an owner ruling, as the workflow's comment already says: split tests/features.py, or narrow what main's push python leg extracts. The body routes both forward-carry items to #3885.
- A dispatch without `pr` (a train proof over a batch/ ref that analyzes python) still extracts the full set, about 2 hours.
- Root cause (defect-root-cause.md): process state (d). The cap was derived from a snapshot of an input that grows monotonically, and nothing watches the leg's headroom. There is no cheaper detector than the job itself. A separate root-cause seat has not run.
- `codeql.yml` is classified as **not** a gate file by tests/entities.py. The body says so. Approval still falls to the orchestrator under mandate 6893738184.
- The leftover ref `handoff-wip/r11-hotfix-codeql-python-hang-body` (89fd3229c0) holds a refused first body. It came from body_push.sh's keep-on-refusal step. My delete push failed when the remote hung up. It is safe to delete.
- body_push.sh noted there is no `Prepr:` trailer, because no full `prepr.sh` was run here. The open step runs it.
- Main moved to 456613c0cf (#3949) after I measured. It touches neither file and has no conflict, so the head was not merged.
