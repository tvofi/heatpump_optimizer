import subprocess,shutil,os,sys
os.environ["PYTHONPATH"]="tests/hastub"
from concurrent.futures import ThreadPoolExecutor
H=os.path.expanduser("~"); SRC=H+"/wt"
RS,ST,BJ="tests/run.sh","tests/stress.py","tests/stress_budgets.json"
M=[("control","both",None,None,None),
("a_always_skip","ent",RS,"&& ! printf '%s\\n' \"$_stress_diff\" | grep -Eq '^tests/(stress\\.py|stress_budgets\\.json)$'; then","; then"),
("a_drop_budgets","ent",RS,"^tests/(stress\\.py|stress_budgets\\.json)$","^tests/(stress\\.py)$"),
("a_drop_stress","ent",RS,"^tests/(stress\\.py|stress_budgets\\.json)$","^tests/(stress_budgets\\.json)$"),
("a_drop_no_renames","ent",RS,"diff --no-renames --name-only \"${_stress_base}","diff --name-only \"${_stress_base}"),
("a_two_dot","ent",RS,"\"${_stress_base}...HEAD\"","\"${_stress_base}..HEAD\""),
("a_always_run","ent",RS,"&& ! printf '%s\\n' \"$_stress_diff\" | grep","&& printf '%s\\n' \"$_stress_diff\" | grep"),
("a_fail_open","ent",RS,"...HEAD\" 2>/dev/null)","...HEAD\" 2>/dev/null || true)"),
("a_ignore_full","ent",RS,"= pull_request ] && [ \"$GATE_SCOPE\" != full ]; then\n    local","= pull_request ]; then\n    local"),
("a_default_base_only","ent",RS,"${GATE_SCOPE_BASE:-origin/main}\" _stress_diff","origin/main\" _stress_diff"),
("b_floor_zero","str",ST,"MIN_RSS_ATTRIB_MB = 1.0","MIN_RSS_ATTRIB_MB = 0.0"),
("b_floor_0_5","str",ST,"MIN_RSS_ATTRIB_MB = 1.0","MIN_RSS_ATTRIB_MB = 0.5"),
("b_floor_le","str",ST,"float(entry[field]) < MIN_RSS","float(entry[field]) <= MIN_RSS"),
("b_wrong_field","str",ST,'elif (field == "rss_attrib_mb"','elif (field == "ratio"'),
("b_budget_row_lowered","str",BJ,'"summer/1z/space/valve": {\n    "ratio": 1.54,\n    "rss_attrib_mb": 1.0','"summer/1z/space/valve": {\n    "ratio": 1.54,\n    "rss_attrib_mb": 0.4'),
("c_factor_1_10","str",ST,'"STRESS_SWEEP_BASE_FACTOR", "1.05"','"STRESS_SWEEP_BASE_FACTOR", "1.10"'),
("c_factor_1_00","str",ST,'"STRESS_SWEEP_BASE_FACTOR", "1.05"','"STRESS_SWEEP_BASE_FACTOR", "1.00"'),
("c_always_fallback","str",ST,"    if base_total > 0.0:\n        ratio","    if False:\n        ratio"),
("c_same_host_always_ok","str",ST,"ok = ratio <= SWEEP_BASE_FACTOR","ok = True"),
("c_inverted_ratio","str",ST,"ratio = head_total / base_total","ratio = base_total / head_total"),
("c_fallback_always_ok","str",ST,"ok = sweep_ratio <= SWEEP_BUDGET_RATIO","ok = True"),
("c_drop_finite_base","str",ST,"            and np.isfinite(base_ms)\n",""),
("c_drop_positive_got","str",ST,"            and got_ms > 0.0\n",""),
("c_drop_blind_guard","str",ST,"if SWEEP_BASE_FACTOR >= SWEEP_BASE_TARGET:","if False:"),
("c_call_site_disconnected","str",ST,"        _sweep_ok,\n        _sweep_detail,","        True,\n        _sweep_detail,"),
]
def go(m):
    n,w,f,a,b=m; d=f"{H}/mutants/{n}"; shutil.rmtree(d,ignore_errors=True); os.makedirs(d)
    subprocess.run(f"git -C {SRC} archive HEAD | tar -x -C {d}",shell=True,check=True)
    if f:
        t=open(f"{d}/{f}").read()
        if t.count(a)!=1: return n,f"BAD-MUTANT count={t.count(a)}",""
        open(f"{d}/{f}","w").write(t.replace(a,b))
    o=[];rc=0
    for k in (["stress","ent"] if w=="both" else ["stress" if w=="str" else "ent"]):
        r=subprocess.run([sys.executable,H+"/ev/tools/mutdrive.py",d,k],capture_output=True,text=True,timeout=200)
        rc|=r.returncode; o.append(r.stdout[-1500:]+r.stderr[-700:])
    shutil.rmtree(d,ignore_errors=True)
    return n,("SURVIVED" if rc==0 else "KILLED") if f else ("GREEN" if rc==0 else "RED"),"\n".join(o)
with ThreadPoolExecutor(4) as ex: rs=list(ex.map(go,M))
with open(H+"/ev/mutants.txt","w") as fh:
    fh.write("head 4be447b997eb4ed15da2a274957a7c49b31ef61d\n")
    for n,s,o in rs: fh.write(f"== {n}: {s}\n{o}\n")
for n,s,o in rs: print(n,s, o[-400:] if n=="control" or "BAD" in s or "Traceback" in o else "")
