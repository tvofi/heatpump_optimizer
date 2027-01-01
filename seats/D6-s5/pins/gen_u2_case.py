import sys,json
from pathlib import Path
P=Path('$PINS/u2'); A=Path('$TREE/tools/audit/archscore')
sys.path.insert(0,str(A.parent)); sys.path.insert(0,str(A/'planted')); sys.dont_write_bytecode=True
import cases
from archscore import vector, score
base=vector.measure(P/'tpin')
for c in cases.cases():
    if c['id'] in ('a1_G2_dedupe','rt_04zz1_dup_wrapsplit_uncharged'):
        t=cases.build(c,P/'tpin',P/('c_'+c['id']))
        d=score.delta(base,vector.measure(t))
        print(c['id'],d['dS'],d['verdict'],d['admissible'],d['terms'],'dup',base['duplication_copies'],'->',base['duplication_copies'] if 'duplication_copies' not in d['terms'] else 'moved')
