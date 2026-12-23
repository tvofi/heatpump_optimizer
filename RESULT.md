batch=38254fadb1cfc14da9dd3b00fc62ad82db3f94e8
tree=c830f7cbb98a6a8c45acbdbe4dd94c551e5b7286
base=733cc7fc7f6ee61ccf4d2f47ebb90d5a63e72ae0
part=c
setup-merge-driver rc=0 seconds=1
setup-hastub-import rc=0 seconds=1
run.sh HPO_FAST_SHARD=3/4 rc=0 seconds=1546
  MODE: FULL -- every test script runs, nothing is scoped out. (reason: .github/workflows/tests.yml changes the gate itself)
  SHARD: 3/4 -- 15 TEST SCRIPT(S) PASSED HERE; ALL TEST SCRIPTS PASSED
structure.py rc=0 seconds=27
policy_lint.mjs rc=0 seconds=71
brief_lint.mjs rc=0 seconds=130
closure.py no-copies rc=0 seconds=10
VERDICT: PASS

Notes: no nonzero rc, so no re-run rule was needed. The gate's FAIL-named lines in the log are test names, and the XFAIL lines are known defects marked as expected. Run in the detached worktree at BATCH, with PYTHONPATH=tests/hastub. Not run here: parts a, b, d, e, f (other seats).
TOKENS input_tokens=28 output_tokens=6128 cache_creation_input_tokens=45582 cache_read_input_tokens=904252 turns=14
METER started=2026-12-23T10:17:25Z finished=2026-12-23T10:49:50Z wall_s=1945 logs_bytes=1058317 model=claude-haiku-5-5
