#!/bin/bash
cd /tmp/rv; F=custom_components/heatpump_optimizer/coordinator.py; B=004cfc929684a08173d725982f3a46b80a9ab750
echo "== NULL: production coordinator.py at merge base $B, head tests"
git show $B:$F > $F; /tmp/claude-0/K.sh
echo "== FINDER HARNESS at base coordinator"
PYTHONPATH=tests/hastub timeout 200 python3 dev/audit/rounds/round11/D14/s3/reap_lock.py 2>&1 | tail -15
git checkout -q $F
echo "== FINDER HARNESS at head"
PYTHONPATH=tests/hastub timeout 200 python3 dev/audit/rounds/round11/D14/s3/reap_lock.py 2>&1 | tail -15
echo "== M7 series STMT_DEL (return ForecastSeries -> return None) K2"
python3 - <<'PY'
p='custom_components/heatpump_optimizer/coordinator.py'; s=open(p).read()
old='        return ForecastSeries(\n            prices=self.prices,'
assert s.count(old)==1; open(p,'w').write(s.replace(old,'        return None\n        return ForecastSeries(\n            prices=self.prices,'))
PY
git diff -U0 $F | grep '^[+-] '
PYTHONPATH=tests/hastub timeout 400 python3 tests/features_plan.py 2>&1 | grep -E "FAIL|PASSED|FAILED" | head -8
git checkout -q $F
echo "== K2 at head under kernels"
bash tools/audit/seat/cloud-setup.sh --kernels env PYTHONPATH=tests/hastub python3 tests/features_plan.py 2>&1 | grep -vE "^  ok " | tail -25
git status --short
echo DONE
