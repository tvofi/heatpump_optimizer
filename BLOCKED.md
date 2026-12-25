# BLOCKED: R12-GOV-ledger-tools, at the body push only

Question: will main record `inherited_excess_loc` 810, or how shall this body be published?

- Code head, complete: `326e712f4ce452a5308a99227724ec0fd764050e` at `handoff/gov-ledger-tools`. `tools/pr/prepr.sh` with the body: rc=0 (scoped).
- Body, complete: `BODY.md` at `handoff-wip/gov-ledger-tools-body` 64e30417bb975ea9cdda782402c0f900bce32e74. `handoff-body/gov-ledger-tools` was not written.
- Refusal: `tools/audit/seat/body_push.sh` stops at the review packet, `structure: tests/structure.py refuses the head merged with main`.
- Cause, not this diff: `structure_at_merge` runs `tests/structure.py` on a `git archive` export. For `origin/main` 0e6d4a5b3d alone it gives the same refusal: `inherited_excess_loc 810 (budget 811, -1; not yet recorded)`, rc=2. In a checkout of the same commit the script exits 0, and so does the head merged with main. While main holds 811, any other branch's body push should meet it too.
- Not done, on purpose: the packet was not bypassed, and the row was not recorded here, because another pull request earned it.

Next step once main records 810, from a checkout of the code head after `git fetch origin main`:

    PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1 bash tools/audit/seat/body_push.sh gov-ledger-tools <BODY.md>

If the head no longer merges cleanly by then, or main touched the four files, the fixer contract's step 6 applies first.
