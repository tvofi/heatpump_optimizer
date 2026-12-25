head=95d258172f6954be06457e459bf3642b65434a26
main=638ef80fdb1f990188cb8d0341f410251e81b5bf
GOLDEN_REF=638ef80fdb1f990188cb8d0341f410251e81b5bf
host_probe rc=0 (23.888 s)
features.py rc=0 seconds=1437 (lane 1, recorded 1436.8s)
features_plan.py rc=0 seconds=770 (lane 2, recorded 769.7s)
Recordings: rec-out/ (features.py.out/.json, features_plan.py.out/.json). Logs: clp-logs/. Box paths replaced with <box>/ and repo-relative paths.
Command: GOLDEN_REF=638ef80 ./tests/derive_closures.sh --scripts-from <list of tests/features.py, tests/features_plan.py> --record-only --out-dir rec-out (env OMP/OPENBLAS/MKL_NUM_THREADS=1, PYTHONPATH=tests/hastub). tests/closures.json untouched.
VERDICT: PART-PASS (every rc 0)
