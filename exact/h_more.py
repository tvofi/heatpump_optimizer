"""python3 h_more.py <tree>: (1) seed_from_plant's own two-zone sum against HousePlant.of_params; (2) who builds HousePlant
without a pump; (3) _told_path_error's two skip branches; (4) the issued-forecast row codec against plain JSON."""
import sys, types, pathlib, importlib, json, gzip, ast, datetime as dt, inspect, numpy as np
from dataclasses import replace
T = pathlib.Path(sys.argv[1]); R = T / "custom_components/heatpump_optimizer"
pkg = types.ModuleType("h"); pkg.__path__ = [str(R)]; sys.modules["h"] = pkg
S, M, I = (importlib.import_module("h." + n) for n in ("sysid", "thermal_model", "issued_forecasts"))
print("of_params:", inspect.getsource(S.HousePlant.of_params))
for tz in (False, True):
    p = replace(M.ThermalParameters(), two_zone_enabled=tz, house_heat_loss_scale=1.2)
    i = S.SystemIdentification(S.SysIdConfig()); why = i.seed_from_plant(S.KIND_FIT, p); h = S.HousePlant.of_params(p)
    print("two_zone", tz, "refused", why, "slab_prior", i._slab_prior, "HousePlant", h.ua, h.capacity)
for f in sorted((T / "custom_components").rglob("*.py")) + sorted((T / "tests").glob("*.py")) + sorted((T / "tools").rglob("*.py")):
    try: t = ast.parse(f.read_text())
    except Exception: continue
    for n in ast.walk(t):
        if isinstance(n, ast.Call) and getattr(n.func, "attr", getattr(n.func, "id", "")) == "HousePlant":
            print("HousePlant(", f.relative_to(T), n.lineno, "pump" if any(k.arg == "pump" for k in n.keywords) else "NO pump")
x = np.random.default_rng(0).normal(0, 5, 100000); print("skip branches exact:", np.array_equal(x * 1.0, x), np.array_equal(x + 0.0, x))
r = np.random.default_rng(3); n = 192; k = np.repeat
cols = {"prices": k(r.uniform(0, 3, n // 4), 4), "price_known": np.arange(n) < 120, "outdoor_temps": k(r.normal(0, 5, n // 4), 4), "wind_speeds": k(r.uniform(0, 9, n // 4), 4),
        "precipitation": np.zeros(n), "solar_radiation": k(np.clip(r.normal(0, 200, n // 4), 0, None), 4), "humidity": k(r.uniform(40, 99, n // 4), 4), "grid_fee": k([.3, .5], n // 2)}
print(inspect.signature(I.encode_row))
cols = {a: [bool(v) if a == "price_known" else float(v) for v in b] for a, b in cols.items()}
row = I.encode_row(dt.datetime(2026, 1, 5, tzinfo=dt.timezone.utc), 15, "x", cols, price_sources=("x",))
D = {**I._COL_DECIMALS, "price_known": 0}; plain = {a: [round(float(v), D[a]) for v in b] for a, b in cols.items()}
a, b = (json.dumps(v, separators=(",", ":")).encode() for v in (row, {**row, "cols": plain}))
print(f"RESULT codec bytes: rle {len(a)} plain {len(b)}; 48 rows gzip: rle {len(gzip.compress(a * 48))} plain {len(gzip.compress(b * 48))}")
L = (R / "sysid.py").read_text().splitlines(); print("HousePlant without a pump:", *L[2136:2160], sep="\n")
