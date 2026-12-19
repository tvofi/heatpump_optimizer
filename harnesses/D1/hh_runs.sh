#!/bin/bash
# Three readings of tests/harness_headers.py in the private clone.
set -u
T=$(dirname "$0")/tree; O=$(cd "$(dirname "$0")" && pwd)
cd "$T"
export PYTHONPATH=tests/hastub:custom_components:tests
git checkout -q -f --detach 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674
python3 tests/harness_headers.py > "$O/hh_before.log" 2>&1; echo "rc=$?" >> "$O/hh_before.log"
# Perturbation: (a) control -- one digit in a round live header; (b) a dev/audit/harnesses
# harness declares live-header and carries a wrong EXPECTED value.
sed -i 's/^    RESULT cells=12$/    RESULT cells=13/' dev/audit/rounds/round3/D2/dst_window_factors.py
sed -i 's/^    EXPECTED RESULT age_polling_silent_flagged=True$/    EXPECTED RESULT age_polling_silent_flagged=False\nlive-header/' dev/audit/harnesses/d15_bundle_reads.py
git diff --stat > "$O/hh_perturb.diff"; git diff >> "$O/hh_perturb.diff"
python3 tests/harness_headers.py > "$O/hh_after.log" 2>&1; echo "rc=$?" >> "$O/hh_after.log"
# Fix reading: discovery and declared_live also glob dev/audit/harnesses.
python3 - <<'PY'
import re
p='tests/harness_headers.py'; s=open(p).read()
old='for p in (ROOT / "dev" / "audit" / "rounds").glob("round*/D*/*.py")'
new='for p in [*(ROOT / "dev" / "audit" / "rounds").glob("round*/D*/*.py"), *(ROOT / "dev" / "audit" / "harnesses").glob("*.py")]'
assert s.count(old)==2; open(p,'w').write(s.replace(old,new))
PY
python3 tests/harness_headers.py > "$O/hh_fix.log" 2>&1; echo "rc=$?" >> "$O/hh_fix.log"
git checkout -q -f --detach 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674
