"""mut3.py's boost.py mutants, re-spelled for the release line as it stands since 5400e96b6f: mut4.py <tree>."""
import os, pathlib, re, subprocess, sys
tree = pathlib.Path(sys.argv[1]); p = tree / "custom_components/heatpump_optimizer/boost.py"
LINE = "_space_floor(coord.comfort_floors_c(now)[0], snap"
M = [("none", "", ""), ("last zone", LINE, LINE.replace("[0]", "[-1]")), ("lowest zone", LINE, "_space_floor(min(coord.comfort_floors_c(now)), snap"),
     ("highest zone", LINE, "_space_floor(max(coord.comfort_floors_c(now)), snap"),
     ("first heated zone", LINE, "_space_floor((coord._floor_rails(now) or [(0., 15.)])[0][1], snap"),
     ("no widening", "(ECONOMY_MIN_TEMP_WIDENING,)", "(0.0,)"),
     ("no 15 guard", "max(ECONOMY_ABSOLUTE_FLOOR, widened_floor(comfort_floor_c, (ECONOMY_MIN_TEMP_WIDENING,)))", "widened_floor(comfort_floor_c, (ECONOMY_MIN_TEMP_WIDENING,))"),
     ("15 guard alone", "max(ECONOMY_ABSOLUTE_FLOOR, widened_floor(comfort_floor_c, (ECONOMY_MIN_TEMP_WIDENING,)))", "ECONOMY_ABSOLUTE_FLOOR"),
     ("< for <=", "float(room) <= economy_floor_c", "float(room) < economy_floor_c"), ("margin dropped", "economy_floor_c + SPACE_PUMP_FLOOR_MARGIN_C + room_k", "economy_floor_c + room_k"),
     ("resume margin dropped", "SPACE_PUMP_FLOOR_MARGIN_C + room_k", "SPACE_PUMP_FLOOR_MARGIN_C")]
ENV = {"PYTHONPATH": "tests/hastub", "PATH": os.environ["PATH"], "HOME": "/tmp", "PYTHONDONTWRITEBYTECODE": "1", "OMP_NUM_THREADS": "1", "OPENBLAS_NUM_THREADS": "1"}
src = p.read_text()
for name, old, new in M:
    assert not old or src.count(old) == 1, (name, src.count(old))
    try:
        if old: p.write_text(src.replace(old, new))
        hit = None
        for d in ("block_duty.py", "_cut_fa.py"):  # the second is cut.py's
            r = subprocess.run([sys.executable, f"tests/{d}"], cwd=tree, capture_output=True, text=True, env=ENV)
            if r.returncode:
                hit = d, [l.strip()[:110] for l in (r.stdout + r.stderr).splitlines() if re.search(r"^\s*FAIL", l)][:1]; break
        print("KILLED" if hit else "SURVIVED" if old else "NULL green", "|", name, "|", hit, flush=True)
    finally: p.write_text(src)
