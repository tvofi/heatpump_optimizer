#!/bin/bash
# Executed checks behind the ledger sample (ledger_sample.out). Usage: bash ledger_checks.sh <git repo> <python>; each run in one throwaway clone.
REPO=$1; P=$2; T=$(mktemp -d); git clone -q --shared --no-checkout "$REPO" $T/t; cd $T/t; git checkout -q --detach 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
H=dev/audit/harnesses; export PYTHONPATH=tests/hastub:custom_components:tests; unset GH_TOKEN GITHUB_TOKEN
$P $H/r10_duty_switch_section.py > $T/a 2>&1; echo "m4-26 rc=$? $(tail -1 $T/a | cut -c1-120)"
$P -I $H/r10_gate_stale_jobs/harness.py > $T/b 2>&1; echo "m4-11 rc=$? $(tail -1 $T/b | cut -c1-120)"
$P $H/r10_plan_issues_chart_mutants.py > $T/c 2>&1; echo "m4-7 rc=$? $(grep RESULT $T/c | cut -c1-110 | tr '\n' ';')"
$P $H/r10_row_head_carry.py --self-test > $T/d 2>&1; echo "m4-9 rc=$? $(tail -1 $T/d | cut -c1-120)"
node $H/r10_family_replay.mjs > $T/e 2>&1; echo "m4-17 rc=$? $(cut -c1-60 $T/e | cut -d' ' -f1 | sort | uniq -c | tr '\n' ' ')"
echo "m4-2 reports: $(ls dev/audit/rounds/round10/reports-B*.json 2>/dev/null | wc -l) driver files: $(ls .claude/workflows/audit-find.js .claude/workflows/audit-verify.js | wc -l)"
echo "m4-12 refusals: $(sed -n '205,300p' tools/pr/push.sh | grep -c -E 'return [1-9]|exit')  fence: $(sed -n '205,300p' tools/pr/push.sh | grep -c '\`\`\`')"
echo "m4-8 auth: $(grep -v '^#' tools/pr/approve_held_runs.sh | grep -c 'gh auth status') approve: $(grep -v '^#' tools/pr/approve_held_runs.sh | grep -c '/approve')"
echo "m4-6 push sites: $(grep -c -i 'push site\|unregistered\|PUSH_SITES' tools/audit/seat/ref_privacy.py)"
echo "m3-11 $(grep -h 'CONF_SLAB_HEAT_TRANSFER.*_number\|SLAB_HEAT_TRANSFER.*0\.02' custom_components/heatpump_optimizer/config_flow.py | head -2 | cut -c1-160)"
echo "m3-18 second example: $(grep -n 'economy_mode_on_price_peak\|^#.*[Ee]xample\|^\*\*.*:\*\*' README.md | head -12 | cut -c1-120 | tr '\n' ';')"
echo "m3-20 extra condition: $(sed -n '1594,1600p' custom_components/heatpump_optimizer/thermal_model.py | tr -s ' \n' ' ')"
echo "m3-12 presence: $(grep -n 'pv-header' custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js | head -4 | cut -c1-200 | tr '\n' ';')"
echo "m3-27 alpha folds in a week at one fold an hour: $($P -c 'print(round(1-(1-0.05)**(24*7),3), round(1-0.95**7,3))') $(grep -n 'MIN_\w*\(SAMPLES\|FOLDS\|FIRINGS\)\|COEFF_\w* =' custom_components/heatpump_optimizer/room_source.py | head -6 | tr '\n' ';')"
rm -rf $T
