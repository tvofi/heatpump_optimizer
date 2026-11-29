Fix review: merge d1891e36f91c3fcc6bf98511cafa8031d3987bfc

bus-nonce: 98898358ab796de2232117ebf1f00f96
pending-ci: gate

## Scope

Round 2, delta review (fix-review.md step 12). Round 1 (probe/rev-3955-16f69a03, head 13a8ae4a444e785f3b77815f829a2f1e8d7e3a1a) blocked `introduced-red` on `pr_args.sh --pushers` refusing `session_yield.py`; every other round-1 result was recorded as standing. `review_carry.py 13a8ae4a44 d1891e36f9` prints FRESH-REVIEW (the branch's own commit 2228ca3c01 changes content), so this round is that delta: `git diff 13a8ae4a44 d1891e36f9` is one file, `tools/audit/seat/pr_args.sh`, +2/-1, one `PR_PUSHERS` `mention:` line for `tools/audit/seat/session_yield.py`. No `custom_components/` path in the delta, so the review does not widen. The role contracts are the same at the merge base and origin/main (the three-dot diff over `dev/governance/roles/` is empty).

Dispatch note: the brief (PROMPT.md at 3a5514d5ef) names the round-1 head and nonce. This seat ran on the head d1891e36f9 and nonce 98898358... that the scheduled dispatch line names, which is the PR's live head (`refs/pull/3955/head`).

## Evidence

- RESULT round-1 finding resolved: at the head, `bash tools/audit/seat/pr_args.sh --pushers` prints only `ok` lines and exits 0. At origin/main e041ac248e it also exits 0 (`ev/pushers-census.txt`).
- RESULT mutation (step 1): deleting the new `PR_PUSHERS` line in a detached worktree at the head gives `OPEN tools/audit/seat/session_yield.py: undispositioned -- it names a pusher; give it an entry in PR_PUSHERS`, rc=1. Restored, rc=0 (`ev/mutant.txt`). KILLED.
- RESULT entry's claim: `session_yield.py`'s only subprocess calls are `git ls-files` (line 128) and the self-test's throwaway-repo `git add -A` (line 395). Lines 261 and 263 match `git commit`/`git push` as transcript text, so the file runs no push, which is what its `mention:` disposition says.
- RESULT step 13: `git merge-tree --write-tree origin/main d1891e36f9` exits 0, tree d414b406e8 (`ev/merge-tree.txt`).
- RESULT step 5: the three-dot diff touches none of `VERSION`, `RELEASE_NOTES.md` or the manifest.
- RESULT round 1 carried (delta rule): the mutation table (23/23 killed), self-tests, null controls, figures and step 14 come from round 1's `ev/` and are not re-taken; the delta touches none of their inputs.
- Red checks: the body's `## Red checks` answers the round-1 red with its cheaper detector (`pr_args.sh --pushers`). That answers round 1's `root-cause-detectable` note.
- CI: see the classify line below (`ev/classify-log.txt`).
- CI: `merge_train.py classify d1891e36f91c3fcc6bf98511cafa8031d3987bfc --pr 3955` printed `WAIT d1891e36f91c3fcc6bf98511cafa8031d3987bfc pending: gate red: none` (rc 3) on every poll from 04:03:42 to 04:31:56 UTC. There is no red at this head, so the verdict carries `pending-ci: gate`.

## Notes

Note: stale-body: the body's `## Head` section still says `13a8ae4a44... is this PR's head, unchanged` and `The code head is 40bb2b683d`. Its first line correctly names d1891e36f9 merging code head 2228ca3c01. This is paperwork, and the PR touches no `custom_components/`.
