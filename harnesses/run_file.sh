#!/bin/bash
# D6-k3 per-file harness. Usage: run_file.sh <target> [TREE_ROOT]
# Runs every phenomenon harness rowed for <target> against TREE_ROOT (default: cwd, a baseline tree)
# and prints one line per phenomenon plus `RESULT false_rows=<sum>`.
# Count key: units of <target> whose stated fact the production seam contradicts, as each sub-harness counts them.
H=$(cd "$(dirname "$0")" && pwd); T=$1; ROOT=$(cd "${2:-.}" && pwd); cd "$ROOT"
export PYTHONPATH=.:tests/hastub
run(){ label=$1; shift; out=$("$@" 2>&1 | grep -E '^RESULT (false_rows|false_arms|refused)=' | head -1); n=$(echo "$out" | sed -E 's/^RESULT [a-z_]+=([0-9]+).*/\1/'); echo "  $label: ${out:-NO RESULT}"; S=$((S+${n:-0})); }
S=0
case $T in
 en.json)
  run tibber_hourly       python3 $H/tmp_c_en_00/h_tibber.py .
  run max_temp_pricing    python3 $H/tmp_c_en_00/h_penalty.py .
  run two_tank_conditions python3 $H/tmp_c_en_00/h_twotank.py .
  run wood_valve_gate     python3 $H/tmp_c_en_00/h_woodvalve.py .
  run comfort_weight_max  python3 $H/tmp_c_en_01/h_bounds.py . --arm comfort
  run aperture_bound_a    python3 $H/tmp_c_en_01/h_bounds.py . --arm aperture
  run aperture_bound_b    python3 $H/tmp_c_en_02/harness/h_aperture.py .
  run outage_first_kw     python3 $H/tmp_c_en_02/harness/h_outage.py .
  run internal_gains      python3 $H/tmp_c_en_02/harness/h_internal_gains.py .
  run comfort_band_base   python3 $H/tmp_c_en_02/harness/h_comfort_base.py .
  run wood_price_currency python3 $H/tmp_c_en_02/harness/h_wood_currency.py .
  run bad_format_goback   python3 $H/tmp_c_py_a/h_474.py .
  run lowlimit_only_en    python3 $H/xfact.py en lowlimit_only ;;
 de.json)
  run label_refs          python3 $H/tmp_c_de_00/harness_refs.py .
  run code_facts_de       python3 $H/xfact.py de all --exclude GRIDFEE ;;
 da.json)
  run card_label          python3 $H/tmp_c_da_01/card_labels.py .
  run code_facts_da       python3 $H/xfact.py da all --exclude GRIDFEE ;;
 topology.py)
  for m in fold req_two novalve_loss; do run $m python3 $H/tmp_c_py_topo/harness.py $m; done ;;
 entry_config.py) run reset_reasons python3 $H/tmp_c_py_b/h_entry_config.py ;;
 sensor.py)       run period_attr   python3 $H/tmp_c_py_b/h_sensor.py ;;
 climate.py)      run setpoint_log  python3 $H/tmp_c_py_b/h_climate.py ;;
 services.py)     run bad_format_goback python3 $H/tmp_c_py_a/h_474.py . ;;
 grid_fee.py)     run time_only_lines python3 $H/tmp_c_de_01/grid_fee_lines.py --root . ;;
 grid_fee_texts)  for l in en de da; do run rows_$l python3 $H/xfact.py $l GRIDFEE; done ;;
 *) echo "unknown target"; exit 2 ;;
esac
echo "RESULT false_rows=$S"
