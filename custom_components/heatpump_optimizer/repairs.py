"""Fix flows for set-point consistency issues (#408).

Home Assistant loads this module dynamically when the user clicks Fix, so a
test must ``import repairs`` or the file is an orphan and forces MODE: FULL.
``async_create_fix_flow`` is that convention.
"""
from __future__ import annotations

from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from homeassistant.components.repairs import RepairsFlowResult

    from .coordinator import HeatPumpOptimizerConfigEntry

from homeassistant.components.repairs import ConfirmRepairFlow, RepairsFlow
from homeassistant.core import HomeAssistant
from homeassistant.helpers import selector

from . import scenario_offer
from .const import (
    COMBI_CHARGE_BELOW_UNIFORM,
    COMBI_STORE_LAYERED,
    COMBI_STORE_MODES,
    COMBI_STORE_UNIFORM,
    CONF_COMBI_CHARGE_BELOW,
    CONF_COMBI_STORE,
    CONF_SCENARIO_CURRENCY_FACTOR,
    CONF_SCENARIO_ENTITY,
    CONF_SCENARIO_SAVINGS_ENABLED,
    CONF_SCENARIO_SOURCE,
    DEFAULT_SCENARIO_CURRENCY_FACTOR,
    ISSUE_COMBI_STORE_LAYERED,
    SCENARIO_SOURCE_EXTERNAL,
    finite_float,
)
from .currency import adopted_currency, figure_currency
from .inputs import SETPOINT_SERVICES, write_setpoint
from .issues import clear_issue, notice_id
from .price_model import price_feed
from .schema_lib import vol
from .setpoint_check import ISSUE_DHW


def _raised_for(data: dict[str, str | int | float | None] | None) -> str | None:
    """The entry a fixable notice was raised for (``issues.set_issue``), ``None`` for one of the domain's."""
    entry_id = (data or {}).get("entry_id")
    return None if entry_id is None else str(entry_id)


class DhwSetpointRepairFlow(RepairsFlow):
    """Write the configured DHW floor to the pump's set-point entity."""

    async def async_step_init(
        self, user_input: dict[str, Any] | None = None
    ) -> RepairsFlowResult:
        return await self.async_step_confirm(user_input)

    async def async_step_confirm(
        self, user_input: dict[str, Any] | None = None
    ) -> RepairsFlowResult:
        data = self.data or {}
        target = data.get("target")
        told = {"entity": str(data.get("entity_id") or ""), "target": f"{float(target):.4g}" if target is not None else ""}
        if user_input is None:
            return self.async_show_form(step_id="confirm", description_placeholders=told)
        entity_id = data.get("entity_id")
        # ``value`` is the target in the entity's own unit (#1513); a notice
        # raised before it existed carries only the degC ``target``.
        value = data.get("value", target)
        if value is not None and str(entity_id).split(".", 1)[0] in SETPOINT_SERVICES \
                and not await write_setpoint(self.hass, str(entity_id), float(value)):
            return self.async_abort(reason="not_written", description_placeholders=told)  # the notice stays (D1-s3-03)
        clear_issue(self.hass, ISSUE_DHW, _raised_for(data))
        return self.async_create_entry(data={})


class ScenarioExternalOfferRepairFlow(RepairsFlow):
    """Connect or decline optional external scenario source ``ha-nuclear-whatif``."""

    async def async_step_init(
        self, user_input: dict[str, Any] | None = None
    ) -> RepairsFlowResult:
        return await self.async_step_confirm(user_input)

    async def _apply_connect(
        self, entry: HeatPumpOptimizerConfigEntry, user_input: dict[str, Any], feed_cur: str
    ) -> dict[str, str]:
        entity_id = user_input.get(CONF_SCENARIO_ENTITY)
        factor = finite_float(user_input.get(CONF_SCENARIO_CURRENCY_FACTOR))
        if factor is None or not (0.001 <= factor <= 1000.0):
            return {CONF_SCENARIO_CURRENCY_FACTOR: "scenario_invalid_number"}
        errors: dict[str, str] = scenario_offer.validate_entity_selection(
            self.hass, entity_id, SCENARIO_SOURCE_EXTERNAL, feed_cur, factor
        )
        if errors:
            return errors
        if entry is not None:
            await _save_and_reload(self.hass, entry, {
                CONF_SCENARIO_SAVINGS_ENABLED: True,
                CONF_SCENARIO_SOURCE: SCENARIO_SOURCE_EXTERNAL,
                CONF_SCENARIO_ENTITY: entity_id,
                CONF_SCENARIO_CURRENCY_FACTOR: float(factor),
            })
        await scenario_offer.async_mark_accepted(self.hass, connect=True)
        clear_issue(self.hass, scenario_offer.ISSUE_EXTERNAL_OFFER)
        return {}

    def _offer_schema(self, user_input: dict[str, Any] | None) -> vol.Schema:
        cands = scenario_offer.candidate_external_entities(self.hass)
        given = user_input if isinstance(user_input, dict) else {}
        default_ent = given.get(CONF_SCENARIO_ENTITY) or (cands[0] if cands else None)
        default_factor = given.get(CONF_SCENARIO_CURRENCY_FACTOR, DEFAULT_SCENARIO_CURRENCY_FACTOR)
        return vol.Schema(
            {
                vol.Required("offer_action", default=given.get("offer_action", "connect")): selector.SelectSelector(
                    selector.SelectSelectorConfig(
                        options=["connect", "decline"],
                        mode=selector.SelectSelectorMode.DROPDOWN,
                        translation_key="scenario_offer_action",
                    )
                ),
                vol.Optional(
                    CONF_SCENARIO_ENTITY,
                    description={"suggested_value": default_ent} if default_ent else None,
                ): scenario_offer.entity_selector(self.hass, {CONF_SCENARIO_SOURCE: SCENARIO_SOURCE_EXTERNAL}),
                vol.Optional(CONF_SCENARIO_CURRENCY_FACTOR, default=default_factor): scenario_offer.currency_factor_selector(),
            }
        )

    async def async_step_confirm(
        self, user_input: dict[str, Any] | None = None
    ) -> RepairsFlowResult:
        entry = scenario_offer.target_hpo_entry(self.hass, self.data)
        merged = (
            {**(getattr(entry, "data", {}) or {}), **(getattr(entry, "options", {}) or {})}
            if entry is not None
            else {}
        )
        feed_cur = figure_currency(self.hass, price_feed(merged), adopted_currency(entry))
        errors: dict[str, str] = {}

        if user_input is not None:
            if str(user_input.get("offer_action") or "connect") == "decline":
                await scenario_offer.async_mark_declined(self.hass, connect=True)
                clear_issue(self.hass, scenario_offer.ISSUE_EXTERNAL_OFFER)
                return self.async_create_entry(data={})
            errors = await self._apply_connect(entry, user_input, feed_cur)
            if not errors:
                return self.async_create_entry(data={})

        return self.async_show_form(
            step_id="confirm",
            data_schema=self._offer_schema(user_input),
            errors=errors,
            description_placeholders={"currency": feed_cur},
        )


async def _save_and_reload(
    hass: HomeAssistant, entry: HeatPumpOptimizerConfigEntry, updates: dict[str, Any]
) -> None:
    """Merge ``updates`` into ``entry.options`` and reload the config entry."""
    new_opts = {**(getattr(entry, "options", {}) or {}), **updates}
    hass.config_entries.async_update_entry(entry, options=new_opts)
    await hass.config_entries.async_reload(entry.entry_id)


class CombiStoreRepairFlow(RepairsFlow):
    """Ask the owner of a migrated combi store whether its top is clearly warmer than its bottom."""

    async def async_step_init(
        self, user_input: dict[str, Any] | None = None
    ) -> RepairsFlowResult:
        return await self.async_step_confirm(user_input)

    async def async_step_confirm(
        self, user_input: dict[str, Any] | None = None
    ) -> RepairsFlowResult:
        entry = scenario_offer.target_hpo_entry(self.hass, self.data)
        errors: dict[str, str] = {}
        if user_input is not None:
            choice = user_input.get(CONF_COMBI_STORE)
            if choice not in COMBI_STORE_MODES:
                errors[CONF_COMBI_STORE] = "combi_store_invalid"
            else:
                charge_below = COMBI_CHARGE_BELOW_UNIFORM if choice == COMBI_STORE_UNIFORM else 0.0
                if entry is not None:
                    await _save_and_reload(self.hass, entry, {
                        CONF_COMBI_STORE: choice,
                        CONF_COMBI_CHARGE_BELOW: charge_below,
                    })
                clear_issue(self.hass, ISSUE_COMBI_STORE_LAYERED, entry.entry_id if entry is not None else None)
                return self.async_create_entry(data={})
        default = (user_input or {}).get(CONF_COMBI_STORE, COMBI_STORE_LAYERED)
        return self.async_show_form(
            step_id="confirm",
            data_schema=vol.Schema(
                {
                    vol.Required(CONF_COMBI_STORE, default=default): selector.SelectSelector(
                        selector.SelectSelectorConfig(
                            options=list(COMBI_STORE_MODES),
                            mode=selector.SelectSelectorMode.DROPDOWN,
                            translation_key="combi_store_answer",
                        )
                    ),
                }
            ),
            errors=errors,
        )


async def async_create_fix_flow(
    hass: HomeAssistant,
    issue_id: str,
    data: dict[str, str | int | float | None] | None,
) -> RepairsFlow:
    entry_id = _raised_for(data)
    if issue_id == notice_id(ISSUE_DHW, entry_id):
        return DhwSetpointRepairFlow()
    if issue_id == notice_id(ISSUE_COMBI_STORE_LAYERED, entry_id):
        return CombiStoreRepairFlow()
    if issue_id == scenario_offer.ISSUE_EXTERNAL_OFFER:
        return ScenarioExternalOfferRepairFlow()
    return ConfirmRepairFlow()
