import sys,os,json; os.chdir(sys.argv[1]); sys.path[:0]=['dev/audit/harnesses','.','tests','custom_components','tests/hastub']
import numpy as np, r13_hot_water_step as H
from concurrent.futures import ProcessPoolExecutor
def f(j):
    r=H.row(j); return r['dhw'],r['space'],r['cpu']
if __name__=='__main__':
    js=[(h,1) for s in ('own','stores','starts','hysteresis','due') for h in H.houses(s)[::13]]
    with ProcessPoolExecutor(2) as ex: json.dump(list(ex.map(f,js)),open(sys.argv[2],'w'))
