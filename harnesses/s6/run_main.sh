# usage: from the tree root; $1 = directory of the verifier's harnesses, $2 = log directory
export PYTHONPATH=tests/hastub:tests:custom_components PYTHONDONTWRITEBYTECODE=1
H=dev/audit/rounds/round12/D6/s6
for x in conditions supply_sensor_effect narrative_claims floor_words german_names exec_setpoint exec_fault exec_return disinfection_switch_surface; do timeout 230 python3 $H/$x.py > $2/$x.log 2>&1; echo "$x rc=$?"; done
for x in h_narr h_reload h_flow h_timing h_misc h_de h_comfort h_py; do timeout 230 python3 $1/$x.py > $2/$x.log 2>&1; echo "$x rc=$?"; done
timeout 230 python3 $H/exec_reload_notice.py price1 dhw1 > $2/reload.log 2>&1; echo "reload rc=$?"
timeout 800 python3 $H/run_ledger.py > $2/ledger.log 2>&1; echo "ledger rc=$?"
