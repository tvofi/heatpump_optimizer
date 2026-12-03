Fix review: blocked 5ecce031f583c1951efac1fa2d584a2ae5c040ed absorb-verify: SELFTEST-ABSORB VERIFY-REFUSED regeneration at 3a4380aad689 absorbs nothing: SELFTEST-ABSORB UNREADABLE no selftest-closures artifact in run(s) 47161865067,47146667544,47102857464,47069141878,47068466897,47062148143,47061288361,47060430494,47059413186,47058260882,47056302487,47054962174

bus-nonce: 838e024f0d1fe725b9ba3d0a6fb6ff49

## Block

This is the standing absorb PR (`handoff/selftest-absorb`, author `hpo-author[bot]`, diff touches only `tools/ci/selftest_closures.json`, 9 insertions). Under fix-review.md, steps 1 to 16 are therefore `selftest_absorb.py verify --repo-dir <checkout> --head <head40>`, and only `SELFTEST-ABSORB VERIFIED` is `merge`. At this head the command printed the line in the first line above and exited 1 (`ev/absorb_verify.txt`).

The cause is this seat's network, not the head's table. The `selftest-closures` artifacts exist and are not expired: run 47161865067 lists `selftest-closures` created 2026-12-03T18:47:44Z, and run 47146667544 lists it created 17:32:29Z. `gh run download` of that artifact is refused by the cloud seat's agent proxy on the Azure blob host (`ev/download_probe.txt`: `Forbidden (agent proxy: no rule or network setting allows this host)`), so `absorb()` finds no file and raises UNREADABLE. Re-dispatch this verify to a seat whose network reaches the Actions artifact blob storage; this seat has not judged the table against the artifacts either way.

## Evidence

- RESULT: `python3 -I tools/audit/seat/selftest_absorb.py verify --repo-dir . --head 5ecce031f583c1951efac1fa2d584a2ae5c040ed`: rc 1, VERIFY-REFUSED (UNREADABLE inside). Saved to ev/absorb_verify.txt.
- RESULT: `gh run download 47161865067 -n selftest-closures`: rc 1, proxy 403 on productionresultssa14.blob.core.windows.net. Saved to ev/download_probe.txt, signed query removed.
- RESULT: `git merge-tree --write-tree origin/main 5ecce031f583c1951efac1fa2d584a2ae5c040ed`: rc 0, tree 5bf665a30dfbe1a3cb2a7577320d29e379006d1d. It merges cleanly, and the base 3a4380aad689 is origin/main's tip, 0 behind.
- RESULT: `git diff $(git merge-base origin/main HEAD)...origin/main -- dev/governance/roles/` is empty, so the role contract is current.
- RESULT: CI `merge_train.py classify 5ecce031f583c1951efac1fa2d584a2ae5c040ed --pr 4059`: `WAIT 5ecce031f583c1951efac1fa2d584a2ae5c040ed pending: gate red: none` (rc 3, ev/classify.txt). I did not poll further because the verdict is blocked whatever CI concludes.
- RESULT: `tests / nightly-status` is red at the head. It is not in `merge_train.py owed-reds` (ev/owed_reds.txt), so it is owed no answer.
- RESULT: review_packet: carry_audit 0 items, figure_lint 1 resolved and 0 refused, no refusals. This is round 1.
