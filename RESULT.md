Fix review: request-changes 7b828bab1118c8b156f076648f1a4ec73e5d7751

Round 1, the bug-cause sentence. Read: the difference from its base e6bae18a88a236ef08bd2b391d5e840cd86543ac, one file, `fix-review.md`. Measure: the ruling of 2026-12-26, recording the cause of every bug.

## To change
1. **The move leaves out outside pull requests.** The sentence went from step 11 to the paragraph after step 18. The same file says an outside contributor's reviewer "runs steps 1 to 17 unchanged", so that reviewer is no longer asked for the cause, and our own class-O read does not ask either. At the base, in step 11, it was asked. The ruling says every bug, and `orchestrator.md` 9 owes `caused_by` for escapes. Put the new sentence at the end of step 11, where the old one stood; no line is added.
2. In the same edit, give the command its arguments; without `--files` or `--group` it refuses. Text: "**Every bug the fix closes:** run `loop_ledger.py --propose-cause <base> <head> --files <its files>`; your verdict names the `caused_by` you confirm, or your correction and its `note`, never the fixer's." There is room: 2667 of 2775 tokens.

## Checked and sound
- The duty matches the instrument's page and `roster_lib.py`: the reviewer runs the command, confirms or corrects, a correction needs a `note`, never the fixer.
- Said once: the old sentence is gone, and no other contract gives the reviewer this duty.
- The six cuts are dates and issue numbers; each rule beside them stands unchanged, and no check reads them.
- RESULT policy_lint 0 errors in 58 files; --budgets: `fix-review.md` 139 of 140 lines; rules_sync --check, brief_lint and --pr-body pass.
- RESULT merges cleanly into main 33fe6194ce6a; beside #5797 (dce92da203c5) the conflicts are generated closure recordings only.
- Not read: red history (no token).

## Notes
- Note: BODY.md says "with the verdict grammar" and names the head; both change with point 1. Carry: R12-OWNER-BUG-CAUSE, this branch.
- Note: for a fix that only adds lines the command proposes nothing. dismissed: the reviewer then names the cause with a `note`, which the sentence and the instrument's page cover.
- Note: this branch stands on R13-POLICY-standin and lands after it. dismissed: BODY.md says so.

Docs: none owed.
