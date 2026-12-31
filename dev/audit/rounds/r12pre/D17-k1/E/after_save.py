"""D17-k1 E: every group-E options page's `after_save` routes where strings.json says.

Metric: per page, posting the untouched form with after_save=menu must return a
menu whose options list the page (strings.json selector.after_save.options.menu
"Return to the section menu") and with after_save=close a create_entry
("Close the dialog"); RESULT misrouted=<count of pages failing either>.
Key: the flow result type / menu_options production returns.
Run: PYTHONPATH=tests/hastub python3 dev/audit/rounds/r12pre/D17-k1/E/after_save.py [--perturb]
Expected: misrouted=0 of 20 cases (baseline 20d2f3a9); --perturb breaks AFTER_SAVE_CLOSE handling (patch
config_flow.AFTER_SAVE_CLOSE to a value nobody posts) so every close returns the menu: misrouted=10.
Machine: shared sandbox, linux.
"""
import sys, asyncio
sys.path.insert(0, "dev/audit/rounds/r12pre/D17-k1/E")
from common import *  # noqa
from common import untouched_post, options_flow, tail

PAGES = ["building", "building_preset", "hot_water", "hot_water_pumps", "hot_water_tank", "learning",
         "learning_features", "quick_setup", "thermal_model", "thermal_model_zones"]
if "--perturb" in sys.argv:
    config_flow.AFTER_SAVE_CLOSE = "nobody-posts-this"


async def one(step, choice):
    flow, entry, hass = options_flow()
    shown = await getattr(flow, f"async_step_{step}")(None)
    if shown.get("type") != "form":
        return f"{step}: not a form {shown.get('type')}"
    post = untouched_post(shown["data_schema"])
    post["after_save"] = choice
    res = await getattr(flow, f"async_step_{step}")(post)
    t = res.get("type")
    if choice == "menu":
        opts = res.get("menu_options") or {}
        names = list(opts) if not isinstance(opts, list) else opts
        ok = t == "menu" and step in names
    else:
        ok = t == "create_entry"
    return None if ok else f"{step}/{choice}: type={t} step={res.get('step_id')} opts={res.get('menu_options')}"


async def main():
    bad, n = [], 0
    for step in PAGES:
        for choice in ("menu", "close"):
            n += 1
            r = await one(step, choice)
            if r:
                bad.append(r)
    for b in bad:
        print("MISROUTE", b)
    print(f"RESULT pages={len(PAGES)}")
    print(f"RESULT cases={n}")
    print(f"RESULT misrouted={len(bad)}")
    tail()

asyncio.run(main())
