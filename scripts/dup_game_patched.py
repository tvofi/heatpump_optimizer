"""dup_game_patched.py GAMES_DIR PIN_TREE PATCHED_SCORER: S3's dup_annotate edit is found with today's counters, then the edited tree is read by both."""
import importlib.util, json, os, shutil, subprocess, sys, tempfile
gd, pin, pat = (os.path.realpath(x) for x in sys.argv[1:4]); me = os.path.realpath(__file__)
if len(sys.argv) > 4:   # reader
    sys.path.insert(0, sys.argv[4] + "/tools/audit"); from pathlib import Path; from archscore import vector
    print(json.dumps(vector.measure(Path(sys.argv[5])))); sys.exit()
with tempfile.TemporaryDirectory() as d:
    t = d + "/t"; os.makedirs(t)
    for x in ("custom_components", "tests", "tools"): shutil.copytree(f"{pin}/{x}", f"{t}/{x}")
    sys.argv = ["games.py", pin, d + "/o.json", "--scorer", pin]; sys.path.insert(0, pin + "/tools/audit"); s = importlib.util.spec_from_file_location("games", gd + "/scripts/games.py"); g = importlib.util.module_from_spec(s); s.loader.exec_module(g)
    from pathlib import Path
    r = g.dup_annotate(Path(t)); ps = {(n, w): subprocess.Popen([sys.executable, me, gd, pin, pat, sc, tr], stdout=subprocess.PIPE, text=True) for n, sc in (("today", pin), ("patched", pat)) for w, tr in (("pin", pin), ("gamed", t))}
    v = {k: json.loads(p.communicate()[0]) for k, p in ps.items()}
    for n in ("today", "patched"): print(n, "edits", r, {a: (v[n, "pin"][a], v[n, "gamed"][a]) for a in v[n, "pin"] if v[n, "pin"][a] != v[n, "gamed"][a] and a[0] != "_"} or "nothing moved")
