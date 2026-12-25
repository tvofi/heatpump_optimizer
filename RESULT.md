# RESULT: mtf-d6a13fef-r-gate

head=d6a13fef271b9b7c24ae7a94a02524f067728c76
target=d6a13fef271b9b7c24ae7a94a02524f067728c76
main=88b4b39842505cf7c2b084d1c38ee3a5de9623ee
tree=9f1831d230df8e4f2cc24d6d6488a61fceba621c

fold_ledger check rc=0 (0 s, logs/000.log)
wave-script: Restore the check source from the base commit rc=0 (0 s, logs/001.log)
wave-script: Drive the wave script's branching rc=0 (0 s, logs/002.log)
wave-script: Refuse two readers of one concept that disagree rc=0 (20 s, logs/003.log)
wave-script: Show the agreement lane refusing each shape it exists to refuse rc=0 (0 s, logs/004.log)
wave-script: Check the bug-class register against the rounds in the tree rc=0 (1 s, logs/005.log)
closure no-copies rc=0 (9 s, logs/006.log)
policy_lint rc=0 (67 s, logs/007.log)
structure rc=0 (126 s, logs/008.log)
class_ratchet rc=0 (65 s, logs/009.log)
run.sh rc=0 (4208 s, logs/010.log)
features rc=0 (1034 s, inside tests/run.sh, logs/011.log)
features_actuation rc=0 (72 s, inside tests/run.sh, logs/012.log)
features_cycle rc=0 (1 s, logs/013.log)
features_dhw rc=0 (6 s, logs/014.log)
features_inputs rc=0 (32 s, inside tests/run.sh, logs/015.log)
features_model rc=0 (119 s, inside tests/run.sh, logs/016.log)
features_plan rc=0 (663 s, inside tests/run.sh, logs/017.log)
features_surface rc=0 (68 s, inside tests/run.sh, logs/018.log)
entities rc=0 (1382 s, inside tests/run.sh, logs/019.log)
guard_pins rc=0 (9 s, logs/020.log)
wave-script rc=0 (5 of 5 steps)

NOTE the plan names no closures, no coverage, no stress, no mutation: ask another record or GitHub for these
VERDICT: PART-PASS mtf-d6a13fef-r-gate, the plan lacks @selftests
