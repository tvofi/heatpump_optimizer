"""B4 (run from the repository root): the finished roster, timed, and the batch against one git call per commit."""
import collections, json, random, subprocess, sys, time
sys.path.insert(0, "tools/audit/seat")
import roster_lib as rl
P = "dev/programme/rosters/wave-r12-groups.json"; TIP = "origin/handoff/audit-r12-roster"
src = subprocess.check_output(["git", "show", "cbb8ba20643d44a5ae7fc987263977e7d053bbcd:tools/audit/seat/roster_lib.py"], text=True)
import types; old = types.ModuleType("old"); old.__file__ = rl.__file__; exec(compile(src, "old", "exec"), old.__dict__)
text = subprocess.check_output(["git", "show", f"{TIP}:{P}"], text=True)
main = subprocess.check_output(["git", "rev-list", "--first-parent", "-400", rl.MAIN_REF], text=True).split()
allc = subprocess.check_output(["git", "rev-list", "-3000", rl.MAIN_REF], text=True).split()
rnd = random.Random(1); r = json.loads(text); n = 0
for g in r["groups"]:
    if g["resume"]["stage"] == "done":
        g["carry"] = [f"{rl.carry_text(c)} [implemented: {rnd.choice(main)}]" for c in g.get("carry") or ["own"]]
        n += len(g["carry"])
fin = json.dumps(r); path = P.replace("r12", "r13")
print("finished roster:", sum(g["resume"]["stage"] == "done" for g in r["groups"]), "done groups,", n, "carries")
if len(sys.argv) > 1:
    open(sys.argv[1], "w").write(fin); sys.exit()
off = subprocess.check_output(["git", "rev-list", "-40", TIP, "--not", rl.MAIN_REF], text=True).split()
marks = sorted({s for t in (text, fin) for s in rl._implemented(json.loads(t)["groups"])})
line = set(subprocess.check_output(["git", "rev-list", "--first-parent", rl.MAIN_REF], text=True).split())
inner = [c for c in subprocess.check_output(["git", "rev-list", "--merges", rl.MAIN_REF], text=True).split() if c not in line]
ask = marks + rnd.sample(allc, 60) + rnd.sample(inner, 40) + off[:15] + [c[:9] for c in rnd.sample(allc, 20)] + ["0" * 40, "abcdef0"]
from concurrent.futures import ThreadPoolExecutor
with ThreadPoolExecutor(4) as ex: slow = dict(zip(ask, ex.map(lambda s: old._touched(".", s, rl.MAIN_REF), ask)))
fast = rl._touched(".", ask)
bad = [s for s in slow if slow[s] != fast[s]]
kinds = collections.Counter(type(v).__name__ for v in slow.values())
print(f"{len(slow)} commits ({len(marks)} from marks, {len(inner)} inner merges to draw from), {dict(kinds)}: {len(bad)} differ", bad[:3])
diff = tot = 0
for t in (text, fin):
    G = rl.groups_of(json.loads(t)); f = rl._touched(".", rl._implemented(G.values()))
    for g in G.values():
        tot += 1; diff += rl.done_why(g, ".", groups=G, touched=f) != rl.done_why(g, ".", groups=G, touched=slow)
print(f"{tot} group answers on the two rosters, {diff} differ")
sys.exit(bool(bad or diff))
