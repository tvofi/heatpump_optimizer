Fix review: blocked 21b15ccd13238630bd97901d2f10990994ae23ca copy-claimed: closure.py no-copies refuses plan_breach.ISSUES against tests/validate.py, and tests/features_surface.py conflicts with main
pending-ci: gate

Round 3 of this pull request, delta scope: c13ba7ea31 (verdict e1811d67) to 21b15ccd13. The delta is 03d67b1989, whose tree equals c13ba7ea31's, and one merge of main at 5edddfc24f. The heads of this ref, of the pull request branch and of main were re-read before publishing.

## Blocks

1. **`tests/closure.py no-copies` is red at this head.** `COPY-CLAIMED: tests/validate.py defines 'ISSUES', which is production's plan_breach.ISSUES`. This pull request adds the production name (`plan_breach.py:36`); `tests/validate.py:16` had its own list of that name already.
   It is the live failure of the required lane `tests / closures` at the pull request head e3bcf5b88e. It is not a product of this merge: it was red at c13ba7ea31 too, and the verdict there missed it, saying that no CI run existed and naming no run of this check.

   | tree | exit | refused symbols |
   |---|---|---|
   | this head | 1 | `ISSUES` |
   | c13ba7ea31 | 1 | `ISSUES` |
   | null: this head, production symbol renamed in `plan_breach.py` and `issues.py` | 0 | none |
   | null: 5edddfc24f, the merged main | 0 | none |
   | null: main 9e8d9ab5f8 | 0 | none |

   Class rule: the check itself, which lists every shared name in the tree. It returns this one seam and no other. Asked: rename either symbol (`features_surface.py` reads the production one as `_fb.ISSUES`), and `closure.py no-copies` exits 0.
   Carry: dismissed: repaired on this pull request

2. **The head conflicts with main 9e8d9ab5f8.** `git merge-tree --write-tree origin/main 21b15ccd13` exits 1 with one path, `tests/features_surface.py`. It is not a claim file. Main's #4480 section and this branch's D6-s6-01 sections were appended at the same place.
   A trial resolution that keeps both sides whole passes: `features_surface.py` 906 of 906 and `structure.py` pass on it. So the repair is that union, and nothing deeper. `no-copies` stays red on it, by item 1.
   Carry: dismissed: repaired on this pull request

## Verified

- The merge loses nothing of either parent. The automatic merge of the two parents differs from this head only in `tests/features_surface.py`, and there only by the three conflict markers and one blank line. Both sides are whole, the branch's first.
- The branch's own diff is line for line that of c13ba7ea31, except the budget rows.
- No budget is raised over either parent. `class_excess_loc`, `max_class_loc` and `module_excess_loc` each sit below both parents, and `structure.py` passes at the head.
- The prior block stays resolved. The earlier reviewer's `release_modes.py`, unchanged: off, comfort and boost go from 2 notices to 0; the null controls economy and auto read 0 as well.
- RESULT mutation, my own mutants under `tests/features_surface.py`, 904 of 904 at the head: the mode gate removed from `breach_of` fails 2, the `note_plan_breaches` call removed from `coordinator.py` fails 5, the room gaps dropped before `publish_causes` in `optimizer.py` fails 3.
- RESULT `env_drift.py --all` against 5edddfc24f: 57 scenarios, no unclaimed drift, no stale fixture.
- RESULT at the head, exit 0: `doc_claims.py`, `class_ratchet.py`, `typing_ruler.py`, `structure.py`, and `entities.py` with all 3291 checks passed.
- `VERSION`, the manifest, `RELEASE_NOTES.md` and `tests/golden` are untouched.
- Carries: the body's `## Friction` and `## Forward-carry` are both `none`. The two carries of the prior verdict are dismissals; the first is contradicted by the next note.

## Notes

- Note: ledger: the prior verdict left three `GUARD_OFF` guards (`async_set_mode`, `_file_lead_predictions`, `_predicted_next_room_temp`) to `mutation-autofix`. No such commit exists. `tests / mutation` is red at e3bcf5b88e on exactly those three as `ADDED UNPINNED`, and this head adds no row for them. The merge still waits for the pins. I did not drive the three mutants.
  Carry: dismissed: pinned on this pull request before merge
- Note: lost-bot-commit: the pull request branch is at e3bcf5b88e (`ci: re-record closures`), which was committed after this head and is not an ancestor of it. Pushing this head there is not a fast-forward, and dropping that commit returns `tests/closures_recorded/tests/entities.py.json` to `rc` 1, where main and the bot both record 0. The repaired head should contain e3bcf5b88e.
  Carry: dismissed: taken into the repaired head
- Note: root-cause-unanswered: `## Red checks` does not name `tests / closures`, and `pr-contract` is red for that. The cheaper detector exists: `closure.py no-copies` takes about 12 s here, and `prepr.sh` runs it, but `PREPR_SKIP_CODE=1` skips that step.
  Carry: dismissed: answered in the body of this pull request

## Not covered

No CI run exists at this head. I did not run `tests/features.py`, `tests/validate.py` or the full gate, and did not re-take the two finder harness figures of round 2, since the production lines they read did not move on the branch's side.
