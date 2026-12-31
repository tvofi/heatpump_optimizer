Fix done: e35d7973eee35effbc4091704addd801722c95fb

# fix-finder-scope-3

Code: `handoff-wip/r13-finder-scope-3` at the head above, one commit on 852f19fa4fd2cd1b9739bf3db48c7a2776de4b3b. No pull request, no comment.

## The blocker

The code the review asked for is unnecessary: a short report whose counts close is no longer refused or re-run, so nothing drops it.
Case (`check-wave-script.mjs`): D3-s1 reports short and any second dispatch returns nothing. It is dispatched once, `missing` is empty, its finding reaches intake, and the seat is open with what it left. Green. Putting the short refusal back turns it red.
A report refused for another reason (counts that do not close) is still dropped if its re-run returns nothing, as before this change.

## Items

- `open` is computed by the driver, as `{seat: [what it left]}`: rows not reached, carried items no owner examined, unfinished steps, ungated D3 survivors, deferred seats that did not report. `args.relaunch` is gone.
- `args.left` takes that shape and dispatches only the named seats. An unknown seat, a seat of no box here, or an empty list is refused.
- The one refusal: `closeout.py` (`round_open`) refuses `--apply` while `rotation.json` at main holds a step of the round not reached or unfinished, or records no such round.
- A, B, H: answered by the above. C: a step both closed and unfinished is refused, and so is universe 0 outside D15. D: each of the five has a case. E: this branch's copy of the ruling is removed. F: `round_metrics.py` reads a sweep ledger in round 12 only. G: `D15.md` says a round's lines are the bundles handed to it.
- Capacity: the one text that used 309 as a speed (the `BOXES` comment) now reads "about 45 slices of 309 sites per finder, box time not measured".

## Choices to check

- `args.left` requires `args.box`. It continues that box's evidence branch and replaces only the entries it ran.
- So a run that launched every box at once now writes the box branches too, when something is left or missing.
- The closing refusal starts at round 13. Round 12 was trimmed and is not held to it.
- A D15 round handed no bundle now reports universe 0 per step, where the prompt used to say "report every step unfinished".
- A short twin's ground goes into the ledger's `unfinished`, under the twin's id.
- A survivor the quiet window did not gate is listed under its seat. Running intake again gates it; relaunching the finder does not.

## Null control

A round where every seat reports whole: `open` is `{}`, no box evidence is written, no new dispatch, and no seat or intake prompt gains relaunch or open text. One always-present difference: the intake prompt now says to continue the register branch where origin already has it.

## Checks

On the head merged with `handoff-wip/r12-m4-ready` (db46806189b7c9aee82072e62ba317e05d62affb), no conflict, all rc 0: `entities.py` (3498), `rules_sync --check`, `policy_lint`, `policy_lint --budgets`, `fragments_sync --check`, `brief_lint`, `check-wave-script` (360 passed, 0 failed), `machinery_ratchet --self-test`, `check_scopes` and its self-test, `enumerate --self-test`, `structure.py`, `closeout.py --self-test` (83), `round_metrics.py --self-test` with mutants.
Mutation: 19 conditions removed one at a time each turn a check red (one first stayed green; its case was tightened).
No budget raised. No scope edit. `prepr.sh` was not run, and the red history was not read.
