"""D6-s9 harness, second part: stated facts of da.json, the heat-curve dwell and docs/index.html, driven against production.
Metric (one line): probes whose production result contradicts the sentence, per group (one probe = one fact, run on a state the sentence covers).
Command (from the export root): PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s9/probes2.py [--perturb]
--perturb gives each probe, in memory, the production behaviour its sentence states: every count must fall to 0.
Expected at baseline: da=4 curve=1 index=2 (exact); with --perturb all 0.
Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894; machine: box B12 (linux container).
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import ast, asyncio, contextlib, html, json, logging, math, pathlib, re, resource, sys, time, traceback
from datetime import datetime, timedelta, timezone
from html.parser import HTMLParser
from pathlib import Path
from types import SimpleNamespace as NS
from unittest import mock
sys.path.insert(0, os.getcwd())
sys.path.insert(1, os.path.join(os.getcwd(), "tests"))
from harness import FakeEntry, FakeHass, FakeState
from custom_components.heatpump_optimizer import (assistant_flow, config_flow, coordinator, entry_config, heat_curve, ledger,
    off_restore, pump_arbiter, room_source, services, settings_index)
logging.disable(logging.CRITICAL)
P = "--perturb" in sys.argv
NOW = datetime(2026, 7, 15, 12, tzinfo=timezone.utc)
DA = json.loads(Path("custom_components/heatpump_optimizer/translations/da.json").read_text())
PROBES = []
def probe(group, symbol, *units):
    return lambda fn: PROBES.append((group, symbol, units, fn)) or fn
def sub(obj, name, new):
    """The perturbation: ``name`` replaced for this probe under --perturb only."""
    return mock.patch.object(obj, name, new) if P else contextlib.nullcontext()

@probe("da", "coordinator:_async_rewrite_entry", "60b899acbe", "72d199ed9a")
def refusal_is_of_removal():
    calls = []
    async def unload(e): calls.append("unload"); return False
    async def remove(e): calls.append("remove"); return False
    coord = NS(entry=NS(entry_id="e"), hass=NS(config_entries=NS(async_unload=unload, async_remove=remove)))
    async def documents(): raise AssertionError("reached past the refusal")
    async def refused_by_remove(c, d, s):
        await c.hass.config_entries.async_remove(c.entry.entry_id)
        return False
    with sub(coordinator, "_async_rewrite_entry", refused_by_remove):
        done = asyncio.run(coordinator._async_rewrite_entry(coord, documents, None))
    return done is False and "unload" in calls and "remove" not in calls

def _house(entity, reading, **cfg):
    hass = FakeHass({entity: FakeState(str(reading), unit="°C", attributes={"step": 1, "min": 10, "max": 60})})
    return hass, FakeEntry(data=cfg, entry_id=f"s9_{entity}"), entry_config.EntryConfig.from_mapping(cfg)

def _written(hass, entity):
    return [d["value"] for _dom, _svc, d in hass.services.calls if d.get("entity_id") == entity]

@probe("da", "off_restore:async_rebaseline", "111ed0c713")
def off_writes_the_first_reading():
    entity = "number.flow"
    hass, entry, config = _house(entity, 30.0, space_setpoint_entity=entity)
    key = pump_arbiter.CONSUMER
    async def kept(*a, **k): return False
    async def go():
        assert await off_restore.async_arm(hass, entry, config, key)
        assert (await off_restore.async_armed_entry(hass, entry, key))["value"] == 30.0
        hass.states.set(entity, FakeState("35", unit="°C", attributes={"step": 1, "min": 10, "max": 60}))  # the hand edit
        with sub(off_restore, "async_rebaseline", kept):
            await off_restore.async_rebaseline(hass, entry, key, entity, 35.0)  # pump_arbiter._adopt's call
        await off_restore.async_restore(hass, entry, config, "mode_off")
    asyncio.run(go())
    sent = _written(hass, entity)
    assert len(sent) == 1, sent
    return sent[0] != 30.0

@probe("da", "room_source:_integrate_flag_stored", "fb9af3671a")
def all_fired_energy_becomes_heat():
    spec = room_source.RoomSpec(slot="a", kind="masonry", stored=True, zone="single", surface_entity=None, power_entity=None,
                                flag_entity="binary_sensor.fire", surface_coeff=0.08, firing_kwh=10.0, burn_hours=2.0,
                                decay_hours=4.0, factor=1.0, rated_kw=0.0)
    orig = room_source._integrate_flag_stored
    def three_quarters(*a):
        stored, delivered, release = orig(*a)
        return stored, 0.75 * delivered, release
    stored = total = 0.0
    with sub(room_source, "_integrate_flag_stored", three_quarters):
        for i in range(400):  # 200 h in 0.5 h steps: 2 h of burn, then 49 time constants of tail
            at = NOW + timedelta(hours=0.5 * i)
            stored, delivered, _ = room_source._integrate_flag_stored(spec, stored, NOW, at, at + timedelta(hours=0.5), 0.5)
            total += delivered
    return abs(total + stored - 10.0) <= 0.1

@probe("da", "services:handle_suggest_settings", "375e16c471.1")
def sends_the_field_text():
    text = DA["services"]["suggest_settings"]["fields"]["ai_task_entity"]["description"]
    hass = FakeHass({"ai_task.a": FakeState("unknown", attributes={"supported_features": 1})})
    entry, sent = FakeEntry(entry_id="s9_ai"), []
    async def generate(call):
        sent.append(call.data["instructions"])
        return {"data": {}}
    hass.services.async_register("ai_task", "generate_data", generate)
    orig = assistant_flow.async_answer_from_ai_task
    async def shown(h, entity, _instructions, keys): return await orig(h, entity, text, keys)
    failure = None
    # _entry_brief, build_entry_brief and async_answer_from_ai_task are real; only entry resolution and translations are faked.
    with mock.patch.object(services, "_assistant_target_entry", lambda *a: entry), \
            mock.patch.object(settings_index, "load_translations", mock.AsyncMock(return_value={})), \
            sub(assistant_flow, "async_answer_from_ai_task", shown):
        try:
            asyncio.run(services.handle_suggest_settings(hass, NS(data={"ai_task_entity": "ai_task.a"})))
        except Exception as err:  # the fake reply may be refused after the send
            failure = err
    if len(sent) != 1:
        raise RuntimeError(f"nothing reached ai_task: {failure!r}")
    return text not in sent[0]

@probe("curve", "off_restore:async_restore", "ac95fe41b9")
def restore_write_ignores_the_dwell():
    entity, key = "number.curve", heat_curve.CONSUMER
    hass, entry, config = _house(entity, 30.0, heat_curve_displace_entity=entity, heat_curve_target_kind="persistent")
    later = NOW + timedelta(minutes=1)
    orig = off_restore._restore_key
    async def dwelling(h, e, c, held, k, reason, let_go=None):
        if k == key and heat_curve._age_s(held.consumers[k], later) < 60.0 * c.heat_curve_persistent_min_dwell_minutes:
            return False
        return await orig(h, e, c, held, k, reason, let_go)
    async def go():
        assert config.heat_curve_persistent_min_dwell_minutes == 60.0
        assert await off_restore.async_arm(hass, entry, config, key)
        state = await off_restore.async_consumer_state(hass, entry, key)
        state["entity_id"] = entity
        heat_curve._record_write(state, 31.0, NOW, 30.0)  # the plan's write, just now
        hass.states.set(entity, FakeState("31", unit="°C", attributes={"step": 1, "min": 10, "max": 60}))
        with mock.patch.object(heat_curve.dt_util, "utcnow", lambda: later):
            plan = await heat_curve._write_persistent_target(hass, entry, config, state, 31.0, 32.0, "ours")
            held = plan is False and not _written(hass, entity)
            age = heat_curve._age_s(state, later)
            with sub(off_restore, "_restore_key", dwelling):
                await off_restore.async_restore(hass, entry, config, "mode_off")
        return held, age
    held, age = asyncio.run(go())
    assert held, "a plan write was not held by the dwell"
    return bool(_written(hass, entity)) and age < 3600.0

def _site_checker():
    """tests/doc_claims.py's site check, its own AST nodes compiled as they are (the module runs checks on import)."""
    path = Path("tests/doc_claims.py").resolve()
    def wanted(n):
        names = [t.id for t in getattr(n, "targets", []) if isinstance(t, ast.Name)] or [getattr(n, "name", "")]
        return any(x == "ROOT" or x.lower().startswith(("_site", "site_")) and x != "SITE_PKG" for x in names)
    body = [n for n in ast.parse(path.read_text()).body if isinstance(n, (ast.Assign, ast.FunctionDef, ast.ClassDef)) and wanted(n)]
    # Stop before the build/network constants that follow the check functions.
    end = next(n.end_lineno for n in body if getattr(n, "name", "") == "site_findings")
    ns = {"re": re, "os": os, "html": html, "pathlib": pathlib, "HTMLParser": HTMLParser, "__file__": str(path), "__name__": "s9_site"}
    exec(compile(ast.Module(body=[n for n in body if n.end_lineno <= end], type_ignores=[]), str(path), "exec"), ns)
    return ns

@probe("index", "tests/doc_claims.py:site_findings", "f324b2e0e0")
def false_page_copy_is_not_refused():
    ns = _site_checker()
    page = Path("docs/index.html").read_text()
    false = "The optimizer never reads a price."
    changed, n = re.subn(r"(<p class=\"fine\" data-copy>)An illustrative day[^<]*(</p>)", rf"\g<1>{false}\g<2>", page)
    assert n == 1
    orig = ns["site_findings"]
    def demanding(src, *a, **k):
        errs, st = orig(src, *a, **k)
        p = ns["_SitePage"]()
        p.feed(src)
        docs = " ".join(ns["_site_reader"](f.read_text()) for f in [ns["ROOT"] / "README.md", *(ns["ROOT"] / "docs").glob("*.md")])
        errs += [("claim", f"data-copy not in the docs: {d!r}") for d, owner, inert in p.texts
                 if not inert and owner is not None and "data-copy" in owner["a"] and ns["_site_norm"](d) not in docs]
        return errs, st
    check = NS(site_findings=orig)
    with sub(check, "site_findings", demanding):
        before, after = check.site_findings(page)[0], check.site_findings(changed)[0]
    return not [e for e in after if e not in before]

@probe("index", "ledger:MonthlyLedger.observe_spot_and_settle_savings", "0e3cd01030")
def savings_follow_the_published_price():
    forecast = 0.5  # the plan's forecast for the step; production's snapshot has no key for it, so only the perturbation reads it
    orig = ledger.MonthlyLedger.observe_spot_and_settle_savings
    def at_forecast(self, when, spot, pending, kwh, dt):
        p = pending["forecast_price"]
        return orig(self, when, p, {**pending, "paid_pieces": ((dt, p, None),)}, kwh, dt)
    def saving(published):
        # Unpublished when the plan was made (spot None), published by the time the interval settles.
        pending = {"when": NOW, "price_steps": [(NOW, None, 0.0, None, None)], "forecast_price": forecast, "baseline_kw": 2.0}
        reads = ledger.PriceReads(lambda starts: [published] * len(starts), lambda a, b: 0.0, lambda spot, at: None)
        (part,) = ledger.interval_parts(pending, 1.0, reads)
        book = ledger.MonthlyLedger()
        priced = {**pending, "spot_price": part.spot, "paid_pieces": part.priced()}
        assert book.observe_spot_and_settle_savings(part.when, part.spot, priced, 1.0, part.hours)
        lines = book.months[ledger.month_key(NOW)]["lines"]
        return lines["savings_baseline"]["sek"] - lines["savings_actual"]["sek"]
    with sub(ledger.MonthlyLedger, "observe_spot_and_settle_savings", at_forecast):
        low, high = saving(1.0), saving(3.0)
    return abs(high - low) > 1e-9

t0, c0, h0 = time.process_time(), time.thread_time(), {}
errors = 0
for group, symbol, units, fn in PROBES:
    try: hit = bool(fn())
    except Exception:
        errors += 1; print("ERROR", fn.__name__, traceback.format_exc().splitlines()[-1], "|", traceback.format_exc().splitlines()[-3].strip()[:150]); continue
    h0[group] = h0.get(group, 0) + hit
    print("CONTRADICTED" if hit else "HOLDS", group, symbol, fn.__name__, ",".join(units), flush=True)
for g in ("da", "curve", "index"): print(f"RESULT {g}_contradicted={h0.get(g, 0)} count")
print(f"RESULT probes={len(PROBES)} count\nRESULT errors={errors} count")
print(f"RESULT thread_factor={(time.process_time() - t0) / max(time.thread_time() - c0, 1e-9):.2f} ratio\nRESULT load1={os.getloadavg()[0]:.2f} load\nRESULT swapins={resource.getrusage(resource.RUSAGE_SELF).ru_nswap} count")
