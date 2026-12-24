VERDICT: FAIL
head=96442c21724227d5c84905636690d5a3038d10d1
target=96442c21724227d5c84905636690d5a3038d10d1
main=8627b00d1ae49bcab5248d731d552b69ad24984c
tree=c52328439b4ac84098a4fa6a97c27687d854f7bb
merged origin/main into the head; merge commit recorded
GATE_SCOPE=auto GOLDEN_MODE=drift ./tests/run.sh rc=1
FAIL: GATE_SCOPE=auto GOLDEN_MODE=drift ./tests/run.sh rc=1
FAIL-LINE:   [05:45:16] FAILED python3 tests/features.py (1511s)
FAIL-LINE:   ok   a refused merge surfaces merge()'s reason, not just skip-merge-failed
FAIL-LINE:   ok   check fails on a phantom in the COMMITTED table (#1310)
FAIL-LINE:   ok   check fails on a phantom in the committed inert_reads (R9-RO-10)
FAIL-LINE:   ok   layout_errors names a legacy recorded table, an unsorted list and unsorted keys
FAIL-LINE:   ok   layout_errors refuses a legacy recorded table and passes it removed (null control)
FAIL-LINE: === the batch proof's recordings fail closed (round-9 C2) ===
FAIL-LINE:   ok   a script recorded by no lane fails the derive loudly
python3 tests/structure.py rc=0
python3 tests/class_ratchet.py rc=0
FAIL: the script stopped before every planned command ran (EXIT/TERM trap); commands that ran are listed above
