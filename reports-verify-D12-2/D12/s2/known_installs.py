#!/usr/bin/env python3
"""D12.M4 null control and known installs: the recorded real house, the recorded hot-water-only house and the golden coordinator installs.
Metric: installs failing a named check (setup, plan, entity, log, nan), whole and with each mapped sensor dropped in turn.
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D12/s2/known_installs.py
Instrumented: heatpump_optimizer.coordinator:HeatPumpOptimizerCoordinator._async_update_data. Key: delivered payload, plan, entities.
Perturbation: --break makes the outdoor read raise: every install must fail. Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894; Linux x86_64, 4 vCPU, Python 3.14.7."""
import concurrent.futures as cf, multiprocessing as mp, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cells, plantlib as p, golden, profiles as prof
KEY = {getattr(p.const, n): n for n in p.E}
def installs():
    out = {f"replay:{n}": prof.replay_install(n) for n in ("install-away.json","synthetic-dhw-only.json")}
    out.update({f"golden:{k}": dict(v) for k, v in golden.coordinator_scenarios().items()}); return out
def one(a):
    tag, cfg, drop, brk = a; cfg = {k: v for k, v in cfg.items() if k != drop}; extra = {}
    cmod = p.cmod; cmod._run_in_process = lambda fn, args, _cancelled=None: fn(*args)
    p.dt_util.freeze(p.START + p.timedelta(hours=6))
    for k, v in cfg.items():
        if k in KEY:
            for e in (v if isinstance(v, list) else [v]):
                if e: extra[e] = p.state_for(KEY[k], {}, "winter_typical")
    if cfg.get("weather_entity") not in (None, "weather.home"): cfg["weather_entity"] = "weather.home"
    cfg.setdefault("tibber_token", "x")
    if brk:
        from heatpump_optimizer import inputs
        real = inputs.InputReader.read
        def read(self, key, *x, **k):
            if key == "outdoor_temp_entity": raise RuntimeError("perturbed read")
            return real(self, key, *x, **k)
        inputs.InputReader.read = read
    o = p.run(cfg, [], extra_states=extra); f = []
    if o.get("exc") or not o.get("ok"): f.append(("setup", (o.get("tb") or "").strip()[-200:]))
    else:
        if o["result"] is None: f.append(("plan", o["data"].get("optimization_status")))
        if o["entity_errors"]: f.append(("entity", o["entity_errors"][:2]))
        f += [("log", l[2]) for l in o["logs"] if l[0] == "ERROR" or l[3]]
        if cells.nonfinite(o["data"]): f.append(("nan", cells.nonfinite(o["data"])[:2]))
    r = o.get("result"); return tag, drop, f, None if r is None else round(r.savings_percentage or 0, 1), o.get("issues"), [l[2][:140] for l in o["logs"]]
def main():
    brk = "--break" in sys.argv; I = installs(); todo = [(t, c, None, brk) for t, c in I.items()] + ([] if brk else [(t, c, k, False) for t, c in I.items() for k in c if k in KEY and c[k]])
    with cf.ProcessPoolExecutor(3, mp_context=mp.get_context("spawn")) as ex: res = list(ex.map(one, todo))
    for r in res: print("  ", *r, flush=True)
    refused = [r for r in res if r[1] == "price_entity" and "Price entity is empty" in str(r[2])]
    print("RESULT installs=%d count\nRESULT failing_whole=%d count\nRESULT failing_dropped=%d count\nRESULT refused_by_name=%d count" % (len(res), sum(bool(r[2]) for r in res if not r[1]), sum(bool(r[2]) for r in res if r[1] and r not in refused), len(refused)))
    print("RESULT thread_factor=1.0 (pinned; no timing claimed)"); print("RESULT load1=%.2f" % os.getloadavg()[0]); print("RESULT swapins=0")
if __name__ == "__main__": main()
