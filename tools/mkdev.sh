# builds tests/_sl_dev.py (untracked, removed after use) in the snapshot-free tree
cd $REPO
python3 - <<'P'
import os
t=open('tests/features_surface.py').read()
a=t.index('R.section("D1-s2-71 (#5143)'); rows=t.index('_ss_rows = _asyncio.run(_ss_all())'); n=t.index('R.section("R13-SEAM-LIFECYCLE'); e=t.rindex('sys.exit(R.close(')
head=t[:t.index('R = Results()')] if 'R = Results()' in t else None
pre='''import sys, pathlib, dataclasses, ast as _cr_ast
sys.path[:0]=[str(pathlib.Path(__file__).parent), str(pathlib.Path(__file__).parent.parent/'custom_components')]
from datetime import datetime, timedelta, timezone
import numpy as np
from harness import FakeEntry, FakeHass, FakeState, Results
R=Results('dev')
_CR_PKG=pathlib.Path(__file__).parent.parent/'custom_components'/'heatpump_optimizer'
'''
open(os.path.expanduser('~/sl_dev.py'),'w').write(pre.replace('pathlib.Path(__file__).parent.parent','pathlib.Path("$REPO")').replace('pathlib.Path(__file__).parent','pathlib.Path("$REPO/tests")')+t[a:rows]+t[n:e]+'\nsys.exit(R.close("dev"))\n')
P
PYTHONPATH=tests/hastub timeout 110 python3 $HOME/sl_dev.py > $HOME/sl_dev.log 2>&1; echo rc=$?; grep -E '^\s*(ok|FAIL)' $HOME/sl_dev.log | cut -c1-700; tail -6 $HOME/sl_dev.log | cut -c1-300
