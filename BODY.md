R11-CARRY-TICK-OWED part 1 of 2: carries 0-4, each built in the module the approved design (design.md at 780a64c4a8, section 1) names as its owner. Section 0 (no new tick arm) holds: no tick level is added.

- Carry 0: before the cap, `orchestrator_tick.orphans` sorts the ORPHAN lines with `open_driver.order` (hotfix, then outside or critical path, then the rest; bus order within a class; held batches still last). The topic's group comes from `open_driver.resolve`. The new `open_driver.classes` is now the only reader of the class sets, for the driver and the tick alike. No second class vocabulary.
- Carries 1, 2: `ledger.verdict_levels` now makes every verdict-level decision that `verdict_levels` used to make in the tick. Once the stall condition holds it makes one `ls-remote` of `probe/rev-<N>-<nonce8>`, with the nonce taken from the dispatch record's fourth column. `_dispatched` now keeps that nonce: `{(pr, head): nonce}`, newest row per pair. If the probe ref is present, the line is `REVIEW RETURNED: #N <head8> probe <sha8> <m>m`, unflagged and outside `owed_unactioned.FAMILY`. A merge verdict at an older head that the train's predicate (`app_approve.sh --carry` through `_carries`) carries to the head now prints `MERGE-READY`, `APPROVAL-OWED` or `UNLEVELLED` with the suffix ` carried from <verdict8>`. `owed_unactioned.key_of` keys that form on `(#N, head8)`. `_carries` is memoised per `(verdict, head)` for the pass, so the predicate runs once even when REVIEW OWED and the level both ask.
- Carries 3, 4: `ledger.discharge_arms` holds a repair-discharges arm for each of the nine former DEBT kinds. Each arm checks that the line prints before the repair and does not print after it. The tick census merges that table, and its `debt` set is empty.
- Carry 3, dismissed with a number: the acceptance list (the NOISE pattern) is not in the tree. `git grep -c -e wake_filtered -e NOISE 5b5d86ff38 -- tools dev/governance` prints nothing (rc 1), and the prototype `$HPO_STATE_DIR/s14/` does not exist in this container (`ls` rc 2). As design section 2 rules, its acceptance is carry 4's arms.
- Carry 5 (`f893f64af5`): `owed_watch.undispatched` owns UNDISPATCHED, a not-started group's gate opens at its after groups' merge, and UNBLOCKED reads the pass's one seat listing.
- Carry 6: a design input for the tick redesign decision the group's design owns, not a build item; no code in this pull request answers it.
- Carry 7 (`a97f663379`): a probe refusal's reason leads with its class word in `cloud_relay.sh`, and `ledger.refused_order` orders the rows by class, then the tick's critical-path rank.
- Carry 8 (`c22f5db2c6`): the tick's record search reads `is:issue in:comments`.
- Carry 9 (`c22f5db2c6`, `ae453f7a34`, `72172ac846`): `roster_lib.is_hotfix` is the flag or the name only, never kind `bug` alone; the hotfix fixtures in gate_priority, prepr, open_driver, plan_page and replan carry the flag, and kind `bug` alone is the null control.

## Head

72172ac846978a0b4783be76b0915fd8d88a5f05 is the handoff head: origin/main merged into c733eabefd2b8135480239dcbd10bb2b8d69a131, with later commits of this branch's own work on top (carries 5 to 9 of this group, listed below and not covered by the figures or the mutation proof; `git log c733eabe..72172ac8` lists them). The figures and the proof below were measured at c733eabefd2b8135480239dcbd10bb2b8d69a131, on base 5b5d86ff383a44e8cb40b7a95c56aad619d40c66 (origin/main at 2026-12-02T16:36Z).

The tick's `wc -l` at the handoff head is 6196 against 6140 at base 5b5d86ff38 (6159 after carries 0-4); carry 5's move of `undispatched` into `owed_watch.py` did not bring it below base, and the producing group keeps that measurement. Carry 7's rank reads the roster through the pass's existing read, adding no third reader.

## Mutation proof

Hand mutants were applied one at a time to the head. Each is a one-site string replacement, followed by the owner's self-test, then the file is restored from HEAD. Each is listed with the check(s) that went red:

- M0, drop the `_class_order` call in `orphans` (`mut:orphanorder`): KILLED. `OWED handoffs class order: 70 orphans with a hotfix group's topic at position 60 print it first, inside the cap of 20` and `... an outside group's topic at 65 prints next`.
- M1, skip the probe read in `ledger.verdict_levels` (`tip = ""`, `mut:probe`): KILLED. `the #3479 shape (dispatched 95 min, probe ref at the nonce) prints REVIEW RETURNED unflagged, no REVIEW STALLED`, `an unreadable probe ref is UNREADABLE, never a stall or a return`, and `repair discharges REVIEW STALLED: the returned review's probe ref at the nonce turns it into REVIEW RETURNED`.
- M1b, the tick passes a probe reader that always answers absent: KILLED. `verdict levels: carry 1: the probe ref at #75's dispatch nonce prints REVIEW RETURNED, unflagged, no REVIEW STALLED`.
- M2, the carried arm disabled (`and False`, `mut:carriedlevel`): KILLED. `a verdict app_approve.sh --carry carries over #2876's re-cut merge prints MERGE-READY carried from it, though git_recarry refuses that shape` and `repair discharges MERGE-READY: a carried verdict's line goes with the PR too`.
- M2b, the tick passes no predicate: KILLED. `REVIEW OWED: the carried verdict levels: #64's head prints MERGE-READY carried from the verdict, #65's none`.
- M2c, drop the memo (`if True:`, `mut:carrymemo`): KILLED. `REVIEW OWED: the predicate runs once per (verdict, head) though REVIEW OWED and the level both ask; a second head is a second run (null control)`.
- M2d, the design's "swap the predicate for `git_recarry`" mutant: the ledger arm asserts that `git_recarry` refuses the #2876 re-cut shape, so substituting it fails the same check M2 reddens.
- M3/4a, rename one arm's kind (`RECORD-OWED:` to `RECORD-OWED-X:`): KILLED. `repair-discharges-line census: every owed-family kind is armed or debt, none both, none stale`.
- M3/4b, drop one discharge (the RECORD-OWED repair re-supplies the PR): KILLED. `repair discharges RECORD-OWED: the record PR gone (merged or closed) removes the line`.
- Mkey, `owed_unactioned.key_of` without the carried suffix: KILLED. `a carried level keys on (#N, head8), the verdict's sha no part of it`.

`prepr.sh`'s `MUTANT_CMD` draw was not run: the changed `.py` lines are all under `tools/`, which `mutation-autofix` does not mutate. The sites above are this diff's in-tree mutants.

## Null control

- Carry 0: 70 plain orphans with the same roster print in bus order, `r10-plain-0..19`. An `r11-hotfix-` topic that names no roster group gets class 3 and keeps its bus place (design note 1, pinned).
- Carry 1: with no probe ref the line stays `REVIEW STALLED ... 95m` and flagged. A probe ref at another nonce also keeps it STALLED. A failed read prints UNREADABLE.
- Carry 2: a hand-resolved conflict merge, which the predicate refuses, prints no MERGE-READY. The same re-cut head with no predicate prints none. A stale-head verdict the predicate refuses, and DIRTY, UNKNOWN, BEHIND or a draft PR, print no merge level. The memo arm's second head is a second run.
- Carries 3, 4: every arm asserts that its line is present before its repair.
- At the base the census held nine kinds in `debt` (the literal at `orchestrator_tick.py` in `self_test`, `debt = {...}` at 5b5d86ff38).

## Figures

- Owed-family kinds, ledger-armed kinds and arms: 13 family kinds, 9 armed by ledger, 11 arms, all of which hold. Command: `python3 -c "import sys,re; sys.path.insert(0,'tools/audit/seat'); import ledger, owed_unactioned as ou; f=set(re.match(r'\^-> \((.*)\)$', ou.FAMILY.pattern).group(1).split('|')); a=ledger.discharge_arms(); print(len(f), len(a), sum(map(len,a.values())), all(ok for v in a.values() for _,ok in v))"`. Debt kinds at the head: 0; at base: 9 (the `debt` literal).
- `python3 -I tools/audit/seat/ledger.py --self-test`: 127 checks, 0 failed.
- `python3 tools/audit/seat/orchestrator_tick.py --self-test`: 410 checks, 0 failed.
- `python3 -I tools/audit/seat/owed_unactioned.py --self-test`: 61 checks, 0 failed.
- `python3 -I tools/audit/seat/open_driver.py --self-test`: 114 checks, 0 failed.
- Tick size (`wc -l tools/audit/seat/orchestrator_tick.py`): 6140 at base, 6159 at head. Production lines (above `def self_test`, `grep -n '^def self_test'`) went from 3037 to 3022, a drop of 15; the self-test grew by 34. The design's "`wc -l` falls" invariant is measured at the head of part (c). This part builds carries 0-4 only, and carry 5 moves `undispatched` out of the tick in part 2. See Forward-carry.
- Gate scope: `python3 tests/closure.py select --diff $(git merge-base origin/main HEAD) --workdir $D` prints `MODE: SCOPED -- 2 script(s) run, 35 scoped out` (`tests/doc_claims.py`, `tests/entities.py`), and both were run: see Red checks.
- `python3 tests/structure.py`: STRUCTURE RATCHET PASSED. No budget moved, and `tools/` is outside its PACKAGE_DIR.

## Red checks

No check has run on this head yet. `prepr.sh` (scoped, `PREPR_SKIP_CLOSURES=1`) predicts two reds. Here is the answer to each:

- `governance / instrument-self-tests` SELFTEST SCOPE UNDER-SCOPED (step orchestrator-tick misses `open_driver.py`): repaired in this diff by `python3 tools/ci/selftest_scope.py record --step orchestrator-tick`, which rewrites `tools/ci/selftest_closures.json`.
- `tests / closures` SELF-TEST READS UNDER-SCOPED `tests/entities.py` (reads `open_driver.py` through the tick's self-test): answered by naming it (fixer.md step 5). I ran the named repair, `tests/derive_closures.sh --single tests/entities.py`, on this Linux host. It exited 0 and rewrote the closure at 622 files, without `open_driver.py`: the recorder did not see the read that `closure._exec_record` sees, so `ci_predict.py --only self-test-reads` still predicts the red. This is left to the closures-autofix job (ci-autofix.md). Cheaper detector: none beyond `ci_predict.py`, which already caught it before the push.

`prepr.sh` also refuses the `machinery ratchet`: `FAIL target nonproduction_merges 453 <= 430 + band 5 (296 merge(s) past anchor b3831ff64eca)`. That figure counts merges on origin/main. This branch adds no merge commit (`git rev-list --merges 5b5d86ff38..HEAD` is empty), so the refusal is inherited from main. Control: `python3 -I tools/audit/machinery_ratchet.py --check --base origin/main --head origin/main` prints the same FAIL line and exits 1. A seat cannot repair it; the `machinery ratchet` step of `prepr.sh` is named here as inherited, and PR #4012's re-anchor clears it.

## Forward-carry

`none`

## Friction

none
