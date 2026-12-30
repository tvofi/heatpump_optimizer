"""(39) one step further: the hot-water gate the arbiter writes on a combi store whose two probes differ."""
import runpy, os, asyncio, sys
g = runpy.run_path(os.path.join(os.path.dirname(os.path.abspath(__file__)), "r39.py"), run_name="lib")
C, S, pa = g["C"], g["S"], g["pa"]
for name, extra in (("combi", g["CASES"]["combi store"][0]), ("two separate tanks (null)", {})):
    for d, b in ((29.0, 20.0), (48.5, 22.0), (22.0, 22.0)):
        h, c = g["coord"]({**extra}, {"sensor.dhw": S(d), "sensor.buf": S(b)}); asyncio.run(g["cyc"](c)); i = c.arbiter_inputs()
        print(f"{name:26s} probes: hot-water {d}, buffer {b} | cycle's hot water {c._current_state.dhw_temperature} | gate asked {pa._dhw_gate_c(i)}")
