Loop-study cards L7 (kill criterion) and L8 (machinery-friction RCA per family at round end) in `defect-root-cause.md`, `root-cause.md` and `proposal-triage.md`; `loop_ledger.py` gains the hotfix-share read L7's second arm needs, which no instrument printed. R11-CARRY-LOOP-POLICY part 1, carries 0-4. L2, L4 and L5 are already in their policy files at the base (b8561131ab, R11-PRE-MACHINERY-LIMITER part 2) and are not rebuilt. Policy: merges on the owner's approving review or under mandate 6893738184 (scope all; cards O2: "its policy text is approved under the mandate if sound"; owner's card rulings of 2026-11-14 in `dev/programme/RULINGS.md`: "L7 kill criterion: Yes, at 0.8 spawn ratio or 15% hotfix share · L8 machinery rca timing: Once per family at round end").

Alternatives: a hotfix-share arm left with no enumerator lost (a rule claiming a read nothing prints); the share computed in `round_metrics.py` lost (`loop_ledger.py` already holds the weekly periods and `is_escape`, the predicate separating a product hotfix). The share's denominator is the roster's merged groups (`MERGED`: a done stage or `carries-open`), a group standing for its pull requests, and the week is the ledger's entry week, not the merge week.

Carries of this part, each card in its policy file:
- Carry 0 (L2, countermeasure rungs): on main at the base, `root-cause.md` section 5 and `proposal-triage.md`'s bar (b8561131ab); not rebuilt.
- Carry 1 (L4, induced work in the cost test): on main at the base, `defect-root-cause.md`'s cost test and `proposal-triage.md`'s bar (b8561131ab); not rebuilt.
- Carry 2 (L5, triage by instrument): on main at the base, `proposal-triage.md`'s **By instrument** paragraph (b8561131ab); not rebuilt.
- Carry 3 (L7, kill criterion): built here, `defect-root-cause.md` **Kill criterion**, with `root-cause.md` section 4 and `proposal-triage.md` pointing at it, and `loop_ledger.py`'s hotfix-share read.
- Carry 4 (L8, machinery RCA per family at round end): built here, `defect-root-cause.md` "What is owed" step 2 and `proposal-triage.md`'s **By instrument** paragraph.

## Head

`3bb4a36d0c308cde42165d47d2da674ab90e85e4` adds one commit to the previous head, containing only this PR's own row, `dev/programme/delivery/4017.md`. The authored code head is `accec25722901d0de2d69fd5add4af2e8b52bedc`.

`a6cc04d1fb25a2677a2a6e7f0a7fd69db0a11e78` merges origin/main `5b5d86ff38` into the authored code head `accec25722901d0de2d69fd5add4af2e8b52bedc` (an automatic merge by the orchestrator's script; any resolution inside the code head is described below).

accec25722901d0de2d69fd5add4af2e8b52bedc, merge base 95e30c6d40eca1cbfee7b30fc9dc1cf6340cc5fc (origin/main at measurement, `date -u` 2026-12-02).

## Mutation proof

- `hotfix_share`'s merged-stage predicate replaced by `True`: `mutant killed: merged stage (by 'hotfix share: only a merged group')`; its `not is_escape(g)` dropped: `mutant killed: machinery only (by 'hotfix share: a product hotfix')` (both in-file MUTANTS rows, `python3 -I tools/audit/seat/loop_ledger.py --self-test`, 0 failed).
- The read's return (`return out + [hotfix_share(groups)]` to `return out`) on a git-archive copy: `--self-test --no-mutants` exits non-zero at `NULL: hotfix share: no merged group reads none, never 0%` (IndexError, the read missing).
- The policy text is prose; its mutation is the replay under Null control.

## Null control

Replay of the loop study's cases through the new text (each card must change a recorded disposition):
- L7: `loop_ledger.py` at the base reads hotfix share 23% in 2026-W45 and 31% in 2026-W46, two consecutive weeks above 15%, so the criterion holds from W47: the machinery groups with an `rca` record entered in W47 (R11-HOTFIX-FIGURE-BLOCK-BASE, R11-HOTFIX-SELFTEST-FLAKE-ARMS, R11-HOTFIX-POLICY-DOCS-TIMEOUT, R11-RCA-SELFTEST-TABLE-DRIFT, the ledger's W47 owing list) would have recorded cause and state and built no countermeasure. Control: W44 (2%) alone trips nothing, and W47 (11%) clears it; the k arm reads `loop unread` in every week holding a countermeasure, so it trips nothing (an unread week counts for neither).
- L8: of round 10's 42 RCA groups (an `rca` record or `-RCA-` in the name), 38 are machinery (no `custom_components/` file) and were dispatched per event; under the new text they wait for one analysis per family at round end (R10-RCA-FRICTION and R10-RCA-FRICTION-RESIDUE, one family, become one analysis). Control: the 4 product groups (R10-FEEDS, R10-NIGHT-FOLDS, R10-INPUT-STALENESS, R10-LIVESTATE) keep their RCA at once.
- L2, L4, L5: no disposition changes here, because the text is already on main; dismissed as built.
- Ledger self-test: an input with no merged group prints `hotfix share none (no merged group)`, never `0%`.

## Figures

- Hotfix share per week at the base: `python3 -I tools/audit/seat/loop_ledger.py --repo . --roster-ref 95e30c6d40eca1cbfee7b30fc9dc1cf6340cc5fc` run with this head's `loop_ledger.py`: W42 0 of 221, W43 0 of 129, W44 2 of 100 (2%), W45 19 of 84 (23%), W46 43 of 139 (31%), W47 9 of 79 (11%), W48 0 of 10; round 10 64 of 497 (13%). The card's "20% then 30%" reproduces as 23% then 31%.
- k at the base, same command: `loop unread` (W44 3 of 3, W47 4 of 4 owing groups unrecorded) or `k none`; the card's k series 0.76, 0.74, 0.71, 0.95 does not reproduce on the L1 enumerator, whose convergence fields are unrecorded, so the k arm is unread until they are.
- Round-10 RCA groups: `python3 -c "import json;r=json.load(open('dev/programme/rosters/wave-r10-groups.json'))['groups'];c=[g for g in r if g.get('rca') or '-RCA-' in g['group']];p=[g['group'] for g in c if any('custom_components/' in f for f in g.get('files',[]))];print(len(c),len(c)-len(p),p)"`: 42, 38 machinery, 4 product.
- Policy sizes: `node tools/policy/policy_lint.mjs --budgets`: defect-root-cause 151/151 lines, 1865 tokens (was 1885); root-cause 81/81, 985 (was 990); proposal-triage 43 lines, 616 tokens (was 42, 594).
- `python3 tools/audit/archscore/score.py --diff origin/main`: dS +0.0000 NULL.
- Scope: `python3 tests/closure.py select --diff $(git merge-base origin/main HEAD)`: MODE: SCOPED, 1 script run (tests/entities.py).

## Raise justification

`dev/governance/config/policy_budgets.json`: `dev/governance/roles/proposal-triage.md` 42 to 43 lines and 594 to 616 tokens, to measured, for the two owner-ruled clauses the triage seat must read (a kill-criterion week rules every verdict LOG; L8's families are its input, since a root-cause countermeasure otherwise keeps its own route and bypasses triage).
Payments tried: the file's own duplicated clauses were cut by its previous raise (b8561131ab); dropping the ruling dates (tvofi, 2026-11-14 and 2026-11-18) loses their citations; dropping "Check rulings against code." removes an instruction; moving the LOG clause to `defect-root-cause.md` alone leaves the triage seat, which reads its own contract, without it; moving tokens out of `defect-root-cause.md` and `root-cause.md` paid those files (cut the countermeasure example list, the restated owner-approval sentence, the "both answers are legitimate" recap, the first-trigger rationale and root-cause's restated return list) but cannot pay another file's row.
Architecture score: dS +0.0000 NULL

## Red checks

- `budget-raise-gate / budget-raise-gate`: red by design while `proposal-triage.md`'s raise (42 to 43 lines, 594 to 616 tokens) has no approval at the head; it clears on the owner's approving review or the mandate approval `## Raise justification` carries. Cheaper detector: `prepr.sh`'s pr-body step already predicts it locally at no added standing cost; none cheaper exists.
- `governance / policy-docs` (its machinery-ratchet step): inherited, not this diff's. `python3 -I tools/audit/machinery_ratchet.py --check --base origin/main --head origin/main` fails the same line at the base, `FAIL target nonproduction_merges 454 <= 430 + band 5`, a function of main's merge history; this head prints the same 454. Cheaper detector: `prepr.sh` step 3e2 runs the ratchet locally (about 22 s) and predicted it; none cheaper. The target is paid by production merges or an exemption, which this change does not earn (no 20% gain proved); the merge order is the orchestrator's.

## Unpinned sites

`prepr.sh`'s diff mutants: 7 survivors, every one in `loop_ledger.py`'s self-test code: lines 803, 806, 809, 812 and 832 delete a `check(...)` statement, 833 swaps a constant in a check's input, and 665 deletes a MUTANTS row. Each removes or weakens a test, not behaviour, so no check can kill it by construction; the production lines the checks pin (`hotfix_share`'s merged-stage and machinery predicates) are killed by the in-file mutants under `## Mutation proof`.

## Approval

This diff changes policy that `.github/CODEOWNERS` assigns to the owner (`dev/governance/roles/root-cause.md`, `dev/governance/roles/proposal-triage.md`, `dev/governance/rules/defect-root-cause.md` and its generated copies) and raises a cap in a `*_budgets.json`. It merges only on an approving review at the head (decision 0009 step 6, decision 0013): the owner's, or one posted under mandate 6893738184 (scope all) citing it. Card O2 approves L7 and L8's policy text under the mandate if sound.

## Forward-carry

none

## Friction

none

