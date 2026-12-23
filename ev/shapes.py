"""Reviewer's shapes the PR's own tables do not carry, planted in its clean repo. want = what the call can release ('off', 'stale')."""
import sys,tempfile
from pathlib import Path
sys.path.insert(0,sys.argv[1]+"/tools/audit")
import operation_runner as o
lack={"off":{"error_exit_no_retry","post_upgrade_unreleased"},"stale":{"stale_unreleased_hold"}}
C="await off_restore.async_cycle(None, None, {}, %s)"
def body(*l): return "".join("        "+x+"\n" for x in l)
B={
"null-real":(body(C%"self.off, _plan_let_go(self)"),"off stale"),
"loop-carried":(body("s = False","for i in self.xs:","    "+C%"self.off, s","    s = True"),"off stale"),
"while-carried":(body("s = False","while self.x:","    "+C%"self.off, s","    s = self.x"),"off stale"),
"try-except":(body("s = True","try:","    s = self.f()","except Exception:","    s = False",C%"self.off, s"),"off stale"),
"try-finally":(body("s = False","try:","    s = self.f()","finally:","    "+C%"self.off, s"),"off stale"),
"augassign":(body("s = False","s |= self.x",C%"self.off, s"),"off stale"),
"tuple-unpack":(body("s = False","s, t = self.pair",C%"self.off, s"),"off stale"),
"with-as":(body("s = False","with self.c as s:","    "+C%"self.off, s"),"off stale"),
"match-bind":(body("s = False","match self.x:","    case s:","        "+C%"self.off, s"),"off stale"),
"annassign-false":(body("s: bool = False",C%"self.off, s"),"off"),
"two-hop-const":(body("s = False","t = s",C%"self.off, t"),"off"),
"guarded-by-off":(body("if self.off:","    "+C%"self.off, False"),"off"),
"dead-if-False":(body("if False:","    "+C%"True, True"),""),
"after-return":(body("await self.dead()"),""),
"only-when-not-stale":(body("if not _plan_let_go(self):","    "+C%"self.off, True"),"off"),
"compare-const-false":(body(C%"self.off, 1 == 2"),"off?"),
"arg-in-gather":(body("await self.g(off_restore.async_cycle(None, None, {}, self.off, False))"),"off"),
"cooling-literal-first":(body("await off_restore.async_cycle(None, None, {}, cooling=True, off=False, stale=False)",C%"self.off, _plan_let_go(self)"),"off stale"),
"del-rebind":(body("s = False","del s","s = self.x",C%"self.off, s"),"off stale"),
"ternary-stale":(body(C%"self.off, True if _plan_let_go(self) else False"),"off stale"),
"early-return-on-param":(body("off = self.off","if off:","    return",C%"off, _plan_let_go(self)"),"stale?"),
}
def run(cyc,extra=""):
    with tempfile.TemporaryDirectory() as d:
        r=Path(d); o._plant_clean_repo(r); p=next(r.rglob("coordinator.py")); t=p.read_text()
        assert t.count(o._CYCLE_CALL)==1
        t=t.replace(o._CYCLE_CALL,cyc).replace("    async def _apply_action",extra+"    async def _apply_action"); compile(t,"c","exec"); p.write_text(t)
        return {f.code for f in o.audit_repo(r)["findings"]}
def report(n,got,w):
    want=set().union(*(v for k,v in lack.items() if k not in w.replace("?","").split()))
    print("ok  " if got==want else "RESIDUAL" if "?" in w else "DIFF",n,"kept-want:",w,"missing-findings:",sorted(want-got),"extra-findings:",sorted(got-want))
DEAD="    async def dead(self):\n        return\n        "+C%"True, True"+"\n"
for n,(b,w) in B.items(): report(n,run(b,DEAD if n=="after-return" else ""),w)
D=lambda k:"".join(f"    async def h{i}(self, a, b):\n        await self.h{i+1}(a, b)\n" for i in range(k))+f"    async def h{k}(self, a, b):\n        {C%'a, b'}\n"
for k in range(0,8): report(f"depth-{k+1}-false",run(body("await self.h0(self.off, False)"),D(k)),"off" if k<4 else "off?")
report("two-callers-one-false",run(body("await self.h0(self.off, False)","await self.h0(False, _plan_let_go(self))"),D(0)),"off stale")
