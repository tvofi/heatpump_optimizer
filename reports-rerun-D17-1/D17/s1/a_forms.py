"""D17-s1 a_forms: what every options step renders (field, section, type, default, bounds).
METRIC: number of enumerated options-step lines whose flow method returns a form or menu.
RUN: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D17/s1/a_forms.py [--dump]
EXPECTED: rendered == steps exact. BASELINE 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rig, asyncio
n = ok = 0
for step in rig.OPT_STEPS:
    n += 1
    flow, entry, hass = rig.new_flow({**rig.BASE_DATA})
    try:
        f = asyncio.run(getattr(flow, f"async_step_{step}")(None))
        ok += f.get("type") in ("form", "menu")
        print("##", step, f.get("type"), f.get("menu_options") if f.get("type") == "menu" else f.get("errors"))
        sch = f.get("data_schema")
        if sch is not None and "--dump" in sys.argv:
            def show(s, pre):
                for k, v in s.items():
                    if type(v).__name__ == "section":
                        show(v.schema.schema, pre + str(k) + "/"); continue
                    d = getattr(k, "default", None)
                    try: d = d() if callable(d) else d
                    except Exception as e: d = repr(e)
                    c = getattr(v, "config", None)
                    print("  ", pre + str(k), "|", type(k).__name__, "|", type(v).__name__, "|", repr(c if c is not None else v)[:170], "|", repr(d)[:60])
            show(sch.schema, "")
    except Exception as e:
        print("##", step, "RAISED", type(e).__name__, str(e)[:150])
print(f"RESULT steps={n} count"); print(f"RESULT rendered={ok} count")
print("RESULT thread_factor=", rig.thread_factor(), sep=""); print(f"RESULT load1={rig.load1()}")
