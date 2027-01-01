#!/bin/bash
# D12-s1-72, verifier's own harness. Metric: does tests/generality_matrix.py --all go red (exit, failed rows) under a
# one-line PRODUCTION mutation of thermal_model.py `_combi_store_values`, with the matrix as shipped and with row_to_config's axis mapped right?
#   A  a combi store of preset external_station is silently planned as two tanks;  C the same for internal_coil;  B  every `layered` store is
# Run: bash v72_mutants.sh <clean tree> <scratch dir> <arm: base|A|B|C|fix|fixA|fixC> [--all|--houses]   (arms are independent; run side by side)
set -eu; T=$1; D=$2/v72-$3${4:-}; arm=$3; mode=${4:---all}; rm -rf "$D"; mkdir -p "$D"; cp -r "$T/custom_components" "$T/tests" "$T/tools" "$T/dev" "$T/hacs.json" "$D"; cd "$D"
python3 - "$arm" <<'P'
import sys; a=sys.argv[1]
p="custom_components/heatpump_optimizer/thermal_model.py"; s=open(p).read(); o="    if combi_val not in const.COMBI_STORE_VALUES:\n"; assert s.count(o)==1
if "A" in a: s=s.replace(o,'    if combi_val not in const.COMBI_STORE_VALUES or config.get(const.CONF_DHW_COMBI_TANK_TYPE) == "external_station":\n')
if "B" in a: s=s.replace(o,'    if combi_val not in const.COMBI_STORE_VALUES or combi_val == const.COMBI_STORE_LAYERED:\n')
if "C" in a: s=s.replace(o,'    if combi_val not in const.COMBI_STORE_VALUES or (combi_val == const.COMBI_STORE_LAYERED and config.get(const.CONF_DHW_COMBI_TANK_TYPE, "internal_coil") == "internal_coil"):\n')
open(p,"w").write(s)
p="tests/generality_matrix.py"; s=open(p).read(); o="            cfg[key] = val\n"; assert s.count(o)==1
if "fix" in a: s=s.replace(o,'            cfg[key] = const.COMBI_STORE_LAYERED if key == const.CONF_COMBI_STORE and val not in const.COMBI_STORE_VALUES else val\n'); open(p,"w").write(s)
P
s=$(date +%s); rc=0; PYTHONPATH=tests/hastub python3 tests/generality_matrix.py $mode > out.log 2>&1 || rc=$?
grep -iE "fail|passed|RESULT" out.log | tail -8 | cut -c1-300; echo "RESULT arm=$arm mode=$mode exit=$rc seconds=$(( $(date +%s)-s ))"
