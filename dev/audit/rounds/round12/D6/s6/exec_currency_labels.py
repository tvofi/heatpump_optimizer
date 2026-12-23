"""Render every options page through the real flow and print the currency its money fields show.

Run from the export root:
  PYTHONPATH=tests/hastub:tests:custom_components python3 dev/audit/rounds/round12/D6/s6/exec_currency_labels.py
Arms: feed EUR with hass SEK (the mismatch); feed SEK with hass SEK (null control); the EUR feed
unavailable when the dialog opens. The notice is the one a real setup plus one cycle raises.
"""
import asyncio, json, re, sys
sys.path.insert(0, __file__.rsplit("/", 1)[0])
sys.dont_write_bytecode = True
import exec_reload_notice as X  # pins the thread variables before numpy; World is the same plant
from heatpump_optimizer import config_flow as CF

DE = json.loads(open("custom_components/heatpump_optimizer/translations/de.json", encoding="utf-8").read())
CODE = re.compile(r"\b(SEK|EUR)\b")


def fields(schema):
    for key, value in getattr(schema, "schema", {}).items():
        if hasattr(value, "schema"):  # a section
            yield from fields(value.schema)
        else:
            yield str(key), value


def unit(selector):
    config = getattr(selector, "config", None)
    return config.get("unit_of_measurement") if isinstance(config, dict) else None


def texts(tree, name):
    if isinstance(tree, dict):
        for k, v in tree.items():
            if k == name and isinstance(v, str):
                yield v
            yield from texts(v, name)


async def arm(label, feed_unit, unavailable=False):
    w = X.World(f"cur_{label}", {"wood_furnace_enabled": True, "hybrid_source_enabled": True})
    w.prices(unit=feed_unit)
    await w.setup()
    await w.cycle()
    notice = w.registry("price_currency")
    if unavailable:
        w.set("sensor.prices", "unavailable")
    flow = CF.HeatPumpOptimizerConfigFlow.async_get_options_flow(w.e)
    flow.hass = w.h
    seen = {}
    pages = sorted({row.step for row in CF._OPTION_FIELDS})
    for page in pages:
        step = getattr(flow, f"async_step_{page}", None)
        if step is None:
            continue
        form = await step(None)
        said = form.get("description_placeholders") or {}
        for key, selector in fields(form.get("data_schema")):
            u = unit(selector)
            if u and CODE.search(u):
                seen[(page, key)] = u
        if "currency" in said:
            seen[(page, "{currency} placeholder")] = said["currency"]
    print(f"RESULT {label}.notice_raised={'yes' if notice else 'no'} state")
    if notice:
        ph = notice[0][2]["translation_placeholders"]
        print(f"RESULT {label}.notice_says_labels_show={ph['configured']} code (feed={ph['feed']})")
    for (page, key), shown in sorted(seen.items()):
        print(f"RESULT {label}.{page}.{key}={shown.replace(' ', '')} unit")
        for text in dict.fromkeys(texts(DE["options"]["step"].get(page, {}), key)):
            if "{currency}" in text:
                print(f"    text: {text.replace('{currency}', shown.split('/')[0])[:110]}")
    if unavailable:  # does the notice still stand once a cycle has seen the feed gone?
        await w.cycle()
        print(f"RESULT {label}.notice_after_next_cycle={'standing' if w.registry('price_currency') else 'cleared'} state")
    codes = sorted({CODE.search(v).group(1) for v in seen.values() if CODE.search(v)})
    print(f"RESULT {label}.currencies_on_money_fields={','.join(codes)} code  fields={len(seen)}")


async def main():
    await arm("feed_eur_hass_sek", "EUR/kWh")
    await arm("feed_sek_hass_sek", "SEK/kWh")
    await arm("feed_eur_then_unavailable", "EUR/kWh", unavailable=True)


if __name__ == "__main__":
    asyncio.run(main())
