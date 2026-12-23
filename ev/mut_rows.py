"""Reviewer-built. The two guards features_inputs.py leaves open, against the driver each ledger row names. Usage: mut_rows.py <checkout>"""
import sys,os,subprocess,tempfile,shutil
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
R=Path(sys.argv[1]).resolve(); os.chdir(R); sys.path.insert(0,str(R/"tests")); import mutation_table as mt
F="custom_components/heatpump_optimizer/pump_signals.py"; src=(R/F).read_text()
S=[m for m in mt.anchor_sites(src,list(mt.candidates(R/F))) if m["line"] in (652,680) and m["kind"]=="GUARD_OFF"]
disp=mt.dispositions(mt.load_budgets())
def run(a):
    m,null=a; row=disp.get(m["anchor"]); 
    if not row: return f"NO-ROW {m['anchor']}"
    d=Path(tempfile.mkdtemp())
    subprocess.run(f"git -C {R} archive HEAD | tar -x -C {d}",shell=True,check=True)
    if not null:
        L=src.split("\n"); L[m["line"]-1]=m["new"]; (d/F).write_text("\n".join(L))
    try: r=subprocess.run([sys.executable,row["killed_by"]],cwd=d,env={**os.environ,"PYTHONPATH":"tests/hastub"},capture_output=True,text=True,timeout=900)
    except subprocess.TimeoutExpired: return "TIMEOUT "+m["anchor"]
    finally: shutil.rmtree(d)
    fl=[l.strip()[:120] for l in r.stdout.splitlines() if l.strip().startswith("FAIL")]
    return f"{'NULL' if null else 'MUTANT'} {m['anchor']} by {row['killed_by']} rc={r.returncode} fails={len(fl)} {fl[:1]} {r.stderr.strip().splitlines()[-1:] if r.returncode and not fl else ''}"
with ThreadPoolExecutor(3) as ex:
    for l in ex.map(run,[(m,False) for m in S]+[(S[0],True)]): print(l,flush=True)
print("DONE")
