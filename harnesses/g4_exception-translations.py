#!/usr/bin/env python3
"""g4_exception-translations -- D10 gold rule `exception-translations`, every raise site.

Metric: over every construction site in custom_components/heatpump_optimizer/**
of a Home Assistant exception class (HomeAssistantError, ServiceValidationError,
ConfigEntryNotReady, ConfigEntryAuthFailed, ConfigEntryError, UpdateFailed,
IntegrationError, PlatformNotReady, Unauthorized), expanded into the (key,
placeholder-set) pairs the site can raise, count:
  untranslated_sites   sites lacking translation_domain or translation_key
  missing_key_pairs    (site,key) pairs whose key is absent from strings.json
                       "exceptions" or from any translations/*.json
  placeholder_mismatch (site,key) pairs whose delivered placeholder names differ
                       from the {fields} of the catalogue message
  declared_never_raised strings.json exception keys no site can raise
  unresolved_sites     sites whose key set the harness could not resolve (must be 0)
Count key: the key / placeholder names the production code delivers (dynamic
families resolved from production symbols: sysid.ARM_REFUSAL_KEYS/_ARM_CAUSE_TEXT,
comfort_band.violations/numbers driven at runtime, price_model.PriceFailure
built per construction site, wood_fuel.WOOD_SLOT_ERRORS, ManualPlanError /
DHWWindowError / quiet_windows.Overlap construction sites).
Command: cd <export root> && PYTHONPATH=tests/hastub python3 /tmp/claude-0/out/harnesses/g4_exception-translations.py [--root DIR]
Expected at baseline 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674: untranslated_sites=0,
missing_key_pairs=0, placeholder_mismatch=0, declared_never_raised=0, unresolved_sites=0 (exact).
Machine: shared linux sandbox; counts only, contention-immune.
Perturbation: --perturb drops translation_key from button.py's first raise and renames
one strings.json exception's placeholder in memory -> untranslated_sites +1, placeholder_mismatch +1.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import ast
import glob as _glob
import json
import string
import sys
import time

ROOT = sys.argv[sys.argv.index("--root") + 1] if "--root" in sys.argv else "."
PERTURB = "--perturb" in sys.argv
PKG = os.path.join(ROOT, "custom_components/heatpump_optimizer")
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "tests/hastub"))
_t0, _c0 = time.time(), time.process_time()

EXC = {"HomeAssistantError", "ServiceValidationError", "ConfigEntryNotReady", "ConfigEntryAuthFailed",
       "ConfigEntryError", "UpdateFailed", "IntegrationError", "PlatformNotReady", "Unauthorized"}


def fields(msg):
    return {f.split(".")[0].split("[")[0] for _, f, _, _ in string.Formatter().parse(msg) if f}


def name_of(fn):
    return fn.id if isinstance(fn, ast.Name) else fn.attr if isinstance(fn, ast.Attribute) else None


trees = {}
for f in sorted(_glob.glob(os.path.join(PKG, "**/*.py"), recursive=True)):
    src = open(f).read()
    if PERTURB and f.endswith("button.py"):
        src = src.replace('translation_key="system_identification_disabled",', "", 1)
    trees[os.path.relpath(f, ROOT)] = ast.parse(src)


def calls(name, file_suffix=None):
    for f, t in trees.items():
        if file_suffix and not f.endswith(file_suffix):
            continue
        for n in ast.walk(t):
            if isinstance(n, ast.Call) and name_of(n.func) == name:
                yield f, n


def kwnames(call):
    return {k.arg for k in call.keywords if k.arg}


# ---- dynamic families, resolved from production ----------------------------
from custom_components.heatpump_optimizer import sysid, comfort_band, wood_fuel, price_model  # noqa: E402
from custom_components.heatpump_optimizer import const as C  # noqa: E402


def fam_sysid():
    return [(f"system_identification_not_armed_{k}", {"entry_ids"} | fields(sysid._ARM_CAUSE_TEXT[k]))
            for k in sysid.ARM_REFUSAL_KEYS]


def fam_comfort():
    out = {}
    probes = [
        {C.CONF_MIN_TEMP: 23.0, C.CONF_TARGET_TEMP: 21.0},
        {C.CONF_MAX_TEMP: 19.0, C.CONF_TARGET_TEMP: 21.0},
        {C.CONF_COMFORT_TEMP_NIGHT: 22.0, C.CONF_COMFORT_TEMP_DAY: 20.0},
        {C.CONF_DAY_START_HOUR: 18, C.CONF_DAY_END_HOUR: 6},
        {C.CONF_COMFORT_TEMP_DAY: 30.0},
        {C.CONF_COMFORT_TEMP_NIGHT: 12.0, C.CONF_MIN_TEMP: 18.0},
        {C.CONF_COMFORT_TEMP_NIGHT: 30.0, C.CONF_COMFORT_TEMP_DAY: 30.0},
    ]
    for cand in probes:
        for v in comfort_band.violations(cand, {}):
            out.setdefault(f"comfort_band_{v.variant}", set(comfort_band.numbers([v])))
    # every variant a BandViolation construction can carry must have been reached
    codes = set()
    for _, c in calls("BandViolation", "comfort_band.py"):
        a = c.args[1] if len(c.args) > 1 else None
        if isinstance(a, ast.Constant):
            codes |= {"day_outside_band", "night_outside_band"} if a.value == "comfort_outside_band" else {a.value}
    missing = {f"comfort_band_{c}" for c in codes} - set(out)
    return list(out.items()), missing


def fam_windows():
    reasons = set()
    for _, c in calls("DHWWindowError"):
        for k in c.keywords:
            if k.arg == "reason" and isinstance(k.value, ast.Constant):
                reasons.add(k.value.value)
    return [(f"windows_{r}", {"token"}) for r in sorted(reasons)]


def fam_manual():
    out = []
    for _, c in calls("ManualPlanError"):
        kw = {k.arg: k.value for k in c.keywords if k.arg}
        r = kw.pop("reason", None)
        if isinstance(r, ast.Constant):
            out.append((f"manual_plan_{r.value}", set(kw)))
    return out


def fam_quiet():
    kinds = set()
    t = trees[os.path.relpath(os.path.join(PKG, "quiet_windows.py"), ROOT)]
    for n in ast.walk(t):
        if isinstance(n, ast.For) and isinstance(n.target, ast.Tuple) and n.target.elts and \
                isinstance(n.target.elts[0], ast.Name) and n.target.elts[0].id == "kind":
            for e in n.iter.elts:
                kinds.add(e.elts[0].value)
    return [(f"quiet_windows_overlap_{k}", {"window", "other", "day"}) for k in sorted(kinds)]


def fam_price():
    """Every PriceFailure the production builds, raised the way _raise_price_failed raises it."""
    out = []
    built = []
    for _, c in calls("PriceFailure", "price_model.py"):
        kind = getattr(price_model, c.args[1].id) if len(c.args) > 1 and isinstance(c.args[1], ast.Name) else price_model.RAW
        has_status = len(c.args) > 2
        built.append(price_model.PriceFailure("x", kind, 401 if has_status else None))
    for k in (price_model.NETWORK, price_model.RAW):  # fetch_error
        built.append(price_model.PriceFailure("x", k))
    for pf in built:
        if pf.kind == price_model.AUTH:
            out.append(("tibber_auth_failed", set(pf.price_placeholders())))
        else:
            out.append((f"tibber_fetch_failed{pf.price_suffix}", set(pf.price_placeholders())))
    return out


def fam_callers(func, key_pos):
    """Literal-key call sites of a raise helper whose key arrives as a parameter."""
    out = []
    for _, c in calls(func):
        a = c.args[key_pos] if len(c.args) > key_pos else None
        if isinstance(a, ast.Constant):
            out.append((a.value, kwnames(c)))
    return out


# ---- census ------------------------------------------------------------------
strings = json.load(open(os.path.join(PKG, "strings.json")))["exceptions"]
if PERTURB:
    strings = json.loads(json.dumps(strings))
    strings["away_invalid_return_time"]["message"] = strings["away_invalid_return_time"]["message"].replace("{return_time}", "{when}")
langs = {p: json.load(open(p)).get("exceptions", {}) for p in sorted(_glob.glob(os.path.join(PKG, "translations/*.json")))}

comfort_pairs, comfort_missing = fam_comfort()
sites = []  # (loc, cls, translated, [(key, phset)] or None)
for f, c in [(f, c) for f, t in trees.items() for c in ast.walk(t)
             if isinstance(c, ast.Call) and name_of(c.func) in EXC]:
    kw = {k.arg: k.value for k in c.keywords if k.arg}
    loc = f"{f}:{c.lineno}"
    translated = "translation_domain" in kw and "translation_key" in kw
    tk, tp = kw.get("translation_key"), kw.get("translation_placeholders")
    ph = None
    if isinstance(tp, ast.Dict):
        ph = {k.value for k in tp.keys if isinstance(k, ast.Constant)}
    elif tp is None:
        ph = set()
    pairs = None
    if isinstance(tk, ast.Constant):
        pairs = [(tk.value, ph)]
    elif isinstance(tk, ast.IfExp) and isinstance(tk.orelse, ast.Constant) and "simulate_plan_" in ast.unparse(tk.body):
        pairs = [(f"simulate_plan_{e}", ph) for e in wood_fuel.WOOD_SLOT_ERRORS] + [(tk.orelse.value, ph)]
    elif tk is not None:
        s = ast.unparse(tk)
        if "system_identification_not_armed_" in s:
            pairs = fam_sysid()
        elif "comfort_band_" in s:
            pairs = comfort_pairs
        elif "windows_" in s and "quiet" not in s:
            pairs = fam_windows()
        elif "quiet_windows_overlap_" in s:
            pairs = fam_quiet()
        elif "manual_plan_" in s:
            pairs = fam_manual()
        elif s == "translation_key" and f.endswith("services.py"):
            pairs = [(k, {"entry_ids"} | p) for k, p in fam_callers("_refuse_hot_water_without_tank", 1)]
        elif s == "key" and name_of(c.func) == "UpdateFailed":
            pairs = fam_callers("_raise_update_failed", 0) + [p for p in fam_price() if p[0] != "tibber_auth_failed"]
        elif s == "key" and name_of(c.func) == "ConfigEntryAuthFailed":
            pairs = [p for p in fam_price() if p[0] == "tibber_auth_failed"]
    sites.append((loc, name_of(c.func), translated, pairs, tk is not None))

untranslated = [s[0] for s in sites if not s[2]]
unresolved = [s[0] for s in sites if s[2] and s[3] is None]
missing, mismatch, raised = [], [], set()
for loc, cls, tr, pairs, _ in sites:
    for key, ph in pairs or []:
        raised.add(key)
        absent = [os.path.basename(p) for p, d in [("strings.json", strings)] + list(langs.items()) if key not in d]
        if absent:
            missing.append(f"{loc} {key} absent from {absent}")
            continue
        want = fields(strings[key]["message"])
        if ph is None or ph != want:
            mismatch.append(f"{loc} {key} delivers {sorted(ph) if ph is not None else '?'} message wants {sorted(want)}")
        for lp, ld in langs.items():
            if ph is not None and fields(ld[key]["message"]) != ph:
                mismatch.append(f"{loc} {key} delivers {sorted(ph)} {os.path.basename(lp)} wants {sorted(fields(ld[key]['message']))}")
never = sorted(set(strings) - raised)

print(f"# baseline 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674 root={ROOT} perturb={PERTURB}")
for s in sites:
    print("SITE", s[0], s[1], "translated" if s[2] else "UNTRANSLATED",
          "pairs=%s" % (len(s[3]) if s[3] is not None else "?"))
for m in untranslated:
    print("UNTRANSLATED", m)
for m in unresolved:
    print("UNRESOLVED", m)
for m in missing:
    print("MISSING", m)
for m in mismatch:
    print("MISMATCH", m)
for k in never:
    print("NEVER_RAISED", k)
for k in sorted(comfort_missing):
    print("COMFORT_VARIANT_NOT_DRIVEN", k)
print(f"RESULT sites={len(sites)}")
print(f"RESULT key_pairs={sum(len(s[3] or []) for s in sites)}")
print(f"RESULT untranslated_sites={len(untranslated)}")
print(f"RESULT unresolved_sites={len(unresolved)}")
print(f"RESULT missing_key_pairs={len(missing)}")
print(f"RESULT placeholder_mismatch={len(mismatch)}")
print(f"RESULT declared_never_raised={len(never)}")
print(f"RESULT comfort_variants_not_driven={len(comfort_missing)}")
import threading  # noqa: E402
_tc = time.thread_time() or 1e-9
print(f"RESULT thread_factor={time.process_time() / _tc:.3f}")
print(f"RESULT load1={os.getloadavg()[0]:.2f}")
try:
    print("RESULT swapins=" + next(l.split()[1] for l in open("/proc/vmstat") if l.startswith("pswpin")))
except Exception:
    print("RESULT swapins=na")
