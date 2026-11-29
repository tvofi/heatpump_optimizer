import subprocess, sys, pathlib
wt = pathlib.Path(sys.argv[1]); f = wt/"tools/audit/seat/merge_train.py"
orig = f.read_text()
M = [
 ("M1 READMIT_SAME_VERDICT without READMIT_ON_GREEN", "READMIT_SAME_VERDICT = (HOLDER, BRANCH_POLICY, PREFLIGHT_PARK) + READMIT_ON_GREEN", "READMIT_SAME_VERDICT = (HOLDER, BRANCH_POLICY, PREFLIGHT_PARK)"),
 ("M2 cls-not-in arm unconditional", "        if cls not in READMIT_ON_GREEN:\n            return None", "        if True:\n            return None"),
 ("M3 GREEN test off", "        if code != 0:\n            return (f\"readmit:", "        if False:\n            return (f\"readmit:"),
 ("M4 carry test off", "        return None if code == 0 else (\n            f\"readmit: [{cls}] skip at this verdict; the verdict", "        return None if True else (\n            f\"readmit: [{cls}] skip at this verdict; the verdict"),
 ("M5 HeadRed cls None", 'cls=CI_TIMEOUT if red == ["TIMEOUT"] else None)', 'cls=None)'),
 ("M6 carried approval cls removed", 'raise Stop("approve", "head moved before the carried approval", cls=HEAD_MOVED)', 'raise Stop("approve", "head moved before the carried approval")'),
 ("M7 mandate approval cls removed", 'raise Stop("approve", "head moved before the mandate approval", cls=HEAD_MOVED)', 'raise Stop("approve", "head moved before the mandate approval")'),
 ("M8 land cls removed", 'raise Stop("approve", "head moved", cls=HEAD_MOVED)', 'raise Stop("approve", "head moved")'),
 ("M9 --only ignored", "others = [] if only else t.ready_batch(", "others = t.ready_batch("),
 ("M10 is_sha guard off", "        if not is_sha(h):\n            return f\"readmit:", "        if False:\n            return f\"readmit:"),
 ("M11 fetch deleted", '        self.run(["git", "fetch", "-q", "origin", self.base, v, h])\n', ''),
 ("M12 live_classify on_main True", "return classify_cmd(self, h, pr, False)", "return classify_cmd(self, h, pr, True)"),
 ("M13 verdict-equality guard dropped (reviewer's own)", 'if rec.get("state") != "skipped" or str(item.get("verdict") or "") != str(rec.get("verdict") or ""):', 'if rec.get("state") != "skipped":'),
 ("M14 --verdict-only dropped (reviewer's own)", '"--main", f"origin/{self.base}",\n                            "--verdict-only"])', '"--main", f"origin/{self.base}"])'),
 ("M15 readmit_refusal call removed in train_add (reviewer's own)", "            why = t.readmit_refusal(item, queue_seen_read(t.state).get(str(pr)) or {})", "            pass"),
 ("M16 preflight PASS check inverted (reviewer's own)", 'return None if status == "PASS" else f"{step}', 'return None if True else f"{step}'),
]
for name, a, b in M:
    n = orig.count(a)
    if n != 1:
        print(f"{name}: NOT-APPLIED (pattern count {n})"); continue
    f.write_text(orig.replace(a, b))
    try:
        r = subprocess.run([sys.executable, "tools/audit/seat/merge_train.py", "--self-test"], cwd=wt, capture_output=True, text=True, timeout=600)
        out = r.stdout + r.stderr
        summ = [l for l in out.splitlines() if "checks," in l and "failed" in l]
        fails = [l.strip() for l in out.splitlines() if l.startswith("  FAIL")]
        print(f"{name}: {'KILLED' if (r.returncode or fails) else 'SURVIVED'} rc={r.returncode} {summ[-1] if summ else ''}")
        for l in fails[:4]: print("    " + l[:200])
    finally:
        f.write_text(orig)
print("restored:", f.read_text() == orig)
