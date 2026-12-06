Fix review: merge 3094bcb702bfbead36cb2005231a2953eeae593f

bus-nonce: 3d80c983add089af0cbb4a41f10c5589

Round 3 is a delta review over the reviewed head bb63f4218f57e26c13414f6b3583c46d8e08bd1e, whose block was `mutation-vacuous: disposeanykey, conflictclear`. Both mutants are now killed. The delta is 20 added lines: three self-test rows in tools/audit/seat/cloud_relay.sh and two spec entries. No production line and nothing under custom_components/ or www/ moved, so the review was not widened and no D12 matrix is owed.

## Findings

- Follow-up: the round-2 block is resolved. `disposeanykey` and `conflictclear` are KILLED at this head, and so is a stricter reviewer variant, `disposeanytip`. That variant keeps the topic filter and drops the tip, and the new row kills it too: the refusal it leaves owed sits at another tip of the same topic. Carry: dismissed: resolved in this PR, no later stage owed
- Note: the body's Evidence calls the block it answers "the round-3 block's mutants", but the block was round 2's at bb63f4218f, and the body's own Base line says so. This is wording only; every figure checks. Carry: dismissed: paperwork wording, no code or test effect

## Evidence

- Head reviewed: 3094bcb702bfbead36cb2005231a2953eeae593f (ev/HEAD.txt), re-read through the REST API at verdict time and unchanged. Delta: ev/delta.diff (2 files, +20).
- RESULT CI: `merge_train.py classify 3094bcb702bfbead36cb2005231a2953eeae593f --pr 4099` printed `GREEN 3094bcb702bfbead36cb2005231a2953eeae593f pending: none red: none`, rc 0 (ev/classify.txt). There are no reds, so no `## Red checks` answer is owed. review_packet's head-ready refusal came from a GraphQL 403 on this host, not from the checks, and its digest is all success or skipped.
- RESULT merge-tree: `git merge-tree --write-tree origin/main 3094bcb702bfbead36cb2005231a2953eeae593f` rc 0. No conflict (ev/merge_tree.txt).
- RESULT reviewer mutants (ev/mutants_reviewer.txt, spec ev/reviewer_mutants3.json), `--cmd 'bash tools/audit/seat/cloud_relay.sh --self-test'` in a git-archive copy: SURVIVED NULL; KILLED disposeanykey, disposeanytip, conflictclear; rc 0.
- RESULT `bash tools/audit/seat/cloud_relay.sh --self-test`: `cloud_relay self-test: 571 checks, 0 failed`, rc 0, matching the body's 571 (568 at bb63f4218f plus the 3 rows added). The three new rows print ok (ev/cloud_relay_selftest.log).
- RESULT vacuous probe (proto/vacuous-probe): `VACUOUS-PROBE: PASS -- 0 changed production file(s); rule A 0, B 0, C 0` (ev/vacuous_probe.txt).
- RESULT carry_audit on the body: `CARRY-AUDIT: 2 finding item(s): 2 routed, 0 unrouted, 0 bad destination(s)`.
- The body's update_pr.sh figure (306 checks) is carried from round 2 on an unchanged file, and this delta touches no line that self-test reads.
