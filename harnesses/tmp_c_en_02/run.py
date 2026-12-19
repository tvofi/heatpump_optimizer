import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.getcwd())
import chk
name, *args = sys.argv[1:]
r, v, t = chk.C[name](*args)
print(f"{r} => {v}" + (f" | {t}" if t else ""))
