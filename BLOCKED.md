Question: the approved design (design.md at 7a9d662e73c0afce8f1f48a2d110b13504132ad0, section 7) starts R11-SEAM-docs from main only once R11-SEAM-product-text and R11-SEAM-combi-split merge, and both are still open at dispatch; start now from 2d6151ee6755 and merge main when they land, or re-dispatch after both merge?

Seat: fixer-r11-seam-docs, base 2d6151ee6755c3b477828f2bac966286e4f02a7f (= origin/main at the check).

Refusing rule: fixer.md step 17, "a group's architect note followed; a departure is raised, not made". design.md section 7: "Last group: starts from main once `R11-SEAM-product-text` and `R11-SEAM-combi-split` (README.md, tests/doc_claims.py) merge, then re-measures section 1."

Measured state (git merge-base --is-ancestor origin/handoff/<topic> origin/main, then GET pulls/<n>):

    handoff/r11-seam-combi-split   808f05d8a1  NOT-MERGED   PR #4014 open, mergeable_state=blocked, last comment "Fix review: merge 3d2f5634ec7b"
    handoff/r11-seam-product-text  a73b9ffda9  NOT-MERGED   PR #4104 open, mergeable_state=blocked, no review comment

Overlap with this group's files (git diff --stat merge-base...handoff/<topic>):

    combi-split:  README.md 6, docs/configuration.md 2, tests/doc_claims.py 2
    product-text: docs/configuration.md 18, docs/setup.md 2, tests/doc_claims.py 33, card JS 24 (carry 0's PNG re-take needs the card change on main)

No code was written; no handoff/r11-seam-docs ref is pushed.
