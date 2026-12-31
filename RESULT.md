COMPLETE: B1, N1-N17 and F1-F3 written; ready for the reviewer's second look

Records: `handoff-wip/r12-m4-ready` at `657c3e02656c05c8daec6e45888f8d3cd54dcdf4` (forward from `683dda074a`). This ref: `finish.sh`, `NOTES-v12.md`, `objective-logs/` (unchanged). No pull request, no comment. P1's product repair is not part of this job.

## What was written

| finding | what | where |
|---|---|---|
| B1 | layered entry: `combi_store`, 375 + 375 L. Loaded with `ThermalParameters.from_config`: `one_store` True (tank in tank variant too). Replay not run | `dev/audit/config/bundles.json` |
| N1 | ruling of 31 December, words as in `40656e6acd` | `dev/programme/RULINGS.md`, round scope |
| N2 | the proposed sentence above the first entry of 30 December; "yes to all three" entry says the quotes are the question's words (comment 8241494719) | `RULINGS.md` |
| N3 | "from this Mac" is `[...]` | `RULINGS.md` |
| N4, N5, N6 | dependency branches not ready; routing on #3394; 11 branches; `--repo .`; mockups; two full paths | `dev/programme/HANDOVER.md` |
| N7 | the reviewer's sections 3, 4, 6 and nested windows; also removed "existing early-red guard" from section 5 | `R12-FRICTION-CI-RED.md` |
| N8 | #3369 stays open (change merged 26 December, after all three readings) | `R12-FRICTION-CLOSEOUT.md` |
| N9 | `--scripts` (both places) | `R12-FRICTION-FIXER-MD.md` |
| N10 | step 3; latent gap sentence | `R12-FRICTION-HARNESS.md` |
| N11 | "142 of the 147 deltas contained a merge of `main`" | `R12-FRICTION-HEAD-MOVED.md` |
| N12 | "proposed: close #N (open)"; all seven issues read as open | five friction notes |
| N13 | one exit code `PRE-PR rc=0` (in `probe/ci-4997-00bcade9`); 8 hotfixes in 527 merges; 45 + 6; `bug-causes.json` covers 319; `strings.json` and six files | `r12-rca-three-hotfixes.md`, `R12-OWNER-BUG-CAUSE.md`, `closing-records.md` |
| N14 | the reviewer's "Do first"; savings bullet moved to "Changed behaviour" | `NOTES-v12.md` |
| N15 | all replacements; `[PART-NOTICE]` line for P1; cold days without v11.2.0 | `NOTES-v12.md` |
| N16 | "in a simulated house, over four days" | `NOTES-v12.md` |
| N17 | four sentences (two under changed, two under new) | `NOTES-v12.md` |
| parts | `--parts` takes `notice` | `finish.sh` |
| F1 | compares the rehearsed tree with main; `updated-for:` names main's tip | `finish.sh` |
| F2 | refuses `--records` naming late, batch or last | `finish.sh` |
| F3 | fails on `TBD`, `TODO`, `<PR number>` in added lines | `finish.sh` |

## Where the review was not exact

- N13: it says `bug-causes.json` covers 319 of the 370 "not the same bugs". The 319 ids it covers are exactly the 319 that `findings` lists; the note now says that.
- N14: the advice where the sensors should sit is not stated in any user text; the code only shows that a single sensor is read as hot water.

## Planted faults (practice remote in a folder, `origin` the real GitHub URL with its push disabled)

| fault | before | now |
|---|---|---|
| F1: unnamed later merge doubles the cooling rate | "is the rehearsed tree", `updated-for` = batch merge | "main differs ... in 1 file(s)", `updated-for` = main's tip (run with `QUICK=1`) |
| F2: `--records 5031` | (review: exit 0) | `REFUSE: --records names a product merge`, rc 2 |
| F3: bare `TBD`, `<PR number>` in `closing-records.md` | not seen | `FAILED: unbracketed placeholder(s)`, the line named |

`tag` was not run; its notes builder was run alone with `speed,readme,notice`, `speed,readme,hold,notice` and `none`: no mark left, the notice sentence in and out as asked.

## Checks on `657c3e0265`

`policy_lint.mjs`, `--budgets`, `brief_lint.mjs`, `rules_sync.mjs --check`, `doc_claims.py` (493), `entities.py` (3498): all rc 0, with the real origin.

## Item 4, the rehearsal's two reds

Neither run shows "no github remote on origin". The clean rehearsal (`--last`, full, 27 min) had every check green but `entities.py`, 4 of 3498: the `updated-for` ancestor check, `structure.py`'s `recorded_at` not on `origin/main`, and two mutation-table checks that run it. Those come from planted merges that are not on the real `origin/main`. With the throwaway clone's `origin/main` ref set to the practice main: 3498 of 3498. So the real run needs the product merges on `main` as merge commits, which is its order anyway. Nothing was pushed by `finish.sh`.

## Seat

`seat_comms.sh loop` exited twice with `lock stuck`; the heartbeat came from `wait_for.sh` afterwards.
