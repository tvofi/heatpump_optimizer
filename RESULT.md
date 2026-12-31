COMPLETE

Fix review: merge 657c3e02656c05c8daec6e45888f8d3cd54dcdf4

# review-records-v12-2

Second round, the delta only: `683dda074a..657c3e0265`, 11 files, all records and one harness input. Main is `3e0d92eee2`. Nothing blocks. The delta answers B1 and N1 to N13; eight notes below, of which H1 and H2 should go in before the merge because the next session acts on those lines. `finish.sh` catches the three planted faults, with two remainders (S1, S2) to repair before it is run for real; it is not part of the pull request.

The harnesses are mine. One helper did text searches; what rests on it alone is marked "helper".

## 1. The first review's findings

| finding | answered | how read |
|---|---|---|
| B1 | yes | through `described_install_to_config` and `ThermalParameters.from_config` on the merged tree: `one_store` True, 375 + 375 L. The two other entries with the retired key (`issue-3225`, `issue-4001`) are no remnant: the product's own migration leaves both as separate tanks too, so the replay builds what such an installation gets |
| N1 | yes | words equal the message of `40656e6acd`, which is in the branch |
| N2 | yes, see R1 | file |
| N3 | yes | file |
| N4 | yes when written, out of date since: H1 | both branches and the third review read |
| N5 | the private places are gone; the sentence put there is not true: H2 | #3394 |
| N6 | yes | the 11 branches stand at the SHAs named; the scopes command runs and fails for the reason given; `codeowners_gap.py --check` runs, 0 stale |
| N7 | yes, see C1 | file; readings of 24 and 25 December are on #3656 |
| N8 | yes, see C2 | file |
| N9 | yes | `mutation_table.py` has `--scripts`, no `--driver` |
| N10 | yes, see C3 | `fixer.md` step 3 has the null control |
| N11 | yes | the source record says "142 of the 147 deltas contain a merge of `main`" |
| N12 | yes | all seven issues are open |
| N13 | yes, see C4 | counted again: 370 = 319 + 45 + 6; the receipt's one code is `PRE-PR rc=0`; #4972 changed `strings.json` and six translation files |
| N14 to N17 | yes, see T1 | `NOTES-v12.md` |
| F1, F2, F3 | the planted faults are caught; remainders S1, S2 | section 4 |
| P1 | in the candidate `f2d7113d32`: `combi_store_direct_slab` is in the tuple of `setup_history.py`, with a test | diff |

**Where the repair calls the review inexact, the repair is right both times.**
- N13: the ids of `bug-causes.json` that are owed bugs are exactly the 319 that the groups' `findings` list. "Not the same bugs" was wrong, or at best read as "not all of them".
- N14: no user text says where a sensor should be mounted (helper), and `store_probes` only gives the roles: with one sensor it is read as hot water, with two the buffer sensor is the lower part. The advice follows from the model and is stated nowhere. T1 words it that way.

## 2. Notes on the delta

No policy file is in the delta, and the ruling entries add no direction of their own. No opinion of a person, no machine path, no gendered pronoun (searched).

**Note: record: H1. `HANDOVER.md`, the dependency bullet is out of date.** `b1b9164b9228` got `Fix review: merge` two minutes after this commit (`probe/pre-t-review-r13-ha-deps-3`). `0774e1613628` was blocked there, and its branch has moved to `fb51262cbed2`, for which I found no verdict. Replacement:

    - **Post-`v12.0.0` dependency auto-merge**: `handoff-wip/r13-ha-deps-pr1` (`b1b9164b9228`) has its merge verdict (`probe/pre-t-review-r13-ha-deps-3`) and may be opened after the stamp. `handoff-wip/r13-ha-deps-pr2` was blocked at `0774e1613628` and needs a merge verdict at its present head first.

Carry: #3394

**Note: record: H2. `HANDOVER.md`, "Finder seat routing for round 13 is on #3394": it is not there.** The issue and all its comments were searched (helper), and the 46 comments since 29 December hold no "finder" at all (mine). The sentence came from the first review. Replacement, unless the routing is posted first:

    - **Finder seat routing for round 13** is not recorded yet; it goes on #3394 before the first finder is dispatched.

Carry: #3394

**Note: record: R1. `RULINGS.md`.** "This file holds the only copy" claims more than a search can show. And in the entry of the three decisions "yes to all three" now stands twice, on a line far over the file's width. Replacements:

    Said in the lead's session on 30 December; where no comment is named, no
    second copy was found.

and, from "all three\"." on:

    all three". The quoted passages are the question's words. The two older
      versions are main and 2ac50c3b08; the first merge was #5029 when this was
      asked, which closed unmerged; the big batch is #5033, and the sweep has 55
      cases since #5031.

Carry: #3394

**Note: record: C1. `R12-FRICTION-CI-RED.md`, section 5.** The two windows are nested, so they are one observation and not two, and section 4 now says that the cause of the fall is not established; `P = 0` cannot then carry the refusal. Replace the first bullet:

    - Observed recurrence: none in the longer of the two nested windows, which is one
      observation (`5 / 10 = 0.5` across the earlier 10 cycles).

and the last by "- The replayed early return was wrong in 11 of 14 returns (`dev/programme/triage/r12-friction-status.md`), so its cost is not repaid."
Carry: #3394

**Note: record: C2. `R12-FRICTION-CLOSEOUT.md` still counts nested windows as consecutive.** Sections 1 and 2 say "three consecutive windows below threshold 3"; all three run to `origin/main`. Put "three nested windows, each below threshold 3" in both, and drop "with two consecutive windows at `0`". In section 2 also drop "(carried from the pre-fix half of the rolling window)": every reading is older than the change.
Carry: #3394

**Note: record: C3. `R12-FRICTION-HARNESS.md`, section 2.** The lead sentence says three pull requests hit blocks, and item 2 of its list now says "not a recorded block". Replace the lead by "One cause of the recorded blocks, and one gap found beside them:".
Carry: #3394

**Note: record: C4. `r12-rca-three-hotfixes.md`.** 8 in 527 is right up to and including #5003 (counted again). December has gone on: 550 merges now, and #5022 is one more by its branch name. Put "By branch name, December up to #5003 has 8 red-`main` hotfixes in 527 merges, that one counted;".
Carry: #3394

**Note: notes: T1. `NOTES-v12.md`, third bullet of "Do first".** Replacement:

    - Combi tank owners: check your temperature sensors. The hot water sensor is read as the upper part of the tank and the buffer sensor as the lower part, so they should sit there. A single sensor is now read as the hot-water part.

Carry: #3394

## 3. The merge

`657c3e0265` merges into `3e0d92eee2` without a conflict. No file is changed on both sides, and the merged tree's difference to main has the same patch id as the branch's own, so nothing of main goes back. It also merges cleanly with `f2d7113d32`.

## 4. finish.sh

Clones with a practice remote: the real main, #5031 inside #5033, the real roster and records branch. Never `--push`.

| fault | result |
|---|---|
| F1: a later merge doubles the cooling rate | `main differs from the rehearsed tree in 16 file(s)`, `updated-for:` is the tip of main, the later merge gets its row; objective, `entities.py` and `doc_claims.py` were started and no old log was taken over. I ended the run there (16 min), so its exit code is not read |
| F2: `--records 5031`, and `--records 5033` | `REFUSE: --records names a product merge`, rc 2, nothing written |
| F3: bare `TBD` and `<PR number>` in `closing-records.md` (`QUICK=1`) | `FAILED: unbracketed placeholder(s)` with the line, rc 1; every other check that ran was ok |

**S1. The false pass of F1 is still open by way of `OBJ_REUSE=1`.** (read, not run; the repair's logic tried on its own) The last line of a good run says "run again with --push OBJ_REUSE=1". `objective_r12.py` line 99 then keeps every log that ends in rc 0, whatever main it was taken on. If main moves between the two runs, the old figures are recorded for the new main. Add before the line that starts `[ -n "${QUICK:-}" ] || r objective`:

    if [ -n "${OBJ_REUSE:-}" ] && [ -z "$same" ] && [ "$(cat "$OUT/objective.main" 2>/dev/null)" != "$(git rev-parse HEAD)" ]; then OBJ_REUSE=; fi
    git rev-parse HEAD > "$OUT/objective.main"

Carry: #3394

**S2. `--records` still takes any other merged number.** (run) With `--records 5028` it goes on and reports "and #5028's own", though that row is #5028's old one, and the records pull request gets none. The repair was tried: 5028 refused, 5040 goes on. The stamp should refuse later for the missing number (not run). Add after the fetch:

    [ $mode != records ] || ! git log --first-parent --format=%s "$MAIN" | grep -E "Merge pull request #$rec |\(#$rec\)$" > /dev/null || { echo "REFUSE: #$rec is merged already"; exit 2; }

Carry: #3394

**S3. A fresh clone lacks the objective script.** (run) `f573b95b99` is on `probe/pre-t-m4-objective` and `finish.sh` does not fetch it; without it the objective is not run. Add to the fetch line: `"+refs/heads/probe/pre-t-m4-objective:refs/remotes/$REMOTE/probe/pre-t-m4-objective"`.
Carry: #3394

With `f2d7113d32` as `--last`, the parts are `speed,readme,notice`: it holds those three and does not touch the disinfection hold.

## 5. Checks at the head

| check | rc | last line |
|---|---|---|
| `policy_lint.mjs` | 0 | `FIXTURE ok: 98 error(s) hold 329 pins across 12 check classes` |
| `policy_lint.mjs --budgets` | 0 | the note on the working band; no cap exceeded |
| `brief_lint.mjs` | 0 | `REPIN ok: a moved pin warns with its line and is re-pinned` |
| `rules_sync.mjs --check` | 0 | `RULES-SYNC ok` |
| `doc_claims.py` | 0 | `ALL 493 checks PASSED` |
| `entities.py` | 0 | `ALL 3498 ENTITY CHECKS PASSED` |
| `setup_outcomes.py`, reads `bundles.json`; on the merged tree | 0 | `SELF-TEST passed (88 arms)` |

Not read: the red history of the commits. Not run: the replay itself on the new entry, `finish.sh tag`, the CI times the first review left open. Mutation proof, claim files and golden fixtures do not apply.
