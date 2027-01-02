"""The disinfection cycle's repair notices that need none of the guard's state.

The off-step warning, the charge-limit warning, the two notices for a cycle
that was not confirmed, and the two for a switch that did not take a write. The
guard decides when; this says what.
"""
from __future__ import annotations

from dataclasses import replace
from datetime import datetime
from typing import Any, Callable, Mapping

from homeassistant.core import HomeAssistant
from homeassistant.util import dt as dt_util

from .const import (
    CREDIT_HOLD_MARGIN_K,
    DEFAULT_DHW_LEGIONELLA_TEMP,
    DEFAULT_DHW_SETPOINT,
    DHW_LEGIONELLA_BOOST_MAX_HOURS,
)
from .disinfection import DisinfectionSwitch
from .drift import utc_elapsed_seconds
from .entry_config import EntryConfig
from .issues import clear_found_switches, clear_issue, handed, keep, row, set_issue
from .pump_arbiter import cycle_write
from .thermal_model import ThermalParameters

#: How far under the disinfection temperature a tank reading still credits a
#: cycle, K: at once, or held for ``DHW_LEGIONELLA_HOLD_MINUTES`` under free
#: disinfection (#24). ``OffStepNotice`` and ``judge`` read the same margin.
CREDIT_INSTANT_MARGIN_K = 1.0


def credit_margin_k(config: Mapping[str, Any]) -> float:
    """The credit margin in force for ``config``, K (hold when free disinfection is on, else instant)."""
    return CREDIT_HOLD_MARGIN_K if EntryConfig.from_mapping(config).dhw_free_disinfection_enabled else CREDIT_INSTANT_MARGIN_K


class OffStepNotice:
    """Say so before a cycle runs when the entity's step leaves it uncreditable.

    The arbiter writes a cycle on the hot-water entity's step at or below
    ``dhw_hard_max_temp`` (``pump_arbiter.cycle_write``, its own answer); a
    write under the credit threshold in force can never complete, so the
    cycle is credited nothing and retried daily. ``dhw_legionella_off_step``
    names it with the two on-step temperatures the user can pick, in place of
    ``dhw_legionella_unreachable``, whose hardware advice does not apply to a
    rounding gap: raising this takes that one down, and the guard raises it
    not while this stands. Only a gap: the step above must be writable, inside
    the entity's range (else its maximum binds and ``above_c`` is the write
    itself) and at or under the hard maximum a cycle at that step would hold
    (``dhw_hard_max_temp``; else, as for a 75 stored before the service
    stopped at the 70 °C cap, the cap is the shortfall). Otherwise no step is the remedy and the
    unreachable notice's advice stands. Not persistent:
    derived from configuration, and re-raised on the next cycle while it
    stands.
    """

    def __init__(self, hass: HomeAssistant, entry_id: str | None = None) -> None:
        self.hass = hass
        self.entry_id = entry_id
        #: (disinfection temp, write, step, below, above) as last raised, or None.
        self.signature: tuple[float, ...] | None = None

    def check(self, params: ThermalParameters, config: dict[str, Any]) -> None:
        """Raise, rewrite or clear the notice for the parameters in force."""
        target = float(params.dhw_legionella_temp)
        cycle = params.legionella_cycle_active
        write = cycle_write(self.hass, config, params) if cycle else None
        margin = credit_margin_k(config)
        signature = None
        if write is not None and write.written_c < target - margin and write.written_c < write.above_c <= (
            replace(params, dhw_legionella_temp=write.above_c).dhw_hard_max_temp
        ):
            signature = (target, write.written_c, write.step, write.below_c, write.above_c)
        if signature == self.signature:
            return
        self.signature = signature
        if signature is None:
            clear_issue(self.hass, "dhw_legionella_off_step", self.entry_id)
            return
        clear_issue(self.hass, "dhw_legionella_unreachable", self.entry_id)
        target, written, step, below, above = signature
        set_issue(
            self.hass,
            "dhw_legionella_off_step",
            True,
            placeholders={
                "legionella_temp": f"{target:g}",
                "written": f"{written:g}",
                "step": f"{step:g}",
                "below": f"{below:g}",
                "above": f"{above:g}",
            },
            entry_id=self.entry_id,
        )


def ceiling(
    hass: HomeAssistant,
    entry_id: str,
    params: ThermalParameters,
    raised: tuple[float, float, float] | None,
) -> tuple[float, float, float] | None:
    """Say so when disinfection takes the tank above the charge limit.

    A warning, not a block. Since v5.1.10 the charge limit really is the
    highest temperature the plan charges to, and the disinfection
    temperature applies only during a cycle — so a 52/60 pair is a valid
    configuration with a consequence: once an interval the tank goes 8 °C
    above the limit. Judged from the parameters actually in force, which
    is what makes it cover the ``set_thermal_parameters`` service as well
    as the two config-flow pages; the flow's own validator warns at save
    time, but a service call never touches a form.

    ``raised`` is the signature last raised for; the one now in force is returned.
    """
    legionella = float(params.dhw_legionella_temp)
    setpoint = float(params.dhw_setpoint)
    # The stock pair (both DEFAULT_*) says nothing: a card on it sat on
    # every fresh install. A pair the user edited to differ still does.
    stock = (
        legionella == float(DEFAULT_DHW_LEGIONELLA_TEMP)
        and setpoint == float(DEFAULT_DHW_SETPOINT)
    )
    active = (
        params.legionella_cycle_active
        and legionella > setpoint
        and not stock
    )
    signature = (
        (
            round(legionella, 1),
            round(setpoint, 1),
            round(float(params.dhw_legionella_interval_days), 1),
        )
        if active
        else None
    )
    if signature == raised:
        return signature
    legionella, setpoint, interval = signature or (0.0, 0.0, 0.0)
    # Not persistent: it is derived from configuration, so it is
    # re-raised on the next cycle for as long as the pair stands.
    set_issue(
        hass,
        "dhw_legionella_above_setpoint",
        signature is not None,
        placeholders={
            "legionella_temp": f"{legionella:.0f}",
            "setpoint": f"{setpoint:.0f}",
            "interval_days": f"{interval:.0f}",
        },
        entry_id=entry_id,
    )
    return signature


def mark_unreachable(
    hass: HomeAssistant, entry_id: str, shown: bool,
    peak: float, target: float, cause: str, entity_id: str | None,
    started: datetime | None = None,
    max_outlet_c: float | None = None,
    store_max_c: float | None = None,
) -> None:
    """Tell the user the disinfection cycle is not reaching temperature.

    Silent failure is the worst outcome available here: the user believes
    the tank is being disinfected weekly and it is not. Persistent, because
    the fact survives a restart in the store; not ``shown`` under ``off_step``.
    """
    # A stalled cycle's notice names how long this cycle ran, the bound one the bound.
    hours = DHW_LEGIONELLA_BOOST_MAX_HOURS
    if cause == "stopped" and started is not None:
        hours = round(utc_elapsed_seconds(dt_util.now(), started) / 3600.0, 1)
    placeholders = {
        "reached": f"{peak:.1f}",
        "target": f"{target:.0f}",
        "hours": f"{hours:g}",
        "entity_id": str(entity_id),
    }
    if cause == "max_outlet" and max_outlet_c is not None:
        placeholders["max_outlet"] = f"{max_outlet_c:g}"
    elif cause == "store_max" and store_max_c is not None:
        placeholders["store_max"] = f"{store_max_c:g}"
    set_issue(
        hass,
        "dhw_legionella_unreachable",
        shown,
        persistent=True,
        translation_key="dhw_legionella_unreachable" + ("" if cause == "unshown" else f"_{cause}"),
        placeholders=placeholders,
        entry_id=entry_id,
    )


def reverted(
    hass: HomeAssistant, entry_id: str, switch: DisinfectionSwitch, raised: bool, ahead: Callable[[], bool]
) -> bool:
    """Say so once the pump reverted the ON or refused the bound's last write.

    Cleared when an ON holds, when control stops or no cycle is ``ahead``;
    ``raised`` is the state last said, the one now said is returned.
    """
    refused = switch.controlling and switch.unhonoured
    if switch.controlling and not refused and switch.memo is not True and ahead():
        return raised or keep(hass, "dhw_disinfection_reverted", entry_id, switch.entity_id)  # no ON has held or failed yet
    if refused == raised:
        return raised
    set_issue(
        hass,
        "dhw_disinfection_reverted",
        refused,
        placeholders={"entity_id": str(switch.entity_id)},
        entry_id=entry_id,
    )
    return refused


def write_failed(
    hass: HomeAssistant, entry_id: str, switch: DisinfectionSwitch, raised: bool, ahead: Callable[[], bool]
) -> bool:
    """Say that a write to the switch raised; returns whether it stands.

    A load that has sent none keeps what the load before said while a cycle is
    ``ahead`` under control: an ON is sent in a boost alone.
    """
    if switch.failed is None and switch.controlling and ahead():
        return raised or keep(hass, "dhw_disinfection_write_failed", entry_id, switch.entity_id)
    if bool(switch.failed) == raised:
        return raised
    # Not persistent: the write is retried every cycle, and the notice
    # goes with the first one that lands.
    set_issue(
        hass,
        "dhw_disinfection_write_failed",
        bool(switch.failed),
        placeholders={"entity_id": str(switch.failed_entity)},
        entry_id=entry_id,
    )
    return bool(switch.failed)


def unverified(hass: HomeAssistant, entry_id: str, target: float) -> None:
    """Say that the cycle was commanded but nothing confirmed it ran.

    Only a tank temperature says whether the pump obeyed the plan.
    Persistent, because the fact survives a restart.
    """
    set_issue(
        hass,
        "dhw_legionella_unverified",
        True,
        persistent=True,
        placeholders={"target": f"{target:.0f}"},
        entry_id=entry_id,
    )


def judge_handed(hass: HomeAssistant, entry_id: str, lost: list[str], probe: bool, attempted: bool) -> None:
    """Take down what an update gave this entry of another's (``issues.adopt``), its own record once read.

    ``unverified`` is said only without a tank sensor and ``unreachable`` only with one, each of a booked
    attempt, but for a cycle that was cut off (``_moved``): that one goes with this entry's next good cycle.
    """
    clear_found_switches(hass, entry_id, lost)
    cut = getattr(row(hass, "dhw_legionella_unreachable", entry_id), "translation_key", None) == "dhw_legionella_unreachable_moved"
    for issue_id, mine in (("dhw_legionella_unverified", attempted and not probe),
                           ("dhw_legionella_unreachable", probe and (attempted or cut))):
        if not mine and handed(hass, issue_id, entry_id):
            clear_issue(hass, issue_id, entry_id)
