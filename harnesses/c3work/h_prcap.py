import sys, io, json, os, tempfile, contextlib, importlib.util
p = sys.argv[1]
s = importlib.util.spec_from_file_location("pc", p); m = importlib.util.module_from_spec(s); s.loader.exec_module(m)
fd, r = tempfile.mkstemp(suffix=".json"); os.write(fd, json.dumps({"groups": [{"group": "G0", "resume": {"stage": "done"}}]}).encode()); os.close(fd)
m.read_classes = lambda slug: ({"production": [], "machinery": [], "unread": []}, "")
m.open_slots = lambda: 20
err = io.StringIO()
with contextlib.redirect_stderr(err):
    m.main(["dispatch-gate", "--roster-file", r, "--machinery", "o/r"])
os.unlink(r)
n = len([l for l in err.getvalue().splitlines() if l.strip()])
claimed = 1 if "one per call" in (m.__doc__ or "") else n
print(n - claimed)
