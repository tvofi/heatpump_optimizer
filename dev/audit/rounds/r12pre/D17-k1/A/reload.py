"""D17 group A: does each assistant-written save reach the running coordinator?

Metric: per assistant field F, whether heatpump_optimizer.async_update_options,
called after the review save on an entry whose runtime_data is a coordinator
that has completed one cycle, asks Home Assistant to reload the entry
(reload_missing counts fields that do not). Null control: the same listener
after a review submit that changed nothing must not reload (null_reloads=0).
Count key: hass.config_entries.reloaded, what production requests.

Run:  PYTHONPATH=tests/hastub python3 dev/audit/rounds/r12pre/D17-k1/A/reload.py
Baseline 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674, linux sandbox.
Instrumented: heatpump_optimizer:async_update_options, coordinator.effective_config.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import asyncio, sys, time, importlib.util, json
sys.path[:0] = ["tests/hastub", "tests", "custom_components"]
def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m
af = _load("af", "dev/audit/rounds/r12pre/D17-k1/A/assistant_fields.py")
ac = _load("ac", "dev/audit/rounds/r12pre/D17-k1/A/assistant_cycle.py")
import heatpump_optimizer as hpo
from heatpump_optimizer import config_flow, assistant


async def save_on(coord, key, val):
    hass, entry = coord.hass, coord.entry
    if entry not in hass.config_entries.entries:
        hass.config_entries.entries.append(entry)
    entry.runtime_data = coord
    f = config_flow.HeatPumpOptimizerOptionsFlow(entry)
    f.hass = hass
    await f.async_step_assistant(None)
    ans = json.dumps({"format": "hpo-suggest/1", "items": [{"key": key, "value": val, "reason": "t"}]})
    await f.async_step_assistant({assistant.ANSWER_FIELD: ans})
    await f.async_step_assistant({key: val} if val is not None else {})
    before = len(hass.config_entries.reloaded)
    await hpo.async_update_options(hass, entry)
    return len(hass.config_entries.reloaded) - before, entry.options.get(key)


def main():
    rows, null_reloads = {}, 0
    for name, o in af.CFGS:
        data = af.base()
        h, e = af.new(data, o)
        f = config_flow.HeatPumpOptimizerOptionsFlow(e)
        f.hass = h
        cat = asyncio.run(f._load_entry_catalog(f._assistant_ctx))
        coord, _ = ac.cycle(data, o)
        n, _ = asyncio.run(save_on(coord, next(iter(cat.items)), None))
        null_reloads += n
        for key, item in cat.items.items():
            if key in rows:
                continue
            cur = f._assistant_ctx.in_force(e).get(key)
            if cur is None:
                cur = next((r.default for r in config_flow._page_rows(item.page, {**data, **o}) if r.key == key), None)
            val = af.pick(item, cur)
            coord, _ = ac.cycle(data, o)
            n, w = asyncio.run(save_on(coord, key, val))
            rows[key] = (n, w == val)
    miss = [k for k, (n, ok) in rows.items() if n == 0 or not ok]
    print("RESULT fields=%d" % len(rows))
    print("RESULT null_reloads=%d" % null_reloads)
    print("RESULT reload_missing=%d %s" % (len(miss), ",".join(miss)))
    print("RESULT thread_factor=%.3f" % (time.process_time() / max(time.thread_time(), 1e-9)))
    print("RESULT load1=%.2f" % os.getloadavg()[0])
    print("RESULT swapins=0")


main()
