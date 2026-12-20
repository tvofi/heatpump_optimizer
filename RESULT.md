head=cd77caf83c4dde8183bccb5025b5b2274abd7064
target=HEAD
main=d178aa90ce4ad9a666273a0e4bc2c5c486c63201
merged-tree=103407bdf24695e960757d9de3e9fa5d7d519fb7
run.sh rc=0 MODE: SCOPED -- 2 script(s) run, 41 scoped out.
selftests rc=0 48 gated steps selected by tools/ci/selftest_scope.py (launch, the 47 gated steps and unread); regret-oracle replayed separately with PY set, rc=0; drift (140) and upload steps not run, SELFTEST_TRACE empty on a pull request
structure rc=0
policy_lint rc=0 brief_lint rc=0
closure-no-copies rc=0
VERDICT: PASS

Notes:
- tests/entities.py alone (nothing else running, same PYTHON=python3 with PYTHONPATH=tests/hastub as run.sh): rc=0, final line "ALL 3238 ENTITY CHECKS PASSED". Its log has 67 FAIL-matching lines: check rows a3 roster/orjson/finite/device_class_state_class/no_constructor_defaults, a4 bridged/failed/unavailable/buttons/no_stale/recovered, a5, a8, a9, a10, a11, a12, a13, hb positive_control/changed_save, a6, plus ok-lines whose text contains FAIL. The same FAIL rows appear in run.sh's entities section (runsh.log around lines 2409-2460). Verdict is by rc; the FAIL rows were not resolved here.
- The template-arm FAIL reported by the previous stand-in (#558) did not reproduce in the alone run; the only template arm in the log is an ok line.
- Replay faults fixed in the replay (not the PR): selftest-scope.txt written for the waiter steps; the five background self-tests now start; the setup-python output substituted.
- Skipped setup steps: checkout, setup-node, setup-python, scope, strace.
TOKENS input_tokens=214 output_tokens=54385 cache_creation_input_tokens=180392 cache_read_input_tokens=5753803 turns=107
METER started=2026-12-20T14:55:11Z finished=2026-12-20T16:37:43Z wall_s=6152 logs_bytes=1384925 model=claude-haiku-5-5
