Fix review: merge 6c98f7fffce842223d55e8aac53283ab78d2f732
pending-ci: gate

Body 225e0f037e2dae9383e5e9104d8488582cc31378 (names that head), merge base fa4cebecc8. Round 1. Three files, records only.

## The three things asked for

| Check | Result |
|---|---|
| No ruling's words changed | Holds. The 130 non-blank lines cut from `dev/programme/RULINGS.md` are the archive's 130 lines, same text and same order. Nothing was lost, and the only new text is headings and the pointers. |
| Everything that left has a home | Holds. All of it is in `dev/archive/rulings-spent-2026-12.md`, listed in `dev/archive/README.md` and pointed to from the closing section. What still binds is also stated elsewhere, see the table below. |
| The body's carry table | Holds on every row, with the two inexact reasons in notes 3 and 4. |

| Row | What was found |
|---|---|
| Plan revision 4 | Decision 0018 names R11-READS-RESIDUE as builder. Carry 182 is on R11-SEAM-learners with this ruling quoted (note 4). |
| Money design questions | `tests/features.py` has the pins, "not reproduced at main, pinned", citing the ruling. D5-s3-01 is on R11-SEAM-kernel-layering. That group and R11-SEAM-money are done. |
| Four rulings | #3723 merged (8fa10e00ce). `const_modules_over_50` is 4 and `MODULE_LOC_LIMIT` is 2000. R11-CARRY-DRAWMAP and R10-DRAW-MAP-EVIDENCE are done. |
| DX0 carry 1 | #3739 merged (e893cd3d1e). |
| Instrument-triage phase | `dev/audit/README.md` phase 12b states the timing, the Fable seat, the reviewed plan and the resulting groups. |
| #3708 D1/D2 | Merged (6d7d52709f). The part that still binds, delivery rows only, is stated in `governance.yml` and `nightly.yml` and pinned in `tests/entities.py`. |
| Round-11 issue filing | #3723 merged (note 3). |
| Drain order, second entry | The verbatim entry of the same date and time, which stays, says all of it. |
| Superseded section | Every home its "Moved to policy" list names exists. |

The six permanent rulings R12-CLASS-CLOSE-GOV names (seven line numbers) are all still in the file, word for word.

## Notes

1. Note: carry-stale: R12-CLASS-CLOSE-GOV finds its six rulings by line number in the old file: 38, 186, 208, 287, 338, 388, 414. After this merge they are at 38, 153, 175, 251, 302, 352, 378, and the old numbers point at other rulings. Update that carry when this merges, best by quoting each entry's first words. The body says the entries are untouched but not that their numbers move.
   Carry: R12-CLASS-CLOSE-GOV
2. Note: wording: the archive opens "Nothing here is in force", but its "Moved to policy" list names rules that are in force, in the policy files it points to. Three entries in `RULINGS.md` (the raise-under-mandate rule, L7 and L8, P11) say "see Superseded" and so lead a reader to that sentence. "In force only where a policy file states it" would be exact.
   Carry: R12-OWNER-STATELESS-DOCS-P2-MOVES
3. Note: body: "the groups carry their issue numbers" is too wide. In the round-11 roster 64 of 157 groups have an issue number. The entry is spent all the same, since #3723 has landed.
   Carry: dismissed: the round is closed and the entry stays spent
4. Note: open-carry: carry 182 (the heat-ask dither and closed-loop planner harness), which the plan entry kept in round 11, reads "is not built" in main's round-11 roster, and a text search of the round-12 roster found no home for it. The group's #3933 has merged; whether it built the harness was not checked. This was so before the change and does not depend on it.
   Carry: R12-CLOSEOUT-CLEANUP

## What was run

- Pass at the head: `policy_lint.mjs`, `brief_lint.mjs`, `layout.py`, `rules_sync.mjs --check`, and the body lint with 0 errors.
- The new file is classified: `dev/archive/` is on `tests/closure.py`'s `INERT` list and in `tests/layout.json`.
- `git merge-tree`: no conflict with `origin/main` 5b44b10d95, nor with `handoff/r12-stateless-moves` 19889418b7, which also edits `dev/archive/README.md`.
- No live file cites `RULINGS.md` by line number. `D11.md`'s count command still works, as the closing heading stays.
- Combination matrix and plant comparison: no row applies, no product file is touched. `VERSION`, notes, budgets, goldens and claim files are untouched.
- No mutation proof is owed: there is no code.

Not run or not read here: `tests/entities.py` (this box has no Home Assistant package) and the gate, both left to CI; the red history of the range; `carry_audit.py`, since this handoff came with no review packet. The line comparison is this reviewer's own.

RESULT: merge; all three checks hold, four notes.
