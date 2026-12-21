Fix review: blocked 15632f0f71975a2fe9669d28093c2898ea54290e contract-gap: unfinalised pre-stamp draft EVALUATION.json (status=draft, graded at 20d2f3a9e5, reviewer=null, review=null, 13 pending-remeasure terms), round11/OBJECTIVE.json absent, and origin/main 8178ae9f36 adds ungraded object tools/audit/seat/instruments/nightly_ha_local.sh.md (check_scopes.py --round 12 rc=1)

Review round: 1
PR: #4801 (fix/r12-evaluation -> main)
Head SHA: 15632f0f71975a2fe9669d28093c2898ea54290e
Merge base: 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674
origin/main at review: 8178ae9f363ace2c6a66a59ee2322d0c08012cb7 (v11.0.0)
Role-freshness diff (dev/governance/roles/): empty
merge-tree origin/main HEAD: 4709006e2a9be5c17b802c8e449866b938ba4d26 (rc=0)
Diff scope: 4 added files under dev/audit/ (1893 insertions, 0 deletions); VERSION, manifest.json, RELEASE_NOTES.md, claim files, and budget files untouched.

## Blocking findings (decision 0018 section 6)

1. `dev/audit/yardstick/round12/EVALUATION.json` is an unfinalised pre-stamp draft:
   - `status` is `"draft"`, `graded.sha` is `20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674` (prior to `v11.0.0` stamp `8178ae9f363ace2c6a66a59ee2322d0c08012cb7`), and all 13 `terms` carry `"record": "pending-remeasure"`.
   - `reviewer` is `null` and `review` is `null`. Decision 0018 section 6 (`tools/audit/check_scopes.py --round 12`) refuses the record without a distinct non-empty `reviewer` and an `approve` `review` object naming a commit in history that graded the same `objects` map.
   - `dev/audit/yardstick/round11/OBJECTIVE.json` (`reads`) is absent at both `15632f0f71` and `origin/main` `8178ae9f36`.
   - `python3 -I tools/audit/check_scopes.py --repo . --ref 15632f0f71975a2fe9669d28093c2898ea54290e --round 12` exits 1 with 3 start-evaluation gaps (and 17 `PARALLEL` cards); see `evidence/check_scopes_round12.txt`.
   - Precedent: PR #3669 (`92d38ecb64`) landed `dev/audit/yardstick/round11/EVALUATION.json` with `reviewer` populated and `review.verdict == "approve"` at `83dc948818`.

2. Object coverage drift against `origin/main` `8178ae9f363ace2c6a66a59ee2322d0c08012cb7`:
   - `objects_delta.py --graded 20d2f3a9e5 --head origin/main` reports `graded_sha=231 head_sha=232 evaluation=231`, `ADDED tools/audit/seat/instruments/nightly_ha_local.sh.md`, and `CHANGED 6 .github/workflows/tests.yml dev/governance/dimensions/D3.md dev/governance/rules/gate-scoping.md tests/closure.py tests/mutation_table.py tools/policy/policy_lint.mjs`; see `evidence/objects_delta_and_merge_tree.txt`.
   - Merging `15632f0f71` onto `origin/main` leaves `tools/audit/seat/instruments/nightly_ha_local.sh.md` without a `keep`/`change`/`remove` verdict, which decision 0018 section 6 and `check_scopes.py --round 12` refuse.

## Verified artifacts and reads

- `objects_delta.py --graded 20d2f3a9e5 --head 15632f0f71`: `graded_sha=231 head_sha=231 evaluation=231 evaluation_equals_graded=True objective_json_unchanged=True ADDED - REMOVED - CHANGED 0 -`.
- `coverage_read.py --ref 20d2f3a9e5 --round 11 --steps`: 19 dimensions, 164 rows; every dimension's `least` and `below_1` matches `E12-COVERAGE.term` verbatim; D10, D13, D16 print `least=1.000`. Synthetic null control (`5/5` -> `1.000`), perturbation (`4/5` -> `0.800`), and missing-step perturbation (`M2` absent -> `0.000`) verified (`evidence/scripts_and_controls.txt`). Zero anomalies across all 164 coverage rows.
- `dimension_read.py` at `20d2f3a9e5`: `ROWS 164 WITH_EXAMINED_UNIVERSE 164`; `D10`, `D12`, `D13`, `D15`, `D16` rows verified.
- 3 `keep` rows re-verified (`D10.md` 32 lines, `D13.md` 84 lines, `COMMON.md` 115 lines at `20d2f3a9e5`); see `evidence/reads_and_cards.txt`.
- Both `remove` rows re-verified (`.claude/workflows/audit-fix.js` 37 lines, `.claude/workflows/audit-wave.js` 109 lines; branch pattern `claude/audit-fix-${group.toLowerCase()}`; 9 PRs dated 2026-09-02..2026-09-03; retired commit `785963eba4 2026-09-08T16:52:24+02:00`; `tests/closure.py:972,980` and closure JSON line numbers match `git grep`); neither `remove` verdict contains NO-READ (`cs.is_no_read` false on both).
- `E12-D12` and `E12-D16`: `check_scopes.py --population` at `20d2f3a9e5` prints `LEVELS: 236 PAIRS: 27477 NO-READ AXES: 0`; `enumerate.py d12-cells --pairs` prints 27719 (adds 5 blueprints + 1 card); `enumerate.py d16-writes --cells` prints 658; both seed ledgers (`D12/s1/ledger.tsv`, `product-reads/operation.tsv`) refuse with the exact quoted messages.
- `E12-ROUND-METRICS`: `files_with_baseline_sha=385`, `grep_posix_space=1154`, `round_metrics.py:121` uses Python `\s*` with `git grep -E`.
- `E12-TRIM-COVERAGE` / `E12-TRIM-INTAKE-ATTRIBUTION`: `INTAKE.json` has 365 findings (`medium: 123, low: 225, high: 16, critical: 1`); `CUT-dryrun-b29766d5.json` matches verbatim.
- `tally.py`: `TOTAL 231 keep=211 change=18 remove=2 NO-READ=211 unscored share 211/231 (0.91)`, `TERMS 13 read=0 NO-READ=6`, `CARDS 18 no-read or other=7 object=6 threshold=5 decided=18`.
- Cards / owner rulings (2026-12-20): all 18 cards carry `decision` and `ruling`; 17 accepted cards (including `E12-COVERAGE`, `E12-D12`, `E12-D16` updated in `15632f0f71`) carry boolean `gates_finders: false`; `E12-T-band_model_gap` (the only null threshold without `proposed` in `objective.json`) is `rejected`.
- `finalise.sh`: `bash -n` ok; `P01..P19` match `EVALUATION.json` `pending_remeasure` identically; all referenced tracked scripts exist. `coverage_read.py` and `objects_delta.py`: `python3 -m py_compile` ok.

## Non-blocking notes

Note: stale-field: E12-COVERAGE, E12-D12, and E12-D16 still carry finder_critical="yes: ..." from before commit 15632f0f71 set gates_finders=false.
Note: codeowners-mandate: E12-TRIM-COVERAGE and E12-TRIM-INTAKE-ATTRIBUTION cite mandate 7761231887; PR #4801 touches code-owned /dev/audit/yardstick/ (decision 0018 section 5: owner approving review makes the transcription binding).
Note: root-cause-unanswered: tests / nightly-status failed in run 50857479602 (job 156971155497) reporting dispatched nightly run 50715060230 at head 924c213 (mutation-ledger-plan, mutation-nightly, nightly-ha (floor)); unrequired check unrelated to PR diff, PR body ## Red checks states none.
Note: ci-in-progress: governance / instrument-self-tests and tests / closures were in_progress at snapshot time (evidence/ci_checks.txt).
Note: helper-script: finalise.sh line 41 silently emits an empty sha prefix if ROSTER_REF is unfetched; lines 68 and 105 expand $D12_LEDGER and ${args[*]} inside bash -c "$*" without shell-escaping.
Note: d5-d6-cap: check_scopes.py reports pre-existing ledger.max_units 4500 overages at 15632f0f71 (D5 s5=4551, s8=5008; D6 s1=4758, s2=5055, s3=5114).
Note: unverified-tag: v10.0.0..20d2f3a9e5 window merge counts in EVALUATION.json were not re-derived because tags were not fetched (--no-tags).
