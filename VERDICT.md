Fix review: blocked 7dc8f797e4e4d762d6ab10bac4451280bdf85331 contract-gap: dev/audit/yardstick/round12/EVALUATION.json leaves reviewer=null and review=null so check_scopes.py --round 12 exits 1 with 2 gaps (all other Round 1 findings resolved and verified; next step is an independent evaluation-reviewer commit setting reviewer and review.verdict="approve" at 7dc8f797e4e4d762d6ab10bac4451280bdf85331, precedent c04cef7fca)

Review round: 2
PR: #4801 (fix/r12-evaluation -> main)
Head SHA: 7dc8f797e4e4d762d6ab10bac4451280bdf85331
Previous reviewed head: 15632f0f71975a2fe9669d28093c2898ea54290e
Merge base / origin/main: 8178ae9f363ace2c6a66a59ee2322d0c08012cb7 (v11.0.0)
Role-freshness diff (dev/governance/roles/): empty
merge-tree origin/main HEAD: bea0e9ef67f9b9ccf1ee3e7ace1fbdea0a015291 (rc=0)
Diff scope (origin/main...HEAD): 5 files (coverage_read.py, finalise.sh, objects_delta.py, round11/OBJECTIVE.json, round12/EVALUATION.json; 1928 insertions, 11 deletions); VERSION, manifest.json, RELEASE_NOTES.md, claimed_drift.txt, card_claimed_drift.txt, and structure_budgets.json untouched.

## Round 1 blocking findings status

1. Unfinalised draft / absent OBJECTIVE.json / null reviewer & review: PARTIALLY RESOLVED (only reviewer/review remain open)
   - Resolved: `status` updated from `"draft"` to `"pending-review"`, `graded.sha` updated to `8178ae9f363ace2c6a66a59ee2322d0c08012cb7` (`v11.0.0`, window `2026-11-15T05:22:47Z..2026-12-21T15:14:23Z`, roster `1b269844fb4304ed3f2f8827b9f00350018b263a:dev/programme/rosters/wave-r11-groups.json`), and all 13 `terms` updated to read `dev/audit/yardstick/round11/OBJECTIVE.json` with remeasurements at `8178ae9f36` where runnable and explicit provenance where host-only / `--no-tags` / pruned bus refs.
   - Resolved: `dev/audit/yardstick/round11/OBJECTIVE.json` is present on `origin/main` (PR #4775, `c3e4829c60`), and commit `7dc8f797e4` re-points all 7 unresolvable NO-READ builders (`operation` -> `card:E12-D16`; `unowned`, `escapes`, `injected` -> `card:E12-N-CONVERGENCE-FIELDS`; `product_green` -> `card:E12-ROUND-METRICS`; `coverage` -> `card:E12-N-COVERAGE-READ`; `tokens_per_change` -> `card:E12-N-CLOUD-TRANSCRIPTS`), preserving `previous_builder`, following `fe56be5904` precedent on `round10/OBJECTIVE.json`. Every referenced card exists in `round12/EVALUATION.json` (`accepted`, `gates_finders=false`).
   - Open (blocking): `reviewer` is `null` and `review` is `null`. `python3 -I tools/audit/check_scopes.py --repo . --ref 7dc8f797e4e4d762d6ab10bac4451280bdf85331 --round 12` exits 1 with 2 start-evaluation gaps (down from 10 at merge commit `9a013d0972`; see `evidence/check_scopes_round12.txt`):
     - `dev/audit/yardstick/round12/EVALUATION.json evaluator 'evaluatorr12draft1219opus55' and reviewer '' must be two seats, neither the orchestrator`
     - `dev/audit/yardstick/round12/EVALUATION.json review is not an approve verdict`
     The fixer cannot self-approve these fields under decision 0018 section 6 and `dev/governance/roles/evaluator.md`. Next step is a commit from an independent evaluation-reviewer seat setting `reviewer` and `review: {"verdict": "approve", "sha": "7dc8f797e4e4d762d6ab10bac4451280bdf85331"}` (matching `c04cef7fca` on `83dc948818` in round 11), plus owner review for code-owned `dev/audit/yardstick/`.

2. Object coverage drift against `origin/main` `8178ae9f36`: RESOLVED
   - `objects_delta.py --repo . --graded 20d2f3a9e5 --head 8178ae9f36`: `graded_sha=231 head_sha=232 evaluation=232 evaluation_equals_graded=False objective_json_unchanged=True; ADDED tools/audit/seat/instruments/nightly_ha_local.sh.md; REMOVED -; CHANGED 6 .github/workflows/tests.yml dev/governance/dimensions/D3.md dev/governance/rules/gate-scoping.md tests/closure.py tests/mutation_table.py tools/policy/policy_lint.mjs`.
   - `objects_delta.py --repo . --graded 8178ae9f36 --head 7dc8f797e4`: `graded_sha=232 head_sha=232 evaluation=232 evaluation_equals_graded=True objective_json_unchanged=True; ADDED -; REMOVED -; CHANGED 0 -`.
   - `tools/audit/seat/instruments/nightly_ha_local.sh.md` is graded `keep` (NO-READ yield) with exact `instrument_cost.py` output (`119 lines, 0 start, 1 merge [3cffcd6fe6 / PR #4791], 0 roster groups, 0 hotfix`).
   - All 6 changed objects match their `20d2f3a9e5..8178ae9f36` diffs and `v11.0.0` cost lines exactly; the 225 unchanged object rows match `15632f0f71` byte-for-byte.
   - `tally.py` exits 0 with exact recorded output (`TOTAL 232 keep=212 change=18 remove=2 NO-READ=212 unscored share 212/232 (0.91)`, `TERMS 13 read=6 NO-READ=7`, `CARDS 18 no-read or other=7 object=6 threshold=5 decided=18`).

## Verified delta, mutation proof, and null control

- Mutation proof: dropping `tools/audit/seat/instruments/nightly_ha_local.sh.md` from `EVALUATION.json` makes `tally.py` exit 1 (`REFUSED tools/audit/seat/instruments/nightly_ha_local.sh.md: no row`).
- Null control: `check_scopes.py --round 12` at `9a013d0972` (merge of `8178ae9f36` and `15632f0f71`) reports 10 start-evaluation gaps (7 builder gaps, 2 reviewer/review gaps, 1 missing `nightly_ha_local.sh.md`); at `7dc8f797e4` it reports only the 2 reviewer/review gaps (plus 17 `PARALLEL` cards).
- Object set equality: `check_scopes.match(tree, object_globs(spec))` at `8178ae9f36` matches all 232 `EVALUATION.json` object keys exactly (0 missing, 0 extra).
- Re-verified at `8178ae9f36`: `instrument_cost.py` (`tests/closure.py` 5798/5368/36/7/0; `tests/mutation_table.py` 5071/4327/8/35/0; `nightly_ha_local.sh.md` 119/0/1/0/0; `tools/policy/policy_lint.mjs` 8387/8061/11/14/0), line/merge counts (`D3.md` 46/46/3; `gate-scoping.md` 51/51/3; `tests.yml` 3373/3221/19), `machinery_ratchet.py --window 650` (`production=185, machinery=404, record=61`), `enumerate.py d16-writes` (`47` sites, `658` cells), `product_reads.py operation` refusal (`rc=2`), `product_reads.py generality` seed ledger (`universe=27719 examined=3 levels=3 pairs=0 reached-only=3`) and D12 seed refusal (`rc=2`), `check_scopes.py --population` (`LEVELS: 236 PAIRS: 27477 NO-READ AXES: 0`), `coverage_read.py` (19 dims, 164 rows, exact dict match), `dimension_read.py` (164 rows, 220 verdicts, D3 row exact match), `flow_metrics.py` non-bus stats (`groups +355/-344, merges 650, records 54/650, main absorbs mean 3.71 max 55 over 596, hours 382/873`), `b29766d5..8178ae9f36` tail (`17` merges, `4` production, none in baseline `92d38ecb64` -> `179/185 = 97%`), `gate.REQUIRED['push']` = 17, live `refs/heads/{review,verdict}/*` (`review/4799`, `review/4801` only) and `refs/tags/archive/verdict/*` ending at `3607`.
- Cards: only `finder_critical` strings on `E12-COVERAGE`, `E12-D12`, `E12-D16` changed; `decision`, `ruling`, and `gates_finders` are unchanged across all 18 cards (17 accepted `gates_finders=false`, 1 rejected `E12-T-band_model_gap`).
- `ref_privacy.py --check --ref 7dc8f797e4`: `34 file(s) with a push site, 13 guarded, 1926 line(s) added since 8178ae9f363a judged, 0 refused`.
- Scripts: `coverage_read.py` and `objects_delta.py` pass `py_compile`; `finalise.sh` passes `bash -n`.

## Non-blocking notes

Note: re-check-residual: 225 unchanged object blobs retain draft cost lines; `first_pass`, `lead_time`, and `closure_slip` carry `round11/OBJECTIVE.json`'s `b29766d502` values with explicit `measured_at=b29766d502` provenance because host scorecard/transcripts and pruned round-11 bus refs are unavailable on this runner; `regret` (`0.0384`) matches `round11/OBJECTIVE.json` and was not re-run locally as a heavy grid.
Note: objective-edit: PR #4801 edits code-owned `dev/audit/yardstick/round11/OBJECTIVE.json` (7 builder re-points, preserving `previous_builder`, following `fe56be5904`); owner approving review makes the edit binding (decision 0018 section 5).
Note: stale-evidence-text: 3 unchanged object rows (`D9.md`, `fix-review.md`, `ci.yml`) and `tally.round_11` still mention `pending-remeasure` from the draft; `check_scopes.py --round 12` does not refuse them.
Note: d5-d6-cap: `check_scopes.py` reports pre-existing `ledger.max_units` 4500 overages identically at `origin/main` `8178ae9f36` (D5: `s5=4562, s8=5119, s9=4602`; D6: `s1=4833, s2=5076, s3=5204`).
Note: ci-checks: at snapshot time, 29 check runs succeeded, 15 skipped, 2 `in_progress` (`tests / closures`, `governance / instrument-self-tests`), and 2 failed (`tests / nightly-status` inherited from `origin/main`; `gate` in edit-event run 50872891074 reporting synchronize run 50872886440 still running).
Note: non-ff-review-ref: `refs/heads/review/4801` already holds Round 1 orphan `afdc3b3a0cfc26da3705b67aaff47631eea5c2ef`; pushing a new orphan verdict commit there is non-fast-forward and was skipped (no force-push).
