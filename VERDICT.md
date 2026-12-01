Fix review: merge 05d7086dc17297d17f0f7290357dfc839ab5c74f

bus-nonce: 6973ec4e0a3ebe0bc97c5dec815a21ff
pending-ci: gate

Round: 2 (delta round over the reviewed head 27ecd8d1e73518ba72062569b859ebb45068cf15; review packet scope `delta`).

## Evidence

- RESULT head: measured 05d7086dc17297d17f0f7290357dfc839ab5c74f, the PR's live head (`pulls/3978` .head.sha re-read after the drivers), a merge of origin/main aa8f3a2fe3 into the reviewed head 27ecd8d1e7 (`ev/HEAD.txt`).
- RESULT scope: `review_carry.py 27ecd8d1e7 05d7086dc1` prints FRESH-REVIEW (not the automatic merge of its parents). `git show --remerge-diff 05d7086dc1` touches one path, `tests/guard_pins.py`, and only deletes the six conflict-marker lines around the R11-D3-PINS-sysid / R11-D3-PINS-fabric blocks and their two `main()` loops: a pure union, no line of either side edited (`ev/remerge_diff.txt`). The rest of `git diff 27ecd8d1 05d7086d` is main's own content (#3973, #3988, #3991, #3995, stamp v10.1.13), already merged there. The three-dot diff against main still touches no `custom_components/`, `VERSION` or `RELEASE_NOTES.md` path, so nothing widens the review.
- RESULT union (orchestrator addendum): `PYTHONPATH=tests/hastub python3 tests/guard_pins.py` reads `ALL 322 GUARD PIN CHECKS PASSED` at 27ecd8d1e7 (61 sysid, 0 fabric), `ALL 295` at aa8f3a2fe3 (0 sysid, 34 fabric), `ALL 356` at the head (61 sysid, 34 fabric), rc 0. The sorted `ok` lines at the head equal the union of both parents' exactly: 356 = 356, 0 missing, 0 extra (`ev/guard_pins_*.txt`, `ev/summary.txt`). The file at the head has no duplicated top-level `def`/`class`/assignment name, so neither block shadows the other (`ev/dup_toplevel.txt`).
- RESULT mutation proof (step 1) at the head, in a detached worktree: `bash dev/audit/rounds/round11/D3/pins-sysid/run.sh`: `SURVIVED NULL`, 62 KILLED, rc 0 (`ev/run_sysid_head.log`). Main's `bash dev/audit/rounds/round11/D3/pins-fabric/run.sh`: NULL survives in each spec, 122 KILLED, rc 0, one survivor `learned_zone_temperature.3e72e988.GUARD_OFF` (`ev/run_fabric_head.log`). That survivor reads the same at main's parent aa8f3a2fe3 (`ev/fabric_survivor_at_main_aa8f3a2f.txt`), so it is #3988's own, not caused by this merge. The spec's header says no row is written for an anchor with a surviving site, and the head adds no row for it. Worktree clean after both drivers (`ev/wt_status_after_*.txt`, empty).
- RESULT merge: `git merge-tree --write-tree origin/main 05d7086d` exits 0, origin/main = aa8f3a2fe3 (`ev/merge-tree.txt`).
- RESULT previous verdict: its two notes (stale figure, carry-route) were both dismissed paperwork; no finding stays open. The body's quoted guard_pins totals now read 356 at this head; the PR adds the same 61 checks.
- RESULT CI: see `ev/classify_last.txt`. `merge_train.py classify 05d7086dc17297d17f0f7290357dfc839ab5c74f --pr 3978` printed `WAIT 05d7086dc17297d17f0f7290357dfc839ab5c74f pending: gate red: none` (exit 3) at every poll over about 30 minutes, with `tests / closures` the one unfinished check run; hence `pending-ci: gate`. No red at this head, so no `## Red checks` answer is owed.
