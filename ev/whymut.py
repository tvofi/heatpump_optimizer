"""whymut.py ROOT: the why-now section of features_surface.py alone, on the tree and on mutants of planned_tank / tank_shared."""
import multiprocessing as mp
import re
import sys
root = sys.argv[1]
sys.path[:0] = [root + "/tests/hastub", root + "/tests", root + "/custom_components", root]
DC = root + "/custom_components/heatpump_optimizer/dhw_charges.py"
MUT = {
    "unmutated": None,
    "sharing reads the combi store only": (" or model.params.dhw_coil_active)", ")"),
    "sharing reads the coil only": ("model.params.dhw_store.combi or ", ""),
    "every tank walked with the house": ("    return bool(model.params.dhw_store.combi or model.params.dhw_coil_active)", "    return True"),
    "a derated plan reads the joint level": ("if walk is not None and not alone:", "if walk is not None:"),
    "humidity left out of the lone walk": (", dt_hours, weather.humidity)", ", dt_hours)"),
    "the lone walk starts 1 K warm": ("simulate_dhw_only(start_c,", "simulate_dhw_only(start_c + 1.0,"),
    "the draws left out": ("weather.outdoor_temps, draws, dt_hours", "weather.outdoor_temps, draws * 0, dt_hours"),
}


def run(name):
    import importlib.util
    import types
    m = MUT[name]
    if m:
        src = open(DC).read()
        assert src.count(m[0]) == 1, (name, src.count(m[0]))
        spec = importlib.util.find_spec("heatpump_optimizer.dhw_charges")
        import heatpump_optimizer.dhw_charges as real
        assert spec
        exec(compile(src.replace(*m), DC, "exec"), real.__dict__)  # before optimizer imports the names
    else:
        import heatpump_optimizer.dhw_charges  # noqa: F401
    from harness import Results
    import heatpump_optimizer.thermal_model as tm
    text = open(root + "/tests/features_surface.py").read()
    a = text.index('R.section("R12-OUTSIDE-REPORT-LEARN-WHY')
    b = text.index("# Hot water, and a step where both circuits run.", a)
    R, fails, n = Results("slice"), [], [0]
    real_check = R.check

    def check(label, ok, *rest):
        n[0] += 1
        if not ok:
            fails.append(label[:110])
        return real_check(label, ok, *rest)
    R.check = check
    env = {"R": R, "_br_tm": tm, "_br_charges": __import__("heatpump_optimizer.dhw_charges", fromlist=["x"]), "__name__": "slice", "__file__": root + "/tests/features_surface.py"}
    exec(compile(text[a:b], "slice", "exec"), env)
    assert isinstance(tm, types.ModuleType) and re
    return name, n[0], fails


def job(name):
    import contextlib
    import io
    with contextlib.redirect_stdout(io.StringIO()):
        try:
            return run(name)
        except Exception as e:  # noqa: BLE001
            return name, 0, [f"{type(e).__name__}: {e}"[:300]]


if __name__ == "__main__":
    with mp.get_context("spawn").Pool(2, maxtasksperchild=1) as p:
        for name, n, fails in p.imap(job, MUT, chunksize=1):
            print(f"{name}: {n} checks, {len(fails)} fail", *fails, sep="\n    ", flush=True)
