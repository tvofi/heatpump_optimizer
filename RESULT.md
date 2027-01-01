Fix done: 6a92c4e0f56064c64ffeeb1b47f57f51d0fcb2cd

R13-POLICY-standin, one commit on main 4989674191, branch handoff-wip/r13-policy-standin. Body, title and every changed sentence, old beside new: BODY.md, TITLE.txt.

- All nine findings are met and no cap is raised: every per-file cap holds, paid by cuts. Nothing under custom_components/ changes; architecture score dS +0.0000.
- Finders' harnesses, base to here: differing mandates 3 to 0, restated 3 to 0, contracts without the data rule 14 to 0, governance gaps 14 to 4, dead paths in decisions 32 to 4 (each beside its commit), lapsed decision 1 to 0, false red claim 1 to 0. Group size and score target read flat by design.
- New checks in policy_lint.mjs: a decision in force may cite no dead path and its status must agree with its head; RULINGS.md may hold no more than 159 entries (177 before, 132 now).
- Seven carries: six written or settled. P902 asks nothing of this group; its one item belongs to R13-LEAD-exam.
- Checks at the head: entities.py 3533 passed, the other three scripts of the scoped gate, lint, mutants, agreement, structure, layout, and prepr scoped rc 0. BODY.md names which ran one sentence earlier.

## Question for the owner
The ruling of 30 December lets a stand-in test carry a merge until the new gate is built. The merge tools on main refuse that already, and the text now says so. Is the refusal what you want until `gate` can read a stand-in? The ruling itself is left in RULINGS.md. Carry: R13-GATE-test-box

## Not met
- #3656, #4978, #4979 and #4980 (friction counts a bot keeps) have no disposition: the window was not read again, to spare the shared quota, and #3656 needs a ruling on an early return at a red check. Carry: #3656
- #4625 and #4735 can close: the four guards are pinned, and all twelve members of the roll-up are closed. This seat writes nothing on GitHub.

## For the one who opens it
- #5797 changes fix-review.md, standing-merge.md, HANDOVER.md, governance.yml and cloud_dispatch.py too, on other lines. fix-review.md then holds 140 lines, its cap. The two heads merge without a conflict.
- Policy text: the owner's approval is needed before the merge.
