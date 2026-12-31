# reviewer's own type faults: each must be seen by mypy --strict in the fresh environment
import subprocess, shutil, os, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
h=os.path.expanduser("~"); P="custom_components/heatpump_optimizer/"
F=[("control","", "", ""),
 ("no cast","coordinator.py",'cast("Mapping[str, list[dict[str, Any]]]", result[weather_entity]).get(','result[weather_entity].get('),
 ("cast to a wrong shape used as int","coordinator.py",'cast("Mapping[str, list[dict[str, Any]]]", result[weather_entity])','cast("Mapping[str, int]", result[weather_entity])'),
 ("schema: Coerce given to a selector form","services.py","def _option_hour(key: str) -> vol.All[int]:","def _option_hour(key: str) -> vol.All[str]:"),
 ("schema: unknown name","zone_flow.py","from .schema_lib import vol\n","from .schema_lib import vol\n_x = vol.NoSuchThing\n"),
 ("repair flow returns text","repairs.py","        return await self.async_step_confirm(user_input)","        return 'x'"),
 ("float(None)","services.py","        if setpoint is not None:\n","        if True:\n"),
 ("predictive_info unknown key","sensor.py",'info.get("pre_heat_urgency", 0)','info["no_such_key"]'),
 ("wrong EntityCategory","button.py","EntityCategory.","EntityCategory.X"),
]
def run(i):
    n,f,a,b=F[i]; d=f"{h}/pl/{i}"; os.makedirs(d+"/custom_components",exist_ok=True)
    shutil.copytree(f"{h}/wh/{P}",f"{d}/{P}",dirs_exist_ok=True)
    if f:
        p=f"{d}/{P}{f}"; s=open(p).read()
        if a not in s: return n,"NO MATCH"
        open(p,"w").write(s.replace(a,b,1))
    shutil.copytree(f"{h}/any-wh/cache",f"{d}/c",dirs_exist_ok=True)
    e={k:v for k,v in os.environ.items() if k not in("PYTHONPATH","MYPYPATH")}
    r=subprocess.run([h+"/vt/bin/python","-m","mypy","--strict","--python-version","3.14","--cache-dir",d+"/c",P],cwd=d,env=e,capture_output=True,text=True).stdout.splitlines()
    return n,r[-1],[x.split(P)[-1][:200] for x in r if "error:" in x][:2]
with ThreadPoolExecutor(3) as ex:
    for r in ex.map(run,range(len(F))): print(r,flush=True)
