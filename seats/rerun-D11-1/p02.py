# wrapper for the D11-s1-02 perturbation: the harness reads no CI file, its list of CI commands is the third item of CASES.
# Adds, in memory, a CI command that runs host_probe's control, then runs the harness unchanged otherwise.
import sys, os
p = os.path.abspath("dev/audit/rounds/round13/D11/s1/hand_only.py")
src = open(p).read(); mark = 'if __name__ == "__main__":'
add = 'k="tests/host_probe.py"; _f,_g,_c=CASES[k]; CASES[k]=(_f,_g,_c+[_c[0]+[_g]])\n'
assert src.count(mark) == 1
sys.path.insert(0, os.path.dirname(p)); sys.argv = [p]
exec(compile(src.replace(mark, add + mark), p, "exec"), {"__name__": "__main__", "__file__": p})
