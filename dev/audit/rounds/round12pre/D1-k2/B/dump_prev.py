"""Helper for prev_release.py (not a harness): run from the root of a detached worktree at the
previous release (v10.4.21); writes every store's record, saved by that release's real savers
(tests/finite_boundary.py:_a4_seed), to the JSON file named by argv[1] (under $TMPDIR).
Command:  PYTHONPATH=tests/hastub python3 <path>/dump_prev.py $TMPDIR/prev_seed.json
Baseline SHA of the consumer: 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674.
"""
import sys,json,contextlib,io,os
sys.path.insert(0,'tests'); sys.path.insert(0,'tests/hastub'); sys.path.insert(0,'custom_components')
with contextlib.redirect_stdout(io.StringIO()):
    import finite_boundary as fb
s=fb._a4_seed()
json.dump(s, open(sys.argv[1],'w'))
print(len(s))
