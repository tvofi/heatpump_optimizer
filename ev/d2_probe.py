import subprocess,os,re
S=os.environ['S'];T=S+'/mut'
src='''def _t_a(b):
    return b.get("q") or {}
def _t_b(b):
    return b.get("q") or b.get("r") or {}
def _t_c():
    return {"optimization_status": "not_run", "solve_n": 0, "n_keys": 0, "x_ms": 0, "k_count": 0, "n_": 0, "z_s": 0, "e_kwh": 0}
'''
def run():
    o=subprocess.run(['python3','tools/audit/classes/n_silent_zero.py'],cwd=T,capture_output=True,text=True).stdout
    return o.splitlines()[-1],[l for l in o.splitlines() if 'zz_plant' in l]
print('null',run())
for d in ('tools/replay','tools/plan','tools/audit/seat'):
    p=f'{T}/{d}/zz_plant.py';open(p,'w').write(src);print(d,*run(),sep='\n  ');os.remove(p)
