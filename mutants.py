"""One line of tests/stress.py broken at a time, its self-checks run up to the sweep; run from the root of a scratch copy of the head."""
import subprocess,sys,os,concurrent.futures as cf
src=open("tests/stress.py").read(); STOP='    R.section("Combination sweep")\n'
assert src.count(STOP)==1
src=src.replace(STOP,'    print("SELF END", flush=True); os._exit(0)\n'+STOP)
M=[("none","",""),
("kind judged on base alone","(sum(read[lb][0] for lb in labels) / sum(read[lb][1] for lb in labels), len(labels))","(1.0, len(labels))"),
("kind reads its mildest row only","(sum(read[lb][0] for lb in labels) / sum(read[lb][1] for lb in labels), len(labels))","(min(read[lb][0]/read[lb][1] for lb in labels), len(labels))"),
("kind second look ignored","        read.update(again or {})\n","        pass\n"),
("scenario second look ignored","ratios = {**ratios, **(again or {})}","ratios = dict(ratios)"),
("saved work lowers the allowance","    return max(1.0, ratio)\n","    return ratio\n"),
("work never vouches","    return max(1.0, ratio)\n","    return 1.0\n"),
("hot water back in the sum","if here_dhw is None or not base_steps or","if True or"),
("budgeted solves count as whole","if _inputs.limits.work_budget is None:","if True:"),
("work budget not handed on","            work_budget=work_budget,\n        ))","        ))"),
("group small tank leaves",'("groups", False, _groups, tuple(_stores)),','("groups", False, _groups, tuple(k for k in _stores if k != "small-tank")),'),
("zone-group and wood heating days leave",'"summer/2z/space/wood-two-tank", "summer/zone-groups/dhw",\n                  "summer/wood-coil/dhw"','"summer/wood-coil/dhw"'),
("kinds without a baseline not named","sorted(kind for kind, labels in members.items() if not labels)","[]"),
("one factor for all is 3x","    return ratio > SWEEP_SOLVE_CPU_FACTOR\n","    return ratio > 3.0\n"),
("slow kinds wired to nothing","            not _slow_kinds,\n","            True,\n"),
("slow scenarios wired to nothing","            not _slow_solves,\n","            True,\n"),
]
def run(i):
    n,a,b=M[i]
    if a and src.count(a)!=1: return f"{n}: PATTERN {src.count(a)}x"
    p=f"tests/stress_m{i}.py"; open(p,"w").write(src.replace(a,b) if a else src)
    r=subprocess.run([sys.executable,p],capture_output=True,text=True); os.remove(p)
    f=[l.strip()[:150] for l in r.stdout.splitlines() if l.strip().startswith("FAIL")]
    return f"{n}: {'end' if 'SELF END' in r.stdout else 'CRASH '+r.stderr[-200:]}; {len(f)} red {f[:3]}"
with cf.ThreadPoolExecutor(9) as ex:
    for x in ex.map(run,range(len(M))): print(x,flush=True)
