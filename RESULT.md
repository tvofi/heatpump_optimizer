Fix done: e6bae18a88a236ef08bd2b391d5e840cd86543ac

R13-POLICY-standin, round 2, three commits on 6a92c4e0f5 (fast-forward), base 4989674191b5, branch handoff-wip/r13-policy-standin. Answers the review at probe/pre-t-review-r13-policy-standin (e369c2348516). Nothing under custom_components/ changes and no cap is raised.

## The six points
1. Stand-in merges: the review's sentence is in `orchestrator.md` 11, and `HANDOVER.md` (Train) names the lead's checked stand-in merge. BODY.md states the ruling; the question to the owner is gone. The tools still refuse by themselves.
2. The P835 and P837 ruling of 2026-12-22 and its correction are back in `RULINGS.md`, word for word, under their old heading, and out of the archive. BODY.md says the early return is approved, not built, and still owed by #3656.
3. macOS: `orchestrator.md` 5 sends a check that needs macOS to a local seat; the archive note names section 5.
4. `fix-review.md`: "Every review of an outside pull request takes extra care on code security." opens the outside bullet, on the same line (139 of 140 lines; 140 with #5797).
5. `orchestrator.md` has "know what ran and what output falsifies it" (section 1) and "measure from a fixed baseline (lower bound)" (section 9).
6. `CLAUDE.md`: the data rule names issues, pull requests, comments and the code; the policy, `RULINGS.md` and the brief instruct.

Paid by cutting reasons, not duties. `orchestrator.md`: why delegation is independence, why a bare scratch name is harmful, why a live lease stands, the three roles behind section 14's first rule. `CLAUDE.md`: how far an issue propagates. Each is in BODY.md, old beside new.

Decision 0012 now points to `D14.md`, the live stop rule. The limit of 10 medium faults itself arrives with R13-SEVERITY-TEXT.

Beyond the six, the review's notes marked "this pull request": two lines of `cfr_exclusions.json`, three archive notes, and the `Closes` line for the nine issues in BODY.md.

## Checks at this head
- Scoped gate rc 0: entities.py, doc_claims.py, class_ratchet.py, layout.py, harness_headers.py, closure.py selftest, claims.
- policy_lint 0 errors in 58 files, 340 pins; its mutants rc 0; --budgets within every cap (`orchestrator.md` 4251 of 4251 tokens, `CLAUDE.md` 3608 of 3616); rules_sync, brief_lint, agreement (0 divergent, 0 refused), structure, layout guard.
- prepr scoped rc 0, its log says the code steps and closures were skipped; no red predicted. Body contract 0 errors; red history not read here.
- Planted faults: `RULINGS.md` holds 134, passes with 25 more, is refused at 26. A dead path and a "lapsed" head are refused in each of the 14 decisions in force, ignored in the other 4.
- Finders' harnesses, base to here: differing mandates 3 to 0, restated 3 to 0, dead paths 32 to 4 (each beside its commit), lapsed decision 1 to 0, false red claim 1 to 0, contracts without the data rule 14 to 0, gaps 14 to 4 (the last two counted by the finder's own patterns in a script, its GitHub inputs not read). Differing mandates reads 0 because the quoted strings are gone; it does not see point 1.
- Reds met on the way, both repaired: the layout guard, then the citation pin, on one line of `orchestrator.md`. That line stands as on main.

- field_coverage.mjs rc 0 (blind 0, refused 0).

## For the one who opens it
- R13-SEVERITY-TEXT (a964df2d1536) conflicts with this branch in `COMMON.md`; whichever lands second needs a merge by hand, and that file has no token room there (1715 of 1715). Carry: R13-SEVERITY-TEXT
- #5797 (dce92da203c5) merges cleanly off the generated closure files, whose driver resolves them; the merged tree passes policy_lint and every cap.
- `RULINGS.md` has room for 25 entries; the first review counted about 25 owed, so the next stamp may leave none. Carry: R13-CLOSEOUT-CLEANUP
- Policy text: the owner's approval is needed before the merge.
