#!/bin/bash
# usage: mut.sh <tree-dir> ; applies each mutant to drift.py in place, runs features_model.py, restores
cd "$1"; F=custom_components/heatpump_optimizer/drift.py; cp $F /tmp/drift.orig.$$
run(){ name=$1; ln=$2; from=$3; to=$4
  cp /tmp/drift.orig.$$ $F
  python3 - "$F" "$ln" "$from" "$to" <<'PY'
import sys; p,ln,a,b=sys.argv[1],int(sys.argv[2]),sys.argv[3],sys.argv[4]
L=open(p).read().split('\n'); assert a in L[ln-1], (ln,L[ln-1]); L[ln-1]=L[ln-1].replace(a,b,1); open(p,'w').write('\n'.join(L))
PY
  out=$(PYTHONPATH=tests/hastub timeout 120 python3 tests/features_model.py 2>&1); rc=$?
  echo "== $name rc=$rc"; echo "$out" | grep -iE 'FAIL|PASSED' | head -6
}
run NULL 228 "self.stat >= self.threshold" "self.stat >= self.threshold"
run L228_CMP_BOUND 228 "self.stat >= self.threshold" "self.stat > self.threshold"
run L236_CMP_BOUND 236 "self.stat <= release_at" "self.stat < release_at"
run L304_GUARD_OFF 304 "if not self.tripped:" "if False:"
run L310_RETURN_DEL 310 "return False" "pass"
cp /tmp/drift.orig.$$ $F; rm /tmp/drift.orig.$$
