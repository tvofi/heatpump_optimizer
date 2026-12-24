#!/bin/bash
# measure.sh: per tree, one line of structure metrics against the budgets and one line of the score vector. Python 3.13+, numpy.
cd "$(dirname "$0")" || exit 1
for t in ${1:-base P1 P1P3 P5 P4 P3}; do
python3 - "$t" <<'PY'
import ast,json,os,sys
t=sys.argv[1]; root=os.path.abspath(t); m=json.load(open(root+'/tests/seam_map.json'))
s=ast.parse(open(root+'/custom_components/heatpump_optimizer/coordinator.py').read())
have={n.name for c in s.body if isinstance(c,ast.ClassDef) and c.name=='HeatPumpOptimizerCoordinator' for n in c.body if hasattr(n,'name')}
top={'coordinator.'+n.name for n in s.body if hasattr(n,'name')}
gone=[k for k in m['seams'] if k not in have|top]; new=sorted(have-set(m['seams']))
for k in gone: m['seams'].pop(k)
for k in new: m['seams'][k]='core'
json.dump(m,open(root+'/tests/seam_map.json','w'))
sys.path.insert(0,root+'/tests'); import structure
r=structure.measure()['metrics']; b=json.load(open(root+'/tests/structure_budgets.json'))
print('STRUCTURE',t,json.dumps({k:r[k] for k in sorted(r)}),'OVER',json.dumps({k:[b[k],r[k]] for k in b if k in r and r[k]>b[k]}),'seams gone',gone,'new',new,flush=True)
PY
echo "VECTOR $t $(python3 "$t/tools/audit/archscore/vector.py" "$t")"
done
ls base/tools/audit/archscore/score.py && python3 base/tools/audit/archscore/score.py --help | head -20
