#!/usr/bin/env bash
# features_plan.py's battery comment says a tank store loses "to a fixed 20 °C";
# battery.py hands tank stores a configured room (buffer_room_temp, tank_room_temp,
# a store's ambient_c), whose default is 20.
ROOT="${1:-.}"
python3 -I - "$ROOT" <<'PY'
import re, sys, pathlib
root = pathlib.Path(sys.argv[1])
t = (root / "tests/features_plan.py").read_text()
says_fixed = bool(re.search(r"#[^\n]*losing to a fixed 20", t))
b = (root / "custom_components/heatpump_optimizer/battery.py").read_text()
configured = len(re.findall(r"ambient_temperature=(?:params\.(?:buffer_room_temp|tank_room_temp)|store\.ambient_c)", b))
print(f"comment_says_fixed_20={says_fixed} battery_tank_rows_reading_configured_room={configured}")
print(f"RESULT contradicted={int(says_fixed and configured > 0)}")
PY
