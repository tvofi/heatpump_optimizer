"""Reviewer's own cases against tools/ci/ha_typing_bump.py. usage: attack.py <tree>"""
import importlib.util,sys,io,json,inspect,urllib.error
from datetime import datetime,timedelta,timezone
from pathlib import Path
T=Path(sys.argv[1]); s=importlib.util.spec_from_file_location("h",T/"tools/ci/ha_typing_bump.py"); h=importlib.util.module_from_spec(s); s.loader.exec_module(h)
NOW=datetime(2026,12,30,12,tzinfo=timezone.utc); A,B="a"*64,"b"*64
BUD={"ruler":{"mypy":"2.4.1","homeassistant_stubs":"2026.9.3","third_party":["aiohttp"]}}
P=lambda n,v,x=A:f"{n}=={v} \\\n    --hash=sha256:{x}\n"
OLD="# head\n\n"+P("aiohttp","3.14.5")+P("homeassistant","2026.12.4")+P("homeassistant-stubs","2026.9.3")+P("mypy","2.4.1")+P("zeroconf","1.0")
NEW=OLD.replace("2026.12.4","2026.12.5")
class R:
    def __init__(s,b): s.status=200; s.b=json.dumps(b).encode()
    def read(s): return s.b
    def __enter__(s): return s
    def __exit__(s,*a): return False
def body(ages,yanked=False,req=()):
    return {"info":{"yanked":yanked,"requires_dist":list(req)},"urls":[{"packagetype":"bdist_wheel","filename":f"x-1-{i}-py3-none-any.whl","digests":{"sha256":A},"yanked":yanked,"upload_time_iso_8601":(NOW-timedelta(hours=a)).isoformat()} for i,a in enumerate(ages)]}
def op(routes):
    def f(req,timeout=0):
        u=req.full_url
        for k,v in routes.items():
            if k in u: return R(v)
        raise urllib.error.HTTPError(u,404,"",{},io.BytesIO())
    return f
def vb(new,routes=None,target="2026.12.5",old=OLD): return h.verify_bundle(old,new,"",BUD,target,now=NOW,opener=op(routes or {"homeassistant/":body([80])}))
H="1"*40; REPO="o/r"
PR={"state":"open","draft":False,"mergeable":True,"user":{"login":"hpo-author[bot]","type":"Bot","id":331381602},"head":{"ref":h.STANDING,"sha":H,"repo":{"full_name":REPO}},"base":{"ref":"main","repo":{"full_name":REPO}}}
F=[{"filename":h.LOCK_REL,"status":"modified","previous_filename":None}]
def va(new,rep,var="on",checked=None,target_old=OLD,**k):
    a=[PR,k.get("files",F),k.get("commits",[{"sha":H}]),target_old,new,BUD,"/x @o\n",rep,k.get("mypy",0),var,REPO]
    if "head" in inspect.signature(h.verify_automerge).parameters: a+=[k.get("head",H),checked or new]
    return h.verify_automerge(*a)
def show(n,rc,rep,new,**k): print(f"{n}: verify-bundle rc={rc} changed={sorted(rep.get('changed',{}))} cooldown_ok={rep.get('cooldown_ok')} | automerge refusals={va(new,rep,**k)}")
rc,rep=vb(NEW); show("control good",rc,rep,NEW)
print("-- first review's cases")
print("N3 'ON':",va(NEW,rep,"ON"),"| ' on':",va(NEW,rep," on"))
g=NEW.replace(P("zeroconf","1.0"),""); r=vb(g); show("N4 removed pin",*r,g)
r=vb(NEW,{"homeassistant/":body([80],req=["zeroconf==1.1"])}); show("N4 below",*r,NEW)
print("F1 armed+switch off ->",(lambda f:f({**PR,'auto_merge':{}},"2026.12.5","2026.12.5",0,*([True,False] if len(inspect.signature(f).parameters)>4 else [])))(h.decide_pr_action))
print("-- hidden or replaced content")
c=NEW+"# note \\\n--extra-index-url https://evil.invalid/simple\n"; r=vb(c); show("A1 option line behind a comment ending in backslash",*r,c)
c=NEW+"--extra-index-url https://evil.invalid/simple\n"; r=vb(c); show("A1 control, plain option line",*r,c)
c=NEW.replace(P("zeroconf","1.0"),P("zeroconf","1.0",B)); r=vb(c); show("A2 new hash on an unchanged pin",*r,c)
r=vb(NEW,{"homeassistant/":body([80,0.1])}); show("A3 file added to the release 6 min ago, first file 80 h old",*r,NEW)
c=NEW.replace(A,B); r=vb(c); show("A4 no hash equals PyPI's digest",*r,c)
print("-- target")
c=OLD.replace("2026.12.4","2026.12.1"); st=h.check_release(OLD,"2026.12.1",opener=op({"homeassistant/":body([999])})); print("A5 older target: check-release",st); r=vb(c,{"homeassistant/":body([999])},"2026.12.1"); show("A5 older target",*r,c)
print("-- runs that never reach land")
print("A6 yanked after approval: check-release",h.check_release(OLD,"2026.12.5",opener=op({"homeassistant/":body([80],True)}))[0]," verify-bundle rc",vb(NEW,{"homeassistant/":body([80],True)})[0])
print("A6 stable rolled back: check-release",h.check_release(OLD,"2026.12.4")[0]," unread:",h.check_release(OLD,"")[0])
