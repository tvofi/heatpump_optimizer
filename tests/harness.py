"""Shared scaffolding for the unit-style tests.

The existing suite is made of end-to-end scripts that assert on outcomes. That
catches an optimizer that gets obviously worse, but it cannot catch a detector
that never fires, a watchdog that lets a flatline through, or a tariff model
that charges the whole month's fee once per hour. Those need the modules driven
directly, which is what these helpers are for.

Deliberately not pytest: the rest of the suite is plain scripts so it can run
against a real Home Assistant environment without extra tooling, and mixing two
runners in one directory would be worse than a small amount of duplication.
"""
from __future__ import annotations

import asyncio
import inspect
import os
import sys
from dataclasses import replace
from datetime import datetime, timedelta, timezone
from operator import attrgetter
from types import SimpleNamespace
from typing import Any, NamedTuple

# Anchored to this file's own tree, not the cwd: a harness that imports this
# module from a root other than the cwd (an export, a worktree) measures that
# root's package, not whichever tree the shell stands in.
_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_TESTS_DIR = os.path.join(_ROOT, "tests")
_HASTUB_DIR = os.path.join(_TESTS_DIR, "hastub")
sys.path.insert(0, _TESTS_DIR)
sys.path.insert(0, os.path.join(_ROOT, "custom_components"))
_env_pp = [p for p in os.environ.get("PYTHONPATH", "").split(os.pathsep) if p]
for _d in (_TESTS_DIR, _HASTUB_DIR):
    if _d not in _env_pp:
        _env_pp.append(_d)
os.environ["PYTHONPATH"] = os.pathsep.join(_env_pp)

from homeassistant.config_entries import ConfigEntry, ConfigEntryState
from homeassistant.exceptions import ConfigEntryAuthFailed, ConfigEntryNotReady
from heatpump_optimizer.thermal_model import ThermalParameters

# What a house with a separate tank answers where the arbiter reads the parameters bare. It is taken from the real object.
# A stand-in that names its own few fields adds these with `**SEPARATE_TANK`, so a field the arbiter starts to read is added here once.
SEPARATE_TANK = {name: getattr(ThermalParameters(), name) for name in ("combi_heat_stop_c", "one_store", "combi_read_lower_probe")}

UTC = timezone.utc

# Every UI language the integration ships: one catalogue per file under
# translations/ (R10-I18N-DE). A check that pins what a translation says
# iterates these, never a literal language list, so a language that lands is
# checked without anyone remembering to add it to each script. Read relative
# to the working directory, as every suite path is (tests/run.sh runs from
# the repository root).
SHIPPED_LANGS: tuple[str, ...] = tuple(
    sorted(p[:-5] for p in os.listdir(os.path.join(_ROOT, "custom_components/heatpump_optimizer/translations"))
           if p.endswith(".json"))
)
TRANSLATED_LANGS: tuple[str, ...] = tuple(lang for lang in SHIPPED_LANGS if lang != "en")
# The catalogue paths relative to the package, en first: what a loop over
# "strings.json and every translation" reads after strings.json.
SHIPPED_CATALOGUES: tuple[str, ...] = tuple(
    f"translations/{lang}.json" for lang in ("en", *TRANSLATED_LANGS)
)
assert "en" in SHIPPED_LANGS and TRANSLATED_LANGS, SHIPPED_LANGS


# #924: the fixed first refresh really fetches, and a Tibber token has no
# HTTP under the stub -- the token config only ever worked because the
# counter stub ran nothing at setup. Every hass an entry is set up against
# gets the matching sensor seeded via _seed_prices.
_LC_DATA = {
    "price_source": "entity",
    "price_entity": "sensor.prices",
    "weather_entity": "weather.home",
    # No outdoor sensor and no forecast: the frost hold would keep every OFF
    # back, so the switch tests built on this entry opt out; the frost hold's
    # own tests opt in (R11-OWNER-FROST-HOLD).
    "frost_hold": False,
}


class Results:
    """A tiny pass/fail recorder shared by the test scripts."""

    def __init__(self, title: str) -> None:
        self.title = title
        self.failures = 0
        self.checks = 0
        print(f"\n=== {title} ===")

    def section(self, name: str) -> None:
        print(f"\n-- {name}")

    def check(self, name: str, condition: bool, detail: str = "") -> bool:
        self.checks += 1
        if condition:
            print(f"  ok   {name}")
        else:
            self.failures += 1
            suffix = f"  [{detail}]" if detail else ""
            print(f"  FAIL {name}{suffix}")
        return bool(condition)

    def close(self, label: str) -> int:
        if self.failures:
            print(f"\n{self.failures} of {self.checks} {label} FAILED")
            return 1
        print(f"\nALL {self.checks} {label} PASSED")
        return 0


class FakeState:
    """Stand-in for a Home Assistant state object."""

    def __init__(
        self,
        state,
        *,
        last_updated: datetime | None = None,
        last_reported: datetime | None = None,
        unit: str | None = None,
        attributes: dict | None = None,
    ) -> None:
        self.state = state
        # Do not invent `datetime.now()`. Tests freeze InputReader at a
        # `now=` far behind wall-clock; a default stamp of "right now" is
        # then months ahead of that clock and #775's fail-closed gate
        # treats every omitted timestamp as clock skew. No stamp means
        # untimestamped, which the reader already accepts.
        self.last_updated = last_updated
        self.last_changed = last_updated
        # Home Assistant sets this on every state WRITE, including one that
        # rewrites an unchanged value, which is why InputReader prefers it.
        # The stub had no such attribute at all, so every freshness test in
        # the suite was silently exercising the last_updated fallback and the
        # mechanism v5.3.0's cloud-gap argument rests on was never run.
        # Defaults to last_updated (an entity that has only ever changed),
        # and a test that wants a re-reporting sensor sets it explicitly.
        self.last_reported = last_reported if last_reported is not None else last_updated
        self.attributes = dict(attributes or {})
        if unit is not None:
            self.attributes["unit_of_measurement"] = unit


class FakeStates:
    def __init__(self, mapping: dict | None = None) -> None:
        self._states = dict(mapping or {})

    def get(self, entity_id):
        return self._states.get(entity_id)

    def set(self, entity_id, state):
        self._states[entity_id] = state

    def keys(self):
        return self._states.keys()

    def async_all(self, domain_filter=None):
        """Upstream ``StateMachine.async_all``: each state carries its ``entity_id``."""
        if isinstance(domain_filter, str):
            domain_filter = (domain_filter,)
        out = []
        for entity_id, state in self._states.items():
            if domain_filter is not None and entity_id.split(".", 1)[0] not in domain_filter:
                continue
            if not hasattr(state, "entity_id"):
                state.entity_id = entity_id
            out.append(state)
        return out


class FakeBus:
    """The slice of ``hass.bus`` the integration touches: one-shot listeners.

    Honest rather than a no-op: the listener is kept and the remove callback
    actually removes it, so a test can fire what production registered and a
    listener that outlives its entry is visible (#525).
    """

    def __init__(self) -> None:
        self.listeners: list[tuple[str, object]] = []

    def async_listen_once(self, event_type, listener):
        entry = (event_type, listener)
        self.listeners.append(entry)

        def _remove():
            if entry in self.listeners:
                self.listeners.remove(entry)

        return _remove

    def listeners_for(self, event_type) -> list:
        return [fn for kind, fn in self.listeners if kind == event_type]


class EndedTask:
    """The task a fake hass answers for a coroutine it does not leave running: done at once, as ``asyncio.Task`` tells it."""

    def add_done_callback(self, fn) -> None:
        fn(self)

    def done(self) -> bool:
        return True

    def cancel(self) -> bool:
        return False


class EagerHass:
    """A hass whose ``async_create_task`` starts the coroutine as upstream's
    eager background task does (``eager_start=True``): it runs up to its
    first suspension before the call returns. The fakes it drives never
    suspend, so it completes there; one that suspends is refused, and so is
    a non-eager one (``eager_start=False``), which upstream defers to the
    loop this fake does not have."""

    def async_create_task(self, coro, name=None, eager_start=True):
        if not eager_start:
            coro.close()
            raise AssertionError("a non-eager background task under EagerHass, which has no loop")
        try:
            coro.send(None)
        except StopIteration:
            return EndedTask()
        coro.close()
        raise AssertionError("a background task suspended under EagerHass")


class FakeHass:
    """The slice of ``hass`` the integration actually touches in these tests."""

    def __init__(self, states: dict | None = None) -> None:
        self.states = FakeStates(states)
        self.data = {}
        self.services = FakeServices(states=self.states)
        self.auth = FakeAuth()
        self.config = FakeConfig()
        self.config_entries = FakeConfigEntries()
        self.http = FakeHttp()
        self.bus = FakeBus()
        self.shutdown_jobs: list = []
        self._tasks = []
        # Kept apart from the plain executor: #525 is precisely about which
        # of the two an import goes through, so a fake that merged them
        # could not tell a fixed call site from the blocking one.
        self.import_jobs = []

    def async_create_task(self, coro, name=None, eager_start=True):
        # Upstream's signature (``name``, ``eager_start``); either way the task
        # is not run. Nothing here awaits the setup tasks, and leaving the coroutine
        # un-awaited emits a warning that looks like a test failure.
        coro.close()
        return EndedTask()

    def async_add_shutdown_job(self, hassjob, *args):
        """Upstream: kept until the returned callback removes it; awaited before the stop event."""
        entry = (hassjob, args)
        self.shutdown_jobs.append(entry)
        return lambda: self.shutdown_jobs.remove(entry)

    async def async_add_executor_job(self, func, *args):
        return func(*args)

    async def async_add_import_executor_job(self, func, *args):
        self.import_jobs.append(func)
        return func(*args)


class FakeUser:
    """The slice of ``homeassistant.auth.models.User`` the admin gate reads."""

    def __init__(self, user_id: str, *, is_admin: bool) -> None:
        self.id = user_id
        self.is_admin = is_admin


class FakeAuth:
    """``hass.auth``'s user lookup: ``None`` for an id the store does not hold."""

    def __init__(self) -> None:
        self.users: dict[str, FakeUser] = {}

    def add_user(self, user_id: str, *, is_admin: bool) -> FakeUser:
        self.users[user_id] = FakeUser(user_id, is_admin=is_admin)
        return self.users[user_id]

    async def async_get_user(self, user_id: str):
        return self.users.get(user_id)


class FakeServiceCall:
    """The slice of ``ServiceCall`` the integration's handlers read.

    ``context`` is upstream's: a call made with none gets a fresh one with no
    user, as ``ServiceRegistry.async_call`` builds it.
    """

    def __init__(self, domain, service, data, context=None) -> None:
        from homeassistant.core import Context

        self.domain = domain
        self.service = service
        self.data = dict(data or {})
        self.context = context if context is not None else Context()


class FakeServices:
    """Honest registration state, not a no-op.

    A stub that swallows ``async_register`` cannot catch a service that is
    registered but never removed — which is exactly the class of leak the
    lifecycle tests exist for — so the registry is real: registration stores
    the handler, removal deletes it, and ``async_services`` reports what is
    actually there. ``async_call`` dispatches through the stored schema to
    the stored handler, the way Home Assistant does, so a service test
    exercises the handler body rather than a recording stub.
    """

    def __init__(self, states: FakeStates | None = None) -> None:
        self.calls = []
        self.call_flags = []
        self.skipped_calls = []
        self._registry: dict[str, dict] = {}
        self._schemas: dict[tuple, object] = {}
        self.supports_response: dict[tuple, object] = {}
        self._states = states

    async def async_call(self, domain, service, data=None, blocking=False, context=None, **kwargs):
        # Home Assistant's entity_service_call (helpers/service.py) skips any
        # targeted entity whose state is "unavailable" without raising (#3800,
        # class P11). Recording or dispatching an unavailable target lets a
        # write-then-book seam agree with the double and lose the command on a
        # real install.
        if self._states is not None and isinstance(data, dict) and "entity_id" in data:
            target = data["entity_id"]
            if isinstance(target, str):
                st = self._states.get(target)
                if st is not None and str(getattr(st, "state", "")) == "unavailable":
                    self.skipped_calls.append((domain, service, data))
                    return None
            elif isinstance(target, (list, tuple, set)):
                kept = [
                    eid for eid in target
                    if not (
                        isinstance(eid, str)
                        and (st := self._states.get(eid)) is not None
                        and str(getattr(st, "state", "")) == "unavailable"
                    )
                ]
                if target and not kept:
                    self.skipped_calls.append((domain, service, data))
                    return None
                if len(kept) != len(target):
                    data = {**data, "entity_id": kept}
        self.calls.append((domain, service, data))
        self.call_flags.append((blocking, kwargs.get("return_response", False)))
        handler = self._registry.get(domain, {}).get(service)
        if handler is None:
            return None
        schema = self._schemas.get((domain, service))
        payload = schema(dict(data or {})) if schema is not None else dict(data or {})
        return await handler(FakeServiceCall(domain, service, payload, context))

    def has_service(self, domain, service) -> bool:
        """Upstream ``ServiceRegistry.has_service``: both names compare lower-cased."""
        return service.lower() in self._registry.get(domain.lower(), {})

    def async_register(self, domain, service, handler, schema=None, supports_response=None, **kwargs):
        # ``supports_response`` is upstream's fifth positional parameter, which
        # ``async_register_admin_service`` passes positionally.
        self._registry.setdefault(domain, {})[service] = handler
        self._schemas[(domain, service)] = schema
        self.supports_response[(domain, service)] = supports_response

    def async_remove(self, domain, service):
        self._registry.get(domain, {}).pop(service, None)
        self._schemas.pop((domain, service), None)
        self.supports_response.pop((domain, service), None)

    def async_services(self) -> dict:
        return self._registry


class FakeConfigEntries:
    """Platform forwarding is not what these tests exercise; it just has to
    report success so the entry-level setup/unload paths can run whole. The
    entry roster is real so service handlers that resolve their targets via
    ``async_entries`` find the entry the test set up."""

    def __init__(self) -> None:
        self.entries = []
        self.reloaded = []
        self.unloaded = []
        self.set_up = []
        # One name per async_update_entry call (#100): the options pages that
        # stay in the dialog persist through here, and tests assert both the
        # write and its count.
        self.updated = []

    def async_update_entry(self, entry, options=None, **kwargs):
        """Record the write-through (#100) and apply it, as HA does.

        The pre-existing tail version of this method (a generic kwargs
        setter) silently shadowed the recording one when both were
        defined; merged here into the one definition.
        """
        if options is not None:
            kwargs["options"] = options
        for key, value in kwargs.items():
            setattr(entry, key, value)
        self.updated.append(getattr(entry, "entry_id", None))

    def async_entries(self, domain=None):
        return [
            entry
            for entry in self.entries
            if domain is None or getattr(entry, "domain", domain) == domain
        ]

    def async_get_entry(self, entry_id):
        """The entry with this id, or None -- what a service handler given an
        ``entry_id`` resolves through (action-setup)."""
        return next((e for e in self.entries if e.entry_id == entry_id), None)

    def async_entry_for_domain_unique_id(self, domain, unique_id):
        """The entry already configured with this unique id, or None -- what
        the flow's duplicate guard asks (unique-config-entry)."""
        if unique_id is None:
            return None
        return next(
            (
                e
                for e in self.entries
                if getattr(e, "domain", domain) == domain
                and getattr(e, "unique_id", None) == unique_id
            ),
            None,
        )

    async def async_reload(self, entry_id):
        self.reloaded.append(entry_id)
        return True

    async def async_unload(self, entry_id):
        """Recorded, as ``async_reload`` is: the factory reset unloads, then sets up."""
        self.unloaded.append(entry_id)
        return True

    async def async_setup(self, entry_id):
        self.set_up.append(entry_id)
        return True

    async def async_forward_entry_setups(self, entry, platforms):
        return None

    async def async_unload_platforms(self, entry, platforms):
        return True


class FakeHttp:
    def register_static_path(self, *args, **kwargs):
        return None


class FakeConfig:
    latitude = 59.33
    longitude = 18.07
    language = "en"
    # What a Swedish install has configured; also what the golden coordinator
    # fixtures pin as the published currency leaf.
    currency = "SEK"

    def __init__(self) -> None:
        # The domains whose ``async_setup`` has run on this instance, as
        # ``hass.config.components`` records it; ``ha_setup_entry`` consults
        # it so the domain is set up once, before its first entry.
        self.components: set[str] = set()


def with_config(holder: Any, changes: dict[str, Any]) -> None:
    """Lay ``changes`` over ``holder._config`` and parse the result.

    The coordinator's configuration is parsed once and frozen (#1745), so a
    test that varies a key rebuilds it rather than writing an item into it.
    """
    from heatpump_optimizer.entry_config import EntryConfig

    holder._config = EntryConfig.from_mapping({**holder._config, **changes})


class FakeCoordinator:
    """A coordinator stand-in for exercising the entity classes.

    The entities are thin readers over ``coordinator.data``, so testing them
    against a dict is both sufficient and much less brittle than constructing a
    real coordinator, which is precisely the fixture fragility the backlog
    warned about.
    """

    # The real coordinator's read-only views (R9-EG-B2, #1739), over the same
    # private names a test passes as keywords. A view over a member the test
    # did not pass raises AttributeError, as the real one would, so a
    # ``getattr(coordinator, "thermal_params", None)`` fallback still runs.
    thermal_params = property(attrgetter("_thermal_params"))
    thermal_model = property(attrgetter("_thermal_model"))
    away_state = property(attrgetter("_away_state"))
    mold_floor_series = property(attrgetter("_mold_floor_series"))

    @property
    def effective_config(self) -> Any:
        """The merged entry config the real coordinator was built from, parsed."""
        from heatpump_optimizer.entry_config import EntryConfig

        return EntryConfig.from_mapping(getattr(self, "_config", None) or {})

    def __init__(self, data: dict | None = None, **extra) -> None:
        self.data = data
        self.device_info = {"identifiers": {("heatpump_optimizer", "test")}}
        self.entry = FakeEntry(entry_id="test")
        self.optimization_running = False
        self.system_identification_active = False
        # Mirrors DataUpdateCoordinator: True until a refresh fails. Lets
        # entity tests flip it and watch ``super().available`` conjunctions.
        self.last_update_success = True
        self.pressed = []
        # What the real coordinator resolves from hass.config at construction.
        self.currency = "SEK"
        # ``coordinator.hass``, which the gap advisor reads the language from.
        self.hass = FakeHass()
        # What the climate thermostat card shows as the user's target.
        self.target_temperature = 21.0
        # What `configured_dhw_windows()` answers: the hot-water windows as
        # configured, in the spec grammar (a weekly one here, so a test can
        # tell it from the flat `dhw_windows` the plan carries).
        self.configured_windows = "weekdays 06:00-08:30, weekend 08:00-09:30"
        # The live mode and away override the real coordinator holds, which
        # change at once on a set call; ``data`` changes only on a refresh.
        # With no payload the mode is the real coordinator's own default.
        self.mode = (data or {}).get("mode", "auto")
        from heatpump_optimizer import away  # noqa: PLC0415
        until = (data or {}).get("away_override_return_time")
        self._away_state = away.AwayState(next_return_iso=until)
        if (data or {}).get("away_override_active"):
            away_held(self, away.parse_return_time(until))
        self.mode_calls: list[str] = []
        # One entry per refresh requested: what ``on_refresh`` returned when
        # it was asked for (a test sets it to read what had been published).
        self.refreshes: list = []
        self.held_applies: list = []
        self.on_refresh = None
        self.away_calls: list[dict] = []
        self.boost_calls: list[dict] = []
        # The month figures the accumulators publish (#4): None until a test
        # sets them, mirroring "no bookings this month yet" on a real
        # coordinator at month start.
        self._month_totals: dict[str, tuple[float, float]] = {}
        for key, value in extra.items():
            setattr(self, key, value)

    # What runs: nothing here puts another mode in force than the chosen one.
    plan_mode = property(lambda self: self.mode)

    def month_channel_totals(self, line: str):
        """The real coordinator reads this from the monthly ledger."""
        return self._month_totals.get(line)

    async def async_request_refresh(self):
        """The real one runs the solve inline on a first call (the debouncer
        awaits it outside its cooldown): 30 to 70 s on a Pi."""
        self.refreshes.append(self.on_refresh() if self.on_refresh else None)

    async def async_apply_held(self):
        """A timed duty switch's toggle; the real one actuates the plan in hand, unsolved."""
        self.held_applies.append(self.on_refresh() if self.on_refresh else None)

    async def async_set_mode(self, mode, *, refresh=True):
        self.mode_calls.append(mode)
        self.mode = mode
        if refresh:
            await self.async_request_refresh()

    async def async_set_away(self, active=None, return_time=None, *, refresh=True):
        self.away_calls.append({"active": active, "return_time": return_time})
        from heatpump_optimizer import away, wishes  # noqa: PLC0415
        when = away.OMIT if return_time is None else return_time.isoformat()
        self._away_state = away.press(self, self._away_state, active, when, datetime.now(UTC), lambda kind, target, _now: wishes.book_of(self).take(kind, target))
        if refresh:
            await self.async_request_refresh()

    async def async_set_boost(self, channel, active):
        self.boost_calls.append({"channel": channel, "active": active})

    def comfort_now(self):
        """The real one's: the schedule, and what the book of wishes holds instead."""
        from heatpump_optimizer import thermostat, wishes  # noqa: PLC0415
        from heatpump_optimizer.optimizer import OptimizationConfig  # noqa: PLC0415
        at = self.target_temperature
        config = OptimizationConfig(target_temp=at, comfort_temp_day=at, comfort_temp_night=at)
        return replace(config, asked=thermostat.asked_of(wishes.book_of(self), config))

    def publish_asked(self):
        """The real one writes the book onto its configuration; ``comfort_now`` here reads the book itself."""

    async def record_setpoint_override(self, requested, shown):
        self.pressed.append(f"override:{requested} from {shown}")

    async def async_publish_current_action(self, reason=None):
        self.pressed.append(f"publish:{reason}")

    def configured_dhw_windows(self) -> str:
        return self.configured_windows

    def configured_quiet_windows(self) -> dict[str, str]:
        """What `configured_quiet_windows()` answers: the quiet-window
        specs as configured (#1910). Empty by default -- the fake
        configures no rows, which is the real coordinator's answer for an
        install that sets none, and keeps the sensor's quiet attributes
        absent exactly as on such an install."""
        return {
            "quiet_silent_windows_spec": "",
            "quiet_off_windows_spec": "",
        }

    def describe_setup(self) -> dict:
        """The topology the plan sensors publish for the card's setup page."""
        return {"two_zone": False, "dhw": False, "slots": []}

    async def async_refresh(self):
        """The press's one refresh (D17-s3-01): in an optimizing mode its
        cycle is what solves, so the fake's refresh runs the fake's solve."""
        if self.mode in ("auto", "economy"):
            await self.async_run_optimization()

    async def async_run_optimization(self):
        """The press's solve: the fake's answer is that it ran (#1644,
        D10-s1-02 -- the button calls the action's own entry point)."""
        self.pressed.append("force_optimization")
        return None

    def arm_system_identification(self):
        self.pressed.append("system_identification")
        return None

    async def async_reset_comfort_weight(self):
        self.pressed.append("reset_comfort_weight")

    async def async_reset_heat_loss_learners(self):
        self.pressed.append("reset_heat_loss")


class FakeEntry:
    def __init__(
        self,
        data: dict | None = None,
        options: dict | None = None,
        *,
        entry_id: str = "test_entry",
        unique_id: str | None = None,
    ) -> None:
        self.data = dict(data or {})
        self.options = dict(options or {})
        self.entry_id = entry_id
        self.version = 1
        self.minor_version = 1
        self.domain = "heatpump_optimizer"
        self.title = "Heat Pump Optimizer"
        # What a pre-guard entry carries: nothing. The flow's duplicate guard
        # (unique-config-entry) sets it on entries it creates.
        self.unique_id = unique_id
        # Mirrors the real entry: NOT_LOADED until the manager -- here
        # ``ha_setup_entry`` -- has run the integration's setup. Service
        # handlers act only on LOADED entries, so a test that calls one must
        # have gone through that path rather than ``async_setup_entry`` alone.
        self.state = ConfigEntryState.NOT_LOADED
        # Upstream's ``modified_at``: when the entry was last written, here long ago.
        self.modified_at = datetime(2020, 1, 1, tzinfo=timezone.utc)
        # Upstream's ``disabled_by``: None on an enabled entry.
        self.disabled_by = None
        self._on_unload = []
        # The names of the background tasks handed to the entry, in order.
        self.background_tasks: list[str] = []
        # Reauth flows the entry was asked to start (D10-s1-03).
        self.reauth_starts = 0

    # Home Assistant's stop calls these, the stub's (upstream's) bodies: no unload.
    async_shutdown = ConfigEntry.async_shutdown
    async_cancel_retry_setup = ConfigEntry.async_cancel_retry_setup

    def add_update_listener(self, listener):
        return lambda: None

    def async_start_reauth(self, hass, context=None, data=None):
        """Upstream opens the flow once and ignores repeats; this counts calls."""
        self.reauth_starts += 1

    def async_on_unload(self, func):
        self._on_unload.append(func)

    def async_create_task(self, hass, target, name=None, eager_start=True):
        """Upstream starts it through ``hass``, loaded or not, and awaits it at unload."""
        return hass.async_create_task(target, name, eager_start)

    def async_create_background_task(self, hass, target, name, eager_start=True):
        """Upstream hands the task to ``hass.async_create_background_task`` and
        cancels it at unload; this does where the fake hass has that method,
        else hands it to ``async_create_task``, closes it where there is
        neither, and cancels a real task at unload."""
        self.background_tasks.append(name)
        background = getattr(hass, "async_create_background_task", None)
        create = getattr(hass, "async_create_task", None)
        if background is not None:
            task = background(target, name, eager_start)
        elif create is None:
            target.close()
            return None
        else:
            # Upstream passes eager_start on; a deferred start stays deferred.
            task = create(target) if eager_start else create(target, eager_start=False)
        if task is not None and hasattr(task, "cancel"):
            self.async_on_unload(lambda: task.cancel() and None)
        return task


async def ha_setup_component(integration, hass, domain: str | None = None) -> bool:
    """Run the domain's ``async_setup`` once per instance, as Home Assistant's
    ``async_setup_component`` does before the domain's first entry -- that is
    where the services are registered (action-setup). A second call on the
    same instance is a no-op, exactly as it is there."""
    domain = domain or getattr(integration, "DOMAIN", None)
    if domain in hass.config.components:
        return True
    setup = getattr(integration, "async_setup", None)
    if setup is not None and not await setup(hass, {}):
        return False
    hass.config.components.add(domain)
    return True


async def ha_setup_entry(integration, hass, entry) -> bool:
    """Set an entry up the way Home Assistant's entry manager does.

    The domain is set up first (``ha_setup_component``, once), then
    ``ConfigEntry.async_setup``'s part: ``async_setup_entry``, and the state
    moved to LOADED on success. Both halves matter to a test that drives a
    service afterwards: the registry has to hold the handler, and the handler
    acts only on LOADED entries. The entry is also held by
    ``hass.config_entries`` from here on, as an entry the manager sets up
    always is.
    """
    if not await ha_setup_component(
        integration, hass, getattr(entry, "domain", None)
    ):
        return False
    if entry not in hass.config_entries.entries:
        hass.config_entries.entries.append(entry)
    entry.state = ConfigEntryState.SETUP_IN_PROGRESS
    try:
        ok = await integration.async_setup_entry(hass, entry)
    except (ConfigEntryNotReady, ConfigEntryAuthFailed) as err:
        # ``ConfigEntry.async_setup`` catches both, sets the state and runs
        # ``_async_process_on_unload`` before the retry or the reauth flow, so
        # a failed attempt's registrations never reach the next one (D1-s1-02).
        # Re-raised: the manager's retry is not modelled, and a test asserts
        # on the exception.
        entry.state = (ConfigEntryState.SETUP_RETRY
                       if isinstance(err, ConfigEntryNotReady)
                       else ConfigEntryState.SETUP_ERROR)
        await _process_on_unload(entry)
        raise
    entry.state = ConfigEntryState.LOADED if ok else ConfigEntryState.SETUP_ERROR
    return ok


async def _process_on_unload(entry) -> None:
    """``ConfigEntry._async_process_on_unload``: pop each ``async_on_unload``
    callback LIFO, schedule any truthy value it returns as an eager task, and
    await those tasks before returning. Upstream's ``if job := ...():`` hands
    every truthy return to ``async_create_task``, whose ``asyncio.Task`` raises
    ``TypeError`` on a non-coroutine: the callbacks still queued are skipped
    and the entry ends FAILED_UNLOAD (the v10.4.16 defect). Upstream bounds the
    wait at 10 s and logs a failure; this raises it, which no passing upstream
    unload can trip."""
    on_unload = getattr(entry, "_on_unload", None)
    loop = asyncio.get_running_loop()
    tasks = []
    while on_unload:
        if job := on_unload.pop()():
            # ``loop=`` as ``homeassistant.util.async_.create_eager_task``
            # passes it: on 3.13 an eager ``Task`` built without one reads
            # ``None.is_running()`` and raises (the coverage lane's floor).
            tasks.append(asyncio.Task(job, loop=loop, eager_start=True))
    if tasks:
        await asyncio.gather(*tasks)


async def ha_unload_entry(integration, hass, entry) -> bool:
    """Unload an entry the way ``ConfigEntry.async_unload`` does (2024.6+).

    On success the manager runs the ``async_on_unload`` callbacks in its order
    (``_process_on_unload``: last registered first, a returned coroutine
    awaited). It then deletes ``runtime_data`` and sets the state back to
    NOT_LOADED. A test that reads ``entry.runtime_data`` after an unload so gets
    the AttributeError a stale reader would get in Home Assistant, not
    yesterday's coordinator.
    """
    ok = await integration.async_unload_entry(hass, entry)
    if ok:
        try:
            await _process_on_unload(entry)
        except Exception:
            # Upstream catches, logs and sets FAILED_UNLOAD; re-raised here so
            # a test unloading without reading the state still goes red.
            entry.state = ConfigEntryState.FAILED_UNLOAD
            raise
        if hasattr(entry, "runtime_data"):
            delattr(entry, "runtime_data")
        entry.state = ConfigEntryState.NOT_LOADED
    return ok


def ha_stop(hass) -> None:
    """Stop Home Assistant the way its entry manager sees it (2026.12.0).

    ``ConfigEntries._async_shutdown``, listening on ``EVENT_HOMEASSISTANT_STOP``,
    calls each entry's ``async_shutdown``, which only cancels a setup retry:
    ``async_unload_entry`` never runs, and the process ends with each entry's
    stores as they were. ``tests/ha_contract.py`` pins the upstream half.
    """
    for entry in hass.config_entries.entries:
        entry.async_shutdown()


async def ha_stop_event(hass, *, jobs: bool = True) -> None:
    """``HomeAssistant.async_stop``'s first two stages (2026.12.3), then :func:`ha_stop`.

    Stage 1 awaits the shutdown jobs together, an exception in one kept from the
    others; stage 2 fires ``EVENT_HOMEASSISTANT_STOP``, where MQTT, ZHA and Z-Wave JS
    disconnect. ``jobs=False`` fires the event alone.
    """
    import asyncio

    from homeassistant.const import EVENT_HOMEASSISTANT_STOP

    if jobs:
        await asyncio.gather(*(job.target(*args) for job, args in list(hass.shutdown_jobs)), return_exceptions=True)
    for listener in hass.bus.listeners_for(EVENT_HOMEASSISTANT_STOP):
        await listener(None)
    ha_stop(hass)


class LowerSplit(NamedTuple):
    """The lower floor's learned loss ratio and the samples behind it."""

    ratio: float
    samples: int


def lower_split(coord: Any) -> LowerSplit:
    """What ``coord`` has learned of the lower floor's share of the heat loss."""
    from heatpump_optimizer.zone_learning import LOWER

    return LowerSplit(*learners_of(coord).splits[LOWER])


def set_lower_split(coord: Any, ratio: float | None = None, samples: int | None = None) -> None:
    """Put ``coord`` at a learned ratio, through its own setter, or a sample count, or both."""
    from heatpump_optimizer.zone_learning import LOWER

    held = learners_of(coord).splits[LOWER]
    learners_of(coord)._apply_split(LOWER, held._replace(
        ratio=held.ratio if ratio is None else ratio, samples=held.samples if samples is None else samples))


async def learn_lower(coord: Any, interval: Any, span_heat_kw: float | None = None) -> bool:
    """One run of the lower floor's learner over ``interval``."""
    return await learners_of(coord)._async_learn_splits(interval, span_heat_kw)


def minutes_ago(minutes: float, now: datetime | None = None) -> datetime:
    return (now or datetime.now(UTC)) - timedelta(minutes=minutes)


def wish_ends(held: Any, *, block: bool = False) -> dict[str, datetime]:
    """Each channel's end of the boosts (or blocks) a ``BoostState`` holds, ended or not."""
    return {target: w.until for (kind, target), w in held.book.held.items() if kind == ("block" if block else "boost")}


def hold_wish(held: Any, channel: str, end: datetime, *, hours: float = 2.0, block: bool = False) -> None:
    """A boost (or block) ending at ``end`` put on the record as a load would, with no press behind it."""
    from heatpump_optimizer.wishes import Wish  # noqa: PLC0415
    start = (end.astimezone(timezone.utc) - timedelta(hours=hours)).astimezone(end.tzinfo)
    held.book.put(Wish("block" if block else "boost", channel, start, end))


def lay_over(action: Any, held: Any, now: datetime | None = None, **specs: Any) -> None:
    """``boost.overlay`` at ``now``, else just before the first end held: a wish of any date is in force."""
    from heatpump_optimizer import boost  # noqa: PLC0415
    ends = [w.until for w in held.book.held.values()]
    boost.overlay(action, held, boost.BoostOverlay(**specs), now or min(ends, default=datetime.now(UTC)) - timedelta(seconds=1))


def away_held(coord: Any, until: datetime | None = None) -> None:
    """The Away switch of ``coord`` on, until ``until`` or for good, with no press behind it."""
    from heatpump_optimizer import wishes  # noqa: PLC0415
    wishes.book_of(coord).put(wishes.Wish(wishes.AWAY, wishes.HOUSE, None, until))


class CapturingOptimizer:
    """Picklable optimize() stub for dst_checks (must not live in ``__main__``)."""

    def __init__(self, inner):
        self._inner = inner

    def optimize(self, *, inputs):
        from heatpump_optimizer.optimizer import OptimizationResult

        prices = inputs.forecast.prices
        start_time = inputs.start_time
        n = len(prices)
        return OptimizationResult(
            power_schedule=[1.0] * n,
            room_temp_trajectory=[21.0] * (n + 1),
            slab_temp_trajectory=[22.0] * (n + 1),
            timestamps=[
                start_time + timedelta(hours=0.25 * i) for i in range(n)
            ],
            prices=[float(p) for p in prices],
            predicted_cost=1.0,
            baseline_cost=1.0,
            predicted_savings=0.0,
            savings_percentage=0.0,
            optimal_setpoints=[21.0] * n,
            status="ok",
        )

    def get_current_action(self, result, now):
        return self._inner.get_current_action(result, now)


class ProcessProbeOptimizer:
    """An ``optimize`` the solve worker can actually unpickle (#511).

    The test harness puts ``tests/`` on ``PYTHONPATH`` precisely so
    a test job can be resolved there; a stub in a script's ``__main__`` cannot
    be, which is what makes it the negative case rather than this.
    """

    def optimize(self, *, inputs):
        return (os.getpid(), inputs)


class UnpicklableResult:
    """A value the solve worker can produce but can never send home (#524)."""

    def __reduce__(self):
        raise TypeError("this result refuses to pickle")


def unpicklable_result_job(*positional, **keywords):
    """A job the child resolves and runs; only its RESULT will not pickle."""
    return UnpicklableResult()


class UnpicklableResultOptimizer:
    """``optimize`` succeeds in the child and its result cannot come back.

    The sibling of ``ProcessProbeOptimizer``: same import story, so the only
    thing under test is what the worker does with a reply it cannot pickle.
    """

    def optimize(self, *, inputs):
        return UnpicklableResult()


class SleepyOptimizer:
    """``optimize`` runs in the child and answers only after ``seconds``.

    Stands in for a worker that is alive but silent: the parent's read sees
    no reply, no EOF and no error until the sleep ends.
    """

    def __init__(self, seconds: float) -> None:
        self.seconds = seconds

    def optimize(self, *, inputs):
        import os
        import time

        time.sleep(self.seconds)
        return ("slept", os.getpid(), inputs)


class TooSlowOptimizer:
    """Sleeps past the reply deadline on any job over ``units`` of counted work, and solves the rest.

    Stands in for a computer on which a full solve never finishes: a job without a budget is over any limit.
    """

    def __init__(self, inner, units: float, seconds: float) -> None:
        self.inner, self.units, self.seconds = inner, units, seconds

    def optimize(self, *, inputs):
        import time

        budget = inputs.limits.work_budget
        if budget is None or budget > self.units:
            time.sleep(self.seconds)
        return self.inner.optimize(inputs=inputs)

    def get_current_action(self, *args):
        return self.inner.get_current_action(*args)


def split_reply(pause_s: float, finish: bool = True) -> None:
    """Write a reply frame in two halves ``pause_s`` apart, then end the child.

    Stands in for a worker stopped mid-write after serialising its reply
    (SIGSTOP, a stalled host): the pipe turns readable, then goes quiet. The
    child exits after the frame, so the worker's own reply never follows it.
    """
    import os
    import pickle
    import sys
    import time

    blob = pickle.dumps(("ok", "split"), protocol=pickle.HIGHEST_PROTOCOL)
    out = sys.stdout.buffer
    out.write(blob[: len(blob) // 2])
    out.flush()
    time.sleep(pause_s)
    if finish:  # False: the child dies mid-frame, an end of stream mid-reply
        out.write(blob[len(blob) // 2:])
        out.flush()
    os._exit(0)


#: A published row's key -> its column in the payload's ``horizon``, where the two differ, per row list.
_ROW_COLUMNS = {
    "schedule": {"time": "t", "power": "space_power", "room_temp": "room", "upper_temp": "upper", "lower_temp": "lower"},
    "dhw_schedule": {"time": "t"},
    "space": {"reason": "space_reason", "heat_price": "space_heat_price"},
    "dhw": {"reason": "dhw_reason", "heat_price": "dhw_heat_price"},
}
_COLUMN_FILL = {"price_known": True, "solar_gain": 0.0, "displace": 0.0, "heat_pump_on": False}


def horizon(**lists):
    """A payload's ``horizon`` from the rows an entity publishes: ``schedule``, ``dhw_schedule``, ``space``, ``dhw``.

    Row ``i`` of every list given is step ``i``. A column no row names is filled as the plan fills a series it lacks.
    """
    from heatpump_optimizer.payload import PlanHorizon

    steps = max((len(rows) for rows in lists.values()), default=0)
    if not steps:
        return {}
    held = {c: [_COLUMN_FILL.get(c)] * steps for c in PlanHorizon.__annotations__ if c not in ("schedule_steps", "heat_source_price")}
    for name, rows in lists.items():
        for i, row in enumerate(rows):
            for key, value in row.items():
                if key == "heat_source_price":
                    held[key] = value
                else:
                    held[_ROW_COLUMNS[name].get(key, key)][i] = value
    return {**held, "schedule_steps": len(lists.get("schedule", ())) or steps}


def with_rows(data):
    """``data`` with the four row lists its entities publish put beside the ``horizon`` they are drawn from."""
    from heatpump_optimizer import plan_rows

    held = plan_rows.horizon_of(data)
    plans = {key: {**data[key], "forecast": rows(held)} if data.get(key) else data.get(key)
             for key, rows in plan_rows.FORECASTS.items() if key in data}
    return {**data, "schedule": plan_rows.schedule_rows(held), "dhw_schedule": plan_rows.dhw_schedule_rows(held), **plans}


# --- the learners' seam: what the suites call the learned state and its step, whoever holds them -----------------
#: The coordinator's name of each, ``old=new`` where the new one is more than the old without its underscore.
_LEARN_FIELDS, _LEARN_METHODS, _LEARN_HELPERS = (
    {old: new or old.lstrip("_") for old, _, new in (word.partition("=") for word in words.split())} for words in ("""
_buffer_cooling_rate _buffer_cooling_samples _last_buffer_temp_sample=_last_buffer_temp_sample
_last_buffer_sample_time=_last_buffer_sample_time _buffer_heating_since_sample=_buffer_heating_since_sample
_house_heat_loss_scale _house_heat_loss_samples _last_house_sample_time=_last_house_sample_time
_last_house_sample=_last_house_sample _splits _cop_baseline _cop_health_cusum _cop_scale _cop_samples _measured_cop
_vent_cusum _capacity_envelope _solar_aperture _internal_gains_profile _curve_learner _freq_map _flow_bias _emitter_learner
_thermal_learning_store=store""", """
_async_load_thermal_learning=async_load _async_save_thermal_learning=async_save _thermal_learning_payload=payload
_async_learn_interval=async_learn _async_learn_buffer_cooling=async_learn_buffer _track_curve_comfort=track_comfort
_load_scalar_learners=_load_scalars _load_t4b_learners=_load_folds _apply_cop_scale=_apply_cop_scale
_apply_buffer_cooling_rate=_apply_buffer_rate _apply_house_heat_loss_scale=_apply_house_scale
_void_heat_loss_learners=_void _heat_loss_anchors=_anchors _buffer_cooling_bounds=_buffer_bounds
_close_fabric_interval=_close_interval _async_learn_house_heat_loss=_async_learn_house _learn_measured_cop=_learn_cop
_fold_measured_cop=_fold_cop _fold_cop_evidence=_fold_cop_evidence _cop_reference_curve=_cop_reference
_observe_cop_health=_observe_cop_health _fold_capacity_envelope=_fold_capacity _fold_solar_aperture=_fold_aperture
_fold_internal_gains=_fold_gains""", """
_fold_flow_lift _interval_measured_heat_kw=measured_heat_kw _replay_interval=_replay_interval
_closed_carrying_lower_zone=_closed_interval _space_interval=_space_interval _propagated_slab=_propagated_slab
_space_evidence _store_admitted=_store_admitted _replay_gate=_replay_gate _async_earn_heat_basis=_async_earn_basis
_replay_fabric=_replay_fabric _async_learn_splits=_async_learn_splits _apply_split=_apply_split
_reanchor_heat_loss=_reanchor _async_learn_heat_span=_async_learn_span _watch_lift=_watch_lift"""))
_LEARN_MODULE = {"_replay_step": "replay_step", "_COP_CURVE_SHARE": "COP_CURVE_SHARE", "_COP_STORE_KEY": "COP_STORE_KEY", "_COP_BASELINE_KEY": "COP_BASELINE_KEY",
                 "_COP_HEALTH_CUSUM_KEY": "COP_HEALTH_CUSUM_KEY", "_HEAT_LOSS_ANCHOR_KEYS": "HEAT_LOSS_ANCHOR_KEYS"}
_LEARN_OLD = {new: old for part in (_LEARN_FIELDS, _LEARN_METHODS, _LEARN_HELPERS, _LEARN_MODULE) for old, new in part.items()}


def _stand_in_class():
    """A :class:`ThermalLearning` over a test's stand-in for the coordinator: its fields and overrides, the coordinator's own ports."""
    from heatpump_optimizer import coordinator, heat_energy, thermal_learning
    code = vars(thermal_learning.ThermalLearning)

    class StandIn(thermal_learning.ThermalLearning):
        def __init__(self, owner):
            object.__setattr__(self, "_owner", owner)

        def __getattribute__(self, name):
            owner = object.__getattribute__(self, "_owner")
            if name == "_ports":
                return coordinator._learning_ports(owner)
            if name == "_meter":
                return heat_energy.meter_of(owner)
            old = _LEARN_OLD.get(name, name)
            if hasattr(owner, old) and (old in _LEARN_FIELDS or old in _LEARN_METHODS or old in _LEARN_HELPERS):
                mine = getattr(owner, old)
                if old in _LEARN_FIELDS or getattr(mine, "__func__", mine) is not code.get(name):
                    return mine
            return object.__getattribute__(self, name)

        def __setattr__(self, name, value):
            setattr(self._owner, _LEARN_OLD.get(name, name), value)

    return StandIn


#: A name a mock took away before it puts the old one back -> where it stood.
_LEARN_GONE = {}
#: The first home's object -> every home's, of a name read before a swap.
_LEARN_HELD = {}


class _LearningCode:
    """The learners' functions and constants, to read or to swap: each takes the owner first.

    A name the coordinator reads as well is swapped in both, as one swap was when both stood in one file.
    """

    @staticmethod
    def _homes(name):
        from heatpump_optimizer import coordinator, thermal_learning
        return [home for home in (thermal_learning.ThermalLearning, thermal_learning, coordinator) if name in vars(home)]

    def __getattr__(self, name):
        homes = self._homes(name)
        if not homes:
            raise AttributeError(name)
        held = [vars(home)[name] for home in homes]
        _LEARN_HELD[id(held[0])] = held
        return getattr(homes[0], name)

    def __setattr__(self, name, value):
        homes = self._homes(name) or _LEARN_GONE[name]
        held = _LEARN_HELD.get(id(value), ())  # put back: to each home its own
        for home, mine in zip(homes, held if len(held) == len(homes) else [value] * len(homes)):
            setattr(home, name, mine)

    def __delattr__(self, name):
        _LEARN_GONE[name] = self._homes(name)
        for home in _LEARN_GONE[name]:
            delattr(home, name)


LEARNERS_CODE = _LearningCode()


def learners_of(owner):
    """``owner``'s learners: a coordinator's, or those of a test's stand-in for one."""
    learned = getattr(owner, "_learned", None)
    if learned is None:
        learned = _stand_in_class()(owner)
        try:
            owner._learned = learned  # one object an owner: the zone groups' record is kept by it
        except AttributeError:
            pass
    return learned


def with_learners(stand_in):
    """A stand-in handed to a function that stays the coordinator's and asks for the learners."""
    learners_of(stand_in)
    return stand_in


def record_owner(owner):
    """Who the learners' weak-keyed records (``zone_learning.watch_of``) are kept by."""
    return learners_of(owner)



def named(owner, name):
    """``owner``'s member called ``name``: a learner's by its new name, else the coordinator's own."""
    return getattr(learners_of(owner) if name in _LEARN_OLD else owner, name)


def copied(coord):
    """``coord``, a deep copy of a coordinator: its learners read the copy's cycle, not the original's."""
    from heatpump_optimizer import coordinator, heat_energy

    learned = learners_of(coord)
    learned._ports, learned._meter = coordinator._learning_ports(coord), heat_energy.meter_of(coord)
    return coord
