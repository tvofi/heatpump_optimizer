Fix review: blocked a57e5e92706c39a611ed3983e3b7020db09e9929 absorb-verify: SELFTEST-ABSORB VERIFY-REFUSED regeneration at 12c3eaaad88b absorbs nothing: SELFTEST-ABSORB UNREADABLE no selftest-closures artifact in run(s) 48432464983

bus-nonce: e0ce7525f598f3017692311cfa826095

## Block

The head is `handoff/selftest-absorb` and it changes only `tools/ci/selftest_closures.json`. fix-review.md's standing-absorb clause therefore makes steps 1 to 16 equal to `selftest_absorb.py verify --repo-dir <checkout> --head a57e5e92706c39a611ed3983e3b7020db09e9929`. That command printed the line above and exited 1. It did not print `SELFTEST-ABSORB VERIFIED`, so the contract requires `blocked absorb-verify`.

The cause is this seat's network, not the head. The run's artifact listing (api.github.com) shows a `selftest-closures` artifact that has not expired (61584 bytes; ev/run_artifacts.txt). The agent proxy refused the download host, productionresultssa0.blob.core.windows.net:443, with connect_rejected HTTP 403, so `verify` read no artifact. A cloud seat cannot run this verify. A seat that can reach the artifact host should run it again at this head; that run decides the verdict.

## Evidence

- ev/absorb_verify.txt holds the verify command and its full output, rc=1.
- ev/run_artifacts.txt holds run 48432464983's artifact list, read over the REST API; selftest-closures is present and not expired.
- ev/diff_and_merge.txt: the three-dot diff touches tools/ci/selftest_closures.json only. git merge-tree --write-tree origin/main exits 0, so there is no conflict.
- CI at the head was still queued when read: merge_train.py classify printed WAIT with no gate red. review_packet.py could not read the live head because it uses GraphQL, which this session refuses (HTTP 403).
- Round: first.
