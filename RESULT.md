head=1b2adc434730fb364ef09d6796db1a5265de1619
target=1b2adc434730fb364ef09d6796db1a5265de1619
main=3fe682eb283976047bcb9c9900f2a87886bb389a
merged-tree=bc912f607bba68281f320567948e741f316fbb86
run.sh rc=0 MODE: FULL -- every test script runs, nothing is scoped out.
selftests rc=0 48 steps selected by selftest_scope.py (MODE: SCOPED -- 48 step(s) run); 43 in-line steps rc=0, the 5 detached ones (prepr, beatd, open-pr, pr-args, update-pr) rc=0 after launch step
structure rc=0
policy_lint rc=0 brief_lint rc=0
VERDICT: PASS

Notes: origin/main was already contained in the PR head (merge "Already up to date"). run.sh printed "ALL TEST SCRIPTS PASSED"; the FAIL lines in its log are self-test fixtures inside passing scripts. merge_train.py owed-reds (print only) listed: tests / coverage-ratchet, tests / fast (3.14), tests / mutation, tests / typing, validate / validate-hacs.
