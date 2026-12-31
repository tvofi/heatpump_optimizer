COMPLETE: the records can be finished 6 minutes after #5033 merges; GitHub's run and the owner's approval come after that

# m4-rehearse

- **Records branch:** `handoff-wip/r12-m4-ready` at `683dda074a`. It is #5033's head `e8abc421c1`, the records `78159ae753`, the finder texts `40656e6acd` with the reviewed wording, and four commits of repairs. It differs from #5033 in 36 files. None is product code, a test or a tool; one is a workflow script, `audit-find.js`.
- **`finish.sh records`** takes 5 min 33 s, **`finish.sh tag`** 55 s (4 cores, nothing else running). The stamp's trial passes every rule but one: main has no green run yet.
- **`NOTES-v12.md`** is filled, with #5033 and #5031. One marked place is left, the number of the records pull request; `finish.sh tag` fills it.

## 1. What needs someone

1. **#5033 may go red on a CPU limit.** `sysid_estimator_frontier.py` (run by `tests/harness_headers.py`) took 373 CPU seconds on `e8abc421c1` and 276 on main, side by side on this box: 35 % more. The limit is 240. This box is over it on main too, so only GitHub's machine can say whether the batch passes. One run of each.
2. **The owner has to approve the records pull request.** The finder texts put code-owned policy in it: `.claude/workflows/audit-find.js`, four dimension briefs and `COMMON.md`; `OBJECTIVE.json` is code-owned as well. The body must say that it changes policy. The owner's words of 31 December behind it are in a commit message only: not in `RULINGS.md`, and I found no such record on #3394.
3. **Move three README lines into #5033, or accept a full run** (`readme-for-the-batch.patch`). README counts as product. With it the records run 7 test scripts and every product job, and their push to main is a full run. Without it they run 2 scripts and the push is light. The lines also correct #5033 itself: it enables the debug button, but its README still counts the button as disabled.
   - If #5033's own full run has to be the green one, the records must not merge before it ends: a new push to main cancels the run before it.
4. **Open the records pull request as a draft from the branch as soon as #5033 merges.** `finish.sh` needs its number: the stamp asks for a delivery row of the records merge itself, and this writes it in advance.
5. **Roster seat, before `finish.sh`,** which copies the roster as it stands:
   - the seven confirmed causes. Tried on a copy: 27 s, 0 lint errors, ledger 0;
   - section C of `TAG-LIST.md`, and the stages of the groups the two merges finish;
   - ten open groups with no word placing them in round 13 or in v12.0.0: LATE-REPAIRS, SEAM-solver-tank-credit, SIMPLIFY-P05, -P08, -P10, OWNER-BUG-CAUSE, OWNER-SETUP-TESTS, OWNER-STATELESS-DOCS, OWNER-ROUND-PLAYBOOK, CLOSEOUT-CLEANUP.

## 2. How to run it

In a full clone with `gh`, `finish.sh`, `NOTES-v12.md` and `objective-logs/` side by side:

    bash finish.sh records --late 5031:<merge> --batch 5033:<merge> --records <N> --push
    bash finish.sh tag     --late 5031:<merge> --batch 5033:<merge> --records <N>

- The first does section A of `TAG-LIST.md`: main in, delivery rows, roster with its citations turned to archive tags, state documents with the pointers kept, `HANDOVER.md`, objective record, lints, marked places, machine paths, push to the records branch.
- The second puts the notes on top of `RELEASE_NOTES.md` in a work folder, runs the stamp's trial, its claims rule and the ledger, and prints the stamp command. It stamps nothing. It ends with 1 until main's run is green.
- If main after #5033 is not the rehearsed tree, it says so and runs `entities.py`, `doc_claims.py` and the whole objective too: 25 to 36 minutes.

Tried against planted faults: a placeholder in the notes, one in a record, a machine path, a drifted rule file and a wrong merge were each named, and nothing was pushed.

## 3. What the rehearsal repaired

| Found | Done |
|---|---|
| `entities.py` was red on the joined batch `a924c3d201`: the reading kept for a minute was called `read` | already repaired in both newest heads |
| #5031 and the batch had repaired it under two names (`at`, `kept`) and conflicted in four files | reported; `e8abc421c1` takes `at`, and both merges are clean now |
| `finish.sh` passed over failing checks in silence, and refused valid merges | repaired, then tried with the planted faults |
| Archive names in `confirmed_by` satisfy the closeout but the ledger refuses them | only main's copy of the roster gets them; the roster branch keeps `probe/`. Lint and ledger pass |
| `state_docs.py --roster-file`, as `TAG-LIST.md` has it, loses the flow figures and names a wrong ref | `--roster-ref` instead |
| `HANDOVER.md`: its command lists 122 branches, not the ten | reworded |
| `R12-FRICTION-HEAD-MOVED.md` said that merge methods had solved it | says that its build is round 13's |
| The ruling "yes to all three" was a summary | in the words of comment 8241494719 on #3394 |

## 4. The release notes against the code

- **Savings:** the draft said that the month of the install shows no figure. In fact every month counted before v12.0.0 loses its figure (`ledger.py`, `old_basis`). Corrected.
- **55 °C notice:** it comes after a disinfection cycle has ended short, not from the setting alone. Corrected.
- **Pump control:** sensors read at most a minute before it acts.
- **Figure:** 37, 35 and 27 % less than v11.3.5 at -10, 2 and 7 °C, from the four-day table at `6f79c7c950`. Its limits: simulated, one price draw, one house, measured at `948da55b12`, before the last planner repairs. Four of the nine savings (20 and 12 % for an evenly warm tank, 36 and 30 % for tank in tank) rest on a v11.3.5 figure that the review scaled up from one day.
- **Not in the notes:** the notice `combi_store_direct_slab` is gone, and there is a new question whether the heater is on the power meter.
- The other sentences hold on this tree. "Exactly over each plan step" rests on the module's own description.

## 5. The checks of the records pull request

| Check on GitHub | Proven here? |
|---|---|
| `tests / fast`: `entities.py` | yes, over two runs, see below |
| `tests / fast`: `class_ratchet.py`, `doc_claims.py`, `md_tables.mjs`, `plan_view.py`, `card_drift.mjs` | yes, all 0 |
| `tests / fast`: `harness_headers.py` | 119 of 120; the CPU limit of section 1. Runs only because of README |
| `tests / briefs`, `governance / policy-docs` | the lints, budgets and rule sync: yes, `codeowners_gap.py --check` too |
| `governance / wave-script` | `check-wave-script.mjs`: yes. The agreement step: not run |
| `closures`, `closure-scope`, `mutation`, `env-matrix`, `arch-instrument`, `codeql`, `selftests` | not run here |
| `browser`, `typing`, `hassfest`, `validate`, `coverage` | not run here; they stand down if README is out |
| `pr-contract`, `budget-raise-gate`, `gate` | cannot be: they read the live body, reviews and runs |

`entities.py`, 3498 checks: in the practice clone 2 failed because its remote is a folder, not GitHub; in the real clone 1 failed because the handover names a practice merge that is not on the real main. Each passes in the other run. The practice run was one head earlier (`3f286166e3`).

## 6. The records against the truth

- The closing records, the ten round 13 branches, the delivery rows and the platform table hold. `scopes.json` covers all 159 modules.
- Objective record on the practice main: regret 0.0201 (0.0258 before), the window 178 merges (69 production). Operation, generality, product_green, first_pass and lead_time do not move. Seven terms still have no value.
- **Unbuilt, open carries:** R12-TEXT-comments-tests (84 ids) and R12-TEXT-tests-readme (3 ids) have neither branch nor commit.
- `closeout.py`'s dry plan now finds 51 bare citations, not 50; `finish.sh` finds them itself, so `retarget.sh` is not needed.

The red history of the commits was not read here. Nothing was merged, tagged or pushed to main.
