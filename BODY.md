This PR records the root cause of the failed 165-minute cap on the required `codeql / Analyze (python)` check in dev/audit/rca/r11-codeql-cap.md. #3966 raised the cap from 120 to 165 minutes as "growth, not a hang". All 3 main push jobs that ran under 165 were cancelled at it (`bf747c89da`, `fd489d1698`, `908956ba3c`), each stopped at query 6 of 52. The PR also adds the record's scripts and outputs under dev/audit/rca/r11-codeql-cap/ and one `_rca` entry, `r11-codeql-cap`, in dev/audit/config/bugclasses.json. It is a record only: no production, test, workflow, instrument or policy file changes. The fix is #3981 and is not touched here.

- **Cause C-A, verification.** No run of the configuration #3966 changed took place before the merge.
  - Since #3467 (2026-11-11), a PR's python leg ignores `tests/**` and `dev/**`. So the head's only CodeQL run took 2.8 minutes on a different path set, and the fix review recorded it as end-to-end evidence.
  - A `ci.yml` dispatch with `pr` empty runs main's set. #3367 declined it, and #3828 and #3981 left the measurement to the first push after the merge.
- **Cause C-B, derivation.** The cap rule "censored bound plus 45" reads only the cap that was hit. Two readings it does not take refute "growth":
  - In the 120 window, 35 of 81 python analyses were capped, and 30 of 39 from 2026-11-25 (`census.out`).
  - `tests/features.py`'s extraction ranged 1882-3258 s on a byte-identical 104,116-line file (`extract_vs_lines.out`).
- **Process state.** C-A is (d): `fixer.md` step 3 and `fix-review.md` step 2 were run against the PR head's CI, which since #3467 runs a different python path set from main's, and nothing noticed the split. C-B is (c): the rule was followed exactly and gave a cap that did not hold.
- **Cost test, per python-leg config change.** Expected defect cost is 1 in 3 × (17.6 h of earlier detection + about 3 seat-hours), about 6.9 h. P1 costs at most 162 runner-minutes and 0-2.7 h of merge-path wall-clock. P1 passes on wall-clock and is about even on runner-minutes. P2 costs about a minute per cap change.
- **Countermeasure, proposed and not built (tooling freeze; the contract sentence is policy).**
  - Delete, preferred: the owner's structural ruling that both legs analyze one set.
  - Self-repair, P1: a PR whose diff touches `codeql.yml` analyzes main's python set.
  - Narrow, P2: the cap rule also reads the capped share and extraction against input size.
  - No new refusal is added.

## Head

b73e5fb81cd9a7ba61c8406a056f840e30e00ab3 (merge base origin/main 91dff0fd91a84b082376cb53d99a7b14238f3275)

## Mutation proof

n/a: a documentation record with no production or test code. P1 is shown on its defect from measured jobs, not from a mutant. Under P1, #3966's PR leg would have analyzed main's set at its head. That configuration ran at `bf747c89da` (#3966's merge, same `codeql.yml`) and was cancelled at 165 (job 141716591608), so P1 would have turned #3966's own required check red. The passing half is #3981's configuration, which is unmeasured and carried below.

## Null control

- `python3 -I dev/audit/rca/r11-codeql-cap/p1_shadow.py origin/main~20 origin/main`: P1 fires on 1 of 17 merges, #3966, and stays quiet on the other 16 (`p1_null20.out`). Over 6cc15e9b8f..origin/main it fires on 4 of 416 (`p1_shadow.out`).
- `census.py` null arm: with the cap set to 999 everywhere, 0 jobs classify capped (last line of `census.out`).

## Figures

- 35 of 81, 30 of 39 and the per-day table: `PAGES=3 bash dev/audit/rca/r11-codeql-cap/fetch_jobs.sh > jobs.tsv; python3 -I dev/audit/rca/r11-codeql-cap/census.py jobs.tsv`
- Phase minutes and `6/52` on all 14 capped or cut logs: `python3 -I dev/audit/rca/r11-codeql-cap/phases.py <logs from gh api --allow-escape-sequences repos/<repo>/actions/jobs/<id>/logs>`; extraction against line count: `bash dev/audit/rca/r11-codeql-cap/extract_vs_lines.sh`
- Line counts: `git show <sha>:tests/features.py | wc -l`
- 4 of 416 and 1 of 17: `p1_shadow.py` as above.

## Root cause (for the defect's issue)

State (d) for C-A: since #3467, fixer step 3 and review step 2 read the PR's CI, which does not run main's python path set. State (c) for C-B: the censored-bound-plus-45 rule was followed and reads the cap alone. The cost test is about 6.9 h per python-leg config change at 1 in 3, against at most 162 runner-minutes for P1. The countermeasures are the structural ruling (preferred), P1 and P2, all proposed. The record is dev/audit/rca/r11-codeql-cap.md. Not yet posted to #3885 or #3981; the orchestrator posts it with `gh_comment.py`.

## Red checks

n/a: no pull request is open yet, so no check has run on this head. The only file the record changes that a required check reads is `dev/audit/config/bugclasses.json`, and `python3 -I tools/audit/fold_ledger.py check` reads 0 violations at the head.

## Forward-carry

- P1's passing run is owed: the first main push `Analyze (python)` job after #3981 merges, or a `ci.yml` dispatch at #3981's head with `pr` empty, finishing under the cap. This sits with the CodeQL Actions-usage thread. Carry: #3885

## Kept in the record

This PR keeps these findings in `dev/audit/rca/r11-codeql-cap.md` for the round-end instrument triage. None names a destination: no live round-11 group owns `codeql.yml`'s guard or its cap rule, and the tooling freeze holds both.

- P1, self-repair: a PR whose diff touches `.github/workflows/codeql.yml` analyzes main's python path set. Its prototype is `p1_shadow.py`.
- P2, narrow: the cap rule also reads the capped share and extraction against input size. Its prototypes are `census.py`, `phases.py` and `extract_vs_lines.sh`.
- The sentence drafted for `fixer.md` step 3 and `fix-review.md` step 2 (record section 7) is policy and is pending owner confirmation.
- The structural ruling (both legs analyze one set) is the owner's. #3981 is a step toward it and is also pending his confirmation.

## Friction

none
