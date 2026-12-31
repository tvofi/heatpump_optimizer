"""oneblock.py PROGRAM SCRIPT REC TITLE N: one block with what it needs, N times, each in a process of its own; its FAIL lines"""
import collections,importlib.util,json,os,subprocess,sys
if len(sys.argv)==6:
    c=collections.Counter()
    for _ in range(int(sys.argv[5])):
        o=subprocess.run([sys.executable,*sys.argv[:5]],capture_output=True,text=True).stdout.split("\n")
        c[tuple(l.split("[")[0].strip() for l in o if l.startswith("  FAIL")) or "all ok" if any(l.startswith("  ok") for l in o) else "no output"]+=1
    print(dict(c)); sys.exit()
prog,scr,rec,title=sys.argv[1:5]
sp=importlib.util.spec_from_file_location("blocks",prog); b=importlib.util.module_from_spec(sp); sp.loader.exec_module(b)
s=b.Script(scr); l=b.Links(s,json.load(open(rec))); n={x for x in s.blocks if x.startswith(title)}
r=b.Runner(s); r.run(sorted(l.closure({i for i,x in enumerate(s.block) if x in n and i not in s.tail}|l.base|l.standing(n)))); sys.stdout.flush(); os._exit(0)
