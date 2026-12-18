head=d0663f7957fed7c8e7cdfc8a7f96dcd4c751f84a
target=d0663f7957fed7c8e7cdfc8a7f96dcd4c751f84a
main=88f91c73b84722dd7296e08ee3b7695c35e15279
merged-tree=6880db148cf8f6ca4406e481d715a07907d23774
run.sh rc=1 MODE: SCOPED -- 34 script(s) run, 9 scoped out. (only failure: tests/stress.py 69.00x vs 68.54x budget at 18:54 in the run; re-run ALONE under gate_lock with PYTHONPATH=tests/hastub: rc=0, ALL 123 STRESS CHECKS PASSED)
selftests rc=0 83 selected steps (selftest_scope select --base origin/main), all rc 0; the five waiters (prepr open-pr pr-args beatd update-pr) first failed from my replay missing selftest-scope.txt, re-run with launch: all 0, bg_unread 0
structure rc=0
policy_lint rc=0 brief_lint rc=0
closure-no-copies rc=1
owed-reds rc=0 (print only)
VERDICT: FAIL

## closure no-copies rc=1 (last 60 lines)
COPY-CLAIMED: tests/features.py defines '_clamp', which is production's room_source._clamp

1 test-file symbol(s) share a name with production.
A test must import the production symbol, not re-implement
it: an assertion against a copy fails when the copy changes,
not when production does. See tests/README.md -- 'import the
real thing'.

## run.sh stress.py first run: 1 of 123 failed: sweep 105.9 s solver CPU vs 1.5 s ref = 69.00x over 68.54x budget; alone re-run passed (see above)

## owed-reds output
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
TOKENS input_tokens=263 output_tokens=39631 cache_creation_input_tokens=193900 cache_read_input_tokens=6371045 turns=133
METER started=2026-12-18T17:31:51Z finished=2026-12-18T19:15:22Z wall_s=6211 logs_bytes=2929028 model=claude-sonnet-5-5
