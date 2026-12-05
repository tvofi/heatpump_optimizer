import pathlib, subprocess, sys
probe = '''
# REVIEWER PROBE (not committed): a heating install, two passes; the second pass must not hand back.
async def _rv_two_heat():
    hass, coord = _cw_coord("Heating", displace=-2.0)
    await _cw_pass(coord, apply=True)
    n1 = len(hass.services.calls)
    await _cw_pass(coord, apply=True)
    return _cw_writes(hass, n1), [(c[1], (c[2] or {}).get("entity_id") or (c[2] or {}).get("topic"), (c[2] or {}).get("value", (c[2] or {}).get("payload"))) for c in hass.services.calls[n1:]]
_rv = _ca_run(_rv_two_heat())
print("RVPROBE second-heating-pass writes:", _rv[0] if not isinstance(_rv, str) else _rv)
print("RVPROBE calls:", _rv[1] if not isinstance(_rv, str) else "")

'''
t = pathlib.Path("tests/features_actuation.py"); ts = t.read_text()
m = pathlib.Path("custom_components/heatpump_optimizer/supply_hold.py"); ms = m.read_text()
anchor = 'sys.exit(R.close("FEATURE CHECKS (ACTUATION SEAM)"))'
t.write_text(ts.replace(anchor, probe + anchor))
try:
    for label, mut in (("head", False), ("mutant handback_always", True)):
        if mut:
            m.write_text(ms.replace("    if note_cooling(held, inp, signals) is not None and not fault_hold.held(entry):",
                                    "    note_cooling(held, inp, signals)\n    if not fault_hold.held(entry):"))
        r = subprocess.run("PYTHONPATH=tests/hastub python3 tests/features_actuation.py", shell=True, capture_output=True, text=True)
        print("==", label, "rc", r.returncode)
        print("\n".join(l[:400] for l in r.stdout.splitlines() if "RVPROBE" in l or l.strip().startswith("FAIL")))
finally:
    t.write_text(ts); m.write_text(ms)
