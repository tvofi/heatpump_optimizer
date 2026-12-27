Fix review: merge 12d00c5a97694f1116bedf46a14cb075dbf16d4f

Round 10 delta fix review of `refs/heads/handoff/r12-owner-disinfection-cycle` (`12d00c5a97694f1116bedf46a14cb075dbf16d4f`, body `90d587dd21dce8afe5ab142016e2e49b9216b4c9`, prior reviewed head `b719ac416be9c6d197028e04297ebef3a5400b5b`, prior probe `20b163a15621947e5304e13ae0d898cda459405`, live `origin/main` `df1b732a1bc45d6b2878ac481414872bb517ddec`). From round 4 onward, a re-cut is owed.

## Prior blocker resolved

- **Conflict resolution (`tests/features_dhw.py`, `fix-review.md` step 13)**: `12d00c5a97694f1116bedf46a14cb075dbf16d4f` merges `origin/main` (`df1b732a1bc45d6b2878ac481414872bb517ddec`) onto `b719ac416be9c6d197028e04297ebef3a5400b5b`. `git show --cc -p 12d00c5a97694f1116bedf46a14cb075dbf16d4f` confirms `tests/features_dhw.py` is the only file with a conflict resolution hunk; the branch file set vs `origin/main` is unchanged (`file set symmetric diff: set()`), and `VERSION`, `custom_components/heatpump_optimizer/manifest.json`, and `RELEASE_NOTES.md` have zero diff against `origin/main`. Direct inspection of `tests/features_dhw.py` lines 1389-1575 confirms both sides of the 1-hunk conflict are preserved in full: the `_rdy_*` readiness/disinfection checks followed by PR #4944's `R.section("Ledgered survivors, dhw seam: the window grammar's edges, a stored draw of zero and the wood advice")`.
  Carry: dismissed: conflict cleanly unioned; `git merge-tree` exits 0

## Delta checks verified at `12d00c5a97694f1116bedf46a14cb075dbf16d4f`

- `PYTHONPATH=tests/hastub python3 tests/features_dhw.py`: exit `0` (`ALL 249 FEATURE CHECKS (DHW SEAM) PASSED`).
- `git merge-tree --write-tree origin/main 12d00c5a97694f1116bedf46a14cb075dbf16d4f`: exit `0` (`a6ca9fb996b68ef0fcad66098363e52aed2294db`).
- `python3 dev/audit/harnesses/features_freeze.py --check`: exit `0` (`FEATURES FREEZE: HOLDS (0 refusal(s))`).
- `python3 -I tools/audit/seat/ref_privacy.py --check`: exit `0` (`ref_privacy --check at HEAD: 38 file(s) with a push site, 14 guarded, 10211 line(s) added since df1b732a1bc4 judged, 0 refused`).
- `python3 -I tools/audit/seat/ref_privacy.py guard --ref HEAD --commits HEAD --over origin/main --strict`: exit `0`.
- `python3 -I tools/audit/seat/tmp_paths.py --check`: exit `0` (`tmp_paths: 0 refused, 0 stale allow entries at HEAD, ledger lines added since df1b732a1bc4`).
- `PYTHONPATH=tests/hastub python3 tests/env_drift.py --claims-only origin/main`: exit `0` (`claims hygiene: origin/main ok`).
- `node tools/policy/policy_lint.mjs`: exit `0` (`TOTAL: 0 error(s) across 58 policy file(s)`).

## Non-blocking notes

- Note: mutation-unpinned-sites: prior review at `b719ac416be9` confirmed 0 stale `killed_by` pins and 951 unpinned sites against 405 at `d8f38327b872` (`550` added); now that `tests/features_dhw.py` merges cleanly with `origin/main`, CI `mutation-pins` / `mutation-autofix` can run.
- Note: round-count: Round 10 delta review; from round 4 onward a re-cut is owed.
