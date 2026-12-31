import json,subprocess,os,re,shutil,concurrent.futures as cf
H=os.path.expanduser("~"); T=H+"/w/j2"; D="custom_components/heatpump_optimizer/dhw_charges.py"
fs=subprocess.run("git diff --name-only --diff-filter=AR f2d7113d32 6d1eb7ec38 -- tests/mutation_ledger",shell=True,cwd=T,capture_output=True,text=True).stdout.split()
def run(f):
    r=json.load(open(f"{T}/{f}")); new=re.search(r": [A-Z_]+ \(`(.*)`\) took",r["reason"],re.S).group(1); t=f"{H}/m/led-{os.path.basename(f)[:-5]}"
    shutil.rmtree(t,ignore_errors=True); os.makedirs(t); subprocess.run(f"git archive HEAD | tar -x -C {t}",shell=True,cwd=T,check=True)
    s=open(f"{t}/{D}").read(); old=r["old"]; assert s.count(old+"\n")==1,(f,s.count(old)); ind=re.match(" *",old).group()
    open(f"{t}/{D}","w").write(s.replace(old+"\n",ind+new.strip()+"\n"))
    p=subprocess.run(["python3",r["killed_by"]],cwd=t,capture_output=True,text=True,env={**os.environ,"PYTHONPATH":"tests/hastub"}); shutil.rmtree(t)
    return r["anchor"].split(":")[1],r["killed_by"],new.strip()[:70],"rc",p.returncode,"fails",len(re.findall(r"^ *FAIL ",p.stdout,re.M))
with cf.ThreadPoolExecutor(4) as e:
    for x in e.map(run,sorted(fs)): print(x,flush=True)
