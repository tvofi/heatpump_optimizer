"""HA boundary bridge for Scenario savings offers, external source filtering, and D1 backfill."""
from __future__ import annotations

import asyncio
from collections.abc import Callable, Mapping
from datetime import datetime, timedelta, timezone
import math
from typing import Any, Final

from homeassistant.components import recorder
from homeassistant.components.recorder import statistics as rec_stats
from homeassistant.const import EVENT_HOMEASSISTANT_STARTED
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers import entity_registry as er, selector
from homeassistant.loader import async_get_integration

from . import const as c, hybrid_source, scenario_savings
from .currency import declared_currency, figure_currency
from .entry_config import EntryConfig
from .grid_fee import GridFeeSchedule
from .inputs import normalize_price_per_kwh
from .issues import set_issue
from .ledger import MonthlyLedger, month_key
from .payload import GridView
from .price_model import price_feed
from .store import QuarantiningStore, load_mapping
from .thermal_model import ThermalModel
from .wood_fuel import wood_furnace_on

EXTERNAL_INTEGRATION_DOMAIN: Final = "nuclear_whatif"
EXTERNAL_REPO: Final = "tvofi/ha-nuclear-whatif"
SCENARIO_OFFER_STORE_VERSION: Final = 1
ISSUE_EXTERNAL_OFFER: Final = "scenario_external_offer"
_OFFER_STORE_KEY = f"{c.DOMAIN}_scenario_offer"
_CACHE_KEY = f"{c.DOMAIN}_scenario_offer_cache"
_RUNTIME_KEY = f"{c.DOMAIN}_scenario_backfill_runtime"
_BACKFILL_TASKS: dict[tuple[int, str], Any] = {}

SCENARIO_OPTION_KEYS: Final[tuple[str, ...]] = (
    c.CONF_SCENARIO_SAVINGS_ENABLED,
    c.CONF_SCENARIO_SOURCE,
    c.CONF_SCENARIO_TEMPLATE,
    c.CONF_SCENARIO_FLAT_PRICE,
    c.CONF_SCENARIO_SCALE,
    c.CONF_SCENARIO_OFFSET,
    c.CONF_SCENARIO_ENTITY,
    c.CONF_SCENARIO_CURRENCY_FACTOR,
)

EXTERNAL_OFFER_TEXT: Final[dict[str, str]] = {
    "en": "\n\nExample external source: the integration owner's (tvofi's) own integration ha-nuclear-whatif ([install or view guide]({install_url})) publishes hypothetical, counterfactual Nordic day-ahead prices.",
    "sv": "\n\nExtern exempelkälla: integrationsägarens (tvofis) egen integration ha-nuclear-whatif ([installera eller läs guide]({install_url})) publicerar hypotetiska, kontrafaktiska nordiska spotpriser.",
    "de": "\n\nExterne Beispielquelle: die eigene Integration des Autors (tvofi), ha-nuclear-whatif ([installieren oder Anleitung öffnen]({install_url})), veröffentlicht hypothetische, kontrafaktische nordische Day-Ahead-Preise.",
    "fi": "\n\nUlkoinen esimerkkilähde: integraation tekijän (tvofi) oma ha-nuclear-whatif-integraatio ([asenna tai lue ohje]({install_url})) julkaisee hypoteettisia, kontrafaktuaalisia pohjoismaisia vuorokausihintoja.",
    "nb": "\n\nEkstern eksempelkilde: integrasjonseierens (tvofis) egen integrasjon ha-nuclear-whatif ([installer eller les veiledning]({install_url})) publiserer hypotetiske, kontrafaktiske nordiske spotpriser.",
    "da": "\n\nEkstern eksempelkilde: integrationsejerens (tvofis) egen integration ha-nuclear-whatif ([installer eller læs vejledning]({install_url})) udgiver hypotetiske, kontrafaktiske nordiske spotpriser.",
}


def offer_store(hass: HomeAssistant) -> QuarantiningStore[dict[str, Any]]:
    """Return the integration-wide scenario-offer quarantining store."""
    return QuarantiningStore(hass, SCENARIO_OFFER_STORE_VERSION, _OFFER_STORE_KEY, lead=None)


def _norm_offer(raw: Mapping[str, Any] | None) -> dict[str, bool]:
    data = raw if isinstance(raw, Mapping) else {}
    return {
        "install_declined": bool(data.get("install_declined")),
        "connect_offered": bool(data.get("connect_offered")),
        "connect_declined": bool(data.get("connect_declined")),
    }


async def load_offer_state(hass: HomeAssistant) -> dict[str, bool]:
    """Read persisted offer/decline state without creating a storage file."""
    state = _norm_offer(await load_mapping(offer_store(hass), "scenario_offer"))
    hass.data[_CACHE_KEY] = dict(state)
    return state


async def async_save_offer_state(hass: HomeAssistant, state: Mapping[str, bool]) -> None:
    clean = _norm_offer(state)
    hass.data[_CACHE_KEY] = dict(clean)
    await offer_store(hass).async_save(clean)


async def async_mark_declined(hass: HomeAssistant, *, connect: bool = False) -> None:
    cur = await load_offer_state(hass)
    await async_save_offer_state(hass, {
        **cur,
        "install_declined": True,
        "connect_offered": cur["connect_offered"] or connect,
        "connect_declined": True,
    })


async def async_mark_accepted(hass: HomeAssistant, *, connect: bool = False) -> None:
    cur = await load_offer_state(hass)
    await async_save_offer_state(hass, {
        "install_declined": True,
        "connect_offered": cur["connect_offered"] or connect,
        "connect_declined": False,
    })


def target_hpo_entry(hass: HomeAssistant, data: Mapping[str, Any] | None) -> Any:
    """Resolve the config entry targeted by a repair flow."""
    entry_id = (data or {}).get("entry_id")
    entries = hass.config_entries.async_entries(c.DOMAIN)
    return next((e for e in entries if e.entry_id == entry_id), entries[0] if entries else None)


def _hass_components(hass: HomeAssistant) -> set[str]:
    return set(getattr(getattr(hass, "config", None), "components", None) or ())


def install_url_for(hass: HomeAssistant) -> str:
    """Pick Marketplace 2026.11+, pre-2026.11 HACS, or manual GitHub guide URL."""
    comps = _hass_components(hass)
    if "marketplace" in comps:
        return "https://my.home-assistant.io/redirect/marketplace_repository/?owner=tvofi&repository=ha-nuclear-whatif&category=integration"
    if "hacs" in comps:
        return "https://my.home-assistant.io/redirect/hacs_repository/?owner=tvofi&repository=ha-nuclear-whatif&category=integration"
    return f"https://github.com/{EXTERNAL_REPO}#installation"


async def _external_installed(hass: HomeAssistant) -> bool:
    if EXTERNAL_INTEGRATION_DOMAIN in _hass_components(hass):
        return True
    entries = getattr(hass, "config_entries", None)
    if entries is not None and entries.async_entries(EXTERNAL_INTEGRATION_DOMAIN):
        return True
    try:
        integration = await async_get_integration(hass, EXTERNAL_INTEGRATION_DOMAIN)
        return integration is not None
    except Exception:  # noqa: BLE001 - optional external integration detection
        return False


async def external_offer_placeholder(hass: HomeAssistant, current: Mapping[str, Any] | None = None) -> str:
    """Return localized example-integration blurb or empty string when suppressed."""
    cfg = EntryConfig.from_mapping(current or {})
    if cfg.scenario_savings_enabled:
        return ""
    offer = await load_offer_state(hass)
    if offer["install_declined"] or offer["connect_declined"] or await _external_installed(hass):
        return ""
    lang = str(getattr(getattr(hass, "config", None), "language", "en") or "en").split("-", 1)[0].lower()
    tmpl = EXTERNAL_OFFER_TEXT.get(lang, EXTERNAL_OFFER_TEXT["en"])
    return tmpl.format(install_url=install_url_for(hass))


def _state_attrs(hass: HomeAssistant, entity_id: str) -> dict[str, Any] | None:
    st = hass.states.get(entity_id)
    attrs = getattr(st, "attributes", None) if st is not None else None
    return attrs if isinstance(attrs, dict) else None


def _is_excluded_er(entry: Any, hass: HomeAssistant) -> bool:
    if getattr(entry, "entity_category", None) is not None:
        return True
    if str(getattr(entry, "unique_id", "") or "").endswith(("_status", "_actual")):
        return True
    attrs = _state_attrs(hass, entry.entity_id)
    return attrs is not None and attrs.get("hypothetical") is False


def excluded_external_entities(hass: HomeAssistant) -> list[str]:
    """Return ``nuclear_whatif`` entity IDs excluded from scenario selection."""
    reg = er.async_get(hass)
    return sorted(
        entry.entity_id
        for entry in reg.entities.values()
        if getattr(entry, "platform", None) == EXTERNAL_INTEGRATION_DOMAIN and _is_excluded_er(entry, hass)
    )


def candidate_external_entities(hass: HomeAssistant) -> list[str]:
    """Return preferred ``nuclear_whatif`` hypothetical price sensor entity IDs."""
    reg = er.async_get(hass)
    preferred: list[str] = []
    fallback: list[str] = []
    for entry in reg.entities.values():
        if getattr(entry, "platform", None) != EXTERNAL_INTEGRATION_DOMAIN:
            continue
        if not str(entry.entity_id).startswith("sensor.") or _is_excluded_er(entry, hass):
            continue
        attrs = _state_attrs(hass, entry.entity_id)
        if attrs is not None and attrs.get("hypothetical") is True and (attrs.get("today") or attrs.get("tomorrow")):
            preferred.append(entry.entity_id)
        else:
            fallback.append(entry.entity_id)
    return sorted(preferred) or sorted(fallback)


def validate_entity_selection(
    hass: HomeAssistant,
    entity_id: str | None,
    source: str,
    feed_currency: str,
    currency_factor: float,
) -> dict[str, str]:
    """Validate selected scenario entity and currency factor against feed."""
    if not entity_id:
        return {c.CONF_SCENARIO_ENTITY: "scenario_entity_required"}
    attrs = _state_attrs(hass, entity_id)
    if source == c.SCENARIO_SOURCE_EXTERNAL:
        reg = er.async_get(hass)
        entry = reg.entities.get(entity_id)
        if entry is not None and getattr(entry, "platform", None) != EXTERNAL_INTEGRATION_DOMAIN:
            return {c.CONF_SCENARIO_ENTITY: "scenario_entity_not_price"}
        if entity_id in set(excluded_external_entities(hass)) or (attrs is not None and attrs.get("hypothetical") is False):
            return {c.CONF_SCENARIO_ENTITY: "scenario_entity_not_price"}
    if attrs is not None:
        ent_cur = declared_currency(attrs.get("unit_of_measurement"), attrs)
        if ent_cur is not None and ent_cur != feed_currency and abs(currency_factor - 1.0) < 1e-12:
            return {c.CONF_SCENARIO_CURRENCY_FACTOR: "scenario_currency_mismatch"}
    return {}


def entity_selector(hass: HomeAssistant, current: Mapping[str, Any]) -> selector.EntitySelector:
    """Build EntitySelector for ``scenario_entity`` based on ``scenario_source``."""
    source = current.get(c.CONF_SCENARIO_SOURCE, c.DEFAULT_SCENARIO_SOURCE)
    if source == c.SCENARIO_SOURCE_TEMPLATE:
        return selector.EntitySelector(selector.EntitySelectorConfig(filter=[{"domain": ["sensor"]}]))
    return selector.EntitySelector(
        selector.EntitySelectorConfig(
            filter=[{"domain": ["sensor"], "integration": EXTERNAL_INTEGRATION_DOMAIN}],
            exclude_entities=excluded_external_entities(hass),
        )
    )


def currency_factor_selector() -> selector.NumberSelector:
    """Number selector for scenario currency conversion multiplier."""
    return selector.NumberSelector(
        selector.NumberSelectorConfig(
            min=0.001, max=1000.0, step="any", mode=selector.NumberSelectorMode.BOX
        )
    )


def _finite_field(
    errors: dict[str, str],
    data: Mapping[str, Any],
    key: str,
    *,
    min_val: float | None = None,
    gt_zero: bool = False,
) -> float | None:
    raw = data.get(key)
    try:
        val = float(raw) if raw is not None else math.nan
    except (TypeError, ValueError):
        errors[key] = "scenario_invalid_number"
        return None
    if not math.isfinite(val) or (gt_zero and val <= 0.0) or (min_val is not None and val < min_val):
        errors[key] = "scenario_invalid_number"
        return None
    return val


def validate_scenario_input(
    hass: HomeAssistant,
    cleaned: Mapping[str, Any],
    current: Mapping[str, Any],
) -> dict[str, str]:
    """Validate scenario_savings step/options input; skipped when opt-in is False (N15)."""
    merged = {**current, **cleaned}
    if not bool(merged.get(c.CONF_SCENARIO_SAVINGS_ENABLED)):
        return {}
    errors: dict[str, str] = {}
    source = str(merged.get(c.CONF_SCENARIO_SOURCE) or c.DEFAULT_SCENARIO_SOURCE)
    template = str(merged.get(c.CONF_SCENARIO_TEMPLATE) or c.DEFAULT_SCENARIO_TEMPLATE)
    if source == c.SCENARIO_SOURCE_TEMPLATE and template == c.SCENARIO_TEMPLATE_FLAT:
        _finite_field(errors, merged, c.CONF_SCENARIO_FLAT_PRICE, min_val=0.0)
        return errors
    if source == c.SCENARIO_SOURCE_TEMPLATE and template == c.SCENARIO_TEMPLATE_SCALED:
        _finite_field(errors, merged, c.CONF_SCENARIO_SCALE, min_val=0.0)
        _finite_field(errors, merged, c.CONF_SCENARIO_OFFSET)
        return errors
    factor = _finite_field(errors, merged, c.CONF_SCENARIO_CURRENCY_FACTOR, gt_zero=True)
    if factor is None:
        return errors
    feed_cur = figure_currency(hass, price_feed(merged))
    ent_id = merged.get(c.CONF_SCENARIO_ENTITY)
    return validate_entity_selection(hass, str(ent_id) if ent_id else None, source, feed_cur, factor)


async def async_maybe_offer_external_integration(hass: HomeAssistant) -> None:
    """Create a one-time fixable issue when ``nuclear_whatif`` is installed and opt-in."""
    if not await _external_installed(hass):
        return
    entries = getattr(hass, "config_entries", None)
    hpo_entries = entries.async_entries(c.DOMAIN) if entries is not None else []
    if not hpo_entries:
        return
    for entry in hpo_entries:
        cfg = EntryConfig.from_mapping({**(getattr(entry, "data", {}) or {}), **(getattr(entry, "options", {}) or {})})
        if cfg.scenario_savings_enabled:
            return
    offer = await load_offer_state(hass)
    if offer["install_declined"] or offer["connect_declined"] or offer["connect_offered"]:
        return
    set_issue(
        hass,
        ISSUE_EXTERNAL_OFFER,
        True,
        fixable=True,
        translation_key=ISSUE_EXTERNAL_OFFER,
        data={"entry_id": hpo_entries[0].entry_id},
    )


def schedule_offer_discovery(hass: HomeAssistant, entry: Any) -> None:
    """Check for optional external scenario source once HA is running."""
    if getattr(hass, "is_running", True):
        hass.async_create_task(
            async_maybe_offer_external_integration(hass), name="heatpump_optimizer_scenario_offer"
        )
        return

    unsub: Callable[[], None] | None = None

    @callback
    def _on_started(_event: Any) -> None:
        nonlocal unsub
        unsub = None
        hass.async_create_task(
            async_maybe_offer_external_integration(hass), name="heatpump_optimizer_scenario_offer"
        )

    @callback
    def _cancel_started() -> None:
        nonlocal unsub
        cb = unsub
        unsub = None
        if cb is not None:
            cb()

    unsub = hass.bus.async_listen_once(EVENT_HOMEASSISTANT_STARTED, _on_started)
    entry.async_on_unload(_cancel_started)


def _er_entity_by_suffix(hass: HomeAssistant, entry_id: str, suffix: str) -> str | None:
    reg = er.async_get(hass)
    for item in er.async_entries_for_config_entry(reg, entry_id):
        if str(getattr(item, "unique_id", "")).endswith(suffix):
            return item.entity_id
    return None


def _external_stat_id(hass: HomeAssistant, entity_id: str) -> str | None:
    attrs = _state_attrs(hass, entity_id)
    if attrs is not None and attrs.get("statistic_id"):
        return str(attrs["statistic_id"])
    reg = er.async_get(hass)
    item = reg.entities.get(entity_id)
    if item is None or getattr(item, "platform", None) != EXTERNAL_INTEGRATION_DOMAIN:
        return None
    uid = str(getattr(item, "unique_id", "") or "")
    prefix = f"{item.config_entry_id}_" if getattr(item, "config_entry_id", None) else ""
    suffix = uid.removeprefix(prefix) if prefix and uid.startswith(prefix) else uid
    return f"{EXTERNAL_INTEGRATION_DOMAIN}:{suffix}" if suffix else None


def _scale_stat_value(val: float, src_unit: str | None, dst: str) -> float:
    if dst == "kWh":
        if src_unit == "Wh":
            return val * 0.001
        if src_unit == "MWh":
            return val * 1000.0
        return val
    if dst == "kW":
        return val * 0.001 if src_unit == "W" else val
    if dst == "°C":
        return (val - 32.0) * 5.0 / 9.0 if src_unit in ("°F", "F") else val
    return val


def entry_live_scenario_state(
    hass: HomeAssistant, cfg: EntryConfig, feed_currency: str, spot_price: float | None, now: datetime
) -> tuple[float | None, str, str]:
    """Read live scenario state strictly when ``cfg.scenario_savings_enabled`` is True."""
    label = scenario_savings.scenario_label(cfg, feed_currency)
    ent_id = cfg.scenario_entity
    st = hass.states.get(ent_id) if (
        ent_id and (cfg.scenario_source == c.SCENARIO_SOURCE_EXTERNAL or cfg.scenario_template == c.SCENARIO_TEMPLATE_ENTITY)
    ) else None
    price, status = scenario_savings.resolve_live_price(
        cfg, feed_currency, spot_price, st,
        float(cfg.price_vat), float(cfg.price_surcharge), now,
    )
    if cfg.scenario_source == c.SCENARIO_SOURCE_EXTERNAL and st is not None and ent_id in set(excluded_external_entities(hass)):
        return None, "entity_unavailable", label
    return price, status, label


def grid_view_bundle(
    hass: HomeAssistant,
    cfg: EntryConfig,
    ledger: MonthlyLedger,
    spot_price: float | None,
    now: datetime,
) -> GridView:
    """Return ``savings_months`` plus optional ``scenario_savings`` view fields."""
    wood, hybrid = wood_furnace_on(cfg), hybrid_source.offered(cfg)
    sav_rows = ledger.savings_months(now, wood_configured=wood, hybrid_configured=hybrid)
    if not cfg.scenario_savings_enabled:
        return {"savings_months": sav_rows}
    sav_rows = scenario_savings.merge_scenario_rows(sav_rows, ledger, cfg, now, wood_configured=wood, hybrid_configured=hybrid)
    cur = figure_currency(hass, price_feed(cfg))
    _, status, label = entry_live_scenario_state(hass, cfg, cur, spot_price, now)
    return {
        "savings_months": sav_rows,
        "scenario_savings": {
            "source": cfg.scenario_source,
            "template": cfg.scenario_template,
            "label": label,
            "status": status,
        },
    }


def pending_scenario_field(
    hass: HomeAssistant,
    cfg: EntryConfig,
    spot_price: float | None,
    now: datetime,
) -> dict[str, float | None]:
    """Return optional ``scenario_price`` pending-prediction entry."""
    if not cfg.scenario_savings_enabled:
        return {}
    cur = figure_currency(hass, price_feed(cfg))
    return {"scenario_price": entry_live_scenario_state(hass, cfg, cur, spot_price, now)[0]}


def _backfill_cutoffs(
    pending: list[str], open_cutoff_ts: float, utc_now: datetime
) -> tuple[dict[str, datetime], datetime | None]:
    local_tz = utc_now.tzinfo or timezone.utc
    open_m = month_key(utc_now)
    cutoffs: dict[str, datetime] = {}
    earliest: datetime | None = None
    max_cutoff = datetime.fromtimestamp(open_cutoff_ts, tz=timezone.utc)
    for m in pending:
        m_start, m_end = scenario_savings.month_bounds_utc(m, local_tz)
        cutoffs[m] = max_cutoff if m == open_m else m_end
        if earliest is None or m_start < earliest:
            earliest = m_start
    return cutoffs, earliest


def _collect_stat_targets(hass: HomeAssistant, entry: Any, cfg: EntryConfig) -> dict[str, Any]:
    eid = getattr(entry, "entry_id", "")
    tot_id = _er_entity_by_suffix(hass, eid, "_total_energy") or "sensor.hpo_total_energy"
    eng_id = cfg.heat_pump_energy_entity if cfg.heat_pump_energy_entity != tot_id else None
    pwr_id = cfg.heat_pump_power_entity
    tout_id = _er_entity_by_suffix(hass, eid, "_outdoor_temp") or "sensor.hpo_outdoor_temp"
    tout_fb_id = cfg.outdoor_temp_entity if cfg.outdoor_temp_entity != tout_id else None
    cur_price_id = _er_entity_by_suffix(hass, eid, "_current_price") or "sensor.hpo_current_price"
    raw_price_id = cfg.price_entity
    scen_ent_id = cfg.scenario_entity
    ext_stat_id = _external_stat_id(hass, scen_ent_id) if (
        scen_ent_id and cfg.scenario_source == c.SCENARIO_SOURCE_EXTERNAL
    ) else None
    stat_ids = {
        s
        for s in (
            scen_ent_id,
            ext_stat_id,
            tot_id,
            eng_id,
            pwr_id,
            tout_id,
            tout_fb_id,
            cur_price_id,
            raw_price_id,
            cfg.grid_fee_entity,
        )
        if s
    }
    return {
        "tot_id": tot_id,
        "eng_id": eng_id,
        "pwr_id": pwr_id,
        "tout_id": tout_id,
        "tout_fb_id": tout_fb_id,
        "cur_price_id": cur_price_id,
        "raw_price_id": raw_price_id,
        "scen_ent_id": scen_ent_id,
        "ext_stat_id": ext_stat_id,
        "stat_ids": stat_ids,
    }


def _meta_unit(meta: Mapping[str, tuple[int, Any]], sid: str | None) -> str | None:
    pair = meta.get(sid or "")
    return pair[1].get("unit_of_measurement") if pair and isinstance(pair[1], Mapping) else None


def _extract_series(
    stats: Mapping[str, list[Any]],
    meta: Mapping[str, tuple[int, Any]],
    sid: str | None,
    field: str,
    dst_unit: str | None = None,
) -> dict[int, float]:
    if not sid or sid not in stats:
        return {}
    src_u = _meta_unit(meta, sid)
    out: dict[int, float] = {}
    for row in stats[sid]:
        val = row.get(field)
        if val is None or not math.isfinite(float(val)):
            continue
        v = _scale_stat_value(float(val), src_u, dst_unit) if dst_unit else float(val)
        out[int(float(row["start"]) // 3600) * 3600] = v
    return out


def _extract_with_fallbacks(
    stats: Mapping[str, list[Any]],
    meta: Mapping[str, tuple[int, Any]],
    specs: tuple[tuple[str | None, str, str], ...],
) -> dict[int, float]:
    out: dict[int, float] = {}
    for sid, field, dst_unit in specs:
        if not sid:
            continue
        for ts, val in _extract_series(stats, meta, sid, field, dst_unit).items():
            out.setdefault(ts, val)
    return out


def _extract_scenario_series(
    stats: Mapping[str, list[Any]],
    meta: Mapping[str, tuple[int, Any]],
    scen_ent_id: str | None,
    ext_stat_id: str | None,
) -> tuple[dict[int, float], str | None]:
    scen_price: dict[int, float] = {}
    scen_cur: str | None = None
    for sid in (scen_ent_id, ext_stat_id):
        if not sid or sid not in stats:
            continue
        unit_s = _meta_unit(meta, sid)
        cur_cand = declared_currency(unit_s, None)
        if cur_cand and scen_cur is None:
            scen_cur = cur_cand
        scale_p = normalize_price_per_kwh(1.0, unit_s) or 1.0
        for row in stats[sid]:
            val = row.get("mean")
            if val is None or not math.isfinite(float(val)):
                continue
            scen_price.setdefault(int(float(row["start"]) // 3600) * 3600, float(val) * scale_p)
    return scen_price, scen_cur


def _build_hourly_maps(
    stats: Mapping[str, list[Any]],
    meta: Mapping[str, tuple[int, Any]],
    targets: Mapping[str, Any],
    ctx: scenario_savings.BackfillContext,
    local_tz: Any,
) -> dict[str, Any]:
    cfg, fee_schedule = ctx.cfg, ctx.schedule
    act_kwh = _extract_with_fallbacks(
        stats,
        meta,
        (
            (targets["tot_id"], "change", "kWh"),
            (targets.get("eng_id"), "change", "kWh"),
            (targets.get("pwr_id"), "mean", "kW"),
        ),
    )
    tout = _extract_with_fallbacks(
        stats,
        meta,
        ((targets["tout_id"], "mean", "°C"), (targets.get("tout_fb_id"), "mean", "°C")),
    )
    scen_price, scen_cur = _extract_scenario_series(stats, meta, targets["scen_ent_id"], targets["ext_stat_id"])
    fee_map = _extract_series(stats, meta, cfg.grid_fee_entity, "mean")

    spot_map: dict[int, float] = {}
    for ts, total_p in _extract_series(stats, meta, targets["cur_price_id"], "mean").items():
        h_local = datetime.fromtimestamp(ts, tz=timezone.utc).astimezone(local_tz)
        fee_h = (fee_schedule.fixed + fee_map[ts]) if (fee_schedule.mode == "entity" and ts in fee_map) else fee_schedule.current_fee(h_local)
        spot_map[ts] = total_p - fee_h
    raw_pid = targets["raw_price_id"]
    if raw_pid and raw_pid in stats:
        scale_r = normalize_price_per_kwh(1.0, _meta_unit(meta, raw_pid)) or 1.0
        for ts, raw_v in _extract_series(stats, meta, raw_pid, "mean").items():
            spot_map.setdefault(ts, raw_v * scale_r * ctx.vat + ctx.surcharge)
    return {
        "scenario_price": scen_price,
        "scenario_currency": scen_cur,
        "actual_kwh": act_kwh,
        "outdoor_temp": tout,
        "spot_price": spot_map,
        "grid_fee": fee_map,
    }


async def async_backfill_entry(
    *,
    hass: HomeAssistant,
    entry: Any,
    ledger: MonthlyLedger,
    ctx: scenario_savings.BackfillContext,
    utc_now: datetime,
    on_save: Callable[[], Any],
    on_refresh: Callable[[], Any],
) -> str:
    """Execute bounded single-flight D1 analytical + recorder LTS backfill."""
    key = (id(hass), getattr(entry, "entry_id", "default"))
    try:
        if not ctx.cfg.scenario_savings_enabled:
            return "ok"
        basis_before, open_cutoff_ts = scenario_savings.prepare_open_month(ledger, ctx.cfg, utc_now)
        pending = scenario_savings.backfill_analytical(ledger, ctx.cfg, ctx.schedule, utc_now)
        if not pending:
            on_save()
            on_refresh()
            return "ok"

        cutoffs, earliest = _backfill_cutoffs(pending, open_cutoff_ts, utc_now)
        if "recorder" not in _hass_components(hass) or earliest is None:
            status = scenario_savings.backfill_from_hourly(ledger, ctx, {}, cutoffs, utc_now)
            on_save()
            on_refresh()
            return status

        targets = _collect_stat_targets(hass, entry, ctx.cfg)
        max_cutoff = datetime.fromtimestamp(open_cutoff_ts, tz=timezone.utc)

        def _fetch() -> tuple[dict[str, list[Any]], dict[str, tuple[int, Any]]]:
            stats = rec_stats.statistics_during_period(
                hass, earliest, max_cutoff, targets["stat_ids"], "hour", None, {"mean", "change"}
            )
            meta = rec_stats.get_metadata(hass, statistic_ids=targets["stat_ids"])
            return stats, meta

        rec = recorder.get_instance(hass)
        stats, meta = await rec.async_add_executor_job(_fetch)
        if scenario_savings.scenario_basis(ctx.cfg) != basis_before:
            return "ok"

        hourly = _build_hourly_maps(stats, meta, targets, ctx, utc_now.tzinfo or timezone.utc)
        status = scenario_savings.backfill_from_hourly(ledger, ctx, hourly, cutoffs, utc_now)
        on_save()
        on_refresh()
        return status
    finally:
        cur = asyncio.current_task()
        if cur is not None and _BACKFILL_TASKS.get(key) is cur:
            _BACKFILL_TASKS.pop(key, None)


def schedule_backfill(
    *,
    hass: HomeAssistant,
    entry: Any,
    ledger: MonthlyLedger,
    ctx: scenario_savings.BackfillContext,
    utc_now: datetime,
    on_save: Callable[[], Any],
    on_refresh: Callable[[], Any],
) -> None:
    """Spawn single-flight background backfill task per entry."""
    eid = getattr(entry, "entry_id", "default")
    key = (id(hass), eid)
    prev = _BACKFILL_TASKS.get(key)
    if prev is not None and not prev.done():
        prev.cancel()
    task = entry.async_create_background_task(
        hass,
        async_backfill_entry(
            hass=hass, entry=entry, ledger=ledger, ctx=ctx, utc_now=utc_now, on_save=on_save, on_refresh=on_refresh,
        ),
        name=f"heatpump_optimizer_scenario_backfill_{eid}",
    )
    if task is not None:
        _BACKFILL_TASKS[key] = task


def register_backfill_runtime(
    hass: HomeAssistant,
    entry: Any,
    config: EntryConfig,
    opt_config: Any,
    thermal_model: ThermalModel,
    spawn_fn: Callable[[Any], Any],
    refresh_fn: Callable[[], Any],
) -> None:
    """Register coordinator runtime refs for ledger-load backfill without extra coordinator edges."""
    if not config.scenario_savings_enabled:
        return
    eid = getattr(entry, "entry_id", "default")
    bucket = hass.data.setdefault(_RUNTIME_KEY, {})
    bucket[eid] = {
        "opt_config": opt_config,
        "thermal_model": thermal_model,
        "on_refresh": lambda: spawn_fn(refresh_fn()),
    }
    on_unload = getattr(entry, "async_on_unload", None)
    if on_unload is not None:

        @callback
        def _drop() -> None:
            # Returns None: HA schedules a truthy on_unload return as a task, and a
            # non-coroutine one fails the unload (FAILED_UNLOAD, v10.4.16).
            bucket.pop(eid, None)
            _BACKFILL_TASKS.pop((id(hass), eid), None)

        on_unload(_drop)


def on_ledger_loaded(
    hass: HomeAssistant,
    entry: Any,
    ledger: MonthlyLedger,
    fee_schedule_fn: Callable[[], GridFeeSchedule],
    on_save: Callable[[], Any],
) -> None:
    """Trigger open-month setup and single-flight D1 backfill after ledger load."""
    cfg = EntryConfig.from_mapping({**(getattr(entry, "data", {}) or {}), **(getattr(entry, "options", {}) or {})})
    if not cfg.scenario_savings_enabled:
        return
    rt = (hass.data.get(_RUNTIME_KEY) or {}).get(getattr(entry, "entry_id", "default"))
    if rt is None:
        return
    utc_now = datetime.now(timezone.utc)
    scenario_savings.prepare_open_month(ledger, cfg, utc_now)
    schedule_backfill(
        hass=hass,
        entry=entry,
        ledger=ledger,
        ctx=scenario_savings.BackfillContext(
            cfg=cfg,
            schedule=fee_schedule_fn(),
            opt_config=rt["opt_config"],
            thermal_model=rt["thermal_model"],
            vat=cfg.price_vat,
            surcharge=cfg.price_surcharge,
            feed_currency=figure_currency(hass, price_feed(cfg)),
        ),
        utc_now=utc_now,
        on_save=on_save,
        on_refresh=rt["on_refresh"],
    )


async def after_user_step(flow: Any, submit: Mapping[str, Any]) -> Any:
    """Advance past ``user`` step into optional ``scenario_savings`` or ``user_sensors``."""
    if getattr(flow, "_reconfigure_entry", None) is not None:
        flow._data.update(submit)
        return await flow.async_step_user_sensors()
    cleaned = dict(submit)
    want_scen = bool(cleaned.pop(c.CONF_SCENARIO_SAVINGS_ENABLED, False))
    flow._data.update(cleaned)
    if want_scen:
        flow._data[c.CONF_SCENARIO_SAVINGS_ENABLED] = True
        return await flow.async_step_scenario_savings()
    for key in SCENARIO_OPTION_KEYS:
        flow._data.pop(key, None)
    return await flow.async_step_user_sensors()


async def run_config_scenario_step(
    flow: Any,
    user_input: dict[str, Any] | None,
    flatten_fn: Callable[[dict[str, Any]], dict[str, Any]],
    schema_fn: Callable[..., Any],
) -> Any:
    """Render/submit config-flow ``scenario_savings`` step."""
    errors: dict[str, str] = {}
    if user_input is not None:
        cleaned = flatten_fn(user_input)
        errors = validate_scenario_input(flow.hass, cleaned, {})
        if not errors:
            if bool(cleaned.get(c.CONF_SCENARIO_SAVINGS_ENABLED)):
                flow._data.update(cleaned)
                await async_mark_accepted(flow.hass)
            else:
                for key in SCENARIO_OPTION_KEYS:
                    flow._data.pop(key, None)
                await async_mark_declined(flow.hass)
            return await flow.async_step_user_sensors()

    current = {**flow._data, **(flatten_fn(user_input) if user_input is not None else {})}
    cur = figure_currency(flow.hass, price_feed(current))
    offer_str = await external_offer_placeholder(flow.hass, current)
    return flow.async_show_form(
        step_id="scenario_savings",
        data_schema=schema_fn("scenario_savings", current, flow.hass, include_after_save=False),
        errors=errors,
        description_placeholders={"currency": cur, "external_offer": offer_str},
    )


async def run_options_scenario_step(
    flow: Any,
    user_input: dict[str, Any] | None,
    flatten_fn: Callable[[dict[str, Any]], dict[str, Any]],
) -> Any:
    """Render/submit options-flow ``scenario_savings`` step with decline persistence."""
    cur = figure_currency(flow.hass, price_feed(flow._current))
    offer_str = await external_offer_placeholder(flow.hass, flow._current)
    was_enabled = bool(flow._current.get(c.CONF_SCENARIO_SAVINGS_ENABLED))
    res = await flow._page(
        "scenario_savings", user_input, placeholders={"currency": cur, "external_offer": offer_str}
    )
    if user_input is not None and res.get("type") != "form":
        flat_in = flatten_fn(user_input)
        now_enabled = bool(flat_in.get(c.CONF_SCENARIO_SAVINGS_ENABLED, flow._current.get(c.CONF_SCENARIO_SAVINGS_ENABLED)))
        if was_enabled and not now_enabled:
            await async_mark_declined(flow.hass)
        elif not was_enabled and now_enabled:
            await async_mark_accepted(flow.hass)
    return res


async def async_validate_scenario_input(
    flow: Any, cleaned: Mapping[str, Any], current: Mapping[str, Any]
) -> dict[str, str]:
    """Async validator adapter for ``config_flow._SAVES``."""
    return validate_scenario_input(flow.hass, cleaned, current)
