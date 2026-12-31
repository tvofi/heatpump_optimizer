"""Would 'an added pin must be named in requires_dist of a pin in the lock' refuse the real lock's own pins?"""
import importlib.util,json,re,sys,urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
T=Path(sys.argv[1]); s=importlib.util.spec_from_file_location("h",T/"tools/ci/ha_typing_bump.py"); h=importlib.util.module_from_spec(s); s.loader.exec_module(h)
p=h._typing_ruler().lock_pins((T/h.LOCK_REL).read_text())
def f(kv):
    try: return kv[0],json.load(urllib.request.urlopen(f"https://pypi.org/pypi/{kv[0]}/{kv[1]}/json",timeout=20))["info"]["requires_dist"]
    except Exception as e: return kv[0],type(e).__name__
with ThreadPoolExecutor(8) as ex: r=dict(ex.map(f,p.items()))
bad={k:v for k,v in r.items() if isinstance(v,str)}
named={h._dist_key(re.match(r"[A-Za-z0-9._-]+",d).group(0)) for v in r.values() if isinstance(v,list) for d in v}
print(len(p),"pins; unread",bad,"; requires_dist null:",sorted(k for k,v in r.items() if v is None)); print("named by no other pin:",sorted(set(p)-named)); print("iniconfig named:", "iniconfig" in named)
