import sys
from pathlib import Path
P=Path('$PINS/u2'); A=P/sys.argv[1]/'tools/audit'; sys.dont_write_bytecode=True
sys.path.insert(0,str(A)); sys.path.insert(0,str(A/'archscore/planted'))
import cases
from archscore import vector, score
base=vector.measure(P/'tpin')
c=next(c for c in cases.cases() if c['id']=='rt_04zz1_dup_wrapsplit_uncharged')
t=cases.build(c,P/'tpin',P/('z_'+sys.argv[1]))
cur=vector.measure(t)
d=score.delta(base,cur)
print(sys.argv[1],c['label'],d['dS'],d['verdict'],d['admissible'],'dup',base['duplication_copies'],cur['duplication_copies'])
