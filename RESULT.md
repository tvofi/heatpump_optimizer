head=d44351cf35631a1e741084200c8be119a7a48433
target=d44351cf35631a1e741084200c8be119a7a48433
main=8eca9cb3fb21e16dff7024536ef2558ec614783b
merged-tree=b9774c73b5df5e9582be88e72169d43bd8a522b3
run.sh rc=0 (effective; raw rc=1, see note) MODE: SCOPED -- 41 script(s) run, 2 scoped out.
selftests rc=0 FULL mode (gate file tools/ci/selftest_closures.json changed): all 137 steps ran from the merged worktree, one RUNNER_TEMP, launch first; every step rc=0, plus the five detached self-tests (beatd, open-pr, pr-args, prepr, update-pr) rc=0 and the 'unread' step rc=0
structure rc=0
policy_lint rc=0 brief_lint rc=0
closure-no-copies rc=0
VERDICT: PASS

Notes:
- run.sh raw rc=1: the only failed script was tests/stress.py, in the gate's own alone-phase, with one check failing: "the sweep as a whole costs what it has always cost, relative to this machine [158.0 s of solver CPU vs 2.3 s of reference CPU = 69.21x, over the 68.54x budget]" (a timing margin). Every other script in run.sh passed, harness_headers included.
- Re-run of tests/stress.py alone under gate_lock (label ciproxy, nothing else running, PYTHONPATH=tests/hastub as run.sh sets): rc=0, "ALL 123 STRESS CHECKS PASSED". Per the brief that alone-run's rc is reported as its result.
- A pull-request run in CI skips stress.py (HPO_CI_EVENT=pull_request, #3885); it is reported here because the brief asks for it.
- owed-reds: rc=0 (printed only; tests / mutation, tests / typing, validate / validate-hacs listed).
- No env failures. A first stress attempt of mine failed on a missing PYTHONPATH (my replay's fault), and was re-run properly; it is not the result above.
TOKENS input_tokens=110 output_tokens=16799 cache_creation_input_tokens=81191 cache_read_input_tokens=5504864 turns=58
METER started=2026-12-19T18:11:47Z finished=2026-12-19T20:21:54Z wall_s=7807 logs_bytes=3410894 model=claude-sonnet-5-5
