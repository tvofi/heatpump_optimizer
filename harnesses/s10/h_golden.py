# usage: h_golden.py <tree> <part> <nparts>  -- strict golden comparison for one third of the scenarios, one line per name.
import os, sys, io, contextlib
os.chdir(sys.argv[1]); sys.path[:0] = ["tests", "tests/hastub"]
import golden
names = list(golden.SCENARIOS) + list(golden.coordinator_scenarios()) + ["config_flow"]
i, n = int(sys.argv[2]), int(sys.argv[3])
if i == 0: print("TOTAL", len(names), "unique", len(set(names)), flush=True)
for name in names[i::n]:
    with contextlib.redirect_stdout(io.StringIO()) as b:
        golden.check_all(name)
    line = [l for l in b.getvalue().splitlines() if l.strip() == f"DIFF {name}" or l.strip() == f"ok   {name}"]
    print(line[0].split()[0] if line else "??", name, flush=True)
