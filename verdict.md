Fix review: merge e27af03c614afeafd98aec02fe38c9a745801e41
pending-ci: gate

The outside reporter's batch with its third member. The change from f0fca11d (merge: `probe/pre-batch-outside-f0fca11d-local`, which stands for the first two members) is one merge commit that brings in 9a4a86d0, the combi tank help (merge: `probe/pre-combi-layered-p0-text-9a4a86d0-local`). This verdict is on the join.

## The join

- The lines added and removed since f0fca11d are exactly those of 9a4a86d0 against main: one help string in strings.json and six translations, one row of docs/configuration.md. There was no conflict and nothing was resolved by hand.
- strings.json and the six translations parse. Why-now's labels and learn-freeze's notice in the same files are untouched.
- The removed advice, averaging a top and a bottom probe, stands nowhere else.
- No code, option, default or golden file changes with it. The head merges with main without a conflict.

## The body

Read whole at 43e9b213204e. It names this head and the three members, and says that "this head" inside a part means that member's own head. The two sentences that contradicted the ruling on lead predictions are corrected. The combi part says what is measured and that nothing is measured between 7 K and 21 K. It holds no private word.

- Note: body-evidence: the combi member's review measured stores in that range too, and two tanks were better there. The sentence is careful, not wrong.
  Carry: dismissed: the claim is on the safe side

## Not run

No test script was run on this head. The whole scripts are left to its cloud boxes and the gate; the docs row and the strings need tests/doc_claims.py, tests/entities.py and tests/card.mjs.

A later commit with ledger pins moves the head and needs a delta reading.
