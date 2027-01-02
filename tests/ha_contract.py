#!/usr/bin/env python3
"""What ``tests/hastub`` owes Home Assistant, stated so both can be measured (#536).

    PYTHONPATH=tests/hastub python tests/ha_contract.py     # provider: stub
    python tests/ha_contract.py                             # provider: real

Every lane in ``tests/`` runs with ``PYTHONPATH=tests/hastub``, so a green test
proves the code works against *the stub's* behaviour. Four divergences were
found the expensive way -- one per seat, after the fact -- and the pattern each
time was that the stub was written from what the code under test needed, which
is exactly the shape that agrees with a wrong implementation.

THE ONE IDEA HERE: this file imports ``homeassistant`` the ordinary way and
never says which one it wants. The gate runs it with the stub on the path; the
real-Home-Assistant lane (``nightly_ha.py``, #521) runs the SAME FILE inside
the container where the genuine package is installed. So a contract is not a
transcription somebody has to keep true -- it is executed against upstream, and
a contract that misreads upstream turns that lane red.

Three products, and they fail for different reasons:

* **CONTRACTS** -- executable behaviour, each citing the upstream source it was
  read from. ``expect="both"`` must hold for the stub and for real Home
  Assistant. ``expect="real"`` states upstream behaviour the stub does NOT
  have: it must FAIL against the stub (reported ``xfail``) and PASS against
  real Home Assistant. An ``expect="real"`` contract that starts passing
  against the stub FAILS -- the divergence was repaired and its inventory entry
  is now a lie.
* **PROBES** -- values read out of whichever provider is loaded, compared
  ACROSS the two runs by ``--compare``. This is what ``tests/entities.py``'s
  hand-transcribed ``_REAL_HA_PLATFORMS`` frozenset wanted to be: a member the
  stub invented is caught by measuring the real enum, not by remembering it.
* **INVENTORY** -- every module-level public name the stub declares, with a
  disposition. A new stub symbol with no disposition fails the completeness
  check. That is the part that is not one more repaired symbol: a convenience
  shape can no longer be added silently.

WHAT THIS DOES NOT COVER, said plainly because a check that cannot fail is
worse than none:

* **A behaviour nobody wrote a contract for.** Completeness forces a
  *disposition*, never a correct contract. ``HOLDER`` is a claim this file
  takes on trust.
* **A symbol upstream has that the stub does not model at all.** Nothing
  imports it, so nothing misses it. That is the #516/#568 ``section`` class and
  it is a design gap, not a fidelity gap -- ``--compare`` prints the unmodelled
  public names of every module the stub touches so it is at least visible.
* **Anything needing a running ``hass``** -- the issue registry, the store,
  entity registration. Contracts here construct nothing bigger than an object.
  The store's decode is the exception: the probe ``_p_store_decode`` reads
  upstream's decoder, so ``--compare`` measures the stub's against it.
* **Timing.** The real half is nightly and needs Docker, so a contract that is
  wrong about upstream is caught within a day, not on the pull request.
"""
from __future__ import annotations

import argparse
import ast
import itertools
import json
import sys
from pathlib import Path

# Upstream is read at the floor ``hacs.json`` declares, never at "latest": a
# contract written from a newer release would refuse the oldest install this
# integration claims to support.
UPSTREAM = "2025.6.0"

# Contracts that state FLOOR behaviour Home Assistant has since changed, keyed
# by (symbol, contract name) and citing the change. The nightly lane runs two
# images -- the floor and current stable -- and each entry passed at 2025.2.0
# and failed at stable on the run that discovered it.
#
# The discipline is the same as expect="real", one axis over: against a real
# provider NEWER than the floor, a contract listed here MUST fail, and one that
# starts passing again fails the check instead. So this cannot become a
# suppression switch -- a drift that is reverted upstream, or a record that was
# wrong, reddens the lane. A contract NOT listed here that fails at any version
# is an ordinary failure.
#
# `hacs.json` declares 2025.6.0, so the floor is what the stub owes and what
# these contracts are written from. #590 holds the drift itself, including the
# measured finding that NEITHER change reaches this integration today: every
# numeric field goes through config_flow._number, which always passes both
# bounds AND an explicit mode, and nothing marks a schema key advanced. The
# convention is pinned by tests/config_flow_steps.py (whose recorded closure
# includes config_flow.py). This file must not open that module: doing so
# would under-scope the recorded table.
UPSTREAM_DRIFT = {
    (
        "homeassistant.helpers.selector.NumberSelector",
        "mode defaults to slider, so an unbounded selector is refused",
    ): "validate_slider now INFERS the mode -- `data['mode'] = 'slider' if "
       "has_min_max else 'box'` -- and CONF_MODE lost its slider default, so an "
       "unbounded selector is silently a box instead of an error",
    (
        "homeassistant.helpers.selector.NumberSelector",
        "a slider missing either bound is refused",
    ): "same change: the refusal survives only when mode is given explicitly as "
       "slider, which the config flow does not do",
    (
        "homeassistant.config_entries.ConfigFlow",
        "an advanced marker is dropped unless the flow shows advanced options",
    ): "the `# Exclude advanced field` branch is GONE from "
       "add_suggested_values_to_schema, which now walks nested sections instead; "
       "an advanced marker is no longer dropped",
    (
        "homeassistant.helpers.update_coordinator.DataUpdateCoordinator",
        "a NotImplementedError from the update method escapes the refresh, recorded as last_exception",
    ): "2026.1 added `self.last_update_success = False` to the except "
       "NotImplementedError arm before the re-raise, so a programming error "
       "now also latches the coordinator failed; at the floor the arm "
       "re-raised with last_update_success still True. The change reaches no "
       "production path: this integration overrides _async_update_data "
       "(coordinator.py), and the arm fires only for a coordinator that does "
       "not. Found by the 09-14 nightly after #1002 made the contract "
       "runnable past the floor again (#1009)",
}


# Stub members upstream added AFTER the floor, keyed by (probe, member) and
# naming the first release that carries the member. The stub models them
# because production reads them through ``getattr`` with a floor fallback
# (``sensor._TEMPERATURE_DELTA``), and the suite must drive the branch a
# current core takes. Same discipline as UPSTREAM_DRIFT, one axis over. At a
# real provider OLDER than the release the member must be ABSENT upstream,
# and one present there fails as a stale record; at or past the release it
# is compared like any other member. So an entry excuses one member at the
# floor and nothing anywhere else.
STUB_SINCE = {
    ("components.sensor.SensorDeviceClass", "TEMPERATURE_DELTA"): "2025.11.0",
    ("components.sensor.DEVICE_CLASS_STATE_CLASSES", "temperature_delta"): "2025.11.0",
}


# ---------------------------------------------------------------------------
# reporting
# ---------------------------------------------------------------------------
# Deliberately not ``harness.Results``: the container half mounts this file and
# nothing else from tests/, so an import of a sibling would make the real
# provider unrunnable -- which is the half that makes the contracts honest.


class Report:
    def __init__(self, title: str) -> None:
        self.title = title
        self.failures = 0
        self.checks = 0
        print(f"\n=== {title} ===")

    @classmethod
    def quiet(cls) -> "Report":
        """A report that counts and prints nothing: a nested compare's sink."""
        report = cls.__new__(cls)
        report.title, report.failures, report.checks = "", 0, 0
        report.print = lambda *_args: None
        return report

    def _say(self, line: str) -> None:
        getattr(self, "print", print)(line)

    def section(self, name: str) -> None:
        self._say(f"\n-- {name}")

    def check(self, name: str, ok: object, detail: str = "") -> bool:
        self.checks += 1
        if ok:
            self._say(f"  ok   {name}")
        else:
            self.failures += 1
            self._say(f"  FAIL {name}" + (f"  [{detail}]" if detail else ""))
        return bool(ok)

    def note(self, name: str, detail: str = "") -> None:
        self._say(f"  ..   {name}" + (f"  [{detail}]" if detail else ""))

    def close(self, label: str) -> int:
        if self.failures:
            print(f"\n{self.failures} of {self.checks} {label} FAILED")
            return 1
        print(f"\nALL {self.checks} {label} PASSED")
        return 0


# ---------------------------------------------------------------------------
# dispositions
# ---------------------------------------------------------------------------

FAITHFUL = "faithful"      # reproduces upstream; needs >=1 expect="both" contract
DIVERGENT = "divergent"    # measured mismatch; needs >=1 expect="real" contract
UNVERIFIED = "unverified"  # behaviour pinned against the stub only; needs >=1 expect="stub"
SIMPLIFIED = "simplified"  # does less than upstream, deliberately; states what is absent
HOLDER = "holder"          # pure data, makes no decision; no contract owed

# UNVERIFIED is the honest name for the issue's third category -- "a convenience
# shape nobody ever checked against upstream". It is not a slur on the symbol:
# it says the fidelity claim cannot be EXECUTED here, because upstream's version
# needs a running hass and the contracts in this file construct nothing bigger
# than an object. The stub contract still pins it against regression; what it
# does not do is prove it matches Home Assistant. Promoting one to FAITHFUL
# means finding a way to run it in the container, not deciding it looks right.

DISPOSITIONS = (FAITHFUL, DIVERGENT, UNVERIFIED, SIMPLIFIED, HOLDER)


class Entry:
    """One stub symbol's disposition.

    ``absent`` is the teeth on a SIMPLIFIED entry: it names the members whose
    absence IS the declared divergence, and they are asserted still absent. A
    declaration that the stub does less than upstream is a claim, and a claim
    that nothing checks rots the moment somebody improves the stub without
    reading this file -- which is how the four measured divergences got in.
    """

    def __init__(self, disposition: str, why: str, *, absent: tuple = (), issue: str = "") -> None:
        self.disposition = disposition
        self.why = why
        self.absent = absent
        self.issue = issue


def F(why: str) -> Entry:
    return Entry(FAITHFUL, why)


def D(why: str, issue: str) -> Entry:
    return Entry(DIVERGENT, why, issue=issue)


def U(why: str) -> Entry:
    return Entry(UNVERIFIED, why)


def S(why: str, *, absent: tuple = ()) -> Entry:
    return Entry(SIMPLIFIED, why, absent=absent)


def H(why: str) -> Entry:
    return Entry(HOLDER, why)


# ---------------------------------------------------------------------------
# the inventory
# ---------------------------------------------------------------------------
# Keyed by the fully qualified name of a MODULE-LEVEL public symbol. Class
# members are deliberately not enumerated: a per-attribute inventory would fail
# on every ``_attr_*`` a platform base gains, and the completeness check would
# become something to route around rather than to satisfy.

INVENTORY: dict[str, Entry] = {
    # -- components.ai_task -------------------------------------------------
    "homeassistant.components.ai_task.DOMAIN": F(
        "the string upstream's ai_task/const.py declares; the module is absent "
        "at the floor, so the contract states that absence there instead"
    ),
    "homeassistant.components.ai_task.SERVICE_GENERATE_DATA": F(
        "the string upstream's ai_task/const.py declares; absent at the floor"
    ),
    "homeassistant.components.ai_task.AITaskEntityFeature": F(
        "the four IntFlag members upstream's ai_task/const.py declares; the "
        "integration reads only GENERATE_DATA, as the literal "
        "AI_TASK_FEATURE_GENERATE_DATA, because the module is absent at the floor"
    ),
    "homeassistant.components.ai_task.GENERATE_DATA_SCHEMA": U(
        "the six keys of upstream's generate_data schema (ai_task/services.py); "
        "the stub's structure value is a plain dict, so upstream's per-field "
        "selector validation is covered by the real-only selector contracts"
    ),
    "homeassistant.components.ai_task.async_setup_stub": H(
        "a test-facing setup with no upstream counterpart: registers "
        "generate_data and publishes the entities' states"
    ),
    # -- components.binary_sensor ------------------------------------------
    "homeassistant.components.binary_sensor.BinarySensorDeviceClass": H(
        "string constants; every member is probed against the real enum"
    ),
    "homeassistant.components.binary_sensor.BinarySensorEntity": H(
        "attribute defaults only, plus the device_class pass-through and the "
        "helpers Entity base whose entity_category reads (#947)"
    ),
    # -- components.button --------------------------------------------------
    "homeassistant.components.button.ButtonEntity": S(
        "async_press raises NotImplementedError as upstream does; nothing else "
        "of the real base is modelled beyond the helpers Entity base it now "
        "inherits, whose entity_category reads (#947), and whose empty "
        "async_added_to_hass stands for upstream's, which restores the last press",
        absent=("async_press_action",),
    ),
    # -- components.climate -------------------------------------------------
    "homeassistant.components.climate.ClimateEntityFeature": H("integer flags, probed"),
    "homeassistant.components.climate.HVACMode": H("string constants, probed"),
    "homeassistant.components.climate.HVACAction": H("string constants, probed"),
    "homeassistant.components.climate.ClimateEntity": H(
        "attribute defaults only; inherits helpers Entity so entity_category "
        "reads (#947)"
    ),
    # -- components.datetime ------------------------------------------------
    "homeassistant.components.datetime.DateTimeEntity": H(
        "attribute defaults only; inherits helpers Entity so entity_category "
        "reads (#947)"
    ),
    # -- components.diagnostics ---------------------------------------------
    "homeassistant.components.diagnostics.REDACTED": H("a constant, probed for equality"),
    "homeassistant.components.diagnostics.async_redact_data": F(
        "the proven case (#509/#535): upstream skips None and the empty string "
        "BEFORE redacting, and a fix that missed it returned None on every real "
        "install while every check stayed green"
    ),
    # -- components.mqtt ----------------------------------------------------
    "homeassistant.components.mqtt.async_publish": S(
        "accepts and discards; the integration's two ECL110 topics are observed "
        "through the coordinator, never through a broker"
    ),
    "homeassistant.components.mqtt.async_subscribe": S(
        "accepts and discards; nothing here subscribes"
    ),
    # -- components.recorder ------------------------------------------------
    "homeassistant.components.recorder.DATA_INSTANCE": H(
        "the hass.data key upstream's get_instance reads (recorder/util.py)"
    ),
    "homeassistant.components.recorder.Recorder": S(
        "the two members the debug bundle's replay half reads: the schema "
        "version, and async_add_executor_job, run inline where upstream runs "
        "it in the recorder's database executor (#2271)",
        absent=("engine", "async_db_ready", "async_block_till_done"),
    ),
    "homeassistant.components.recorder.get_instance": U(
        "hass.data[DATA_INSTANCE], a KeyError when no recorder is set up, as "
        "upstream's recorder/util.py; the nightly container loads no recorder, "
        "so the real one is never compared"
    ),
    "homeassistant.components.recorder.install": H(
        "a test-facing setup with no upstream counterpart: the instance on "
        "hass.data and 'recorder' in hass.config.components"
    ),
    "homeassistant.components.recorder.history.record": H(
        "a test-facing writer with no upstream counterpart: the states "
        "get_significant_states then reads"
    ),
    "homeassistant.components.recorder.history.get_significant_states": U(
        "every state updated inside (start, end) and, with "
        "include_start_time_state, the last one before start, stamped at "
        "start: the window rule read at the floor's history/modern.py. "
        "Upstream's database read, its significance rule and its minimal and "
        "compressed shapes are not modelled (#2271)"
    ),
    "homeassistant.components.recorder.history.state_changes_during_period": U(
        "the rows inside (start, end) that changed the state, with the "
        "last_reported get_significant_states leaves out, in the one form "
        "setup_history asks; any other form is refused, not modelled"
    ),
    "homeassistant.components.recorder.statistics.BaseStatisticsRow": H(
        "TypedDict base with start: float"
    ),
    "homeassistant.components.recorder.statistics.StatisticsRow": H(
        "TypedDict row returned by statistics_during_period"
    ),
    "homeassistant.components.recorder.statistics.record_statistics": H(
        "a test-facing writer with no upstream counterpart: the LTS rows and "
        "metadata get_metadata and statistics_during_period read"
    ),
    "homeassistant.components.recorder.statistics.get_metadata": U(
        "dict[str, tuple[int, StatisticMetaData]] filtered by statistic_ids, "
        "statistic_type and statistic_source; upstream reads the SQL metadata table"
    ),
    "homeassistant.components.recorder.statistics.statistics_during_period": U(
        "7-arg signature matching HA 2025.6.0 returning StatisticsRow dicts "
        "inside [start_time, end_time) with requested types and unit conversions"
    ),
    # -- components.repairs -------------------------------------------------
    "homeassistant.components.repairs.RepairsFlow": H(
        "the three result builders return their kwargs; no flow manager exists here"
    ),
    "homeassistant.components.repairs.ConfirmRepairFlow": U(
        "upstream's confirm-only flow. UNVERIFIABLE here, and DIVERGENT in one "
        "place -- both measured by the nightly lane's first run of this file. "
        "upstream's async_step_confirm reads the issue registry off self.hass "
        "(`ir.async_get(self.hass)`) to fetch the issue's translation "
        "placeholders, so the form path cannot run without a booted hass -- it "
        "raised AttributeError against the real package. And upstream's "
        "async_step_init calls `await self.async_step_confirm()` with NO "
        "argument, discarding user_input so the confirm form always shows once; "
        "the stub forwards it, so async_step_init({}) creates an entry here and "
        "shows a form on a real install. Production repairs.py returns a "
        "ConfirmRepairFlow, so this is reachable. Recorded on #577"
    ),
    # -- components.sensor --------------------------------------------------
    "homeassistant.components.sensor.SensorDeviceClass": H("string constants, probed"),
    "homeassistant.components.sensor.SensorStateClass": H("string constants, probed"),
    "homeassistant.components.sensor.DEVICE_CLASS_STATE_CLASSES": H(
        "a transcribed decision table; every declared pair is probed against "
        "upstream's own, which is the only thing that can keep it true"
    ),
    "homeassistant.components.sensor.SensorEntity": U(
        "the enum half of upstream's SensorEntity.state, which validates on "
        "EVERY state write. Landed by #571 while this branch was open, and the "
        "declared absence recorded here is what said so: `state`, `options` and "
        "`native_unit_of_measurement` were asserted absent, the assertion fired "
        "on the merge, and the entry was promoted. UNVERIFIED rather than "
        "FAITHFUL because upstream's `state` evaluates `unit_of_measurement` "
        "before anything else, and that property reaches the entity platform's "
        "translations and the unit registry -- it cannot run in a bare process. "
        "PROMOTION PATH: nightly_ha.py boots a real hass, so a later seat can "
        "run the hass-dependent contracts after boot rather than before it, "
        "which would promote this and the five below in one move. Upstream's "
        "numeric conversion and its state-class warning are still not modelled. "
        "device_class and state_class pass through to _attr_* as upstream's "
        "properties do (#947, expect=\"both\" contracts below); the base they "
        "sit on is helpers Entity, whose entity_category is modelled there"
    ),
    "homeassistant.components.sensor.NON_NUMERIC_DEVICE_CLASSES": H(
        "a transcribed set; every member is probed against upstream's own"
    ),
    # -- components.switch --------------------------------------------------
    "homeassistant.components.switch.SwitchEntity": H(
        "attribute defaults only; inherits helpers Entity so entity_category "
        "reads (#947)"
    ),
    # -- config_entries -----------------------------------------------------
    "homeassistant.config_entries.SOURCE_RECONFIGURE": H("a constant, probed"),
    "homeassistant.config_entries.HANDLERS": S(
        "a plain dict where upstream has a Registry; __init_subclass__ populates "
        "it the same way, and supports_reconfigure reads it",
        absent=("register",),
    ),
    "homeassistant.config_entries.ConfigEntryState": H("enum members, probed"),
    "homeassistant.config_entries.ConfigEntry": F(
        "runtime_data is an annotation, not an attribute: absent until the "
        "integration assigns it in async_setup_entry, exactly as upstream. A "
        "stub that pre-filled it would let a platform read a coordinator "
        "nobody stored"
    ),
    "homeassistant.config_entries.ConfigFlow": F(
        "add_suggested_values_to_schema drops advanced markers unless the flow "
        "shows advanced options, and copies the marker rather than mutating the "
        "flow's own schema"
    ),
    "homeassistant.config_entries.OptionsFlow": H("ConfigFlow with no additions"),
    # -- const --------------------------------------------------------------
    "homeassistant.const.Platform": H(
        "a subset of the real enum. A member the stub invents makes the suite "
        "pass on code that cannot import in Home Assistant -- DIAGNOSTICS did "
        "exactly that in v6.3.1 -- so every member is probed against upstream's"
    ),
    "homeassistant.const.CONF_NAME": H("a constant, probed"),
    "homeassistant.const.EVENT_HOMEASSISTANT_STOP": H(
        "Home Assistant's own event string, probed for equality: the worker "
        "reap listens for it (#525), and a stub that invented the value would "
        "register a listener nothing ever fires"
    ),
    "homeassistant.const.EVENT_HOMEASSISTANT_STARTED": H(
        "Home Assistant's own event string, probed for equality"
    ),
    "homeassistant.const.UnitOfSpeed": H("string constants, probed"),
    "homeassistant.const.UnitOfPower": H("string constants, probed"),
    "homeassistant.const.UnitOfEnergy": H("string constants, probed"),
    "homeassistant.const.UnitOfTemperature": H("string constants, probed"),
    "homeassistant.const.UnitOfVolume": H("string constants, probed"),
    "homeassistant.const.PERCENTAGE": H("a constant, probed"),
    "homeassistant.const.ATTR_TEMPERATURE": H("a constant, probed"),
    "homeassistant.const.ATTR_ASSUMED_STATE": H(
        "a constant, probed: inputs.ASSUMED_STATE_ATTR is held to it (block_duty), so the duty ledger "
        "reads the attribute an optimistic template select publishes (#4243)"
    ),
    # -- core ---------------------------------------------------------------
    "homeassistant.core.CoreState": H("upstream's enum members and values"),
    "homeassistant.core.Event": S(
        "the event's type and data; upstream's origin, time and context are left out",
        absent=("as_dict",),
    ),
    "homeassistant.core.HomeAssistant": S(
        "a bare marker class. Tests use harness.FakeHass, never this",
        absent=("states", "config", "bus", "async_add_executor_job"),
    ),
    "homeassistant.core.HassJob": S(
        "target and name only, what the integration's shutdown job passes",
        absent=("job_type", "cancel_on_shutdown"),
    ),
    "homeassistant.core.ServiceCall": S(
        "a bare marker class; the service tests build their own call objects",
        absent=("data", "domain", "service"),
    ),
    "homeassistant.core.SupportsResponse": H("string constants, probed"),
    "homeassistant.core.Context": S(
        "user_id, parent_id and id with upstream's constructor and equality "
        "by id; no origin_event or JSON cache, which nothing here reads",
        absent=("origin_event", "as_dict", "json_fragment"),
    ),
    "homeassistant.core.callback": F(
        "tags the decorated function with _hass_callback, as upstream does; the "
        "stub's async_track_state_change_event refuses an untagged plain function, "
        "which upstream would run in an executor thread (v6.6.12)"
    ),
    "homeassistant.core.is_callback": F(
        "checks _hass_callback is True, matching homeassistant.core.is_callback"
    ),
    # -- data_entry_flow ----------------------------------------------------
    "homeassistant.data_entry_flow.FlowResult": S(
        "``dict``. Upstream is a generic TypedDict; nothing here reads a type",
        absent=("__required_keys__",),
    ),
    # The nine DIVERGENT entries below were measured against Home Assistant
    # 2025.2.0 while this file was written, and are RECORDED rather than fixed:
    # repairing them here would have left every contract green and proved
    # nothing about whether the mechanism can fail. #577 holds their
    # disposition, and four of them have production reach through services.py's
    # call schemas.
    "homeassistant.data_entry_flow.SectionConfig": H(
        "the options mapping a section is constructed with; upstream's is a "
        "TypedDict and nothing here reads a type"
    ),
    "homeassistant.data_entry_flow.section": F(
        "the collapsible field group #516 needed and #568 added. Presentation "
        "config lives on `options`, NOT on `config` as every selector's does, "
        "and it is VALIDATED -- so `collapsed` defaults to False and an unknown "
        "key raises here exactly as on a real install"
    ),
    "homeassistant.data_entry_flow.FlowError": D(
        "upstream is FlowError(HomeAssistantError); the stub's base is "
        "Exception, so code catching HomeAssistantError catches an aborted flow "
        "on a real install and not here",
        issue="#577",
    ),
    "homeassistant.data_entry_flow.AbortFlow": F(
        "reason and description_placeholders land on the instance and the "
        "message is 'Flow aborted: <reason>', as upstream"
    ),
    # -- exceptions ---------------------------------------------------------
    "homeassistant.exceptions.HomeAssistantError": D(
        "the three translation kwargs land on the instance as upstream, but "
        "upstream ALSO sets args=(translation_key,) when a translated error is "
        "raised with no message, so str(err) is the key rather than the empty "
        "string. The stub's is empty",
        issue="#577",
    ),
    "homeassistant.exceptions.Unauthorized": F(
        "upstream's constructor: the class name as the message and the user id "
        "read off the context; the admin-gate contracts raise it"
    ),
    "homeassistant.exceptions.UnknownUser": F(
        "subclasses Unauthorized, as upstream; raised by the admin gate for a "
        "user id the auth store does not hold"
    ),
    "homeassistant.helpers.service.async_register_admin_service": F(
        "the 2025.6.0 helper's gate: an admin or a call with no user id runs "
        "the handler and returns its response; a non-admin raises Unauthorized "
        "and an unknown user UnknownUser before it runs; schema and "
        "supports_response reach the registry. Runs the handler directly, not "
        "through HassJob, which the admin-gate contracts drive in both providers"
    ),
    "homeassistant.exceptions.ServiceValidationError": F(
        "subclasses HomeAssistantError, which is what lets a caller catch the "
        "base rather than a bare ValueError"
    ),
    "homeassistant.exceptions.IntegrationError": F(
        "the shared base of the config-entry errors, carrying upstream's "
        "__str__ fallback to the cause (exceptions.py:198-203), which is "
        "what a ConfigEntryNotReady raised from a fetch failure reports"
    ),
    "homeassistant.exceptions.ConfigEntryNotReady": F(
        "carries IntegrationError -> HomeAssistantError, which is what the "
        "first refresh raises when the update fails (#924); the integration's "
        "setup documents running the entry's unload callbacks on it"
    ),
    "homeassistant.exceptions.ConfigEntryAuthFailed": F(
        "carries IntegrationError -> HomeAssistantError and the translation "
        "kwargs, which is what the Tibber reauth verdict raises through the "
        "update wrappers (D10-s1-03)"
    ),
    "homeassistant.exceptions.UnsupportedStorageVersionError": S(
        "subclasses HomeAssistantError and takes upstream's (key, found "
        "version, maximum version) arguments; the class is in HA releases "
        "after the 2025.2.0 floor, so the real-package run cannot compare it"
    ),
    # -- helpers.aiohttp_client ---------------------------------------------
    "homeassistant.helpers.aiohttp_client.async_get_clientsession": S(
        "raises rather than returning a session: no lane here may reach the "
        "network, and a stub returning a real session would let one"
    ),
    # -- helpers.config_validation ------------------------------------------
    "homeassistant.helpers.config_validation.string": D(
        "upstream raises vol.Invalid on None and on a list or dict; the stub is "
        "str(), so None becomes the string 'None'. Production validates service "
        "call data with cv.string, so an automation passing null is refused on "
        "a real install and silently coerced in every lane here",
        issue="#577",
    ),
    "homeassistant.helpers.config_validation.boolean": D(
        "upstream maps the strings 1/true/yes/on/enable and their negatives, "
        "and RAISES vol.Invalid on anything else; the stub is bool(), so "
        "boolean('false') is True and no input is ever refused. Production uses "
        "cv.boolean in three service schemas",
        issue="#577",
    ),
    "homeassistant.helpers.config_validation.entity_id": F(
        "lower-cases, then matches core's VALID_ENTITY_ID (slug domain, a dot, "
        "slug object id, no double underscore past the first character), "
        "else vol.Invalid; read at 2025.6.0 helpers/config_validation.py "
        "entity_id and core.py valid_entity_id"
    ),
    "homeassistant.helpers.config_validation.positive_int": D(
        "upstream is vol.All(vol.Coerce(int), vol.Range(min=0)); the stub is "
        "int(), which accepts a negative",
        issue="#577",
    ),
    "homeassistant.helpers.config_validation.positive_float": D(
        "upstream is vol.All(vol.Coerce(float), vol.Range(min=0)); the stub is "
        "float(), which accepts a negative",
        issue="#577",
    ),
    "homeassistant.helpers.config_validation.datetime": F(
        "a datetime as it is, text by util.dt.parse_datetime, anything else vol.Invalid; "
        "read at 2025.6.0 helpers/config_validation.py datetime"
    ),
    "homeassistant.helpers.config_validation.config_entry_only_config_schema": S(
        "returns the configuration unchanged. Upstream logs an error and raises "
        "a repair issue when YAML carries the domain key, both of which need a "
        "hass; nothing here reads YAML"
    ),
    # -- helpers.device_registry --------------------------------------------
    "homeassistant.helpers.device_registry.DeviceEntryType": H("string constant, probed"),
    "homeassistant.helpers.device_registry.DeviceEntry": S(
        "the identity and naming fields the options flow's device pre-fill "
        "reads (#1067 W1067-G7b-1). Upstream's is a frozen attrs class with "
        "two dozen more fields and computed properties; none is read here",
        absent=("area_id", "connections", "hw_version", "sw_version", "via_device_id"),
    ),
    "homeassistant.helpers.device_registry.DeviceRegistry": S(
        "a dict of entries plus a test-facing add() and upstream's "
        "async_get(device_id); upstream's creation path, its identifier and "
        "connection merging and its update/removal events are not mimicked",
        absent=("async_get_or_create", "async_update_device", "async_remove_device"),
    ),
    "homeassistant.helpers.device_registry.async_get": U(
        "one registry per hass, created on first use and stored on hass.data, "
        "exactly as the entity-registry stub does. Upstream's needs a booted "
        "hass with its registries loaded, so this pins the stub's own "
        "singleton behaviour and proves nothing about the real one"
    ),
    # -- helpers.entity -----------------------------------------------------
    "homeassistant.helpers.entity.DeviceInfo": H("a dict subclass, as upstream's TypedDict"),
    "homeassistant.helpers.entity.EntityCategory": H("string constants, probed"),
    "homeassistant.helpers.entity.Entity": S(
        "only entity_category is modelled -- the one property whose absence "
        "made every platform's public read vacuously None (#947: six of D8 "
        "round 4's instrument check classes read zero for a reason that had "
        "nothing to do with the code under test). The real base's "
        "name/available/state machinery stays unmodelled; async_write_ha_state "
        "records the is_on each write would publish instead of publishing it, "
        "async_on_remove keeps its callable on on_remove, "
        "async_added_to_hass is upstream's empty hook, and async_write_ha_state "
        "carries upstream's @callback",
        absent=("available", "name", "unique_id"),
    ),
    # -- helpers.entity_platform --------------------------------------------
    "homeassistant.helpers.entity_platform.AddEntitiesCallback": H(
        "``object``; a type alias nothing calls"
    ),
    # -- helpers.entity_registry --------------------------------------------
    "homeassistant.helpers.entity_registry.RegistryEntry": S(
        "eleven fields of the real dataclass: the four the retired-entity "
        "cleanup reads, and the seven the device pre-fill reads (#1067 "
        "W1067-G7b-1) -- device_id, platform, original_name, "
        "translation_key, device_class, original_device_class and "
        "unit_of_measurement, each defaulting to None so an entry seeded the "
        "old way is unchanged. Upstream distinguishes the user's override "
        "(device_class, unit_of_measurement) from the integration's "
        "(original_device_class, and the unit on the state); the stub holds "
        "both as plain fields and resolves neither. disabled_by (#2271), "
        "which the replay half's Tibber price-sensor choice reads, is a plain "
        "field defaulting to None, and entity_category is a plain field defaulting to None",
        absent=("capabilities",),
    ),
    "homeassistant.helpers.entity_registry.EntityRegistry": S(
        "a dict of entries plus a test-facing add(); upstream's creation path, "
        "with its unique-id collision handling, is not mimicked. "
        "async_update_entity takes disabled_by alone, and fires no registry event: "
        "upstream's enabling one schedules a reload of the entry",
        absent=("async_get_or_create",),
    ),
    "homeassistant.helpers.entity_registry.async_get": U(
        "one registry per hass, created on first use and stored on hass.data. "
        "Upstream's needs a booted hass with its registries loaded, so the "
        "contract below pins the stub's own singleton behaviour and proves "
        "nothing about the real one"
    ),
    "homeassistant.helpers.entity_registry.async_entries_for_device": U(
        "filters the registry by device_id. Upstream reads an index built at "
        "registry load and, by default, HIDES disabled entries; the stub "
        "models no disabled_by, so it accepts the flag and returns them all. "
        "A lane that needs the disabled-entity distinction must not rest on "
        "this one"
    ),
    "homeassistant.helpers.entity_registry.async_entries_for_config_entry": U(
        "filters the registry by config_entry_id. Upstream reads an index built "
        "at registry load, which no bare process here can construct"
    ),
    # -- helpers.event ------------------------------------------------------
    "homeassistant.helpers.event.async_track_time_interval": S(
        "returns an unsubscribe that does nothing; no lane has a clock to fire"
    ),
    "homeassistant.helpers.event.async_track_state_change_event": U(
        "returns an unsubscribe that actually removes the registration, so a "
        "listener leak is visible, and refuses a plain function that is not "
        "@callback, which upstream would run in an executor thread (v6.6.12). "
        "Upstream needs hass.bus and an event loop, so what is pinned is the "
        "stub's own wiring"
    ),
    "homeassistant.helpers.event.async_call_later": U(
        "records [delay, action] on hass.timers and returns a cancel that "
        "removes it, so an armed or a leaked timer is visible; nothing fires "
        "it, a test calls the action. Refuses a plain function as the state "
        "tracker does. Upstream needs an event loop, so what is pinned is the "
        "stub's own wiring"
    ),
    # -- helpers.start ------------------------------------------------------
    "homeassistant.helpers.start.async_at_started": U(
        "calls back at once where hass.state is running, else records the callback on "
        "hass.at_started for a test to fire, and returns a cancel that removes it. "
        "Upstream listens for EVENT_HOMEASSISTANT_STARTED on a live bus, so what is "
        "pinned is the stub's own wiring; tests/nightly_ha.py starts the real one"
    ),
    # -- helpers.dispatcher -------------------------------------------------
    "homeassistant.helpers.dispatcher.async_dispatcher_connect": U(
        "records the target on hass.dispatchers under its signal and returns a "
        "remove callable, twice harmless; refuses a plain function as the "
        "state tracker does. Upstream keeps the table in hass.data and needs a "
        "loop, so what is pinned is the stub's own wiring"
    ),
    "homeassistant.helpers.dispatcher.async_dispatcher_send": U(
        "runs each connected @callback target in place with the signal's "
        "arguments and schedules a coroutine target on hass.async_create_task; "
        "a signal nobody connected is a no-op. Upstream's runs the same jobs "
        "through hass.async_run_hass_job"
    ),
    # -- helpers.issue_registry ---------------------------------------------
    "homeassistant.helpers.issue_registry.IssueSeverity": H("string constants, probed"),
    "homeassistant.helpers.issue_registry.EVENT_REPAIRS_ISSUE_REGISTRY_UPDATED": H(
        "the event's name, as upstream's; the stub's registry fires none, a test calls the listener"
    ),
    "homeassistant.helpers.issue_registry.async_create_issue": U(
        "re-creating an existing (domain, issue_id) REPLACES it rather than "
        "appending, so a chatty detector shows as one issue and not a pile. "
        "Upstream's writes to a hass-backed store"
    ),
    "homeassistant.helpers.issue_registry.async_delete_issue": U(
        "removes by (domain, issue_id) and is a no-op when absent. Upstream's "
        "needs the same hass-backed store"
    ),
    "homeassistant.helpers.issue_registry.async_ignore_issue": U(
        "marks a row ignored, kept over a create of the same id and lost with a "
        "delete; an absent id raises KeyError. Upstream's needs the hass-backed store"
    ),
    "homeassistant.helpers.issue_registry.IssueRegistry": S(
        "the raised issues under upstream's key, (domain, issue_id); each value holds the "
        "recorded kwargs and the IssueEntry fields production reads",
        absent=("async_get_or_create", "async_ignore"),
    ),
    "homeassistant.helpers.issue_registry.async_get": U(
        "a view over what async_create_issue recorded on the hass; upstream's returns "
        "the hass-backed registry"
    ),
    # -- helpers.selector ---------------------------------------------------
    "homeassistant.helpers.selector.SelectSelectorConfig": H("a dict subclass"),
    "homeassistant.helpers.selector.SelectSelectorMode": H("string constants, probed"),
    "homeassistant.helpers.selector.SelectSelector": F(
        "upstream validates with vol.Schema(str) before vol.In(options), so a "
        "non-string default -- an int number of minutes against string options "
        "-- fails the moment the user leaves the field untouched. A permissive "
        "stub let exactly that reach a release"
    ),
    "homeassistant.helpers.selector.NumberSelectorConfig": H("a dict subclass"),
    "homeassistant.helpers.selector.NumberSelectorMode": H("string constants, probed"),
    "homeassistant.helpers.selector.NumberSelector": F(
        "mode defaults to slider and validate_slider then refuses a slider "
        "missing either bound, so an unbounded number field exists only in box "
        "mode; __call__ coerces to float and refuses either bound"
    ),
    "homeassistant.helpers.selector.TextSelectorConfig": H("a dict subclass"),
    "homeassistant.helpers.selector.TextSelectorType": H("string constants, probed"),
    "homeassistant.helpers.selector.TextSelector": S(
        "records its config and returns the value; upstream coerces to str and "
        "honours multiple/type",
        absent=("CONFIG_SCHEMA",),
    ),
    "homeassistant.helpers.selector.DeviceSelectorConfig": H("a dict subclass"),
    "homeassistant.helpers.selector.DeviceSelector": S(
        "records its config and returns the value; upstream validates the "
        "device id and the integration/manufacturer/model filters",
        absent=("CONFIG_SCHEMA",),
    ),
    "homeassistant.helpers.selector.EntitySelectorConfig": H("a dict subclass"),
    "homeassistant.helpers.selector.EntitySelector": S(
        "records its config and returns the value; upstream validates the "
        "entity id and the domain/device_class filters",
        absent=("CONFIG_SCHEMA",),
    ),
    "homeassistant.helpers.selector.LocationSelectorConfig": H("a dict subclass"),
    "homeassistant.helpers.selector.LocationSelector": S(
        "records its config and returns the value; upstream validates the "
        "latitude/longitude schema",
        absent=("CONFIG_SCHEMA",),
    ),
    "homeassistant.helpers.selector.BooleanSelector": S(
        "records its config and returns the value; upstream coerces with "
        "cv.boolean",
        absent=("CONFIG_SCHEMA",),
    ),
    "homeassistant.helpers.selector.TimeSelector": S(
        "records its config and returns the value; upstream validates a time",
        absent=("CONFIG_SCHEMA",),
    ),
    # -- helpers.storage ----------------------------------------------------
    "homeassistant.helpers.storage.SAVE_COUNTS": H(
        "a test-facing counter with no upstream counterpart"
    ),
    "homeassistant.helpers.storage.Store": S(
        "an honest in-memory round trip -- keyed by storage key across "
        "instances so a simulated restart loads what an earlier one saved, and "
        "serialised eagerly so a payload the real Store could not write raises "
        "here too; a load decodes with orjson's number rules and moves a "
        "refused document aside, loading None; a load at a major version "
        "newer than the code's raises UnsupportedStorageVersionError before any "
        "migration, and one older raises NotImplementedError unless the Store "
        "defines _async_migrate_func, whose result is saved back. "
        "Upstream's delayed write, minor versions and atomic replace are not "
        "modelled",
        absent=("async_delay_save", "_async_migrate_func"),
    ),
    # -- helpers.translation ------------------------------------------------
    "homeassistant.helpers.translation.async_get_translations": S(
        "returns an empty mapping; tests/entities.py reads strings.json "
        "directly rather than through the loader"
    ),
    "homeassistant.helpers.translation.async_get_cached_translations": S(
        "returns an empty mapping, as nothing is ever loaded into the stub's "
        "cache; a caller's label falls back to its key"
    ),
    # -- helpers.update_coordinator -----------------------------------------
    "homeassistant.helpers.update_coordinator.DataUpdateCoordinator": S(
        "runs the refresh chain (#924): every entry point awaits "
        "_async_update_data, UpdateFailed flips last_update_success False "
        "without escaping, a later success flips it back, listeners are "
        "fanned out through async_add_listener -- on EVERY successful "
        "refresh, because always_update is upstream's True default (:75) "
        "and the integration's coordinator constructs with no override -- "
        "and a failed first refresh raises ConfigEntryNotReady. Removing "
        "the last listener cancels the debouncer (upstream :167-172); a "
        "NotImplementedError from the update method is recorded and "
        "re-raised (:444-446), not latched as a failed fetch. A "
        "ConfigEntryAuthFailed latches the failure and starts the entry's "
        "reauth on a steady refresh (2025.2.0 :428-443; 2026.9.3 :538-554 calls "
        "async_start_reauth_if_available), and escapes the first. Still "
        "deliberately absent: the loop-driven interval scheduler (no "
        "hass.loop behind the fakes), update_method/setup_method, the "
        "manual-push setters, and the wrong-state report_usage warning "
        "first refresh logs upstream (at the 2025.2.0 floor it only warns "
        "and continues, so skipping it changes nothing)",
        absent=(
            "_schedule_refresh",
            "_handle_refresh_interval",
            "update_method",
            "setup_method",
            "async_set_updated_data",
            "async_set_update_error",
            "async_register_shutdown",
        ),
    ),
    "homeassistant.helpers.update_coordinator.REQUEST_REFRESH_DEFAULT_COOLDOWN": H(
        "the ten-second request-refresh cooldown, as upstream"
    ),
    "homeassistant.helpers.update_coordinator.Debouncer": S(
        "inlined from helpers/debounce.py (a second module would be a file "
        "the closures table does not measure): cooldown+immediate semantics "
        "as upstream -- the first call runs the function, calls inside the "
        "cooldown coalesce into one trailing run. The background flag picks the "
        "bucket through the fake hass's async_run_hass_job where it has one, "
        "inline otherwise; eager_start is not modelled",
        absent=("async_schedule_call",),
    ),
    "homeassistant.helpers.update_coordinator.UpdateFailed": F(
        "subclasses HomeAssistantError, as upstream, so the translation kwargs "
        "land on the instance (#1546)"
    ),
    "homeassistant.helpers.update_coordinator.CoordinatorEntity": F(
        "available returns the coordinator's last_update_success, which is what "
        "an entity overriding available has to AND its own condition with"
    ),
    # -- loader -------------------------------------------------------------
    "homeassistant.loader.async_get_integration": S(
        "returns None; nothing here reads a manifest through the loader"
    ),
    # -- util.dt ------------------------------------------------------------
    "homeassistant.util.dt.DEFAULT_TIME_ZONE": F(
        "UTC unless HASTUB_TZ names another zone, where upstream carries the "
        "instance's configured zone and UTC by default, never None (round-9 "
        "D1-s1-52). as_local below still treats the UTC default as identity"
    ),
    "homeassistant.util.dt.freeze": H(
        "a test-facing clock pin with no upstream counterpart; the clocks "
        "normalise what it pins, and HOOKS re-runs their contracts under it"
    ),
    "homeassistant.util.dt.now": F(
        "aware in DEFAULT_TIME_ZONE, which is UTC when none is configured, as "
        "upstream; a frozen value is normalised into it (round-9 D1-s1-52)"
    ),
    "homeassistant.util.dt.utcnow": F("returns an aware datetime in UTC, as upstream"),
    "homeassistant.util.dt.parse_datetime": F(
        "returns None rather than raising on an unparseable string, as upstream"
    ),
    "homeassistant.util.dt.as_local": D(
        "the identity when no zone is configured, where upstream always "
        "converts. Every golden fixture was recorded that way, so making it "
        "faithful shifts every one of them by the runner's UTC offset",
        issue="#577",
    ),
    "homeassistant.util.dt.as_utc": F(
        "upstream as_utc verbatim: naive is treated as UTC (replace), an "
        "aware datetime is converted. The age seams route through it so a "
        "shared ZoneInfo stops subtracting as wall clocks across a DST "
        "transition (#1299); on the default naive clock replace preserves "
        "the wall difference their direct subtraction gave"
    ),
}

# Whole upstream modules the stub does not model at all, and what covers them
# instead. Absence is not unfaithfulness -- there is nothing to be unfaithful
# about -- but it is the risk this file exists to make visible, and #525 is
# what it looks like when nobody writes it down.
UNMODELLED = {
    "homeassistant.util.loop": (
        "Home Assistant's blocking-call detector. It fires TWICE on this "
        "integration at every setup and shutdown, and both warnings tell the "
        "user to file a bug here (#525) -- invisible to every lane in tests/, "
        "found only by the first green run of the real-Home-Assistant lane. "
        "Covered by nightly_ha.py's log:no_new_blocking_call, which pins the "
        "two known offenders and fails on a third."
    ),
    "homeassistant.helpers.entity_component": (
        "the per-domain entity component. nightly_ha.py reaches it through the "
        "real package to resolve an entity object; no lane here needs one."
    ),
}


# Parameters a stub accepts and never reads, by inventory key (P11). A stub
# that takes an argument and drops it answers every caller as if the argument
# had not been passed -- the shape that let `update_interval` vanish with every
# contract green (round-9 D1-s2-71). Each drop is declared here, and a declared
# drop the stub has started reading fails too, as ``absent`` does.
DROPPED: dict[str, tuple] = {
    "homeassistant.components.mqtt.async_publish": ("a", "k"),
    "homeassistant.components.recorder.history.get_significant_states": (
        "filters", "significant_changes_only", "minimal_response", "no_attributes",
        "compressed_state_format",
    ),
    "homeassistant.components.recorder.history.state_changes_during_period": ("no_attributes",),
    "homeassistant.components.mqtt.async_subscribe": ("a", "k"),
    "homeassistant.config_entries.ConfigFlow": ("raise_on_progress", "reload_on_update"),
    "homeassistant.helpers.aiohttp_client.async_get_clientsession": ("hass", "verify_ssl"),
    "homeassistant.helpers.config_validation.config_entry_only_config_schema": ("domain",),
    "homeassistant.helpers.entity_registry.async_entries_for_device": ("include_disabled_entities",),
    "homeassistant.helpers.event.async_track_time_interval": ("a", "k"),
    "homeassistant.helpers.storage.Store": ("hass", "kwargs"),
    "homeassistant.helpers.translation.async_get_translations": (
        "hass", "language", "category", "integrations",
    ),
    "homeassistant.helpers.translation.async_get_cached_translations": (
        "hass", "language", "category", "integration",
    ),
    "homeassistant.helpers.update_coordinator.DataUpdateCoordinator": ("_ignored",),
    "homeassistant.helpers.update_coordinator.CoordinatorEntity": ("context",),
    "homeassistant.loader.async_get_integration": ("a", "k"),
}

# Test-facing hooks that change what a FAITHFUL symbol returns (P11). Every
# expect="both" contract of a fed symbol is re-run with the hook in each state
# the suite puts it in: a hook upstream does not have must not make the symbol
# return a value upstream never returns. round-9 D14-s4-02: the replay lane
# froze a fixed-offset clock where Home Assistant hands out its ZoneInfo.
def _freeze_at(value):
    def enter():
        from homeassistant.util import dt as dt_util

        dt_util.freeze(value)

    return enter


def _thaw():
    from homeassistant.util import dt as dt_util

    dt_util.freeze(None)


def _hook_states():
    from datetime import datetime, timedelta, timezone

    return [
        ("frozen naive", _freeze_at(datetime(2026, 7, 1, 12)), _thaw),
        (
            "frozen at a fixed offset",
            _freeze_at(datetime(2026, 7, 1, 12, tzinfo=timezone(timedelta(hours=1)))),
            _thaw,
        ),
    ]


HOOKS = {
    "homeassistant.util.dt.freeze": (
        ("homeassistant.util.dt.now", "homeassistant.util.dt.utcnow"),
        _hook_states,
    ),
}


# ---------------------------------------------------------------------------
# contracts
# ---------------------------------------------------------------------------

CONTRACTS: list = []


def contract(symbol: str, name: str, *, cite: str, expect: str = "both"):
    """Register one executable statement about Home Assistant's behaviour.

    ``cite`` is the upstream path the statement was read from, at UPSTREAM.
    It is prose, not a resolvable reference: this repository does not vendor
    Home Assistant, and the thing that keeps the statement true is that it is
    EXECUTED against the real package by the nightly lane, not that a path was
    written next to it.
    """

    def register(fn):
        CONTRACTS.append((symbol, name, cite, expect, fn))
        return fn

    return register


def raises(fn) -> bool:
    """Whether calling ``fn`` raises anything.

    The exception TYPE is deliberately not asserted. Upstream raises
    vol.Invalid, which is not a ValueError, and the stub raises ValueError; a
    contract pinning either would fail against one provider for a reason no
    production path depends on -- nothing in this integration catches a
    selector's refusal by type. What both must agree on is that the value is
    refused at all.
    """
    try:
        fn()
    except Exception:  # noqa: BLE001 - the point is that anything counts
        return True
    return False


# -- components.diagnostics.async_redact_data -------------------------------

@contract(
    "homeassistant.components.diagnostics.async_redact_data",
    "None is skipped, not redacted",
    cite="components/diagnostics/util.py -- `if value is None: continue`",
)
def _redact_none():
    from homeassistant.components.diagnostics import async_redact_data

    assert async_redact_data({"latitude": None}, {"latitude"})["latitude"] is None


@contract(
    "homeassistant.components.diagnostics.async_redact_data",
    "the empty string is skipped, not redacted",
    cite="components/diagnostics/util.py -- `if isinstance(value, str) and not value`",
)
def _redact_empty():
    from homeassistant.components.diagnostics import async_redact_data

    assert async_redact_data({"token": ""}, {"token"})["token"] == ""


@contract(
    "homeassistant.components.diagnostics.async_redact_data",
    "a present value is replaced by REDACTED",
    cite="components/diagnostics/util.py -- `redacted[key] = REDACTED`",
)
def _redact_present():
    from homeassistant.components.diagnostics import REDACTED, async_redact_data

    assert async_redact_data({"token": "abc"}, {"token"})["token"] == REDACTED


@contract(
    "homeassistant.components.diagnostics.async_redact_data",
    "a non-mapping, non-list value passes through unchanged",
    cite="components/diagnostics/util.py -- the isinstance guard returns data",
)
def _redact_scalar():
    from homeassistant.components.diagnostics import async_redact_data

    assert async_redact_data("abc", {"abc"}) == "abc"
    assert async_redact_data(7, {7}) == 7


@contract(
    "homeassistant.components.diagnostics.async_redact_data",
    "nested mappings and lists are walked",
    cite="components/diagnostics/util.py -- the Mapping and list branches recurse",
)
def _redact_nested():
    from homeassistant.components.diagnostics import REDACTED, async_redact_data

    out = async_redact_data({"a": {"t": "x"}, "b": [{"t": "y"}]}, {"t"})
    assert out["a"]["t"] == REDACTED
    assert out["b"][0]["t"] == REDACTED


@contract(
    "homeassistant.components.diagnostics.async_redact_data",
    "the input mapping is not mutated",
    cite="components/diagnostics/util.py -- `redacted = {**data}`",
)
def _redact_copies():
    from homeassistant.components.diagnostics import async_redact_data

    original = {"token": "abc"}
    async_redact_data(original, {"token"})
    assert original["token"] == "abc"


# -- helpers.selector.NumberSelector ----------------------------------------

@contract(
    "homeassistant.helpers.selector.NumberSelector",
    "mode defaults to slider, so an unbounded selector is refused",
    cite="helpers/selector.py -- CONFIG_SCHEMA defaults mode to SLIDER, then validate_slider",
)
def _number_default_slider():
    from homeassistant.helpers.selector import NumberSelector, NumberSelectorConfig

    assert raises(lambda: NumberSelector(NumberSelectorConfig()))


@contract(
    "homeassistant.helpers.selector.NumberSelector",
    "a slider missing either bound is refused",
    cite="helpers/selector.py -- validate_slider: 'min and max are required in slider mode'",
)
def _number_slider_bounds():
    from homeassistant.helpers.selector import NumberSelector, NumberSelectorConfig

    assert raises(lambda: NumberSelector(NumberSelectorConfig(min=0)))
    assert raises(lambda: NumberSelector(NumberSelectorConfig(max=9)))


@contract(
    "homeassistant.helpers.selector.NumberSelector",
    "box mode may be unbounded",
    cite="helpers/selector.py -- validate_slider returns early when mode is box",
)
def _number_box_unbounded():
    from homeassistant.helpers.selector import (
        NumberSelector,
        NumberSelectorConfig,
        NumberSelectorMode,
    )

    NumberSelector(NumberSelectorConfig(mode=NumberSelectorMode.BOX))


@contract(
    "homeassistant.helpers.selector.NumberSelector",
    "the value is coerced to float and range-checked",
    cite="helpers/selector.py -- `vol.Coerce(float)(data)` then the min/max guards",
)
def _number_call():
    from homeassistant.helpers.selector import NumberSelector, NumberSelectorConfig

    selector = NumberSelector(NumberSelectorConfig(min=0, max=10))
    assert selector("5") == 5.0
    assert raises(lambda: selector(-1))
    assert raises(lambda: selector(11))
    assert raises(lambda: selector("not a number"))


# -- helpers.selector.SelectSelector ----------------------------------------

@contract(
    "homeassistant.helpers.selector.SelectSelector",
    "a non-string value is refused before the options are consulted",
    cite="helpers/selector.py -- `parent_schema(vol.Schema(str)(data))`",
)
def _select_type():
    from homeassistant.helpers.selector import SelectSelector, SelectSelectorConfig

    selector = SelectSelector(SelectSelectorConfig(options=["15", "30"]))
    assert raises(lambda: selector(15))


@contract(
    "homeassistant.helpers.selector.SelectSelector",
    "a value outside the options is refused and a listed one is returned",
    cite="helpers/selector.py -- `vol.In(options)`",
)
def _select_membership():
    from homeassistant.helpers.selector import SelectSelector, SelectSelectorConfig

    selector = SelectSelector(SelectSelectorConfig(options=["15", "30"]))
    assert selector("15") == "15"
    assert raises(lambda: selector("45"))


# -- exceptions --------------------------------------------------------------

@contract(
    "homeassistant.exceptions.HomeAssistantError",
    "the three translation kwargs land on the instance",
    cite="exceptions.py -- HomeAssistantError.__init__ assigns all three",
)
def _error_translation_kwargs():
    from homeassistant.exceptions import HomeAssistantError

    err = HomeAssistantError(
        translation_domain="heatpump_optimizer",
        translation_key="k",
        translation_placeholders={"a": "b"},
    )
    assert err.translation_domain == "heatpump_optimizer"
    assert err.translation_key == "k"
    assert err.translation_placeholders == {"a": "b"}


@contract(
    "homeassistant.exceptions.HomeAssistantError",
    "a translated error with no message carries the key as its message",
    cite="exceptions.py -- `if not args and translation_key and translation_domain: args = (translation_key,)`",
    expect="real",
)
def _error_generated_message():
    from homeassistant.exceptions import HomeAssistantError

    err = HomeAssistantError(translation_domain="heatpump_optimizer", translation_key="k")
    assert err.args == ("k",)


@contract(
    "homeassistant.core.StateMachine",
    "a restart's first write stamps last_changed anew, whatever state it restores",
    cite="core.py StateMachine.async_set -- no last_changed parameter; a new state is stamped at the write",
    expect="real",
)
def _restart_stamps_last_changed():
    # supply_hold measures a run on the switch's last_changed: after a restart
    # a pump found running reads as a run that started at the restart.
    import asyncio
    import tempfile
    from datetime import timedelta

    from homeassistant.core import HomeAssistant, State
    from homeassistant.util import dt as dt_util

    async def main():
        hass = HomeAssistant(tempfile.mkdtemp())
        restored = State("switch.hp", "on", last_changed=dt_util.utcnow() - timedelta(hours=1))
        before = dt_util.utcnow()
        try:
            hass.states.async_set("switch.hp", restored.state, restored.attributes)
            written = hass.states.get("switch.hp")
        finally:
            await hass.async_stop(force=True)
        assert written.state == "on"
        assert written.last_changed >= before > restored.last_changed

    asyncio.run(main())


@contract(
    "homeassistant.core.StateMachine",
    "StateMachine.get(None) raises",
    cite="core.py StateMachine.get -- a miss retries entity_id.lower()",
    expect="real",
)
def _get_none_raises():
    # pump_arbiter.supply_switch reads no switch on an install without one;
    # tests/features.py's no-switch install reads states as upstream does.
    import asyncio
    import tempfile

    from homeassistant.core import HomeAssistant

    async def main():
        hass = HomeAssistant(tempfile.mkdtemp())
        try:
            hass.states.get(None)
        except AttributeError:
            return
        finally:
            await hass.async_stop(force=True)
        raise AssertionError("StateMachine.get(None) returned")

    asyncio.run(main())


@contract(
    "homeassistant.core.HassJob",
    "a shutdown job completes before a stop listener runs, and its returned callback removes it",
    cite="core.py HomeAssistant.async_stop -- the shutdown jobs are awaited before EVENT_HOMEASSISTANT_STOP "
    "is fired; async_add_shutdown_job returns the remover (read in 2026.12.3)",
    expect="real",
)
def _shutdown_job_before_stop():
    # off_restore turns the power switch on in a shutdown job, while MQTT is still connected.
    import asyncio
    import tempfile

    from homeassistant.const import EVENT_HOMEASSISTANT_STOP
    from homeassistant.core import HassJob, HomeAssistant

    async def main():
        hass = HomeAssistant(tempfile.mkdtemp())
        seen = []

        async def job():
            await asyncio.sleep(0.01)
            seen.append("job")

        async def removed():
            seen.append("removed")

        async def listener(_event):
            seen.append("stop")

        try:
            hass.async_add_shutdown_job(HassJob(job))
            hass.async_add_shutdown_job(HassJob(removed))()
            hass.bus.async_listen_once(EVENT_HOMEASSISTANT_STOP, listener)
        finally:
            await hass.async_stop(force=True)
        assert seen == ["job", "stop"], seen

    asyncio.run(main())


@contract(
    "homeassistant.exceptions.ServiceValidationError",
    "subclasses HomeAssistantError",
    cite="exceptions.py -- `class ServiceValidationError(HomeAssistantError)`",
)
def _service_validation_base():
    from homeassistant.exceptions import HomeAssistantError, ServiceValidationError

    assert issubclass(ServiceValidationError, HomeAssistantError)


# -- helpers.service: the admin gate ------------------------------------------
# services.py registers every action that writes an entry's configuration or
# learned state through async_register_admin_service. These drive the helper
# with one duck-typed hass under both providers. It has a registry that keeps
# what is registered, an auth store of two users, and upstream's
# async_run_hass_job shape, which the stub never reaches. Read at 2025.6.0: helpers/service.py _async_admin_handler and
# async_register_admin_service.


def _admin_gate(response=None):
    """(registered, call) for one admin service whose handler returns ``response``."""
    import inspect

    from homeassistant.core import Context
    from homeassistant.helpers.service import async_register_admin_service

    class _User:
        def __init__(self, is_admin):
            self.is_admin = is_admin

    class _Auth:
        users = {"admin": _User(True), "user": _User(False)}

        async def async_get_user(self, user_id):
            return self.users.get(user_id)

    class _Services:
        def __init__(self):
            self.registered = {}

        # Keyword arguments past the two read here are accepted unread: 2026.12
        # forwards `description_placeholders=`, which 2025.6.0 did not have.
        def async_register(self, domain, service, handler, schema=None, supports_response=None, **_kw):
            self.registered[(domain, service)] = (handler, schema, supports_response)

    class _Hass:
        auth = _Auth()
        services = _Services()

        def async_run_hass_job(self, job, *args):
            result = job.target(*args)
            return result if inspect.isawaitable(result) else None

    ran = []

    async def handler(call):
        ran.append(call)
        return response

    hass = _Hass()
    schema = object()
    async_register_admin_service(
        hass, "demo", "write", handler, schema=schema, supports_response="optional"
    )

    class _Call:
        def __init__(self, user_id):
            self.context = Context(user_id=user_id)

    return hass.services.registered[("demo", "write")], _Call, ran, schema


@contract(
    "homeassistant.helpers.service.async_register_admin_service",
    "schema and supports_response reach the registry",
    cite="helpers/service.py async_register_admin_service -- "
    "hass.services.async_register(domain, service, partial(...), schema, supports_response)",
)
def _admin_registers_through():
    (handler, schema, supports), _call, _ran, given = _admin_gate()
    assert schema is given and supports == "optional"


@contract(
    "homeassistant.helpers.service.async_register_admin_service",
    "an admin call runs the handler and returns its response",
    cite="helpers/service.py _async_admin_handler -- `return await task`",
)
def _admin_passes():
    import asyncio

    (handler, _s, _r), call, ran, _g = _admin_gate({"done": True})
    assert asyncio.run(handler(call("admin"))) == {"done": True} and len(ran) == 1


@contract(
    "homeassistant.helpers.service.async_register_admin_service",
    "a call with no user id runs the handler",
    cite="helpers/service.py _async_admin_handler -- `if call.context.user_id:`",
)
def _admin_no_user_passes():
    import asyncio

    (handler, _s, _r), call, ran, _g = _admin_gate({"done": True})
    assert asyncio.run(handler(call(None))) == {"done": True} and len(ran) == 1


@contract(
    "homeassistant.helpers.service.async_register_admin_service",
    "a non-admin call raises Unauthorized and the handler does not run",
    cite="helpers/service.py _async_admin_handler -- "
    "`if not user.is_admin: raise Unauthorized(context=call.context)`",
)
def _admin_refuses_user():
    import asyncio

    from homeassistant.exceptions import Unauthorized, UnknownUser

    (handler, _s, _r), call, ran, _g = _admin_gate()
    try:
        asyncio.run(handler(call("user")))
    except UnknownUser as err:
        raise AssertionError("a known non-admin was refused as unknown") from err
    except Unauthorized as err:
        assert err.user_id == "user" and not ran
        return
    raise AssertionError("a non-admin call ran the handler")


@contract(
    "homeassistant.helpers.service.async_register_admin_service",
    "an unknown user id raises UnknownUser, an Unauthorized",
    cite="helpers/service.py _async_admin_handler -- "
    "`if user is None: raise UnknownUser(context=call.context)`",
)
def _admin_refuses_unknown():
    import asyncio

    from homeassistant.exceptions import Unauthorized, UnknownUser

    (handler, _s, _r), call, ran, _g = _admin_gate()
    try:
        asyncio.run(handler(call("nobody")))
    except UnknownUser:
        assert not ran
        return
    raise AssertionError("an unknown user's call was not refused as unknown")


@contract(
    "homeassistant.exceptions.Unauthorized",
    "the message is the class name and the user id is read off the context",
    cite="exceptions.py class Unauthorized -- `super().__init__(self.__class__.__name__)`",
)
def _unauthorized_shape():
    from homeassistant.core import Context
    from homeassistant.exceptions import HomeAssistantError, Unauthorized

    err = Unauthorized(context=Context(user_id="u1"))
    assert isinstance(err, HomeAssistantError)
    assert str(err) == "Unauthorized" and err.user_id == "u1"


@contract(
    "homeassistant.exceptions.UnknownUser",
    "subclasses Unauthorized",
    cite="exceptions.py -- `class UnknownUser(Unauthorized)`",
)
def _unknown_user_base():
    from homeassistant.exceptions import Unauthorized, UnknownUser

    assert issubclass(UnknownUser, Unauthorized)


# -- data_entry_flow ---------------------------------------------------------

@contract(
    "homeassistant.data_entry_flow.AbortFlow",
    "reason and placeholders land on the instance, with upstream's message",
    cite="data_entry_flow.py -- AbortFlow.__init__",
)
def _abort_flow_fields():
    from homeassistant.data_entry_flow import AbortFlow

    err = AbortFlow("already_configured", {"a": "b"})
    assert err.reason == "already_configured"
    assert err.description_placeholders == {"a": "b"}
    assert str(err) == "Flow aborted: already_configured"


@contract(
    "homeassistant.data_entry_flow.FlowError",
    "a flow error is a HomeAssistantError",
    cite="data_entry_flow.py -- `class FlowError(HomeAssistantError)`",
    expect="real",
)
def _flow_error_base():
    from homeassistant.data_entry_flow import FlowError
    from homeassistant.exceptions import HomeAssistantError

    assert issubclass(FlowError, HomeAssistantError)


# -- helpers.config_validation -----------------------------------------------

@contract(
    "homeassistant.helpers.config_validation.string",
    "None is refused rather than coerced to 'None'",
    cite="helpers/config_validation.py -- `if value is None: raise vol.Invalid`",
    expect="real",
)
def _cv_string_none():
    from homeassistant.helpers.config_validation import string

    assert raises(lambda: string(None))


@contract(
    "homeassistant.helpers.config_validation.boolean",
    "the negative strings are False and an unrecognised one is refused",
    cite="helpers/config_validation.py -- boolean's two string tuples, then `raise vol.Invalid`",
    expect="real",
)
def _cv_boolean_strings():
    from homeassistant.helpers.config_validation import boolean

    assert boolean("false") is False
    assert boolean("off") is False
    assert raises(lambda: boolean("maybe"))


@contract(
    "homeassistant.helpers.config_validation.entity_id",
    "an entity id is lower-cased and a malformed one is refused",
    cite="helpers/config_validation.py -- entity_id: `string(value).lower()`, then valid_entity_id",
)
def _cv_entity_id():
    from homeassistant.helpers.config_validation import entity_id

    assert entity_id("AI_Task.OpenAI") == "ai_task.openai"
    assert raises(lambda: entity_id("not an entity"))
    assert raises(lambda: entity_id("ai__task.x"))
    assert raises(lambda: entity_id("ai_task._x"))


@contract(
    "homeassistant.helpers.config_validation.positive_int",
    "a negative is refused",
    cite="helpers/config_validation.py -- `vol.All(vol.Coerce(int), vol.Range(min=0))`",
    expect="real",
)
def _cv_positive_int():
    from homeassistant.helpers.config_validation import positive_int

    assert raises(lambda: positive_int(-1))


@contract(
    "homeassistant.helpers.config_validation.positive_float",
    "a negative is refused",
    cite="helpers/config_validation.py -- `vol.All(vol.Coerce(float), vol.Range(min=0))`",
    expect="real",
)
def _cv_positive_float():
    from homeassistant.helpers.config_validation import positive_float

    assert raises(lambda: positive_float(-1.0))


# -- config_entries ----------------------------------------------------------

@contract(
    "homeassistant.config_entries.ConfigEntry",
    "runtime_data is absent until the integration assigns it",
    cite="config_entries.py -- ConfigEntry declares `runtime_data: _DataT` as an annotation",
)
def _runtime_data_absent():
    from homeassistant.config_entries import ConfigEntry

    assert "runtime_data" in ConfigEntry.__annotations__
    assert not hasattr(ConfigEntry, "runtime_data")


@contract(
    "homeassistant.config_entries.ConfigEntry",
    "disabled_by is a keyword defaulting to None, the attribute an unload reads to tell a disable",
    cite="config_entries.py -- ConfigEntry.__init__'s `disabled_by: ConfigEntryDisabler | None = None`; "
    "async_set_disabled_by sets it before `await self.async_reload(entry_id)`",
)
def _disabled_by_keyword():
    import inspect

    from homeassistant.config_entries import ConfigEntry

    param = inspect.signature(ConfigEntry.__init__).parameters["disabled_by"]
    assert param.default is None and param.kind is inspect.Parameter.KEYWORD_ONLY


@contract(
    "homeassistant.config_entries.ConfigEntry",
    "a Home Assistant stop only cancels the entry's setup retry: no unload, runtime_data kept",
    cite="config_entries.py -- ConfigEntries._async_shutdown (EVENT_HOMEASSISTANT_STOP) calls "
    "`entry.async_shutdown()`, whose body is `self.async_cancel_retry_setup()`",
)
def _stop_does_not_unload():
    from homeassistant.config_entries import ConfigEntry

    calls = []

    class Probe:  # any other attribute the stop read would raise AttributeError
        runtime_data = "kept"

        def async_cancel_retry_setup(self):
            calls.append("cancel")

    probe = Probe()
    ConfigEntry.async_shutdown(probe)
    assert calls == ["cancel"] and probe.runtime_data == "kept"


@contract(
    "homeassistant.config_entries.ConfigFlow",
    "an advanced marker is dropped unless the flow shows advanced options",
    cite="data_entry_flow.py -- add_suggested_values_to_schema's `# Exclude advanced field`",
)
def _suggested_drops_advanced():
    import voluptuous as vol

    from homeassistant.config_entries import ConfigFlow

    schema = vol.Schema(
        {
            vol.Optional("plain"): str,
            vol.Optional("adv", description={"advanced": True}): str,
        }
    )
    keys = {str(k) for k in ConfigFlow().add_suggested_values_to_schema(schema, None).schema}
    assert keys == {"plain"}


@contract(
    "homeassistant.config_entries.ConfigFlow",
    "a suggested value is attached without mutating the flow's own schema",
    cite="data_entry_flow.py -- `new_key = copy.copy(key)` before setting description",
)
def _suggested_copies_marker():
    import voluptuous as vol

    from homeassistant.config_entries import ConfigFlow

    marker = vol.Optional("field")
    schema = vol.Schema({marker: str})
    out = ConfigFlow().add_suggested_values_to_schema(schema, {"field": 7})
    new_key = next(k for k in out.schema if str(k) == "field")
    assert new_key.description == {"suggested_value": 7}
    assert marker.description is None


# -- helpers.update_coordinator ----------------------------------------------

@contract(
    "homeassistant.helpers.update_coordinator.CoordinatorEntity",
    "available follows the coordinator's last_update_success",
    cite="helpers/update_coordinator.py -- `return self.coordinator.last_update_success`",
)
def _coordinator_entity_available():
    from homeassistant.helpers.update_coordinator import CoordinatorEntity

    class _C:
        last_update_success = True

    coordinator = _C()
    entity = CoordinatorEntity(coordinator)
    assert entity.available is True
    coordinator.last_update_success = False
    assert entity.available is False


# -- helpers.update_coordinator.DataUpdateCoordinator (#924) ------------------
# The refresh chain D1-INST found unexercised: the stub's entry points used to
# be counters, so no gate lane ever ran a cycle through the base class. Each
# contract below drives the chain on BOTH providers -- the stub here, and the
# real package in the nightly container -- so the stub cannot drift back into
# a counter, and cannot invent behaviour upstream does not have either.


def _refresh_hass():
    """The slice of ``hass`` the refresh chain touches, either provider.

    Real 2025.2.0 ``_async_refresh`` reads ``hass.is_stopping``; its debouncer
    runs the function through ``hass.async_run_hass_job``, arms the cooldown
    on ``hass.loop.call_later`` and hands the trailing run to
    ``hass.async_create_task``. Must be constructed inside a running loop.
    """

    class _Hass:
        is_stopping = False

        def __init__(self):
            import asyncio

            self.loop = asyncio.get_running_loop()
            self.tasks = []

        def async_run_hass_job(self, job, *args, **kwargs):
            return job.target()

        def async_create_task(self, coro, *args, **kwargs):
            self.tasks.append(coro)
            return None

    return _Hass()


def _first_refresh_entry():
    """A config entry in the one state first refresh is legal in.

    Every refresh-chain contract passes one, not only the first-refresh
    pair: since 2025.8 an ENTRY-LESS ``DataUpdateCoordinator`` construction
    calls ``frame.report_usage`` (introduced with
    ``breaks_in_ha_version="2026.8"``, which the kwarg-free 2026.9.2 call
    site still guards), whose
    first line raises ``RuntimeError: Frame helper not set up`` unless a
    running hass set the frame helper up -- so from 2025.8 on, every real
    release newer than the floor makes the nine entry-less constructions
    in ``__init__`` before the chain they pinned even ran (#1009). The entry
    path is upstream's sanctioned one and exists at the floor unchanged, so
    the same construction runs against stub, floor and stable.
    """
    from homeassistant.config_entries import ConfigEntryState

    class _Entry:
        state = ConfigEntryState.SETUP_IN_PROGRESS

        def async_on_unload(self, callback):
            return None

    return _Entry()


@contract(
    "homeassistant.helpers.update_coordinator.DataUpdateCoordinator",
    "a refresh runs the update method and lands its return value",
    cite="helpers/update_coordinator.py -- `self.data = await self._async_update_data()`",
)
def _refresh_runs_update():
    import asyncio
    import logging

    from homeassistant.helpers.update_coordinator import DataUpdateCoordinator

    async def main():
        class C(DataUpdateCoordinator):
            def __init__(self):
                super().__init__(
                    _refresh_hass(),
                    logging.getLogger("contract"),
                    name="contract",
                    config_entry=_first_refresh_entry(),
                )
                self.calls = 0

            async def _async_update_data(self):
                self.calls += 1
                return {"v": 1}

        c = C()
        await c.async_refresh()
        return c.calls, c.data, c.last_update_success

    calls, data, ok = asyncio.run(main())
    assert calls == 1, f"the refresh ran {calls} update cycles"
    assert data == {"v": 1}
    assert ok is True


@contract(
    "homeassistant.helpers.update_coordinator.UpdateFailed",
    "subclasses HomeAssistantError and keeps the translation kwargs",
    cite="helpers/update_coordinator.py -- `class UpdateFailed(HomeAssistantError)`",
)
def _update_failed_translated():
    from homeassistant.exceptions import HomeAssistantError
    from homeassistant.helpers.update_coordinator import UpdateFailed

    assert issubclass(UpdateFailed, HomeAssistantError)
    err = UpdateFailed("down", translation_domain="heatpump_optimizer", translation_key="k")
    assert (str(err), err.translation_domain, err.translation_key) == (
        "down", "heatpump_optimizer", "k"
    )


@contract(
    "homeassistant.helpers.update_coordinator.DataUpdateCoordinator",
    "UpdateFailed flips last_update_success False and never escapes the refresh",
    cite="helpers/update_coordinator.py -- `except UpdateFailed as err:` sets "
    "last_update_success False and does not re-raise",
)
def _refresh_update_failed_latched():
    import asyncio
    import logging

    from homeassistant.helpers.update_coordinator import (
        DataUpdateCoordinator,
        UpdateFailed,
    )

    async def main():
        class C(DataUpdateCoordinator):
            def __init__(self):
                super().__init__(
                    _refresh_hass(),
                    logging.getLogger("contract"),
                    name="contract",
                    config_entry=_first_refresh_entry(),
                )

            async def _async_update_data(self):
                raise UpdateFailed("source refused")

        c = C()
        await c.async_refresh()
        return c.last_update_success, c.last_exception

    ok, err = asyncio.run(main())
    assert ok is False, "a failed update left last_update_success True"
    assert isinstance(err, UpdateFailed)


@contract(
    "homeassistant.helpers.update_coordinator.DataUpdateCoordinator",
    "a successful refresh after a failure flips last_update_success back",
    cite="helpers/update_coordinator.py -- `if not self.last_update_success: "
    "self.last_update_success = True` in the else arm",
)
def _refresh_recovers():
    import asyncio
    import logging

    from homeassistant.helpers.update_coordinator import (
        DataUpdateCoordinator,
        UpdateFailed,
    )

    async def main():
        class C(DataUpdateCoordinator):
            def __init__(self):
                super().__init__(
                    _refresh_hass(),
                    logging.getLogger("contract"),
                    name="contract",
                    config_entry=_first_refresh_entry(),
                )
                self.fail = True

            async def _async_update_data(self):
                if self.fail:
                    raise UpdateFailed("down")
                return {}

        c = C()
        await c.async_refresh()
        c.fail = False
        await c.async_refresh()
        return c.last_update_success

    assert asyncio.run(main()) is True


@contract(
    "homeassistant.helpers.update_coordinator.DataUpdateCoordinator",
    "a refresh fans out to every added listener",
    cite="helpers/update_coordinator.py -- async_add_listener registers, "
    "async_update_listeners calls each once",
)
def _refresh_notifies_listeners():
    import asyncio
    import logging

    from homeassistant.helpers.update_coordinator import DataUpdateCoordinator

    async def main():
        class C(DataUpdateCoordinator):
            def __init__(self):
                super().__init__(
                    _refresh_hass(),
                    logging.getLogger("contract"),
                    name="contract",
                    config_entry=_first_refresh_entry(),
                )

            async def _async_update_data(self):
                return {}

        c = C()
        hits = []
        c.async_add_listener(lambda: hits.append(1))
        c.async_add_listener(lambda: hits.append(2))
        await c.async_refresh()
        return hits

    assert asyncio.run(main()) == [1, 2], "each listener once per refresh"


@contract(
    "homeassistant.helpers.update_coordinator.DataUpdateCoordinator",
    "two request refreshes inside the cooldown run the update once",
    cite="helpers/debounce.py -- `_async_schedule_or_call_now` returns False "
    "while the cooldown timer is armed, so the calls coalesce",
)
def _request_refresh_debounced():
    import asyncio
    import logging

    from homeassistant.helpers.update_coordinator import DataUpdateCoordinator

    async def main():
        class C(DataUpdateCoordinator):
            def __init__(self):
                super().__init__(
                    _refresh_hass(),
                    logging.getLogger("contract"),
                    name="contract",
                    config_entry=_first_refresh_entry(),
                )
                self.calls = 0

            async def _async_update_data(self):
                self.calls += 1
                return {}

        c = C()
        await c.async_request_refresh()
        await c.async_request_refresh()
        coalesced = c.calls
        await c.async_refresh()  # bypasses the debouncer, must still run
        return coalesced, c.calls

    coalesced, total = asyncio.run(main())
    assert coalesced == 1, f"{coalesced} runs for two coalesced requests"
    assert total == 2


@contract(
    "homeassistant.helpers.update_coordinator.Debouncer",
    "a background debouncer runs its job in hass's background bucket, never the tracked one start-up waits on",
    cite="helpers/debounce.py -- `async_run_hass_job(self._job, background=self._background)`",
)
def _debouncer_background_job():
    import asyncio
    import logging

    from homeassistant.helpers.update_coordinator import Debouncer

    async def main():
        buckets = []

        class Hass:
            loop = asyncio.get_running_loop()

            def async_run_hass_job(self, job, *args, background=False):
                buckets.append(background)
                return self.loop.create_task(getattr(job, "target", job)())

        runs = []

        async def job():
            runs.append(1)

        hass = Hass()
        for background in (True, False):
            d = Debouncer(hass, logging.getLogger("contract"), cooldown=0.01,
                          immediate=True, function=job, background=background)
            await d.async_call()
            d.async_cancel()
        return buckets, runs

    buckets, runs = asyncio.run(main())
    assert buckets == [True, False], f"buckets {buckets}"
    assert runs == [1, 1], f"runs {runs}"


@contract(
    "homeassistant.helpers.update_coordinator.DataUpdateCoordinator",
    "a failed first refresh raises ConfigEntryNotReady and latches the failure",
    cite="helpers/update_coordinator.py -- async_config_entry_first_refresh "
    "raises ConfigEntryNotReady unless last_update_success",
)
def _first_refresh_not_ready():
    import asyncio
    import logging

    from homeassistant.exceptions import ConfigEntryNotReady
    from homeassistant.helpers.update_coordinator import (
        DataUpdateCoordinator,
        UpdateFailed,
    )

    async def main():
        class C(DataUpdateCoordinator):
            def __init__(self):
                super().__init__(
                    _refresh_hass(),
                    logging.getLogger("contract"),
                    name="contract",
                    config_entry=_first_refresh_entry(),
                )

            async def _async_update_data(self):
                raise UpdateFailed("nothing to read yet")

        c = C()
        try:
            await c.async_config_entry_first_refresh()
            raised = None
        except Exception as err:  # noqa: BLE001 - the type is asserted below
            raised = err
        return c.last_update_success, raised

    ok, raised = asyncio.run(main())
    assert ok is False
    assert isinstance(raised, ConfigEntryNotReady), f"raised {raised!r}"


def _auth_failing_refresh(first: bool):
    """Drive one refresh whose update raises ConfigEntryAuthFailed, either provider."""
    import asyncio
    import logging

    from homeassistant.exceptions import ConfigEntryAuthFailed
    from homeassistant.helpers.update_coordinator import DataUpdateCoordinator

    entry = _first_refresh_entry()
    entry.reauths = 0
    # 2025.2.0 calls async_start_reauth; 2026.9.3 calls
    # async_start_reauth_if_available, which gates on the domain's handler.
    # Either call is one reauth start.
    entry.async_start_reauth = lambda hass, context=None, data=None: setattr(
        entry, "reauths", entry.reauths + 1)
    entry.async_start_reauth_if_available = entry.async_start_reauth

    async def main():
        class C(DataUpdateCoordinator):
            def __init__(self):
                super().__init__(
                    _refresh_hass(), logging.getLogger("contract"),
                    name="contract", config_entry=entry,
                )

            async def _async_update_data(self):
                raise ConfigEntryAuthFailed("token refused")

        c = C()
        try:
            await (c.async_config_entry_first_refresh() if first else c.async_refresh())
            raised = None
        except Exception as err:  # noqa: BLE001 - the type is asserted by the caller
            raised = err
        return c.last_update_success, c.last_exception, raised

    ok, last, raised = asyncio.run(main())
    return ok, last, raised, entry.reauths, ConfigEntryAuthFailed


@contract(
    "homeassistant.helpers.update_coordinator.DataUpdateCoordinator",
    "an auth failure on a steady refresh latches, does not escape, and starts reauth",
    cite="helpers/update_coordinator.py -- `except ConfigEntryAuthFailed` in "
    "_async_refresh: 2025.2.0 (:428-443) `if self.config_entry: "
    "self.config_entry.async_start_reauth(self.hass)`; 2026.9.3 (:538-554) "
    "`self.config_entry.async_start_reauth_if_available(self.hass)`",
)
def _steady_refresh_auth_failed():
    ok, last, raised, reauths, auth = _auth_failing_refresh(first=False)
    assert raised is None, f"raised {raised!r}"
    assert ok is False and isinstance(last, auth), f"ok={ok} last={last!r}"
    assert reauths == 1, f"{reauths} reauth flows started"


@contract(
    "homeassistant.helpers.update_coordinator.DataUpdateCoordinator",
    "an auth failure on the first refresh escapes as ConfigEntryAuthFailed",
    cite="helpers/update_coordinator.py -- async_config_entry_first_refresh "
    "calls _async_refresh(raise_on_auth_failed=True), which re-raises (:439-440)",
)
def _first_refresh_auth_failed():
    ok, last, raised, reauths, auth = _auth_failing_refresh(first=True)
    assert isinstance(raised, auth), f"raised {raised!r}"
    assert ok is False and reauths == 0, f"ok={ok} reauths={reauths}"


@contract(
    "homeassistant.helpers.update_coordinator.DataUpdateCoordinator",
    "a successful first refresh completes without raising",
    cite="helpers/update_coordinator.py -- `if self.last_update_success: return` "
    "at the end of async_config_entry_first_refresh",
)
def _first_refresh_success():
    import asyncio
    import logging

    from homeassistant.helpers.update_coordinator import DataUpdateCoordinator

    async def main():
        class C(DataUpdateCoordinator):
            def __init__(self):
                super().__init__(
                    _refresh_hass(),
                    logging.getLogger("contract"),
                    name="contract",
                    config_entry=_first_refresh_entry(),
                )

            async def _async_update_data(self):
                return {"ok": True}

        c = C()
        await c.async_config_entry_first_refresh()
        return c.last_update_success, c.data

    ok, data = asyncio.run(main())
    assert ok is True and data == {"ok": True}


@contract(
    "homeassistant.helpers.update_coordinator.DataUpdateCoordinator",
    "an identical second refresh still fans out by default",
    cite="helpers/update_coordinator.py -- `always_update: bool = True` (:75) "
    "and the fan-out predicate `self.always_update or ...` (:474-479); the "
    "integration's coordinator constructs with no override",
)
def _refresh_fans_out_when_unchanged():
    import asyncio
    import logging

    from homeassistant.helpers.update_coordinator import DataUpdateCoordinator

    async def main():
        payload = {"v": 1}

        class C(DataUpdateCoordinator):
            def __init__(self):
                super().__init__(
                    _refresh_hass(),
                    logging.getLogger("contract"),
                    name="contract",
                    config_entry=_first_refresh_entry(),
                )

            async def _async_update_data(self):
                return payload  # the SAME object: nothing moves

        c = C()
        calls = []
        c.async_add_listener(lambda: calls.append(1))
        await c.async_refresh()
        first = len(calls)
        await c.async_refresh()
        return first, len(calls)

    first, total = asyncio.run(main())
    assert first == 1, f"{first} listener calls after the first refresh"
    assert total == 2, (
        f"{total} listener calls after an identical second refresh -- "
        "always_update defaults True, so the fan-out does not wait for the "
        "data to move"
    )


@contract(
    "homeassistant.helpers.update_coordinator.DataUpdateCoordinator",
    "always_update=False holds the fan-out back until data or success moves",
    cite="helpers/update_coordinator.py -- the same predicate (:474-479): "
    "with always_update False, only a data or success change reaches the "
    "listeners",
)
def _refresh_false_update_waits_for_change():
    import asyncio
    import logging

    from homeassistant.helpers.update_coordinator import DataUpdateCoordinator

    async def main():
        class C(DataUpdateCoordinator):
            def __init__(self):
                super().__init__(
                    _refresh_hass(),
                    logging.getLogger("contract"),
                    name="contract",
                    always_update=False,
                    config_entry=_first_refresh_entry(),
                )
                self.payload = {"v": 1}

            async def _async_update_data(self):
                return self.payload

        c = C()
        calls = []
        c.async_add_listener(lambda: calls.append(1))
        await c.async_refresh()  # None -> payload: the data moved
        first = len(calls)
        await c.async_refresh()  # identical payload: nothing moved
        second = len(calls)
        c.payload = {"v": 2}
        await c.async_refresh()  # moved again
        third = len(calls)
        return first, second, third

    counts = asyncio.run(main())
    assert counts == (1, 1, 2), (
        f"{counts} listener calls across moved/identical/moved refreshes "
        "with always_update=False"
    )


@contract(
    "homeassistant.helpers.update_coordinator.DataUpdateCoordinator",
    "removing the last listener cancels the pending debounced refresh",
    cite="helpers/update_coordinator.py -- __async_remove_listener_internal "
    "(:167-172): with no listeners left, the debouncer's async_cancel runs",
)
def _last_listener_removal_cancels_debounce():
    import asyncio
    import logging

    from homeassistant.helpers.update_coordinator import DataUpdateCoordinator

    async def main():
        class C(DataUpdateCoordinator):
            def __init__(self):
                super().__init__(
                    _refresh_hass(),
                    logging.getLogger("contract"),
                    name="contract",
                    config_entry=_first_refresh_entry(),
                )
                self.calls = 0

            async def _async_update_data(self):
                self.calls += 1
                return {}

        c = C()
        remove = c.async_add_listener(lambda: None)
        await c.async_request_refresh()  # immediate: runs now, arms cooldown
        ran_now = c.calls
        armed = c._debounced_refresh._timer_task
        remove()  # the last listener goes
        return ran_now, armed, c._debounced_refresh._timer_task

    ran_now, armed, after = asyncio.run(main())
    assert ran_now == 1
    assert armed is not None, "the cooldown timer was never armed"
    assert after is None, "the armed cooldown survived the last listener's removal"


@contract(
    "homeassistant.helpers.update_coordinator.DataUpdateCoordinator",
    "a NotImplementedError from the update method escapes the refresh, recorded as last_exception",
    cite="helpers/update_coordinator.py -- `except NotImplementedError as "
    "err: self.last_exception = err; raise` (:444-446)",
)
def _refresh_notimplemented_escapes():
    import asyncio
    import logging

    from homeassistant.helpers.update_coordinator import DataUpdateCoordinator

    async def main():
        class C(DataUpdateCoordinator):
            def __init__(self):
                super().__init__(
                    _refresh_hass(),
                    logging.getLogger("contract"),
                    name="contract",
                    config_entry=_first_refresh_entry(),
                )

            async def _async_update_data(self):
                raise NotImplementedError("Update method not implemented")

        c = C()
        try:
            await c.async_refresh()
            raised = None
        except Exception as err:  # noqa: BLE001 - the type is asserted below
            raised = err
        return c.last_update_success, c.last_exception, raised

    ok, err, raised = asyncio.run(main())
    assert isinstance(raised, NotImplementedError), f"raised {raised!r}"
    assert err is raised, "last_exception is not the re-raised error"
    assert ok is True, "a programming error was latched as a failed fetch"


@contract(
    "homeassistant.exceptions.ConfigEntryNotReady",
    "a ConfigEntryNotReady is a HomeAssistantError",
    cite="exceptions.py -- `class ConfigEntryNotReady(IntegrationError)` on "
    "IntegrationError(HomeAssistantError)",
)
def _not_ready_is_ha_error():
    from homeassistant.exceptions import ConfigEntryNotReady, HomeAssistantError

    assert issubclass(ConfigEntryNotReady, HomeAssistantError)


@contract(
    "homeassistant.exceptions.ConfigEntryAuthFailed",
    "a ConfigEntryAuthFailed is an IntegrationError carrying the translation",
    cite="exceptions.py -- `class ConfigEntryAuthFailed(IntegrationError)` "
    "(:218) on IntegrationError(HomeAssistantError)",
)
def _auth_failed_is_integration_error():
    from homeassistant.exceptions import ConfigEntryAuthFailed, IntegrationError

    assert issubclass(ConfigEntryAuthFailed, IntegrationError)
    err = ConfigEntryAuthFailed(
        translation_domain="d", translation_key="k",
        translation_placeholders={"error": "401"},
    )
    assert (err.translation_domain, err.translation_key) == ("d", "k")
    assert err.translation_placeholders == {"error": "401"}


@contract(
    "homeassistant.exceptions.IntegrationError",
    "the message falls back to the cause when the error carries none",
    cite="exceptions.py -- `def __str__: return super().__str__() or "
    "str(self.__cause__)` (:198-203)",
)
def _integration_error_str_fallback():
    from homeassistant.exceptions import IntegrationError

    bare = IntegrationError()
    bare.__cause__ = ValueError("boom")
    assert str(bare) == "boom"
    assert str(IntegrationError("direct")) == "direct"


# -- helpers.entity_registry -------------------------------------------------

@contract(
    "homeassistant.helpers.entity_registry.async_get",
    "the same registry object is returned for the same hass",
    cite="helpers/entity_registry.py -- the registry is stored on hass.data",
    expect="stub",
)
def _entity_registry_singleton():
    from homeassistant.helpers import entity_registry as er

    class _Hass:
        def __init__(self):
            self.data = {}

    hass = _Hass()
    assert er.async_get(hass) is er.async_get(hass)


# -- helpers.device_registry -------------------------------------------------

@contract(
    "homeassistant.helpers.device_registry.async_get",
    "the same registry object is returned for the same hass, and a device is "
    "retrievable by its id",
    cite="helpers/device_registry.py -- the registry is stored on hass.data",
    expect="stub",
)
def _device_registry_singleton():
    from homeassistant.helpers import device_registry as dr

    class _Hass:
        def __init__(self):
            self.data = {}

    hass = _Hass()
    assert dr.async_get(hass) is dr.async_get(hass)
    entry = dr.async_get(hass).add("dev1", name="Pump")
    assert dr.async_get(hass).async_get("dev1") is entry
    assert dr.async_get(hass).async_get("absent") is None


# -- helpers.entity_registry.async_entries_for_device ------------------------

@contract(
    "homeassistant.helpers.entity_registry.async_entries_for_device",
    "only the named device's entries come back, and a device with none gives "
    "an empty list",
    cite="helpers/entity_registry.py -- filters registry entries by device_id",
    expect="stub",
)
def _entries_for_device():
    from homeassistant.helpers import entity_registry as er

    class _Hass:
        def __init__(self):
            self.data = {}

    hass = _Hass()
    registry = er.async_get(hass)
    registry.add("sensor.a", unique_id="a", device_id="dev1")
    registry.add("sensor.b", unique_id="b", device_id="dev2")
    registry.add("sensor.c", unique_id="c")
    mine = er.async_entries_for_device(registry, "dev1")
    assert [e.entity_id for e in mine] == ["sensor.a"]
    assert er.async_entries_for_device(registry, "dev3") == []
    # An entry seeded without a device is not anybody's.
    assert not any(e.entity_id == "sensor.c" for e in mine)


# -- components.repairs ------------------------------------------------------

@contract(
    "homeassistant.components.repairs.ConfirmRepairFlow",
    "init shows a confirm form, and confirming creates the entry",
    cite="components/repairs/issue_handler.py -- ConfirmRepairFlow.async_step_confirm",
    expect="stub",
)
def _confirm_repair_flow():
    import asyncio

    from homeassistant.components.repairs import ConfirmRepairFlow

    flow = ConfirmRepairFlow()
    shown = asyncio.run(flow.async_step_init(None))
    assert shown["type"] == "form" and shown["step_id"] == "confirm"
    created = asyncio.run(flow.async_step_confirm({}))
    assert created["type"] == "create_entry"


# -- components.recorder (#2271) ---------------------------------------------

@contract(
    "homeassistant.components.recorder.get_instance",
    "no recorder set up is a KeyError, and a set-up one is the instance on hass.data",
    cite="components/recorder/util.py -- get_instance returns hass.data[DATA_INSTANCE]",
    expect="stub",
)
def _recorder_instance():
    from homeassistant.components import recorder

    hass = type("H", (), {})()
    hass.data, hass.config = {}, type("C", (), {"components": set()})()
    assert raises(lambda: recorder.get_instance(hass))
    instance = recorder.install(hass)
    assert recorder.get_instance(hass) is instance and "recorder" in hass.config.components


@contract(
    "homeassistant.components.recorder.history.get_significant_states",
    "the window's states, the one in force at its start first and stamped at it, "
    "and none after its end",
    cite="components/recorder/history/modern.py -- get_significant_states, "
    "include_start_time_state",
    expect="stub",
)
def _history_window():
    from datetime import datetime, timedelta, timezone

    from homeassistant.components.recorder import history

    hass = type("H", (), {})()
    hass.data = {}
    t = [datetime(2026, 1, 1, h, tzinfo=timezone.utc) for h in range(4)]
    states = [type("S", (), {"state": str(i), "last_updated": at, "last_reported": at})()
              for i, at in enumerate(t)]
    history.record(hass, "sensor.x", states)
    start = t[1] + timedelta(minutes=1)
    got = history.get_significant_states(hass, start, t[3], ["sensor.x", "sensor.y"])
    assert [s.state for s in got["sensor.x"]] == ["1", "2"] and "sensor.y" not in got
    assert got["sensor.x"][0].last_updated == start and states[1].last_updated == t[1]
    bare = history.get_significant_states(
        hass, t[1] + timedelta(minutes=1), t[3], ["sensor.x"], include_start_time_state=False)
    assert [s.state for s in bare["sensor.x"]] == ["2"]


@contract(
    "homeassistant.components.recorder.history.state_changes_during_period",
    "the window's state changes carry when each was last reported, which "
    "get_significant_states does not say, and no row that changed attributes alone",
    cite="components/recorder/history/__init__.py -- _state_changed_during_period_stmt "
    "selects last_reported_ts and filters last_changed_ts == last_updated_ts",
    expect="stub",
)
def _history_changes():
    from datetime import datetime, timedelta, timezone

    from homeassistant.components.recorder import history

    hass = type("H", (), {})()
    hass.data = {}
    t = [datetime(2026, 1, 1, h, tzinfo=timezone.utc) for h in range(5)]
    later = timedelta(minutes=30)
    states = [type("S", (), {"state": value, "last_updated": at, "last_reported": at + later})()
              for value, at in zip("0112", t)]
    history.record(hass, "sensor.x", states)
    got = history.state_changes_during_period(
        hass, t[0], t[4], "sensor.x", no_attributes=True, include_start_time_state=False)
    assert [(s.state, s.last_reported - s.last_updated) for s in got["sensor.x"]] == [("1", later), ("2", later)]
    seen = history.get_significant_states(hass, t[0], t[4], ["sensor.x"])
    assert all(s.last_reported == s.last_updated for s in seen["sensor.x"])
    assert raises(lambda: history.state_changes_during_period(hass, t[0], t[4], "sensor.x"))


@contract(
    "homeassistant.components.recorder.statistics.statistics_during_period",
    "returns StatisticsRow dicts inside [start_time, end_time) with requested types and unit scaling",
    cite="components/recorder/statistics.py -- statistics_during_period 7-arg signature",
    expect="stub",
)
def _statistics_window():
    from datetime import datetime, timezone

    from homeassistant.components.recorder import statistics

    hass = type("H", (), {})()
    hass.data = {}
    t0 = datetime(2026, 1, 1, 0, tzinfo=timezone.utc).timestamp()
    statistics.record_statistics(
        hass,
        {"sensor.e": [{"start": t0, "end": t0 + 3600, "change": 1500.0, "mean": 100.0}]},
        metadata={"sensor.e": {"unit_of_measurement": "Wh", "has_sum": True}},
    )
    got = statistics.statistics_during_period(
        hass,
        datetime(2026, 1, 1, 0, tzinfo=timezone.utc),
        datetime(2026, 1, 1, 1, tzinfo=timezone.utc),
        {"sensor.e"},
        "hour",
        {"energy": "kWh"},
        {"change"},
    )
    assert len(got["sensor.e"]) == 1 and got["sensor.e"][0]["change"] == 1.5 and "mean" not in got["sensor.e"][0]


@contract(
    "homeassistant.components.recorder.statistics.get_metadata",
    "returns metadata tuple filtered by statistic_ids, statistic_type and statistic_source",
    cite="components/recorder/statistics.py -- get_metadata",
    expect="stub",
)
def _statistics_metadata():
    from homeassistant.components.recorder import statistics

    hass = type("H", (), {})()
    hass.data = {}
    statistics.record_statistics(
        hass,
        {"nuclear_whatif:se3_n": [{"start": 0.0, "mean": 30.0}]},
        metadata={"nuclear_whatif:se3_n": {"unit_of_measurement": "EUR/MWh", "source": "nuclear_whatif"}},
    )
    meta = statistics.get_metadata(hass, statistic_ids={"nuclear_whatif:se3_n"}, statistic_type="mean", statistic_source="nuclear_whatif")
    assert meta["nuclear_whatif:se3_n"][1]["unit_of_measurement"] == "EUR/MWh"


# -- helpers.entity_registry.async_entries_for_config_entry ------------------

@contract(
    "homeassistant.helpers.entity_registry.async_entries_for_config_entry",
    "only the entries belonging to that config entry are returned",
    cite="helpers/entity_registry.py -- filters registry entries by config_entry_id",
    expect="stub",
)
def _entries_for_config_entry():
    from homeassistant.helpers import entity_registry as er

    registry = er.EntityRegistry()
    registry.add("sensor.mine", unique_id="a", config_entry_id="one")
    registry.add("sensor.theirs", unique_id="b", config_entry_id="two")
    got = [e.entity_id for e in er.async_entries_for_config_entry(registry, "one")]
    assert got == ["sensor.mine"]


# -- helpers.event -----------------------------------------------------------

@contract(
    "homeassistant.helpers.event.async_track_state_change_event",
    "the returned callable removes the subscription, and twice is harmless",
    cite="helpers/event.py -- the tracker returns a remove_listener callable",
    expect="stub",
)
def _state_change_unsub():
    from homeassistant.helpers.event import async_track_state_change_event

    class _Hass:
        pass

    from homeassistant.core import callback

    hass = _Hass()
    unsub = async_track_state_change_event(hass, ["sensor.x"], callback(lambda event: None))
    assert len(hass.state_listeners) == 1
    unsub()
    assert hass.state_listeners == []
    unsub()


@contract(
    "homeassistant.helpers.event.async_track_state_change_event",
    "a plain function that is neither @callback nor a coroutine is refused",
    cite="helpers/event.py -- upstream runs such a job in an executor thread",
    expect="stub",
)
def _state_change_refuses_executor_job():
    from homeassistant.helpers.event import async_track_state_change_event

    class _Hass:
        pass

    try:
        async_track_state_change_event(_Hass(), ["sensor.x"], lambda event: None)
    except TypeError:
        return
    raise AssertionError("an untagged plain listener was accepted")


@contract(
    "homeassistant.helpers.event.async_call_later",
    "the returned callable cancels the timer, and twice is harmless",
    cite="helpers/event.py -- async_call_later returns a cancel callable",
    expect="stub",
)
def _call_later_cancel():
    from homeassistant.core import callback
    from homeassistant.helpers.event import async_call_later

    class _Hass:
        pass

    hass = _Hass()
    cancel = async_call_later(hass, 30.0, callback(lambda now: None))
    assert len(hass.timers) == 1 and hass.timers[0][0] == 30.0
    cancel()
    assert hass.timers == []
    cancel()
    try:
        async_call_later(hass, 1.0, lambda now: None)
    except TypeError:
        return
    raise AssertionError("an untagged plain timer action was accepted")


@contract(
    "homeassistant.helpers.start.async_at_started",
    "a running core calls back at once; before, the callback waits, and the returned callable cancels it, twice harmless",
    cite="helpers/start.py -- _async_at_core_state runs the job at once in the state, else listens for the event",
    expect="stub",
)
def _at_started():
    from homeassistant.core import CoreState, callback
    from homeassistant.helpers.start import async_at_started

    class _Hass:
        state = CoreState.running

    called = []
    async_at_started(_Hass(), callback(called.append))()
    assert len(called) == 1
    hass = _Hass()
    hass.state = CoreState.starting
    cancel = async_at_started(hass, callback(called.append))
    assert len(called) == 1 and len(hass.at_started) == 1
    cancel()
    cancel()
    assert hass.at_started == []


@contract(
    "homeassistant.helpers.config_validation.datetime",
    "text is read with its offset, a datetime passes, and what is none is refused",
    cite="helpers/config_validation.py -- def datetime: isinstance, parse_datetime, vol.Invalid",
)
def _cv_datetime():
    import datetime as dt

    import voluptuous as vol
    from homeassistant.helpers import config_validation as cv

    when = cv.datetime("2027-01-01 22:00:00+01:00")
    assert when == dt.datetime(2027, 1, 1, 21, tzinfo=dt.timezone.utc) and cv.datetime(when) is when
    for bad in ("soon", 5, None):
        try:
            cv.datetime(bad)
        except vol.Invalid:
            continue
        raise AssertionError(bad)


# -- helpers.dispatcher ------------------------------------------------------

@contract(
    "homeassistant.helpers.dispatcher.async_dispatcher_connect",
    "the returned callable removes the target, and twice is harmless; a plain function is refused",
    cite="helpers/dispatcher.py -- async_dispatcher_connect returns a remove_dispatcher callable",
    expect="stub",
)
def _dispatcher_unsub():
    from homeassistant.core import callback
    from homeassistant.helpers.dispatcher import async_dispatcher_connect

    class _Hass:
        pass

    hass = _Hass()
    remove = async_dispatcher_connect(hass, "sig", callback(lambda: None))
    assert len(hass.dispatchers["sig"]) == 1
    remove()
    assert hass.dispatchers["sig"] == []
    remove()
    try:
        async_dispatcher_connect(hass, "sig", lambda: None)
    except TypeError:
        return
    raise AssertionError("an untagged plain target was accepted")


@contract(
    "homeassistant.helpers.dispatcher.async_dispatcher_send",
    "a send reaches the signal's callback targets with its arguments, and no other signal's",
    cite="helpers/dispatcher.py -- async_dispatcher_send runs every target of the signal",
    expect="stub",
)
def _dispatcher_send():
    from homeassistant.core import callback
    from homeassistant.helpers.dispatcher import async_dispatcher_connect, async_dispatcher_send

    class _Hass:
        pass

    hass, got = _Hass(), []
    async_dispatcher_send(hass, "sig", 0)
    async_dispatcher_connect(hass, "sig", callback(lambda *a: got.append(("sig", a))))
    async_dispatcher_connect(hass, "other", callback(lambda *a: got.append(("other", a))))
    async_dispatcher_send(hass, "sig", 1, 2)
    assert got == [("sig", (1, 2))], got


# -- helpers.issue_registry --------------------------------------------------

@contract(
    "homeassistant.helpers.issue_registry.async_create_issue",
    "re-raising the same issue id replaces it rather than adding a second",
    cite="helpers/issue_registry.py -- async_create_issue updates an existing issue",
    expect="stub",
)
def _issue_replaces():
    from homeassistant.helpers.issue_registry import async_create_issue

    class _Hass:
        pass

    hass = _Hass()
    async_create_issue(hass, "d", "i", severity="warning")
    async_create_issue(hass, "d", "i", severity="error")
    assert len(hass.issues) == 1
    assert hass.issues[0][2]["severity"] == "error"


@contract(
    "homeassistant.helpers.issue_registry.async_create_issue",
    "stores the documentation-link kwarg so a notice can carry one",
    cite="helpers/issue_registry.py -- async_create_issue(learn_more_url=...)",
    expect="stub",
)
def _issue_stores_docs_link():
    from homeassistant.helpers.issue_registry import async_create_issue

    class _Hass:
        pass

    hass = _Hass()
    async_create_issue(hass, "d", "i", learn_more_url="https://example.invalid/doc")
    assert hass.issues[0][2]["learn_more_url"] == "https://example.invalid/doc"


@contract(
    "homeassistant.helpers.issue_registry.async_ignore_issue",
    "an ignored row stays ignored when it is created again, and a deleted one forgets it",
    cite="helpers/issue_registry.py -- async_get_or_create replaces the entry, dismissed_version kept",
    expect="stub",
)
def _issue_ignored():
    from homeassistant.helpers import issue_registry as ir

    class _Hass:
        pass

    def answer():
        return ir.async_get(hass).issues[("d", "i")].dismissed_version is not None

    hass = _Hass()
    ir.async_create_issue(hass, "d", "i", severity="warning")
    seen = [answer()]
    ir.async_ignore_issue(hass, "d", "i", True)
    ir.async_create_issue(hass, "d", "i", severity="error")
    seen.append(answer())
    ir.async_delete_issue(hass, "d", "i")
    ir.async_create_issue(hass, "d", "i", severity="warning")
    seen.append(answer())
    assert seen == [False, True, False], seen


@contract(
    "homeassistant.helpers.issue_registry.async_delete_issue",
    "deletes by (domain, issue_id) and is a no-op when there is nothing to delete",
    cite="helpers/issue_registry.py -- async_delete_issue removes the issue if present",
    expect="stub",
)
def _issue_delete():
    from homeassistant.helpers.issue_registry import async_create_issue, async_delete_issue

    class _Hass:
        pass

    hass = _Hass()
    async_delete_issue(hass, "d", "absent")
    async_create_issue(hass, "d", "i")
    async_create_issue(hass, "d", "j")
    async_delete_issue(hass, "d", "i")
    assert [issue[1] for issue in hass.issues] == ["j"]


@contract(
    "homeassistant.helpers.issue_registry.async_get",
    "the registry lists the raised issues by (domain, issue_id), and no deleted one",
    cite="helpers/issue_registry.py -- IssueRegistry.issues: dict[tuple[str, str], IssueEntry]",
    expect="stub",
)
def _issue_registry_lists():
    from homeassistant.helpers.issue_registry import async_create_issue, async_delete_issue, async_get

    class _Hass:
        pass

    hass = _Hass()
    assert list(async_get(hass).issues) == []
    async_create_issue(hass, "d", "i")
    async_create_issue(hass, "e", "i")
    async_delete_issue(hass, "d", "i")
    assert list(async_get(hass).issues) == [("e", "i")]


@contract(
    "homeassistant.helpers.update_coordinator.DataUpdateCoordinator",
    "the update interval it was constructed with is read back",
    cite="helpers/update_coordinator.py -- `self.update_interval = update_interval` "
    "through the property that stores `_update_interval_seconds`",
)
def _coordinator_update_interval():
    import asyncio
    import logging
    from datetime import timedelta

    from homeassistant.helpers.update_coordinator import DataUpdateCoordinator

    async def main():
        read = []
        for interval in (timedelta(seconds=30), timedelta(minutes=15), None):
            coordinator = DataUpdateCoordinator(
                _refresh_hass(),
                logging.getLogger("contract"),
                name="contract",
                update_interval=interval,
                config_entry=_first_refresh_entry(),
            )
            read.append(coordinator.update_interval)
        return read

    assert asyncio.run(main()) == [timedelta(seconds=30), timedelta(minutes=15), None]


# -- helpers.storage ---------------------------------------------------------
# The documents upstream's decoder refuses, and how it reads the one it keeps.
# Upstream decodes a store file with ``homeassistant.util.json.json_loads``,
# which is ``orjson.loads``; values measured with orjson 3.11.9. A bare NaN or
# Infinity token, and any number that overflows a double, is a decode error;
# an integer past the u64 range (or below the i64 range) that still fits a
# double decodes as a float.
STORE_DECODE_CASES = (
    ("NaN", '{"a": 1.5, "b": NaN}', None),
    ("Infinity", '{"a": 1.5, "b": Infinity}', None),
    ("-Infinity", '{"a": 1.5, "b": -Infinity}', None),
    ("1e400", '{"a": 1.5, "b": 1e400}', None),
    ("a 401-digit integer", '{"a": 1.5, "b": 1' + "0" * 400 + "}", None),
    ("2**64", '{"a": 1.5, "b": 18446744073709551616}', {"a": 1.5, "b": 1.8446744073709552e19}),
    ("-2**63 - 1", '{"a": -9223372036854775809}', {"a": -9.223372036854776e18}),
    ("2**64 - 1", '{"a": 18446744073709551615}', {"a": 18446744073709551615}),
    ("a healthy document", '{"a": 1.5, "b": 2.0}', {"a": 1.5, "b": 2.0}),
)


@contract(
    "homeassistant.helpers.storage.Store",
    "a document the decoder refuses is moved aside and loads as None; the "
    "rest decode as orjson reads them",
    cite="helpers/storage.py -- _async_load_data: on a JSONDecodeError the file "
    "is renamed `.corrupt.<isotime>` and None returned; util/json.py -- "
    "`json_loads = orjson.loads`",
    expect="stub",
)
def _store_decode():
    import asyncio

    from homeassistant.helpers import storage

    async def load(text):
        storage._DISK["contract_decode"] = text
        try:
            return await storage.Store(None, 1, "contract_decode").async_load()
        finally:
            gone = "contract_decode" not in storage._DISK
            storage._DISK.pop("contract_decode", None)
            got_gone.append(gone)

    def typed(doc):
        # 2**64 as an int compares equal to it as a float, so the type is
        # part of what is compared.
        return None if doc is None else {k: (v, type(v)) for k, v in doc.items()}

    got_gone: list = []
    got = [asyncio.run(load(text)) for _name, text, _want in STORE_DECODE_CASES]
    want = [want for _name, _text, want in STORE_DECODE_CASES]
    wrong = [
        name for (name, _t, w), g in zip(STORE_DECODE_CASES, got) if typed(g) != typed(w)
    ]
    assert not wrong, wrong
    # Moved aside: a refused document is gone from the store, a kept one stays.
    assert got_gone == [w is None for w in want]


@contract(
    "homeassistant.helpers.storage.Store",
    "a load at a newer major version than the code's raises "
    "UnsupportedStorageVersionError before any migration; at an older one it "
    "raises NotImplementedError with no migration, or runs the migration with "
    "the stored version and saves the result back (the stored version updates, "
    "a second load does not migrate again); an equal version returns the data",
    cite="helpers/storage.py -- _async_load_data: `if data[\"version\"] > "
    "self._max_readable_version: raise UnsupportedStorageVersionError` before "
    "`_async_migrate_func` (default raises NotImplementedError, re-raised when "
    "the major versions differ), then `await self.async_save(stored)` "
    "(round-9 #1740). The error class is in HA releases after the 2025.2.0 "
    "floor, hence expect=stub",
    expect="stub",
)
def _store_version():
    import asyncio

    from homeassistant.exceptions import HomeAssistantError
    from homeassistant.helpers import storage

    class Migrating(storage.Store):
        async def _async_migrate_func(self, old_major, old_minor, old_data):
            return {"migrated_from": old_major, **old_data}

    async def arm(cls, save_v, load_v, loads=1):
        out = []
        try:
            storage.SAVE_COUNTS.clear()
            await storage.Store(None, save_v, "contract_version").async_save({"n": 1})
            for _ in range(loads):
                try:
                    out.append(await cls(None, load_v, "contract_version").async_load())
                except storage.UnsupportedStorageVersionError:
                    out.append("Unsupported")
                except NotImplementedError:
                    out.append("NotImplementedError")
            out.append(
                (
                    storage._VERSIONS.get("contract_version"),
                    storage.SAVE_COUNTS.get("contract_version"),
                )
            )
            return out
        finally:
            storage._reset_store_disk()

    assert issubclass(storage.UnsupportedStorageVersionError, HomeAssistantError)
    got = {
        "equal": asyncio.run(arm(storage.Store, 1, 1)),
        "bumped, no migration": asyncio.run(arm(storage.Store, 1, 2)),
        "bumped, migrated, twice": asyncio.run(arm(Migrating, 1, 2, 2)),
        "downgrade, no migration": asyncio.run(arm(storage.Store, 2, 1)),
        "downgrade, migrating Store": asyncio.run(arm(Migrating, 2, 1)),
    }
    assert got == {
        "equal": [{"n": 1}, (1, 1)],
        "bumped, no migration": ["NotImplementedError", (1, 1)],
        "bumped, migrated, twice": [
            {"migrated_from": 1, "n": 1},
            {"n": 1, "migrated_from": 1},
            (2, 2),
        ],
        "downgrade, no migration": ["Unsupported", (2, 1)],
        "downgrade, migrating Store": ["Unsupported", (2, 1)],
    }, got


# -- util.dt -----------------------------------------------------------------

@contract(
    "homeassistant.util.dt.utcnow",
    "returns an aware datetime in UTC",
    cite="util/dt.py -- `return dt.datetime.now(dt.UTC)`",
)
def _dt_utcnow():
    from datetime import timezone

    from homeassistant.util.dt import utcnow

    got = utcnow()
    assert got.tzinfo is not None
    assert got.utcoffset() == timezone.utc.utcoffset(None)


@contract(
    "homeassistant.util.dt.now",
    "returns a datetime in the configured zone",
    cite="util/dt.py -- `return dt.datetime.now(time_zone or DEFAULT_TIME_ZONE)`",
)
def _dt_now():
    from zoneinfo import ZoneInfo

    from homeassistant.util import dt as dt_util

    # The zone is set here rather than read from the run, so the statement
    # holds on every provider: the old form asserted only `if` a zone was
    # configured, and the stub configures none, so it asserted nothing
    # (round-9 D1-s1-52). Both providers read DEFAULT_TIME_ZONE at call time.
    saved = dt_util.DEFAULT_TIME_ZONE
    zone = ZoneInfo("Europe/Stockholm")
    dt_util.DEFAULT_TIME_ZONE = zone
    try:
        got = dt_util.now()
    finally:
        dt_util.DEFAULT_TIME_ZONE = saved
    assert got.tzinfo is zone
    assert got.utcoffset() == zone.utcoffset(got.replace(tzinfo=None))


def _unconfigured_zone():
    """``DEFAULT_TIME_ZONE`` as ``util/dt`` sets it with no zone configured.

    A fresh copy of the loaded module, executed with ``HASTUB_TZ`` absent from
    the environment: the default case is constructed, not read off the host,
    so these contracts state the same thing under any ``HASTUB_TZ`` or ``TZ``
    (R10-SUITE-HOST-DETERMINISM). The provider's own module is the one copied,
    so the nightly lane copies upstream's.
    """
    import importlib.util
    import os

    from homeassistant.util import dt as dt_util

    saved = os.environ.pop("HASTUB_TZ", None)
    try:
        spec = importlib.util.spec_from_file_location("_dt_unconfigured", dt_util.__file__)
        fresh = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(fresh)
    finally:
        if saved is not None:
            os.environ["HASTUB_TZ"] = saved
    return fresh.DEFAULT_TIME_ZONE


def _in_default_case(fn):
    """``fn()`` with the loaded module's zone set to the unconfigured one."""
    from homeassistant.util import dt as dt_util

    saved = dt_util.DEFAULT_TIME_ZONE
    dt_util.DEFAULT_TIME_ZONE = _unconfigured_zone()
    try:
        return fn()
    finally:
        dt_util.DEFAULT_TIME_ZONE = saved


@contract(
    "homeassistant.util.dt.now",
    "returns an aware datetime when no zone has been configured",
    cite="util/dt.py -- `DEFAULT_TIME_ZONE: dt.tzinfo = dt.UTC` at module level, "
    "read by now()",
)
def _dt_now_default_aware():
    from homeassistant.util import dt as dt_util

    assert _in_default_case(dt_util.now).tzinfo is not None


@contract(
    "homeassistant.util.dt.parse_datetime",
    "an unparseable string is None rather than an exception",
    cite="util/dt.py -- parse_datetime returns None on a value it cannot read",
)
def _dt_parse():
    from homeassistant.util.dt import parse_datetime

    assert parse_datetime("not a datetime") is None
    parsed = parse_datetime("2026-01-02T03:04:05+00:00")
    assert parsed is not None and parsed.year == 2026


@contract(
    "homeassistant.util.dt.as_utc",
    "aware datetimes convert to UTC instants and naive ones attach UTC",
    cite="util/dt.py -- `if d.tzinfo is None: return d.replace(tzinfo=UTC)` "
    "and `return d.astimezone(UTC)`",
)
def _dt_as_utc():
    from datetime import datetime, timedelta, timezone
    from zoneinfo import ZoneInfo

    from homeassistant.util.dt import as_utc

    sthlm = ZoneInfo("Europe/Stockholm")
    naive = datetime(2026, 10, 25, 2, 30)  # wall clock inside the fold
    folded = naive.replace(tzinfo=sthlm, fold=1)  # CET: 01:30Z
    repeated = naive.replace(tzinfo=sthlm)  # CEST: 00:30Z
    assert as_utc(naive).tzinfo is not None
    assert as_utc(naive).utcoffset() == timedelta(0)
    # The one property the age seams depend on (#1299): the fold's two
    # 02:30 occurrences map to DIFFERENT UTC instants, so two stamps
    # sharing one ZoneInfo stop subtracting as wall clocks.
    assert as_utc(folded) == datetime(2026, 10, 25, 1, 30, tzinfo=timezone.utc)
    assert as_utc(repeated) == datetime(2026, 10, 25, 0, 30, tzinfo=timezone.utc)
    assert as_utc(folded) - as_utc(repeated) == timedelta(hours=1)
    assert as_utc(datetime(2026, 1, 2, 3, tzinfo=timezone.utc)) == datetime(
        2026, 1, 2, 3, tzinfo=timezone.utc
    )


@contract(
    "homeassistant.util.dt.DEFAULT_TIME_ZONE",
    "a zone is configured without anything being set in the environment",
    cite="util/dt.py -- `DEFAULT_TIME_ZONE: dt.tzinfo = dt.UTC` at module level",
)
def _dt_default_zone():
    # The divergence was that the stub had NO zone by default. With HASTUB_TZ
    # set it has one, so the zone read here is the unconfigured module's, or
    # this contract would report the divergence repaired whenever
    # dst_checks.py's environment leaked into the run.
    assert _unconfigured_zone() is not None


@contract(
    "homeassistant.util.dt.as_local",
    "a naive datetime is converted rather than returned unchanged",
    cite="util/dt.py -- as_local attaches DEFAULT_TIME_ZONE and converts",
    expect="real",
)
def _dt_as_local():
    from datetime import datetime

    from homeassistant.util.dt import as_local

    assert _in_default_case(lambda: as_local(datetime(2026, 1, 2, 3, 4))).tzinfo is not None


# -- core --------------------------------------------------------------------

@contract(
    "homeassistant.core.callback",
    "the decorated function is tagged so the event loop runs it inline",
    cite="core.py -- callback sets `_hass_callback` on the function and returns it",
)
def _callback_tags():
    from homeassistant.core import callback

    def _fn() -> None:
        return None

    assert getattr(callback(_fn), "_hass_callback", False) is True


@contract(
    "homeassistant.core.is_callback",
    "returns True only for @callback-decorated callables",
    cite="core.py -- is_callback checks getattr(func, '_hass_callback', False) is True",
)
def _is_callback_checks():
    from homeassistant.core import callback, is_callback

    def _plain() -> None:
        return None

    assert is_callback(_plain) is False
    assert is_callback(callback(_plain)) is True


# -- data_entry_flow.section -------------------------------------------------

@contract(
    "homeassistant.data_entry_flow.section",
    "presentation config lands on options, not on config, and collapsed defaults to False",
    cite="data_entry_flow.py -- `self.options = self.CONFIG_SCHEMA(options or {})`",
)
def _section_options():
    import voluptuous as vol

    from homeassistant.data_entry_flow import section

    grouped = section(vol.Schema({vol.Optional("a"): str}))
    assert grouped.options == {"collapsed": False}
    # Every selector in helpers/selector.py exposes `config`; a section does
    # not, which is what made a capture reading only `config` record None for a
    # section and never look inside it (#516).
    assert not hasattr(grouped, "config")
    assert section(vol.Schema({}), {"collapsed": True}).options["collapsed"] is True


@contract(
    "homeassistant.data_entry_flow.section",
    "the inner schema is kept as an attribute rather than merged into the parent",
    cite="data_entry_flow.py -- `self.schema = schema`; section.__call__ validates through it",
)
def _section_schema():
    import voluptuous as vol

    from homeassistant.data_entry_flow import section

    inner = vol.Schema({vol.Optional("a"): str})
    grouped = section(inner)
    assert grouped.schema is inner
    assert grouped({"a": "x"}) == {"a": "x"}


@contract(
    "homeassistant.data_entry_flow.section",
    "an unknown presentation option is refused",
    cite="data_entry_flow.py -- CONFIG_SCHEMA allows `collapsed` alone",
)
def _section_unknown_option():
    import voluptuous as vol

    from homeassistant.data_entry_flow import section

    assert raises(lambda: section(vol.Schema({}), {"collapsed": False, "nope": 1}))


# -- components.sensor.SensorEntity ------------------------------------------
# expect="stub": upstream's SensorEntity.state evaluates unit_of_measurement
# before the enum block, and that property reaches the entity platform's
# translations. See the inventory entry for the promotion path.

@contract(
    "homeassistant.components.sensor.SensorEntity",
    "a state outside the declared options raises, on every read",
    cite="components/sensor/__init__.py -- `if options and value not in options: raise ValueError`",
    expect="stub",
)
def _sensor_enum_refuses():
    from homeassistant.components.sensor import SensorDeviceClass, SensorEntity

    class _S(SensorEntity):
        _attr_device_class = SensorDeviceClass.ENUM
        _attr_options = ["idle", "heating"]
        native_value = "heating"

    assert _S().state == "heating"
    _S.native_value = "melting"
    assert raises(lambda: _S().state)


@contract(
    "homeassistant.components.sensor.SensorEntity",
    "None short-circuits before the options check, so an unavailable enum sensor is unknown",
    cite="components/sensor/__init__.py -- `if value is None: return None` precedes the enum block",
    expect="stub",
)
def _sensor_enum_none():
    from homeassistant.components.sensor import SensorDeviceClass, SensorEntity

    class _S(SensorEntity):
        _attr_device_class = SensorDeviceClass.ENUM
        _attr_options = ["idle"]
        native_value = None

    assert _S().state is None


@contract(
    "homeassistant.components.sensor.SensorEntity",
    "options without the enum device class raise, and a unit on a non-numeric class raises",
    cite="components/sensor/__init__.py -- the 'providing enum options, but' and unit refusals",
    expect="stub",
)
def _sensor_enum_misdeclared():
    from homeassistant.components.sensor import SensorDeviceClass, SensorEntity

    class _NoClass(SensorEntity):
        _attr_options = ["idle"]
        native_value = "idle"

    assert raises(lambda: _NoClass().state)

    class _United(SensorEntity):
        _attr_device_class = SensorDeviceClass.ENUM
        _attr_options = ["idle"]
        _attr_native_unit_of_measurement = "kWh"
        native_value = "idle"

    assert raises(lambda: _United().state)


# -- the three public pass-throughs (#947) ------------------------------------
# The stub's platform bases declared no device_class / state_class /
# entity_category property, so getattr(ent, "device_class") was None for
# EVERY entity regardless of what the tree declared, and any instrument check
# keyed on the public property read zero vacuously -- six of D8 round 4's
# check classes did, which is the #947 finding. These contracts pin the reads
# to upstream's own semantics: _attr_* when the attribute exists, else None.
# expect="both" because nothing here needs a running hass, so the nightly
# real-Home-Assistant lane executes the same statement against upstream.

@contract(
    "homeassistant.components.sensor.SensorEntity",
    "device_class reads _attr_device_class through the public property",
    cite="components/sensor/__init__.py -- the device_class cached_property returns _attr_device_class when set",
)
def _sensor_device_class_read():
    from homeassistant.components.sensor import SensorDeviceClass, SensorEntity

    class _D(SensorEntity):
        _attr_device_class = SensorDeviceClass.POWER

    assert _D().device_class == SensorDeviceClass.POWER
    assert SensorEntity().device_class is None


@contract(
    "homeassistant.components.sensor.SensorEntity",
    "state_class reads _attr_state_class through the public property",
    cite="components/sensor/__init__.py -- the state_class cached_property returns _attr_state_class when set",
)
def _sensor_state_class_read():
    from homeassistant.components.sensor import SensorEntity, SensorStateClass

    class _M(SensorEntity):
        _attr_state_class = SensorStateClass.MEASUREMENT

    assert _M().state_class == SensorStateClass.MEASUREMENT
    assert SensorEntity().state_class is None


@contract(
    "homeassistant.components.binary_sensor.BinarySensorEntity",
    "device_class reads _attr_device_class through the public property",
    cite="components/binary_sensor/__init__.py -- the device_class cached_property returns _attr_device_class when set",
)
def _binary_sensor_device_class_read():
    from homeassistant.components.binary_sensor import (
        BinarySensorDeviceClass,
        BinarySensorEntity,
    )

    class _P(BinarySensorEntity):
        _attr_device_class = BinarySensorDeviceClass.PROBLEM

    assert _P().device_class == BinarySensorDeviceClass.PROBLEM
    assert BinarySensorEntity().device_class is None


@contract(
    "homeassistant.helpers.entity.Entity",
    "entity_category reads _attr_entity_category through the public property",
    cite="helpers/entity.py -- the entity_category cached_property returns _attr_entity_category when set",
)
def _entity_category_read():
    from homeassistant.helpers.entity import Entity, EntityCategory

    class _E(Entity):
        _attr_entity_category = EntityCategory.DIAGNOSTIC

    assert _E().entity_category == EntityCategory.DIAGNOSTIC
    assert Entity().entity_category is None


@contract(
    "homeassistant.helpers.entity.Entity",
    "async_added_to_hass is a coroutine hook, async_on_remove takes one callable, async_write_ha_state is @callback",
    cite="helpers/entity.py -- Entity.async_added_to_hass and Entity.async_on_remove",
)
def _entity_lifecycle_hooks():
    import inspect

    from homeassistant.helpers.entity import Entity

    assert inspect.iscoroutinefunction(Entity.async_added_to_hass)
    assert list(inspect.signature(Entity.async_on_remove).parameters) == ["self", "func"]
    assert getattr(Entity.async_write_ha_state, "_hass_callback", False)  # a loop callback a dispatcher runs


@contract(
    "homeassistant.helpers.entity.Entity",
    "every platform entity base resolves entity_category",
    cite="components/<domain>/__init__.py -- each platform entity derives from Entity",
)
def _entity_category_every_platform():
    from homeassistant.components.binary_sensor import BinarySensorEntity
    from homeassistant.components.button import ButtonEntity
    from homeassistant.components.climate import ClimateEntity
    from homeassistant.components.datetime import DateTimeEntity
    from homeassistant.components.sensor import SensorEntity
    from homeassistant.components.switch import SwitchEntity
    from homeassistant.helpers.entity import EntityCategory

    for base in (
        SensorEntity,
        BinarySensorEntity,
        ButtonEntity,
        ClimateEntity,
        DateTimeEntity,
        SwitchEntity,
    ):
        probe = type("P", (base,), {"_attr_entity_category": EntityCategory.CONFIG})
        assert probe().entity_category == EntityCategory.CONFIG, base.__name__


# -- components.ai_task -------------------------------------------------------
# FLOOR FACT (Home Assistant 2025.6.0, wheel sha1 ab8e0f3e28de6588d37dac4a29c5fa9d57b573c9):
# ai_task is not in the install, and listing it in manifest after_dependencies
# does not fail setup. In bootstrap.py:799-801 after-dependencies resolve with
# ignore_exceptions=True (loader.py:1579-1582 `if ignore_exceptions: continue`).
# In bootstrap.py:865-867 they are intersected with the integrations being set up.
# In setup.py:224-226 an after-dependency not in `to_be_loaded` is skipped. Production
# therefore carries the upstream names as literals (const.AI_TASK_*), and the
# literals are pinned to these contracts by tests/entities.py, offline.

def _ai_task():
    """The upstream constants module, or None where the integration does not exist.

    Loaded from its own file: importing the package pulls in the conversation
    stack, which a bare install lacks, and const.py needs none of it.
    """
    import importlib.util

    spec = importlib.util.find_spec("homeassistant.components.ai_task")
    if spec is None:
        assert _release_order(upstream_version()) <= _release_order(UPSTREAM), (
            "ai_task is missing from a Home Assistant newer than the floor"
        )
        return None
    origin = Path(spec.origin)
    if spec.submodule_search_locations:
        origin = origin.parent / "const.py"
    loaded = importlib.util.spec_from_file_location("_hpo_ai_task_const", origin)
    module = importlib.util.module_from_spec(loaded)
    loaded.loader.exec_module(module)
    return module


@contract(
    "homeassistant.components.ai_task.DOMAIN",
    "the domain is ai_task",
    cite="components/ai_task/const.py -- DOMAIN: Final = 'ai_task'; absent at the 2025.6.0 floor",
)
def _ai_task_domain():
    module = _ai_task()
    assert module is None or module.DOMAIN == "ai_task"


@contract(
    "homeassistant.components.ai_task.SERVICE_GENERATE_DATA",
    "the generate-data service is generate_data",
    cite="components/ai_task/const.py -- SERVICE_GENERATE_DATA = 'generate_data'",
)
def _ai_task_service():
    module = _ai_task()
    assert module is None or module.SERVICE_GENERATE_DATA == "generate_data"


@contract(
    "homeassistant.components.ai_task.AITaskEntityFeature",
    "GENERATE_DATA is bit 1 and the four members are 1, 2, 4, 8",
    cite="components/ai_task/const.py -- class AITaskEntityFeature(IntFlag)",
)
def _ai_task_feature():
    module = _ai_task()
    members = None if module is None else {m.name: int(m.value) for m in module.AITaskEntityFeature}
    assert members is None or members == {"GENERATE_DATA": 1, "SUPPORT_ATTACHMENTS": 2, "GENERATE_IMAGE": 4, "EVALUATE": 8}


@contract(
    "homeassistant.components.ai_task.GENERATE_DATA_SCHEMA",
    "task_name and instructions are required and an unknown key is refused",
    cite="components/ai_task/services.py -- generate_data schema: Required task_name, "
         "instructions; Optional entity_id, structure, attachments",
    expect="stub",
)
def _ai_task_schema():
    from homeassistant.components.ai_task import GENERATE_DATA_SCHEMA

    good = {"task_name": "t", "instructions": "i"}
    GENERATE_DATA_SCHEMA(good)
    assert raises(lambda: GENERATE_DATA_SCHEMA({"instructions": "i"}))
    assert raises(lambda: GENERATE_DATA_SCHEMA({"task_name": "t"}))
    assert raises(lambda: GENERATE_DATA_SCHEMA({**good, "llm_api": "assist"}))


# The structure assistant.suggest_structure(keys) hands generate_data, copied
# because this file is mounted alone in the container and must not import the
# package. The test tests/entities.py asserts the copy equals suggest_structure for both
# key sets, so a change there is refused until this one follows.
def _suggest_structure(keys):
    return {
        "format": {"required": True, "selector": {"select": {"options": ["hpo-suggest/1"]}}},
        "items": {
            "required": True,
            "selector": {
                "object": {
                    "multiple": True,
                    "fields": {
                        "key": {"required": True, "selector": {"select": {"options": list(keys)}}},
                        "reason": {"required": True, "selector": {"text": {}}},
                        "value_number": {"selector": {"number": {}}},
                        "value_boolean": {"selector": {"boolean": {}}},
                        "value_text": {"selector": {"text": {}}},
                    },
                }
            },
        },
    }


def _selectors_of(structure) -> list:
    found = []
    for field in structure.values():
        selector = field["selector"]
        found.append(selector)
        for sub in (next(iter(selector.values())) or {}).get("fields", {}).values():
            found.append(sub["selector"])
    return found


# The ai_task_entity field of services.yaml suggest_settings. No
# supported_features filter: at the floor its string names a module that is not
# there and the selector is refused (see _ai_task_filter_needs_module).
SERVICES_AI_TASK_SELECTOR = {"entity": {"domain": "ai_task"}}


@contract(
    "homeassistant.helpers.selector.validate_selector",
    "every selector of the generate_data structure validates and builds",
    cite="components/ai_task/services.py -- STRUCTURE_FIELD_SCHEMA: Required selector: "
         "selector.validate_selector; helpers/selector.py -- validate_selector, selector",
    expect="real",
)
def _ai_task_structure_selectors():
    from homeassistant.helpers import selector

    from itertools import chain

    structures = (_suggest_structure(["a", "b"]), _suggest_structure(["x", "y", "z"]))
    selectors = list(chain.from_iterable(_selectors_of(s) for s in structures))
    assert len(selectors) == 14
    if _ai_task() is None:
        # No generate_data to send a structure to: the 2025.6.0 floor's object
        # selector has no fields or multiple key, and nothing builds one there.
        assert raises(lambda: selector.validate_selector(selectors[1]))
        return
    for config in selectors:
        selector.validate_selector(config)
        selector.selector(config)


def _services_yaml_selectors() -> list:
    """Every ``fields.*.selector`` of the repository's services.yaml, or [] where it is not mounted."""
    import yaml

    path = Path(__file__).resolve().parent.parent / "custom_components" / "heatpump_optimizer" / "services.yaml"
    if not path.is_file():
        return []
    catalog = yaml.safe_load(path.read_text(encoding="utf-8"))
    return [
        spec["selector"]
        for body in catalog.values()
        for spec in (body.get("fields") or {}).values()
        if spec and "selector" in spec
    ]


@contract(
    "homeassistant.helpers.selector.validate_selector",
    "the ai_task_entity selector and every selector in services.yaml validate",
    cite="helpers/selector.py -- validate_selector; entity selector config, domain",
    expect="real",
)
def _services_selectors_validate():
    from homeassistant.helpers import selector

    for config in [SERVICES_AI_TASK_SELECTOR, *_services_yaml_selectors()]:
        selector.validate_selector(config)


@contract(
    "homeassistant.helpers.selector.validate_selector",
    "a supported_features filter naming ai_task is refused exactly where the module cannot be imported",
    cite="helpers/selector.py -- _validate_supported_feature imports the named module and "
         "raises Invalid('Unknown supported feature ...') on failure",
    expect="real",
)
def _ai_task_filter_needs_module():
    import importlib

    from homeassistant.helpers import selector

    # The shape assistant_flow.ai_task_entity_selector builds: under ``filter``,
    # since the legacy top-level schema refuses supported_features whether or
    # not the module imports, which would make this contract pass vacuously.
    config = {
        "entity": {
            "filter": [
                {
                    "domain": "ai_task",
                    "supported_features": ["ai_task.AITaskEntityFeature.GENERATE_DATA"],
                }
            ]
        }
    }
    try:
        importlib.import_module("homeassistant.components.ai_task")
        importable = True
    except ImportError:
        importable = False
    assert raises(lambda: selector.validate_selector(config)) == (not importable)


# ---------------------------------------------------------------------------
# probes
# ---------------------------------------------------------------------------
# A probe reads a value out of whichever provider is loaded. Neither run
# compares anything: --compare does that over the two reports, which is what
# lets a transcribed roster be MEASURED against upstream rather than
# remembered. `rel` says how the stub's value must relate to the real one.

PROBES: list = []


def probe(name: str, *, rel: str):
    """``rel`` is 'subset' (stub's members are upstream's) or 'equal'."""

    def register(fn):
        PROBES.append((name, rel, fn))
        return fn

    return register


def _members(cls) -> dict:
    return {
        k: v
        for k, v in vars(cls).items()
        if not k.startswith("_") and isinstance(v, (str, int)) and not callable(v)
    }


@probe("const.Platform", rel="subset")
def _p_platform():
    from homeassistant.const import Platform

    return {k: str(v) for k, v in _members(Platform).items()}


@probe("components.sensor.SensorDeviceClass", rel="subset")
def _p_sensor_device_class():
    from homeassistant.components.sensor import SensorDeviceClass

    return {k: str(v) for k, v in _members(SensorDeviceClass).items()}


@probe("components.sensor.SensorStateClass", rel="subset")
def _p_sensor_state_class():
    from homeassistant.components.sensor import SensorStateClass

    return {k: str(v) for k, v in _members(SensorStateClass).items()}


@probe("components.sensor.DEVICE_CLASS_STATE_CLASSES", rel="subset_of_keys_equal_values")
def _p_device_class_state_classes():
    from homeassistant.components.sensor import DEVICE_CLASS_STATE_CLASSES

    return {str(k): sorted(str(v) for v in vals) for k, vals in DEVICE_CLASS_STATE_CLASSES.items()}


@probe("components.sensor.NON_NUMERIC_DEVICE_CLASSES", rel="subset")
def _p_non_numeric():
    from homeassistant.components.sensor import NON_NUMERIC_DEVICE_CLASSES

    return {str(v): str(v) for v in NON_NUMERIC_DEVICE_CLASSES}


@probe("components.binary_sensor.BinarySensorDeviceClass", rel="subset")
def _p_binary_sensor_device_class():
    from homeassistant.components.binary_sensor import BinarySensorDeviceClass

    return {k: str(v) for k, v in _members(BinarySensorDeviceClass).items()}


@probe("components.climate.HVACMode", rel="subset")
def _p_hvac_mode():
    from homeassistant.components.climate import HVACMode

    return {k: str(v) for k, v in _members(HVACMode).items()}


@probe("components.climate.HVACAction", rel="subset")
def _p_hvac_action():
    from homeassistant.components.climate import HVACAction

    return {k: str(v) for k, v in _members(HVACAction).items()}


@probe("components.climate.ClimateEntityFeature", rel="subset")
def _p_climate_features():
    from homeassistant.components.climate import ClimateEntityFeature

    return {k: int(v) for k, v in _members(ClimateEntityFeature).items()}


@probe("config_entries.ConfigEntryState", rel="subset")
def _p_config_entry_state():
    from homeassistant.config_entries import ConfigEntryState

    return {member.name: str(member.value) for member in ConfigEntryState}


@probe("config_entries.SOURCE_RECONFIGURE", rel="equal")
def _p_source_reconfigure():
    from homeassistant.config_entries import SOURCE_RECONFIGURE

    return str(SOURCE_RECONFIGURE)


@probe("helpers.storage: how a stored document decodes", rel="equal")
def _p_store_decode():
    # The fidelity half of the stub-only Store decode contract, executed
    # against upstream: the real provider reads each case through the decoder
    # its Store uses (a decode error is the None _async_load_data returns),
    # the stub through its Store, and --compare wants the same answers.
    import asyncio

    if provider_name() == "real":
        from homeassistant.util.json import json_loads

        def load(text):
            try:
                return json_loads(text)
            except ValueError:  # orjson.JSONDecodeError is one
                return None

    else:
        from homeassistant.helpers import storage

        def load(text):
            storage._DISK["probe_decode"] = text
            try:
                return asyncio.run(storage.Store(None, 1, "probe_decode").async_load())
            finally:
                storage._DISK.pop("probe_decode", None)

    return {name: repr(load(text)) for name, text, _want in STORE_DECODE_CASES}


@probe("components.diagnostics.REDACTED", rel="equal")
def _p_redacted():
    from homeassistant.components.diagnostics import REDACTED

    return str(REDACTED)


@probe("helpers.entity.EntityCategory", rel="subset")
def _p_entity_category():
    from homeassistant.helpers.entity import EntityCategory

    return {k: str(v) for k, v in _members(EntityCategory).items()}


@probe("helpers.device_registry.DeviceEntryType", rel="subset")
def _p_device_entry_type():
    from homeassistant.helpers.device_registry import DeviceEntryType

    return {k: str(v) for k, v in _members(DeviceEntryType).items()}


@probe("helpers.issue_registry.IssueSeverity", rel="subset")
def _p_issue_severity():
    from homeassistant.helpers.issue_registry import IssueSeverity

    return {k: str(v) for k, v in _members(IssueSeverity).items()}


@probe("helpers.selector.NumberSelectorMode", rel="subset")
def _p_number_mode():
    from homeassistant.helpers.selector import NumberSelectorMode

    return {k: str(v) for k, v in _members(NumberSelectorMode).items()}


@probe("helpers.selector.SelectSelectorMode", rel="subset")
def _p_select_mode():
    from homeassistant.helpers.selector import SelectSelectorMode

    return {k: str(v) for k, v in _members(SelectSelectorMode).items()}


@probe("helpers.selector.TextSelectorType", rel="subset")
def _p_text_type():
    from homeassistant.helpers.selector import TextSelectorType

    return {k: str(v) for k, v in _members(TextSelectorType).items()}


@probe("core.SupportsResponse", rel="subset")
def _p_supports_response():
    from homeassistant.core import SupportsResponse

    return {k: str(v) for k, v in _members(SupportsResponse).items()}


@probe("const.units", rel="subset")
def _p_units():
    from homeassistant import const

    out = {}
    for group in (
        "UnitOfSpeed",
        "UnitOfPower",
        "UnitOfEnergy",
        "UnitOfTemperature",
        "UnitOfVolume",
    ):
        for name, value in _members(getattr(const, group)).items():
            out[f"{group}.{name}"] = str(value)
    out["PERCENTAGE"] = str(const.PERCENTAGE)
    out["ATTR_TEMPERATURE"] = str(const.ATTR_TEMPERATURE)
    out["ATTR_ASSUMED_STATE"] = str(const.ATTR_ASSUMED_STATE)
    out["CONF_NAME"] = str(const.CONF_NAME)
    out["EVENT_HOMEASSISTANT_STOP"] = str(const.EVENT_HOMEASSISTANT_STOP)
    out["EVENT_HOMEASSISTANT_STARTED"] = str(const.EVENT_HOMEASSISTANT_STARTED)
    return out


# ---------------------------------------------------------------------------
# provider
# ---------------------------------------------------------------------------


def upstream_version() -> str | None:
    """The real package's version, or None when the stub is what was imported."""
    from homeassistant import const

    return getattr(const, "__version__", None)


def _release_order(version: str | None) -> tuple[int, ...]:
    """A Home Assistant version's release order: its leading numbers, ``()`` for none."""
    numbers = []
    for part in (version or "").split("."):
        digits = "".join(itertools.takewhile(str.isdigit, part))
        if not digits:
            break
        numbers.append(int(digits))
    return tuple(numbers)


def provider_name() -> str:
    """Which Home Assistant is on the path.

    Read from the package rather than from a flag: a run that BELIEVED it had
    the real thing and did not would be the same defect one level up.
    ``homeassistant.const.__version__`` exists only in the real distribution --
    the stub's const carries the members the integration imports and nothing
    else, and the completeness check below refuses a stub that grows one.
    """
    from homeassistant import const

    return "real" if hasattr(const, "__version__") else "stub"


def _assert_lines(fn) -> set[int]:
    import inspect
    import textwrap

    lines, first = inspect.getsourcelines(fn)
    tree = ast.parse(textwrap.dedent("".join(lines)))
    return {n.lineno + first - 1 for n in ast.walk(tree) if isinstance(n, ast.Assert)}


def _run_one(fn) -> tuple[bool, str]:
    """Run one contract; a pass that reached none of its asserts is a failure.

    A contract whose assertions sit behind a condition the provider does not
    meet passes by asserting nothing (P11): round-9 D1-s1-52's ``now`` contract
    asserted only when a zone was configured, and the stub configures none.
    """
    wanted, reached = _assert_lines(fn), set()
    filename = fn.__code__.co_filename

    def tracer(frame, event, _arg):
        if frame.f_code.co_filename != filename:
            return None
        if event == "line" and frame.f_lineno in wanted:
            reached.add(frame.f_lineno)
        return tracer

    previous = sys.gettrace()
    sys.settrace(tracer)
    try:
        fn()
    except Exception as err:  # noqa: BLE001 - any failure is a failure
        return False, f"{type(err).__name__}: {err}"
    finally:
        sys.settrace(previous)
    if wanted and not reached:
        return False, f"vacuous: reached none of its {len(wanted)} assertions"
    return True, ""


def _run_hooked(report: Report) -> None:
    report.section("contracts re-run under the stub's own test hooks")
    ran = 0
    for hook, (fed, states) in HOOKS.items():
        for state, enter, leave in states():
            for symbol, name, _cite, expect, fn in CONTRACTS:
                if symbol not in fed or expect != "both":
                    continue
                enter()
                try:
                    passed, detail = _run_one(fn)
                finally:
                    leave()
                ran += 1
                report.check(f"{symbol.split('homeassistant.')[-1]}: {name}  ({state})", passed, detail)
    report.check("the hook re-runs ran", ran > 0, "no contract of a fed symbol was found")


def _run_contracts(report: Report, provider: str) -> None:
    version = upstream_version()
    newer = provider == "real" and version is not None and version != UPSTREAM
    report.section(
        f"contracts against the {provider} provider"
        + (f" (Home Assistant {version}, NEWER than the {UPSTREAM} floor)" if newer else "")
    )
    for symbol, name, _cite, expect, fn in CONTRACTS:
        label = f"{symbol.split('homeassistant.')[-1]}: {name}"
        passed, detail = _run_one(fn)
        if expect == "stub":
            # Pins the stub's own behaviour where upstream's equivalent needs a
            # running hass. Nothing to say against the real provider, and
            # saying it anyway would be a check that cannot fail.
            if provider == "stub":
                report.check(f"{label}  (stub-only)", passed, detail)
            else:
                report.note(f"{label} -- not runnable against real Home Assistant")
        elif expect == "both" and newer and (symbol, name) in UPSTREAM_DRIFT:
            # Recorded drift: at a version past the floor this MUST fail, and a
            # pass means the record is stale rather than that all is well.
            report.check(
                f"{label} -- still drifted at {version}",
                not passed,
                f"this now holds again at {version}: drop it from UPSTREAM_DRIFT",
            )
        elif expect == "both":
            report.check(label, passed, detail)
        elif provider == "real":
            report.check(label, passed, detail + "  (expect=real)")
        else:
            # An expect="real" contract states upstream behaviour the stub is
            # recorded as NOT having. It passing here means the stub was
            # repaired and its DIVERGENT entry is now false, so this is the
            # direction that fires when somebody fixes the stub quietly.
            report.check(
                f"{label} -- still divergent under the stub",
                not passed,
                "the stub now satisfies this: promote its inventory entry to "
                "FAITHFUL and change expect to 'both'",
            )


def _run_probes(provider: str) -> dict:
    values = {}
    for name, rel, fn in PROBES:
        try:
            values[name] = {"rel": rel, "value": fn()}
        except Exception as err:  # noqa: BLE001
            values[name] = {"rel": rel, "error": f"{type(err).__name__}: {err}"}
    return {"provider": provider, "upstream": UPSTREAM, "version": upstream_version(), "probes": values}


# ---------------------------------------------------------------------------
# completeness: the part that is not one more repaired symbol
# ---------------------------------------------------------------------------


def stub_root() -> Path:
    """Where the stub package that got imported actually lives.

    Located through the imported package rather than from this file's position
    in the tree, because the real-Home-Assistant lane mounts the two somewhere
    else entirely -- ``/opt/hpo/ha_contract.py`` beside ``/opt/hpo/hastub``.
    A path guessed from ``__file__`` resolves to nothing there, and an empty
    walk would report all 90 inventory entries as stale.
    """
    import homeassistant

    return Path(homeassistant.__path__[0])


def stub_symbols() -> dict[str, set[str]]:
    """Module-level public names the stub declares, by module, read by AST.

    Parsed rather than imported so the answer does not depend on import-time
    side effects, and so a module that fails to import is still inventoried
    rather than silently dropping out of the completeness check.
    """
    root = stub_root()
    found: dict[str, set[str]] = {}
    for path in sorted(root.rglob("*.py")):
        rel = path.relative_to(root.parent).with_suffix("")
        parts = list(rel.parts)
        if parts[-1] == "__init__":
            parts.pop()
        module = ".".join(parts)
        names: set[str] = set()
        for node in ast.parse(path.read_text()).body:
            if isinstance(node, (ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)):
                names.add(node.name)
            elif isinstance(node, ast.Assign):
                names.update(
                    t.id for t in node.targets if isinstance(t, ast.Name)
                )
            elif isinstance(node, ast.AnnAssign) and isinstance(node.target, ast.Name):
                names.add(node.target.id)
        names = {n for n in names if not n.startswith("_")}
        if names:
            found[module] = names
    return found


def _check_inventory(report: Report) -> None:
    report.section("inventory completeness")
    declared = stub_symbols()
    live = {f"{module}.{name}" for module, names in declared.items() for name in names}

    undispositioned = sorted(live - set(INVENTORY))
    report.check(
        "every public stub symbol has a disposition",
        not undispositioned,
        f"no inventory entry: {undispositioned}",
    )
    stale = sorted(set(INVENTORY) - live)
    report.check(
        "every inventory entry still names a live stub symbol",
        not stale,
        f"gone from the stub: {stale}",
    )
    bad = sorted(k for k, e in INVENTORY.items() if e.disposition not in DISPOSITIONS)
    report.check("every disposition is a declared one", not bad, f"{bad}")

    contracted = {symbol for symbol, _n, _c, expect, _f in CONTRACTS if expect == "both"}
    uncontracted = sorted(
        k for k, e in INVENTORY.items() if e.disposition == FAITHFUL and k not in contracted
    )
    report.check(
        "every FAITHFUL symbol carries at least one contract",
        not uncontracted,
        f"claimed faithful with nothing checking it: {uncontracted}",
    )

    stub_only = {symbol for symbol, _n, _c, expect, _f in CONTRACTS if expect == "stub"}
    unpinned = sorted(
        k for k, e in INVENTORY.items() if e.disposition == UNVERIFIED and k not in stub_only
    )
    report.check(
        "every UNVERIFIED symbol is at least pinned against the stub",
        not unpinned,
        f"behaviour claimed with nothing pinning it: {unpinned}",
    )

    real_only = {symbol for symbol, _n, _c, expect, _f in CONTRACTS if expect == "real"}
    unproved = sorted(
        k for k, e in INVENTORY.items() if e.disposition == DIVERGENT and k not in real_only
    )
    report.check(
        "every DIVERGENT symbol carries a contract stating upstream's behaviour",
        not unproved,
        f"divergence claimed with nothing measuring it: {unproved}",
    )
    unissued = sorted(k for k, e in INVENTORY.items() if e.disposition == DIVERGENT and not e.issue)
    report.check("every DIVERGENT symbol names the issue tracking it", not unissued, f"{unissued}")


def stub_dropped() -> dict[str, set[str]]:
    """Parameters each stub function accepts and never reads, by inventory key."""
    root = stub_root()
    found: dict[str, set[str]] = {}
    for path in sorted(root.rglob("*.py")):
        rel = path.relative_to(root.parent).with_suffix("")
        parts = [p for p in rel.parts if p != "__init__"]
        tree = ast.parse(path.read_text())
        owners = [(n.name, n) for n in tree.body if isinstance(n, ast.ClassDef)]
        owners += [(None, tree)]
        for owner, scope in owners:
            nodes = ast.walk(scope) if owner else tree.body
            for fn in nodes:
                if not isinstance(fn, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    continue
                a = fn.args
                params = [x.arg for x in a.posonlyargs + a.args + a.kwonlyargs]
                params += [x.arg for x in (a.vararg, a.kwarg) if x]
                read = {n.id for st in fn.body for n in ast.walk(st) if isinstance(n, ast.Name)}
                unread = {x for x in params if x not in ("self", "cls") and x not in read}
                if unread:
                    key = ".".join(parts + [owner or fn.name])
                    found.setdefault(key, set()).update(unread)
    return found


def _check_dropped(report: Report) -> None:
    report.section("parameters the stub accepts and drops")
    measured = stub_dropped()
    undeclared = sorted(
        f"{k}({x})" for k, xs in measured.items() for x in xs if x not in DROPPED.get(k, ())
    )
    report.check(
        "every parameter the stub drops is declared",
        not undeclared,
        f"{undeclared}: a caller passing it is answered as if it had not. "
        "Model it, or declare the drop in DROPPED",
    )
    stale = sorted(
        f"{k}({x})" for k, xs in DROPPED.items() for x in xs if x not in measured.get(k, set())
    )
    report.check("every declared drop is still dropped", not stale, f"{stale}")
    report.check("the drop scan read the stub", bool(measured), "no stub function scanned")


def _check_declared_absences(report: Report) -> None:
    report.section("declared simplifications are still simplifications")
    import importlib

    appeared = []
    for key, entry in INVENTORY.items():
        if not entry.absent:
            continue
        module_path, _, name = key.rpartition(".")
        obj = getattr(importlib.import_module(module_path), name)
        for member in entry.absent:
            if hasattr(obj, member):
                appeared.append(f"{key}.{member}")
    report.check(
        "no member declared absent has appeared",
        not appeared,
        f"{appeared}: the stub gained behaviour its inventory entry denies. "
        "Promote the entry and give it a contract",
    )


def _print_inventory() -> None:
    counts = {d: 0 for d in DISPOSITIONS}
    for entry in INVENTORY.values():
        counts[entry.disposition] += 1
    print("\n-- inventory")
    print(
        f"  {len(INVENTORY)} symbols: "
        + ", ".join(f"{counts[d]} {d}" for d in DISPOSITIONS)
        + f"; {len(UNMODELLED)} unmodelled upstream areas"
    )
    for disposition in DISPOSITIONS:
        for key, entry in sorted(INVENTORY.items()):
            if entry.disposition == disposition:
                tag = f" ({entry.issue})" if entry.issue else ""
                print(f"       {disposition:<10} {key}{tag}")


# ---------------------------------------------------------------------------
# --compare: the two reports, held against each other
# ---------------------------------------------------------------------------


def _excuse_since(report: Report, probe: str, mine: dict, theirs: dict, version: str | None) -> dict:
    """``mine`` less the STUB_SINCE members ``version`` predates and lacks.

    One the release predates but upstream already has is a stale record and
    fails here; a report naming no version excuses nothing.
    """
    kept = dict(mine)
    for (name, member), since in sorted(STUB_SINCE.items()):
        if name != probe or member not in kept or not version or _release_order(version) >= _release_order(since):
            continue
        if member in theirs:
            report.check(
                f"{probe}.{member} is absent upstream before {since}",
                False,
                f"Home Assistant {version} already has it: correct its STUB_SINCE release",
            )
            continue
        del kept[member]
    return kept


def _compare(report: Report, stub: dict, real: dict) -> None:
    report.section("probes: the stub's values against real Home Assistant's")
    if stub.get("provider") != "stub" or real.get("provider") != "real":
        report.check(
            "the two reports are one stub run and one real run",
            False,
            f"got {stub.get('provider')} and {real.get('provider')}",
        )
        return
    report.check("the two reports are one stub run and one real run", True)

    for name, entry in sorted(stub["probes"].items()):
        counterpart = real["probes"].get(name)
        if counterpart is None:
            report.check(f"{name} exists upstream", False, "the real run has no such probe")
            continue
        if "error" in counterpart:
            report.check(f"{name} reads upstream", False, counterpart["error"])
            continue
        if "error" in entry:
            report.check(f"{name} reads the stub", False, entry["error"])
            continue
        mine, theirs, rel = entry["value"], counterpart["value"], entry["rel"]
        if rel != "equal":
            mine = _excuse_since(report, name, mine, theirs, real.get("version"))
        if rel == "equal":
            report.check(f"{name} equals upstream's", mine == theirs, f"{mine!r} != {theirs!r}")
        elif rel == "subset":
            invented = sorted(k for k, v in mine.items() if theirs.get(k) != v)
            report.check(
                f"every member of {name} exists upstream with the same value",
                not invented,
                f"invented or wrong: {[(k, mine[k], theirs.get(k)) for k in invented]}",
            )
        elif rel == "subset_of_keys_equal_values":
            wrong = sorted(k for k, v in mine.items() if k not in theirs or theirs[k] != v)
            report.check(
                f"every entry of {name} matches upstream's",
                not wrong,
                f"{[(k, mine[k], theirs.get(k)) for k in wrong]}",
            )


def _check_since_records(report: Report) -> None:
    """``_compare`` excuses a STUB_SINCE member below its release, and only there.

    Driven with synthetic probe reports, so the gate measures what the
    nightly's floor and stable arms would conclude without either image.
    """
    report.section("probes: members newer than the floor (STUB_SINCE)")
    report.check(
        "every STUB_SINCE release is newer than the floor and names a probe",
        all(_release_order(v) > _release_order(UPSTREAM) for v in STUB_SINCE.values())
        and {probe for probe, _ in STUB_SINCE} <= {name for name, _, _ in PROBES},
        str(STUB_SINCE),
    )
    emitted = _run_probes("stub")
    stub_values = emitted["probes"]
    # The nightly compares two EMITTED reports, so the real one must carry the
    # version the excusal keys on; a missing key would excuse nothing there.
    report.check(
        "an emitted probe report names its provider version",
        "version" in emitted and emitted["version"] == upstream_version(),
        f"keys {sorted(emitted)}",
    )
    report.check(
        "every STUB_SINCE member is one the stub declares",
        all(member in stub_values.get(probe, {}).get("value", {}) for probe, member in STUB_SINCE),
        str(sorted(STUB_SINCE)),
    )

    def verdict(version, *, drop=(), invent=None):
        real = {probe: dict(entry) for probe, entry in stub_values.items()}
        for probe, member in drop:
            real[probe] = {**real[probe], "value": {k: v for k, v in real[probe]["value"].items() if k != member}}
        stub = {name: dict(entry) for name, entry in stub_values.items()}
        if invent:
            probe, member, value = invent
            stub[probe] = {**stub[probe], "value": {**stub[probe]["value"], member: value}}
        sink = Report.quiet()
        _compare(sink, {"provider": "stub", "probes": stub},
                 {"provider": "real", "version": version, "probes": real})
        return sink.failures

    floor_shape = tuple(STUB_SINCE)
    at_floor = verdict(UPSTREAM, drop=floor_shape)
    report.check(
        "at the floor a STUB_SINCE member absent upstream is excused",
        at_floor == 0,
        f"{at_floor} failure(s)",
    )
    report.check(
        "at the floor a STUB_SINCE member PRESENT upstream fails: the record is stale",
        verdict(UPSTREAM) > 0,
        "a member the floor already has passed as excused",
    )
    late = max(STUB_SINCE.values(), key=_release_order)
    report.check(
        "at its release a STUB_SINCE member absent upstream fails",
        verdict(late, drop=floor_shape) > 0,
        f"absent at {late} and still excused",
    )
    report.check(
        "a report naming no version excuses nothing",
        verdict(None, drop=floor_shape) > 0,
        "an unversioned real report excused a member",
    )
    # Null control: a member the stub invents that no record names still
    # fails at the floor, so the excusal is keyed on the record, not the probe.
    report.check(
        "null control: an unrecorded invented member fails at the floor",
        verdict(UPSTREAM, drop=floor_shape,
                invent=("components.sensor.SensorDeviceClass", "NOT_UPSTREAM", "not_upstream")) > 0,
        "an invented member passed at the floor",
    )


def _report_unmodelled(real: dict) -> None:
    """Printed, never failed -- and the docstring says why.

    Parity with upstream is not the goal and demanding it would make this a
    check that is always red. What it is for is the #516/#568 class: a
    capability nobody knew existed, because nothing imports what is not there.
    """
    print("\n-- upstream names the stub does not model (informational)")
    for area, why in sorted(UNMODELLED.items()):
        print(f"       {area}: {why.splitlines()[0]}")
    print(f"       real provider reported {len(real.get('probes', {}))} probes")


# ---------------------------------------------------------------------------
# #590: the `_number` convention, as in-memory snippets. Production is pinned
# by tests/config_flow_steps.py -- this file must not open config_flow.py or
# the recorded closure goes under-scoped.
# ---------------------------------------------------------------------------

_ALLOWED_NUMBER_BUILDERS = ("_number", "_widen_to_fit")
_REQUIRED_NUMBER_KEYS = frozenset({"min", "max", "step", "mode"})

_WALKER_GOOD = """\
def _number(minimum, maximum, step, unit=None, *, slider=False):
    config = {"min": minimum, "max": maximum, "step": step, "mode": "box"}
    return NumberSelector(NumberSelectorConfig(**config))

def _widen_to_fit(number, values):
    config = dict(number.config)
    return NumberSelector(NumberSelectorConfig(**config))
"""

_WALKER_ROGUE = _WALKER_GOOD + """
def _field():
    return NumberSelector(NumberSelectorConfig(min=0, max=1, step=1))
"""

_WALKER_NO_MODE = """\
def _number(minimum, maximum, step, unit=None, *, slider=False):
    config = {"min": minimum, "max": maximum, "step": step}
    return NumberSelector(NumberSelectorConfig(**config))
"""

_WALKER_ADVANCED = _WALKER_GOOD + """
def _schema():
    vol.Optional("x", description={"advanced": True})
"""


def _call_basename(func: ast.AST) -> str | None:
    if isinstance(func, ast.Name):
        return func.id
    if isinstance(func, ast.Attribute):
        return func.attr
    return None


def _config_keys(fn: ast.FunctionDef) -> set[str]:
    keys: set[str] = set()
    for node in ast.walk(fn):
        if isinstance(node, ast.Dict):
            for key in node.keys:
                if isinstance(key, ast.Constant) and isinstance(key.value, str):
                    keys.add(key.value)
        elif isinstance(node, ast.keyword) and node.arg:
            keys.add(node.arg)
    return keys


def _selector_constructs(tree: ast.AST) -> list[tuple[str | None, int, str]]:
    found: list[tuple[str | None, int, str]] = []
    stack: list[ast.AST] = []

    def visit(node: ast.AST) -> None:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            stack.append(node)
            for child in ast.iter_child_nodes(node):
                visit(child)
            stack.pop()
            return
        if isinstance(node, ast.Call):
            name = _call_basename(node.func)
            if name in ("NumberSelector", "NumberSelectorConfig"):
                fn = next(
                    (
                        n.name
                        for n in reversed(stack)
                        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))
                    ),
                    None,
                )
                found.append((fn, node.lineno, name))
        for child in ast.iter_child_nodes(node):
            visit(child)

    visit(tree)
    return found


def _advanced_markers(tree: ast.AST) -> list[tuple[int, str]]:
    found: list[tuple[int, str]] = []

    def marks(node: ast.AST) -> bool:
        if not isinstance(node, ast.Dict):
            return False
        for key, value in zip(node.keys, node.values):
            if (
                isinstance(key, ast.Constant)
                and key.value == "advanced"
                and isinstance(value, ast.Constant)
                and value.value is True
            ):
                return True
        return False

    seen: set[int] = set()
    for node in ast.walk(tree):
        hit = None
        if isinstance(node, ast.keyword) and node.arg == "description" and marks(node.value):
            hit = (node.lineno, "description=")
        elif marks(node):
            hit = (node.lineno, "dict")
        if hit and hit[0] not in seen:
            seen.add(hit[0])
            found.append(hit)
    return found


def number_convention_failures_from_source(source: str) -> list[str]:
    """What #590 pins, over one module's source. Empty means the convention holds."""
    tree = ast.parse(source)
    failures: list[str] = []
    number_fn = next(
        (
            n
            for n in ast.walk(tree)
            if isinstance(n, ast.FunctionDef) and n.name == "_number"
        ),
        None,
    )
    constructs = _selector_constructs(tree)
    if number_fn is None:
        failures.append("_number is missing")
    else:
        missing = _REQUIRED_NUMBER_KEYS - _config_keys(number_fn)
        if missing:
            failures.append(f"_number does not pass {sorted(missing)}")
        if not any(fn == "_number" for fn, _, _ in constructs):
            failures.append("_number does not construct NumberSelector")
    for fn, lineno, name in constructs:
        if fn not in _ALLOWED_NUMBER_BUILDERS:
            failures.append(
                f"{name} at line {lineno} is in {fn or 'module'}, "
                "not _number/_widen_to_fit"
            )
    for lineno, where in _advanced_markers(tree):
        failures.append(f"advanced: True at line {lineno} ({where})")
    return failures


def convention_rows() -> list[tuple[str, bool, str]]:
    """Walker self-check for #590. Production is pinned in config_flow_steps.py."""
    rows: list[tuple[str, bool, str]] = []
    rogue = number_convention_failures_from_source(_WALKER_ROGUE)
    rows.append(
        (
            "walker refuses a NumberSelector built outside _number",
            any("not _number/_widen_to_fit" in f for f in rogue),
            "; ".join(rogue) or "walker reported no failure",
        )
    )
    good = number_convention_failures_from_source(_WALKER_GOOD)
    rows.append(
        (
            "walker accepts _number and _widen_to_fit",
            not good,
            "; ".join(good),
        )
    )
    no_mode = number_convention_failures_from_source(_WALKER_NO_MODE)
    rows.append(
        (
            "walker refuses _number that omits mode",
            any("does not pass" in f for f in no_mode),
            "; ".join(no_mode) or "walker reported no failure",
        )
    )
    advanced = number_convention_failures_from_source(_WALKER_ADVANCED)
    rows.append(
        (
            "walker refuses description={advanced: True}",
            any("advanced: True" in f for f in advanced),
            "; ".join(advanced) or "walker reported no failure",
        )
    )
    return rows


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="tests/hastub fidelity contracts (#536)")
    parser.add_argument("--emit-probes", metavar="PATH", help="write this provider's probe values")
    parser.add_argument("--compare", nargs=2, metavar=("STUB", "REAL"), help="two probe files")
    parser.add_argument(
        "--contracts-only",
        action="store_true",
        help="skip the inventory checks (the container has no tests/hastub tree)",
    )
    args = parser.parse_args(argv)

    if args.compare:
        report = Report("tests/hastub against real Home Assistant")
        stub = json.loads(Path(args.compare[0]).read_text())
        real = json.loads(Path(args.compare[1]).read_text())
        _compare(report, stub, real)
        _report_unmodelled(real)
        return report.close("probe comparisons")

    provider = provider_name()
    report = Report(f"tests/hastub contracts (provider: {provider}, upstream {UPSTREAM})")
    _run_contracts(report, provider)
    # The inventory describes the STUB, so it is measured only where the stub is
    # what got imported. Asserting a declared absence against real Home
    # Assistant would fail on every entry and mean nothing.
    if not args.contracts_only and provider == "stub":
        _check_inventory(report)
        _check_declared_absences(report)
        _check_dropped(report)
        _run_hooked(report)
        _check_since_records(report)
        _print_inventory()
    elif not args.contracts_only:
        report.check(
            "the inventory is measured against the stub",
            False,
            "this run imported real Home Assistant; pass --contracts-only",
        )
    if args.emit_probes:
        Path(args.emit_probes).write_text(json.dumps(_run_probes(provider), indent=1))
        print(f"\nprobes written to {args.emit_probes}")
    rc = report.close("contracts")
    # Own report: a contract failure must not hide a convention failure, and
    # the contract count itself stays the stub-fidelity census.
    convention = Report("#590 NumberSelector / advanced convention")
    for name, ok, detail in convention_rows():
        convention.check(name, ok, detail)
    return rc or convention.close("convention checks")


if __name__ == "__main__":
    sys.exit(main())
