head=5a76e6993cc4db5bb4ecc36165b2b97b7f9cbc81
target=5a76e6993cc4db5bb4ecc36165b2b97b7f9cbc81
main=2d8a4d093dd1c80de57d256f61254b739e57fd56
merged-tree=2dcf0728596bacb6adc74e0a75b248f04cc632ed
run.sh rc=0 MODE: SCOPED -- 40 script(s) run, 2 scoped out.
selftests rc=0 85 steps (launch, unread, and the 83 selected by selftest_scope.py select --base origin/main), RAN 85 FAILS []
structure rc=0
policy_lint rc=0 brief_lint rc=0
closure-no-copies rc=0
VERDICT: PASS

Notes: owed-reds rc=0 (print only). The merge of origin/main into HEAD was "Already up to date". In run.sh, stress.py first printed SKIP (846s): it waited on a gate lease that my own ciproxy label held, so I released the lease. I then ran it alone with PYTHONPATH=tests/hastub, as run.sh sets it: rc=0, ALL 123 STRESS CHECKS PASSED. An earlier direct run without that PYTHONPATH failed with ModuleNotFoundError: homeassistant (my replay's fault, not a check result). The FAIL lines in run.log (a3:roster, a3:orjson, a3:finite, a3:device_class_state_class, a3:no_constructor_defaults) are negative-control fixture output from a script that exited 0. The heartbeat loop was not started (no Monitor); seat_comms init and inbox ran.
TOKENS input_tokens=165 output_tokens=30538 cache_creation_input_tokens=160735 cache_read_input_tokens=5524165 turns=82
METER started=2026-12-17T11:09:47Z finished=2026-12-17T13:04:24Z wall_s=6877 logs_bytes=2914666 model=claude-sonnet-5-5
