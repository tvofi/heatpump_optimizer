head=bbe6428b31adca5b19222c1a53bd3def4ad15e33
target=bbe6428b31adca5b19222c1a53bd3def4ad15e33
main=187d6b2cd1452ae5ebdc946817aab4b64d195fdd
merged-tree=6eb0f5e26249a5f15d740ae8a50248785b1c2c5c
run.sh rc=0 MODE: SCOPED -- 38 script(s) run, 3 scoped out.
selftests rc=0 82 step ids selected by selftest_scope.py select (SCOPED); the 82 map to 82 gated steps plus launch/unread, replayed from governance.yml's instrument-self-tests job by a local runner. See notes.
structure rc=0
policy_lint rc=0 brief_lint rc=0
VERDICT: PASS

Notes (not rc lines):
- origin/main is already an ancestor of the PR head, so the merge was "Already up to date"; merged tree = head tree.
- verdict-bus self-test failed once in the first replay ("an intervening fetch of an unrelated ref does not reparent the appended commit", 1 of 261 checks; the replay ran concurrently with run.sh) and passed 261/261 on a rerun alone. Treated as load flake, not a pass-by-bending; the failing log line is the only evidence of it.
- regret-oracle step needs the workflow's setup-python 3.14 output; the local replay first ran it with an unexpanded expression (rc=127, runner artifact), then re-ran it with PY=python3 (3.14.7): rc=0, 64 arms.
- The "unread" step, first run before the waiter steps had run, failed rc=1 (runner ordering artifact); in the second replay it ran last and passed rc=0.
- merge_train.py owed-reds output (tail):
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
