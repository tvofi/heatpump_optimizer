"""pinmut.py <tree>: mutants of the pieces' pins, each in its own copy, judged by the pin functions called directly; prints the checks that turn false."""
import json,os,re,shutil,subprocess,sys,tempfile
from concurrent.futures import ThreadPoolExecutor
T=sys.argv[1]; P='custom_components/heatpump_optimizer/'
RHO="    rho = float(np.clip(float(e4c[:-1] @ e4c[1:]) / den, 0.0, 0.99)) if e4c.size > 1 and (den := float(e4c @ e4c)) > 0.0 else 0.0"
p3='_r12_p3_survivor_pins'; sid='_sidM_night_hold_tie'; late='_r12_late_repairs_pins'; s0='_r12_safety_s0_pins'
M=[('null',None,None,None,[p3,sid,late,s0,'_r12_batch_e_kill36_pins','_r12_batch_e_v13_pins']),
('ac2aab74','dhw_planner','            usable = headroom > 1e-6','            usable = headroom >= 1e-6',[p3]),
('45ad55d7','fabric_learning','np.clip(ua_hat / base_u, HOUSE_HEAT_LOSS_SCALE_MIN, HOUSE_HEAT_LOSS_SCALE_MAX)','(ua_hat / base_u)',[p3]),
('9ffc3787 lo','freq_control','if hz < max(1.0, float(hz_min))','if hz <= max(1.0, float(hz_min))',[p3]),
('9ffc3787 hi','freq_control','or hz > float(hz_max) * 1.05','or hz >= float(hz_max) * 1.05',[p3]),
('ece1b506 lo','repairs','not (0.001 <= factor <= 1000.0)','not (0.001 < factor <= 1000.0)',[p3]),
('ece1b506 hi','repairs','not (0.001 <= factor <= 1000.0)','not (0.001 <= factor < 1000.0)',[p3]),
('1152705b','sysid','    hold = max(q_hold, 0.0)','    hold = (q_hold)',[p3,sid]),
('c3677ae5 clamp','sysid',RHO,RHO.replace('np.clip(float(e4c[:-1] @ e4c[1:]) / den, 0.0, 0.99)','float(e4c[:-1] @ e4c[1:]) / den'),[p3]),
('c3677ae5 den>=0','sysid',RHO,RHO.replace('> 0.0 else','>= 0.0 else'),[p3]),
('c3677ae5 size>=1 (triaged equivalent)','sysid',RHO,RHO.replace('size > 1','size >= 1'),[p3]),
('de90014a off','sysid','    if not np.isfinite(cost3) or cost3 <= 0.0:','    if False:',[p3]),
('de90014a cost3<0 (triaged equivalent)','sysid','    if not np.isfinite(cost3) or cost3 <= 0.0:','    if not np.isfinite(cost3) or cost3 < 0.0:',[p3]),
('a6c27bbb off (triaged equivalent)','sysid','    if not bool(np.all(np.isfinite(x4))):','    if False:',[p3]),
('lift not averaged','valve_store','[circuit_total([q + zero] * n_sub) / n_sub for q, _ in circuits]','[q + zero for q, _ in circuits]',[late]),
('stale room used','coordinator','room_r.value if room_r.ok else None','room_r.value',[s0]),
('stale outdoor used','coordinator','out_r.value if out_r.ok else None','out_r.value',[s0]),
('feedback cap removed (houses finding 4)','pump_arbiter','for v in (_heat_ceiling_c(inp.config), _combi_heat_stop_c(inp)) if v is not None]','for v in (_heat_ceiling_c(inp.config),) if v is not None]',[s0]),
]
RUN='''import sys,json,traceback
sys.path[:0]=["tests/hastub","tests","custom_components"]
import guard_pins as g
for f in json.loads(sys.argv[1]):
    try: r=getattr(g,f)()
    except BaseException as e: print(f,"RAISES",type(e).__name__,str(e)[:160]); continue
    print(f,"all true" if (r is True or (isinstance(r,dict) and all(r.values()))) else "FALSE: "+(str([k[:110] for k,v in r.items() if not v]) if isinstance(r,dict) else repr(r)))
'''
def go(m):
    n,f,a,b,fs=m; d=tempfile.mkdtemp(prefix='pm'); shutil.rmtree(d)
    shutil.copytree(T,d,symlinks=True,ignore=shutil.ignore_patterns('.git','__pycache__','node_modules','docs','dev'))
    try:
        if f:
            q=f'{d}/{P}{f}.py'; t=open(q).read()
            if t.count(a)!=1: return n,f'NOT APPLIED ({t.count(a)})'
            open(q,'w').write(t.replace(a,b))
        r=subprocess.run([sys.executable,'-c',RUN,json.dumps(fs)],cwd=d,capture_output=True,text=True,timeout=900)
        return n,(r.stdout.strip() or 'NO OUTPUT '+r.stderr[-400:])
    finally: shutil.rmtree(d,ignore_errors=True)
with ThreadPoolExecutor(2) as ex:
    for n,o in ex.map(go,M): print('==',n,'\n'+o,flush=True)
