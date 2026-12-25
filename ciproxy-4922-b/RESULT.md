head=95d258172f6954be06457e459bf3642b65434a26
main=638ef80fdb1f990188cb8d0341f410251e81b5bf
tree=see git rev-parse HEAD^{tree} of the result commit

Closures part b of #4922 (hotfix v11.1.1): recording of tests/features.py and tests/features_plan.py,
run as one `derive_closures.sh --scripts-from <list> --record-only --out-dir rec` (two lanes, side by side).
Env as the job sets it: OMP_NUM_THREADS=1, OPENBLAS_NUM_THREADS=1, MKL_NUM_THREADS=1, PYTHONPATH=tests/hastub,
GOLDEN_REF=638ef80fdb1f990188cb8d0341f410251e81b5bf. tests/host_probe.py run first (logs/host_probe.log).
tests/closures.json was not touched (--record-only).

Commands:
tests/features.py rc=0 seconds=1366
tests/features_plan.py rc=0 seconds=947
tests/host_probe.py rc=0 seconds=32

Recordings: rec/features.py.json, rec/features.py.out, rec/features_plan.py.json, rec/features_plan.py.out
Logs: logs/derive.log, logs/host_probe.log

VERDICT: PART-PASS (every rc 0)
