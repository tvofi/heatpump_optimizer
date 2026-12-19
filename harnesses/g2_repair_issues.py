#!/usr/bin/env python3
"""g2_repair_issues -- D10 gold rule `repair-issues`, Q2 at every site.

Metrics (one line each):
  sites                 = every call in the integration that raises a repair issue
                          (ir.async_create_issue / issues.create_issue / coordinator._create_issue /
                          issues.set_issue / issues.note_price_outage), enumerated by AST.
  sites_no_translation  = create sites whose resolved translation key(s) (default: issue id for
                          set_issue) have no `issues.<key>` entry in strings.json AND in every
                          translations/*.json, or whose entry lacks title + description/fix_flow.
                          Variant families are expanded from production symbols
                          (pump_mode.MODES/FULL_CAPABILITY text_key, price_model failure kinds,
                          comfort_band.BandViolation variants are matched by prefix).
  sites_no_delete       = PERSISTENT create sites whose issue id (or id pattern) has no deletion path anywhere
                          in the integration (ir.async_delete_issue / issues.clear_issue /
                          set_issue with a non-constant raise flag / ConfigNotices.report).
  fixable_without_fix_flow = sites with is_fixable/fixable True whose strings entry has no fix_flow.
  switch_lost_standing  = RUNTIME, key = issues standing in the hass issue registry stub whose
                          translation_key is dhw_disinfection_switch_lost, after
                          legionella:LegionellaGuard._drive_switch has dropped an owned switch into
                          `lost` and the switch has then come back reading OFF for 8 cycles.
                          Count keyed on what the production seam leaves in the registry.
  switch_lost_persistent = 1 when that standing issue is is_persistent (survives a restart).
  write_failed_standing = NULL CONTROL: the sibling dhw_disinfection_write_failed issue under the
                          same recovery (expected 0 -- it is cleared when the next write lands).
  no_action_keys_raised = RUNTIME, key = translation_key delivered to ir.async_create_issue by
                          coordinator:HeatPumpOptimizerCoordinator._async_watch_learning_drift on a
                          five-day drift with rollback, whose English text declares that nothing is
                          required from the user ("Nothing is required", "Nothing needs to be done").

Command:  cd <repo root> && PYTHONPATH=tests/hastub python3 /tmp/claude-0/out/harnesses/g2_repair_issues.py
          add --perturb to run the in-memory perturbations (prints the *_perturbed RESULTs).
Expected at baseline 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674:
  sites=34 sites_unresolved=0 sites_no_translation=0 fixable_without_fix_flow=0 sites_no_delete_any=2
  (dhw_disinfection_switch_lost_* persistent, store_version_* non-persistent) sites_no_delete=1 switch_lost_standing=1 switch_lost_persistent=1
  write_failed_standing=0 no_action_keys_raised=1 (accuracy_drift_rolled_back); tolerance 0.
Perturbations (--perturb):
  P1 _drive_switch wrapped by a clear of every switch_lost issue whose switch reads a state again
     (the one-line fix shape)                  -> switch_lost_standing_perturbed=0
  P2 coordinator._create_issue wrapped to deliver translation_key "accuracy_drift" in place of
     "accuracy_drift_rolled_back"             -> no_action_keys_raised_perturbed=0
Machine: shared audit box (counts only; contention-immune).
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")

import ast
import asyncio
import fnmatch
import json
import re
import sys
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

ROOT = Path.cwd()
sys.path.insert(0, str(ROOT / "custom_components"))
sys.path.insert(0, str(ROOT / "tests"))
PKG = ROOT / "custom_components" / "heatpump_optimizer"
PERTURB = "--perturb" in sys.argv
t_cpu0 = time.process_time(); t_thr0 = time.thread_time()

STRINGS = json.loads((PKG / "strings.json").read_text())["issues"]
TRANSL = {p.name: json.loads(p.read_text()).get("issues", {}) for p in sorted((PKG / "translations").glob("*.json"))}

# ---------------------------------------------------------------- static enumeration
MODS = {p.stem: (p.read_text(), ast.parse(p.read_text())) for p in sorted(PKG.glob("*.py"))}


def module_consts(mod):
    src, tree = MODS[mod]
    out, imports = {}, {}
    for n in tree.body:
        if isinstance(n, (ast.Assign, ast.AnnAssign)):
            targets = n.targets if isinstance(n, ast.Assign) else [n.target]
            if isinstance(n.value, ast.Constant) and isinstance(n.value.value, str):
                for t in targets:
                    if isinstance(t, ast.Name):
                        out[t.id] = n.value.value
        elif isinstance(n, ast.ImportFrom) and n.level == 1:
            for a in n.names:
                if n.module:
                    imports[a.asname or a.name] = (n.module, a.name)
                else:
                    imports[a.asname or a.name] = (a.name, None)  # module import
    return out, imports


CONSTS = {m: module_consts(m) for m in MODS}


def resolve(mod, node):
    """A string, a fnmatch pattern ('*' for formatted parts), or None when dynamic."""
    consts, imports = CONSTS[mod]
    if isinstance(node, ast.Constant) and isinstance(node.value, str):
        return node.value
    if isinstance(node, ast.Name):
        if node.id in consts:
            return consts[node.id]
        if node.id in imports and imports[node.id][1] and imports[node.id][0] in CONSTS:
            m2, n2 = imports[node.id]
            return CONSTS[m2][0].get(n2)
        return None
    if isinstance(node, ast.Attribute) and isinstance(node.value, ast.Name):
        tgt = imports.get(node.value.id)
        m2 = tgt[0] if tgt and tgt[1] is None else ("const" if node.value.id == "c" else None)
        if m2 in CONSTS:
            return CONSTS[m2][0].get(node.attr)
        return None
    if isinstance(node, ast.JoinedStr):
        parts = []
        for v in node.values:
            if isinstance(v, ast.Constant):
                parts.append(v.value)
            else:
                inner = resolve(mod, v.value) if isinstance(v, ast.FormattedValue) else None
                parts.append(inner if inner and "*" not in inner else "*")
        return "".join(parts)
    if isinstance(node, ast.IfExp):
        a, b = resolve(mod, node.body), resolve(mod, node.orelse)
        return [a, b] if a and b else None
    return None


def call_name(fn):
    return fn.attr if isinstance(fn, ast.Attribute) else getattr(fn, "id", None)


def kw(call, name):
    for k in call.keywords:
        if k.arg == name:
            return k.value
    return None


creates, deletes = [], []
for mod, (src, tree) in MODS.items():
    for n in ast.walk(tree):
        if not isinstance(n, ast.Call):
            continue
        name = call_name(n.func)
        loc = f"{mod}.py:{n.lineno}"
        if name in ("create_issue", "_create_issue", "async_create_issue") and len(n.args) >= 3:
            if mod == "issues":
                continue  # the writer itself; its callers are the sites
            iid = resolve(mod, n.args[2])
            tk = kw(n, "translation_key")
            tks = resolve(mod, tk) if tk is not None else iid
            fix = kw(n, "is_fixable")
            creates.append(dict(loc=loc, id=iid, tk=tks, fixable=isinstance(fix, ast.Constant) and fix.value is True,
                                persistent=isinstance(kw(n, "is_persistent"), ast.Constant)))
        elif name == "set_issue" and len(n.args) >= 3 and mod != "issues":
            iid = resolve(mod, n.args[1])
            flag = n.args[2]
            constant_true = isinstance(flag, ast.Constant) and flag.value is True
            if isinstance(flag, ast.Constant) and flag.value is False:
                deletes.append(iid); continue  # a clear, not a create
            tk = kw(n, "translation_key")
            tks = resolve(mod, tk) if tk is not None else iid
            if tk is not None and isinstance(tk, ast.BoolOp):
                tks = None
            fix = kw(n, "fixable")
            if mod == "setpoint_check" and iid is None:
                tks = "?report"  # ConfigNotices.report: id and key are the callers'
            creates.append(dict(loc=loc, id=iid if iid else "?" , tk=tks, fixable=isinstance(fix, ast.Constant) and fix.value is True,
                                persistent=kw(n, "persistent") is not None))
            if not constant_true and iid:
                deletes.append(iid)
        elif name == "note_price_outage":
            creates.append(dict(loc=loc, id="price_feed_stale", tk="price_feed_stale*", fixable=False, persistent=False))
        elif name in ("async_delete_issue",) and len(n.args) >= 3:
            r = resolve(mod, n.args[2])
            if r:
                deletes.append(r)
        elif name == "clear_issue" and len(n.args) >= 2 and mod != "issues":
            r = resolve(mod, n.args[1])
            if r:
                deletes.append(r)
        elif name == "report" and len(n.args) >= 2:
            r = resolve(mod, n.args[1])
            if r:
                deletes.append(r)  # ConfigNotices.report clears on None, unconditionally
                # and it is also a create site with key = id or the variant named
                tkn = n.args[4] if len(n.args) >= 5 else None
                creates.append(dict(loc=loc, id=r, tk=(r + "*") if tkn is not None else r, fixable=False, persistent=True,
                                    via_report=True))

# drop the generic ConfigNotices.report writer row (its callers are enumerated above)
creates = [c for c in creates if c["tk"] != "?report"]

# runtime expansion of variant families from production symbols
from heatpump_optimizer import pump_mode, price_model  # noqa: E402
MODE_KEYS = sorted({m.text_key for m in pump_mode.MODES.values()} | {pump_mode.FULL_CAPABILITY.text_key})
COOL_KEYS = sorted({m.text_key for m in pump_mode.MODES.values() if m.cooling})
KINDS = [price_model.PriceFailure("x", k).price_suffix for k in (
    price_model.NO_TOKEN, price_model.HTTP_STATUS, price_model.NO_PRICES, price_model.NO_HOMES,
    price_model.NETWORK, price_model.ENTITY_EMPTY, price_model.ENTITY_NO_SERIES, price_model.RAW)]


def expand(c):
    tk = c["tk"]
    if tk is None:
        return None
    if isinstance(tk, list):
        return tk
    if tk == "pump_mode_unreadable_*":
        return [f"pump_mode_unreadable_{k}" for k in MODE_KEYS]
    if tk == "pump_mode_cooling_*":
        return [f"pump_mode_cooling_{k}" for k in COOL_KEYS]
    if tk == "pump_mode_cooling_kept_*":
        return [f"pump_mode_cooling_kept_{k}" for k in COOL_KEYS]
    if tk == "price_feed_stale*":
        return [f"price_feed_stale{s}" for s in KINDS]
    if "*" in tk:
        hits = [k for k in STRINGS if fnmatch.fnmatch(k, tk)]
        return hits or [tk]
    return [tk]


def entry_ok(table, key, fixable):
    e = table.get(key)
    if not isinstance(e, dict) or not e.get("title"):
        return False
    return bool(e.get("fix_flow")) if fixable else bool(e.get("description") or e.get("fix_flow"))


no_tr, no_fix, unresolved = [], [], []
# legionella.py:773 passes `key`: its two callers name "dhw_legionella_overdue" / "dhw_legionella_mode_blocked"
LEG_KEYS = re.findall(r'_interval_notice\("([a-z_]+)"', MODS["legionella"][0])
# store.py: `key` is _surface_version's argument
STORE_KEYS = re.findall(r'_surface_version\(\s*"([a-z_]+)"', MODS["store"][0])
for c in creates:
    keys = expand(c)
    if keys is None:
        if c["loc"].startswith("legionella.py"):
            keys = LEG_KEYS
            c["id"] = LEG_KEYS
            deletes.extend(LEG_KEYS)  # the same call clears while days is None
        elif c["loc"].startswith("store.py"):
            keys = STORE_KEYS
        else:
            unresolved.append(c["loc"]); continue
    c["keys"] = keys
    bad = [k for k in keys if not entry_ok(STRINGS, k, c["fixable"]) or any(not entry_ok(t, k, c["fixable"]) for t in TRANSL.values())]
    if bad:
        no_tr.append((c["loc"], bad))
    if c["fixable"] and any(not (STRINGS.get(k) or {}).get("fix_flow") for k in keys):
        no_fix.append(c["loc"])


def deleted(iid):
    ids = iid if isinstance(iid, list) else [iid]
    return all(any(d == i or fnmatch.fnmatch(i, d) or fnmatch.fnmatch(d, i) and d.split("*")[0] == i.split("*")[0]
                   for d in deletes) for i in ids)


no_del_all = [c for c in creates if c["id"] not in ("?",) and not deleted(c["id"])]
# a non-persistent issue is dropped by Home Assistant at restart; one raised at load for a
# condition that lasts the process is resolved by that restart. A persistent one is not.
no_del = [c for c in no_del_all if c["persistent"]]

print("# sites:")
for c in creates:
    print(f"#  {c['loc']:28s} id={c['id']!s:45s} keys={c.get('keys')} fixable={c['fixable']} persistent={c['persistent']}")
print("# unresolved:", unresolved)
print("# no translation:", no_tr)
print("# no delete path:", [(c["loc"], c["id"], "persistent" if c["persistent"] else "non-persistent") for c in no_del_all])
print(f"RESULT sites={len(creates)}")
print(f"RESULT sites_unresolved={len(unresolved)}")
print(f"RESULT sites_no_translation={len(no_tr)}")
print(f"RESULT fixable_without_fix_flow={len(no_fix)}")
print(f"RESULT sites_no_delete_any={len(no_del_all)}")
print(f"RESULT sites_no_delete={len(no_del)}")

# ---------------------------------------------------------------- runtime 1: switch_lost
from heatpump_optimizer import legionella, disinfection, const  # noqa: E402
from heatpump_optimizer.legionella import LegionellaGuard  # noqa: E402


def run_switch_lost(perturb=False):
    states = {"switch.old_disinfect": None, "switch.new_disinfect": "off"}
    cfg = {const.CONF_DHW_DISINFECTION_SWITCH_ENTITY: "switch.new_disinfect",
           const.CONF_DHW_DISINFECTION_MODE: "control"}
    calls = {"fail": False}

    async def service(domain, svc, data, blocking=True):
        if calls["fail"]:
            raise RuntimeError("device offline")
        states[data["entity_id"]] = "on" if svc == "turn_on" else "off"

    sw = disinfection.DisinfectionSwitch(cfg, service, lambda e: states.get(e))
    sw.owned = ["switch.old_disinfect"]
    hass = SimpleNamespace()

    async def _save():
        return None

    guard = SimpleNamespace(hass=hass, disinfect=sw, switch_latched=False, _switch_saved=(("switch.old_disinfect",), False),
                            async_save=_save, _dhw_blocked=lambda: False, reverted_notice=False, write_failed_notice=False)

    class Reader:
        def read_bool(self, key, max_age_minutes=None, entity_id=None):
            s = states.get(entity_id)
            if s is None:
                return SimpleNamespace(ok=False, flag=None, problem="missing_entity")
            return SimpleNamespace(ok=True, flag=(s == "on"), problem=None)

    drive = LegionellaGuard._drive_switch
    if perturb:
        orig = drive

        async def drive(self, on):  # P1: clear a lost switch's notice once it reads a state again
            await orig(self, on)
            for i in list(getattr(self.hass, "issues", [])):
                if i[2].get("translation_key") == "dhw_disinfection_switch_lost":
                    eid = i[2]["translation_placeholders"]["entity_id"]
                    if states.get(eid) is not None:
                        legionella.ir.async_delete_issue(self.hass, i[0], i[1])

    t0 = datetime(2026, 12, 1, 3, 0, tzinfo=timezone.utc)
    clock = {"now": t0}
    with mock.patch.object(legionella.dt_util, "now", lambda: clock["now"]):
        def cycle(on, minutes):
            clock["now"] = t0 + timedelta(minutes=minutes)
            sw.observe(Reader())
            asyncio.run(drive(guard, on))
        cycle(False, 0)                                  # renamed switch: grace starts
        cycle(False, const.DHW_DISINFECTION_LOST_MINUTES + 1)  # past grace: dropped into lost
        raised = [i for i in hass.issues if i[2].get("translation_key") == "dhw_disinfection_switch_lost"]
        # null control: a write failure on the configured switch, raised then landed
        calls["fail"] = True
        cycle(True, 40)
        wf_raised = sum(1 for i in hass.issues if i[1] == "dhw_disinfection_write_failed")
        calls["fail"] = False
        # recovery: the old switch exists again and reads OFF (the user turned it off / undid the rename)
        states["switch.old_disinfect"] = "off"
        for k in range(8):
            cycle(True if k == 0 else False, 45 + 5 * k)
    standing = [i for i in hass.issues if i[2].get("translation_key") == "dhw_disinfection_switch_lost"]
    wf = [i for i in hass.issues if i[1] == "dhw_disinfection_write_failed"]
    return len(raised), len(standing), int(bool(standing and standing[0][2].get("is_persistent"))), wf_raised, len(wf)


r_raised, r_stand, r_pers, wf_raised, wf_stand = run_switch_lost()
print(f"RESULT switch_lost_raised={r_raised}")
print(f"RESULT switch_lost_standing={r_stand}")
print(f"RESULT switch_lost_persistent={r_pers}")
print(f"RESULT write_failed_raised={wf_raised}")
print(f"RESULT write_failed_standing={wf_stand}")
if PERTURB:
    print(f"RESULT switch_lost_standing_perturbed={run_switch_lost(True)[1]}")

# ---------------------------------------------------------------- runtime 2: non-actionable notice
from harness import FakeHass, FakeEntry  # noqa: E402
from heatpump_optimizer import coordinator as coord_mod  # noqa: E402
import homeassistant.util.dt as _dt_mod  # noqa: E402

NO_ACTION = re.compile(r"Nothing (?:is required|needs to be done)", re.I)


def run_drift(perturb=False):
    from heatpump_optimizer.const import (CONF_INDOOR_TEMP_ENTITY, CONF_OUTDOOR_TEMP_ENTITY,
                                                             CONF_TIBBER_TOKEN)
    delivered = []
    real_create = coord_mod._create_issue

    def spy(hass, domain, issue_id, **kw):
        if perturb and kw.get("translation_key") == "accuracy_drift_rolled_back":
            kw["translation_key"] = "accuracy_drift"
        delivered.append(kw.get("translation_key"))
        return real_create(hass, domain, issue_id, **kw)

    cfg = {CONF_TIBBER_TOKEN: "x", CONF_INDOOR_TEMP_ENTITY: "sensor.indoor", CONF_OUTDOOR_TEMP_ENTITY: "sensor.outdoor"}
    from harness import FakeState
    c = coord_mod.HeatPumpOptimizerCoordinator(FakeHass({"sensor.indoor": FakeState("21"), "sensor.outdoor": FakeState("0")}),
                                               FakeEntry(data=cfg))
    c._snapshots_loaded = True
    c._apply_house_heat_loss_scale(1.0)
    c._accuracy.temperature_bias = lambda: 0.05
    base = datetime(2026, 3, 1, 3, 0, tzinfo=timezone.utc)
    real_now = _dt_mod.now
    with mock.patch.object(coord_mod, "_create_issue", spy):
        try:
            _dt_mod.now = lambda: base
            asyncio.run(c._async_watch_learning_drift())
            c._apply_house_heat_loss_scale(1.4)
            c._accuracy.temperature_bias = lambda: 0.9
            for d in range(1, 6):
                _dt_mod.now = lambda d=d: base + timedelta(days=d)
                asyncio.run(c._async_watch_learning_drift())
        finally:
            _dt_mod.now = real_now
    keys = sorted({k for k in delivered if k})
    hit = [k for k in keys if NO_ACTION.search((STRINGS.get(k) or {}).get("description", ""))]
    return keys, hit


try:
    keys, hit = run_drift()
    print("# drift run delivered translation keys:", keys, "no-action:", hit)
    print(f"RESULT no_action_keys_raised={len(hit)}")
    if PERTURB:
        print(f"RESULT no_action_keys_raised_perturbed={len(run_drift(True)[1])}")
except Exception as err:  # report, do not hide
    import traceback; traceback.print_exc()
    print(f"RESULT no_action_keys_raised=ERROR:{err!r}")

# static companion: every issue text reachable from a create site that declares no action
reach = sorted({k for c in creates for k in (c.get("keys") or []) if NO_ACTION.search((STRINGS.get(k) or {}).get("description", ""))})
print("# reachable keys whose text declares no action needed:", reach)
print(f"RESULT reachable_no_action_keys={len(reach)}")

pc, tc = time.process_time() - t_cpu0, time.thread_time() - t_thr0
print(f"RESULT thread_factor={pc / tc if tc else 1.0:.3f}")
print(f"RESULT load1={os.getloadavg()[0]:.2f}")
try:
    sw = [l for l in open('/proc/vmstat') if l.startswith('pswpin')][0].split()[1]
except Exception:
    sw = "na"
print(f"RESULT swapins={sw}")
