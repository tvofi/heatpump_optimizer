"""D16.M3 / D16-s2-03: the operation read counts only what happens inside pump_arbiter.apply, so most write sites never count.

Metric: `lost_writes`, service calls production made in a run of states.py, every one with a plan in force, that
        tools/audit/product_reads.py records outside every pass and so can never witness a cell; `lost_sites`, the
        printed write sites all of whose calls are lost so.
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D16/s2/reader.py [--fix]
Expected: lost_writes > 0, lost_sites = 3; --fix (a copy of the reader that keeps a pass open through
        pump_arbiter.supply_tick as well) moves lost_writes down.
Hooks: tools/audit/product_reads.py:launch (its `patch_arbiter`), over pump_arbiter:_send_supply and the step tail.
Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894; 4-core Linux cloud container.
"""
import collections, importlib.util, os, shutil, sys, tempfile, time
from pathlib import Path

SCRIPT = "dev/audit/rounds/round13/D16/s2/states.py"
c0, t0 = time.process_time(), time.thread_time()
with tempfile.TemporaryDirectory() as tmp:
    for f in ("product_reads.py", "enumerate.py", "operation_runner.py"):
        shutil.copy(f"tools/audit/{f}", tmp)
    src = Path(tmp, "product_reads.py")
    text = src.read_text()
    anchor = "        m.apply = apply\n"
    assert text.count(anchor) == 1
    if "--fix" in sys.argv:
        text = text.replace(anchor, anchor + '''        real_tick = m.supply_tick

        async def supply_tick(*a, **kw):
            if not rec["passes"]:
                return await real_tick(*a, **kw)
            open_passes.append(len(rec["passes"]) - 1)
            try:
                return await real_tick(*a, **kw)
            finally:
                open_passes.pop()

        m.supply_tick = supply_tick
''')
        src.write_text(text)
    sys.path.insert(0, tmp)
    spec = importlib.util.spec_from_file_location("product_reads_copy", src)
    pr = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(pr)
    repo = os.getcwd()
    sites = {l.split(" ")[1] for l in pr.universe(repo, "d16-writes") if l.startswith("write ")}
    rec = pr.run_script(repo, SCRIPT, pr.defaults_of(repo))
assert not rec["error"], rec["error"]
inside, outside = collections.Counter(), collections.Counter()
for w in rec["writes"]:
    if w["site"] in sites:
        (outside if w["pass"] is None else inside)[w["site"]] += 1
for s in sorted(set(inside) | set(outside)):
    print(f"CELL {s} inside={inside[s]} outside={outside[s]}")
print(f"RESULT writes={sum(inside.values()) + sum(outside.values())} count\nRESULT lost_writes={sum(outside.values())} count")
print(f"RESULT lost_sites={sum(1 for s in outside if not inside[s])} count\nRESULT sites_called={len(set(inside) | set(outside))} count")
cpu, thr = time.process_time() - c0, time.thread_time() - t0
print(f"RESULT thread_factor={cpu / max(thr, 1e-9):.3f} ratio\nRESULT load1={os.getloadavg()[0]:.2f} load")
print("RESULT swapins=" + next(l.split()[1] for l in open("/proc/vmstat") if l.startswith("pswpin ")) + " count")
