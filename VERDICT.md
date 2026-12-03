Fix review: blocked 7ff5a0ee897bd15200c83f019a0b978259f73b97 absorb-verify: SELFTEST-ABSORB VERIFY-REFUSED regeneration at e5428f39dc17 absorbs nothing: SELFTEST-ABSORB UNREADABLE no selftest-closures artifact in run(s) 47069141878,47068466897,47062148143,47061288361,47060430494,47059413186,47058260882,47056302487,47054962174

bus-nonce: 1134541b8f82ff3d2f5ef50e172e40dd

## Block

PR #4048 is the standing absorb PR: head ref `handoff/selftest-absorb`, author `hpo-author[bot]`, three-dot diff touching only `tools/ci/selftest_closures.json` (31+/8-). Under fix-review.md, steps 1 to 16 are `selftest_absorb.py verify --repo-dir . --head 7ff5a0ee897bd15200c83f019a0b978259f73b97`, and only `SELFTEST-ABSORB VERIFIED` is `merge`. Its line at this head:

    SELFTEST-ABSORB VERIFY-REFUSED regeneration at e5428f39dc17 absorbs nothing: SELFTEST-ABSORB UNREADABLE no selftest-closures artifact in run(s) 47069141878,47068466897,47062148143,47061288361,47060430494,47059413186,47058260882,47056302487,47054962174

The refusal is the seat's environment and not the table. The runs it names do carry a `selftest-closures` artifact (for example run 47069141878 lists artifact 15707418749, `expired: false`), but this cloud seat's network policy refuses the artifact host: `gh api .../actions/artifacts/15707418749/zip` is redirected to `productionresultssa8.blob.core.windows.net` and the agent proxy answers `Forbidden (agent proxy: no rule or network setting allows this host)`. `gh run download`, which verify calls, goes the same way. So verify could not regenerate the table, and nothing here confirms the diff. I did not work around the proxy and did not hand-verify the table, because the contract makes verify the whole review.

Re-dispatch to a seat that can reach Actions artifact storage, or run `selftest_absorb.py verify` at this head on the orchestrator's machine. A `SELFTEST-ABSORB VERIFIED` line there settles the PR.

## Evidence

- RESULT: selftest_absorb verify at 7ff5a0ee897bd15200c83f019a0b978259f73b97: VERIFY-REFUSED, rc=1 (ev/selftest_absorb_verify.txt).
- RESULT: artifact download refused by the agent proxy, signature redacted (ev/artifact_download_refusal.txt).
- RESULT: `git merge-tree --write-tree origin/main 7ff5a0ee897bd15200c83f019a0b978259f73b97` gives rc=0, tree 2e3010dac8396dc004dd4a8b57446de4544c3c00, so there is no conflict (ev/merge_tree.txt).
- RESULT: the head is current with main. The PR base and origin/main are both e5428f39dc17daf7366fedf150ba8c5c4e227a9c, and the head commit's subject names e5428f39dc17.
- RESULT: the role contract is current. `git diff merge-base...origin/main -- dev/governance/roles/` is empty.
- CI: the last classify was `WAIT 7ff5a0ee897bd15200c83f019a0b978259f73b97 pending: gate red: none` with rc=3 (ev/classify.txt). I stopped polling because the block does not depend on CI. In the packet digest, `tests / nightly-status` reads failure. It is not in the `merge_train.py owed-reds` set, so it is owed no answer.
- Round: first.
