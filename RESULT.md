Fix review: merge 47e660a4e134600764692d72d812a4c1d22dceee

Pull request 5036, round 1. Head re-read before publishing: unchanged. Base main d04c3bef186f3f4df0bc8d4eead12773a32b869c, which is the merge base, so the joined tree is the head's tree. The diff is data only: no code, claim file, VERSION, budget or fixture, so mutation, both-ends and drift steps have no object.

## 1. The two files

The diff names `wave-r12-groups.json` and `wave-r13-groups.json` alone. `git diff` against 4600f0adf5 (round 12) and e2c301b2585396294012c663edca99249f59fd44 (round 13) prints nothing. Both are still the tips of their roster branches.

## 2. Open work

Compared by script, with `roster_lib.pending_carries` as the rule for an open carry.

- Round 12: 234 groups (161 done, 37 refused, 36 unfinished). Round 13: 60 groups, 35 moved and 25 new. No group id is doubled.
- The unfinished group that did not move is R12-CLOSEOUT-CLEANUP (note 1). The 37 refused groups hold no issue, finding or carry.
- The 35 moved groups differ only in `after`, `resume.stage` and `gates_finders`. Brief, issues, fixes, findings, carries, next step and branch are equal. Pending carries in them: 263 before, 263 after.
- Finished round 12 groups still held 51 unmarked carries. All 51 stand in R13-INTAKE-R12-RESIDUE, each once, text equal to the source at the index it names.
- `carry_audit.py roster --open-issues` with the 99 open issues: 0 stranded, 0 unrouted. The same command on main today: 51 stranded.
- Every open issue but #3394, the record itself, is in a round 13 group's `issues` or `fixes`. #4932 is in two groups and 68 finding ids are in two groups; these doubles are copied from round 12, not made by the move.
- Between main and this head, 8 carries of round 12's roster gained a mark (6 implemented, 2 dismissed), none was removed; the 5 distinct commits those marks name are on main.

## 3. Edges

- No cycle, no self edge, no edge to a group outside the round 13 file.
- 505 edges dropped, equal to the list in `cutover.dropped_after`. They point at 115 groups, all `done` in round 12. For 114 the recorded commit is an ancestor of main. The other, R12-P3-REPLAN, is a plan revision with no commit recorded: its stage is the only evidence I have for it.
- Every direct edge between two moved groups is kept. Two orders that ran only through a finished group are gone: R12-TEXT-dev-docs behind R12-SEAM-solver-tank-credit, and R12-TEXT-tests-readme behind R12-NZONE-CONFIG-FLOW. The group between them is finished, so round 12 no longer enforced them either.
- All 35 moved groups and the 9 new product input groups wait for R13-ARCHITECT-PLAN. R13-HA-DEPS changes the integration's `manifest.json` and does not (note 2).
- R13-CLOSEOUT-CLEANUP reaches every group but itself and the stamp.

## 4. Tools

Run in two local clones, one whose main is this head and one whose main is d04c3bef18, with both roster branches present. None breaks.

| tool | main today | with 5036 |
|---|---|---|
| `roster_lib.py` newest roster, `round_ref` | round 12, its branch | round 13, its branch, no warning |
| `roster_lib.py --self-test` | 141 checks, 0 failed | same |
| `brief_lint.mjs` | rc 0 | rc 0 |
| `check-wave-script.mjs` | 339 passed | 339 passed |
| `carry_audit.py roster` | rc 1, 51 stranded | rc 0, 0 stranded |
| `carry_audit.py --self-test`, `check --body` | 468 checks, 0 failed; rc 0 | same |
| `plan_audit.py --self-test` | 115 checks, 0 failed | same |
| `stamp.py --self-test` | pass | pass |
| `stamp.next_version`, a patch / `--round-close 13` | 12.0.1 / refused | 12.0.1 / 13.0.0 |
| `replan.py --out` | refuses: round 12 is already stamped | rc 0, a plan |
| pr-contract's `intended` and `never` issue lists | | equal to main's |

`plan_audit.py`'s other commands need a round 13 PLAN.json, which does not exist yet; only its self-test ran. `replan.py --self-test` did not finish within my 100 s limit in either clone and is not claimed. `prepr.sh` was run as `--body-check` only, with PREPR_SKIP_CODE=1 and PREPR_SKIP_CLOSURES=1.

## 5. Body, data, checks

- The body names this head; its diff commands print what it says. `prepr.sh --body-check` in the clone at main d04c3bef18: rc 0 (body, carry, preflight, figures, privacy all ok), with `policy_lint.mjs` at 0 errors.
- No box path, e-mail address or session link in the round 13 file or in the lines added to round 12's. A word search for opinions of persons found none; I did not read every carry line by line.
- Checks at this head when read: `gate` red only because the sibling run 52949111142 was still being judged ("their gate decides"); `tests / closures` and `governance / env-matrix` still running. The merge waits for that run's `gate`. The red history of earlier heads was not read here.

## Non-blocking notes

- Note: carry-missing: R12-CLOSEOUT-CLEANUP is open in round 12 (`carries-open`) with one unmarked carry, and neither it nor the carry is in round 13. The carry says that only the closeout instrument was built and that the closeout itself was never run. The file's own comment declares the omission, and #4979 and #4980, which the carry names, are owned by R12-TEXT-verify-dev. What has no copy is the rest: the run is still owed, and the owner order of 25 December (at most 4 branches after the closeout, tips archived first), while R13-CLOSEOUT-CLEANUP's brief is only "Round 13's closeout." Once 5036 merges, tools that read the newest roster no longer show it. Append the carry and the order to that group on the roster branch. The control: `pending_carries` on round 12's roster returns 52 for the groups that did not move, 51 of them in the intake group.
  Carry: R13-CLOSEOUT-CLEANUP
- Note: edge-missing: R13-HA-DEPS is in progress, changes `custom_components/heatpump_optimizer/manifest.json` and has no edge to R13-ARCHITECT-PLAN. It is filed as an instrument group, not a product group, so the rule may not cover it; the planner should say so or add the edge.
  Carry: R13-ARCHITECT-PLAN
- Note: root-cause-unrecorded: `tests / nightly-status` is red at this head (setup-outcomes and slow failed last night) while the body's Red checks says `none`.
  Carry: dismissed: not a required check, and the nightly ran before this data-only diff
