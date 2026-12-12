head=00ee011b5b4fd8215da293cdc90757f51bdfd879
target=HEAD
main=ec99a2d6cf23aa24a81d8753db11a57144be346f
merged-tree=b2b717c8207ccb0a4d8decf6d69ca0efd1092eaa
run.sh rc=0 MODE: SCOPED -- 31 script(s) run, 10 scoped out. (GOLDEN_MODE=drift GOLDEN_REF=ec99a2d6cf23aa24a81d8753db11a57144be346f, the merge-base of origin/main and the merged HEAD as the brief prescribes; final line "33 TEST SCRIPT(S) PASSED; 9 SCOPED OUT AND NOT RUN")
selftests rc=0 tools/ci/selftest_scope.py select --base cd983524fb22e34b93f3c1b56491194a10caefcb --head 00ee011b5b4fd8215da293cdc90757f51bdfd879 selected 84 step ids (dump in select.log); each run as its workflow step block in instrument-self-tests; TOTAL 86 incl. launch and unread, FAILED 0
structure rc=0
policy_lint rc=0 brief_lint rc=0
VERDICT: PASS
merge_train owed-reds rc=0 (printed for the record; output in owed.log)
note: run.log has 67 lines matching FAIL; all are planted negative-control prints of tests/harness_headers.py (e.g. "FAIL a3:roster [...]"), and that script printed PASS. No check exited nonzero.
TOKENS input_tokens=70 output_tokens=18544 cache_creation_input_tokens=93609 cache_read_input_tokens=3375071 turns=33
METER started=2026-12-12T22:40:43Z finished=2026-12-12T23:31:57Z wall_s=3074 logs_bytes=2738905 model=claude-haiku-5-5
