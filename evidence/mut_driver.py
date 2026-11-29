import subprocess, sys, pathlib, shutil
wt = pathlib.Path(sys.argv[1]); f = wt/"tools/audit/seat/merge_train.py"
orig = f.read_text()
drv = ("import sys; sys.path.insert(0,'tools/audit/seat'); import merge_train as m\n"
       "fails=[]\n"
       "def check(n,ok,*a,**k):\n  (None if ok else fails.append(n))\n"
       "m._skip_readmit_self_test(check)\n"
       "print('FAILS',len(fails)); [print('  FAIL',x[:110]) for x in fails]\n")
M = [
 ("on-green join", "READMIT_SAME_VERDICT = (HOLDER, BRANCH_POLICY, PREFLIGHT_PARK) + READMIT_ON_GREEN", "READMIT_SAME_VERDICT = (HOLDER, BRANCH_POLICY, PREFLIGHT_PARK)"),
 ("headred cls", 'cls=CI_TIMEOUT if red == ["TIMEOUT"] else None)', 'cls=None)'),
 ("headred cls any-timeout", 'cls=CI_TIMEOUT if red == ["TIMEOUT"] else None)', 'cls=CI_TIMEOUT if "TIMEOUT" in red else None)'),
 ("land head-moved", 'raise Stop("approve", "head moved", cls=HEAD_MOVED)', 'raise Stop("approve", "head moved")'),
 ("carried head-moved", 'raise Stop("approve", "head moved before the carried approval", cls=HEAD_MOVED)', 'raise Stop("approve", "head moved before the carried approval")'),
 ("mandate head-moved", 'raise Stop("approve", "head moved before the mandate approval", cls=HEAD_MOVED)', 'raise Stop("approve", "head moved before the mandate approval")'),
 ("green gate", "        if code != 0:\n            return (f\"readmit: [{cls}] skip at this verdict; the live head", "        if False:\n            return (f\"readmit: [{cls}] skip at this verdict; the live head"),
 ("green gate ==1 only", "        if code != 0:\n            return (f\"readmit: [{cls}] skip at this verdict; the live head", "        if code == 1:\n            return (f\"readmit: [{cls}] skip at this verdict; the live head"),
 ("carry gate", "return None if code == 0 else (\n            f\"readmit: [{cls}] skip at this verdict; the verdict", "return None if True else (\n            f\"readmit: [{cls}] skip at this verdict; the verdict"),
 ("carry ==1 only", "return None if code == 0 else (\n            f\"readmit: [{cls}] skip at this verdict; the verdict", "return None if code != 1 else (\n            f\"readmit: [{cls}] skip at this verdict; the verdict"),
 ("verdict-only flag", '"--verdict-only"])', '])'),
 ("fetch", '        self.run(["git", "fetch", "-q", "origin", self.base, v, h])\n', ''),
 ("sha guard", "        if not is_sha(h):", "        if False:"),
 ("same-verdict guard", 'if rec.get("state") != "skipped" or str(item.get("verdict") or "") != str(rec.get("verdict") or ""):', 'if rec.get("state") != "skipped":'),
 ("class guard", "        if cls not in READMIT_ON_GREEN:\n            return None\n", ""),
 ("stop except", "        except Stop as s:\n            code, line = None, s.why", "        except ZeroDivisionError as s:\n            code, line = None, s.why"),
 ("pf park", 'return None if status == "PASS" else f"{step}', 'return None if True else f"{step}'),
 ("live_classify on_main", "return classify_cmd(self, h, pr, False)", "return classify_cmd(self, h, pr, True)"),
 ("only", "others = [] if only else t.ready_batch(", "others = t.ready_batch("),
 ("only plumb", "front=a.front, only=a.only)", "front=a.front)"),
]
for name, a, b in M:
    n = orig.count(a)
    if n != 1: print(f"MUTANT {name}: anchor count {n}, SKIPPED"); continue
    f.write_text(orig.replace(a, b))
    try:
        r = subprocess.run([sys.executable, "-c", drv], cwd=wt, capture_output=True, text=True, timeout=300)
        out = (r.stdout + r.stderr).strip().splitlines()
        res = out[0] if out and out[0].startswith("FAILS") else "CRASH " + (out[-1] if out else "")
        killed = not res.startswith("FAILS 0")
        print(f"MUTANT {name}: {'KILLED' if killed else 'SURVIVED'} {res}")
        for l in out[1:4]: print("   ", l)
    finally:
        f.write_text(orig)
subprocess.run(["git","-C",str(wt),"diff","--stat"])
