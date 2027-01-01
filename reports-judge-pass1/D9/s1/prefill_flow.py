"""D9.M1 gil_hold / loop_thread_work: the setup wizard's entity page, submitted on an install with many entities.

Metric: thread CPU of the one event-loop callback that runs
``config_flow:HeatPumpOptimizerConfigFlow.async_step_user_sensors``'s submit, and the
longest gap of a 1 ms heartbeat on the same loop meanwhile; B2 = 100 Pi ms, F = 5.
Counts (contention-immune): ``name_match.score_name`` calls and ``name_match.tokens``
calls per submit. Key: time the loop is held, not how the offer is computed.
Hooks: heatpump_optimizer.prefill_offer:offered, name_match:score_name, name_match:tokens.
Run: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D9/s1/prefill_flow.py
Perturbation / null controls: the offer switched off (hold -> under 5 ms), a registry with no
entity in a device (same), and the entity count, 500 -> 2000 -> 5000 (the hold in proportion);
the share of temperature sensors (0, 10, 40 %) bounds the dependence on the mix.
Expected: n500_t10 score_name_calls=3360, tokens_calls=7710 exact; n2000_t10 loop_hold_pi_ms_at_F5 1650, +-45 %, provisional.
Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894; 4-core cloud x86-64 container.
"""
import _rig
import asyncio
import time
from types import SimpleNamespace

#: (domain, device class, unit, name): what a Zigbee, Wi-Fi or media device brings.
COMMON = [("light", None, None, "Light"), ("sensor", "battery", "%", "Battery"), ("sensor", "signal_strength", "dBm", "Signal strength"),
          ("switch", None, None, "Switch"), ("update", "firmware", None, "Firmware"), ("sensor", "power", "W", "Power"),
          ("sensor", "energy", "kWh", "Energy today"), ("binary_sensor", "motion", None, "Motion"), ("button", "restart", None, "Restart"),
          ("sensor", "humidity", "%", "Humidity")]
WARM = ("sensor", "temperature", "°C", "Temperature")


def registry(entities, per_device, temperature_pct):
    rows = {}
    for i in range(entities):
        dev, k = divmod(i, per_device)
        domain, cls, unit, name = WARM if (i * 7) % 100 < temperature_pct else COMMON[i % 10]
        eid = f"{domain}.room_{dev}_{name.lower().replace(' ', '_')}_{k}"
        rows[eid] = SimpleNamespace(entity_id=eid, unique_id=f"{dev}-{k}", platform="zha", device_id=f"dev{dev:05d}", original_name=name, name=None,
                                    translation_key=None, device_class=None, original_device_class=cls, unit_of_measurement=unit, disabled_by=None)
    return rows


def submit(entities, per_device, pct, offer=True, devices=True):
    from harness import FakeEntry, FakeHass
    from heatpump_optimizer import config_flow, name_match, prefill_offer

    rows = registry(entities, per_device, pct)
    if not devices:
        for row in rows.values():
            row.device_id = None
    hass = FakeHass()
    hass.config_entries.async_entries = lambda *a, **k: [FakeEntry(options={"prefill_offer": offer})]
    flow = config_flow.HeatPumpOptimizerConfigFlow()
    flow.hass = hass
    config_flow.er.async_get = lambda h: SimpleNamespace(entities=rows)
    calls = {"score_name": 0, "tokens": 0, "offered": 0}
    real = {"score_name": name_match.score_name, "tokens": name_match.tokens, "offered": prefill_offer.offered}

    def counted(key):
        def run(*a, **k):
            calls[key] += 1
            return real[key](*a, **k)
        return run
    out = {}

    async def drive():
        stamps, stop = [], asyncio.Event()

        async def beat():
            while not stop.is_set():
                stamps.append(time.perf_counter())
                await asyncio.sleep(0.001)
        task = asyncio.create_task(beat())
        await asyncio.sleep(0.02)
        t = time.thread_time()
        result = await flow.async_step_user_sensors({"indoor_temp_entity": "sensor.indoor"})
        out["cpu"] = (time.thread_time() - t) * 1e3
        await asyncio.sleep(0.005)
        stop.set()
        await task
        out["gap"] = max(b - a for a, b in zip(stamps, stamps[1:])) * 1e3
        out["step"] = result.get("step_id")
    asyncio.run(drive())
    if entities <= 500:  # the counting pass, apart from the timed one
        flow2 = config_flow.HeatPumpOptimizerConfigFlow()
        flow2.hass = hass
        name_match.score_name, name_match.tokens = counted("score_name"), counted("tokens")
        prefill_offer.offered = counted("offered")
        try:
            asyncio.run(flow2.async_step_user_sensors({"indoor_temp_entity": "sensor.indoor"}))
        finally:
            name_match.score_name, name_match.tokens, prefill_offer.offered = real["score_name"], real["tokens"], real["offered"]
    return out, calls


def main():
    submit(20, 10, 10)
    arms = [("null_offer_off_500", (500, 10, 10, False)), ("null_no_devices_500", (500, 10, 10, True, False)),
            ("n500_t0", (500, 10, 0)), ("n500_t10", (500, 10, 10)), ("n500_t40", (500, 10, 40)),
            ("n1000_t10", (1000, 10, 10)), ("n2000_t10", (2000, 10, 10)), ("n5000_t10", (5000, 10, 10))]
    for name, args in arms:
        out, calls = submit(*args)
        _rig.result(f"{name}.loop_hold_ms", out["cpu"], "ms")
        _rig.result(f"{name}.heartbeat_gap_ms", out["gap"], "ms")
        _rig.result(f"{name}.loop_hold_pi_ms_at_F5", 5 * out["cpu"], "ms")
        if calls["score_name"] or calls["tokens"] or args[0] == 500:
            _rig.result(f"{name}.score_name_calls", calls["score_name"], "count")
            _rig.result(f"{name}.tokens_calls", calls["tokens"], "count")
        print(f"STEP {name} -> {out['step']}")
    _rig.footer()


if __name__ == "__main__":
    main()
