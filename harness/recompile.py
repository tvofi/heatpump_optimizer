import importlib.util,re,sys
from pathlib import Path
T=Path(sys.argv[1]); s=importlib.util.spec_from_file_location("h",T/"tools/ci/ha_typing_bump.py"); h=importlib.util.module_from_spec(s); s.loader.exec_module(h)
lock=(T/h.LOCK_REL).read_text(); hd,b=h.split_lock(lock); st=h.parse_stanzas(b)
# drop all but one hash of an unchanged pin, as if its other files were uploaded later
k,spec,txt=next(x for x in st if x[0]=="aiohttp"); hs=re.findall(r"--hash=sha256:\w+",txt); small=f"{spec} \\\n    {hs[0]}"
old=lock.replace(txt,small); assert old!=lock
w=Path("w"); w.mkdir(exist_ok=True); (w/"old").write_text(old)
cur=h._typing_ruler().lock_pins(lock)["homeassistant"]; print("lock homeassistant",cur,"aiohttp hashes in the old lock",1,"of",len(hs))
old2=old.replace(f"homeassistant=={cur}",f"homeassistant=={sys.argv[2]}"); (w/"old").write_text(old2)
new=h.compile_lock(w/"old",T/"tests/typing_budgets.json",cur,"uvv/bin/uv",w/"new")
n=next(x for x in h.parse_stanzas(h.split_lock(new)[1]) if x[0]=="aiohttp"); print("after compile:",n[1],len(re.findall("--hash",n[2])),"hashes")
rc,rep=h.verify_bundle(old2,new,"",__import__("json").loads((T/"tests/typing_budgets.json").read_text()),cur,docker_ver=cur)
print("verify-bundle rc",rc,"changed",rep["changed"],"cooldown_ok",rep["cooldown_ok"],"removed",rep.get("removed_pins"),"below",rep.get("below_required"))
