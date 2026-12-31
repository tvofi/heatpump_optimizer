"""Reviewer 3's own cases. usage: mine.py <tree>. Bundle and land(), new code only."""
import sys,runpy,io,contextlib,copy
from pathlib import Path
H=Path(__file__).parent; T=sys.argv[1]
def grab(f):
    sys.argv=[f,T]
    with contextlib.redirect_stdout(io.StringIO()): return runpy.run_path(str(H/f))
a=grab("attack.py"); s=grab("state.py"); h=a["h"]; P,A,B,OLD,NEW,vb,va,body,NOW=(a[k] for k in("P","A","B","OLD","NEW","vb","va","body","NOW"))
def b(n,new,routes=None):
    try: rc,rep=vb(new,routes); why=va(new,rep)
    except Exception as e: print(f"{n}: RAISES {type(e).__name__} {str(e)[:80]}"); return
    print(f"{n}: rc={rc} changed={sorted(rep.get('changed',{}))} cooldown={rep.get('cooldown_ok')} refused={bool(why)} {str(rep.get('problems'))[:130]}")
HA={"homeassistant/":body([80])}
b("control",NEW)
print("-- F2 form")
for n,c in {"CR line ends":NEW.replace("\n","\r\n"),"CR in body only":NEW.replace(P("zeroconf","1.0"),P("zeroconf","1.0").replace("\n","\r\n")),"trailing blank line":NEW+"\n","marker":NEW.replace("zeroconf==1.0 ","zeroconf==1.0 ; python_version<'3' "),"direct url":NEW+"evil @ https://evil.invalid/e.whl\n","form feed line":NEW+"\x0c--pre\n","U+2028 option":NEW+"\u2028--pre\n","U+0085 in header":NEW.replace("# head","# head\u0085--pre"),"option in header":NEW.replace("# head","# head\n--pre"),"same pin twice, two spellings":NEW+P("Zero.Conf","1.0"),"non-ascii digit in version":NEW.replace("zeroconf==1.0","zeroconf==1.\u0660"),"wildcard version":NEW.replace("zeroconf==1.0","zeroconf==1.*"),"no final newline":NEW[:-1],"sha512 beside sha256":NEW.replace(P("zeroconf","1.0"),P("zeroconf","1.0")[:-1]+" \\\n    --hash=sha512:"+"c"*128+"\n"),"uppercase digest":NEW.replace("sha256:"+A+"\nzero","sha256:"+A.upper()+"\nzero")}.items(): b(n,c)
print("-- F1 hashes, ages")
b("changed pin, one digest extra",NEW.replace(P("homeassistant","2026.12.5"),P("homeassistant","2026.12.5")[:-1]+f" \\\n    --hash=sha256:{B}\n"))
two=body([80,90]); two["urls"][1]["digests"]["sha256"]=B; b("changed pin, one digest missing",NEW,{"homeassistant/":two})
nt=body([80,90]); nt["urls"][1]["upload_time_iso_8601"]=None; b("one file without a time",NEW,{"homeassistant/":nt})
nd=body([80,90]); nd["urls"][1].pop("digests"); b("one file without a digest",NEW,{"homeassistant/":nd})
y=body([80,1]); y["urls"][1]["yanked"]=True; b("late file already yanked",NEW,{"homeassistant/":y})
b("PyPI unreachable",NEW,{"none":0})
b("version respelled 1.0 -> 1.0.0, hash swapped",NEW.replace(P("zeroconf","1.0"),P("zeroconf","1.0.0",B)),{**HA,"zeroconf/":body([999])})
b("version respelled, PyPI's digests, old",NEW.replace("zeroconf==1.0 ","zeroconf==1.0.0 "),{**HA,"zeroconf/":body([999])})
b("name respelled, same version",NEW.replace("zeroconf==","Zeroconf=="))
b("pins reordered",OLD.split("\n\n")[0]+"\n\n"+P("zeroconf","1.0")+P("homeassistant","2026.12.5")+P("aiohttp","3.14.5")+P("homeassistant-stubs","2026.9.3")+P("mypy","2.4.1"))
b("a new pin nobody asks for, old and listed",NEW+P("zzz-evil","1.0"),{**HA,"zzz-evil/":body([999])})
b("unrelated pin moved down, old and listed",NEW.replace("aiohttp==3.14.5","aiohttp==3.0.0"),{**HA,"aiohttp/":body([999])})
print("-- F3 land(), every single call failing in turn, gate green")
GH=s["GH"]; land=h.land; HD={"author":"A","approver":"B","checks":"C"}; one="1"*40
class G(GH):
    n=0; fail=None; eff=False; log=()
    def call(g,m,p,hd,body=None,**k):
        g.n+=1; g.log=(*g.log,f"{m} {p.split('/r/')[1].split('?')[0]}")
        if g.n==g.fail:
            if g.eff: GH.call(g,m,p,hd,body)
            return 0,None
        return GH.call(g,m,p,hd,body)
def go(fail=None,eff=False,pre=False,hdr=HD):
    g=G(); g.green(one); g.fail,g.eff=fail,eff
    if pre: g.rev.append({"id":1,"state":"APPROVED","commit_id":"0"*40,"user":{"login":h.APPROVER}})
    return g,land(9,one,"o/r",hdr,lambda *x:[],call=g.call)
g,o=go(pre=True); print("order:",g.log,o); N=g.n
for eff in(False,True):
    for i in range(1,N+1):
        g2,o=go(i,eff,True); print(f"call {i} {g.log[i-1]} lost{' after it took effect' if eff else ''}: rc={o[0]} merged={bool(g2.merged)} standing={g2.standing()}")
g,o=go(hdr={**HD,"approver":None}); print("no approver:",o,"standing",g.standing(),"writes",[x for x in g.log if x[0]=='P'])
g=GH(); g.rev=[{"id":i+1,"state":"COMMENTED","commit_id":one,"user":{"login":"x"}} for i in range(100)]+[{"id":101,"state":"APPROVED","commit_id":one,"user":{"login":h.APPROVER}}]
def paged(m,p,hd,body=None,**k):
    c,r=g.call(m,p,hd,body)
    if m=="GET" and p.split("?")[0].endswith("reviews"): pg=int(p.split("page=")[-1]); r=r[(pg-1)*100:pg*100]
    return c,r
h.withdraw(9,"o/r","A",call=paged); print("review 101 withdrawn:",g.standing()==[])
