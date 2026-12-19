"""Every UI name the descriptions in this chunk cite must exist as a label/menu/title/entity name in en.json,
and the da.json name at the same key must appear in the da text citing it. Prints per name: en key(s), da name."""
import json, sys
P = "custom_components/heatpump_optimizer/translations/"
en = json.load(open(P + "en.json")); da = json.load(open(P + "da.json"))
def walk(x, p=()):
    if isinstance(x, dict):
        for k, v in x.items(): yield from walk(v, p + (k,))
    elif isinstance(x, str): yield p, x
def get(d, p):
    for k in p:
        if not isinstance(d, dict) or k not in d: return None
        d = d[k]
    return d
CITED = sys.argv[1:] or ["Ease heating while a window is open", "Fault hold", "Fault text", "Download diagnostics", "Pump duty control",
    "Optimizer active", "Follow the planned power", "Detect a wood furnace or other heat source", "Allow a one-off measurement experiment",
    "Slab floor thermal mass", "Two-zone model", "Heat pump telemetry", "Hot water", "Thermal model (expert)", "Wood Cheaper Than Heat Pump",
    "Compressor Starts", "Room Temperature Spread", "Mold Floor Breach", "Pre-fill from a heat pump device", "Hot water tank and inlet",
    "Cold water inlet temperature", "Hot water temperature you need", "Quick setup", "Solar irradiance source", "Heat pump heat energy meter",
    "Economy", "No mixing valve", "Set by hand", "Read from a sensor", "Commanded by the optimizer", "Indoor temperature", "Flow temperature",
    "Return temperature", "Internal coil", "Custom", "Automatic", "On/off", "Modulating", "Weather entity", "Open-Meteo", "covers hot water",
    "Find a setting", "Packed", "Loose", "Mixed", "Observe", "Control", "Off", "Offset", "Persistent", "Auto", "Heating + DHW", "Cooling + DHW", "Cooling", "Heating", "Boost"]
idx = {}
for p, v in walk(en):
    if p[0] in ("entity", "config", "options", "selector") and (len(p) < 2 or p[-2] in ("data", "menu_options", "options") or p[-1] in ("title", "name")):
        idx.setdefault(v.strip(), []).append(p)
for c in CITED:
    ps = idx.get(c, [])
    dn = sorted({get(da, p) for p in ps} - {None})
    print(f"{c!r}: en keys={len(ps)} e.g. {'/'.join(ps[0]) if ps else '-'} | da={dn[:3]}")
