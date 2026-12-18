import subprocess, sys, pathlib
F = pathlib.Path("custom_components/heatpump_optimizer/scenario_offer.py")
H = pathlib.Path("tests/harness.py")
orig, horig = F.read_text(), H.read_text()
L = orig.splitlines(keepends=True)
def dl(n): return "".join(l for i, l in enumerate(L, 1) if i != n)
base_h = subprocess.run(["git","show","99d5cea938fce3eb7836ee9f6c272274def7d642:tests/harness.py"],capture_output=True,text=True).stdout
tup = orig.replace("""
        @callback
        def _drop() -> None:
            # Returns None: HA schedules a truthy on_unload return as a task, and a
            # non-coroutine one fails the unload (FAILED_UNLOAD, v10.4.16).
            bucket.pop(eid, None)
            _BACKFILL_TASKS.pop((id(hass), eid), None)

        on_unload(_drop)""", """        on_unload(lambda: (bucket.pop(eid, None), _BACKFILL_TASKS.pop((id(hass), eid), None)))""")
assert tup != orig
ret = orig.replace("            _BACKFILL_TASKS.pop((id(hass), eid), None)\n\n", "            _BACKFILL_TASKS.pop((id(hass), eid), None)\n            return True\n\n")
assert ret != orig
nodeco = orig.replace("        @callback\n        def _drop", "        def _drop")
lam = orig.replace("on_unload(_drop)\n", "on_unload(lambda: _drop())\n")
hfs = horig.replace("            entry.state = ConfigEntryState.FAILED_UNLOAD\n            raise", "            raise")
assert hfs != horig
M = {
 "fix-reverted": (tup, horig),
 "fix-reverted+base-harness": (tup, base_h),
 "base-harness-only": (orig, base_h),
 "CALL_DEL-713-bucket.pop": (dl(713), horig),
 "CALL_DEL-714-BACKFILL_TASKS.pop": (dl(714), horig),
 "CALL_DEL-716-on_unload": (dl(716), horig),
 "drop-returns-True": (ret, horig),
 "drop-@callback (equivalent?)": (nodeco, horig),
 "lambda-calling-_drop (compliant form)": (lam, horig),
 "harness-no-FAILED_UNLOAD": (orig, hfs),
}
try:
  for name,(src,hs) in M.items():
    F.write_text(src); H.write_text(hs)
    p = subprocess.run([sys.executable,"tests/_slice_r11ul.py"],capture_output=True,text=True,env={**__import__("os").environ,"PYTHONPATH":"tests/hastub"})
    fails=[l.strip() for l in p.stdout.splitlines() if l.lstrip().startswith("FAIL")]
    print(f"== {name}: rc={p.returncode} fails={len(fails)}")
    for f in fails: print("   ", f[:200])
    if p.returncode and not fails: print(p.stderr[-800:])
finally:
  F.write_text(orig); H.write_text(horig)
