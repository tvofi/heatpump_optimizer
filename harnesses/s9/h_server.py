# Execs tests/entities.py of the tree (argv[1]) once, then serves probe files from argv[2] against its globals.
import sys, os, io, time, traceback, contextlib
from pathlib import Path
root = Path(sys.argv[1]).resolve(); q = Path(sys.argv[2]).resolve(); q.mkdir(exist_ok=True)
os.chdir(root); sys.path[0] = str(root / "tests")
g = {"__name__": "__main__", "__file__": str(root / "tests/entities.py")}
sys.argv = [str(root / "tests/entities.py")]
t = time.time()
log = open(q / "suite.log", "w")
try:
    with contextlib.redirect_stdout(log), contextlib.redirect_stderr(log):
        exec(compile((root / "tests/entities.py").read_text(), g["__file__"], "exec"), g)
    st = "completed"
except SystemExit as e:
    st = f"SystemExit {e.code}"
except BaseException:
    st = "CRASH " + traceback.format_exc()
log.close()
(q / "status").write_text(f"{st} in {time.time()-t:.0f}s\n")
while not (q / "stop").exists():
    for p in sorted(q.glob("*.probe")):
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            try:
                exec(compile(p.read_text(), str(p), "exec"), g)
            except BaseException:
                print(traceback.format_exc())
        p.with_suffix(".out").write_text(buf.getvalue()); p.unlink()
    time.sleep(0.5)
