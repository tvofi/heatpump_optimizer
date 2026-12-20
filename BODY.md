# record: round 11 objective record under decision 0018

Adds `dev/audit/yardstick/round11/OBJECTIVE.json`, round 11's objective record (orchestrator.md section 9; decision 0018 section 6), keyed as `dev/audit/yardstick/round10/OBJECTIVE.json` is (`_rule`, `round`, `window`, `roster`, `tree`, `terms`). Each of the 13 terms of `dev/audit/config/objective.json` holds either a `value` with the tracked command that printed it, or `no_read` with `would_read` and `builder`. No figure is carried over from round 10's record or from another seat. Window: v10.0.0 (13cbe48de4, 2026-11-15T05:22:47Z), round 10's closeout stamp, to origin/main b29766d502 (2026-12-20T07:36:57Z). Round 11 has no closeout stamp at that tip. Roster: origin/handoff/audit-r11-roster at b175b825ac. The record is INERT under `tests/closure.py`'s `dev/audit/` prefix, like round 10's record. Leaves no issue closed.

Repair: the record turned `check_scopes.py --self-test` red. The arm "and refused by name without the exclusion" expected the coverage refusal to name exactly `sorted(recs)`, and `recs = set(records(11))` held only the two files `--round 11` reads (round10/OBJECTIVE.json, round11/EVALUATION.json). With the exclusion's `dev/audit/yardstick/` glob removed, coverage also names this PR's round11/OBJECTIVE.json, which is the record `--round 12` reads, so the expected set no longer matched. The record is already classified: `scopes.json`'s `_coverage_excluded` glob `dev/audit/{rounds,yardstick}/**` covers it, and the arm "the round's records are covered once written" read True at 03d2eb44f7. The fix adds one statement, `recs |= {f for f in tree if f.startswith(YARDSTICK)}`, so `recs` also holds every tracked record under `dev/audit/yardstick/`. Main's `recs = set(records(11))` line and both arm lines are unchanged. The perturbation, removing the yardstick glob from the exclusion table, is unchanged too. The docstring and the comment above the arm now say "every record". Alternatives considered:
- Listing round11/OBJECTIVE.json in the arm hard-codes another round, and the arm breaks again at round 12's EVALUATION.json.
- Adding a second exclusion entry for the record changes no outcome. The record is already excluded, and the arm failed on its expected set, not on coverage.
- A separate expected list beside `recs` (c153f800b0, this branch's first repair commit) left an equivalent surviving mutant: `quiet=True` to `False` on the changed arm line. `quiet` only gates printing. The fix was narrowed to the single added statement.
- Widening `recs` on main's `records(11)` line (this branch's second commit) carried the `records(11)` constant into the diff. Its `11` to `12` swap survives because any round number satisfies the arm. The widening moved to its own line.

## Head

89753d6c3d08f8b50e0f22a257f4fa23a97e3a35 (tree 6ca62b08d5), descending from 03d2eb44f75ab4b2cebe2afee3f8f0ee1880f5fa. origin/main was d178aa90ce4ad9a666273a0e4bc2c5c486c63201 at 2026-12-20T11:54:03Z, and `git merge-tree --write-tree origin/main HEAD` reported no conflict. Every repair figure below was taken at 89753d6c3d, except the red read at 03d2eb44f7, which the text names. The record's own figures were measured at c3e4829c60 (tree e02e84f7ba), the first-parent child of b29766d502. The record has not changed since.

## Mutation proof

`python3 tools/audit/seat/mutant_run.py --list --diff 03d2eb44f75ab4b2cebe2afee3f8f0ee1880f5fa...HEAD` draws one mutant from the diff's code: `tools/audit/check_scopes.py:1329 STMT_DEL`, the added statement deleted. `python3 tools/audit/seat/mutant_run.py --probe --in-place --diff 03d2eb44f75ab4b2cebe2afee3f8f0ee1880f5fa...HEAD --mutant 'tools/audit/check_scopes.py:1329 STMT_DEL' --cmd 'python3 -I tools/audit/check_scopes.py --self-test --repo .'` printed:
`PROOF tools/audit/check_scopes.py:1329 STMT_DEL: killed by tools/audit/check_scopes.py, which the diff changed; green on the head and on an inert edit`
The probe was run in place: out of place, mutant_run's copy of the tree has no git index, and an earlier probe there printed `VACUOUS ... rule B` because the self-test exited 1 on the unedited copy.

Failing test first: at 03d2eb44f7, `python3 -I tools/audit/check_scopes.py --self-test --repo .` printed `yardstick records: covered=True, refused without the exclusion=False` and `SELF-TEST FAILED`, with every other arm True. At the head the probe's "green on the head" is the same command exiting 0.

## Null control

The arm still refuses a round record when its exclusion is removed. The control was a git copy of 89753d6c3d with the perturbation itself removed: `bare_y["_coverage_excluded"]` renamed to an unread key, so the yardstick glob stays in the exclusion table. In that copy, `python3 -I tools/audit/check_scopes.py --self-test --repo .` printed `yardstick records: covered=True, refused without the exclusion=False` and exited 1. So the arm reads False when coverage does not refuse the records, and reads True at the head only because coverage refuses each one by name.

For the record, each term's control is the field the term does not carry. Each of the 13 terms has exactly one of `value` or (`no_read`, `would_read`, `builder`): 7 values and 6 no-reads, checked by a key test over the written file. The key order equals round 10's record, and the term order equals `objective.json`'s `terms`. Both were checked by `python3 -c` comparisons that printed `True True`. A term whose enumerator printed `unread` is recorded as `no_read` with the printed line: `product_green` and `tokens_per_change`. A term whose enumerator refused its input is recorded the same way: `operation`.

## Figures

- arm read before and after: `python3 -I tools/audit/check_scopes.py --self-test --repo .` (at 03d2eb44f7 and at 89753d6c3d)
- self-test step selected for this diff: `python3 -I tools/ci/selftest_scope.py select --base $(git merge-base origin/main HEAD) --head HEAD` (prints `MODE: SCOPED`, with `run self-tests-outside-seat` among its run lines)
- regret value: `python3 tools/audit/regret_oracle.py grid --repo . --jobs 2`
- generality value: `python3 tools/audit/product_reads.py generality --ledger dev/audit/rounds/round11/product-reads/generality.tsv --repo . --jobs 1`
- generality denominator (beside): `python3 tools/audit/check_scopes.py --repo . --ref b29766d502 --population`
- operation no_read (the refusal): `python3 tools/audit/product_reads.py operation --ledger dev/audit/rounds/round11/product-reads/operation.tsv --repo . --jobs 1`
- first_pass: `python3 tools/audit/seat/flow_metrics.py --repo . --window 2026-11-15T05:22:47Z..2026-12-20T07:36:57Z --roster b175b825ac35ef0d0cc16c1a93a6f998ec698eff:dev/programme/rosters/wave-r11-groups.json --prefix R11-` and `python3 tools/audit/seat/review_strength.py --repo . --window r11=2026-11-15T05:22:47Z..2026-12-20T07:36:57Z --roster b175b825ac35ef0d0cc16c1a93a6f998ec698eff:dev/programme/rosters/wave-r11-groups.json`
- lead_time, closure_slip, unexamined values, and the product_green and tokens_per_change unread lines: `python3 tools/audit/seat/round_metrics.py report --dir <produced> --repo . --round 11`, after `round_metrics.py produce --dir <produced> --repo . --gh-repo tvofi/heatpump_optimizer --roster-ref b175b825ac35ef0d0cc16c1a93a6f998ec698eff`
- production merges in the window (beside injected and unexamined): `python3 tools/audit/machinery_ratchet.py --measure --repo . --head b29766d502 --window 633`
- merges in the window: `git rev-list --first-parent --merges --count v10.0.0..b29766d502`
- releases in the window: `git tag --contains v10.0.0 --merged b29766d502 -l 'v*' | grep -vx v10.0.0 | wc -l`
- roster groups: the length of `groups` in `git show b175b825ac35ef0d0cc16c1a93a6f998ec698eff:dev/programme/rosters/wave-r11-groups.json`

## Red checks

none

## Forward-carry

none

## Friction

- dev/governance/roles/orchestrator.md: cost: on three passes, `round_metrics.py produce` aborted on one run's job listing (`repos/tvofi/heatpump_optimizer/actions/runs/49470039378/jobs: HTTP 502 Server Error`, plus one connection reset). Because one run aborts the whole pass, `product_green` stays unread for the window: 16 of 38 concluded runs had no job listing. The record names this as its no_read. Carry: dismissed: recorded in the term's `builder` field of the record, which the round-12 evaluator reads
- dev/governance/rules/defect-root-cause.md: contradiction: the repair brief asked for a `## Red checks` line for `governance / instrument-self-tests` (red at 03d2eb44f7, run 50604403573). That name is not in the 22 names `python3 tools/audit/seat/merge_train.py owed-reds` printed, and the seat's terms answer only a red in that set, so `## Red checks` reads none. The red is repaired above, and the same self-test passes at the head. Carry: dismissed: the seat terms and the rule agree that an unowed red is not answered; the brief's request is recorded here for the orchestrator

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`
