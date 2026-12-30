"""through.py, then a fork per question file dropped in <box>/ask/<tag>/*.py, each run in the finished script's namespace."""
import os, sys, time, glob, traceback
tag = sys.argv[1]; box = os.path.join(os.path.dirname(os.path.abspath(__file__)), "ask", tag); os.makedirs(box, exist_ok=True)
sys.argv = ["through.py", "tests/features_model.py"]
code = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "through.py")).read(); exec(compile(code, "through.py", "exec"))
print("SERVING", flush=True); open(box + "/ready", "w").close(); end = time.time() + 5400
while time.time() < end:
    for q in sorted(glob.glob(box + "/*.py")):
        out = q[:-3] + ".out"
        if os.path.exists(out): continue
        open(out, "w").close()
        if os.fork() == 0:
            fd = os.open(out + ".tmp", os.O_CREAT | os.O_WRONLY | os.O_TRUNC); os.dup2(fd, 1); os.dup2(fd, 2)
            try: exec(compile(open(q).read(), q, "exec"), g)
            except BaseException: traceback.print_exc()
            sys.stdout.flush(); os.rename(out + ".tmp", out); os.utime(out); open(q[:-3] + ".done", "w").close(); os._exit(0)
    time.sleep(0.5)
