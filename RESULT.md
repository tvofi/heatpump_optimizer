# RESULT: ciproxy-4878-db35ec77 (whole cloud test, round 12, haiku queue)

head=db35ec771a91eba957d96a72eb10b825dad3bb07
target=db35ec771a91eba957d96a72eb10b825dad3bb07
main=9f4fa043ef2479bdf117be9265ed451635d18163
tree=820df03d601f6935e19411eeebe534be039b97a9
merge=2fe79093432cf86623306e920733148af9f69fef

## Planned commands (rc or NOT RUN)

- rc=0  env_drift claims-only origin/main  (log: logs/000.log)
- rc=0  suite: GATE_SCOPE=auto GOLDEN_MODE=drift ./tests/run.sh vs origin/main  (log: logs/001.log)
- rc=0  tests/structure.py  (log: logs/002.log)
- rc=0  tests/class_ratchet.py  (log: logs/003.log)
- rc=0  closures derive (record-only, Linux, ci.yml closures job)  (log: logs/004.log)
- rc=0  closures check (under-approximation)  (log: logs/005.log)
- rc=1  coverage measure (coverage job, fast arm, all scripts)  (log: logs/006.log)
- rc=0  tests/mutation_table.py --base origin/main --max 0  (log: logs/007.log)
- rc=0  instrument self-test 00: if test -f .claude/workflows/fragments_sync.mjs; then node .claude/workflows/fragments_syn  (log: logs/008.log)
- rc=0  instrument self-test 01: python3 tools/audit/seat/probe_bridge.py --self-test  (log: logs/009.log)
- rc=0  instrument self-test 02: python3 -I tools/audit/seat/plan_public.py --self-test  (log: logs/010.log)
- rc=0  instrument self-test 03: python3 -I tools/audit/seat/outside_intake.py --self-test  (log: logs/011.log)
- rc=0  instrument self-test 04: python3 -I tools/audit/seat/bottleneck_check.py --self-test  (log: logs/012.log)
- rc=0  instrument self-test 05: python3 -I tools/audit/seat/scorecard.py --self-test  (log: logs/013.log)
- rc=0  instrument self-test 06: python3 -I tools/audit/seat/toolchain.py --self-test  (log: logs/014.log)
- rc=0  instrument self-test 07: python3 -I tools/audit/seat/replay_draws.py --self-test  (log: logs/015.log)
- rc=0  instrument self-test 08: python3 -I tools/audit/seat/round_metrics.py --self-test  (log: logs/016.log)
- rc=0  instrument self-test 09: python3 -I tools/audit/seat/plant_recall.py --self-test  (log: logs/017.log)
- rc=0  instrument self-test 10: python3 -I tools/audit/seat/finder_overlap.py --self-test  (log: logs/018.log)
- rc=0  instrument self-test 11: python3 -I tools/audit/seat/owner_only.py --self-test  (log: logs/019.log)
- rc=0  instrument self-test 12: python3 -I tools/audit/seat/corpus_mirror.py --self-test  (log: logs/020.log)
- rc=0  instrument self-test 13: python3 -I tools/audit/leak_detectors.py --self-test  (log: logs/021.log)
- rc=0  instrument self-test 14: python3 -I tools/audit/seat/loop_ledger.py --self-test  (log: logs/022.log)
- rc=0  instrument self-test 15: if test -f .claude/workflows/field_coverage.mjs; then node .claude/workflows/field_coverag  (log: logs/023.log)
- rc=0  instrument self-test 16: node tools/site/day_chart.mjs --self-test  (log: logs/024.log)
- rc=0  instrument self-test 17: if test -f tools/audit/record-predicate/sweep.mjs; then node tools/audit/record-predicate/  (log: logs/025.log)
- rc=0  instrument self-test 18: if test -f tools/audit/push.sh; then bash tools/audit/push.sh --self-test; else bash tools  (log: logs/026.log)
- rc=0  instrument self-test 19: if test -f tools/audit/app_push.sh; then bash tools/audit/app_push.sh --self-test; else ba  (log: logs/027.log)
- rc=0  instrument self-test 20: if test -f tools/audit/app_approve.sh; then bash tools/audit/app_approve.sh --self-test; e  (log: logs/028.log)
- rc=0  instrument self-test 21: python3 tools/pr/merge_main_bot.py --self-test  (log: logs/029.log)
- rc=0  instrument self-test 22: python3 -I tools/pr/dependabot_merge.py --self-test  (log: logs/030.log)
- rc=0  instrument self-test 23: python3 -I tools/pr/depgraph.py --self-test  (log: logs/031.log)
- rc=0  instrument self-test 24: if test -f tools/audit/app_comment.sh; then bash tools/audit/app_comment.sh --self-test; e  (log: logs/032.log)
- rc=1  instrument self-test 25: bash tools/audit/seat/bus.sh --self-test  (log: logs/033.log)
- rc=0  instrument self-test 26: bash tools/audit/seat/train.sh --self-test  (log: logs/034.log)
- rc=0  instrument self-test 27: if test -f .claude/workflows/figure_lint.mjs; then node .claude/workflows/figure_lint.mjs   (log: logs/035.log)
- rc=0  instrument self-test 28: if test -f .claude/workflows/figure_census.mjs; then node .claude/workflows/figure_census.  (log: logs/036.log)
- rc=0  instrument self-test 29: if test -f tools/audit/round6/D11/fix/codeowners_gap.py; then python3 -I tools/audit/round  (log: logs/037.log)
- rc=0  fold_ledger check (merged tree as it is, before wave-script restore)  (log: logs/038.log)
- rc=0  wave-script step 1: set -euo pipefail  (log: logs/039.log)
- rc=0  wave-script step 2: if test -f .claude/workflows/check-wave-script.mjs; then node .claude/workflows/  (log: logs/040.log)
- rc=0  wave-script step 3: set -euo pipefail  (log: logs/041.log)
- rc=0  wave-script step 4: if test -f .claude/workflows/agreement.mjs; then node .claude/workflows/agreemen  (log: logs/042.log)
- rc=0  wave-script step 5: set -euo pipefail  (log: logs/043.log)
- rc=0  policy_lint.mjs  (log: logs/044.log)
- rc=0  brief_lint.mjs  (log: logs/045.log)
- rc=0  tests/closure.py no-copies  (log: logs/046.log)
- rc=0  tests/finite_boundary.py last  (log: logs/047.log)

## FAIL lines

FAIL coverage measure (coverage job, fast arm, all scripts) rc=1
    Traceback (most recent call last):
    ModuleNotFoundError: No module named 'coverage'
FAIL instrument self-test 25: bash tools/audit/seat/bus.sh --self-test rc=1
      ok   null control (R11): a red with the inherited read CLEAR says nothing of inheritance
    error: failed to push some refs to '<path>'
    error: failed to push some refs to '<path>'
    error: failed to push some refs to '<path>'
    error: failed to push some refs to '<path>'
    error: failed to push some refs to '<path>'
      ok   P838: mechanical_block folds tests-red -> ci-red via policy_lint --verdict-aliases
    error: failed to push some refs to '<path>'
    error: failed to push some refs to '<path>'
    error: failed to push some refs to '<path>'
      ok   no probe pipes a captured output into grep -q under pipefail (job 132617815989)
    bus self-test: 271 checks, 1 failed

VERDICT: INCOMPLETE

## Reruns after the first pass (not replacing the rc lines above)

- coverage measure, rerun after installing tests/requirements-coverage.txt with its hashes (pinned by the repository): rc=0. The first run's rc=1 was the missing `coverage` module on this box, per the orchestrator's NOTE. The rerun's measurement reported `tests/entities.py exit=1` inside its traced test list; that exit was not investigated here and is recorded as observed.
- instrument self-test 25, `bash tools/audit/seat/bus.sh --self-test`, rerun: rc=0 (271 checks, 0 failed). The first run's rc=1 (117 s) did not reproduce; its cause is not determined.

The verdict above stands: the two first-pass rc=1 lines were recorded as failures, so this run is not PASS.
