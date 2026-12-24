#!/usr/bin/env python3
"""D6.M2 catch-up, round 12: leads that are not documentation claims. Shared helpers: findings.py.

Metric: initial_flow_overwrite = derived Quick-setup values replaced by factory defaults after unchanged Continue-setup submits.
RUN (export root):  PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D6/catchup-m2/leads.py [--perturb]
Expected: initial_flow_overwrite=9. Baseline: d8af6f3341834f62e33cd4fb592d1e2929ca4a17."""
import asyncio, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import findings as f1
from findings import F, c, cf, patch, note, q

f1.FINDINGS.clear()
finding = f1.finding


# 20 --------------------------------------------------------------------------
@finding("initial_flow_overwrite", "derived_values_overwritten")
def initial_overwrite():
    stored = {"tibber_token": "x", "weather_entity": "weather.home"}
    current = [{}]

    def measure():
        flow, _ = F._make_flow("config", stored=stored)
        current[0] = flow._data

        async def go():
            d = q.derive({q.FIELD_TWO_ZONE: True, c.CONF_HEATED_AREA: 300.0, c.CONF_BUILDING_STRUCTURE: "stone_concrete",
                          c.CONF_BUILDING_ERA: "pre_1960", q.FIELD_BUFFER_TANK: True})
            flow._data.update(d)
            for step in ("thermal", "zones"):
                res = await getattr(flow, "async_step_" + step)(None)
                post = {f["key"]: f["default"] if f["default"] is not None else f["suggested_value"]
                        for f in F._flatten_schema(res["data_schema"])}
                await getattr(flow, "async_step_" + step)({k: v for k, v in post.items() if v is not None})
            return sorted(k for k, v in d.items() if flow._data.get(k) != v)
        got = asyncio.run(go())
        note(f"derived values overwritten: {got}")
        return len(got)
    orig = cf._wizard_fields
    return measure, lambda: patch.object(cf, "_wizard_fields",
                                         lambda marker, defaults: orig(marker, {k: current[0].get(k, v) for k, v in defaults.items()}))


if __name__ == "__main__":
    sys.exit(f1.main())
