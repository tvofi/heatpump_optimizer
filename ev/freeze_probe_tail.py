# Reviewer-built probe (not the finder's, not the fixer's). Build:
#   head -1010 tests/features_inputs.py > tests/_rev_probe.py && cat ev/freeze_probe_tail.py >> tests/_rev_probe.py
#   PYTHONPATH=tests/hastub python3 tests/_rev_probe.py | grep PROBE      (at 26e3493404dab4a0d443dbcf677af9bed3c2c811)
# Reuses the PR's own _uf_trace / _UF_TEMPS fixtures (true_lift 12 K = a real 4 K draw; 8 K = the dip).
print("PROBE draw away@4 metered", _uf_trace(12.0, occupied_k=4), "unmetered", _uf_trace(12.0, heat=False, occupied_k=4))
print("PROBE draw clean metered", _uf["draw_rise"], "unmetered", _uf["draw_none"])
def _plant_run(true_lift_k, plant_k, heat=True):
    cap = _UF_CAP
    def steps(k, lrn):
        kwh = cap * true_lift_k / 5 if 3 <= k <= 7 else 0.0
        rose = _UF_TEMPS[k] - _UF_TEMPS[k - 1] > 1.0
        return _rc_he.HeatStep(kwh if rose else 0.0, kwh, _UF_DT_H, 0.01) if heat else None
    state = {"k": 0}
    lrn = _TrLearner(
        FakeHass(), "uf", **_rc_owner(ThermalParameters(dhw_enabled=True)),
        frozen=lambda key, sample=_rc_lf.Sample.ROOM_AIR, evidence=_rc_lf.NO_EVIDENCE: (
            "plant" if state["k"] == plant_k and sample == _rc_lf.Sample.PLANT
            else _rc_lf.reason(_rc_lf.Facts(), (key,), sample, evidence)),
        heating_active=lambda: False, external_heat_active=lambda: False,
    )
    t0 = datetime(2026, 1, 14, 6, 0, tzinfo=timezone.utc)
    try:
        for k, temp in enumerate(_UF_TEMPS):
            _rc_dt.freeze(t0 + timedelta(minutes=10 * k)); state["k"] = k
            asyncio.run(lrn.async_learn_dynamics(temp, steps(k, lrn) if k else None))
    finally:
        _rc_dt.freeze(None)
    return _uf_booked(lrn)
for pk in (3, 4, 5):
    print("PROBE plant-freeze@%d draw metered" % pk, _plant_run(12.0, pk), "unmetered", _plant_run(12.0, pk, heat=False), "dip metered", _plant_run(8.0, pk))
print("PROBE 4K equiv", round(4*_UF_CAP,4))
