# update_pr.sh refuses a fixer handoff that fast-forwards the pull request (2026-12-09)

Kind: instrument fix, raised for round-end triage. A local overlay is running meanwhile.

## What happened
For #4190 (handoff r11-toolchain-freshness-p2-4190-red ea486cce) and #4189 (handoff r11-mutpin-optimizer-4189-red 8e61dd78), each cloud fixer committed straight on top of the PR head. update_pr.sh's `merge_or_conflict . $C` fast-forwarded to that commit, so the tip's author was the seat identity `hpo-fixer`. Line 147, `[ "$(git log -1 --format=%an)" = tvofi ] || { echo "author wrong"; exit 1; }`, then stopped the run. A handoff built on an older base gets a tvofi merge commit and passes; #4164's e16d1d6c is an example.

A second, separate failure came first: the worktrees under $S/pr/upd-* belong to the nested clone ~/heatpump_optimizer/heatpump_optimizer, which had not fetched the handoff refs, so the merge read "not something we can merge". update_pr fetches the handoff in the tools checkout (M) and then merges in a WT that reuses a worktree of a different repository (the RE=1 path).

## Proposal
1. In update_pr.sh, merge the code head with `--no-ff` under the tvofi identity ($G), so every applied handoff lands as a tvofi merge commit whatever its base. Alternatively, make line 147 check the committer of a tvofi merge, or accept the seat identity on a commit the handoff ref names.
2. When update_pr reuses WT, require WT's common git dir to equal M's. If it does not, remove and re-add the worktree from M, so the fetch and the merge read the same object store.

## Overlay in use
seats/standing-dispatch-20261209/upq3.sh exports GIT_CONFIG_COUNT=1 GIT_CONFIG_KEY_0=merge.ff GIT_CONFIG_VALUE_0=false with the tvofi author and committer, and fetches each handoff into the nested clone before update_pr runs.
