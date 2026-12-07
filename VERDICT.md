Fix review: merge 869c146a4ebdc888f8509efcb46567b4af2f4997

bus-nonce: a263f0fdef7760a6bf9c301bac2964e3

## Summary

Round 2, a delta review over the reviewed head 715bda27f17bb882734afdf6248a9a7a1118fb15, whose verdict was `merge` and listed no findings. `review_carry.py 715bda27f1 869c146a4e` prints `FRESH-REVIEW` because 5f3932b3b2 is not the automatic merge of its parents (ev/review-carry.txt). The delta is a merge of origin/main f119b8260f with one hand-resolved conflict in `tests/features_model.py`. The PR's own diff, `git diff $(merge-base)...head`, is the same 8 files as at the reviewed head. The ledger entries and `dev/programme/delivery/4125.md` are byte-identical. The only change in `tests/features_model.py` is one more blank line. The diff touches no `custom_components/` or `www/` line, so the scope does not widen, and neither `--kernels` nor the D12 matrix applies.

## Evidence

- RESULT resolution (ev/resolution-remerge-diff.txt): `git show --remerge-diff 5f3932b3b2` shows that the conflict was resolved by keeping both sides. This PR's CUSUM section goes first, then main's R11 D12 P2-G4 zone-emitter section. Only the conflict markers are removed and one blank line is added. Neither side loses a check. The second merge, 869c146a4e, has an empty remerge-diff.
- RESULT mutation proof at head (ev/mutants-head.txt, from my own driver ev/mut.sh): the NULL run of `tests/features_model.py` printed `ALL 73 ... PASSED` rc=0. That is round 1's 70 checks plus the zone-emitter checks main brought in. L228 CMP_BOUND: rc=1, 2 of 73 fail (the trip and release edges). L236 CMP_BOUND: rc=1, 1 fails (the release edge). L304 GUARD_OFF: rc=1, 1 fails (the untripped starvation check). L310 RETURN_DEL: rc=1, 1 fails (first sight at a zero-hour window). Each named check fails for the reason the body states. The drained pins still kill. L240 RETURN_DEL takes `tests/typing_ruler.py` from 12/12 to 1 of 12 FAILED. L112 GUARD_OFF takes `tests/debug_collect.py` from `ALL 194 ... PASSED` to rc=1.
- RESULT the tests-reverted control was taken at round 1 (merge base f6ac703681, all five mutants survived). `drift.py` is unchanged between the two heads, so that control carries.
- RESULT unpinned drift.py sites at head (ev/unpinned.txt): CMP_BOUND 0, GUARD_OFF 0, RETURN_DEL 0, CLAMP_DROP 0.
- RESULT vacuous probe (ev/vacuous-probe.txt): `VACUOUS-PROBE: PASS -- 0 changed production file(s); rule A 0, B 0, C 0`.
- RESULT `structure.py` printed `STRUCTURE RATCHET PASSED` (ev/structure.txt). The three-dot diff over `VERSION`, `manifest.json`, `RELEASE_NOTES.md` and `tests/golden/` is empty. Claim files are untouched.
- RESULT merge with main (ev/merge-tree.txt): `git merge-tree --write-tree origin/main 869c146a4e` rc=0 at origin/main a470a20d6e. The head is behind main and merges cleanly.
- RESULT CI (ev/classify.txt): `merge_train.py classify 869c146a4ebdc888f8509efcb46567b4af2f4997 --pr 4125` printed `GREEN 869c146a4ebdc888f8509efcb46567b4af2f4997 pending: none red: none` rc=0. The live check-runs list has 54 runs (ev/check-runs.txt). Its only failure is `tests / nightly-status`, which is not in the 22-name `owed-reds` set (ev/owed-reds.txt), so no `## Red checks` answer is owed and it blocks nothing.
- RESULT head: the PR API reads head 869c146a4ebdc888f8509efcb46567b4af2f4997 with mergeable_state `clean`, and the body's `## Head` names it.
- `review_packet.py` refused `head-ready` because its classify read used GraphQL (HTTP 403 in this session). I ran classify directly over REST, as above. The packet is in ev/review-packet.md.
- Note: body-wording: the body's `## Head` says 869c146a4e "merges ... 5f3932b3b2 and then merges origin/main f119b8260f". In the graph, 5f3932b3b2 is itself the merge of f119b8260f, which contains the hand resolution, and 869c146a4e merges 5f3932b3b2 into 715bda27f1. The paragraph that follows describes the resolution correctly. Carry: dismissed: paperwork on a merged-on-green test-only PR, no later stage reads it
- Finder's harness: none named. This is a mutation-pin group, and its harness is the mutation table's UNPINNED listing, re-run above.
- Forward-carry: none named in the body, and none owed.

## Findings

none
