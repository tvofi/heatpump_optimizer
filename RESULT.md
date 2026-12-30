COMPLETE, with a condition: the records branch is ready and its checks pass, but it does not wait for the two product merges alone

# m4-one-branch

Branch: `handoff/r12-m4-joined` at `78159ae753`, on main `dfbf802919`. No pull request, no integration code, card, test or roster edit.
Read first: `TAG-LIST.md` (the ordered list with commands and minutes) and `retarget.sh` (the citations).

## What needs someone

1. **The round cannot close yet.** `closeout.py --apply` refuses for 13 groups at roster `073e388475`: LATE-REPAIRS, ONE-ENGINE, OWNER-BUG-CAUSE, OWNER-COMBI-LAYERED, OWNER-MERGE-METHODS, OWNER-ROUND-PLAYBOOK, OWNER-SETUP-TESTS, OWNER-STATELESS-DOCS, SEAM-actuation-feedback-P2, SEAM-solver-tank-credit, SIMPLIFY-P05, SIMPLIFY-P08, SIMPLIFY-P10.
2. **Six open issues have no home**: #4379, #4932, #4942, #4978, #4979, #4980.
3. **I took two files out of the branch.** `carry-3800.json` and `carry-4379.json` came with the lead's branch. `brief_lint` refuses them (both issues already have a roster group), and `tests/entities.py` failed on them too, so the merge would have been red. Their texts are in `carries/`; the roster seat has to place them (TAG-LIST, section C).
4. **The stamp accepts the release notes with their placeholders.** `[FIGURE]`, `[PR-BATCH]` and `[PR-LATE]` passed the trial. Someone must fill them by eye.
5. **Owner's word needed**:
   - the worse Flow rows in the matrix of SEAM-actuation-feedback-P2 (carry 3), marked "decision: owner" in the design;
   - policy text: a home for three rules and six standing rulings (OWNER-STATELESS-DOCS), and six gaps in the playbook.
6. **Lead's choice**: whether the finder reports and `JUDGE.json` land. Without them coverage, unexamined and closure_slip stay unread. The first commit of `JUDGE.json` dates the register, so landing it now makes closure_slip count from now.

## 1 and 2. The join

Both branches merged without a conflict. `R12-OWNER-BUG-CAUSE.md` is the rewritten version. I put back the counts of the first version that it had dropped, and added #4301, which that list had missed. The record of the three hotfixes is in, unchanged. The missing delivery row of #5030 is in.

**The note on the bug causes is recorded with one difference.** The 19 rows checked by hand were new proposals per bug, not the rows as filled. Of the 7 that held, the filled row names the same cause once and another one six times. The record says so.

## 3. The M4 rows

All in `dev/audit/rounds/round12/closing-records.md`, but for the merge figures.

| Row | Outcome |
|---|---|
| Wording of #4932 | nothing owed: the sentence with 135 minutes is nowhere, and the landed record states both bases |
| M32 asked again | recorded: it stays. Without it the bill rises 0.28 % on the mean of 14 rows and 2.40 % on the worst. From the audit's figures, four draws, not measured again |
| Texts of #4972 | nothing owed for 25 of 26 findings; `D6-s10-01` quotes no sentence, so it cannot be decided. The ten issues on the list were not read one by one |
| Merge figures after 28 December | section F5 of `merge-methods-study.md`: 49 landings, 39 work pull requests, 14 of them repairs of main; no push run of main succeeded |
| What each platform loads | table written |
| Two dry walks | done by two haiku seats: the same nine steps for round 13 and round 20; six gaps |

Carried to round 13: the six playbook gaps; the round-number check on policy pages, which is unbuilt; the policy homes.
Left to others: `repairs.py` 18acf7e6 and `boost.py` 78bb1ce3 (mutation pins, late repairs); all rows of OWNER-BUG-CAUSE; #4942 and #4932's repair.

## 4. The objective record

It holds 13 terms, each with a value and the command that printed it, or with what would read it and who builds that. `objective_r12.py` (at `f573b95b99`) makes it. I ran it again at main `dfbf802919`.

- **Six have a value now**: regret 0.0258, operation 4 of 1,022, generality 3 of 28,671, product_green 18 of 28, first_pass 0.878 and 0.871, lead_time 57.5 h and 93.9 h. All six can move with the two product merges, so the run is repeated after them.
- **Seven have none**: escapes, unowned, injected, coverage, unexamined, closure_slip, tokens_per_change. The tag alone gives none of them a value.

The gap that `check_scopes.py --round 13` named for round 12's record is gone. One is left: round 13's own evaluation is not written.

## 5. The citations

50 branches, not 49, at today's main; one of them, `handoff/r12-evaluation`, in 32 places. `retarget.sh` has one line for each. On copies of main's roster and of the newest one it left none bare, and both files still parse. None of the 50 archive tags exists yet; `closeout.py` makes them.

## 6. What waits for the tag

`TAG-LIST.md`. Regenerating the four state documents overwrites hand edits; the list says what to keep. `state_docs.py` needs `--pr-state` where only REST works.

## Checks

| Check | rc | Last line or result |
|---|---|---|
| `tests/entities.py` | 0 | at `c310b487d1`; the only commit after it changes the text of one record |
| `tests/doc_claims.py` | 0 | the same head |
| `brief_lint.mjs` | 0 | was 1 with the two carry files |
| `policy_lint.mjs`, and `--budgets` | 0, 0 | `FIXTURE ok: 98 error(s) hold 329 pins across 12 check classes` |
| `rules_sync.mjs --check` | 0 | `RULES-SYNC ok` |
| `env_drift.py --claims-only origin/main` | 0 | `claims hygiene: origin/main ok` |
| `check_scopes.py --round 13` | 1 | `round13/EVALUATION.json is not in the tree` |
| `closeout.py`, dry | 0 | in-main BLOCKED (the 50 citations only), refs ok, local ok, issues BLOCKED (six); 792 tags, 792 deletes, 9810 branches kept |
| `stamp.py --round-close 12 --dry-run` on main | 2 | rule 2: main's product run is red |
| the same with the notes, `--no-flush --allow-red --allow-rowless` | 0 | `dry run: ... nothing written` |

9810 branches kept means that this run does not reach the order of at most four branches.

The red history was not read here. Not run: the scoped gate, `stamp.py` rule 7, any `--apply`.
