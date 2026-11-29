# reviewer's mutant driver: apply each mutant to tests/replay.py in the worktree, run controls()+corpus, restore
import subprocess, sys, pathlib
wt = pathlib.Path(sys.argv[1]); W = pathlib.Path(sys.argv[2])
f = wt / "tests/replay.py"; orig = f.read_text()
OLDRE = '''    m = re.search(r"\\n  replay:\\n(?:    .*\\n|[ \\t]*\\n)*?"
                  r"    timeout-minutes: (\\d+)\\n", workflow)
    return int(m.group(1)) if m else None
'''
M = {
 "0-none": (None, None),
 "1-regex-back": ('    header = "\\n  replay:\\n"\n', OLDRE + '    header = "\\n  replay:\\n"\n'),
 "2-blank-ends-job": ('and line.strip(" \\t"):', ':'),
 "3-first-header-only": ('start = workflow.find(header, start + 1)', 'start = -1'),
 "4-strip-spaces-only": ('line.strip(" \\t")', 'line.strip(" ")'),
 "5-no-fullmatch": ('_REPLAY_CAP_LINE.fullmatch(line)', '_REPLAY_CAP_LINE.match(line)'),
 "6-search": ('_REPLAY_CAP_LINE.fullmatch(line)', '_REPLAY_CAP_LINE.search(line)'),
 "7-indent-3": ('line.startswith("    ")', 'line.startswith("   ")'),
 "8-no-break": ('                break\n            pos = end + 1', '                pass\n            pos = end + 1'),
 "9-strip-all": ('line.strip(" \\t")', 'line.strip()'),
 "10-cap-d-star": ('timeout-minutes: (\\d+)")', 'timeout-minutes: (\\d*)")'),
 "11-start-plus-len": ('start = workflow.find(header, start + 1)', 'start = workflow.find(header, start + len(header))'),
}
code = ("import sys; sys.path[:0]=[sys.argv[1]+'/tests/hastub',sys.argv[1]+'/tests']; import replay;"
        "r=replay.controls(); bad=[(n,d) for n,ok,d in r if not ok]; print(len(r),'checks',len(bad),'failed');"
        "[print('FAIL',n,d) for n,d in bad]")
for name,(a,b) in M.items():
    if a is not None:
        assert orig.count(a)==1, (name, orig.count(a)); f.write_text(orig.replace(a,b))
    try:
        c = subprocess.run([sys.executable,"-c",code,str(wt)],capture_output=True,text=True,timeout=200)
        out=(c.stdout+c.stderr).strip().splitlines()
        e = subprocess.run([sys.executable,str(W/"ev/equiv.py"),str(wt)],capture_output=True,text=True,timeout=200)
        eq=(e.stdout+e.stderr).strip().splitlines()[-1:]
    except subprocess.TimeoutExpired as ex:
        out=["TIMEOUT"]; eq=["TIMEOUT"]
    finally:
        f.write_text(orig)
    print(f"== {name}"); [print("  ",l) for l in out if l.startswith(("FAIL","4","3","Trace","TIMEOUT")) or "Error" in l]; print("   corpus:", *eq)
print("RESTORED" if f.read_text()==orig else "NOT RESTORED")
