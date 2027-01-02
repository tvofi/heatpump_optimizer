"""Zone names a person may type: the id each gets, whether its box can be saved, and the name that is published."""
from lib import *
from heatpump_optimizer import services, zone_groups
A = za.ZoneAnswer
sets = {
    "same name twice": ["Bedroom", "Bedroom", "bedroom"],
    "40 characters, twice": ["a" * 40, "a" * 40, "a" * 39 + "b"],
    "no Latin letter": ["日本間", "спальня", "🙂"],
    "signs and digits": ["1", "- -", "Kök & vardagsrum / övre", "zone_x", "Zone 1>2"],
    "like a place": ["upper zone", "House", "buffer_tank", "outdoor"],
    "markup": ["<b>Hall</b>", "Anna's \"room\"", "a&amp;b"],
}


def saves(places):
    try:
        services.SERVICE_SCHEMA_APPLY_TOPOLOGY({"positions": {p: [1, 2] for p in places}})
        return True
    except Exception as err:  # noqa: BLE001
        return f"{type(err).__name__}: {str(err)[:80]}"


for name, labels in sets.items():
    ans = tuple(A(l, (), "slab" if i < 1 else "direct", 20.0) for i, l in enumerate(labels))
    try:
        coord, entry = house(ans, {})
        light(coord)
        at = attrs(coord, entry)
        rows = at.get("zones") or []
        ids = [r["group_id"] for r in rows]
        places = list(at["setup_topology"]["zone_emitters"])
        drawn = [f"zone_{i}" for i in ids]
        print(name, "|", list(zip([r["label"][:24] for r in rows], ids)), "| unique", len(set(ids)) is len(ids), "| longest", max(map(len, ids)), "| places agree", not set(places) ^ set(drawn), "| saves", saves(places))
    except Exception as err:  # noqa: BLE001
        print(name, "RAISES", type(err).__name__, str(err)[:200])
