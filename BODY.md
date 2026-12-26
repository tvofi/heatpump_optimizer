Records the cause of every bug. A roster group holds a row per bug (finding id or issue) with found_by, owned_by, the blame-proposed cause and the confirmed cause. `loop_ledger.py --propose-cause` reads a cause from the changed lines of the bug's own files, `--backfill` prints a round's rows, `roster_edit.py set-bug`/`set-bugs` write them, and from round 12 `--require-recorded` refuses a close while a verified or weakened bug of the round's register has no whole row. Built by the owner's order, an exception to the instrument freeze.

## Head

202f187b323526914196ce4e3b62a8c036929e1b

## Mutation proof

- `PROOF tools/audit/seat/loop_ledger.py:307 LINE_REVERT: killed by tools/audit/seat/loop_ledger.py, which the diff changed; green on the head and on an inert edit`
- `PROOF tools/audit/seat/loop_ledger.py:785 STMT_DEL: killed by tools/audit/seat/loop_ledger.py, which the diff changed; green on the head and on an inert edit`
- `PROOF tools/audit/seat/roster_edit.py:1592 LINE_REVERT: killed by tools/audit/seat/roster_edit.py, which the diff changed; green on the head and on an inert edit`

The rest are added lines, mutated by hand. `python3 -I tools/audit/seat/loop_ledger.py --self-test` runs its `MUTANTS` table and fails on a survivor. The table holds a row for each rule that decides a proposal, an owed bug, a backfilled row, or `--propose-cause --group` sibling matching: own files, directory entries, generated copies, ledgers, a shared file, several bugs, whitespace in diff and in blame, a removed line that reads as a header, the strict majority, an unnamed later commit, the shallow refusal and its exit code, escapes of the target round, weakened bugs, batch merge siblings with different or null `resume.pr`, and non-PR batch merges. The rules in `roster_lib.bug_why`, each edit run against `roster_lib.py --self-test`:

- the confirmed cause compared with the candidates instead of `proposed.cause`: red, "bug: any other cause needs a note"
- the note requirement dropped: red, the same check
- a proposed cause outside its own candidates accepted: red, "bug: a proposed cause outside its own candidates is refused"
- a `handoff/` ref accepted as confirmer: red, "bug: a verdict, probe or review ref confirms"
- `..` segments allowed in `_CONFIRM`: red, the same check
- the root-cause file not required: red, "bug: rca: names a record"

Of the review's eight added mutants, two no longer have a rule to mutate: `--unanimous` and the product-first choice are deleted.

## Null control

- Lines: the fix of #4924 read with R12-GOV-inherited-red's files gives 39 lines and no cause. The earlier reviewed head gave #1808 from one comment line in a file no such group owns.
- Batch merge: `--propose-cause 451b4804ef^1 451b4804ef --group R12-SEAM-plan-breach-surface` (`resume.pr` 4879 in `#4915`) returns `cause: null`, `lines: 0`, refusing on shared files (`another group of the same merge owns custom_components/heatpump_optimizer/coordinator.py, docs/configuration.md, tests/features.py; the lines cannot be told apart`); `466c209d7b` read 361 lines. A solo group on its own merge proposes normally (`#2` in self-test).
- Shallow: in a depth-60 clone the earlier reviewed head reads #4924 as #4919, on full history as #1808. This head exits 2 with no cause.
- Escapes: with the refs below, the close at round 12 names no `#` issue; the earlier reviewed head named the 24 issues of rounds 10 and 11.

## Figures

Measured with the roster at handoff/audit-r12-roster@e75b5f13d8094d5d2b3a01c07bddf268d2e8efd4, the register at plan/r12@f35866216b9a8532dc3d6e95ff0f1c2031cbe96d and main at bb113e71a625d0147772f1ef50977e09192b802e.

- Rows: 320, one with a proposal. `python3 -I tools/audit/seat/loop_ledger.py --roster-ref <roster> --register-ref <register> --tip <main> --backfill 12 --seed dev/audit/rounds/round12/bug-causes.json` prints dev/audit/rounds/round12/bug-causes.json byte for byte.
- With the rows applied to that roster: injected 1 of 371 (confirmed 0, proposed-unconfirmed 1, unread 370), every dimension 0. Command: `python3 -I tools/audit/seat/loop_ledger.py --dir <roster dir with the rows applied> --register <REGISTER-r12.json>`.
- The one proposal is #4867: 321 lines, cause #4821.
- Without the rows, `--roster-ref <roster> --register-ref <register> --round 12 --require-recorded` refuses 370 bugs, all register rows. The review counted 394 at the earlier head.
- At `202f187b323526914196ce4e3b62a8c036929e1b`: `loop_ledger.py --self-test` exits 0 (0 failed), `roster_lib.py --self-test` exits 0 (141 checks, 0 failed), `roster_edit.py --self-test` exits 0 (336 checks, 0 failed), `tests/structure.py` exits 0, `policy_lint.mjs tools/audit/seat/instruments/loop_ledger.py.md` exits 0, and `ref_privacy.py --check` exits 0 (0 refused).

Scoped gate: `tests/closure.py select` names tests/class_ratchet.py, tests/doc_claims.py, tests/entities.py, tests/plan_view.py and tests/card.mjs; each exits 0 at 5832275325a396893eee91da3d8f4b2f4f441f05. The head adds to that tree self-tests, `--propose-cause --group` merge-commit matching, and `_CONFIRM` `..` rejection; those five were left to the gate while the three tools' own self-tests and `tests/structure.py` pass at the head. The red history was not read here.

The rows for groups that fixed several findings, or whose files another group of the same merge owns, are unread because their lines cannot be told apart. A reviewer who can name one bug's files reads it with `--files`.

Write command (roster writes belong to the roster seat):
`python3 tools/audit/seat/roster_edit.py set-bugs ALL @dev/audit/rounds/round12/bug-causes.json --roster-ref handoff/audit-r12-roster --roster-path dev/programme/rosters/wave-r12-groups.json --worktree <dir> --push`

Limits:
- 51 owed register ids sit in no round 12 roster group, so no row can be written for them; each reddens the close.
- `proposed` is taken as written. No check reads it again from the fix; the guide tells the confirmer to run the command.
- A changed file missing from every group's `files` list is not read, and a sharing the lists do not show is not seen.
- A group that landed in several pull requests is read at the merge its roster entry records.
- Code a refactor moved is blamed to the move.
- #4867's proposal differs from its root-cause record, which names #4331 and #4359, so it is left unconfirmed.
- Backfilled found_by and owned_by are the register's finder dimension.

## Red checks

none

## Forward-carry

dev/governance/roles/fix-review.md does not yet ask the reviewer to confirm the cause; a seat duty is owner-approved policy, so it is not edited here. Carry: dismissed: owner approves a seat duty first

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
