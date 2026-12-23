Fix review: merge 1a018aeb9389c4aa33a43a36e2c2d31bf37a5fe0

Third review: a delta from the block at 120c233c1e4ddbab4fd1356dc5e419c4e8c58c35. One commit, one file, `dev/governance/roles/proposal-triage.md`. pending-ci: gate.

The head was read on `handoff/r12-gov-policy-dedup`. When this was published the pull request still stood at 120c233c1e4ddbab4fd1356dc5e419c4e8c58c35, this commit's parent. The verdict holds for the pull request once this exact commit is pushed to it.

## Prior findings

1. Over its caps: resolved. `checkBudgets`, the comparison the full lint applies, returns 0 findings on this tree (2 on the blocked head). The file is 43 lines and 616 tokens, at both caps, and neither cap was raised.
2. The rule lost in the first round: still restored. The Machinery paragraph's old text is the merge base's word for word, followed by the one sentence that exempts the three instruments from the 20% bar only.

## What the trim removed

Every obligation is still there. The removed words are:

- Source tags: two dates with the owner's name, and "card L5".
- "(repair before refuse)": `root-cause.md` section 5, which the sentence still cites, gives the full order (delete, self-repair, narrow, a new refusal last).
- The `defect-root-cause.md` pointer after "induced work": that rule still defines the term, and the file is still cited in the paragraph above.
- "the round's proposals" is now "them", under "Once per round". `CLAUDE.md`'s row for this contract still says "the round's proposals".

## Checks

- `rules_sync.mjs --check` ok. The head merges cleanly with main.
- Not run: the full `policy_lint.mjs` (its budget comparison was run alone), `tests/entities.py`, the full gate.

## Notes

- Note: the file sits at zero headroom on both caps, so its next added sentence must be paid for in the file. Carry: dismissed: per-file caps have no band by design
- Note: policy, so the owner's approving review is owed at the merge. Carry: dismissed: the code-owner rule asks for it
