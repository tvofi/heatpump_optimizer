Fix review: blocked 50fb5520ef79024ee176194ed618c190716d9165 absorb-verify: SELFTEST-ABSORB VERIFY-REFUSED regeneration at 3fe682eb2839 absorbs nothing: SELFTEST-ABSORB UNREADABLE no selftest-closures artifact in run(s) 48637373482,48501815461,48432464983

bus-nonce: 1dcbe086bc179d7bf60ca5de1d612596

## Block

PR #4234 is the standing absorb PR (head ref `handoff/selftest-absorb`, author `hpo-author[bot]`, diff touches only `tools/ci/selftest_closures.json`), so fix-review.md's absorb clause governs: steps 1 to 16 are `selftest_absorb.py verify --repo-dir <checkout> --head <head40>`, and only `SELFTEST-ABSORB VERIFIED` is `merge`. At this head it printed the line in the first line above, rc 1 (ev/absorb_verify.txt).

This seat could not run the verification, so the block says nothing about the table's content. The REST artifact listing shows a non-expired `selftest-closures` artifact in each of the three runs (ev/artifacts_listing.txt). The download failed because this cloud seat's agent proxy refused the artifact blob hosts `productionresultssa{0,4,5}.blob.core.windows.net` (HTTP 403, connect_rejected). `selftest_absorb.py` reports that refusal as "no selftest-closures artifact". A seat whose network can reach GitHub's artifact storage, or the orchestrator's machine, should re-run the same command; at `SELFTEST-ABSORB VERIFIED` the head earns `merge`.

## Findings

- Follow-up: `selftest_absorb.py verify` reports an artifact download refused by the network as `UNREADABLE no selftest-closures artifact`, although the artifacts are listed and unexpired. The message names the wrong cause, so a cloud reviewer cannot tell a network refusal from a missing artifact without a separate listing. Carry: dismissed: instrument wording seen once in this seat; the block above routes the re-run to a seat with artifact access

## Evidence

- Review scope: full, first round (packet: no --reviewed-head). Role-contract drift check `git diff $(merge-base)...origin/main -- dev/governance/roles/` is empty.
- Three-dot diff: `tools/ci/selftest_closures.json` only, +20/-3 (ev/diff_stat.txt). No VERSION, manifest or notes heading touched.
- `git merge-tree --write-tree origin/main <head>` rc 0: merges cleanly (ev/merge_tree.txt).
- `merge_train.py classify <head> --pr 4234` prints `WAIT ... pending: gate red: none` (rc 3) (ev/classify.txt). CI was not waited out, because the block does not depend on it.
- review_packet refusals `head-ready`/`required-red` came from a GraphQL 403 inside classify --pr at render. The live classify above reads WAIT, not RED.
