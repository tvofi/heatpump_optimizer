import subprocess,sys,shutil,os,re,time
from concurrent.futures import ThreadPoolExecutor
H=os.path.expanduser('~'); src=H+'/w/head/custom_components/heatpump_optimizer/pump_arbiter.py'; s=open(src).read()
M={'baseline':('',''),
'm1 side removed':("    return out if barred else under\n","    return out\n"),
'm2 memory ignored':("    return out if barred else under\n","    return under\n"),
'm3 memory 2 days':("FEEDBACK_STOP_MEMORY = timedelta(days=1)","FEEDBACK_STOP_MEMORY = timedelta(days=2)"),
'm4 bar margin doubled':("level - under > gap - FEEDBACK_DOWN_K","level - under > gap - 2 * FEEDBACK_DOWN_K"),
'm5 low limit dropped':("lo=least, hi=hi)))","hi=hi)))"),
'm6 outage learns':("        rec.ask_k = None  # the pump gets no target","        pass  # the pump gets no target"),
'm7 start lift nearest':('lift = _bounded(inp, "space_setpoint", start_c, lo=start_c)','lift = _bounded(inp, "space_setpoint", start_c)'),
'm8 stop bound 0.5':("rec.gap_k > FEEDBACK_DOWN_K + FEEDBACK_GATE_CLEAR_K","rec.gap_k > 0.5"),
'm9 side off raw reading':("if out is None or not rec.w_c < level <= out:","if out is None or not rec.w_c < level - held.offset_k <= out:")}
def run(i):
    n,(a,b)=i; d=f"{H}/mut/{n.split()[0]}"; shutil.rmtree(d,ignore_errors=True)
    subprocess.run(['git','-C',H+'/w/head','worktree','add','-q','--detach','--force',d,'e88fae268bbec8c01824c9e30b0af04099079a86'],check=True)
    if a: assert s.count(a)==1,(n,s.count(a)); open(d+'/custom_components/heatpump_optimizer/pump_arbiter.py','w').write(s.replace(a,b))
    t=time.time(); p=subprocess.run([sys.executable,'tests/features_actuation.py'],cwd=d,env={**os.environ,'PYTHONPATH':'tests/hastub'},capture_output=True,text=True)
    o=p.stdout+p.stderr; f=[l for l in o.splitlines() if re.search(r'\bFAIL\b',l)]
    print(f"{n}: rc={p.returncode} {time.time()-t:.0f}s fails={len(f)}",*[x.strip()[:150] for x in f[:3]],sep='\n    ',flush=True)
with ThreadPoolExecutor(2) as e: list(e.map(run,M.items()))
