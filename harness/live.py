"""The real lock, live PyPI, every automerge clause, switch on. usage: live.py <tree> <older HA version>
Rows: control; an added release nothing requires; an unrelated pin moved down. Each with PyPI's own digests."""
import importlib.util,json,sys,urllib.request
from pathlib import Path
T=Path(sys.argv[1]); s=importlib.util.spec_from_file_location("h",T/"tools/ci/ha_typing_bump.py"); h=importlib.util.module_from_spec(s); s.loader.exec_module(h)
lock=(T/h.LOCK_REL).read_text(); bud=json.loads((T/"tests/typing_budgets.json").read_text()); st=h.lock_stanzas(lock) if hasattr(h,"lock_stanzas") else {k:(sp.partition("==")[2],x) for k,sp,x in h.parse_stanzas(h.split_lock(lock)[1])}
cur=st["homeassistant"][0]; old=lock.replace(f"homeassistant=={cur} ",f"homeassistant=={sys.argv[2]} "); assert old!=lock
J=lambda u: json.load(urllib.request.urlopen(f"https://pypi.org/pypi/{u}/json",timeout=20))
def stanza(n,v): return f"{n}=={v} \\\n"+" \\\n".join(sorted(f"    --hash=sha256:{u['digests']['sha256']}" for u in J(f"{n}/{v}")["urls"]))+"\n"
H="1"*40; R="tvofi/heatpump_optimizer"; own=(T/".github/CODEOWNERS").read_text()
PR={"state":"open","draft":False,"mergeable":True,"user":{"login":h.AUTHOR,"type":"Bot","id":h.AUTHOR_ID},"head":{"ref":h.STANDING,"sha":H,"repo":{"full_name":R}},"base":{"ref":"main","repo":{"full_name":R}}}
def row(n,new):
    rc,rep=h.verify_bundle(old,new,"",bud,cur,docker_ver=cur)
    why=h.verify_automerge(PR,[{"filename":h.LOCK_REL,"status":"modified","previous_filename":None}],[{"sha":H}],old,new,bud,own,rep,0,"on",R,H,new)
    print(f"{n}: verify-bundle rc={rc} changed={rep.get('changed')} cooldown_ok={rep.get('cooldown_ok')} automerge refusals={why}",flush=True)
row("control",lock)
extra=next(n for n in("iniconfig","toolz","cowsay","blinker") if n not in st); v={"iniconfig":"2.0.0","toolz":"1.0.0","cowsay":"6.1","blinker":"1.8.2"}[extra]
row(f"added, required by nothing: {extra}",lock+stanza(extra,v))
req={h._dist_key(m.group(1)) for r in J(f"homeassistant/{cur}")["info"]["requires_dist"] if (m:=h._EXACT_REQ.match(r))}
n=0
for k in st:
    if k in req or k in("homeassistant","mypy","homeassistant-stubs","uv"): continue
    d=J(k)["releases"]; c=[x for x in d if d[x] and all(c in "0123456789." for c in x) and h._is_below(x,st[k][0]) and not any(u["yanked"] for u in d[x]) and any(u["packagetype"]=="bdist_wheel" and "none-any" in u["filename"] for u in d[x])]
    if not c: continue
    lo=max(c,key=lambda x:[int(i) for i in x.split(".")] if x[-1]!="." else [0]); lo=c[len(c)//2] if len(c)>2 else lo
    row(f"moved down, not in the target's own list: {k} {st[k][0]} -> {lo}",lock.replace(st[k][1]+"\n",stanza(k,lo))); n+=1
    if n==2: break
