"""Leave-one-out for the aggregates. Harness functions are imported and called unchanged on a subset of cells.

Run from the measured tree's root. D8-s2-72 is counted on the tree without `._*` files.
"""
import asyncio, collections, importlib.util, json, os, pathlib, shutil, sys, tempfile

H = os.path.expanduser("~")
ROOT = pathlib.Path.cwd()
sys.path[:0] = [str(ROOT / "tests/hastub"), str(ROOT / "tests"), str(ROOT / "custom_components"), str(ROOT)]


def load(name):
    spec = importlib.util.spec_from_file_location(name, ROOT / "dev/audit/rounds/round13/D8/s2-twin" / (name + ".py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def report(ident, per, total):
    top = max(per, key=per.get)
    print(f"LOO {ident} total={total} per={dict(per)} dropped={top} rest={total - per[top]}")


# from the harness outputs
rows = [l.split() for l in open(f"{H}/work/out-D8-s1-04.txt") if l.startswith("ROW ")]
per = collections.Counter(r[1] for r in rows if r[2] in ("nothing", "never") and r[4] == "True" and r[5] != "None" and r[6] == "None")
report("D8-s1-04", per, sum(per.values()))
per = collections.Counter(l.split()[2] for l in open(f"{H}/work/out-D8-s2-01.txt") if l.startswith("V limit_as_building_part "))
report("D8-s2-01", per, sum(per.values()))

pkg = ROOT / "custom_components/heatpump_optimizer"
tr = {p.stem: json.loads(p.read_text()) for p in sorted((pkg / "translations").glob("[!.]*.json"))}
langs = sorted(tr)
from harness import FakeCoordinator, FakeEntry, FakeHass  # noqa: E402,F401

h = load("h_heat_family_splits")
ents, _ = asyncio.run(h._collect(title=None))
name = h.hpo_entity.device_naming("Basement Pump")["name"]
full = h._measure(ents, name, tr, langs)["total_splits"]
report("D8-s2-71", {l: full - h._measure(ents, name, tr, [x for x in langs if x != l])["total_splits"] for l in langs}, full)

h = load("h_ceiling_probe_terms")
coord = h.HeatPumpOptimizerCoordinator(FakeHass(), FakeEntry(data={}, entry_id="audit_entry"))
ent = h.sensor.ModelStatusSensor(coord, FakeEntry(data={}, entry_id="audit_entry"))
per = {l: h._evaluate(ent, coord, {l: tr[l]}, h._CASES)["total"] for l in langs}
report("D8-s2-73", per, h._evaluate(ent, coord, tr, h._CASES)["total"])

h = load("h_floor_idiom_terms")
entry = FakeEntry(data={}, entry_id="audit_entry")
coord = h.HeatPumpOptimizerCoordinator(FakeHass(), entry)
nar, mold = h.sensor.PlanNarrativeSensor(coord, entry), h.binary_sensor.MoldFloorBreachBinarySensor(coord, entry)
per = {l: h._evaluate(nar, mold, {l: tr[l]})["total"] for l in langs}
report("D8-s2-74", per, h._evaluate(nar, mold, tr)["total"])

h = load("h_family_splits_instrument")


def zebra(keep):
    with tempfile.TemporaryDirectory() as td:
        dst = pathlib.Path(td) / "custom_components/heatpump_optimizer"
        shutil.copytree(pkg, dst, ignore=shutil.ignore_patterns("._*", "__pycache__"))
        for p in (dst / "translations").glob("*.json"):
            if p.stem not in keep:
                p.unlink()
                continue
            data = json.loads(p.read_text())
            data["device"]["heat_pump_optimizer"]["name"] = "Zebra"
            p.write_text(json.dumps(data, ensure_ascii=False))
        return h._actual_shown_splits(pathlib.Path(td))


# the harness needs en.json to name its rows: en is counted alone, each other language as full minus the run without it
full = zebra(langs)
report("D8-s2-72", {l: zebra(["en"]) if l == "en" else full - zebra([x for x in langs if x != l]) for l in langs}, full)
