Fix review: merge e6bae18a88a236ef08bd2b391d5e840cd86543ac

Round 2, R13-POLICY-standin. Read: the difference from the reviewed head 6a92c4e0f56064c64ffeeb1b47f57f51d0fcb2cd, and the builder's answer. Text only; nothing under custom_components/. The owner's approval is still owed.

## The six earlier points
1. Stand-in merges: resolved. `orchestrator.md` 11 permits them until `gate` reads a stand-in, with the lead checking that every relevant check was completed and every review and owner approval owed. That is the ruling of 2026-12-30 that replaced decision 1. `HANDOVER.md` names the same exception; BODY.md no longer asks.
2. P835 and P837: resolved. Both entries are back in RULINGS.md word for word and out of the archive; BODY.md says approved, not built.
3. macOS check on a local seat: resolved, `orchestrator.md` 5; the archive names section 5.
4. Code security in every outside review: resolved, `fix-review.md`, the outside bullet.
5. The two lost duties: resolved, `orchestrator.md` 1 and 9.
6. Data rule: resolved, `CLAUDE.md`; policy, RULINGS.md and the brief instruct.

The earlier notes meant for this pull request are met too: both lines of `cfr_exclusions.json`, three archive notes, the `Closes` line. The cuts that paid for the new words remove reasons, not duties.

## Measured at this head
- RESULT policy_lint 0 errors in 58 files; --budgets within every cap (`orchestrator.md` 4251 of 4251 tokens, `CLAUDE.md` 3608 of 3616, `fix-review.md` 139 of 140 lines); rules_sync --check, brief_lint and --pr-body pass.
- RESULT RULINGS.md holds 134 entries by my own count, limit 159: room for 25, as BODY.md says.
- RESULT merges cleanly into main 33fe6194ce6a. Beside #5797 (dce92da203c5) the only conflicts are generated closure recordings; `fix-review.md` is then 140 of 140 lines.
- Not run: the mutants, the finders' harnesses and the gate again (the difference touches no check); red history (no token).

## Notes
- Note: `HANDOVER.md`, Train, still says of a refusal "never landed another way", two sentences after the stand-in exception. The exception is the specific rule and wins, but the sentence should end "never landed another way but that one". Carry: R13-CLOSEOUT-CLEANUP
- Note: the ruling of 2026-12-30 also asks that a stand-in be properly scoped and have a valid proof; section 11 does not repeat it. dismissed: that entry stays in force in RULINGS.md, which binds the lead by section 0, and a second copy would state one rule twice.
- Note: section 11, Track B recovery, says "Never bypass `gate`". dismissed: it speaks of repairing a joined batch, not of a checked stand-in merge.
- Note: two archive notes say the `gate` rulings of 2026-12-30 supersede the `ciproxy` entries, while stand-ins still run until that gate exists. dismissed: the first reason given, that no tool on main reads them, holds alone.

Docs: none owed.
