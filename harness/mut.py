import subprocess, shutil, os
from concurrent.futures import ThreadPoolExecutor
h=os.path.expanduser("~"); P="custom_components/heatpump_optimizer/"
M=[("schema_lib typed as voluptuous",P+"schema_lib.py","import probatio as vol","import voluptuous as vol","mypy"),
("store imports from helpers.storage",P+"store.py","from homeassistant.exceptions import UnsupportedStorageVersionError","from homeassistant.helpers.storage import UnsupportedStorageVersionError","mypy"),
("predictive_info dict[str, object]",P+"payload.py","    predictive_info: PredictiveInfo","    predictive_info: dict[str, object]","mypy"),
("check_pins takes any homeassistant","tests/typing_ruler.py","pin is not None and got == pin","pin is not None","src"),
("third_party versioned","tests/typing_budgets.json",'"homeassistant",','"homeassistant==2026.12.4",',"src"),
("lock loses homeassistant","tests/requirements-typing.txt","homeassistant==2026.12.4 \\","homeassistantx==2026.12.4 \\","src"),
("control","tests/typing_ruler.py","","","src")]
def run(i):
    n,f,a,b,k=M[i]; d=f"{h}/mu/{i}"
    if not os.path.exists(d): shutil.copytree(h+"/wh",d,ignore=shutil.ignore_patterns(".git","dev","node_modules"))
    p=f"{d}/{f}"; s=open(p).read()
    if a: assert a in s,n; open(p,"w").write(s.replace(a,b,1))
    e={x:v for x,v in os.environ.items() if x not in("PYTHONPATH","MYPYPATH","HPO_TYPING_PYTHON")}
    if k=="mypy":
        c=d+"/.cc"; shutil.copytree(f"{h}/any-wh/cache",c,dirs_exist_ok=True)
        return n,subprocess.run([h+"/vt/bin/python","-m","mypy","--strict","--python-version","3.14","--cache-dir",c,P],cwd=d,env=e,capture_output=True,text=True).stdout.splitlines()[-1]
    r=subprocess.run(["python3","tests/typing_ruler.py"],cwd=d,env=e,capture_output=True,text=True)
    return n,r.returncode,[l.strip()[:170] for l in (r.stdout+r.stderr).splitlines() if "FAIL" in l or "Error" in l][:4]
with ThreadPoolExecutor(3) as ex:
    for r in ex.map(run,range(len(M))): print(r,flush=True)
