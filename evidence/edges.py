import os, signal, subprocess, sys, threading
import gate_lock as g
real = subprocess.Popen
def shim(sig):
    def popen(*a, **k):
        p = real(*a, **k); os.kill(os.getpid(), sig); return p
    return popen
case = sys.argv[1]
if case == "ign":
    signal.signal(signal.SIGTERM, signal.SIG_IGN); g.subprocess.Popen = shim(signal.SIGTERM)
    print("ign rc", g.run_group(["true"]), "handler", signal.getsignal(signal.SIGTERM) is signal.SIG_IGN)
elif case == "int":
    g.subprocess.Popen = shim(signal.SIGINT)
    try: g.run_group(["sleep", "5"]); print("int: no raise")
    except KeyboardInterrupt: print("int: KeyboardInterrupt re-delivered, handler", signal.getsignal(signal.SIGINT) is signal.default_int_handler)
elif case == "thread":
    out = []
    t = threading.Thread(target=lambda: out.append(g.run_group(["true"]))); t.start(); t.join()
    print("thread rc", out, "handler unchanged", signal.getsignal(signal.SIGTERM) is signal.SIG_DFL)
elif case == "dfl":
    g.subprocess.Popen = shim(signal.SIGTERM); g.run_group(["sleep", "5"]); print("dfl: survived?!")
elif case == "failraise":
    signal.signal(signal.SIGTERM, lambda n,f: sys.exit(143))
    def bad(*a, **k):
        os.kill(os.getpid(), signal.SIGTERM); raise OSError("spawn failed")
    g.subprocess.Popen = bad
    try: g.run_group(["x"])
    except OSError as e: print("failraise: OSError propagated, held SIGTERM dropped:", e)
