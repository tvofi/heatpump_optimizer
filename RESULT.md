DONE

# rca-three-hotfixes

**Decision: no countermeasure joins the round 13 gate groups.** The round 13 cutover to ruleset `23698884` already removes the path that let all three through. That removal has no roster group, so it needs an owner item.

Record, ready to land: `dev/audit/rca/r12-rca-three-hotfixes.md`. It is one record because the three share one process cause.

| hotfix | brought by | check that names it | at the head before the merge | state |
|---|---|---|---|---|
| #4993 | #4992 | `arch-score`, 94 s | still running; it failed 2 min 38 s after the merge | (c) |
| #4999 | #4997 | `doc_claims.py`, 233 s | no record of a run | (c) |
| #5003 | #4997 | `features.py`, 23 to 30 min | no record of a run | (c) |

**One family: yes.** Each defect was in its own branch, on a head that already contained the current `main`. Each head merged on a cloud receipt that did not name the check that fails, while GitHub's run was still in progress.

**#5003 was not a clash with #4966.** `features.py` fails the same 4 checks on the batch K branch before it took in M8's `main` and on the joined head. It fails none on `main` alone.

**Cost test.** `main` was red for 278 min, or 17.4 min for each of the 16 merges that were not hotfixes. Requiring `arch-score` and `doc_claims.py` in the receipt costs 3.9 min per merge and saves 2.4. Adding `features.py` costs about 30 min against 17.4. Both fail.

## Needs an answer

1. **The `R13-GATE-*` groups were not found.** They are not in `handoff/audit-r12-roster` at `6c71d03778`, in that ref's history, on `main`, or in 25 other refs checked. "Already prevented" therefore rests on `standing-merge.md` and the live ruleset, not on those groups. If they are elsewhere, check that one of them carries the removal of `agy_cloud_admin_merge.py`.
2. **If the cutover slips, the family stays open.** The receipt rules on `main` are unchanged since these merges.

## Limits

- The ruleset history is not readable here (403), so use of the admin merge path is inferred from `gate` not having passed.
- `entities.py` was not compared across the three trees: only the branch run finished (11 of 3491 failed). The joined figure, 5 of 3492, is from the CI log.
- Still red on `main` after #5003, and outside this job: `cycle_lane.py` `winter/1z/dhw`, one `entities.py` check and one recorded closure.
- The record was not run through the repository's gate or its file classification check.
