VERDICT: FAIL
reason: golden rc=1 on the first run (CANNOT COMPARE: origin/main...HEAD reported no merge base at that moment; the same three-dot diff now resolves to 836 files). A single rerun of golden.py exits 0 (57 scenarios, no unclaimed drift, no stale fixture; log results/golden-rerun.log). The first failed log is kept as results/golden.log. Every other script rc=0.
head=d731a13c80846eefca38470371d63e41a70608d5
main=381da76e7e8f303993c2fafa6b79775b8ae1e422
planned: features_cycle features_dhw features_inputs features_surface features_plan features_model features_actuation manual_plan golden guard_pins rolling optimality edge
features_cycle rc=0 seconds=9
features_dhw rc=0 seconds=11
features_inputs rc=0 seconds=50
features_surface rc=0 seconds=113
features_plan rc=0 seconds=980
features_model rc=0 seconds=167
features_actuation rc=0 seconds=106
manual_plan rc=0 seconds=17
golden rc=1 seconds=0
guard_pins rc=0 seconds=12
rolling rc=0 seconds=344
optimality rc=0 seconds=266
edge rc=0 seconds=54
golden-rerun rc=0
--- FAIL lines ---
none in any script log (the golden rc=1 failure printed CANNOT COMPARE, shown in results/golden.log)
--- note ---
Stop-hook text on this turn reported 6 policy_lint citation errors in tools/audit/README.md (lines 292-299). This job did not edit that file, and it is not part of the tools batch.
