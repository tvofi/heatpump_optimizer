head=d731a13c80846eefca38470371d63e41a70608d5
main=381da76e7e8f303993c2fafa6b79775b8ae1e422
GOLDEN_REF=381da76e7e8f303993c2fafa6b79775b8ae1e422 (merge-base of origin/main and head)
setup: cloud-setup.sh --check OK; tests/host_probe.py rc=0; strace installed
command: ./tests/derive_closures.sh --scripts-from scripts.txt --record-only --out-dir out (tests/closures.json untouched)
features.py rc=0 seconds=1751 (wall clock, log 16:50:52 to 17:18:03)
features_plan.py rc=0 seconds=915 (wall clock, log 16:50:52 to 17:08:07)
output: out/features.py.json, out/features_plan.py.json, out/*.out, run.log
VERDICT: PART-PASS (every rc 0; both expected scripts recorded)
