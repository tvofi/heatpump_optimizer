"""argv: step in-disk out-disk. 'seed' runs the full house; 'pass' sets it up over the disk handed in, cycles once, unloads. Prints store warnings."""
import sys
step, src, dst = sys.argv[1:4]
from lv import *
from p4_house import CONF, cycle, T0
from house import House
async def main():
    warn = []
    class L(logging.Handler):
        def emit(self, r):
            if r.levelno >= logging.WARNING: warn.append(r.getMessage()[:160])
    logging.getLogger("heatpump_optimizer").addHandler(L()); logging.getLogger().addHandler(logging.NullHandler())
    feed(); inline_model_work()
    with no_refresh():
        h, e = House(), Entry(data=dict(CONF)); storage._reset_store_disk(); k0 = 0
        if step == "pass": DISK.update(json.load(open(src))); k0 = int(sys.argv[4])
        dt_util.freeze(T0 + timedelta(minutes=30 * k0 + 12))
        await H.ha_setup_entry(integration, h, e); await settle(h); c = e.runtime_data
        for k in range(k0 + 1, k0 + 7): await cycle(c, h, T0 + timedelta(minutes=30 * k))
        if step == "seed":
            from heatpump_optimizer.fuse_advisor import FuseWatch
            c._fuse.verdict = {"fuse_a": 16, "current_fuse_a": int(c.effective_config.main_fuse_amperes), "message": "m"} if False else c._fuse.verdict
        tot, acc, mode = c._energy_totals["total_energy_kwh"], len(c._accuracy.as_dict().get("samples", [])), c._mode
        dt_util.freeze(T0 + timedelta(minutes=30 * (k0 + 6) + 12)); 
        await H.ha_unload_entry(integration, h, e); await settle(h)
    json.dump(dict(DISK), open(dst, "w")); print(step, ROOT.name, "kWh", round(tot, 3), "samples", acc, mode, "stores", len(DISK), "warnings", sorted(set(warn)), "escaped", h.escaped)
asyncio.run(main())
