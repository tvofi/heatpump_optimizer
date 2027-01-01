import sys
from pathlib import Path
P=Path('$PINS/u2'); sys.path.insert(0,str(P/'new/tools/audit')); sys.dont_write_bytecode=True
from archscore import vector, score
from archscore.metrics import footprint
for on in (True,False):
    footprint.PACKING_UNITS=on
    d=score.delta(vector.measure(P/'tpin'),vector.measure(P/'c_a1_G2_dedupe'))
    print('C25',on,d['verdict'],d['dS'],d['terms'])
