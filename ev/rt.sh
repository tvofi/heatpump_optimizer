#!/bin/bash
cd $HOME/rev; export PYTHONPATH=tests/hastub:custom_components:tests
python3 - <<'PY'
import os
s=open('tests/features.py').read(); e="# --- R11-SEAM-learners: one freeze predicate"
i=s.rindex("\n",0,s.index(e))+1
open('tests/_rt_features.py','w').write(s[:i]+open(os.path.expanduser('~/drv/rt_snip.py')).read()+"\n"+s[i:])
PY
timeout 600 python3 -c "
import sys; sys.path.insert(0,'tools/audit/seat'); import features_block as f
sys.exit(f._main(['--prelude', open('$HOME/pre/sk.py').read() and \"exec(open('$HOME/pre/sk.py').read())\", '# --- R11-OWNER-STEP-KICK: the step-start kick', '# --- R11-SEAM-learners: one freeze predicate'], path='tests/_rt_features.py'))" 2>&1 | grep -E "RT |FAIL|PASSED|Error"; rm -f tests/_rt_features.py
