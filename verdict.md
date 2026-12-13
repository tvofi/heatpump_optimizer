Fix review: merge ca6512d33d0ca3faa350165d07087c3d5b410d0e

bus-nonce: 822957ee9139d05972e81ad455d0bc20
pending-ci: gate

## Evidence

- Round 3 of #4261. This is a delta review over the reviewed head `63d4de3282c864a1f18aaa03d788ab1997ceac92` (fix-review.md step 12). The head I reviewed is `ca6512d33d0ca3faa350165d07087c3d5b410d0e` (`ev/HEAD.txt`). REST `pulls/4261` gives the same head, authored by `hpo-author[bot]`. `dev/governance/roles/` has no diff between the merge base and origin/main.
- What the delta contains. The PR's own commits are `17ba48cb`, `81fd8e3a`, `7c051651` and `a942a61e`. The rest is merges:
  - `94dd0c9f` is the bot's `ci: merge main`.
  - For `fe60dcdf`, `git merge-tree --write-tree a942a61e 5c7dbfa9` gives tree `b3cf894f`, which is the commit's own tree.
  - For `ca6512d3`, the tree is also `b3cf894f`.
  - So both hand merges are git's resolution with no edits. The VERSION, RELEASE_NOTES and production lines in `git diff 63d4de32 <head>` are all main's v10.4.5 stamp.
  - The PR's own diff against main touches nothing under `custom_components/` or `www/`, so the review does not widen and no D12 axis is reached.
- The prior block (`introduced-red: governance / instrument-self-tests`) is resolved:
  - `git grep -n "round_metrics\.SUBJECT"` at the head prints nothing, rc 1 (`ev/grep-round_metrics-SUBJECT.txt`).
  - `python3 -I tools/audit/seat/loop_ledger.py --self-test` at the head gives `loop_ledger self-test: 0 failed`, rc 0, including `mutant killed: own subject copy` (`ev/loop_ledger-head.txt`).
  - CI `governance / instrument-self-tests` (job 151024324875) is `success` at this head (`ev/check-runs.txt`).
  - `topic_grammar.MERGE_SUBJECT` (`topic_grammar.py:59`) is byte-identical to main's `round_metrics.SUBJECT` (`round_metrics.py:109`): `^Merge pull request #(\d+) from [^/\s]+/(\S+)`. So the repoint does not change behaviour.
- Mutation proof, by my own hand edits to `loop_ledger.py`, each run with `--self-test --no-mutants` and restored afterwards (`ev/hand-mutants.txt`):
  - M1, an own `re.compile` copy of the pattern in `gate_reds`' cause: the new check FAILs, 1 failed.
  - M2, the fix reverted to `round_metrics.SUBJECT`: AttributeError, rc 1.
  - M3, the self-test's `finally` restore of the owner pattern dropped: 4 failed.
  - Unmutated null: 0 failed.
  - The in-tree mutant `own subject copy` is killed in the full self-test run.
  - Vacuous probe (`proto/vacuous-probe`, base = merge base): `PASS -- 0 changed production file(s); rule A 0, B 0, C 0` (`ev/vacuous-probe.txt`).
- `tests/structure_budgets.json`: `81fd8e3a` restores main's row. `git diff origin/main <head> -- tests/structure_budgets.json` is empty. `python3 tests/structure.py` at the head gives `class_excess_loc 16804 <= 16804` and `STRUCTURE RATCHET PASSED` (`ev/structure.txt`). The commit message gives the reason: the bot merge applied the same -3 twice, once from 16807 and once from 16814. The PR moves no budget, so step 14 has nothing to earn.
- `a942a61e`: the self-test's variant literal `^Merged #(\d+) into (\S+)` is local to `loop_ledger.py`, so the agreement lane does not read it as a second copy of a shared grammar.
- Figures re-derived at the head:
  - `merge_train self-test: 952 checks, 0 failed` (`ev/selftest-merge_train.txt`).
  - The `MERGE_SUBJECT` readers grep matches the body's list: merge_train, round_metrics, loop_ledger, topic_grammar and round_metrics_selftest, plus the number-only `stamp.py` and `delivery_status.py`, which the body dispositions (`ev/merge_subject-readers.txt`).
  - `topic_grammar --self-test`: ok. `round_metrics --self-test`: ok (with mutants).
  - I did not re-derive the body's 133-step `selftest_scope` run tally. CI's `instrument-self-tests` is green at this head.
- Claims, version and merge:
  - `env_drift.py --claims-only origin/main`: `claims hygiene: origin/main ok`. Neither claim file is in the PR's diff.
  - `VERSION`, the manifest version and the notes heading do not differ from origin/main at the head.
  - `git merge-tree --write-tree origin/main <head>` exits 0 (`ev/merge-tree.txt`).
- CI at this head (`ev/check-runs.txt`, `ev/classify-poll.log`):
  - Classify read `WAIT ca6512d3... pending: gate red: none` from 10:20Z to 10:54Z.
  - The `gate` check-run 151025067350 concluded failure at 10:10Z with the log line `FAIL run(s) [49096283547] at this head are still being judged; their gate decides`. That is an early aggregation, not a check failure. Classify reads it as pending, with `red: none`.
  - `tests / closures` and `tests / coverage` were still in progress. Every other required context is success.
  - The packet's `head-ready` and `required-red` refusals come from a GraphQL read this session cannot make. I read live state over REST.
- `seat_comms.sh`: the first heartbeat loop was stopped by the harness's background time limit and was restarted. This did not affect the review.

RESULT loop_ledger selftest rc=0 failed=0
RESULT hand mutants killed=3 survived=0 null=green
RESULT selftest merge_train checks=952 failed=0
RESULT structure ratchet passed budgets=main
RESULT merge-tree origin/main rc=0
RESULT classify rc=3 WAIT pending=gate red=none
