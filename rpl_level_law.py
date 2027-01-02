"""Finding 1 (a): the law's own state for a pump that stands at the lowest level it can hold, on a 1 K step."""
from datetime import datetime, timedelta, timezone
from heatpump_optimizer import power_loop as pl
from heatpump_optimizer.inputs import SetpointGrid
T = datetime(2026, 1, 15, 8, 0, tzinfo=timezone.utc)
def run(low, plan, draw, step=1.0, water=35.0, mins=40):
    st, first = pl.LoopState(), None
    for m in range(mins):
        now = T + timedelta(minutes=m)
        p = pl.LoopPass(now=now, base_c=36.0, start_c=40.0, water_c=water, plan_kw=plan, low_kw=low, draw_kw=draw, clear_c=20.0, lowest_c=21.0,
                        least_c=15.0, highs_c=(60.0,), grid=SetpointGrid("C", step, 15.0, 60.0), delivers=True, hyst_k=5.0,
                        meter_age=timedelta(0), written_c=None)
        out = pl.step(st, p)
        first = m if first is None and st.held_kw(now) else first
    return first, out, st.held_kw(now), p.aim_kw
for low, plan, draw in ((1.0, 0.6, 2.5), (1.9, 0.6, 2.5), (2.0, 0.6, 2.5), (2.5, 0.6, 2.5), (2.5, 0.6, 2.8), (2.5, 0.6, 3.1), (2.5, 0.6, 3.2)):
    first, out, level, aim = run(low, plan, draw)
    print(f"minimum {low:.1f} plan {plan:.1f} stands at {draw:.1f}: aim {aim:.2f}, asked {out} at water 35, held from minute {first}, level {level}")
