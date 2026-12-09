Fix review: blocked 50bba18b4926cd9531ff33382c1e5af5cf261cdd mutation-vacuous: corpus_mirror.py:532 CALL_DEL and :531 CONST_SWAP, the failed-prune not_reached line, survive the self-test

bus-nonce: 2ced26397d738d71b784c379dfc94b99

## Block

The delta adds `Mirror.prune` (`tools/audit/seat/corpus_mirror.py:530-532`). The body states its failure path: "A failed prune is a not_reached line of the source." No self-test case drives a failed `git gc`. The stub's `git_fail` fails only a `fetch`, so the failure branch is never entered. The repository's driver reports two survivors at 50bba18b4926cd9531ff33382c1e5af5cf261cdd (ev/mutant_probe_survivors.txt), each run with `python3 tools/audit/seat/mutant_run.py --probe --diff $(git merge-base origin/main HEAD)...HEAD --timeout 300 --mutant '<m>' --cmd 'python3 -I tools/audit/seat/corpus_mirror.py --self-test --no-mutants'`:

- `SURVIVED tools/audit/seat/corpus_mirror.py:532 CALL_DEL: not killed, so no proof`. With the `self.missed(s, "the prune of ... failed ...")` call deleted, a failed prune is silent.
- `SURVIVED tools/audit/seat/corpus_mirror.py:531 CONST_SWAP: not killed, so no proof`. With `[0]` swapped to `[1]`, the check becomes `"" != 0`. Every successful prune then writes the failure line, and no case notices.

What would settle it: a case whose stub fails the `gc` call (for S2 and for the wiki), requiring exactly one `the prune of git failed` / `the prune of wiki.git failed` not_reached line, and none when the gc succeeds. Alternatively, a `survivor_triage` in the body for either line you judge to need no case.

## Findings

- Release-list failure wipes the kept assets: the delta's stale-asset drop (`corpus_mirror.py:567-572`) treats a failed release list as an empty one. Reproduced at the head with the in-tree Stub (ev/release_list_failure.txt, driver ev/relfail.py). Pass 1 keeps assets 900, 901 and 902. In pass 2 the `/releases` list answers 502. The pass returns rc 0, deletes every file under `corpus/assets/`, drops every kept answer, and records `release assets` as universe 0, examined 0, beside `releases page 1: error: HTTP 502`. At d6a361f9 the files were kept. The body says "one no longer listed is dropped", but an asset the pass could not list is not "no longer listed". Guarding the drop on a complete, error-free list (for example, the `releases` list `done` with no `missed` this pass) and adding a case for it would settle this. Carry: R11-DX0-MIRROR-CURRENT
- Residual: the hand mutant that moves the wiki `self.prune("S4", wiki)` out of its `else:` (prunes after a failed fetch too) survives (ev/own_mutants.txt). This reviewer reads it as near-equivalent, because a gc of an unchanged bare repository after a failed fetch removes nothing reachable. It is not part of the block. Carry: dismissed: near-equivalent mutant, gc after a failed fetch changes no reachable object

## Evidence

- RESULT: head 50bba18b4926cd9531ff33382c1e5af5cf261cdd was checked out detached in a fresh worktree, and the PR's live head reads the same (REST `pulls/4193`). `git diff $(merge-base)...origin/main -- dev/governance/roles/` is empty.
- RESULT: round 2, a delta review over d6a361f9ab2356a04e93a19b546ccde13b464ae8. The delta touches only `tools/audit/seat/corpus_mirror.py` and its instrument page, so there is no production delta and no widening.
- RESULT: previous findings. (1) `:577` wiki depth-1 is resolved: the table mutant `wiki depth one` is killed, and the case `current state S4 wiki` requires exactly one `--depth=1 ... +HEAD:refs/d18/wiki` fetch. (2) `:130` review-thread `body` is resolved: the `review-thread body` mutant is killed by `current state S3 nodes`. (3) `:634` manifest reset is resolved: the `scope manifest reset` mutant is killed by `scope manifest: ...`. Residual: the old main tips in `corpus/git` are resolved by the prune, whose `prune-not-now` hand mutant is killed by the stub cases and by `current state S2 real git`. Residual: deleted-release assets are resolved by the drop, killed (`stale-files-keep-listed-check-inverted`, ev/own_mutants.txt), but see the Findings item on a failed list.
- RESULT: `python3 -I tools/audit/seat/corpus_mirror.py --self-test` printed `corpus_mirror self-test: ok (with mutants)`, rc 0, with 91 `mutant killed` lines, 169 `ok` lines and 0 `FAIL` (ev/selftest.txt), matching the body's 91, 169 and 0.
- RESULT: `merge_train.py classify 50bba18b4926cd9531ff33382c1e5af5cf261cdd --pr 4193` printed `GREEN 50bba18b4926cd9531ff33382c1e5af5cf261cdd pending: none red: none` (ev/classify.txt). The packet's `tests / nightly-status` red is main's scheduled run, which is not in `owed-reds`, so it is owed no answer.
- RESULT: `git merge-tree --write-tree origin/main 50bba18b4926cd9531ff33382c1e5af5cf261cdd` returned rc 0, a clean merge (ev/merge_tree.txt).
- RESULT: the round's vacuous probe printed `VACUOUS-PROBE: PASS -- 0 changed production file(s); rule A 0, B 0, C 0` (ev/vacuous_probe.txt). It reads only `custom_components/`, so it says nothing about this tools-only diff. The survivors above come from the driver run.
- RESULT: the review packet's `head-ready` refusal came from its classify call over GraphQL, which this cloud seat cannot reach. The REST-based `classify` above read GREEN.
- RESULT: `VERSION`, the manifest version, `RELEASE_NOTES.md`, `tests/golden/` and both claim files are untouched in the three-dot diff.
- D12: no `custom_components/` or `www/` path is touched, so no D12 combination matrix is owed.
- Not re-derived: the live-run figures (95 s, 58 calls, at least 1279 calls at the base) need a live GitHub mirror run, which this seat did not run.
- Note: policy-approval: `dev/governance/dimensions/DX0.md` is policy and needs the owner's approving review at the head. That approval is not part of this verdict.
