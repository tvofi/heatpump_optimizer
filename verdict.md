Fix review: merge caae0c237afcb494f33e333465153ef1a6e18062
pending-ci: gate

This head is a0fafb8ac1c452fdc97aed30d98113869cb00ebe plus one commit of two lines in dev/audit/config/scopes.json: `tools/policy/*.md` in D6's universe and in seat s3. That is the repair the verdict `probe/pre-batch-tools2-a0fafb8a-local` blocked on. `check_scopes.py --ref` with this head's own table passes: every dimension ok, D6 455 files, s3 at 3424 of 4500, nothing unclassified.

What that verdict and the ones on 25e21cba and bf4db539 say carries over: the joins equal the automatic merge, no production file differs from batch F, and no budget is above main or batch F.

One correction of my last verdict: it said the box at bf4db539 ended before tests/arch_score.py ran. It did run there, under another step's name, and passed 654 of 654, as the body says.

## The body (f78354f8)

Read against the diff. The six items, the two retired survivor rows, the red wave-script step with its cause, and the reader `plan_phases.discover` left behind are named.

## Findings

None.

## Still owed before the merge

- tests/arch_score.py on a box at this head. The pass at bf4db539 does not cover it: batch F changes the score tool too (footprint.py and layering.py among five files), and the joined tool has not been run.
  Carry: dismissed: a condition of the merge, not of the code
- The closures check, and the owner's approving review for the code-owned files.
  Carry: dismissed: a condition of the merge, not of the code
- The wave-script step stays red until the merge, as the body explains; a merge past it is the coordinator's decision.
  Carry: dismissed: a condition of the merge, not of the code
