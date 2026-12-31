"""D16.M6 evidence, the upgrade state. The previous tag's package writes its plan and leaves its stores; this release
sets up on them. Metric: over plan step x release, entities the old release moved that are not back at their reading
before its first write (not_back); and, with the plan running on after the upgrade, readings off the plan's row (off_plan).
Key: each entity's delivered state. The baseline is the old release's reading, never this one's.
Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894, previous tag v12.0.0, Linux x86_64 4-vCPU cloud box. From the export root:
  PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D16/s3/h10_upgrade.py [--perturb]
Expected: not_back=0, off_plan=0, moved_min>=5; exact. --perturb: not_back>0.
Hooks heatpump_optimizer.off_restore (its stored record) through async_setup_entry, async_set_mode, async_unload_entry.
Perturbation: the old release's off_restore store is lost before this release starts."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import json, subprocess
from rig import *
from homeassistant.helpers import storage

TAG = "v12.0.0"
ENTITIES = (*WRITTEN.values(), *NIGHT, "mqtt:ecl110/displace/set", "mqtt:ecl110/command")
#: the Modbus arm also drives the heat curve's persistent kind, in both releases
KIND = {"switch": {}, "modbus": {"heat_curve_target_kind": "persistent", "heat_curve_persistent_min_dwell_minutes": 15}}
STEPS = {"s": True, "d": True, "b": True, "-": False}


async def old_run(night, duties):
    """In the old release: set up, run one plan pass, and stop without an unload (a crash or a restart)."""
    hass, entry = plant(night, **KIND[night])
    base = read(hass, ENTITIES)
    await start(hass, entry, duties * 8, STEPS[duties])
    return {"base": base, "held": read(hass, ENTITIES), "disk": dict(storage._DISK), "versions": dict(storage._VERSIONS),
            "id": entry.entry_id}


async def new_run(old, night, duties, release):
    storage._DISK.clear()
    storage._VERSIONS.clear()
    storage._DISK.update({k: v for k, v in old["disk"].items() if "--perturb" not in sys.argv or "off_restore" not in k})
    storage._VERSIONS.update(old["versions"])
    hass, made = plant(night, **KIND[night])
    for e, v in old["held"].items():
        hass.states.get(e).state = v
    entry = FakeEntry(data=dict(made.data), entry_id=old["id"])
    await ha_setup_entry(integ, hass, entry)
    P._r11ar_settle(hass)
    c = entry.runtime_data
    await c._legionella.async_load()
    off_plan = 0
    if release == "plan runs on":
        await run_pass(c, duties * 8, 5, STEPS[duties])
        P._r11ar_settle(hass)
        now = read(hass, ("select.pump_mode", "number.dhw_set", "number.water_set"))
        off_plan = sum(norm(now[e]) != norm(old["held"][e]) for e in now)
    if release in ("off", "plan runs on"):
        await off(hass, entry)
    else:
        entry.disabled_by = "user"
        await ha_unload_entry(integ, hass, entry)
        P._r11ar_settle(hass)
    after = read(hass, ENTITIES)
    moved = [e for e in ENTITIES if norm(old["held"][e]) != norm(old["base"][e])]
    return len(moved), [(e, old["base"][e], old["held"][e], after[e]) for e in moved if norm(after[e]) != norm(old["base"][e])], off_plan


def old_release():
    """The previous tag's own tree, exported under $TMPDIR, running this file's old_run with its own package and tests."""
    root = tempfile.mkdtemp(prefix="d16s3_tag_")
    tar = subprocess.run(["git", "archive", TAG, "custom_components", "tests"], capture_output=True, check=True).stdout
    subprocess.run(["tar", "-x", "-C", root], input=tar, check=True)
    done = subprocess.run([sys.executable, os.path.abspath(__file__), "--old"], cwd=root, capture_output=True, text=True,
                          env={**os.environ, "PYTHONPATH": os.path.join(root, "tests", "hastub")})
    if done.returncode:
        raise SystemExit(done.stderr[-3000:])
    return json.loads(done.stdout.splitlines()[-1])


if __name__ == "__main__":
    if "--old" in sys.argv:
        out = {f"{night}|{d}": run(old_run(night, d)) for night in ("switch", "modbus") for d in STEPS}
        out["package"] = integ.__file__
        print(json.dumps(out))
        sys.exit(0)
    t = clocks()
    old = old_release()
    assert not old.pop("package").startswith(os.getcwd() + os.sep), "the old run imported this release"
    bad, wrong, fewest, cells = 0, 0, 99, 0
    for key, rec in old.items():
        night, d = key.split("|")
        for release in ("off", "disable", "plan runs on"):
            moved, left, off_plan = run(new_run(rec, night, d, release))
            bad, wrong, fewest, cells = bad + len(left), wrong + off_plan, min(fewest, moved), cells + 1
            if left or off_plan:
                print("  ", night, d, release, "left", left, "off plan", off_plan)
    print(f"RESULT not_back={bad} entities")
    print(f"RESULT off_plan={wrong} readings")
    print(f"RESULT moved_min={fewest} entities")
    print(f"RESULT cells={cells} cells")
    tail(t)
