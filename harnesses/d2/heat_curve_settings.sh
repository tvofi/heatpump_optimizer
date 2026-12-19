#!/bin/bash
# docs/heat-curve.md "Options" states "All N settings live on the options page Heat curve control". Counts the
# heat_curve fields in config_flow.py's field registry (_F("heat_curve", ...)) and compares.
# RESULT settings_gap=<registry count - stated count>
ROOT=${1:-.}
cd "$ROOT" && python3 -I - <<'PY'
import re
n = len(re.findall(r'^\s*_F\("heat_curve",', open('custom_components/heatpump_optimizer/config_flow.py').read(), re.M))
doc = ' '.join(open('docs/heat-curve.md').read().split())
words = {w: i for i, w in enumerate('zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen'.split())}
m = re.search(r'All (\w+) settings live on the options page', doc)
d = words.get(m.group(1), -1) if m else -1
print('registry heat_curve fields', n, '| doc states', d)
print(f'RESULT settings_gap={n - d}')
PY
