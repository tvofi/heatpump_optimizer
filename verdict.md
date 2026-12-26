Fix review: merge b747001e5b770c427128ad3aca2a1ecdce9a1e5d
pending-ci: gate

Delta review of 2dffeb3f..b747001e, one commit. The review of 2dffeb3f (`probe/pre-batch-f2-2dffeb3f-local`) carries for the rest.

## The delta

- `literal_clones.py` is byte for byte the file of the score tool's reviewed head 40ec1fc4. The three-line rule of c3b76bfd536 and its one test function, with its call, are gone; nothing else changes.
- The cause is confirmed by measurement. On the pinned tree, red-team case 58 moves `literal_clone_copies` 172 to 171 with the reverted rule, a gain, and 172 to 175 without it. With 40ec1fc4's tool the whole vector reads WORSENS and inadmissible, as recorded. So the failure on 662463de came from the join of the two changes and not from 40ec1fc4, whose verdict stands.
- The private-read and packed-parameter parts of c3b76bfd536 are untouched, and ABOUT.md never named the reverted rule.

## Findings

1. Round-12 finding D7-s1-06 (a literal copied inside a copied one through a keyword counts again) is open again with this head. The structure-counters item lists it as fixed. The body says under Head that it is held out, which is enough here, but the finding needs its owner until the repair lands.
   Carry: R12-SEAM-structure-counters-F
2. "No policy file changes" in the body is true of the diff only once #4924 is merged.
   Carry: dismissed: paperwork, and the body says this head is built on that merge

## Still owed before the merge

- tests/arch_score.py green at this head, or on a tree with the same score tool and test file. The run on 662463de does not cover it: it failed, and this head's footprint and layering readings differ from 40ec1fc4's.
  Carry: dismissed: a condition of the merge, not of the code
- tests/entities.py, the closures check and the `replay` comparison, as in the review of 2dffeb3f.
  Carry: dismissed: a condition of the merge, not of the code

## Not run

tests/arch_score.py as a whole, red-team cases 58b and 58c by themselves, and the rest of the gate.
