import subprocess, sys, shutil, pathlib
f = pathlib.Path("tools/audit/seat/merge_train.py"); orig = f.read_text()
M = {
 "M1 READMIT_ON_GREEN out of SAME_VERDICT": ("READMIT_SAME_VERDICT = (HOLDER, BRANCH_POLICY, PREFLIGHT_PARK) + READMIT_ON_GREEN", "READMIT_SAME_VERDICT = (HOLDER, BRANCH_POLICY, PREFLIGHT_PARK)"),
 "M2 green check dropped": ("        if code != 0:\n            return (f\"readmit: [{cls}]", "        if False:\n            return (f\"readmit: [{cls}]"),
 "M3 carry result ignored": ("return None if code == 0 else (\n            f\"readmit: [{cls}] skip at this verdict; the verdict", "return None if True else (\n            f\"readmit: [{cls}] skip at this verdict; the verdict"),
 "M4 HeadRed no TIMEOUT class": ("cls=CI_TIMEOUT if red == [\"TIMEOUT\"] else None)", "cls=None)"),
 "M5 land head-moved class": ("raise Stop(\"approve\", \"head moved\", cls=HEAD_MOVED)", "raise Stop(\"approve\", \"head moved\")"),
 "M6 carried-approval head-moved class": ("\"head moved before the carried approval\", cls=HEAD_MOVED)", "\"head moved before the carried approval\")"),
 "M7 mandate-approval head-moved class": ("\"head moved before the mandate approval\", cls=HEAD_MOVED)", "\"head moved before the mandate approval\")"),
 "M8 --only ignored": ("others = [] if only else t.ready_batch", "others = t.ready_batch"),
 "M9 fetch dropped": ("        self.run([\"git\", \"fetch\", \"-q\", \"origin\", self.base, v, h])\n", ""),
 "M10 readmit_refusal not called": ("why = t.readmit_refusal(item, queue_seen_read(t.state).get(str(pr)) or {})", "why = None"),
 "M11 unreadable head not refused": ("        if not is_sha(h):\n            return f\"readmit", "        if False:\n            return f\"readmit"),
 "M12 live_classify on_main True": ("return classify_cmd(self, h, pr, False)", "return classify_cmd(self, h, pr, True)"),
 "M13 preflight park branch dropped": ("        if cls == PREFLIGHT_PARK:\n            status, step, why", "        if False:\n            status, step, why"),
 "M14 verdict-mismatch guard dropped": ("if rec.get(\"state\") != \"skipped\" or str(item.get(\"verdict\") or \"\") != str(rec.get(\"verdict\") or \"\"):", "if rec.get(\"state\") != \"skipped\":"),
}
try:
  for name,(a,b) in M.items():
    assert orig.count(a)==1, name
    f.write_text(orig.replace(a,b))
    p = subprocess.run(["python3","tools/audit/seat/merge_train.py","--self-test"],capture_output=True,text=True,timeout=600)
    out = p.stdout+p.stderr
    fails = [l for l in out.splitlines() if l.lstrip().startswith("FAIL")]
    tail = out.strip().splitlines()[-1] if out.strip() else ""
    print(f"{'KILLED' if p.returncode else 'SURVIVED'} {name}: rc={p.returncode} {tail[:120]}")
    for l in fails[:3]: print("    ", l.strip()[:200])
    sys.stdout.flush()
finally:
  f.write_text(orig)
