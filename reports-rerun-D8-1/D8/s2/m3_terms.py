"""D8.M3 (round 13, seat D8-s2): how many different words each catalogue uses for one storey.

Metric: distinct translated terms for "lower floor"/"upper floor" over the catalogue leaves whose English text names that storey, and
whether the term of the entity's own name (sensor.lower/upper_floor_temperature, built by sensor.async_setup_entry) is the one the settings use.
Command (export root): PYTHONPATH=tests/hastub:tests:custom_components <venv python> dev/audit/rounds/round13/D8/s2/m3_terms.py [--perturb]
Expected: see REPORT.md, exact. Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894. Machine: linux x86_64, 4 cpu.
--perturb gives the entity a word the settings use least: `entity_term_minority` rises.
"""
import os
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_k, "1")
import collections, json, re, sys, time
sys.path[:0] = ["tests/hastub", "tests", "custom_components"]
T0, P0 = time.thread_time(), time.process_time()
from heatpump_optimizer import sensor  # noqa: E402
KEYS = {"lower": sensor.LowerFloorTempSensor, "upper": sensor.UpperFloorTempSensor}
R = "custom_components/heatpump_optimizer/translations/"
TERMS = {"sv": {"lower": r"nedervåning|bottenvåning|undervåning|källar|(?:nedre|undre|nedersta) våning", "upper": r"övervåning|(?:övre|översta) våning"},
         "nb": {"lower": r"underetasje|første etasje|førsteetasje|kjeller|(?:nedre|nederste) etasje", "upper": r"overetasje|andre etasje|(?:øvre|øverste) etasje"},
         "da": {"lower": r"underetage|stueetage|kælder|(?:nedre|nederste) etage", "upper": r"overetage|førstesal|(?:øvre|øverste) etage"},
         "de": {"lower": r"untergeschoss|erdgeschoss|keller|unter\w* (?:etage|stockwerk|geschoss)", "upper": r"obergeschoss|ober\w* (?:etage|stockwerk|geschoss)"},
         "fi": {"lower": r"alakerra|alakerta|alakert|kellari|alem\w+ kerro", "upper": r"yläkerra|yläkerta|yläkert|ylem\w+ kerro"}}


def leaves(d, p=""):
    for k, v in d.items():
        yield from leaves(v, f"{p}/{k}") if isinstance(v, dict) else [(f"{p}/{k}", v)]


def norm(t):
    t = re.sub(r"\s+", " ", t.lower())
    t = re.sub(r"kerra|kerta|kert", "kerr", t)
    return re.sub(r"^(unter|ober)\w* (etage|stockwerk|geschoss)", r"\1e \2", t)


en = dict(leaves(json.load(open(R + "en.json"))))
minority = many = 0
for l, by in TERMS.items():
    tree = json.load(open(f"{R}{l}.json"))
    for side, rx in by.items():
        key = getattr(KEYS[side], "_attr_translation_key", None) or f"{side}_floor_temperature"
        cnt, n, unnamed = collections.Counter(), 0, []
        t = dict(leaves(tree))
        for p, v in en.items():
            if p == f"/entity/sensor/{key}/name" or not re.search(rf"\b{side} floor", v, re.I):
                continue
            n += 1
            hit = {norm(m) for m in re.findall(rx, t[p], re.I)}
            cnt.update(hit)
            if not hit:
                unnamed.append(p)
        own = norm(re.findall(rx, t[f"/entity/sensor/{key}/name"], re.I)[0])
        top = cnt.most_common(1)[0][0]
        if "--perturb" in sys.argv and len(cnt) > 1:
            own = cnt.most_common()[-1][0]
        minority += own != top; many += len(cnt) > 1
        print(f"{l} {side}: leaves {n}, terms {dict(cnt)}, unnamed {len(unnamed)}; the entity says {own!r}")
        for p in unnamed[:3]:
            print("    unnamed", p, "|", t[p][:140])
print(f"RESULT catalogue_sides=10 count")
print(f"RESULT sides_with_two_or_more_terms={many} count")
print(f"RESULT entity_term_minority={minority} count")
print(f"RESULT thread_factor={(time.process_time() - P0) / max(time.thread_time() - T0, 1e-9):.3f}")
print(f"RESULT load1={os.getloadavg()[0]}")
print(f"RESULT swapins={[int(x.split()[1]) for x in open('/proc/vmstat') if x.startswith('pswpin')][0]}")
