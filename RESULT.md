head=952f7884f41c973ca47ab526d5d6f6a9a1876d2c
target=952f7884f41c973ca47ab526d5d6f6a9a1876d2c
main=fdb191b008458b883db67c305ad4d21565e58e38
merged-tree=4415476583c23bbd70411fd6d80150a92f2ab3e9
run.sh rc=1 MODE: SCOPED -- 35 script(s) run, 6 scoped out.
selftests rc=1 (tools/ci/selftest_scope.py selected 48 steps, run via governance.yml's step texts through tools/ci/selftest_step.sh, 50 incl. launch+unread: 49 rc=0, app-approval rc=1)
structure rc=0
policy_lint rc=0 brief_lint rc=0
VERDICT: FAIL

## Analysis (no file in the PR was changed)
- run.sh rc=1: only tests/entities.py failed (4 of 3073 checks): the tests/features.py freeze checks: 'lines: tests/features.py has 106245 lines, above the 106244 tests/features_frozen_budgets.json records' and three null controls that carry the same message plus 'tests/features_plan.py:4503 binds _PaCoord'. The PR touches neither tests/features.py nor features_frozen_budgets.json; tests/features.py is byte-identical (106245 lines) on origin/main. Rerun alone, with PYTHONPATH=tests/hastub, at the merged tree: same 4 fail. Same script alone at origin/main (fdb191b008458b883db67c305ad4d21565e58e38): the same 4 fail, 'FAIL' lines at the same log lines. So these 4 are not caused by this PR: main is red on them (owed-reds output below).
- selftests rc=1: app-approval (tools/pr/app_approve.sh --self-test) 1 of 363 failed under load ('saying so, not falling through to the SHA comparison (got 0, want 1)'). Rerun alone: merged tree 363/363 rc=0; origin/main 363/363 rc=0. A load flake, not the PR.
- Env: the 48 steps ran beside run.sh on a 4-core box; step 'regret-oracle-python' (setup-python 3.14) not run, venv-ci python3 is 3.14.7. detached-self-test bg_wait lines were not reproduced: steps ran in sequence.

## owed-reds (merge_train.py owed-reds, rc=0)
arch-score / arch-score
budget-raise-gate / budget-raise-gate
codeql / Analyze (actions)
codeql / Analyze (javascript-typescript)
codeql / Analyze (python)
gate
governance / env-matrix
governance / policy-docs
governance / wave-script
hassfest / hassfest
pr-contract / pr-contract
tests / arch-instrument
tests / briefs
tests / browser
tests / closure-scope
tests / closures
tests / coverage
tests / coverage-ratchet
tests / fast (3.14)
tests / mutation
tests / typing
validate / validate-hacs

## run.sh failing tests/entities.py: FAIL lines of the merged-tree rerun (non-planted)
3788:  FAIL tests/features.py keeps the freeze: every span id is in tests/features_frozen_budgets.json, its line count is at or below the manifest's, and every seam script's spans are at home  [lines: tests/features.py has 106245 lines, above the 106244 tests/features_frozen_budgets.json records; net the growth out, move the test to a seam script, or raise `lines` through budget-raise-gate]
3792:  FAIL null control (seam home): a dhw span in features_model.py is refused naming features_dhw.py; in features_dhw.py, or pinned in seam_pins, it passes; a seam header importing features.py and a script named for no seam are refused  [['lines: tests/features.py has 106245 lines, above the 106244 tests/features_frozen_budgets.json records; net the growth out, move the test to a seam script, or raise `lines` through budget-raise-gate', "seam: tests/features_model.py holds span 'planted dhw span', whose home is tests/features_dhw.py"] ['lines: tests/features.py has 106245 lines, above the 106244 tests/features_frozen_budgets.json records; net the growth out, move the test to a seam script
3793:  FAIL null control (copy): a plant class's text planted in the plan seam script is refused by name; with features.py's `_DsArb` in place of its own, `_DsArb` and the `_ds_split` reading it are refused, and the live script, whose `_DsArb` differs, holds  [['lines: tests/features.py has 106245 lines, above the 106244 tests/features_frozen_budgets.json records; net the growth out, move the test to a seam script, or raise `lines` through budget-raise-gate', 'copy: tests/features_plan.py:4503 binds _PaCoord, a copy of a top-level binding of tests/features.py or tests/plants.py; import it from tests/plants.py, moving it there if tests/features.py still holds it'] ['lines: tests/features.py h
3795:  FAIL null control (copy, aliases): tests/plants.py's `_t2_coord` planted in the plan seam script with every global it reads imported under another alias is refused by name; reading a name the script binds by assignment instead, it is the script's own  [['lines: tests/features.py has 106245 lines, above the 106244 tests/features_frozen_budgets.json records; net the growth out, move the test to a seam script, or raise `lines` through budget-raise-gate', 'copy: tests/features_plan.py:4508 binds _t2_coord, a copy of a top-level binding of tests/features.py or tests/plants.py; import it from tests/plants.py, moving it there if tests/features.py still holds it'] ['lines: tests/features.py h

## last 60 lines of run.log
  ok   tests/harness.py's sys.path inserts are exactly its own tests/ and custom_components/, absolute

ALL 112 HARNESS HEADER CHECKS PASSED

########## wall clock ##########
       0s  python3 tests/env_drift.py --claims-only b14d6c1dea3bd80d12c8570f648e65fadc7b6403
       6s  python3 tests/closure.py selftest
    1156s  python3 tests/features.py
     215s  python3 tests/features_plan.py
      22s  python3 tests/features_surface.py
      30s  python3 tests/features_inputs.py
       8s  python3 tests/features_model.py
       4s  python3 tests/features_actuation.py
       1s  python3 tests/features_cycle.py
    1068s  python3 tests/entities.py
      15s  python3 tests/block_duty.py
       1s  python3 tests/boost_duration.py
     175s  python3 tests/doc_claims.py
       1s  python3 tests/wood_advisor.py
      26s  python3 tests/config_flow_steps.py
      57s  python3 tests/cycle_lane.py
      29s  python3 tests/structure.py
      30s  python3 tests/typing_ruler.py
       8s  python3 tests/manual_plan.py
       0s  python3 tests/solar_alignment.py
      11s  python3 tests/guard_pins.py
       2s  python3 tests/debug_collect.py
     121s  python3 tests/finite_boundary.py
       7s  python3 tests/layout.py
       3s  python3 tests/deployment_shape.py
     543s  python3 tests/env_drift.py --all b14d6c1dea3bd80d12c8570f648e65fadc7b6403
      66s  python3 tests/arch_score_head.py
      50s  python3 tests/validate.py
     106s  python3 tests/edge.py
     109s  python3 tests/backtest.py
     320s  python3 tests/boost_drift_replay.py
     177s  python3 tests/optimality.py
       2s  python3 tests/plan_view.py
     129s  node tests/card.mjs
       6s  node tests/card_drift.mjs b14d6c1dea3bd80d12c8570f648e65fadc7b6403
     526s  python3 tests/stress.py
     156s  python3 tests/harness_headers.py
    3678s  TOTAL (3 lane(s))

########## NOT RUN: scoped out of this gate ##########
  tests/arch_score.py      did NOT run -- no changed file is in its measured closure (closure: 166 files)
  tests/frontend.py        did NOT run -- no changed file is in its measured closure (closure: 6 files)
  tests/ha_contract.py     did NOT run -- no changed file is in its measured closure (closure: 37 files)
  tests/md_tables.mjs      did NOT run -- no changed file is in its measured closure (closure: 10 files)
  tests/open_meteo.py      did NOT run -- no changed file is in its measured closure (closure: 4 files)
  tests/layout.py          ran anyway -- run_always, so no scope skips it

  Each line above is a claim that no file changed by this branch is in
  that script's MEASURED closure (tests/closures.json, recorded by
  tests/derive_closures.sh from real instrumented runs). The claim is
  re-checked in full: every push to main touching production runs this
  suite unscoped, so a closure that is wrong turns main red at that push.
  Run everything here and now with: GATE_SCOPE=full ./tests/run.sh

1 TEST SCRIPT(S) FAILED

## last 60 lines of app-approval selftest log (first run)
ok   NO CARRY: a ci: subject by a seat that edits a merge-driver file
ok   refused naming the driver file
ok   NO CARRY: a merge from main whose merge-driver file is resolved by hand
ok   refused naming the driver file
ok   NO CARRY: a commit of the branch's own that edits the driver file a carried bot commit wrote
ok   refused naming the driver file
ok   CARRY: an empty commit of the branch's own after a carried bot commit's driver-file write (null control)
ok   CARRY: an empty commit of the branch's own after a merge from main (null control)
ok   CARRY: a revert, an absorb of main and the re-apply (L6)
ok   NO CARRY: the same with a re-apply one byte away
ok   CARRY: main rewrote a context line beside the branch's lines in a .md file (P17)
ok   NO CARRY: the same context rewrite in a .py file (code stays strict)
ok   refused by the branch's own comparison
ok   NO CARRY: a .md file where main made one of the branch's + lines its own
ok   NO CARRY: a .md hunk whose context count main changed
ok   a merge verdict at V is approved at a head it carries to
ok   at the live head, and the review says it was carried
ok   printing the carry it relied on
ok   a carry whose first fetch failed with git's 502 is fetched again and approved
ok   after one transient failure and one settle
ok   REFUSE: a carry fetch git rejected is not fetched again (null control)
ok   at once, with no settle
ok   REFUSE: a carry fetch still failing transiently when the read budget is spent
ok   after 4 fetches, naming the count
ok   REFUSE: the verdict at V does not carry to a head one byte away (null control)
ok   saying why
ok   and nothing was minted or posted
ok   REFUSE: a carried verdict whose evidence names neither head
ok   CARRY on a fork head: the automatic merge of main
ok   ... and on a head of ours (null control)
ok   CARRY on a head of ours: a closures bot commit
ok   NO CARRY on a fork head: a closures bot commit
ok   refused as a commit on a head that is not ours
ok   CARRY on a head of ours: a ledger bot commit
ok   NO CARRY on a fork head: a ledger bot commit
ok   refused as a commit on a head that is not ours
ok   CARRY on a head of ours: an empty commit of the branch's own
ok   NO CARRY on a fork head: an empty commit of the branch's own
ok   refused as a commit on a head that is not ours
ok   CARRY on a head of ours: an empty ci: commit
ok   NO CARRY on a fork head: an empty ci: commit
ok   refused as a commit on a head that is not ours
ok   CARRY on a head of ours: a delivery-row commit
ok   NO CARRY on a fork head: a delivery-row commit
ok   refused as a commit on a head that is not ours
ok   NO CARRY on a fork head: a main merge whose merge-driver file is not main's
ok   refused naming the driver file
ok   NO CARRY on a fork head: a merge of a branch that is not main
ok   NO CARRY on a fork head: a merge that is not of main, though it adds no commit
ok   refused as a merge with no main side
ok   NO CARRY: origin's branch heads unreadable, even for an automatic merge of main (fail closed)
ok   saying the heads could not be listed
ok   CARRY on a head of ours listed first among 20001 branch heads of origin
ok   NO CARRY: the same 20000 heads without it (null control)
ok   refused as a head that is not ours
ok   a verdict at V is approved at a bot commit's head when the pull request's head is a branch of ours
ok   REFUSE: the same head when it is only refs/pull/7/head (a fork's)
ok   saying why
ok   and nothing was minted or posted
app_approve self-test: 363 checks, 1 failed
