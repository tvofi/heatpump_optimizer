"""Own lens-2 harness for D17-k1-D2.
Doc: strings.json:1829 'Selecting a product writes transfer-fee rules and peak-tariff fields you can still edit';
docs/configuration.md:1601 'You can still edit the generated text.'
Metric: options flow driven page by page (form shown, its own defaults posted back, one field changed, saved,
entry options updated as HA does). After selecting a product, for each edit: is the edited value what is stored,
and does the fee the plan would use (GridFeeSchedule.from_config(options).current_fee at Thu 07:00) reflect it?
Edits: grid_fees page {rules text x2, grid_fee_mode->none}, grid page {peak price} followed by a grid_fees save
changing only the fixed transfer fee. Null: fixed transfer fee edit (not a catalog field).
"""
import sys, asyncio
sys.path[:0] = ["tests", "custom_components"]
from datetime import datetime
from harness import FakeEntry, FakeHass, FakeState
from heatpump_optimizer import config_flow, grid_fee, const
W = datetime(2026, 1, 15, 7, 0)

def flow_for(opts):
    hass = FakeHass(); hass.states.set("sensor.indoor", FakeState("21")); hass.states.set("sensor.outdoor", FakeState("0"))
    e = FakeEntry(data={const.CONF_INDOOR_TEMP_ENTITY: "sensor.indoor", const.CONF_OUTDOOR_TEMP_ENTITY: "sensor.outdoor"},
                  options=dict(opts), entry_id="d2own")
    hass.config_entries.entries.append(e)
    f = config_flow.HeatPumpOptimizerConfigFlow.async_get_options_flow(e); f.hass = hass
    return f, e

def save(opts, step, change):
    f, e = flow_for(opts)
    shown = asyncio.run(getattr(f, f"async_step_{step}")(None))
    post = {}
    for k in shown["data_schema"].schema:
        d = getattr(k, "default", None)
        v = d() if callable(d) else None
        if v is None:
            v = (getattr(k, "description", None) or {}).get("suggested_value")
        if v is not None:
            post[str(k)] = v
    post.update(change); post[const.CONF_AFTER_SAVE] = const.AFTER_SAVE_CLOSE
    r = asyncio.run(getattr(f, f"async_step_{step}")(post))
    assert r.get("type") == "create_entry", r.get("errors")
    return {**opts, **(r.get("data") or {})}

def fee(o):
    return grid_fee.GridFeeSchedule.from_config(o).current_fee(W)

lost = tot = nlost = 0
for prod in ("ellevio_villa_effekt_2026", "goteborg_energi_effekt_2026"):
    base = save({}, "grid_fees", {const.CONF_DSO_PRODUCT: prod})
    print(f"RESULT {prod} selected: stored_product={base.get(const.CONF_DSO_PRODUCT)} rules={base.get(const.CONF_GRID_FEE_RULES)!r} fee={fee(base):.3f}")
    cases = [("grid_fees", const.CONF_GRID_FEE_RULES, "= 0.07\nNov-Mar Mon-Fri 06:00-22:00 = 0.50"),
             ("grid_fees", const.CONF_GRID_FEE_RULES, "Mon-Fri = 0.40"),
             ("grid_fees", const.CONF_GRID_FEE_MODE, grid_fee.MODE_NONE)]
    for page, k, v in cases:
        o = save(base, page, {k: v}); tot += 1; lost += o.get(k) != v
        print(f"RESULT {prod} edit {k}={v!r}: stored={o.get(k)!r} plan_fee={fee(o):.3f} (before {fee(base):.3f})")
    o = save(base, "grid", {const.CONF_PEAK_TARIFF_PRICE: 99.0})
    after_grid = o.get(const.CONF_PEAK_TARIFF_PRICE)
    o2 = save(o, "grid_fees", {const.CONF_GRID_FEE_FIXED: 0.12}); tot += 1; lost += o2.get(const.CONF_PEAK_TARIFF_PRICE) != 99.0
    print(f"RESULT {prod} edit peak price=99 on grid: stored_after_grid={after_grid} after_next_grid_fees_save={o2.get(const.CONF_PEAK_TARIFF_PRICE)}")
    n = save(base, "grid_fees", {const.CONF_GRID_FEE_FIXED: 0.33}); nlost += n.get(const.CONF_GRID_FEE_FIXED) != 0.33
print(f"RESULT edits_reverted={lost}/{tot} null_fixed_fee_reverted={nlost}/2")
