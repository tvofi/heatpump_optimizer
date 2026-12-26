Records the cause of every bug. A roster group now holds a row per bug (finding id or issue) with found_by, owned_by, the blame-proposed cause and the confirmed cause. `loop_ledger.py --propose-cause` reads the cause from the fix's changed lines, `roster_edit.py set-bug`/`set-bugs` write rows, and from round 12 `--require-recorded` refuses a close while a verified or weakened bug of the verdict register has no whole row. Built by the owner's order, an exception to the instrument freeze.

## Head

0445b7ff4aa7c3fc9e1357309b0dcae9b82a3e78

## Mutation proof

- Note requirement in roster_lib.bug_why replaced by False: self-test FAIL "NULL: a planted cause blame did not propose is refused without a note".
- Missing-row refusal in loop_ledger.bug_refusal skipped: self-test FAIL "NULL: a deleted bug row reddens, naming it".

## Null control

The unmodified tree holds no per-bug record: `--require-recorded` passes a roster with no cause for any finding.

## Figures

Backfill data is dev/audit/rounds/round12/bug-causes.json (320 rows). The round 12 injected line, whole and per dimension, comes from `python3 -I tools/audit/seat/loop_ledger.py --dir <roster dir with the backfill applied> --register <REGISTER-r12.json from plan/r12>`; it read: injected 42 of 371 (confirmed 0, proposed-unconfirmed 42, unread 329). Every proposal is unconfirmed, so the close refuses until a reviewer or root-cause seat confirms.

Per dimension (proposed of bugs): D0 1/6, D3 3/25, D5 4/9, D9 10/16, D13 11/13, D14 12/48, every other dimension 0. The unread ids are listed by the same command.

Write command (roster writes belong to the roster seat):
`python3 tools/audit/seat/roster_edit.py set-bugs ALL @dev/audit/rounds/round12/bug-causes.json --roster-ref handoff/audit-r12-roster --roster-path dev/programme/rosters/wave-r12-groups.json --worktree <dir> --push` (dry run without --push passed the brief lint).

Limits:
- 51 owed register ids sit in no round 12 roster group, so no row can be written for them; each reddens the close.
- A fix of several bugs proposes only when one pull request holds every changed line.
- A group with no merged pull request on main reads unread.
- "Verified bug" means verdict verified or weakened with stop_rule_class bug; register rows with no class are counted apart.
- Backfill found_by and owned_by are the register's finder dimension.
- Escapes with a root-cause record: #4867's row carries the blame proposal (#4821) although the record names the producing #4331 and #4359, so it is left unconfirmed; #4922 (R12-no-plan-held-back, which names #1754) has no roster group and blame holds no majority, so it has no row.

## Red checks

none

## Forward-carry

dev/governance/roles/fix-review.md does not yet ask the reviewer to confirm the cause; a seat duty is owner-approved policy, so it is not edited here; it is for the orchestrator to route on the round 12 roster (R12-CLOSEOUT-CLEANUP is the candidate). Carry: dismissed: owner approves a seat duty first

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
