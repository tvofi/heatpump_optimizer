"""Every option field across the options pages, in one place (#4244).

The options flow shows a setting only on its own page, so finding one meant
knowing which page holds it (joonas141, #4244). This module owns the
cross-page view of the options: the index of every field a page shows for
this install, the find page that matches a typed word against it and opens
the page, and the read-only page that prints every current setting as text.

The index walks each page's own schema, not the registry rows, so a field is
listed exactly when its page shows it -- a ``when`` row and the questionnaire's
dynamic row alike -- and a field a later page adds is listed with no edit
here. The registries and the schema builder are passed in by the options flow;
this module never imports it.

Values leave this module only redacted, by the same passes as Download
diagnostics (``diagnostics.redacted``): the stated use of the text is pasting
it into a third-party assistant. The redaction runs on the printed values,
whatever their source -- stored, or a default the page pre-fills from
``hass`` -- with the home coordinates added to the private set.
"""
from __future__ import annotations

import json
import logging
from collections.abc import Awaitable, Callable, Mapping, Sequence
from typing import TYPE_CHECKING, Any, Final, NamedTuple

import voluptuous as vol

from homeassistant.core import HomeAssistant
from homeassistant.helpers import selector
from homeassistant.helpers.translation import async_get_translations

from .const import CONF_AFTER_SAVE, DOMAIN

if TYPE_CHECKING:
    from homeassistant.config_entries import ConfigFlowResult, OptionsFlow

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

#: A page's schema for this configuration: ``config_flow._page_schema``.
SchemaOf = Callable[[str, dict[str, Any], HomeAssistant], vol.Schema]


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
    #: The value is the default the page pre-fills, not a stored one.
    default: bool


async def load_translations(hass: HomeAssistant, flow_type: str) -> dict[str, str]:
    """The flow's flattened translations in the server language; empty when
    the load raises, so every caller falls back to its own labels."""
    try:
        return await async_get_translations(hass, hass.config.language, flow_type, {DOMAIN})
    except Exception:  # noqa: BLE001 - a menu or a page must never fail to render
        _LOGGER.debug("Could not load %s translations", flow_type, exc_info=True)
        return {}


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


def _leaves(schema: vol.Schema) -> list[tuple[str | None, Any]]:
    """``(section, marker)`` per field of a page schema, in render order; the
    after-save choice is flow control, not a setting."""
    out: list[tuple[str | None, Any]] = []
    for marker, value in schema.schema.items():
        inner = getattr(value, "schema", None)
        if isinstance(inner, vol.Schema):
            out.extend((str(marker), leaf) for _none, leaf in _leaves(inner))
        elif str(marker) != CONF_AFTER_SAVE:
            out.append((None, marker))
    return out


def _raw(marker: Any, current: Mapping[str, Any]) -> tuple[Any, bool]:
    """The stored value, else the default the page pre-fills, else ``None``.

    A suggested value is never taken: it is a probe's guess shown in an empty
    slot, not a setting, so an unmapped slot reads empty.
    """
    stored = current.get(str(marker))
    if stored not in (None, "", [], {}):
        return stored, False
    default = getattr(marker, "default", vol.UNDEFINED)
    if default is vol.UNDEFINED:
        return None, False
    return default() if callable(default) else default, True


def _text(value: Any) -> str:
    if value is None:
        return ""
    return value if isinstance(value, str) else json.dumps(value, ensure_ascii=False, sort_keys=True)


def index(
    pages: Sequence[Any],
    rows: Sequence[Any],
    schema_of: SchemaOf,
    translations: Mapping[str, str],
    current: dict[str, Any],
    hass: HomeAssistant,
    sources: Sequence[Mapping[str, Any]],
) -> list[Setting]:
    """Every field each registry page shows for ``current``, redacted.

    ``pages`` and ``rows`` are the options flow's ``_OPTION_PAGES`` and
    ``_OPTION_FIELDS``: a page with no row (the overview, Quick setup, the
    reset, the find and text pages) has no settings of its own. ``sources``
    are the entry's data and options; the raw values never leave this
    function except through ``diagnostics.redacted``.
    """
    from .diagnostics import redacted  # the download's passes; not loaded with the flow

    base = f"component.{DOMAIN}.options.step."
    found: list[tuple[str, str, str | None, str, str, str, Any, bool]] = []
    for page in pages:
        if not any(row.step == page.step for row in rows):
            continue
        step = f"{base}{page.step}."
        title = translations.get(f"{step}title") or page.label
        for section, marker in _leaves(schema_of(page.step, current, hass)):
            key = str(marker)
            path = f"{step}sections.{section}." if section else step
            found.append((page.step, title, section and (translations.get(f"{path}name") or section), key,
                          translations.get(f"{path}data.{key}") or key,
                          translations.get(f"{path}data_description.{key}") or "", *_raw(marker, current)))
    # One single-key map per line, so the key pass redacts a ``TO_REDACT``
    # line whatever the source of its value, and the value pass removes what
    # those lines and the home coordinates hold from every other line.
    printed = [{key: value} for _s, _p, _g, key, _l, _d, value, _f in found]
    home = {"latitude": hass.config.latitude, "longitude": hass.config.longitude}
    shown = redacted({"settings": printed}, [*sources, printed, home])["settings"]
    return [
        Setting(step, title, section, key, label, description, _text(line[key]), default)
        for (step, title, section, key, label, description, _v, default), line
        in zip(found, shown, strict=True)
    ]


def matches(settings: Sequence[Setting], text: str) -> list[Setting]:
    """The settings whose label, description, key, page or section holds
    ``text``, compared case-folded."""
    needle = text.strip().casefold()
    return [s for s in settings
            if any(needle in (part or "").casefold()
                   for part in (s.label, s.description, s.key, s.page, s.section))]


def render(settings: Sequence[Setting], menus: Mapping[str, str]) -> str:
    """Every setting as one fenced text block: a heading per page (behind its
    menu's name where the page is not on the first menu), a sub-heading per
    section, one ``label [key]: value`` line per field."""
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


Step = Callable[["OptionsFlow", dict[str, Any] | None], Awaitable["ConfigFlowResult"]]


async def _settings(flow: Any, pages: Sequence[Any], rows: Sequence[Any],
                    schema_of: SchemaOf) -> tuple[list[Setting], dict[str, str]]:
    translations = await load_translations(flow.hass, "options")
    entry = flow._entry
    settings = index(pages, rows, schema_of, translations, flow._current, flow.hass,
                     [dict(entry.data), dict(entry.options)])
    menus = {page.step: translations.get(f"component.{DOMAIN}.options.step.init.menu_options.{page.menu}", "")
             for page in pages}
    return settings, menus


async def _open(flow: Any, settings: Sequence[Setting], text: str) -> ConfigFlowResult | None:
    """Where a find submit leads: the picked or the one matching page's own
    step, a menu of the matching pages, or ``None`` when nothing matches."""
    picked = {f"{s.step}/{s.key}": s.step for s in settings}.get(text)
    hits = [] if picked else matches(settings, text)
    pages = {s.step: s.page for s in hits}
    if picked or len(pages) == 1:
        return await getattr(flow, f"async_step_{picked or next(iter(pages))}")()
    if not pages:
        return None
    return flow.async_show_menu(step_id=FIND_STEP, menu_options={
        step: f"{title}: " + ", ".join(s.label for s in hits if s.step == step)
        for step, title in pages.items()})


def find_step(pages: Sequence[Any], rows: Sequence[Any], schema_of: SchemaOf) -> Step:
    """The find page's step: a dropdown of every setting that also takes free
    text. A picked setting, or text matching one page, opens that page's own
    step; text matching several shows a menu of those pages; none re-shows
    the form with an error; an empty submit returns to the first menu."""

    async def step(flow: Any, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        settings, _menus = await _settings(flow, pages, rows, schema_of)
        errors: dict[str, str] = {}
        if user_input is not None:
            text = str(user_input.get(FIND_FIELD) or "").strip()
            if not text:
                return await flow.async_step_init()
            if (opened := await _open(flow, settings, text)) is not None:
                return opened
            errors["base"] = _NO_MATCH
        options = [{"value": f"{s.step}/{s.key}", "label": ", ".join(p for p in (s.label, s.page, s.section) if p)}
                   for s in settings]
        return flow.async_show_form(step_id=FIND_STEP, errors=errors, data_schema=vol.Schema({
            vol.Optional(FIND_FIELD): selector.SelectSelector(selector.SelectSelectorConfig(
                options=options, custom_value=True, mode=selector.SelectSelectorMode.DROPDOWN)),
        }))

    return step


def text_step(pages: Sequence[Any], rows: Sequence[Any], schema_of: SchemaOf) -> Step:
    """The text page's step: every current setting as one block to read and
    copy. Saves nothing and offers no after-save choice; a submit returns to
    the first menu."""

    async def step(flow: Any, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        if user_input is not None:
            return await flow.async_step_init()
        settings, menus = await _settings(flow, pages, rows, schema_of)
        return flow.async_show_form(step_id=TEXT_STEP, data_schema=vol.Schema({}),
                                    description_placeholders={TEXT_PLACEHOLDER: render(settings, menus)})

    return step
