head=35a6f044384a7d880e6b287b8c6636fb0fc5df10
target=35a6f044384a7d880e6b287b8c6636fb0fc5df10
main=c2661b8329e35a662b0e2282c87f9cb5cbfbbfaf
merged-tree=0599acdf47f2014a85ae7252c64447e21566d769
run.sh rc=0 MODE: SCOPED -- 0 script(s) run, 41 scoped out.
selftests rc=0 43 steps selected by tools/ci/selftest_scope.py select (merge-base == origin/main), run via governance.yml's job steps through selftest_step.sh with SELFTEST_TRACE unset (45 incl. launch/unread): policy-lint-mutants .. selftest-scope-mutants, all rc 0
structure rc=0
policy_lint rc=0 brief_lint rc=0
VERDICT: PASS

Notes: origin/main already contained in the PR head (merge was "Already up to date"). run.sh footer: 4 TEST SCRIPT(S) PASSED; 39 SCOPED OUT AND NOT RUN. owed-reds (print only) listed 15+ checks incl. tests / fast (3.14), tests / mutation, tests / typing, tests / coverage, pr-contract, hassfest, validate-hacs.
