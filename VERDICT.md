Fix review: blocked b349f7e13c5e2aeb04e563a4d9377764242b1f36 absorb-verify: SELFTEST-ABSORB VERIFY-REFUSED regeneration at 180261f94a32 absorbs nothing: SELFTEST-ABSORB UNREADABLE no selftest-closures artifact in run(s) 47197831965,47161865067,47146667544,47102857464,47069141878,47068466897,47062148143,47061288361,47060430494,47059413186,47058260882,47056302487

bus-nonce: 9ad24b56ad716801852788f3cabd4a00

## Block

This is the standing absorb PR (head `handoff/selftest-absorb`, diff only `tools/ci/selftest_closures.json`, +1 line), so steps 1 to 16 are `selftest_absorb.py verify --repo-dir <checkout> --head b349f7e13c5e2aeb04e563a4d9377764242b1f36` (fix-review.md). It printed the first line's VERIFY-REFUSED line, exit 1 (ev/absorb-verify.txt), so the contract's verdict is `blocked absorb-verify`.

The refusal is caused by this seat's environment; no defect in the PR's diff has been shown. The runs it names do carry a non-expired `selftest-closures` artifact (ev/artifact-check.txt: runs 47197831965 at 180261f94a32 and 47161865067 list it). This cloud seat cannot download it: the artifact zip redirects to `productionresultssa6.blob.core.windows.net`, which this seat's network proxy refuses ("Forbidden (agent proxy: no rule or network setting allows this host)", ev/artifact-download.txt). verify reads an artifact it cannot fetch as an absent one. To clear the block, re-dispatch this review to a seat that can reach the GitHub Actions artifact blob host (or allow that host in this environment's network policy) and re-run verify there.

## Evidence

- RESULT: selftest_absorb.py verify at b349f7e13c5e2aeb04e563a4d9377764242b1f36: VERIFY-REFUSED, exit 1 (ev/absorb-verify.txt).
- RESULT: artifact download of selftest-closures id 15774786987 (run 47197831965): proxy 403 on the blob host, 0-byte zip (ev/artifact-download.txt).
- RESULT: diff merge-base 180261f94a32...b349f7e13c5e2aeb04e563a4d9377764242b1f36 is 1 file, `tools/ci/selftest_closures.json` +1 (ev/diff.txt); merge-base equals origin/main.
- RESULT: `git merge-tree --write-tree origin/main b349f7e13c5e2aeb04e563a4d9377764242b1f36` exit 0, no conflict (ev/merge-tree.txt).
- RESULT: dev/governance/roles/ unchanged between the merge base and origin/main.
- CI: the last classify read `WAIT b349f7e13c5e2aeb04e563a4d9377764242b1f36 pending: gate red: none` (ev/classify.log). The poll stopped once verify had decided the verdict. The only red in the packet's digest is `tests / nightly-status`, which is not in the owed-reds set (ev/owed-reds.txt), so no answer is owed for it.
- Round: first review of this head.
