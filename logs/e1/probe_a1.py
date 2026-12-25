from e1common import *
def drive(duty):
    c = _PaCoord(_PA_TUYA, duties="d" * 16, duty=duty)
    c._current_state = NS(outdoor_temperature=2.0, room_temperature=18.0, dhw_temperature=45.0)
    held = pa.state_for(c)
    since, lapsed_true = set(), []
    real = pa._lapsed
    def spy(inp, h, now):
        r = real(inp, h, now)
        if r: lapsed_true.append(now)
        return r
    pa._lapsed = spy
    for m in range(0, 181):
        run(c, 60 * m); since.add(str(held.dhw_since))
    pa._lapsed = real
    planned = [r.get("planned") for r in held.log]
    return f"dhw_since={sorted(since)[:2]} lapsed_true={len(lapsed_true)} ledger_planned={planned}"
print("TARGET observe :", drive("observe"))
print("OTHER  control :", drive("control"))
c = _PaCoord(_PA_TUYA, duties="s" * 16, duty="control")
c._current_state = NS(outdoor_temperature=2.0, room_temperature=18.0)
for m in range(0, 46): run(c, 60 * m)
print("ORDINARY space step:", [r.get("planned") for r in pa.state_for(c).log])
