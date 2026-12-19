#!/usr/bin/env bash
# docs/setup.md places that count the finish-setup menu as three answers, against the
# number of menu keys async_step_finish_setup can offer (config_flow.py). Usage: finish_menu.sh ROOT
set -eu; R=$1
keys=$(sed -n '/async def async_step_finish_setup/,/async def async_step_assistant_setup/p' "$R/custom_components/heatpump_optimizer/config_flow.py" \
  | grep -oE '"(quick_setup|assistant_setup|assistant_setup_ai_task|temperature|finish_now)":' | sort -u | wc -l)
echo "code_menu_max_entries=$keys"
hits=$(grep -niE 'three ways to finish|each of the three answers' "$R/docs/setup.md" || true)
[ -n "$hits" ] && echo "$hits"
n=0; [ "$keys" -gt 3 ] && n=$(printf '%s' "$hits" | grep -c . || true)
echo "RESULT stale_three_answer_mentions=$n"
