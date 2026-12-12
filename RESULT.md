head=f95fec92c06d5ec1a8c37bc3758b82ad8ab24889
target=f95fec92c06d5ec1a8c37bc3758b82ad8ab24889
main=dc0facbae733e874449a7733d8f349964c8c68a0
merged-tree=d11573dab851c390285074a5aaed497ba1ded41c
run.sh rc=0 MODE: FULL -- every test script runs, nothing is scoped out.
selftests rc=0 selftest_scope.py select chose FULL (a gate file changed: tools/ci/selftest_closures.json); all 135 steps run via workflow run-text (five detached-waiter steps re-run after a harness-side missing scope file; all rc 0)
structure rc=0
policy_lint rc=0 brief_lint rc=0
VERDICT: PASS

Notes: PR head already contains origin/main (merge "Already up to date"); merge-base = main. PR diff: tools/ci/selftest_closures.json only. owed-reds (print only): tests / fast (3.14); tests / mutation; tests / typing; validate / validate-hacs. regret-oracle step ran with PY=python3 (no setup-python 3.14).
