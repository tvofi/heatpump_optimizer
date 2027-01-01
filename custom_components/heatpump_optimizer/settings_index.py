"""Every option field across the options pages, in one place (#4244).

The options flow shows a setting only on its own page, so finding one meant
knowing which page holds it (joonas141, #4244). This module owns the
cross-page view of the options. The index lists every field a page shows for
this install. The find page matches a typed word against it and opens the
page. The read-only text page prints every current setting.

The index walks each page's own schema, not the registry rows. So a field is
listed exactly when its page shows it, a ``when`` row and the questionnaire's
dynamic row alike, and a field a later page adds is listed with no edit here.
The registries and the schema builder are passed in by the options flow;
this module never imports it.

Values leave this module only redacted, by the same passes as Download
diagnostics (``diagnostics.redacted``): the stated use of the text is pasting
it into a third-party chat. The redaction runs on the printed values,
whatever their source -- stored, or a default the page pre-fills from
``hass`` -- with the home coordinates added to the private set.
"""
from __future__ import annotations

import json
import logging
from collections.abc import Awaitable, Callable, Mapping, Sequence
from typing import TYPE_CHECKING, Any, Final, NamedTuple

from homeassistant.config_entries import OptionsFlow
from homeassistant.core import HomeAssistant
from homeassistant.helpers import selector
from homeassistant.helpers.translation import async_get_cached_translations, async_get_translations

from .const import (
    CONF_AFTER_SAVE, CONF_SOLAR_APERTURE_LEARNING_ENABLED,
    DEFAULT_SOLAR_APERTURE_LEARNING_ENABLED, DOMAIN, SOLAR_APERTURE_MIN_SAMPLES, finite_float,
)
from .schema_lib import vol

if TYPE_CHECKING:
    from homeassistant.config_entries import ConfigFlowResult

    from . import HeatPumpOptimizerConfigEntry
    from .config_flow import HeatPumpOptimizerOptionsFlow as _OptionsFlow

_LOGGER = logging.getLogger(__name__)

#: The find page's one field: a picked ``<page>/<key>`` or free text. Flow
#: control only, never written to the entry.
FIND_FIELD: Final = "setting"
#: The text page's one placeholder.
TEXT_PLACEHOLDER: Final = "settings_text"
#: The flow's own step names: the find page and the text page.
FIND_STEP: Final = "find_setting"
TEXT_STEP: Final = "all_settings"
_NO_MATCH: Final = "no_setting_found"
#: The first menu, and the entry every other menu ends with: it returns to
#: the menu one level up, read from the menu it was picked on.
INIT_STEP: Final = "init"
BACK_STEP: Final = "back"
BACK_LABEL: Final = "Back"


class Menu(NamedTuple):
    """One submenu of the options flow: its step, fallback label, and the
    menu that lists it. A page is the flow's own ``_P`` with the same three
    fields; the flow's node registry lists both, each under its parent."""

    step: str
    label: str
    menu: str


def pages_of(nodes: Sequence[Any]) -> tuple[Any, ...]:
    """The leaf pages of a node registry, in its order: every node but a menu."""
    return tuple(n for n in nodes if not isinstance(n, Menu))


def menu_children(nodes: Sequence[Any], menu_id: str) -> dict[str, str]:
    """``step -> fallback label`` for what ``menu_id`` lists, in registry
    order, ending in Back on every menu but the first."""
    labels = {n.step: n.label for n in nodes if n.menu == menu_id}
    return labels if menu_id == INIT_STEP else {**labels, BACK_STEP: BACK_LABEL}


def parent_of(nodes: Sequence[Any], step_id: str | None) -> str:
    """The menu listing ``step_id``; the first menu for a step no node names."""
    return next((n.menu for n in nodes if n.step == step_id), INIT_STEP)


def menu_step(nodes: Sequence[Any], step_id: str
              ) -> Callable[[_OptionsFlow, dict[str, Any] | None], Awaitable[ConfigFlowResult]]:
    """The step of one submenu: its entries, labels translated."""

    async def step(flow: _OptionsFlow, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        return await show_menu(flow, nodes, step_id)

    return step


async def show_menu(flow: _OptionsFlow, nodes: Sequence[Any], step_id: str) -> ConfigFlowResult:
    """Show the menu ``step_id`` over ``nodes``."""
    return flow.async_show_menu(step_id=step_id, menu_options=await translated_menu(
        flow.hass, "options", step_id, menu_children(nodes, step_id)))


async def parent_menu(flow: _OptionsFlow, nodes: Sequence[Any], step_id: str | None) -> ConfigFlowResult:
    """Show the menu listing ``step_id``: where a page returns after a save,
    and where Back goes from the menu ``step_id``. The first menu is the
    flow's own step, which may open a staged proposal instead."""
    if (parent := parent_of(nodes, step_id)) == INIT_STEP:
        return await flow.async_step_init()
    return await show_menu(flow, nodes, parent)


def back_step(nodes: Sequence[Any]
              ) -> Callable[[_OptionsFlow, dict[str, Any] | None], Awaitable[ConfigFlowResult]]:
    """The Back entry's step. The flow manager records the menu it was
    picked on as ``cur_step``; Back shows that menu's parent."""

    async def step(flow: _OptionsFlow, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        return await parent_menu(flow, nodes, (getattr(flow, "cur_step", None) or {}).get("step_id"))

    return step


class Setting(NamedTuple):
    """One field a page shows, as the find page and the text page print it."""

    step: str
    page: str
    section: str | None
    key: str
    label: str
    description: str
    #: The redacted value as text; empty when nothing is stored or pre-filled.
    value: str


async def load_translations(hass: HomeAssistant, flow_type: str) -> dict[str, str]:
    """The flow's flattened translations in the server language; empty when
    the load raises, so every caller falls back to its own labels."""
    try:
        return await async_get_translations(hass, hass.config.language, flow_type, {DOMAIN})
    except Exception:  # noqa: BLE001 - a menu or a page must never fail to render
        _LOGGER.debug("Could not load %s translations", flow_type, exc_info=True)
        return {}


#: What the errors naming a field and its range read, and the form errors that do.
REFUSED_PLACEHOLDER: Final = "refused_fields"
_NAMING_ERRORS: Final = frozenset({
    "stored_value_out_of_range", "scenario_invalid_number", "min_above_target", "max_below_target", "night_above_day",
    "day_window_empty", "comfort_outside_band", "night_below_limit", "min_power_above_max", "freq_min_not_below_max",
})
#: The errors that send the user to another page, which each names by its own title (D4-s2-08): ``{page}``.
PAGE_PLACEHOLDER: Final = "page"
_PAGE_ERRORS: Final[Mapping[str, str]] = {"freq_control_needs_modulating": "thermal_model"}


def named_range(label: str, low: float | None = None, high: float | None = None, unit: str | None = None,
                options: Sequence[str] = ()) -> str:
    """A setting and what it accepts, as an error names it: ``Max power (1 – 20 kW)``."""
    if low is not None and high is not None:
        accepts = f"{low:g} – {high:g}"
    elif low is not None or high is not None:
        accepts = f"≥ {low:g}" if low is not None else f"≤ {high:g}"
    else:
        return f"{label} ({', '.join(options)})" if options else label
    return f"{label} ({accepts} {unit})" if unit else f"{label} ({accepts})"


def _named_field(label: str, widget: Any, accepted: tuple[float | None, float | None]) -> str:
    """A field as an error names it, its own range narrowed to ``accepted``."""
    bounds = widget.config if isinstance(widget, selector.NumberSelector) else {}
    lows = [low for low in (bounds.get("min"), accepted[0]) if low is not None]
    highs = [high for high in (bounds.get("max"), accepted[1]) if high is not None]
    return named_range(label, max(lows, default=None), min(highs, default=None), bounds.get("unit_of_measurement"))


def refused_fields(flow: Any, step_id: str | None, schema: vol.Schema, errors: Mapping[str, str],
                   accepted: Mapping[str, tuple[float | None, float | None]]) -> dict[str, str]:
    """The placeholders of a refusal: each field of ``schema`` a ``_NAMING_ERRORS`` code refuses, by label and by the
    range it takes (D4-s2-04), and the page another setting stands on; empty when neither is asked for.

    The range is the field's own, narrowed to ``accepted`` where another setting bounds it (#4423).

    A form is shown from a callback, so the labels are the ones already
    loaded for the server language; a label not loaded yet reads as its key.
    """
    flow_type = "options" if isinstance(flow, OptionsFlow) else "config"
    pages = {_PAGE_ERRORS[code] for code in errors.values() if code in _PAGE_ERRORS}
    if not pages and not _NAMING_ERRORS.intersection(errors.values()):
        return {}
    words = async_get_cached_translations(flow.hass, flow.hass.config.language, flow_type, DOMAIN)
    named = [
        _named_field(
            field_label(words, step_id, section, key, flow_type), widget,
            (None, None) if errors[key] == "stored_value_out_of_range" else accepted.get(key, (None, None)))
        for section, marker, widget in schema_fields(schema)
        if errors.get(key := str(marker)) in _NAMING_ERRORS
    ]
    found = {REFUSED_PLACEHOLDER: ", ".join(named)} if named else {}
    for page in pages:
        found[PAGE_PLACEHOLDER] = words.get(f"component.{DOMAIN}.{flow_type}.step.{page}.title") or page
    return found


async def translated_menu(
    hass: HomeAssistant, flow_type: str, step_id: str, labels: Mapping[str, str]
) -> dict[str, str]:
    """Menu entries as explicit ``step id -> label`` pairs.

    Passing plain step ids instead would leave the frontend to translate
    them, and it renders an empty row when that lookup comes back empty,
    which shows up as a menu of unreadable blank lines. Supplying the label
    ourselves means the menu is always legible; the translation is still
    used whenever it resolves.
    """
    translations = await load_translations(hass, flow_type)
    prefix = f"component.{DOMAIN}.{flow_type}.step.{step_id}.menu_options."
    return {entry: translations.get(f"{prefix}{entry}") or label for entry, label in labels.items()}


def schema_fields(schema: vol.Schema) -> list[tuple[str | None, Any, Any]]:
    """``(section, marker, widget)`` per field of a page schema, in render
    order; the after-save choice is flow control, not a setting."""
    out: list[tuple[str | None, Any, Any]] = []
    for marker, value in schema.schema.items():
        inner = getattr(value, "schema", None)
        if isinstance(inner, vol.Schema):
            out.extend((str(marker), leaf, widget) for _none, leaf, widget in schema_fields(inner))
        elif str(marker) != CONF_AFTER_SAVE:
            out.append((None, marker, value))
    return out


def field_label(translations: Mapping[str, str], step: str | None, section: str | None, key: str,
                flow_type: str = "options") -> str:
    """A field's label in ``translations``, else its key."""
    path = f"component.{DOMAIN}.{flow_type}.step.{step}." + (f"sections.{section}." if section else "")
    return translations.get(f"{path}data.{key}") or key


def _raw(marker: Any, widget: Any, current: Mapping[str, Any]) -> Any:
    """The stored value, else what the page pre-fills, else ``None``.

    A page pre-fills by a default or by a suggestion. In an entity slot a
    suggestion is a probe's guess, not a setting, so an unmapped slot reads empty.
    """
    stored = current.get(str(marker))
    if stored not in (None, "", [], {}):
        return stored
    default = getattr(marker, "default", vol.UNDEFINED)
    if default is not vol.UNDEFINED:
        return default() if callable(default) else default
    if isinstance(widget, selector.EntitySelector):
        return None
    return (getattr(marker, "description", None) or {}).get("suggested_value")


def _text(value: Any) -> str:
    if value is None:
        return ""
    return value if isinstance(value, str) else json.dumps(value, ensure_ascii=False, sort_keys=True)


def index(
    pages: Sequence[Any],
    schema_of: Callable[[str, dict[str, Any], HomeAssistant], vol.Schema],
    translations: Mapping[str, str],
    current: dict[str, Any],
    hass: HomeAssistant,
    sources: Sequence[Mapping[str, Any]],
) -> list[Setting]:
    """Every field each page of ``pages`` (``_OPTION_PAGES``) shows for
    ``current``, redacted.

    ``schema_of`` is ``config_flow._page_schema``: a page with no registry
    row (the overview, Quick setup, the reset, the find and text pages)
    renders only the after-save choice there, so it lists nothing.
    ``sources`` are the entry's data and options; the raw values never leave
    this function except through ``diagnostics.redacted``.
    """
    from .diagnostics import redacted  # the download's passes; not loaded with the flow

    base = f"component.{DOMAIN}.options.step."
    found: list[Setting] = []
    printed: list[dict[str, Any]] = []
    for page in pages:
        step = f"{base}{page.step}."
        title = translations.get(f"{step}title") or page.label
        for section, marker, widget in schema_fields(schema_of(page.step, current, hass)):
            key = str(marker)
            path = f"{step}sections.{section}." if section else step
            found.append(Setting(page.step, title, section and (translations.get(f"{path}name") or section), key,
                                 field_label(translations, page.step, section, key),
                                 translations.get(f"{path}data_description.{key}") or "", ""))
            printed.append({key: _raw(marker, widget, current)})
    # One single-key map per line, so the key pass redacts a ``TO_REDACT``
    # line whatever the source of its value, and the value pass removes what
    # those lines and the home coordinates hold from every other line.
    # The value pass rewrites keys as well as values, so a private value that
    # is part of a key (an entry name ``comfort``) renames it: both reads are
    # by position, never by a key that may not survive.
    home = {"latitude": hass.config.latitude, "longitude": hass.config.longitude}
    (shown,) = redacted({"settings": printed}, [*sources, printed, home]).values()
    values = [value for line in shown for value in line.values()]
    return [s._replace(value=_text(value)) for s, value in zip(found, values)]


def matches(settings: Sequence[Setting], text: str) -> list[Setting]:
    """The settings whose label, description, key, page or section holds
    ``text``, compared case-folded."""
    needle = text.strip().casefold()
    return [s for s in settings
            if any(needle in (part or "").casefold()
                   for part in (s.label, s.description, s.key, s.page, s.section))]


def render(settings: Sequence[Setting], menus: Mapping[str, str]) -> str:
    """Every setting as one fenced text block: a heading per page (behind the
    path of menus to it where the page is not on the first menu), a
    sub-heading per section, one ``label [key]: value`` line per field."""
    lines: list[str] = []
    page = section = None
    for s in settings:
        if s.step != page:
            page, section = s.step, None
            menu = menus.get(s.step)
            lines += ["", f"# {menu} > {s.page}" if menu else f"# {s.page}"]
        if s.section != section:
            section = s.section
            lines.append(f"## {section}" if section else "")
        lines.append(f"{s.label} [{s.key}]: {s.value}")
    return "```text\n" + "\n".join(lines).strip("\n") + "\n```"


def _trail(nodes: Sequence[Any], step_id: str, translations: Mapping[str, str]) -> str:
    """The menus from the first one down to ``step_id``, ``" > "``-joined,
    each named as its parent lists it; empty for a page on the first menu."""
    by_step = {n.step: n for n in nodes}
    names: list[str] = []
    node = by_step.get(by_step[step_id].menu)
    while node is not None:
        names.append(translations.get(f"component.{DOMAIN}.options.step.{node.menu}.menu_options.{node.step}")
                     or node.label)
        node = by_step.get(node.menu)
    return " > ".join(reversed(names))


async def _settings(flow: _OptionsFlow, nodes: Sequence[Any],
                    schema_of: Callable[..., vol.Schema]) -> tuple[list[Setting], dict[str, str]]:
    translations = await load_translations(flow.hass, "options")
    entry = flow._entry
    pages = pages_of(nodes)
    settings = index(pages, schema_of, translations, flow._current, flow.hass,
                     [dict(entry.data), dict(entry.options)])
    return settings, {page.step: _trail(nodes, page.step, translations) for page in pages}


def _pages(settings: Sequence[Setting], text: str) -> dict[str, str]:
    """``page step -> "page title: labels"`` for a find submit: the picked
    setting's page, else every page holding a setting ``text`` matches."""
    hits = [s for s in settings if f"{s.step}/{s.key}" == text] or matches(settings, text)
    titles = {s.step: s.page for s in hits}
    return {step: f"{title}: " + ", ".join(s.label for s in hits if s.step == step)
            for step, title in titles.items()}


def find_step(pages: Sequence[Any], schema_of: Callable[..., vol.Schema]
              ) -> Callable[[_OptionsFlow, dict[str, Any] | None], Awaitable[ConfigFlowResult]]:
    """The find page's step: a dropdown of every setting that also takes free
    text. A picked setting, or text, shows a menu of the pages holding a
    match, each naming the matching settings; its row opens that page's own
    step through the flow manager, as the menus do. Text matching nothing
    re-shows the form with an error; an empty submit returns to the first
    menu, which lists the find page."""

    async def step(flow: _OptionsFlow, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        settings, _menus = await _settings(flow, pages, schema_of)
        errors: dict[str, str] = {}
        if user_input is not None:
            text = str(user_input.get(FIND_FIELD) or "").strip()
            if not text:
                return await flow.async_step_init()
            if found := _pages(settings, text):
                return flow.async_show_menu(step_id=FIND_STEP, menu_options=found)
            errors["base"] = _NO_MATCH
        options: list[selector.SelectOptionDict] = [
            {"value": f"{s.step}/{s.key}", "label": ", ".join(p for p in (s.label, s.page, s.section) if p)}
            for s in settings]
        return flow.async_show_form(step_id=FIND_STEP, errors=errors, data_schema=vol.Schema({
            vol.Optional(FIND_FIELD): selector.SelectSelector(selector.SelectSelectorConfig(
                options=options, custom_value=True, mode=selector.SelectSelectorMode.DROPDOWN)),
        }))

    return step


def text_step(nodes: Sequence[Any], schema_of: Callable[..., vol.Schema]
              ) -> Callable[[_OptionsFlow, dict[str, Any] | None], Awaitable[ConfigFlowResult]]:
    """The text page's step: every current setting as one block to read and
    copy. Saves nothing and offers no after-save choice; a submit returns to
    the menu listing the text page."""

    async def step(flow: _OptionsFlow, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        if user_input is not None:
            return await parent_menu(flow, nodes, TEXT_STEP)
        settings, menus = await _settings(flow, nodes, schema_of)
        return flow.async_show_form(step_id=TEXT_STEP, data_schema=vol.Schema({}),
                                    description_placeholders={TEXT_PLACEHOLDER: render(settings, menus)})

    return step


LEARNED_PAGES: Final = ("hot_water_tank", "thermal_model", "thermal_model_zones", "building_preset")
_LEARNED_TEXT: Final = {
    "en": {"dhw": "Learned tank heat loss in use: {v:.2f} °C/h ({n} samples).", "hl": "Learned heat-loss factor in use: {v:.2f}x ({n} samples).", "lr": "Learned lower-floor loss ratio in use: {v:.2f}x ({n} samples).", "cop": "Learned COP factor in use: {v:.2f}x ({n} samples).", "sol": "Learned solar factor in use: {v:.2f}x ({n} samples)."},
    "sv": {"dhw": "Inlärd värmeförlust för tanken i bruk: {v:.2f} °C/h ({n} prov).", "hl": "Inlärd värmeförlustfaktor i bruk: {v:.2f}x ({n} prov).", "lr": "Inlärd förlustkvot för nedervåning i bruk: {v:.2f}x ({n} prov).", "cop": "Inlärd COP-faktor i bruk: {v:.2f}x ({n} prov).", "sol": "Inlärd solfaktor i bruk: {v:.2f}x ({n} prov)."},
    "de": {"dhw": "Gelernter Speicherwärmeverlust aktiv: {v:.2f} °C/h ({n} Messungen).", "hl": "Gelernter Wärmeverlustfaktor aktiv: {v:.2f}x ({n} Messungen).", "lr": "Gelerntes Verlustverhältnis Untergeschoss aktiv: {v:.2f}x ({n} Messungen).", "cop": "Gelernter COP-Faktor aktiv: {v:.2f}x ({n} Messungen).", "sol": "Gelernter Solarfaktor aktiv: {v:.2f}x ({n} Messungen)."},
    "fi": {"dhw": "Opittu varaajan lämpöhäviö käytössä: {v:.2f} °C/h ({n} näytettä).", "hl": "Opittu lämpöhäviökerroin käytössä: {v:.2f}x ({n} näytettä).", "lr": "Opittu alakerran häviösuhde käytössä: {v:.2f}x ({n} näytettä).", "cop": "Opittu COP-kerroin käytössä: {v:.2f}x ({n} näytettä).", "sol": "Opittu aurinkokerroin käytössä: {v:.2f}x ({n} näytettä)."},
    "nb": {"dhw": "Innlært varmetap for tank i bruk: {v:.2f} °C/h ({n} målinger).", "hl": "Innlært varmetapsfaktor i bruk: {v:.2f}x ({n} målinger).", "lr": "Innlært tapsforhold for underetasje i bruk: {v:.2f}x ({n} målinger).", "cop": "Innlært COP-faktor i bruk: {v:.2f}x ({n} målinger).", "sol": "Innlært solfaktor i bruk: {v:.2f}x ({n} målinger)."},
    "da": {"dhw": "Indlært varmetab for beholder i brug: {v:.2f} °C/h ({n} målinger).", "hl": "Indlært varmetabsfaktor i brug: {v:.2f}x ({n} målinger).", "lr": "Indlært tabsforhold for underetage i brug: {v:.2f}x ({n} målinger).", "cop": "Indlært COP-faktor i brug: {v:.2f}x ({n} målinger).", "sol": "Indlært solfaktor i brug: {v:.2f}x ({n} målinger)."},
}


def learned_note(hass: Any, entry: HeatPumpOptimizerConfigEntry, step_id: str, *, two_zone: bool = False) -> str:
    data = getattr(getattr(entry, "runtime_data", None), "data", None)
    if not isinstance(data, Mapping):
        return ""
    merged = {**(getattr(entry, "data", None) or {}), **(getattr(entry, "options", None) or {})}
    sol_on = bool(merged.get(CONF_SOLAR_APERTURE_LEARNING_ENABLED, DEFAULT_SOLAR_APERTURE_LEARNING_ENABLED))
    lang = (hass.config.language or "en").split("-")[0]
    text = _LEARNED_TEXT.get(lang, _LEARNED_TEXT["en"])
    raw_sol = data.get("solar_aperture")
    sol: Mapping[str, Any] = raw_sol if isinstance(raw_sol, Mapping) else {}
    sol_row = ("sol", sol.get("scale"), sol.get("samples") if sol_on else 0, SOLAR_APERTURE_MIN_SAMPLES)
    rows = {
        "hot_water_tank": (("dhw", data.get("dhw_cooling_rate"), data.get("dhw_cooling_samples"), 1),),
        "thermal_model": (
            ("hl", data.get("house_heat_loss_scale"), 0 if two_zone else data.get("house_heat_loss_samples"), 1),
            ("cop", data.get("cop_scale"), 0 if data.get("cop_basis") == "map" else data.get("cop_samples"), 1),
        ),
        "thermal_model_zones": (
            ("hl", data.get("house_heat_loss_scale"), data.get("house_heat_loss_samples"), 1),
            ("lr", data.get("lower_floor_loss_ratio"), data.get("lower_floor_loss_samples"), 1),
            sol_row,
        ),
        "building_preset": (sol_row,),
    }[step_id]
    return "\n".join(
        text[k].format(v=num, n=int(cnt))
        for k, v, n, need in rows
        if (num := finite_float(v)) is not None and (cnt := finite_float(n)) is not None and cnt >= need
    )
