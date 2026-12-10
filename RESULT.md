head=7cb8a2d45498f9074c0487fbd4b403a8455fba85
target=7cb8a2d45498f9074c0487fbd4b403a8455fba85
main=8200b9e2c75d1751009e574ec5749007fc3b813d
merged-tree=67a033dd3ed10210595cb972d9655b07f95f5cea
run.sh rc=0 MODE: FULL -- every test script runs, nothing is scoped out. (ALL TEST SCRIPTS PASSED; FAIL lines in the log are self-test planted fixtures)
selftests rc=0 selftest_scope.py select (SCOPED -- 48 step(s) run): all 48 gated steps plus launch run via their governance.yml run text under tools/ci/selftest_step.sh, every rc 0
structure rc=0
policy_lint rc=0 brief_lint rc=0
VERDICT: PASS

owed-reds (print only): arch-score / arch-score;budget-raise-gate / budget-raise-gate;codeql / Analyze (actions);codeql / Analyze (javascript-typescript);codeql / Analyze (python);gate;governance / env-matrix;governance / policy-docs;governance / wave-script;hassfest / hassfest;pr-contract / pr-contract;tests / arch-instrument;tests / briefs;tests / browser;tests / closure-scope;tests / closures;tests / coverage;tests / coverage-ratchet;tests / fast (3.14);tests / mutation;tests / typing;validate / validate-hacs;
Notes: seat_comms loop was started as a plain background process, not Monitor.
