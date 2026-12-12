"""Probe (reviewer-built): entry name that is a substring of an option key."""
import asyncio, sys, pathlib
root = pathlib.Path(sys.argv[1])
sys.path[:0] = [str(root / "tests"), str(root / "tests/hastub"), str(root)]
src = (root / "tests/config_flow_steps.py").read_text().rsplit("sys.exit(asyncio.run(main()))", 1)[0]
g = {"__name__": "cfs", "__file__": str(root / "tests/config_flow_steps.py")}
exec(compile(src, "cfs", "exec"), g)
async def run(name):
    flow, entry, _ = g["fresh_options"]()
    entry.data = {**entry.data, "name": name}
    out = []
    for step in ("async_step_all_settings", "async_step_find_setting"):
        try:
            r = await getattr(flow, step)(None)
            out.append(f"{step}: ok type={r['type']}")
        except Exception as e:
            out.append(f"{step}: RAISED {e!r}")
    return out
for name in sys.argv[2:]:
    print(f"NAME {name!r}:", "; ".join(asyncio.run(run(name))))
