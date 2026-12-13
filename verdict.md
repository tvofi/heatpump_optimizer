Fix review: blocked 63d4de3282c864a1f18aaa03d788ab1997ceac92 introduced-red: governance / instrument-self-tests: loop_ledger.py --self-test crashes on round_metrics.SUBJECT, which item B deleted

bus-nonce: c0c095f605706a760466c778d7f1396d

## Block

`merge_train.py classify 63d4de3282c864a1f18aaa03d788ab1997ceac92 --pr 4261` exits 1 (RED) with `INTRODUCED Show the loop ledger reading unread on an empty or partial ledger and each read on a recorded one` (`ev/classify.txt`). Under fix-review.md step 11, `classify --pr`'s INTRODUCED is the rule's `instrument-self-tests` block. The defect is in code, and it reproduces from the tree:

- Item B (`f58f6025df`, already in the reviewed head `8ba549d5`) deletes `round_metrics.SUBJECT` and moves the pattern to `topic_grammar.MERGE_SUBJECT`. The body names two readers, `merge_train.blast_replay` and `round_metrics.merge_rows`. There is a third, which item B does not repoint: `tools/audit/seat/loop_ledger.py:340`, `m = round_metrics.SUBJECT.match(...)`, inside `gate_reds`'s `cause`. That is the instrument's own read path, not only its self-test.
- At the head, `python3 -I tools/audit/seat/loop_ledger.py --self-test` exits 1 with `AttributeError: module 'round_metrics' has no attribute 'SUBJECT'` (`ev/loop_ledger-head.txt`). The CI job `governance / instrument-self-tests` (job 150991781519) fails on the same traceback (`ev/instrument-self-tests.loop-ledger.log`). At origin/main, `round_metrics.SUBJECT` exists (`a331d3f6`, line 109).
- After the head, `grep -rn 'round_metrics\.SUBJECT'` returns only that line. The repair is to read `topic_grammar.MERGE_SUBJECT` there, which is the same pattern. A self-test check that fails on a reader's own copy would fit the agreement the item exists for, and so would an enumeration of the deleted symbol's readers in the body.

Everything else in the delta passes; see Evidence. A head that only repoints `loop_ledger.py` would be reviewed as its delta.

## Notes

- Note: figure: the body's `merge_train self-test: 951 checks, 0 failed` "945 ... plus six new BLAST checks ... and one in-tree mutant line" adds up to 952, and I measure `952 checks, 0 failed` at the head (`ev/selftest-head.txt`).
- Note: root-cause-unanswered: `governance / instrument-self-tests` is not in `owed-reds`, so no `## Red checks` answer is owed. The body's Figures section says `selftest_scope.py select --base 8ba549d547` selected 46 steps and that each one passed. Against the base, `loop-ledger`'s step would read `round_metrics.py`, which item B changed. A run of `selftest_scope.py` against the merge base before handoff would have shown this red more cheaply than CI.

## Evidence

- Round 2 of #4261: a delta review over the reviewed head `8ba549d547e23cf2f9fb2f69db964e1b94dc1f05` (fix-review.md step 12). Head reviewed: `63d4de3282c864a1f18aaa03d788ab1997ceac92` (`ev/HEAD.txt`). REST `pulls/4261` gives this as the live head, authored by `hpo-author[bot]`. `dev/governance/roles/` is unchanged between the merge base `a331d3f698` and origin/main.
- The delta contains the fixer's `0915e33a29`, `5ec095c3fd` and `8c2bbc25fa`; the main merge `5a0a2ad5b3`; `f351a6f352`; and the head merge `63d4de3282`. For the merge `5a0a2ad5b3`, `git merge-tree --write-tree 8c2bbc25 a331d3f6` gives tree `e7319356d1`, which is the commit's own tree, so it is git's resolution with no hand edits. The ledger driver resolved `tests/closures.json`. The PR's own diff against `a331d3f6` touches nothing under `custom_components/` or `www/`, so the review does not widen, and no D12 axis is reached.
- Merge check: `git merge-tree --write-tree origin/main <head>` exits 0 (`ev/merge-tree.txt`).
- The previous verdict's block (mutation-vacuous) is resolved. I ran the tracked driver at the head: `mutant_run.py --spec ev/mutants.json --cmd 'python3 tools/audit/seat/merge_train.py --self-test'` (`ev/mutant_run.txt`). The spec is the previous verdict's 10 mutants plus three of mine: `carry-always-near` (`_near` ignores `review_carry.classify`), `carry-except-near` (`_near`'s exception path returns near) and `base-filter-drop` (the new `drain_batches` base filter removed). Result: `SURVIVED NULL` and 13 of 13 KILLED.
- The previous verdict's finding is resolved in code. `Train.drain_batches` now walks only entries with `onto(main, head)` not None, so a base-conflicting priority entry stays first in batch 1. This is pinned by `BLAST base batch`, by the in-tree mutant `blast-base` and by my `base-filter-drop`. The instrument page says the same. The extra `onto(main, head)` call reads the memoised oracle. It is no new failure exposure, because `blast_batch` already called `onto` from main for every walked entry.
- `python3 tools/audit/seat/merge_train.py --self-test` at the head: `merge_train self-test: 952 checks, 0 failed` (`ev/selftest-head.txt`).
- `tests/closures.json`: the closure of `tests/entities.py` goes from 648 to 650 at `8c2bbc25`. It adds `tools/audit/seat/churn_guard.py` and `churn_guard_selftest.py` and removes nothing. At the head it is exactly main's set plus those two (652). The recording's `rc` is 1. The body says why: the classification check that failed while recording is the one only this merge can satisfy, and `32e30f6f4d` is the precedent. Because nothing was removed, a truncated read cannot under-scope this closure.
- `tests/structure_budgets.json`: `class_excess_loc` goes from 16814 to 16811, with `recorded_at` set to `a331d3f6`. `python3 tests/structure.py` at the head reports `class_excess_loc = 16811` and `STRUCTURE RATCHET PASSED` (`ev/structure.txt`). The head has no production delta against `a331d3f6`, so 16811 is main's own measure, and the move is a downward re-record of it, not one this PR earned or gamed (step 14).
- `python3 tests/closure.py select --diff a331d3f6` gives `MODE: FULL` (`ev/closure-select.txt`), because the PR changes `tests/closure.py`, a gate file. That suite belongs to CI. `env_drift.py --claims-only origin/main`: `claims hygiene: origin/main ok`. Neither claim file is touched. `VERSION`, the manifest version and the `RELEASE_NOTES.md` heading are untouched by the PR's own diff.
- Vacuous probe (`proto/vacuous-probe`, base `a331d3f6`): `VACUOUS-PROBE: PASS -- 0 changed production file(s); rule A 0, B 0, C 0` (`ev/vacuous-probe.txt`).
- Owed reds: the set is in `ev/owed-reds.txt`. The live check-runs are in `ev/check-runs.txt`, and the `classify --pr` polls are in `ev/classify-poll.log`.
- The review packet's `head-ready` refusal came from a GraphQL read, which this session cannot make. I read live state over REST instead.
- CI at the head: the last classify line is `RED 63d4de3282c864a1f18aaa03d788ab1997ceac92 pending: gate red: none introduced: 1`. The `gate` context reads failure while `tests / closures`, `tests / coverage` and `tests / arch-instrument` are still in progress (`ev/check-runs.txt`, read 08:47Z).

RESULT mutants killed=13 survived=0 null=survived
RESULT selftest merge_train checks=952 failed=0
RESULT loop_ledger selftest rc=1 (AttributeError round_metrics.SUBJECT)
RESULT merge-tree origin/main rc=0
RESULT classify rc=1 RED introduced=1
