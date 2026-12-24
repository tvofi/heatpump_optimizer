"""D17-k1 E: Options > Self-learning and diagnostics, every toggle, on vs off, end to end.

Oracles (strings.json options.step.learning.data_description):
 staleness_watchdog_enabled: "With this on, an old value is treated as missing" (off: used).
 staleness_max_age_scale: "Raise this if you have sensors that deliberately report rarely
   and are being flagged unnecessarily" (raised: the same old value is no longer flagged).
 comfort_learning_enabled: an override "slowly adjusts the comfort setting" (off: nothing moves);
   the learned value survives a restart.
 system_identification_enabled: experiments run "only after you press one of their buttons"
   with this on (off: the press is refused).
 price_prior_enabled: "Switched off, the rest of the horizon repeats the last price"; on, the
   horizon is filled from the learned shape and the estimated hours are marked.
Each toggle is set through the options page, the coordinator rebuilt from the saved entry.
RESULT violations=<toggles whose on/off arms do not differ as documented>.
Key: InputHealth.problem_entity_ids, the comfort learner's weight, arm_system_identification's
answer, _forecast_arrays().prices / price_known -- each on the rebuilt coordinator.
Run: PYTHONPATH=tests/hastub python3 dev/audit/rounds/r12pre/D17-k1/E/learning_e2e.py [--perturb]
Expected at 20d2f3a9: violations=0. --perturb forces EntryConfig to its defaults for these keys
(the save never reaches the coordinator): violations rises.
Machine: shared sandbox, linux.
"""
import sys, asyncio
from datetime import datetime, timedelta, UTC
sys.path.insert(0, "dev/audit/rounds/r12pre/D17-k1/E")
from common import *  # noqa
from common import untouched_post, options_flow, hass_with_states, tail, BASE
from homeassistant.util import dt as dt_util
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator

PERTURB = "--perturb" in sys.argv
KEYS = ("staleness_watchdog_enabled", "staleness_max_age_scale", "comfort_learning_enabled",
        "system_identification_enabled", "price_prior_enabled", "debug_collect_enabled")


async def saved(change):
    flow, entry, _ = options_flow()
    shown = await flow.async_step_learning(None)
    body = untouched_post(shown["data_schema"])
    body.update(change)
    body["after_save"] = "menu"
    await flow.async_step_learning(body)
    opts = dict(entry.options)
    if PERTURB:
        opts = {k: v for k, v in opts.items() if k not in KEYS}
    return entry, opts


def coord(opts, states=None):
    hass = hass_with_states(states)
    return HeatPumpOptimizerCoordinator(hass, FakeEntry(data=dict(BASE), options=dict(opts), entry_id="lrn"))


async def main():
    viol = []
    stale = datetime.now(UTC) - timedelta(hours=10)
    st = {"sensor.indoor": FakeState("21.4", last_updated=stale, last_reported=stale)}

    async def flagged(change):
        _, opts = await saved(change)
        c = coord(opts, st)
        await c._update_current_state()
        return "sensor.indoor" in (c._input_health.problem_entity_ids if c._input_health else [])
    on, off = await flagged({"staleness_watchdog_enabled": True}), await flagged({"staleness_watchdog_enabled": False})
    print(f"staleness watchdog: stale indoor flagged on={on} off={off}")
    if not (on and not off):
        viol.append("staleness_watchdog_enabled")
    raised = await flagged({"staleness_watchdog_enabled": True, "staleness_max_age_scale": 50.0})
    print(f"staleness scale 50: stale(10 h) indoor flagged={raised}")
    if not (on and not raised):
        viol.append("staleness_max_age_scale")

    async def comfort(change):
        entry, opts = await saved(change)
        c = coord(opts)
        await c._update_current_state()
        before = c._comfort_weight()
        c._current_action = {"setpoint": 21.0}
        c._prices = [{"total": 1.0 + 0.1 * (i % 5), "starts_at": None} for i in range(24)]
        for _ in range(12):
            c.record_setpoint_override(23.0)
        after = c._comfort_weight()
        await c._async_save_accuracy()
        c2 = HeatPumpOptimizerCoordinator(c.hass, FakeEntry(data=dict(BASE), options=dict(opts), entry_id="lrn"))
        await c2._async_load_accuracy()
        c2._apply_comfort_weight()
        return before, after, c2._comfort_weight()
    b_on, a_on, r_on = await comfort({"comfort_learning_enabled": True})
    b_off, a_off, r_off = await comfort({"comfort_learning_enabled": False})
    print(f"comfort learning on: weight {b_on:.4f} -> {a_on:.4f}, after restart {r_on:.4f}")
    print(f"comfort learning off: weight {b_off:.4f} -> {a_off:.4f}, after restart {r_off:.4f}")
    if not (abs(a_on - b_on) > 1e-6 and abs(r_on - a_on) < 1e-6 and abs(a_off - b_off) < 1e-9):
        viol.append("comfort_learning_enabled")

    async def armed(change):
        _, opts = await saved(change)
        c = coord(opts)
        await c._update_current_state()
        return c.arm_system_identification()
    s_on, s_off = await armed({"system_identification_enabled": True}), await armed({"system_identification_enabled": False})
    key = lambda r: None if r is None else getattr(r, "key", r)
    print(f"system identification press: on -> {key(s_on)!r}, off -> {key(s_off)!r}")
    if not (key(s_off) == "disabled" and key(s_on) != "disabled"):
        viol.append("system_identification_enabled")

    async def horizon(change):
        _, opts = await saved(change)
        c = coord(opts)
        now = dt_util.now().replace(minute=0, second=0, microsecond=0)
        c._prices = [{"total": round(0.5 + 0.1 * (h % 7), 3), "starts_at": (now + timedelta(hours=h)).isoformat(),
                      "level": "NORMAL"} for h in range(10)]
        # a learned shape: fold two full past days so the prior has something to say
        for d in range(60, 1, -1):
            day0 = (now - timedelta(days=d)).replace(hour=0)
            c._price_learner.fold([{"total": 0.3 + 0.05 * h, "starts_at": (day0 + timedelta(hours=h)).isoformat()}
                                   for h in range(24)])
        fa = c._forecast_arrays(now)
        import numpy as np
        p, k = np.asarray(fa.prices), np.asarray(fa.price_known, dtype=bool)
        tail_p = p[~k] if (~k).any() else p[40:]
        last_known = p[k][-1] if k.any() else None
        return len(p), int((~k).sum()), float(np.ptp(tail_p)) if len(tail_p) else 0.0, last_known, tail_p[:4]
    on_h, off_h = await horizon({"price_prior_enabled": True}), await horizon({"price_prior_enabled": False})
    print(f"price prior on: steps={on_h[0]} estimated={on_h[1]} spread of unknown tail={on_h[2]:.3f} head={on_h[4]}")
    print(f"price prior off: steps={off_h[0]} estimated={off_h[1]} spread of unknown tail={off_h[2]:.3f} head={off_h[4]} last={off_h[3]}")
    if not (on_h[1] > 0 and on_h[2] > 1e-6 and off_h[2] < 1e-9):
        viol.append("price_prior_enabled")
    # debug_collect_enabled: on collects into the entry's store; off deletes it at setup.
    from homeassistant.helpers import storage as _st
    from heatpump_optimizer import debugger
    flow, entry, hass = options_flow()
    entry.entry_id = "dbg"
    shown = await flow.async_step_learning(None)
    body = untouched_post(shown["data_schema"]); body.update({"debug_collect_enabled": True, "after_save": "menu"})
    await flow.async_step_learning(body)
    if PERTURB:
        entry.options.pop("debug_collect_enabled", None)
    c = HeatPumpOptimizerCoordinator(hass, entry)
    await debugger.async_setup_debugger(hass, entry, c)
    col = debugger.collector_for(c)
    if col is not None:
        await col.async_save()
    key = f"{const.DOMAIN}_dbg_debug"
    stored_on = key in _st._DISK
    shown = await flow.async_step_learning(None)
    body = untouched_post(shown["data_schema"]); body.update({"debug_collect_enabled": False, "after_save": "menu"})
    await flow.async_step_learning(body)
    if col is not None:
        await debugger.async_unload_debugger(c)
    c2 = HeatPumpOptimizerCoordinator(hass, entry)
    await debugger.async_setup_debugger(hass, entry, c2)
    stored_off = key in _st._DISK
    print(f"debug collect: collector on={col is not None} stored on={stored_on}; after off: stored={stored_off} collector={debugger.collector_for(c2) is not None}")
    if not (stored_on and not stored_off):
        viol.append("debug_collect_enabled")
    print("VIOLATIONS", viol)
    print(f"RESULT toggles=6")
    print(f"RESULT violations={len(viol)}")
    tail()

asyncio.run(main())
