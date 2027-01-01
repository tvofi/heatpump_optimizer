# h74 --real on the two Home Assistant versions the finding names, each in a fresh venv without paho-mqtt. Run from the tree root (copy without ._ files).
for pair in 2026.12.4:3.14 2025.6.0:3.13; do
  ha=${pair%:*}; py=${pair#*:}; v=$HOME/work/venv-$ha
  uv venv -q --clear -p $py $v && uv pip install -q -p $v/bin/python homeassistant==$ha $(python3 -c 'import json;print(*json.load(open("custom_components/heatpump_optimizer/manifest.json"))["requirements"])') || { echo "INSTALL-FAILED $ha"; continue; }
  echo "== homeassistant $ha, paho installed: $($v/bin/python -c 'import importlib.util as u;print(u.find_spec("paho") is not None)')"
  $v/bin/python dev/audit/rounds/round13/D12/s1-twin/h74_ha2026_mqtt_import.py --real
done
