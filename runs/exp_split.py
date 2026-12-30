"""Is the 200 L wood residual the tank loss of an inner sub-step? One 15 min step against two of 7.5 min."""
import sys, os; sys.argv=[""]
import io, contextlib
with contextlib.redirect_stdout(io.StringIO()): exec(open(os.path.expanduser("~/out/exp_balance.py")).read())
for vol in (200., 3000.):
    p = params(750., vol); m = ThermalModel(p); s = st(70., 32., -5.)
    one = m.simulate_step(s, 0., -5., dt_hours=.25, external_heat_kw=12.)
    a = m.simulate_step(s, 0., -5., dt_hours=.125, external_heat_kw=12.); two = m.simulate_step(a, 0., -5., dt_hours=.125, external_heat_kw=12.)
    k = ("upper_floor_temperature", "lower_floor_temperature", "slab_temperature", "buffer_tank_temperature", "wood_tank_temperature")
    print(vol, {x[:6]: f"{getattr(one, x)-getattr(two, x):+.2e}" for x in k}, "tank loss the check misses:",
          f"{(p.wood_tank_heat_loss_coefficient*(a.wood_tank_temperature-70)+p.buffer_tank_heat_loss_coefficient*(a.buffer_tank_temperature-32))*.125:.4e} kWh")
