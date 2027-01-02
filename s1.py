"""Attack 1: the fault at both ends and the null control, every command hashed."""
import asyncio
import hashlib
import json
import traceback

from rig import run


def show(name, kind="switch.hp", **k):
    try:
        r = asyncio.run(run(kind=kind, **k))
    except Exception as e:  # noqa: BLE001
        traceback.print_exc()
        print(name, "ERR", repr(e)[:300])
        return None
    h = hashlib.sha1(json.dumps(r["log"]).encode()).hexdigest()[:10]
    print(f"{name:44s} sw={r['switch'][:9]} n={len(r['log'])} h={h} run={r['running']} stuck={r['stuck']} "
          f"armed={r['armed']} held={r['held']}", flush=True)
    return r


if __name__ == "__main__":
    for d in ("off", "control"):
        show(f"{d}: no fault", duty=d)
        for f in ("price", "weather", "solve", "save", "save_accuracy", "mqtt", "mode", "number.valve", "number.freq", "switch.hp"):
            show(f"{d}: {f} fails at once", duty=d, hang=f, arm="fail")
            show(f"{d}: {f} hangs", duty=d, hang=f)
