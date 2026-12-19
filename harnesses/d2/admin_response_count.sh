#!/bin/bash
# docs/architecture.md "Why the version floor is where it is" states how many admin-only actions there are and how
# many of them return a response ("seven of those eight actions"). Counts both in services.py (the
# async_register_admin_service calls, and those passing supports_response) and compares.
# RESULT count_mismatch=<number of the two stated counts that differ from the code>
ROOT=${1:-.}
cd "$ROOT" && python3 -I - <<'PY'
import re
src = open('custom_components/heatpump_optimizer/services.py').read()
calls = re.findall(r'async_register_admin_service\(\s*hass,\s*DOMAIN,\s*(SERVICE_\w+),(.*?)\n    \)', src, re.S)
admin = len(calls); resp = sum('supports_response' in body for _, body in calls)
doc = ' '.join(open('docs/architecture.md').read().split())
words = {w: i for i, w in enumerate('zero one two three four five six seven eight nine ten eleven twelve'.split())}
m = re.search(r'so (\w+) of those (\w+) actions would lose the response', doc)
d_resp, d_admin = (words.get(m.group(1), -1), words.get(m.group(2), -1)) if m else (-1, -1)
print('code: admin', admin, 'with response', resp, '| doc: admin', d_admin, 'with response', d_resp)
print(f'RESULT count_mismatch={(admin != d_admin) + (resp != d_resp)}')
PY
