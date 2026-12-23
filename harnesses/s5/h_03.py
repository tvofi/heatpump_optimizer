"""argv[1]: tree root. Metric: what p2_fact_twice does for F13 with a refresh BEFORE the run, and use of ZONE_ONLY."""
import ast, sys, tempfile, shutil
from pathlib import Path
sys.dont_write_bytecode = True
root = Path(sys.argv[1]).resolve(); sys.path.insert(0, str(root / "tools/audit/classes"))
import p2_fact_twice as p
tree = ast.parse((root / "tools/audit/classes/p2_fact_twice.py").read_text())
print("ZONE_ONLY loads:", sum(isinstance(n, ast.Name) and n.id == "ZONE_ONLY" and isinstance(n.ctx, ast.Load) for n in ast.walk(tree)))
def f13(body):
    d = Path(tempfile.mkdtemp()); (d / p.PKG_REL).mkdir(parents=True)
    (d / p.PKG_REL / "x.py").write_text("class C:\n    async def h(self):\n" + body)
    r = [(s["symbol"], s["bad"]) for s in p.enumerate_all(d) if s["family"] == "F13_run_publish"]; shutil.rmtree(d); return r
print("refresh before run:", f13("        await self.c.async_request_refresh()\n        await self.c.async_run_optimization()\n"))
print("no refresh:", f13("        await self.c.async_run_optimization()\n"))
print("InputReader plant anchor count:", (root / p.PKG_REL / "coordinator.py").read_text().count("InputReader(\n            self.hass,\n            ctx._config,\n            enabled="))
print("stale PLANTS:", [r[0] for r in p.PLANTS if (root / p.PKG_REL / r[1]).read_text().count(r[2]) != 1])
