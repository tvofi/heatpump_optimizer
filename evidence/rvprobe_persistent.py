import pathlib, subprocess
probe = '''
async def _rv_persist():
    hass, coord = _cw_coord("Heating", displace=0.0)
    coord.entry.data["heat_curve_target_kind"] = "persistent"
    try:
        coord._config = type(coord._config).from_mapping(coord.entry.data)
    except Exception as e:
        print("RVPROBE cfg", e)
    await _cw_pass(coord, apply=True)
    heat = _cw_writes(hass)
    hass.states.set("select.hp_mode", FakeState("Cool", attributes={"options": _CW_OPTS}))
    n0 = len(hass.services.calls)
    await _cw_pass(coord, apply=True)
    back = [(c[1], (c[2] or {}).get("entity_id") or (c[2] or {}).get("topic"), (c[2] or {}).get("value", (c[2] or {}).get("payload"))) for c in hass.services.calls[n0:]]
    n1 = len(hass.services.calls); await _cw_pass(coord, apply=True)
    return heat, back, len(hass.services.calls) - n1
print("RVPROBE persistent:", _ca_run(_rv_persist()))

'''
t = pathlib.Path("tests/features_actuation.py"); ts = t.read_text()
anchor = 'sys.exit(R.close("FEATURE CHECKS (ACTUATION SEAM)"))'
t.write_text(ts.replace(anchor, probe + anchor))
try:
    r = subprocess.run("PYTHONPATH=tests/hastub python3 tests/features_actuation.py", shell=True, capture_output=True, text=True)
    print("rc", r.returncode); print("\n".join(l[:600] for l in r.stdout.splitlines() if "RVPROBE" in l))
finally:
    t.write_text(ts)
