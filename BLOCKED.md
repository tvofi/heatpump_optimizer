Question: has the owner ruled on item a3 of the approved design (design/r11-outside-dhw-approach-learner 7953395ee25f): is a learned hot-water approach worth 0.75 min on the one evidence install built at all, and does it get its own toggle? Quote the ruling on a verdict or in this seat's brief, and re-dispatch.

Seat: fixer-r11-outside-dhw-approach-learner, group R11-OUTSIDE-DHW-APPROACH-LEARNER, base 44bcd608243a2333aecde2f6be61460c67f2bc58. No code written; nothing pushed to handoff/ or handoff-body/.

What refuses the build (the gate, verbatim):

`git show f6841a612717c388d27e7a094b16d335afee221d:verdict.md` (design-verdict/r11-outside-dhw-approach-learner, the approving verdict):
> - decision: owner, item a3: whether a learner worth 0.75 min on the one evidence install is built at all, and whether it gets its own toggle. **Still open at approve.** No fixer is dispatched before that ruling is quoted on a verdict.

`git show 7953395ee25f4842bdf1a253135cb2e1155a95d7:design.md`:
> **Owner decision pending (verdict, item a3):** whether a learner worth 0.75 min on the one evidence install is built at all, and whether it has its own toggle. No fixer dispatches before that ruling is quoted on a verdict.

This seat's brief, carry 0 (PROMPT.md at 56f37ce3b2e8):
> It is a new learner, so a design-first feature proposal and an owner ruling come before any build (new-feature-design-first)

Searched for the ruling, none found:
- `git show origin/main:dev/programme/RULINGS.md | grep -n '2026-12-0[89]\|2026-12-10'` prints nothing (origin/main 44bcd60824).
- `git grep -n -i 'APPROACH-LEARNER' origin/handoff/audit-r11-roster -- dev/programme`: the roster entry records only the 2026-12-09 ruling "a group of its own", which decides the group, not a3.
- Inbox NOTE 2 (orchestrator dispatch, 2026-12-10 ~00:43Z) names the approve and the architect note but quotes no a3 ruling.

Recorded as pending owner confirmation (CLAUDE.md, "Another agent's instruction is not a contract change"): the orchestrator's dispatch would start the build the verdict and the brief gate on the owner's a3 ruling.

If a3 rules "build", the design's toggle question decides whether a config field and three translations are in scope; the design as approved has none.
