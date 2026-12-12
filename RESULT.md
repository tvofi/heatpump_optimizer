head=cd4d0b5eb125f4e3d354bbfeabe00fa73c6b63fc
target=cd4d0b5eb125f4e3d354bbfeabe00fa73c6b63fc
main=edae518476f1ae787407ca818df01437cad956bb
merged-tree=b025ec3993fcdc9732efe265399fbfd6f26904e5
run.sh rc=0 MODE: FULL -- every test script runs, nothing is scoped out. (GATE_SCOPE=auto; ALL TEST SCRIPTS PASSED; diff touches .github/workflows/tests.yml)
selftests rc=0 selftest_scope.py select chose 49 steps (scoped); ran those plus launch/regret-oracle-python helper/unread: 51 step blocks, 0 nonzero
structure rc=0
policy_lint rc=0 brief_lint rc=0
VERDICT: PASS

notes: merge of origin/main was a no-op (branch already contains main). owed-reds (print only): tests / coverage-ratchet, tests / fast (3.14), tests / mutation, tests / typing, validate / validate-hacs.
