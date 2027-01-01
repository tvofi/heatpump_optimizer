# h74 --real on homeassistant 2025.6.0 with pycares<5 (the venv's newer pycares breaks aiodns, unrelated to the finding). Run from the tree root after real_ha.sh.
v=$HOME/work/venv-2025.6.0
uv pip install -q -p $v/bin/python 'pycares<5' || { echo INSTALL-FAILED; exit 1; }
$v/bin/python dev/audit/rounds/round13/D12/s1-twin/h74_ha2026_mqtt_import.py --real
