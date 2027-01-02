import importlib.util, json, subprocess, sys
R = "./"


def load(tree):
    s = importlib.util.spec_from_file_location("g_" + tree, R + tree + "/tools/policy/budget_raise_gate.py")
    m = importlib.util.module_from_spec(s)
    sys.modules["g_" + tree] = m
    sys.path.insert(0, R + tree + "/tools/policy")
    s.loader.exec_module(m)
    return m


old, new = load("base"), load("head")
P = "tests/work_budgets.json"
txt = open(R + "head/" + P).read()


def plant(what, edit, path=P, text=txt, null=False):
    d = json.loads(text)
    edit(d)
    got = new.file_raises(path, text, json.dumps(d))
    print(("ok  " if bool(got) != null else "MISS"), what, "->", got[:2])


H = "one tank, 35 l"
plant("null", lambda d: None, null=True)
plant("pi4_s 52 to 53", lambda d: d["houses"][H].update(pi4_s=53))
plant("pi4_s falls", lambda d: d["houses"][H].update(pi4_s=51), null=True)
plant("calls +1", lambda d: d["houses"][H].update(calls=12850))
plant("sub_steps +1", lambda d: d["houses"][H].update(sub_steps=865))
plant("rows +1", lambda d: d["houses"][H].update(sub_step_rows=46585))
plant("gradients +1", lambda d: d["houses"][H].update(gradients=926))
plant("replayed +1", lambda d: d["replayed_day"].update({"synthetic-dhw-only.json": 4370421}))
plant("house removed", lambda d: d["houses"].pop(H))
plant("pi4_s removed", lambda d: d["houses"][H].pop("pi4_s"))
plant("renamed", lambda d: d["houses"].update({"one tank, 35 litres": d["houses"].pop(H)}))
plant("pi4_s a dict", lambda d: d["houses"][H].update(pi4_s={"now": 99}))
plant("pi4_s a string", lambda d: d["houses"][H].update(pi4_s="99"))
plant("pi4_s nan", lambda d: d["houses"][H].update(pi4_s=float("nan")))
plant("pi4_s true", lambda d: d["houses"][H].update(pi4_s=True))
plant("unknown top key", lambda d: d.update(slack=1))
plant("us_per_sub_step up", lambda d: d["houses"][H].update(us_per_sub_step=999))
plant("a new kind at 900 s", lambda d: d["houses"].update({"new": {"pi4_s": 900}}))
# every other budget file: a raise of each numeric leaf is judged alike by both copies of the gate
files = subprocess.run(["git", "-C", R + "head", "ls-files", "*_budgets.json"], capture_output=True, text=True).stdout.split()
n = diff = 0
for f in files:
    if f == P:
        continue
    t = open(R + "head/" + f).read()
    flat = old.flatten(json.loads(t))
    for leaf, v in flat.items():
        for delta in ("up", "down", "gone"):
            if delta != "gone" and not old._num(v):
                continue
            d = json.loads(t)
            o = d
            for k in leaf[:-1]:
                o = o[k]
            if delta == "gone":
                o.pop(leaf[-1])
            else:
                o[leaf[-1]] = v + (1 if delta == "up" else -1)
            if n > 60000:
                break
            n += 1
            kinds = old.kind_of(old._schema(f), leaf), new.kind_of(new._schema(f), leaf)
            diff += kinds[0] != kinds[1]
print("other files", len(files) - 1, "leaves moved", n, "judged otherwise by the head's gate", diff)
b = lambda p, t: open(R + t + "/" + p).read()
print("this diff, by the head's gate:")
import os
tot = {}
for f in files:
    ot = b(f, "base") if os.path.exists(R + "base/" + f) else None
    r = new.file_raises(f, ot, b(f, "head"))
    if r:
        tot[f] = len(r)
        print(f, len(r), [x for x in r if "traced" not in x])
print(tot, "by the base's gate on the new file:", len(old.file_raises(P, None, txt)))
