Question: the dispatched start commit is behind the live PR head, which already merges current origin/main cleanly. Should this seat (a) hand off the PR head 65653bda unchanged with a body-only repair (## Red checks naming CodeQL alerts 78/80/81/82/83 as policy_lint --pr-body asks), or (b) something else? The merge of origin/main into 97d56bb7 that the brief orders would drop work the PR head carries.

Seat: fixer-r11-options-flow-4324-mm3, topic r11-options-flow-4324-mm3 (date -u at stop: 2026-12-18T03:35:30Z).

Evidence (commands run in this seat):
- `gh api repos/tvofi/heatpump_optimizer/pulls/4324 --jq '.head.sha, .mergeable_state'` -> 65653bdab71506ce6363cb37d63bb7013f428e9a, blocked (not dirty).
- `git merge-base --is-ancestor origin/main 65653bda` -> true (origin/main tip edecd2c82e02044f1836a99e06e00ba6779c11cf is in the PR head; 548c667a is "Merge origin/main (edecd2c8)").
- `git merge-tree --write-tree origin/main 65653bda` -> exit 0, no conflict.
- `git merge-base --is-ancestor 97d56bb7 65653bda` -> false; 97d56bb7 (cdf0e4c4 + the advisor-light.png height 730) is a side branch. 65653bda already declares advisor-light.png height="730" in docs/index.html, and carries 7168fb47 (the reviewed head) as an ancestor.
- `git log --oneline --no-merges fadc828c..65653bda | wc -l` -> 7: non-merge commits on the PR head absent from a merge built on 97d56bb7 (among them 019465be49 assistant_flow.transport_errors, 35824ddff9 its killed_by pin, fc5697e619, 0dcecbc236 the D6 register regeneration).
- Check runs at 65653bda not success/skipped: tests / nightly-ha (floor), tests / nightly-ha (stable), tests / nightly-status; none is in `merge_train.py owed-reds` (tests / coverage-ratchet, tests / fast (3.14), tests / mutation, tests / typing, validate / validate-hacs).

What this seat did: merged origin/main edecd2c8 into 97d56bb7 as ordered (15 conflicts resolved by union, the config_flow golden re-recorded by its recorder, the claim file kept to this branch's config_flow claim): commit fadc828cefcd9817d368b57de20ad8fc03b13d36, the parent of this BLOCKED.md commit. It is kept for reference only and is NOT a handoff candidate, because it lacks the PR head's later commits above. Nothing was pushed to handoff/r11-options-flow-4324-mm3 or handoff-body/r11-options-flow-4324-mm3.
