#!/usr/bin/env python3
"""Home Assistant itself, in the container an installation actually runs (#521).

``tests/deployment_shape.py`` (#513) builds the deployment *shape* -- the
production module name and the ``custom_components`` filesystem layout, with no
``tests/`` sibling -- and drives the process worker through it in about a
second. It says in its own docstring what it cannot do: ``homeassistant`` comes
from ``tests/hastub`` there, as it does in every other lane, so no script in
this directory has ever observed real Home Assistant import or setup semantics.
That is the third divergence of #513 and it is what let #511 -- every solve
failing, on every install, permanently -- ship green in v6.3.15.

This lane closes it by running the integration inside the official
``homeassistant/home-assistant`` image: real Home Assistant, real interpreter,
real ``/config/custom_components/heatpump_optimizer`` path, real
``custom_components.*`` qualified name, real config-entry setup. It runs
nightly and on pull requests when ``closure-scope`` sets ``nightly_ha``
(tests.yml). It costs minutes, needs Docker, and can go red for reasons
outside this repository.

THE ASSERTION THAT MATTERS IS THAT A PLAN CAME OUT. Setup succeeded throughout
#511; it was the solve that failed. A lane asserting only "the integration
loaded" would have been green for the whole of that release, so the checks are
ordered outward from ``plan:*`` rather than inward from "it booted".

Deliberately NOT pytest-homeassistant-custom-component. Its layout puts the
repository root on ``sys.path`` and keeps a ``tests/`` sibling, which is the
branch of ``coordinator._worker_env`` no installation takes -- so #511 may not
reproduce under it at all. It would buy real Home Assistant import semantics
while staying blind to the defect that motivated the work.

WHAT THIS LANE DOES NOT COVER, stated the way ``deployment_shape.py`` states
its own limit:

* **Tibber.** Prices are the one input whose absence stops a solve outright
  (``_fetch_tibber_prices`` raises ``UpdateFailed`` once the last published
  prices no longer cover now; while they do, a failed fetch is bridged), and
  the real endpoint needs a live account. ``api.tibber.com`` is redirected to a local TLS server
  in the container by ``--add-host``, whose certificate is added to the trust
  store the shared aiohttp session uses. Production code is not patched: the
  real URL, the real session and real TLS are exercised; only the counterparty
  is ours. The Tibber *account* path -- reauth, a refused token -- is not
  covered.
* **Actuation.** No heat-pump switch, valve or frequency entity is configured,
  and the two ECL110 MQTT topics are blanked because the container has no
  broker, so ``_apply_action`` and its followers are reached but write
  nowhere. This lane observes that a plan exists, not that it was carried out.
* **Home Assistant's own complaints.** Its loop protection fired twice on this
  integration on this lane's first green run (#525); #540 moved both off the
  loop, so ``KNOWN_BLOCKING`` is empty and ANY report against this package now
  fails ``log:no_new_blocking_call``. ``log:blocking_report_parsed`` catches a
  reword of the half naming the source line. A reword of ``Detected blocking
  call to`` empties the loose anchor; ``log:blocking_positive_control`` is the
  deliberate on-loop relative ``import_module`` (#588) that must still match the same regex.
* **The config flow.** The entry is seeded into ``.storage/core.config_entries``
  from the defaults recorded in ``tests/golden/config_flow.json``, so the nine
  setup steps are not driven here. ``tests/entities.py`` and the golden lane own
  the flow itself.

AND MOST OF WHAT A CONTAINER COULD ASSERT, WHICH THE FOUR LIMITS ABOVE DO NOT
SAY (#533). The programme's production-escape analysis derives fourteen
assertions for this lane; the four above are not any of the ten missing ones,
so a reader had to re-derive the gap to find it. Written down instead:

===  ====================================================  ==========  =======
A    what it asserts                                       escapes     state
===  ====================================================  ==========  =======
A1   the entry reaches ``loaded``, both image tags         6           done
A2   a plan was actually produced                          4           done
A3   the published-state sweep, judged by HA's machinery   named set   done
A4   availability conjoins the coordinator (fault-inject)  6           done
A5   the entry round-trips through its own forms           9           done
A6   corrupt-store resilience                              4           done
A7   the log carries none of this integration's failures   5           partial
A8   services register once; no leftover per-entry handlers 3          done
A9   reload without growth                                 3           done (partial)
A10  diagnostics leak no credential and no location        2           #585
A11  a failing service raises, it does not no-op           3           done
A12  an older schema version migrates                      1           done
A13  the currency follows the instance                     1           done
A14  setup does not block the event loop                   1           partial
A15  the loop keeps ticking through the options flow       #1758       done
A16  the debug bundle through HA's serializer, capped      #1940       done
A17  a finished solve is published before anything else    v11.1.1     done
A18  a notice reaches an automation's event, in words       ADR-011     done
===  ====================================================  ==========  =======

A3's named set is the §4 A3 row of the production-escape analysis, counted at
this merge base by listing those identifiers (not by carrying a filed total):
E71, E33, E19, E45, E6, E74, E73, E77, E47, E113, E137, E138, E78, E7, E119.
A4's named set is the §4 A4 row, listed (not a carried total): E57, E76, E30,
E77, E75, E72. It breaks the Tibber counterparty (HTTP 500, not 401 -- 401
starts reauth) in phases and does not poke ``last_update_success`` or the
coordinator's prices. While the last published prices cover now, the 500 is
bridged (``a4:bridged``, #3454), and so is a 200 whose curve ended before now
(``a4:ended_refused``, #4489). Once the outage has outlasted those prices, the
500 fails the update. The counts are
bullet-level, stable in ranking and about +/-15 in absolute terms; the two
largest classes in the record -- solver numbers and card geometry, 68 escapes
between them -- are out of this lane's reach by construction, so this is the
deployment-shape and HA-citizenship lane and not a general safety net.
A6/A11/A12/A13 are demanded by name in ``INSIDE_CHECKS`` the same way A4 is.
A5/A8/A9 (#587): the form count is derived from ``_OPTION_PAGES`` plus the two
menus, and the service catalog from ``services.yaml``, not from the filed 23/11.
A8's "0 remain" is leftover *per-entry* handlers after both entries unload;
the domain catalog stays, because action-setup registers once on ``async_setup``.
A9 stays partial: the ceiling is the first sample, not zero, because a standing
STOP reap and update listener are load-bearing (#540); leaks only visible as
long-horizon growth (debouncer, in-flight refresh, MQTT) are outside it.
A15 is a diagnostic, not a barrier (#1758): the v6.6.0 options-flow freeze has
no established cause, so its third boot, two-zone + DHW, measures the loop's
largest gap across an untouched exit, a changed save and a burst of changed
saves in menu mode, and dumps any stall while it is open.
A16 is the size check the debugger pre-study owed this lane (#1940, its
section 8): a planted week goes through ``diagnostics`` and then the file the
diagnostics download writes (``ha_download_writer``), once as many rows as
``INLINE_CAP_BYTES`` carries inline beside the entry's other keys as measured
(``debugger.rest_bytes``), less a 512-row margin (carried whole, the
file within the cap), and once a megabyte past it (the summary, the file
within the cap).
A17 slows the solver by ``PUB_SOLVE_S``, asks for a refresh during solves and
turns the price tiles on, then times each finished main solve to the state
event that shows its plan (``dev/audit/rca/R12-no-plan-held-back.md``). Its
quiet arm is the null control; ``pub:exercised`` refuses a run in which no
request landed mid-solve or no extra solve ran. ``PUB_SOLVE_S`` is waited on
the loop, so this times the order of a cycle, never the solver.

    python tests/nightly_ha.py --image homeassistant/home-assistant:2025.2.0

Nightly, on dispatch, and on a pull request whose three-dot diff touches this
file or another one the driver reads outside the package (``closure-scope``'s
``nightly_ha`` output in ``tests.yml``, #2056's root cause): a check whose
container half no other lane runs is run before it merges.

The same file is the driver that runs inside the container (``--inside``); the
container half never sees this repository, only ``/config`` and its own two
mounted files.
"""
from __future__ import annotations

import argparse
import ast
import asyncio
import contextlib
import dataclasses
import importlib
import importlib.util
import json
import math
import os
import re
import shutil
import subprocess
import sys
import tempfile
import threading
import time
import types
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

# Home Assistant loads an integration from ``<config>/custom_components/<domain>``.
CONFIG_DIR_NAME = "custom_components"
PACKAGE_NAME = "heatpump_optimizer"
PACKAGE_REL = f"{CONFIG_DIR_NAME}/{PACKAGE_NAME}"

# Inside the container, ``IN_DRIVER_DIR`` holds this file, the seed, the A3 roster,
# ha_contract.py, hastub/, and py-spy when staged, so
# nothing on the driver's own ``sys.path`` can make the package under test
# resolvable by accident -- the trap `deployment_shape.py` calls out.
IN_CONFIG = "/config"
IN_DRIVER_DIR = "/opt/hpo"
IN_SEED = f"{IN_DRIVER_DIR}/seed.json"
IN_ROSTER = f"{IN_DRIVER_DIR}/nightly_a3_roster.json"
ROSTER_NAME = "nightly_a3_roster.json"
# tests/hastub and tests/ha_contract.py, mounted beside the driver (#536). The
# contract module is run TWICE here -- once with the stub on PYTHONPATH and once
# without -- because this container is the only place in this repository where
# both providers exist at all. Neither run is on the boot path: the stub is
# never put on the interpreter's own sys.path, only into a subprocess env.
IN_CONTRACT = f"{IN_DRIVER_DIR}/ha_contract.py"
IN_HASTUB = f"{IN_DRIVER_DIR}/hastub"
LOG_NAME = "home-assistant.log"

TIBBER_HOST = "api.tibber.com"
# HTTP 500, not 401: 401 starts reauth (D10-08) and is a different path from E57.
# The 500 raises UpdateFailed only once the published prices no longer cover now;
# before that it is bridged (see clock_ahead).
_PRICE_SOURCE_BROKEN = False
# A 200 whose curve ended before now: the counterparty answers, but nothing it
# published covers the present. It is refused, and the last good prices stay (#4489).
_PRICE_CURVE_ENDED = False
# Longer than a whole published curve (``_hourly_prices``: 70 h past now): how old
# that ended curve is, and how long A4's outage lasts.
_ENDED_CURVE_AGE = timedelta(days=3)

MARKER = "<<<nightly-ha-json>>>"

# A3 named identifiers, re-derived at this merge base from the analysis §4
# A3 row by listing them. Do not substitute a carried total.
A3_NAMED_ESCAPES = (
    "E71", "E33", "E19", "E45", "E6", "E74", "E73", "E77", "E47",
    "E113", "E137", "E138", "E78", "E7", "E119",
)

# Demanded by name from tests/entities.py. Must not grow a fault-injection
# check: A4 is the other half of the #521 assertion-2 split.
A3_INSIDE = (
    "a3:roster",
    "a3:orjson",
    "a3:finite",
    "a3:device_class_state_class",
    "a3:no_constructor_defaults",
)

# Demanded by name from tests/entities.py. A4 is the fault-injection half of
# the #521 assertion-2 split; listed from the §4 A4 row, not a carried total.
A4_NAMED_ESCAPES = (
    "E57", "E76", "E30", "E77", "E75", "E72",
)
A4_INSIDE = (
    "a4:bridged",
    "a4:ended_refused",
    "a4:failed",
    "a4:unavailable",
    "a4:buttons",
    "a4:no_stale",
    "a4:recovered",
)

# Demanded by name from tests/entities.py. #509 already closed (#535);
# A10 pins the landed privacy rule, it does not re-open a red nightly.
A10_INSIDE = (
    "a10:no_credential",
    "a10:no_precise_location",
)
A10_COORDINATE_KEYS = frozenset({"latitude", "longitude"})
A10_MAX_COORDINATE_DECIMALS = 2

# A5/A8/A9 named identifiers, listed from #587. Do not substitute a carried total.
A5_NAMED_ESCAPES = (
    "E85", "E116", "E117", "E26", "E44", "E42", "E43", "E41", "E31",
)
A8_NAMED_ESCAPES = ("E37", "E99", "E38")
A9_NAMED_ESCAPES = ("E56", "E2", "E105")

# Demanded by name from tests/entities.py. A4 is a different assertion.
A5_INSIDE = (
    "a5:pages_ok",
    "a5:byte_unchanged",
    "a5:service_examples",
    "a5:service_bounds",
)
A8_INSIDE = (
    "a8:register_once",
    "a8:deregister",
    "a8:already_configured",
)
A9_INSIDE = (
    "a9:reload_loaded",
    "a9:roster_unchanged",
    "a9:no_growth",
)
# Demanded by name from tests/entities.py. A4 is a different assertion.
A6_INSIDE = (
    "a6:list",
    "a6:string",
    "a6:number",
    "a6:loaded",
)
A11_INSIDE = (
    "a11:no_entry",
    "a11:invalid",
    "a11:run_failed",
)
A12_INSIDE = ("a12:migrates",)
A13_INSIDE = ("a13:currency",)
A16_INSIDE = ("a16:debug_inline", "a16:debug_capped")
A18_INSIDE = ("a18:message_told", "a18:message_waits")
# Demanded by name from tests/entities.py.
PUB_INSIDE = (
    "pub:quiet",
    "pub:exercised",
    "pub:before_next_solve",
    "pub:before_extra_solve",
    "pub:in_time",
)
# The time each solve is made to take on top of its own. A plan held behind one
# more solve is late by at least this much, so the bound sits at half of it.
PUB_SOLVE_S = 6.0
PUB_BOUND_S = PUB_SOLVE_S / 2
PUB_REQUESTS = 2  # a refresh is asked for during this many solves in a row
PUB_WAIT_S = 240.0  # per arm; an arm that never ends is judged on what it saw
PUB_MARK = 5000.0  # plan n is published with this cost plus n
# Four stores, four type-wrong payloads. The dict case must not take
# the entry down; list/string/number are the named corrupt checks.
A6_STORE_CASES = (
    ("accuracy", [1, 2, 3]),
    ("thermal_learning", "nonsense"),
    ("energy", 7),
    ("price_model", {"samples": "x"}),
)
# The issue's trial count, not a derived population.
A9_RELOADS = 5
# Upper bound, in seconds, on one A9 settle. A leaked task that never ends
# holds the wait to this bound and is still counted.
A9_SETTLE_S = 60.0
A8_SECOND_ENTRY_ID = "01JHPA9NGHTHACNTNR00000002"

# A15 (#1758): the loop-stall heartbeat over the options round-trips. Its own
# boot (``--heartbeat-only``) with a two-zone + DHW seed, so nothing it saves
# reaches the A3-A13 run. Demanded by name like every other arm.
HB_INSIDE = (
    "hb:positive_control",
    "hb:untouched_exit",
    "hb:changed_save",
    "hb:menu_saves",
)
HB_TICK_S = 0.001  # the 1 ms call_later probe #1758 asks for
HB_POLL_S = 0.02  # how often the watching thread reads the last tick
HB_DUMP_S = 0.25  # a stall this long is dumped while it is still open
HB_MAX_DUMPS = 3  # per scenario, so a slow runner cannot flood the log
# DESIGN CHOICE (fixer.md step 11): a one-second gap is a freeze a user sees,
# and the sysid fit's measured 43-228 ms on the loop (#1658) stays under it.
HB_FREEZE_S = 1.0
HB_HANG_S = 60.0  # no tick at all this long: report by name, then exit
HB_CONTROL_S = 0.6  # the positive control's CPU spin, over HB_DUMP_S
# The out-of-process sample a stall dump takes. On an interpreter that ships
# CPython's own remote unwinder (3.14+) it is that unwinder, run in a child;
# elsewhere (the 3.13 floor) the staged ``py-spy dump --nonblocking``. py-spy
# 0.4.2 cannot walk some CPython 3.14.9 HA processes at all: past "Found
# interpreter" it spins in its stack walk, blocking or not, for the life of the
# process, so every try of the control hung (nightly run 40806276912;
# R10-FLY-NIGHTLY-HB measured it locally). The stdlib unwinder answered on every
# probe of the processes py-spy hung on.
_STDLIB_SAMPLE = (
    "import sys, _remote_debugging as rd\n"
    "for t in rd.RemoteUnwinder(int(sys.argv[1]), all_threads=True).get_stack_trace():\n"
    "    print(f'Thread {t.thread_id}')\n"
    "    for f in t.frame_info:\n"
    "        print(f'    {f.funcname} ({f.filename}:{f.lineno})')\n"
)
# A healthy sample returned in at most 0.15 s on all 710 in-image py-spy samples
# the #2479 RCA took (dev/audit/rca/nightly-ha-pyspy-timeout.md), so 5 s is over
# 30x that, and a hung one costs 5 s instead of the 30 it once did.
SAMPLE_TIMEOUT_S = 5.0
# The control tries a fresh spin, sampled once, up to this many times. On real
# HA a retry was measured NOT to rescue a py-spy hang, which holds for the life
# of the process (R10-NIGHTLY-PYSPY-RETRY, F6 and F7). The retry is kept because
# it bounds what a red costs, and because a try whose sample came back late,
# missed the spin or answered rc!=0 is retried rather than failed.
HB_CONTROL_TRIES = 3
HB_CONTROL_REST_S = 1.0  # loop time between tries, so each spin starts afresh
# Each spin outlasts HB_CONTROL_S until its sample has returned, so a slow but
# healthy sample still finds it; bounded by the sample's own timeout, under
# HB_HANG_S. Worst case for the whole control, every try hung:
# HB_CONTROL_TRIES * (HB_CONTROL_HOLD_S + HB_CONTROL_REST_S) = 21.75 s, which
# tests/entities.py pins under 22 s.
HB_CONTROL_HOLD_S = HB_DUMP_S + SAMPLE_TIMEOUT_S + 1.0
HB_SETTLE_S = 120.0  # wait for the last reload's first solve to finish
# Every scenario stays measured this long after its last action, before any
# settling: work an abort or a save defers (a listener, a scheduled refresh)
# lands inside the window. Without it an untouched exit closed in 1-7 ms on
# real HA, before the first 1 ms tick (#1870 review, dispatch 37079055904).
HB_DWELL_S = 3.0
# "Several changed saves in a row": odd, so the burst ends on a changed value.
HB_MENU_SAVES = 5
HB_PAGE = "comfort"
HB_KEY = "target_temperature"
HB_STEP = 0.5  # the changed value is the seed's plus this, then alternates
HB_LOWER_FLOOR_ENTITY = "sensor.ci_lower_floor_temperature"

# What the container half must report. The outer half requires this set
# exactly: a driver that dies after two checks, or one whose checks were
# quietly renamed away, fails here instead of looking like a pass. A no-op is
# indistinguishable from a pass unless something demands the checks by name.
INSIDE_CHECKS = (
    "shape:package_at_config_path",
    "shape:no_tests_sibling",
    "shape:inherited_pythonpath_cannot_mask",
    "ha:home_assistant_is_real",
    "ha:core_running",
    "entry:loaded",
    "entities:registered",
    "entities:coordinator_healthy",
    "entities:none_unavailable_by_coordinator",
    "plan:optimization_result",
    "plan:last_optimization_published",
    "plan:current_action_published",
    "plan:setpoints_non_empty",
    "plan:no_solve_repair",
    # #536. The stub half runs here rather than in the gate for one reason: the
    # comparison needs both providers in one process tree, and the gate has
    # only ever had one.
    "contract:real_provider",
    "contract:stub_provider",
    "contract:probes_agree",
    *A3_INSIDE,
    *A4_INSIDE,
    *A10_INSIDE,
    *A5_INSIDE,
    *A8_INSIDE,
    *A9_INSIDE,
    *A6_INSIDE,
    *A11_INSIDE,
    *A12_INSIDE,
    *A13_INSIDE,
    *A16_INSIDE,
    *A18_INSIDE,
    *PUB_INSIDE,
    *HB_INSIDE,
)

# Judged by the outer half, over the container's combined output and the log
# file the run left in the bind mount. The worker child inherits the parent's
# stderr (``coordinator._ensure_worker`` passes ``stderr=None``), so its
# traceback lands on the container's stderr and never in home-assistant.log --
# which is why both streams are scanned rather than the log alone.
#
# Demanded by name, exactly as ``INSIDE_CHECKS`` is, and for the same reason
# its comment gives. Until #533 nothing referenced this tuple at all: it was a
# roster the run never consulted, so a check deleted or renamed out here left
# a shorter green run and no other trace. ``run:all_checks_ran`` is the demand
# and names itself in its own roster.
OUTSIDE_CHECKS = (
    "run:driver_reported",
    "run:exit_status",
    "run:all_checks_ran",
    "log:no_module_not_found",
    "log:no_worker_exit",
    "log:no_integration_traceback",
    "log:blocking_report_parsed",
    "log:no_new_blocking_call",
    "log:blocking_pin_not_stale",
    "log:blocking_positive_control",
    "log:no_deprecated_member",
)

FORBIDDEN = {
    "log:no_module_not_found": "ModuleNotFoundError",
    "log:no_worker_exit": "process worker exited rc=",
}

TRACEBACK_HEAD = "Traceback (most recent call last):"

#: Home Assistant's two deprecation reports that name an integration: the
#: entity-member one (``migrate_deprecated_entity_members``) and the one
#: ``helpers.deprecation`` logs for a deprecated constant, alias, function or
#: class a custom integration reached ("The deprecated alias UNDEFINED was used
#: from heatpump_optimizer", 2026.12.0). Only the first was read until that
#: report stood in the stable lane's log under a passing check.
DEPRECATED_MEMBER = "provides the deprecated"
DEPRECATED_USE = re.compile(r"The deprecated \w+ \S+ was \w+ from (\w+)\.")

# The repairs that mean the solve route itself is in trouble. Named rather than
# "the integration raised nothing", because a defaults-only entry with no
# lower-floor sensor and no legionella schedule legitimately raises others, and
# a check that failed on those would become pressure to weaken it later.
# solve_worker_fallback is #515's, a line held in the log (``messages``): with an in-process fallback in place a
# worker that can unpickle nothing still produces a plan, so without this the
# plan checks alone would call a degraded install healthy.
SOLVE_REPAIRS = frozenset({"solve_failures", "solve_worker_fallback"})

# Home Assistant's own loop protection, which no lane using tests/hastub can
# see -- `homeassistant.util.loop` does not exist there. Its report carries a
# stack, so it is picked out by its own rule instead of being counted as an
# exception traceback.
#
# `BLOCKING_CALL` is built FROM `BLOCKING_AT_OURS` rather than beside it, so
# the loose anchor and the strict pin cannot drift apart. The loose one asks
# only whether Home Assistant blamed this package; the strict one also reads
# the source line, which is the half an upstream reword would take away. A
# report the loose regex claims and the strict one cannot parse is that
# reword, and `log:blocking_report_parsed` is where it lands -- because
# without it the pin degrades to always-pass and says nothing (#533).
_BLOCKING_AT = (
    r"Detected blocking call to (\S+) .* at "
    rf"({re.escape(PACKAGE_REL)}/[\w./]+)"
)
BLOCKING_AT_OURS = re.compile(_BLOCKING_AT)
BLOCKING_CALL = re.compile(_BLOCKING_AT + r", line \d+: (.*?) \(offender:")

# A RATCHET, IN BOTH DIRECTIONS, AND BOTH DIRECTIONS FAIL.
#
# `log:no_new_blocking_call` refuses growth: an offender not listed here is a
# new defect. `log:blocking_pin_not_stale` refuses decay: an offender listed
# here that the run did not produce has been FIXED, and a pin outliving its
# defect would pass while pinning nothing. #525's two entries stood here after
# #540 removed both, and the run went green either way -- one check with a
# subset test and a detail line cannot report the second direction, because a
# shrunken pin is a pass and `Checks.check` blanked the detail on a pass.
#
# The two directions are separate checks rather than an equality test for the
# reason the old comment measured: an offender on a conditional path (#525's
# `worker.wait`, reached only while the worker is alive) is legitimately
# absent from some runs. Equality would fail such a run for a second, unrelated
# reason. Two checks name which direction moved, and a pinned entry whose path
# is that conditional does not belong here in the first place.
#
# Empty since #540 (#533): the import went to `async_add_import_executor_job`
# and the reap to `async_add_executor_job`, so ANY report against this package
# now fails the lane -- the strongest form, and the one an empty pin cannot go
# stale in. If #540's fix is incomplete, this lane says so by name.
#
# It said so, and the correction belongs where the next pin is decided. #540
# moved ONE of the reap's two routes; the `atexit` backstop kept a polling
# `Popen.wait(timeout=2)`, and this lane reported it (run 34453886319).
#
# A REPORT IS NOT BY ITSELF AN ON-LOOP CALL. `homeassistant.util.loop`'s
# `protect_loop` fires on `threading.get_ident() == loop_thread_id` -- the id
# `block_async_io.enable` recorded at startup -- and never asks whether a loop
# is still RUNNING. So a handler `atexit` invokes, on that same thread after the
# loop is gone, is reported in the same words as a genuine on-loop call, while a
# call offloaded with `async_add_executor_job` is on another thread and is never
# reported at all. The log carries the discriminator: the warning ends with
# `traceback.format_stack(f=integration_frame.frame)`, which prints the
# offender's CALLERS, so one frame means no Python caller -- the C-level
# `atexit` -- and the record's thread is `MainThread` for that and for a real
# on-loop call but not for an executor job. Read those before naming the defect:
# the fix the `atexit` route needs differs in kind from the one the on-loop
# reading implies, and #533's report named a line whose two call sites were
# both already correct.
#
# Establish the caller before adding an entry below, and add none for a line an
# on-loop route could also reach: the key is (call, file, source snippet), so
# such an entry is indistinguishable from the same line reached from a coroutine
# and would mask the #525 class at the site this pin exists to watch.
KNOWN_BLOCKING: frozenset[tuple[str, str, str]] = frozenset()
BLOCKING_REPORT = "Detected blocking call to"
# The probe must not reach the pin. Home Assistant 2025.2.0 de-duplicates at
# ``(integration, filename, lineno)`` (``homeassistant.util.loop``
# ``_PREVIOUSLY_REPORTED``; a repeat is DEBUG). ``import_module`` is wrapped
# ``strict=False`` and is skipped when ``args[0]`` is already in
# ``sys.modules``, from 2027.1 also when its absolute form is
# (``block_async_io._check_import_call_allowed``). The probe names a module
# that does not exist, so no release can find it loaded. A begin/end
# window keeps shutdown (#525's second offender) in the pin half; one
# sentinel after the probe would hide it.
BLOCKING_PROBE_BEGIN = "<<<nightly-ha-blocking-probe-begin>>>"
BLOCKING_PROBE_END = "<<<nightly-ha-blocking-probe-end>>>"
BLOCKING_POSITIVE_CONTROL = "log:blocking_positive_control"
BLOCKING_PROBE_MODULE = ".nightly_blocking_probe"

# Config-option keys that seed a thermometer. Popped for A3(e)'s second seed.
THERMOMETER_KEYS = (
    "indoor_temp_entity",
    "outdoor_temp_entity",
    "dhw_temp_entity",
    "buffer_tank_temp_entity",
    "floor_return_temp_entity",
    "lower_floor_temp_entity",
    "valve_outlet_temp_entity",
    "wood_tank_top_entity",
    "wood_tank_bottom_entity",
)


# --- shared reporting -------------------------------------------------------


class Checks:
    """A pass/fail record that survives the container boundary as JSON."""

    def __init__(self) -> None:
        self.results: dict[str, list] = {}

    def check(self, name: str, cond: object, detail: str = "") -> bool:
        """Record a check. The detail is kept whether it passed or failed.

        Blanking it on pass is how the stale ``KNOWN_BLOCKING`` pin stayed
        invisible (#533): its detail names the offenders pinned but not seen,
        and a pin that has gone stale *passes*, so the one line that would
        have reported it was exactly the line thrown away. A detail is a
        measurement, not an excuse for a failure -- write it to read in both
        states, because it is only ever printed in one of them by accident.
        """
        ok = bool(cond)
        self.results[name] = [ok, detail]
        print(f"  {'ok  ' if ok else 'FAIL'} {name}" + (f"  [{detail}]" if detail else ""))
        return ok

    def failures(self) -> list[str]:
        return [n for n, (ok, _) in self.results.items() if not ok]


def _collect_entity_ids() -> list[str]:
    """Entity ids ``async_setup_entry`` adds. Host only; container reads the staged copy.

    Same rule as ``tests/entities.py`` ``collect()`` over ``PLATFORM_LIST``.
    Does not import ``entities`` (that file is the suite).
    """
    tests_dir = str(Path(__file__).resolve().parent)
    cc = str(ROOT / "custom_components")
    stub = str(Path(tests_dir) / "hastub")
    for path in (stub, tests_dir, cc):
        if path not in sys.path:
            sys.path.insert(0, path)
    from harness import FakeCoordinator, FakeEntry, FakeHass
    import heatpump_optimizer as integration

    def collect(module):
        added = []

        def add_entities(entities):
            added.extend(entities)

        coordinator = FakeCoordinator({})
        coordinator._month_totals = {"dhw": (41.5, 62.25), "space": (120.0, 180.0)}
        hass = FakeHass()
        entry = FakeEntry()
        entry.runtime_data = coordinator
        asyncio.run(module.async_setup_entry(hass, entry, add_entities))
        return added

    return sorted(
        e.entity_id
        for p in integration.PLATFORM_LIST
        for e in collect(importlib.import_module(f"heatpump_optimizer.{str(p)}"))
        if getattr(e, "entity_id", None)
    )


def load_committed_roster() -> list[str]:
    """Expected entity ids. Container: the staged collect() copy. Host: collect()."""
    staged = Path(IN_ROSTER)
    if staged.is_file():
        data = json.loads(staged.read_text())
        if not isinstance(data, list) or not all(isinstance(x, str) for x in data):
            raise ValueError(f"{ROSTER_NAME} is not a JSON list of strings")
        return data
    return _collect_entity_ids()


def json_bytes_ha(obj: object) -> bytes:
    """Home Assistant's serializer -- the orjson boundary this check exists for."""
    try:
        from homeassistant.helpers.json import json_bytes
    except ImportError as exc:
        raise RuntimeError(
            "homeassistant.helpers.json is absent; A3(b) cannot judge the orjson boundary"
        ) from exc
    return json_bytes(obj)


def _state_dump_obj(state: object) -> object:
    as_dict = getattr(state, "as_dict", None)
    if callable(as_dict):
        return as_dict()
    return {
        "state": getattr(state, "state", None),
        "attributes": dict(getattr(state, "attributes", None) or {}),
    }


def _nonfinite_paths(node: object, path: str, found: list[str]) -> None:
    if isinstance(node, bool):
        return
    if isinstance(node, dict):
        for key, value in node.items():
            _nonfinite_paths(value, f"{path}.{key}", found)
    elif isinstance(node, (list, tuple)):
        for index, value in enumerate(node):
            _nonfinite_paths(value, f"{path}[{index}]", found)
    elif isinstance(node, (int, float)) and not math.isfinite(float(node)):
        found.append(f"{path}={node!r}")


def _close(value: object, default: object) -> bool:
    if default is None or not isinstance(value, (int, float)) or isinstance(value, bool):
        return False
    if not isinstance(default, (int, float)) or isinstance(default, bool):
        return False
    return math.isclose(float(value), float(default), rel_tol=0.0, abs_tol=1e-9)


def check_a3_roster(
    checks: Checks,
    registered_ids: list[str],
    expected: list[str] | None = None,
) -> None:
    want = set(expected if expected is not None else load_committed_roster())
    got = set(registered_ids)
    checks.check(
        "a3:roster",
        got == want,
        f"{len(got)} registered, {len(want)} in the committed collect() roster; "
        f"missing={sorted(want - got)}; extra={sorted(got - want)}",
    )


def check_a3_orjson(
    checks: Checks,
    items: list[tuple[str, object]],
    dumps=None,
) -> None:
    serialize = dumps if dumps is not None else json_bytes_ha
    bad = []
    for entity_id, obj in items:
        try:
            serialize(obj)
        except Exception as exc:
            bad.append(f"{entity_id}:{type(exc).__name__}:{exc}")
    checks.check(
        "a3:orjson",
        not bad,
        f"{len(bad)} failed HA json_bytes"
        + (f"; first: {bad[:3]}" if bad else ""),
    )


def check_a3_finite(checks: Checks, items: list[tuple[str, object]]) -> None:
    found: list[str] = []
    for entity_id, obj in items:
        _nonfinite_paths(obj, entity_id, found)
    checks.check(
        "a3:finite",
        not found,
        f"{len(found)} non-finite" + (f"; {found[:6]}" if found else ""),
    )


def check_a3_device_class_state_class(
    checks: Checks,
    pairs: list[tuple[str, object, object]],
    table=None,
) -> None:
    if table is None:
        from homeassistant.components.sensor import DEVICE_CLASS_STATE_CLASSES

        table = DEVICE_CLASS_STATE_CLASSES
    forbidden = []
    for entity_id, device_class, state_class in pairs:
        if not device_class or not state_class:
            continue
        allowed = table.get(device_class)
        if allowed is None:
            allowed = table.get(str(device_class))
        if allowed is None:
            continue
        allowed_s = {str(item) for item in allowed}
        if str(state_class) not in allowed_s:
            forbidden.append(f"{entity_id}:{device_class}+{state_class}")
    checks.check(
        "a3:device_class_state_class",
        not forbidden,
        f"{len(forbidden)} forbidden pair(s)"
        + (f": {forbidden[:6]}" if forbidden else ""),
    )


def _thermal_defaults():
    try:
        from custom_components.heatpump_optimizer.thermal_model import ThermalState
    except ImportError:
        from heatpump_optimizer.thermal_model import ThermalState
    return ThermalState()


def _numeric_constructor_defaults(state) -> list[float]:
    """Finite numeric fields of a ThermalState instance, from the constructor."""
    out: list[float] = []
    for field in dataclasses.fields(type(state)):
        value = getattr(state, field.name)
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            continue
        if not math.isfinite(float(value)):
            continue
        out.append(float(value))
    return out


def check_a3_no_constructor_defaults(
    checks: Checks,
    records: list[dict],
    *,
    defaults=None,
    roster: list[str] | None = None,
) -> None:
    """Available temperature/climate/volume must not be a ThermalState default.

    An empty records list is a sweep that judged nothing, not a pass.
    """
    if not records:
        checks.check(
            "a3:no_constructor_defaults",
            False,
            "empty sweep: no published states were judged",
        )
        return
    state = defaults if defaults is not None else _thermal_defaults()
    numeric_defaults = _numeric_constructor_defaults(state)
    offenders = []
    for rec in records:
        entity_id = rec["entity_id"]
        published = rec.get("state")
        attrs = rec.get("attributes") or {}
        unavailable = published in ("unavailable", "unknown", "none", None)
        device_class = rec.get("device_class") or attrs.get("device_class")
        if str(device_class) == "volume_storage":
            if not unavailable:
                offenders.append(f"{entity_id}:available volume_storage={published!r}")
            continue
        if not unavailable and str(device_class) == "temperature":
            try:
                value = float(published)
            except (TypeError, ValueError):
                value = None
            if value is not None and any(_close(value, d) for d in numeric_defaults):
                offenders.append(f"{entity_id}:temperature={value}")
        if entity_id.startswith("climate.") and not unavailable:
            for key, raw in attrs.items():
                if "temperature" not in str(key).lower():
                    continue
                if any(_close(raw, d) for d in numeric_defaults):
                    offenders.append(f"{entity_id}.{key}={raw!r}")
    checks.check(
        "a3:no_constructor_defaults",
        not offenders,
        f"{len(offenders)} constructor default(s) published as available"
        + (f": {offenders[:8]}" if offenders else ""),
    )


def _json_decimal_places(value: object) -> int | None:
    """Decimal places in the JSON spelling, or None if ``value`` is not a number.

    The #585 rule is about the published token, not float equality: 59.330
    dumped as ``59.33`` is two places.
    """
    if isinstance(value, bool):
        return None
    if isinstance(value, (int, float)):
        dumped = json.dumps(value)
    elif isinstance(value, str):
        try:
            float(value)
        except ValueError:
            return None
        dumped = value if "." in value else json.dumps(float(value))
    else:
        return None
    if "." not in dumped:
        return 0
    return len(dumped.split(".", 1)[1])


def _a10_coordinate_hits(node: object, path: str = "") -> list[str]:
    hits: list[str] = []
    if isinstance(node, dict):
        for key, value in node.items():
            here = f"{path}.{key}" if path else str(key)
            if key in A10_COORDINATE_KEYS:
                places = _json_decimal_places(value)
                if places is not None and places > A10_MAX_COORDINATE_DECIMALS:
                    hits.append(f"{here}={value!r} ({places} dp)")
            hits.extend(_a10_coordinate_hits(value, here))
    elif isinstance(node, list):
        for i, value in enumerate(node):
            hits.extend(_a10_coordinate_hits(value, f"{path}[{i}]"))
    return hits


def check_a10_no_credential(
    checks: Checks, payload: object, tokens: tuple[str, ...] | list[str] = ()
) -> None:
    blob = json.dumps(payload, default=str)
    found = [token for token in tokens if token and token in blob]
    checks.check(
        "a10:no_credential",
        not found,
        (
            "token(s) in payload: " + ", ".join(found[:4])
            if found
            else "no demanded token in payload"
        ),
    )


def check_a10_no_precise_location(checks: Checks, payload: object) -> None:
    hits = _a10_coordinate_hits(payload)
    checks.check(
        "a10:no_precise_location",
        not hits,
        (
            f"{len(hits)} coordinate(s) beyond {A10_MAX_COORDINATE_DECIMALS} dp"
            + (f"; {hits[:4]}" if hits else "")
        ),
    )


def check_a10_payload(
    checks: Checks, payload: object, tokens: tuple[str, ...] | list[str] = ()
) -> None:
    check_a10_no_credential(checks, payload, tokens)
    check_a10_no_precise_location(checks, payload)


async def _async_check_a10_published(checks: Checks, hass, entry) -> None:
    import importlib

    diag = None
    err = ""
    for name in (
        f"{PACKAGE_NAME}.diagnostics",
        f"{CONFIG_DIR_NAME}.{PACKAGE_NAME}.diagnostics",
    ):
        try:
            diag = importlib.import_module(name)
            break
        except ImportError as exc:
            err = f"{name}: {exc}"
            continue
    if diag is None:
        checks.check("a10:no_credential", False, err or "diagnostics module did not import")
        checks.check(
            "a10:no_precise_location", False, err or "diagnostics module did not import"
        )
        return
    payload = await diag.async_get_config_entry_diagnostics(hass, entry)
    data = getattr(entry, "data", {}) or {}
    token = data.get("tibber_token")
    tokens = tuple(t for t in (token, "nightly-ha-local") if t)
    check_a10_payload(checks, payload, tokens)


def check_a16(checks: Checks, inline: object, capped: object, cap: int, download) -> None:
    """The near-cap bundle carried whole, and the one past the cap summarised, each
    judged by the size of the file the diagnostics download writes for it."""
    whole = (inline.get("debug") if isinstance(inline, dict) else None) or {}
    try:
        size, err = len(download(inline)), ""
    except Exception as exc:  # noqa: BLE001 - the writer's refusal is the finding
        size, err = -1, repr(exc)
    rows = whole.get("cycle_rows")
    checks.check(
        "a16:debug_inline",
        0 < size <= cap and isinstance(rows, list) and rows and "inline" not in whole,
        err or f"the download {size}B against the {cap}B cap; {len(rows or ())} row(s) inline",
    )
    over = (capped.get("debug") if isinstance(capped, dict) else None) or {}
    try:
        written = len(download(capped))
    except Exception:  # noqa: BLE001
        written = -1
    checks.check(
        "a16:debug_capped",
        over.get("inline") is False and over.get("bytes", 0) > cap and 0 < written < cap,
        f"bundle {over.get('bytes')}B against the {cap}B cap; the download {written}B",
    )


def ha_download_writer(hass, domain: str, entry_id: str):
    """The diagnostics download's own bytes for a payload, and the writer's name.

    Home Assistant's ``_async_get_json_file_response`` (``json.dumps`` with
    ``indent=2`` and ``ExtendedJSONEncoder``, its own sections around the
    payload under ``data``) when it can be called; otherwise that ``json.dumps``
    over the payload alone, which is named so the detail says which ran.

    The writer is bound by parameter name, not position: 2025.2.0 takes
    ``(hass, data, filename, domain, d_id)`` and later releases insert
    ``data_issues`` after ``data`` (run 37753990323). Its body is an aiohttp
    payload with no ``len()``, so the bytes are read through its ``write``.
    """
    import inspect

    from homeassistant.helpers.json import ExtendedJSONEncoder

    def fallback(payload: object) -> bytes:
        return json.dumps({"data": payload}, indent=2, cls=ExtendedJSONEncoder).encode()

    try:
        from homeassistant.components.diagnostics import _async_get_json_file_response
    except ImportError:
        return fallback, "json.dumps(indent=2, ExtendedJSONEncoder)"

    # data_issues as HA passes it when the entry has none: a list, so the
    # file carries its (empty) "issues" section as the real download does.
    known = {"hass": hass, "filename": "a16", "domain": domain, "d_id": entry_id,
             "data_issues": []}
    params = inspect.signature(_async_get_json_file_response).parameters

    async def download(payload: object) -> bytes:
        # A required parameter neither list names stays unbound, and the call's
        # own TypeError names it.
        kwargs = {name: payload if name == "data" else known[name]
                  for name in params if name == "data" or name in known}
        response = _async_get_json_file_response(**kwargs)
        if inspect.isawaitable(response):
            response = await response
        if getattr(response, "status", 200) != 200 or response.body is None:
            raise RuntimeError(f"HA's writer answered status {response.status} with no file")
        return await _body_bytes(response.body)

    def written(payload: object) -> bytes:
        return asyncio.run_coroutine_threadsafe(download(payload), hass.loop).result(timeout=120)
    return written, "diagnostics._async_get_json_file_response"


async def _body_bytes(body: object) -> bytes:
    """A response body's bytes: as-is, or written out of an aiohttp payload.

    aiohttp keeps a bytes body as bytes and wraps a str one in a payload, so
    ``.body`` is never a str.
    """
    if isinstance(body, (bytes, bytearray)):
        return bytes(body)
    chunks = bytearray()

    class _Sink:
        async def write(self, chunk: bytes) -> None:
            chunks.extend(chunk)

    await body.write(_Sink())
    return bytes(chunks)


async def _async_check_a16(checks: Checks, hass, entry) -> None:
    try:
        debugger, diag = _prod_mod("debugger"), _prod_mod("diagnostics")
    except ImportError as exc:
        check_a16(checks, None, None, 0, json_bytes_ha)
        print(f"  a16: {exc}")
        return
    coord = entry.runtime_data
    prior = debugger._COLLECTORS.get(coord)
    collector = debugger.DebugCollector(hass, entry.entry_id, lambda coro: coro.close())
    now = datetime.now(timezone.utc)
    row = {"t": now.isoformat(), "mode": "auto", "prices_rows": 96}
    collector.started_at = now
    debugger._COLLECTORS[coord] = collector
    cap = debugger.INLINE_CAP_BYTES
    per_row = (debugger.download_bytes({"cycle_rows": [row, row]})
               - debugger.download_bytes({"cycle_rows": [row]}))
    try:
        # As many rows as the cap carries inline: the cap less the entry's other
        # keys as the download measures them, the headroom and the empty bundle
        # (its coordinator snapshot included), and a 512-row margin.
        collector.rows = []
        empty = await diag.async_get_config_entry_diagnostics(hass, entry)
        rest = debugger.rest_bytes({k: v for k, v in empty.items() if k != "debug"})
        base = debugger.download_bytes(empty["debug"])
        inline_rows = (cap - rest - debugger.DOWNLOAD_HEADROOM_BYTES - base) // per_row - 512
        collector.rows = [row] * inline_rows
        inline = await diag.async_get_config_entry_diagnostics(hass, entry)
        # A megabyte or so past it, the rows sharing one dict.
        collector.rows = [row] * (inline_rows + (1 << 20) // per_row)
        capped = await diag.async_get_config_entry_diagnostics(hass, entry)
    finally:
        debugger._COLLECTORS.pop(coord, None)
        if prior is not None:
            debugger._COLLECTORS[coord] = prior
        # A coordinator publish inside the window read the stand-in. The
        # finalize-debug button went out available with the option off. The
        # a4 check took it for a published value it lost (Nightly 50715060230).
        for entity in _entry_entities(hass, entry):
            entity.async_write_ha_state()
    writer, name = ha_download_writer(hass, PACKAGE_NAME, entry.entry_id)
    loop = asyncio.get_running_loop()

    def judge() -> None:
        check_a16(checks, inline, capped, cap, writer)

    await loop.run_in_executor(None, judge)
    print(f"  a16: the download writer judged was {name}; {inline_rows} row(s) inline")


def _entry_entities(hass, entry) -> list:
    """The entry's entity objects, from every platform the package set up."""
    from homeassistant.helpers import entity_platform

    return [
        entity
        for platform in entity_platform.async_get_platforms(hass, PACKAGE_NAME)
        if getattr(platform.config_entry, "entry_id", None) == entry.entry_id
        for entity in platform.entities.values()
    ]


def _prod_mod(name: str):
    """The installed package, then the host ``heatpump_optimizer`` import.

    A copy already loaded wins: importing the other prefix would load a
    second package whose classes no loaded object is an instance of."""
    prefixes = (f"{CONFIG_DIR_NAME}.{PACKAGE_NAME}", PACKAGE_NAME)
    for prefix in prefixes:
        if f"{prefix}.{name}" in sys.modules:
            return sys.modules[f"{prefix}.{name}"]
    for prefix in prefixes:
        try:
            return importlib.import_module(f"{prefix}.{name}")
        except ImportError:
            continue
    raise ImportError(name)


def option_step_ids(nodes=None) -> tuple[str, ...]:
    """``init``, every submenu id, then every leaf page step of
    ``_MENU_NODES`` ("back" is an entry, not a step to open). Derived."""
    if nodes is None:
        nodes = _prod_mod("config_flow")._MENU_NODES
    menu = _prod_mod("settings_index").Menu
    return (
        ("init",)
        + tuple(n.step for n in nodes if isinstance(n, menu))
        + tuple(n.step for n in nodes if not isinstance(n, menu))
    )


def load_services_catalog(path: Path | None = None) -> dict:
    import yaml

    if path is None:
        staged = Path(IN_CONFIG) / PACKAGE_REL / "services.yaml"
        path = staged if staged.is_file() else ROOT / PACKAGE_REL / "services.yaml"
    data = yaml.safe_load(path.read_text())
    return data if isinstance(data, dict) else {}


def documented_service_names(catalog: dict | None = None) -> frozenset[str]:
    return frozenset((catalog if catalog is not None else load_services_catalog()))


def service_example_payloads(catalog: dict) -> list[tuple[str, dict]]:
    out: list[tuple[str, dict]] = []
    for name, spec in catalog.items():
        fields = ((spec or {}).get("fields") or {})
        payload = {
            field: fspec["example"]
            for field, fspec in fields.items()
            if isinstance(fspec, dict) and "example" in fspec
        }
        if payload:
            out.append((name, payload))
    return out


def service_bound_payloads(catalog: dict) -> list[tuple[str, dict]]:
    """Each number selector's min and max, on top of that service's examples."""
    examples = {name: payload for name, payload in service_example_payloads(catalog)}
    out: list[tuple[str, dict]] = []
    for name, spec in catalog.items():
        fields = ((spec or {}).get("fields") or {})
        base = dict(examples.get(name) or {})
        for field, fspec in fields.items():
            number = ((fspec or {}).get("selector") or {}).get("number")
            if not isinstance(number, dict):
                continue
            for edge in ("min", "max"):
                if edge in number:
                    out.append((name, {**base, field: number[edge]}))
    return out


def apply_schema(schema, payload) -> tuple[bool, str]:
    if schema is None:
        return True, "no schema"
    try:
        schema(dict(payload))
    except Exception as err:  # noqa: BLE001 - any rejection is the finding
        return False, f"{type(err).__name__}: {err}"
    return True, "accepted"


def _schema_failures(
    schema_by_name: dict, payloads: list[tuple[str, dict]]
) -> list[str]:
    bad: list[str] = []
    for name, payload in payloads:
        if name not in schema_by_name:
            bad.append(f"{name}: not registered")
            continue
        ok, why = apply_schema(schema_by_name[name], payload)
        if not ok:
            bad.append(f"{name}: {why}")
    return bad


def check_a5_service_examples(checks: Checks, schema_by_name: dict, catalog: dict) -> None:
    payloads = service_example_payloads(catalog)
    if not payloads:
        checks.check("a5:service_examples", False, "catalog has no examples")
        return
    bad = _schema_failures(schema_by_name, payloads)
    checks.check(
        "a5:service_examples",
        not bad,
        (
            f"{len(payloads)} example(s) accepted"
            if not bad
            else f"{len(bad)} example(s) rejected: {bad[:4]}"
        ),
    )


def check_a5_service_bounds(checks: Checks, schema_by_name: dict, catalog: dict) -> None:
    payloads = service_bound_payloads(catalog)
    if not payloads:
        checks.check("a5:service_bounds", False, "catalog has no number bounds")
        return
    bad = _schema_failures(schema_by_name, payloads)
    checks.check(
        "a5:service_bounds",
        not bad,
        (
            f"{len(payloads)} bound(s) accepted"
            if not bad
            else f"{len(bad)} bound(s) rejected: {bad[:4]}"
        ),
    )


def stored_effective(data, options) -> dict:
    """Effective config, None treated as absent -- so a first save that writes
    ``None`` onto an empty optional slot is not a wipe, and #542's wipe of a
    stored ``external_heat_entity`` still moves the bytes.
    """
    merged = {**dict(data or {}), **dict(options or {})}
    return {key: value for key, value in merged.items() if value is not None}


def stored_effective_bytes(data, options) -> bytes:
    """``stored_effective`` as the canonical bytes the check compares."""
    return json.dumps(
        stored_effective(data, options),
        sort_keys=True,
        default=str,
        separators=(",", ":"),
    ).encode()


def _effective_diff(before: dict, after: dict) -> tuple[list[str], list[str], list[str]]:
    """(added, changed, dropped) keys between two effective configurations."""
    added = sorted(key for key in after if key not in before)
    dropped = sorted(key for key in before if key not in after)
    changed = sorted(
        key for key in after if key in before and before[key] != after[key]
    )
    return added, changed, dropped


def check_a5_byte_unchanged(checks: Checks, before: dict, after: dict) -> None:
    """An options walk that saves every page must not move the stored config.

    Takes the two effective CONFIGURATIONS rather than their bytes, because
    two sizes cannot locate a defect: the first real failure of this check
    read `before=4135B after=4416B` and no reader -- with no Docker to hand --
    could tell which keys those 281 bytes were, so the detail now names them.
    The verdict is still the canonical bytes, so what it accepts and refuses
    is unchanged; only what a failure says is different.
    """
    before_bytes = stored_effective_bytes(before, {})
    after_bytes = stored_effective_bytes(after, {})
    if before_bytes == after_bytes:
        checks.check("a5:byte_unchanged", True, f"{len(before_bytes)}B identical")
        return
    before_map = stored_effective(before, {})
    after_map = stored_effective(after, {})
    added, changed, dropped = _effective_diff(before_map, after_map)
    # A changed key carries its two values: `peak_tariff_window_minutes` moved
    # on the lane's first named run and the name alone does not say whether a
    # number became a string, which is the difference between a save that
    # re-typed a value and one that re-priced it.
    moved = [
        f"{key}: {before_map[key]!r}->{after_map[key]!r}" for key in changed[:4]
    ]
    detail = (
        f"stored bytes moved: before={len(before_bytes)}B after={len(after_bytes)}B; "
        f"added={added[:8]} changed={moved} dropped={dropped[:8]}"
    )
    checks.check("a5:byte_unchanged", False, detail)


# Options pages whose untouched submit is refused on the page with the named
# error, nothing written.
# The pre-fill page refuses a source that suggests nothing (D4-s2-02), which is
# every untouched submit on an install without the Modbus package.
EMPTY_SUBMIT_REFUSED: dict[str, str] = {
    "modbus_prefill": "prefill_nothing_suggested",
}


def empty_submit_refused(step: str, result) -> bool:
    """True when ``result`` is ``step``'s own form refusing an empty submit with its registered error."""
    want = EMPTY_SUBMIT_REFUSED.get(step)
    m = _flow_mapping(result) if want else {}
    return bool(want) and _flow_kind(result) == "form" and (m.get("errors") or {}) == {"base": want}


def check_a5_pages(checks: Checks, results: list, expected: tuple[str, ...] | list[str]) -> None:
    """Every walked step saved, returned a menu, or was a registered empty-submit refusal; none raised; the set is complete."""
    kinds = []
    raised = []
    walked = []
    for row in results:
        step = row.get("step")
        kind = row.get("kind")
        walked.append(step)
        kinds.append(f"{step}:{kind}")
        if kind == "raise" or row.get("raised"):
            raised.append(f"{step}:{row.get('detail') or kind}")
    missing = [step for step in expected if step not in walked]
    extra = [step for step in walked if step not in expected]
    bad_kind = [
        item for item in kinds
        if not item.endswith((":save", ":menu"))
        and not (item.endswith(":refused") and item.rsplit(":", 1)[0] in EMPTY_SUBMIT_REFUSED)
    ]
    checks.check(
        "a5:pages_ok",
        bool(results)
        and not raised
        and not missing
        and not extra
        and not bad_kind,
        (
            f"{len(walked)} step(s) save-or-menu"
            if results and not raised and not missing and not extra and not bad_kind
            else (
                f"raised={raised[:3]} missing={missing[:6]} extra={extra[:4]} "
                f"not-save-or-menu={bad_kind[:4]}"
            )
        ),
    )


def option_resubmit(step: str, current: dict) -> dict:
    """Untouched values this page owns, nested the way the frontend posts.

    The form schema is sectioned (``group`` → ``section()``); stored options
    are flat. Home Assistant validates the shown schema before the handler
    runs, so a flat resubmit is ``InvalidData`` on every grouped page.
    Five pages save nothing and show no after-save choice, so each posts
    ``{}``: ``setup_overview``, ``factory_reset``, ``find_setting`` and
    ``all_settings``. ``setup_overview`` and
    ``all_settings`` return their menu (``menu_overview_setup``).
    ``find_setting`` returns the first menu (#4244). ``factory_reset`` is
    unconfirmed and returns ``menu_learning_system`` (#3047).
    ``tests/config_flow_steps.py`` validates every page's shown schema against
    this payload, so an unlisted empty-submit page fails there too.
    """
    if step in ("setup_overview", "setup_check", "factory_reset", "find_setting", "all_settings"):
        return {}
    cf = _prod_mod("config_flow")
    const = _prod_mod("const")
    nested: dict[str, dict] = {}
    out: dict = {}
    for row in cf._page_rows(step, current):
        if row.group:
            nested.setdefault(row.group, {})
        if row.default is cf.DYNAMIC:
            continue
        value = current.get(row.key)
        if value is None:
            continue
        if isinstance(row.default, (cf.Computed, cf.Follows)):
            # The frontend posts what the form shows, in the widget's own
            # shape. The peak-window select shows the stored whole number 60
            # as the option text '60', and real Home Assistant validates that
            # text, never the stored int.
            value = cf._computed(row, current, None)
        if row.group:
            nested[row.group][row.key] = value
        else:
            out[row.key] = value
    out.update(nested)
    if step != "modbus_prefill":  # its first form saves nothing, so it asks no after-save choice (#4435)
        out[const.CONF_AFTER_SAVE] = const.AFTER_SAVE_CLOSE
    return out


def option_resubmits(step: str, current: dict) -> tuple[dict, ...]:
    """The submit sequence that drives one option page to save or menu.

    Every page but one is a single resubmit of its own rows
    (:func:`option_resubmit`). The pre-fill page (#1067) is submitted twice:
    the first resubmit picks the source -- a heat-pump device or the Modbus
    entity-id prefix -- and opens the suggestion preview, which is still a
    ``form``; the second keeps nothing (every suggested field cleared) and
    saves, so the walk reaches save/menu without writing a suggestion. A
    single submit of the pre-fill page never leaves ``form``, which is the
    ``a5:pages_ok`` escape this splits out (#1151).
    """
    first = option_resubmit(step, current)
    if step == "modbus_prefill":
        return (first, {})
    return (first,)


def check_a8_register_once(
    checks: Checks, registered: list[str] | set[str] | tuple[str, ...], catalog: set[str] | frozenset[str]
) -> None:
    names = set(registered)
    want = set(catalog)
    checks.check(
        "a8:register_once",
        names == want,
        f"{len(names)} registered after two entries; catalog {len(want)}; "
        f"extra={sorted(names - want)}; missing={sorted(want - names)}",
    )


def check_a8_deregister(
    checks: Checks, registered: list[str] | set[str] | tuple[str, ...], catalog: set[str] | frozenset[str]
) -> None:
    """After both entries unload: no leftover per-entry names; catalog remains.

    Literal 0 would refuse action-setup. ``registered == catalog`` is the
    issue's "0 remain" for extras, not a domain teardown this integration
    does not have.
    """
    names = set(registered)
    want = set(catalog)
    checks.check(
        "a8:deregister",
        names == want,
        f"{len(names)} registered after unload; catalog {len(want)}; "
        f"extra={sorted(names - want)}; missing={sorted(want - names)}",
    )


def check_a8_already_configured(checks: Checks, reason: str | None) -> None:
    checks.check(
        "a8:already_configured",
        reason == "already_configured",
        f"duplicate setup aborted as {reason!r}",
    )


def _is_loaded(state) -> bool:
    if state is None:
        return False
    name = getattr(state, "value", None) or getattr(state, "name", None) or state
    return str(name).split(".")[-1].lower() == "loaded"


def check_a9_reload_loaded(checks: Checks, states: list) -> None:
    loaded = [_is_loaded(state) for state in states]
    checks.check(
        "a9:reload_loaded",
        len(states) >= A9_RELOADS and all(loaded),
        f"{sum(loaded)} of {len(states)} reload(s) loaded (need {A9_RELOADS})",
    )


def check_a9_roster_unchanged(
    checks: Checks, before: list[str] | tuple[str, ...], after: list[str] | tuple[str, ...]
) -> None:
    left, right = list(before), list(after)
    checks.check(
        "a9:roster_unchanged",
        left == right,
        (
            f"{len(left)} id(s) unchanged"
            if left == right
            else (
                f"before={len(left)} after={len(right)} "
                f"only_before={sorted(set(left) - set(right))[:4]} "
                f"only_after={sorted(set(right) - set(left))[:4]}"
            )
        ),
    )


def break_price_source(broken: bool) -> None:
    """Fault-inject the Tibber counterparty. URL, session and TLS stay real."""
    global _PRICE_SOURCE_BROKEN
    _PRICE_SOURCE_BROKEN = bool(broken)


def end_price_curve(ended: bool) -> None:
    """Make the Tibber counterparty answer 200 with a curve that ended before now."""
    global _PRICE_CURVE_ENDED
    _PRICE_CURVE_ENDED = bool(ended)


@contextlib.contextmanager
def clock_ahead(by: timedelta):
    """Home Assistant's clock ``by`` ahead: an outage that has lasted that long.

    Set by hand: this file must not import ``unittest``. Home Assistant's
    ``block_async_io`` leaves out most of its checks once that is loaded.
    """
    from homeassistant.util import dt as dt_util

    now, utcnow = dt_util.now, dt_util.utcnow
    dt_util.now, dt_util.utcnow = lambda *zone: now(*zone) + by, lambda: utcnow() + by
    try:
        yield
    finally:
        dt_util.now, dt_util.utcnow = now, utcnow


def _a4_records(hass, entry) -> list[dict]:
    from homeassistant.helpers import entity_registry as er

    registry = er.async_get(hass)
    registered = er.async_entries_for_config_entry(registry, entry.entry_id)
    records = []
    for item in registered:
        if item.disabled_by is not None:
            continue
        state = hass.states.get(item.entity_id)
        records.append(
            {
                "entity_id": item.entity_id,
                "state": None if state is None else state.state,
            }
        )
    return records


def _a4_published(records: list[dict] | tuple[dict, ...]) -> list[dict]:
    # Buttons publish ``unknown`` while available. Only a missing or
    # ``unavailable`` state is "not a value" for the stale/recovery halves.
    return [r for r in records if r.get("state") not in (None, "unavailable")]


def check_a4_failed(checks: Checks, last_update_success: object) -> None:
    checks.check(
        "a4:failed",
        last_update_success is False,
        f"last_update_success={last_update_success!r}",
    )


def check_a4_unavailable(checks: Checks, records: list[dict] | tuple[dict, ...]) -> None:
    leftover = [r["entity_id"] for r in records if r.get("state") != "unavailable"]
    checks.check(
        "a4:unavailable",
        bool(records) and not leftover,
        (
            f"{len(records)} unavailable"
            if records and not leftover
            else f"{len(leftover)} still published: {sorted(leftover)[:8]}"
        ),
    )


def check_a4_buttons(checks: Checks, records: list[dict] | tuple[dict, ...]) -> None:
    buttons = [r for r in records if str(r.get("entity_id", "")).startswith("button.")]
    leftover = [r["entity_id"] for r in buttons if r.get("state") != "unavailable"]
    checks.check(
        "a4:buttons",
        bool(buttons) and not leftover,
        (
            f"{len(buttons)} button(s) unavailable"
            if buttons and not leftover
            else (
                "no button entity in the enabled roster"
                if not buttons
                else f"clickable after fail: {sorted(leftover)}"
            )
        ),
    )


def check_a4_no_stale(
    checks: Checks,
    before: list[dict] | tuple[dict, ...],
    after: list[dict] | tuple[dict, ...],
) -> None:
    published = _a4_published(before)
    after_by = {r["entity_id"]: r for r in after}
    stale = [
        r["entity_id"]
        for r in published
        if after_by.get(r["entity_id"], {}).get("state") == r["state"]
    ]
    checks.check(
        "a4:no_stale",
        bool(published) and not stale,
        (
            f"{len(published)} pre-break value(s) gone"
            if published and not stale
            else (
                "no available value before the break"
                if not published
                else f"stale: {sorted(stale)[:8]}"
            )
        ),
    )


def check_a4_recovered(
    checks: Checks,
    last_update_success: object,
    before: list[dict] | tuple[dict, ...],
    after: list[dict] | tuple[dict, ...],
) -> None:
    published = _a4_published(before)
    after_by = {r["entity_id"]: r for r in after}
    stuck = [
        r["entity_id"]
        for r in published
        if after_by.get(r["entity_id"], {}).get("state") in (None, "unavailable")
    ]
    checks.check(
        "a4:recovered",
        last_update_success is True and bool(published) and not stuck,
        (
            f"recovered {len(published)} after last_update_success={last_update_success!r}"
            if last_update_success is True and published and not stuck
            else (
                f"last_update_success={last_update_success!r} "
                f"stuck={sorted(stuck)[:8] or 'none-published-before'}"
            )
        ),
    )


def _a4_issue_raised(hass, issue_id: str) -> bool:
    from homeassistant.helpers import issue_registry as ir

    return any(domain == PACKAGE_NAME and key.startswith(f"{issue_id}_") for domain, key in ir.async_get(hass).issues)


def check_a4_bridged(
    checks: Checks,
    last_update_success: object,
    repair_raised: bool,
    before: list[dict] | tuple[dict, ...],
    after: list[dict] | tuple[dict, ...],
    name: str = "a4:bridged",
) -> None:
    """A failed or refused fetch while published prices still cover now is bridged.

    The update stays successful, the ``price_feed_stale`` repair is in the
    registry and nothing that was published has gone unavailable. Encodes the
    accepted contract of #3454; the fault below it is a4:failed's.
    """
    published = _a4_published(before)
    after_by = {r["entity_id"]: r for r in after}
    gone = [
        r["entity_id"]
        for r in published
        if after_by.get(r["entity_id"], {}).get("state") in (None, "unavailable")
    ]
    ok = last_update_success is True and bool(repair_raised) and bool(published) and not gone
    checks.check(
        name,
        ok,
        (
            f"bridged: last_update_success=True, price_feed_stale raised, "
            f"{len(published)} entities available"
            if ok
            else (
                f"last_update_success={last_update_success!r} "
                f"price_feed_stale_raised={bool(repair_raised)} "
                f"unavailable={sorted(gone)[:8] or ('none-published-before' if not published else 'none')}"
            )
        ),
    )


async def _async_check_a4(checks: Checks, hass, entry) -> None:
    """Three real-boundary phases against the Tibber counterparty, then recovery.

    1. Break the source (HTTP 500) while the last published prices still cover
       now: the failure is bridged (``a4:bridged``).
    2. Let it answer 200 with a curve that ended before now: the answer is
       refused, the last good prices stay (``a4:ended_refused``).
    3. Keep the source broken until those prices have run out, on Home
       Assistant's clock: the update fails (``a4:failed`` and the rest).
    No phase sets ``last_update_success`` or the coordinator's price cache.
    Each read follows ``_async_settle``: a refresh asked for mid-solve runs as
    a background task, whose solve gates the optimize-now button unavailable
    until it ends (Nightly 50724985505).
    """
    coordinator = getattr(entry, "runtime_data", None)
    if coordinator is None:
        for name in A4_INSIDE:
            checks.check(name, False, "no runtime_data")
        return
    await _async_settle(hass)
    before = _a4_records(hass, entry)
    break_price_source(True)
    try:
        try:
            await coordinator.async_refresh()
            await _async_settle(hass)
            check_a4_bridged(
                checks,
                getattr(coordinator, "last_update_success", False),
                _a4_issue_raised(hass, "price_feed_stale"),
                before,
                _a4_records(hass, entry),
            )
        except Exception as err:  # noqa: BLE001 - a raise is the A4 failure
            checks.check("a4:bridged", False, f"{type(err).__name__}: {err}")
        try:
            break_price_source(False)
            end_price_curve(True)
            await coordinator.async_refresh()
            await _async_settle(hass)
            before_failure = _a4_records(hass, entry)
            check_a4_bridged(
                checks,
                getattr(coordinator, "last_update_success", False),
                _a4_issue_raised(hass, "price_feed_stale"),
                before,
                before_failure,
                "a4:ended_refused",
            )
            break_price_source(True)
            with clock_ahead(_ENDED_CURVE_AGE):
                await coordinator.async_refresh()
                await _async_settle(hass)
                broken = _a4_records(hass, entry)
            check_a4_failed(checks, getattr(coordinator, "last_update_success", True))
            check_a4_unavailable(checks, broken)
            check_a4_buttons(checks, broken)
            check_a4_no_stale(checks, before_failure, broken)
        except Exception as err:  # noqa: BLE001 - a raise is the A4 failure
            for name in A4_INSIDE:
                if name == "a4:recovered" or name in checks.results:
                    continue
                checks.check(name, False, f"{type(err).__name__}: {err}")
    finally:
        break_price_source(False)
        end_price_curve(False)
        # No return in here: it would discard whatever is still in flight
        # from the try, a cancellation included (PEP 765, D7-s3-51).
        try:
            await coordinator.async_refresh()
            await _async_settle(hass)
        except Exception:  # noqa: BLE001
            check_a4_recovered(checks, False, before, [])
            recovered = False
        else:
            recovered = True
    if not recovered:
        return
    check_a4_recovered(
        checks,
        getattr(coordinator, "last_update_success", False),
        before,
        _a4_records(hass, entry),
    )


def series_grew(series: list[int] | tuple[int, ...]) -> bool:
    """Growth above the first sample. A dip is not growth (#540 shipped ``[1,0,1,1]``)."""
    if not series:
        return True
    return max(series) > series[0]


def check_a9_no_growth(
    checks: Checks,
    tasks: list[int] | tuple[int, ...],
    listeners: list[int] | tuple[int, ...],
    stop: list[int] | tuple[int, ...],
) -> None:
    """Ceiling is the first sample, not zero.

    Zero would re-record whenever HA's own bookkeeping or the standing STOP
    reap (#540) moves. A9 stays partial for leaks only visible as long-horizon
    growth (debouncer, in-flight refresh, MQTT). The #540 neutered series
    ``[1,1,2,3]`` fails; shipped ``[1,0,1,1]`` does not.
    """
    grew = (
        not tasks
        or not listeners
        or not stop
        or series_grew(tasks)
        or series_grew(listeners)
        or series_grew(stop)
    )
    ceiling = (
        f"ceiling tasks={tasks[0] if tasks else None} "
        f"listeners={listeners[0] if listeners else None} "
        f"stop={stop[0] if stop else None}; "
        f"max t/l/s="
        f"{max(tasks) if tasks else None}/"
        f"{max(listeners) if listeners else None}/"
        f"{max(stop) if stop else None}"
    )
    checks.check("a9:no_growth", not grew, ceiling)


def check_a6_corrupt(
    checks: Checks, name: str, *, raised: bool, applied: bool
) -> None:
    """A corrupt store may not raise out or become live state."""
    checks.check(
        name,
        not raised and not applied,
        (
            "corrupt payload dropped"
            if not raised and not applied
            else f"raised={raised} applied={applied}"
        ),
    )


def check_a6_loaded(checks: Checks, loaded: bool) -> None:
    checks.check(
        "a6:loaded",
        loaded,
        "entry loaded after corrupt stores" if loaded else "entry down after corrupt stores",
    )


def check_a11_raised(checks: Checks, name: str, raised: bool) -> None:
    checks.check(
        name,
        raised,
        "service raised" if raised else "service no-op",
    )


def check_a12_migrates(checks: Checks, after, expected) -> None:
    checks.check(
        "a12:migrates",
        after == expected,
        f"after={after} expected={expected}",
    )


def check_a13_currency(checks: Checks, got, want) -> None:
    checks.check(
        "a13:currency",
        got == want,
        f"coordinator={got!r} instance={want!r}",
    )


def write_corrupt_stores(config_dir: Path, entry_id: str) -> None:
    """HA Store files the four A6 loaders will read on boot."""
    store_dir = Path(config_dir) / ".storage"
    store_dir.mkdir(parents=True, exist_ok=True)
    for suffix, payload in A6_STORE_CASES:
        key = f"{PACKAGE_NAME}_{entry_id}_{suffix}"
        (store_dir / key).write_text(
            json.dumps(
                {
                    "version": 1,
                    "minor_version": 1,
                    "key": key,
                    "data": payload,
                }
            )
        )


def _a6_check_name(payload) -> str | None:
    if isinstance(payload, list):
        return "a6:list"
    if isinstance(payload, str):
        return "a6:string"
    if isinstance(payload, (int, float)) and not isinstance(payload, bool):
        return "a6:number"
    return None


def _a6_payload_applied(coord, suffix: str, payload) -> bool:
    if coord is None:
        return False
    if suffix == "accuracy":
        acc = getattr(coord, "_accuracy", None)
        return acc is payload or acc == payload
    if suffix == "thermal_learning":
        learned = getattr(coord, "_learned", None)
        return payload in (
            getattr(learned, "buffer_cooling_rate", None),
            getattr(learned, "house_heat_loss_scale", None),
        )
    if suffix == "energy":
        totals = getattr(coord, "_energy_totals", None)
        return totals is payload or totals == payload
    if suffix == "price_model":
        model = getattr(coord, "_price_model", None)
        return model is payload or model == payload
    return False


def _check_a6(checks: Checks, entry) -> None:
    coord = getattr(entry, "runtime_data", None) if entry is not None else None
    loaded = coord is not None and _is_loaded(getattr(entry, "state", None))
    check_a6_loaded(checks, loaded)
    for suffix, payload in A6_STORE_CASES:
        name = _a6_check_name(payload)
        if name is None:
            continue
        check_a6_corrupt(
            checks,
            name,
            raised=coord is None,
            applied=_a6_payload_applied(coord, suffix, payload),
        )


def _check_a12(checks: Checks, entry) -> None:
    const = _prod_mod("const")
    after = getattr(entry, "version", None) if entry is not None else None
    check_a12_migrates(checks, after, const.CONFIG_ENTRY_VERSION)


def _check_a13(checks: Checks, hass, entry) -> None:
    coord = getattr(entry, "runtime_data", None) if entry is not None else None
    got = getattr(coord, "currency", None)
    want = getattr(getattr(hass, "config", None), "currency", None)
    check_a13_currency(checks, got, want)


async def _async_service_raised(hass, service: str, data: dict) -> bool:
    try:
        await hass.services.async_call(PACKAGE_NAME, service, data, blocking=True)
    except Exception:  # noqa: BLE001 - a raise is the A11 pass
        return True
    return False


async def _async_check_a18(checks: Checks, hass, entry) -> None:
    """A notice raised between two cycles: the registry's own event, the loaded texts and the action, none of which the stub has."""
    from homeassistant.core import callback
    from homeassistant.util import dt as dt_util

    issues, notifier, messages = _prod_mod("issues"), _prod_mod("notifier"), _prod_mod("messages")
    steady, messages.STEADY = messages.STEADY, timedelta(0)
    told, since = [], dt_util.utcnow()
    stop = hass.bus.async_listen(notifier.EVENT_MESSAGE, callback(lambda event: told.append(dict(event.data))))
    issues.set_issue(hass, "freq_watchdog", True, entry_id=entry.entry_id)
    await asyncio.sleep(1.0)
    reply = await hass.services.async_call(
        PACKAGE_NAME, "get_messages", {"since": since.isoformat(), "groups": ["pump"]}, blocking=True, return_response=True)
    stop()
    messages.STEADY = steady
    issues.clear_issue(hass, "freq_watchdog", entry.entry_id)
    said = [m for m in told if "freq_watchdog" in m["id"]]
    title = json.loads((Path(issues.__file__).parent / "strings.json").read_text())["issues"]["freq_watchdog"]["title"]
    checks.check("a18:message_told", len(said) == 1 and title in said[0]["message"], f"told {told}")
    checks.check("a18:message_waits", [m["id"] for m in reply["messages"]] == ["freq_watchdog"], f"answered {reply}")


async def _async_check_a11(checks: Checks, hass) -> None:
    check_a11_raised(
        checks,
        "a11:invalid",
        await _async_service_raised(hass, "set_mode", {"mode": "not-a-mode"}),
    )
    check_a11_raised(
        checks,
        "a11:no_entry",
        await _async_service_raised(
            hass,
            "assign_entity",
            {
                "key": "indoor_temp_entity",
                "entity_id": "sensor.ci_indoor_temperature",
                "entry_id": "not-an-entry",
            },
        ),
    )
    check_a11_raised(
        checks,
        "a11:run_failed",
        await _async_service_raised(
            hass,
            "set_thermal_parameters",
            {"dhw_windows": "not-a-window"},
        ),
    )


def _flow_mapping(result) -> dict:
    if isinstance(result, dict):
        return result
    return {
        "type": getattr(result, "type", None),
        "flow_id": getattr(result, "flow_id", None),
        "reason": getattr(result, "reason", None),
        "step_id": getattr(result, "step_id", None),
        "errors": getattr(result, "errors", None),
    }


def _flow_kind(result) -> str:
    raw = _flow_mapping(result).get("type")
    name = getattr(raw, "value", None) or getattr(raw, "name", None) or raw
    name = str(name).split(".")[-1].lower()
    if name in ("create_entry", "createentry"):
        return "save"
    if name in ("menu", "form", "abort", "raise"):
        return name
    return name


def _flow_id(result) -> str:
    return _flow_mapping(result)["flow_id"]


def _flow_reason(result) -> str | None:
    return _flow_mapping(result).get("reason")


def domain_service_names(hass) -> list[str]:
    services = hass.services.async_services()
    return sorted(services.get(PACKAGE_NAME, {}) or {})


def domain_service_schemas(hass) -> dict:
    services = hass.services.async_services().get(PACKAGE_NAME, {}) or {}
    return {name: getattr(svc, "schema", None) for name, svc in services.items()}


def _bus_listener_count(hass, event: str | None = None) -> int:
    listeners = hass.bus.async_listeners()
    if event is not None:
        value = listeners.get(event, 0)
        return value if isinstance(value, int) else len(value)
    total = 0
    for value in listeners.values():
        total += value if isinstance(value, int) else len(value)
    return total


def _tracked_task_count(hass) -> int:
    loop = getattr(hass, "loop", None)
    try:
        tasks = asyncio.all_tasks(loop) if loop is not None else asyncio.all_tasks()
    except RuntimeError:
        return 0
    return sum(1 for task in tasks if not task.done())


def _owned_roster(hass, entry) -> list[str]:
    from homeassistant.helpers import entity_registry as er

    registry = er.async_get(hass)
    return sorted(
        item.entity_id
        for item in er.async_entries_for_config_entry(registry, entry.entry_id)
    )


def _growth_snapshot(hass) -> tuple[int, int, int]:
    from homeassistant.const import EVENT_HOMEASSISTANT_STOP

    return (
        _tracked_task_count(hass),
        _bus_listener_count(hass),
        _bus_listener_count(hass, EVENT_HOMEASSISTANT_STOP),
    )


async def _async_open_options_step(hass, entry, step: str, nodes=None):
    """Open ``step`` by picking each menu entry down its parent chain from init."""
    cf = _prod_mod("config_flow")
    nodes = cf._MENU_NODES if nodes is None else nodes
    settings_index = _prod_mod("settings_index")
    chain = [step]
    while chain[0] != "init":
        parent = settings_index.parent_of(nodes, chain[0])
        if parent == "init":
            break
        chain.insert(0, parent)
    result = await hass.config_entries.options.async_init(entry.entry_id)
    if step == "init":
        return result
    for hop in chain:
        result = await hass.config_entries.options.async_configure(
            _flow_id(result), {"next_step_id": hop}
        )
    return result


async def _async_check_a5_options(checks: Checks, hass, entry) -> None:
    cf = _prod_mod("config_flow")
    expected = option_step_ids(cf._MENU_NODES)
    menus = ("init", *(n.step for n in cf._MENU_NODES if isinstance(n, _prod_mod("settings_index").Menu)))
    before = stored_effective(entry.data, entry.options)
    results = []
    for step in expected:
        try:
            result = await _async_open_options_step(hass, entry, step)
            kind = _flow_kind(result)
            if step not in menus and kind == "form":
                current = {**dict(entry.data), **dict(entry.options)}
                for payload in option_resubmits(step, current):
                    result = await hass.config_entries.options.async_configure(
                        _flow_id(result), payload
                    )
                    kind = "refused" if empty_submit_refused(step, result) else _flow_kind(result)
                    if kind != "form":
                        break
                await hass.async_block_till_done()
                entry = hass.config_entries.async_get_entry(entry.entry_id) or entry
            results.append({"step": step, "kind": kind})
        except Exception as err:  # noqa: BLE001 - a raise is the A5 failure
            results.append(
                {"step": step, "kind": "raise", "raised": True, "detail": type(err).__name__}
            )
    check_a5_pages(checks, results, expected)
    after = stored_effective(entry.data, entry.options)
    check_a5_byte_unchanged(checks, before, after)


def _fail_a5_services(checks: Checks, detail: str) -> None:
    checks.check("a5:service_examples", False, detail)
    checks.check("a5:service_bounds", False, detail)


async def _async_check_a5_services(checks: Checks, hass) -> None:
    try:
        catalog = load_services_catalog()
        schemas = domain_service_schemas(hass)
    except Exception as err:  # noqa: BLE001
        _fail_a5_services(checks, f"{type(err).__name__}: {err}")
        return
    check_a5_service_examples(checks, schemas, catalog)
    check_a5_service_bounds(checks, schemas, catalog)


async def _async_check_a5(checks: Checks, hass, entry) -> None:
    await _async_check_a5_options(checks, hass, entry)
    await _async_check_a5_services(checks, hass)


async def _async_settle(hass) -> None:
    """Wait for tracked and background tasks, at most ``A9_SETTLE_S``.

    ``async_block_till_done()`` waits on tracked tasks only; a reload's first
    solve runs as a background task (#4329), so a sample taken after it alone
    counts the solve in flight as growth.
    """
    try:
        await asyncio.wait_for(
            hass.async_block_till_done(wait_background_tasks=True), A9_SETTLE_S
        )
    except asyncio.TimeoutError:
        pass


async def _async_check_a9(checks: Checks, hass, entry):
    tasks = []
    listeners = []
    stop = []
    states = []
    before = _owned_roster(hass, entry)
    await _async_settle(hass)
    snap = _growth_snapshot(hass)
    tasks.append(snap[0])
    listeners.append(snap[1])
    stop.append(snap[2])
    for _ in range(A9_RELOADS):
        await hass.config_entries.async_reload(entry.entry_id)
        await _async_settle(hass)
        entry = hass.config_entries.async_get_entry(entry.entry_id)
        states.append(getattr(entry, "state", None) if entry is not None else None)
        snap = _growth_snapshot(hass)
        tasks.append(snap[0])
        listeners.append(snap[1])
        stop.append(snap[2])
    check_a9_reload_loaded(checks, states)
    check_a9_roster_unchanged(checks, before, _owned_roster(hass, entry) if entry else [])
    check_a9_no_growth(checks, tasks, listeners, stop)
    return entry


# --- A17: from a finished solve to a published plan (v11.1.1) ---------------


def pub_holds(events: list[tuple[float, str, int]]) -> list[dict]:
    """Per finished main solve: seconds to its publication, and what started before it.

    ``events`` are ``(seconds, kind, n)`` in order, kinds ``solve``, ``solved``,
    ``published`` (main solve n), ``extra`` and ``request``. A plan that was
    never published has ``wait`` None; ``started`` then ends at the next plan
    that was.
    """
    out = []
    for i, (at, kind, n) in enumerate(events):
        if kind != "solved":
            continue
        shown = next((j for j, e in enumerate(events) if j > i and e[1:] == ("published", n)), None)
        until = shown or next((j for j, e in enumerate(events) if j > i and e[1] == "published"), None)
        out.append(
            {
                "plan": n,
                "wait": None if shown is None else round(events[shown][0] - at, 3),
                "started": [k for _, k, _ in events[i:until] if k in ("solve", "extra")],
            }
        )
    return out


def check_pub(checks: Checks, quiet: list, busy: list) -> None:
    """Judge both arms' events; an arm without a finished solve passes nothing."""

    def late(holds: list[dict]) -> list[dict]:
        return [h for h in holds if h["wait"] is None or h["wait"] > PUB_BOUND_S]

    calm, holds = pub_holds(quiet), pub_holds(busy)
    checks.check("pub:quiet", len(calm) == 1 and not late(calm), f"no request, no extra solve: {calm}")
    kinds = [k for _, k, _ in busy]
    checks.check(
        "pub:exercised",
        len(holds) > PUB_REQUESTS and kinds.count("request") == PUB_REQUESTS and "extra" in kinds,
        f"{len(holds)} main solves finished, {kinds.count('request')} requests during one, "
        f"{kinds.count('extra')} extra solves; both arms took "
        f"{(busy or quiet)[-1][0] - (quiet or busy)[0][0] if quiet or busy else 0:.0f} s",
    )
    for name, kind in (("pub:before_next_solve", "solve"), ("pub:before_extra_solve", "extra")):
        held = [h for h in holds if kind in h["started"]]
        checks.check(name, bool(holds) and not held, f"plans held: {held}")
    checks.check(
        "pub:in_time",
        bool(holds) and not late(holds),
        f"bound {PUB_BOUND_S:g} s, solver slowed by {PUB_SOLVE_S:g} s; over it: {late(holds)}; "
        f"all: {[h['wait'] for h in holds]}",
    )


async def _async_check_pub(checks: Checks, hass, entry) -> None:
    """Drive the integration's own cycle with a slowed solver and record the order of events.

    The solves are the real ones in the real worker; the seam that carries them
    adds the wait. The busy arm starts as an installation does: the option that
    allows the extra price solves is saved, which reloads the entry, and the
    refreshes are asked for from its first solve on.
    """
    import contextvars
    import dataclasses
    import time

    from custom_components.heatpump_optimizer import coordinator as module
    from homeassistant.const import EVENT_STATE_CHANGED
    from homeassistant.core import callback

    cls = module.HeatPumpOptimizerCoordinator
    real_solve, real_simulate = module._await_optimize, cls._price_ask
    extra = contextvars.ContextVar("hpo_pub_extra", default=False)
    events: list[tuple[float, str, int]] = []
    state = {"n": 0, "flying": 0, "requests": 0}

    def note(kind: str, n: int = 0) -> None:
        events.append((time.monotonic(), kind, n))

    async def simulate(self, *args, **kwargs):
        token = extra.set(True)
        try:
            return await real_simulate(self, *args, **kwargs)
        finally:
            extra.reset(token)

    async def solve(owner, optimizer, inputs):
        state["flying"] += 1
        try:
            if extra.get():
                note("extra")
                await asyncio.sleep(PUB_SOLVE_S)
                return await real_solve(owner, optimizer, inputs)
            state["n"] += 1
            n = state["n"]
            note("solve", n)
            result = await real_solve(owner, optimizer, inputs)
            if state["requests"]:
                state["requests"] -= 1
                note("request", n)
                current = hass.config_entries.async_get_entry(entry.entry_id)
                await current.runtime_data.async_request_refresh()
            await asyncio.sleep(PUB_SOLVE_S)
            note("solved", n)
            return dataclasses.replace(result, predicted_cost=PUB_MARK + n)
        finally:
            state["flying"] -= 1

    @callback
    def shown(event) -> None:
        new = event.data.get("new_state")
        for n in range(1, state["n"] + 1):
            if new is not None and new.state in (f"{PUB_MARK + n:.2f}", str(PUB_MARK + n)):
                if not any(e[1:] == ("published", n) for e in events):
                    note("published", n)

    async def arm(start, solves: int, extras: int) -> list:
        """Run ``start`` and wait for its solves; the events it left."""
        events.clear()
        first, deadline = state["n"], time.monotonic() + PUB_WAIT_S
        await start()
        quiet_since = None
        while time.monotonic() < deadline:
            done = (
                state["n"] - first >= solves
                and sum(e[1] == "extra" for e in events) >= extras
                and not state["flying"]
            )
            quiet_since = (quiet_since or time.monotonic()) if done else None
            if quiet_since is not None and time.monotonic() - quiet_since > PUB_BOUND_S:
                break
            await asyncio.sleep(0.1)
        return list(events)

    async def restart() -> None:
        current = hass.config_entries.async_get_entry(entry.entry_id)
        state["requests"] = PUB_REQUESTS
        hass.config_entries.async_update_entry(
            current, options={**current.options, "price_tiles_enabled": True}
        )

    await _async_settle(hass)
    stop = hass.bus.async_listen(EVENT_STATE_CHANGED, shown)
    module._await_optimize, cls._price_ask = solve, simulate
    quiet, busy = [], []
    try:
        quiet = await arm(entry.runtime_data.async_refresh, 1, 0)
        busy = await arm(restart, PUB_REQUESTS + 1, 1)
    except Exception as err:  # noqa: BLE001 - judged below on what was seen
        print(f"  ..   pub: {type(err).__name__}: {err}", flush=True)
    finally:
        module._await_optimize, cls._price_ask = real_solve, real_simulate
        stop()
    await _async_settle(hass)
    check_pub(checks, quiet, busy)


# --- A15: the loop-stall heartbeat (#1758) ----------------------------------
#
# The v6.6.0 options-flow freeze was never diagnosed (RCA-BULK-3 section 4):
# HA's blocking-call detector, this lane's only loop instrument until here,
# sees synchronous I/O and is blind to a CPU stall. A 1 ms ``call_later``
# probe is not: the largest gap between two of its ticks is how long the loop
# went without running anything. A thread watches the last tick, so a stall
# is dumped while it is still open -- the loop thread's Python stack first
# (instant), then the out-of-process sample (``sample_command``). LIMIT: the
# watcher needs the GIL, so a stall inside C code that holds it is measured
# but dumped only once it lets go.


def _hb_spin(seconds: float, hold: threading.Event | None = None,
             hold_max: float = HB_CONTROL_HOLD_S) -> None:
    """The positive control: a pure-Python CPU stall.

    It calls none of the functions HA's blocking detector wraps, so by that
    mechanism the detector would not report it -- reasoned, not measured: the
    log scan counts only reports that blame this package. Past ``seconds`` it
    keeps spinning until ``hold`` is set, up to ``hold_max`` in all.
    """
    start = time.perf_counter()
    end, bound = start + seconds, start + hold_max
    while (now := time.perf_counter()) < end or (
        hold is not None and not hold.is_set() and now < bound
    ):
        pass


class LoopHeartbeat:
    """A ``call_later`` probe on a running loop and a thread watching it."""

    def __init__(self, loop, *, tick=HB_TICK_S, dump_after=HB_DUMP_S,
                 hang_after=HB_HANG_S, on_hang=None, sampler: list[str] | None = None,
                 sample_timeout=SAMPLE_TIMEOUT_S, dumped: threading.Event | None = None) -> None:
        self.loop, self.tick, self.sampler = loop, tick, sampler
        self.sample_timeout = sample_timeout
        # Set each time a stall's dump has returned, the sample included.
        self.dumped = dumped if dumped is not None else threading.Event()
        self.dump_after, self.hang_after, self.on_hang = dump_after, hang_after, on_hang
        self.max_gap, self.ticks, self.dumps = 0.0, 0, []
        self._last = time.monotonic()
        self._stall_dumped = False
        self._handle = None
        self._stop = threading.Event()
        self._thread = threading.Thread(target=self._watch, name="hpo-hb", daemon=True)
        self._loop_tid = 0

    def start(self) -> None:
        """Call on the loop's own thread."""
        self._loop_tid = threading.get_ident()
        self._last = time.monotonic()
        self._handle = self.loop.call_later(self.tick, self._beat)
        self._thread.start()

    def _beat(self) -> None:
        now = time.monotonic()
        self.max_gap = max(self.max_gap, now - self._last)
        self._last, self._stall_dumped = now, False
        self.ticks += 1
        self._handle = self.loop.call_later(self.tick, self._beat)

    def stop(self) -> dict:
        self.max_gap = max(self.max_gap, time.monotonic() - self._last)
        if self._handle is not None:
            self._handle.cancel()
        self._stop.set()
        self._thread.join(timeout=30)
        return {"max_gap": self.max_gap, "ticks": self.ticks, "dumps": list(self.dumps)}

    def _watch(self) -> None:
        while not self._stop.wait(HB_POLL_S):
            stalled = time.monotonic() - self._last
            if stalled >= self.hang_after and self.on_hang is not None:
                self.on_hang(self)
                return
            if stalled >= self.dump_after and not self._stall_dumped:
                self._stall_dumped = True
                if len(self.dumps) < HB_MAX_DUMPS:
                    self.dumps.append(self.dump(stalled))
                    self.dumped.set()

    def dump(self, stalled: float) -> str:
        # Frame attributes only: format_stack reads every source file through
        # linecache, which held this thread past the end of a 0.6 s stall.
        frame, lines = sys._current_frames().get(self._loop_tid), []
        while frame is not None:
            code = frame.f_code
            lines.append(f'  File "{code.co_filename}", line {frame.f_lineno}, in {code.co_name}\n')
            frame = frame.f_back
        stack = "".join(reversed(lines)) or "<no loop frame>\n"
        text = f"stall >= {stalled * 1000:.0f} ms; loop thread:\n{stack}"
        if self.sampler:
            try:
                spy = subprocess.run(
                    [*self.sampler, str(os.getpid())],
                    capture_output=True, text=True, timeout=self.sample_timeout,
                )
                text += f"sampler rc={spy.returncode}:\n{spy.stdout}{spy.stderr[-400:]}"
            except (OSError, subprocess.SubprocessError) as err:
                text += f"sampler did not run: {type(err).__name__}: {err}\n"
        return text


def hb_values(base: float, count: int) -> list[float]:
    """``count`` values, each a change from the one before, starting off ``base``."""
    return [base + HB_STEP if i % 2 == 0 else base for i in range(count)]


def heartbeat_payload(step: str, current: dict, key: str, value, after: str) -> dict:
    """One page resubmitted untouched except ``key``, with the after-save choice."""
    payload = option_resubmit(step, {**current, key: value})
    payload[_prod_mod("const").CONF_AFTER_SAVE] = after
    return payload


def check_hb_scenario(checks: Checks, name: str, summary: dict, *,
                      reloaded: bool, want_reload: bool, raised: str | None) -> None:
    """The loop kept ticking, and the scenario did what it set out to do.

    The reload half is the arm's precondition: a "changed save" that never
    reloaded measured nothing, and an untouched exit that reloaded is #1107.
    """
    gap = summary["max_gap"]
    checks.check(
        name,
        raised is None and reloaded == want_reload and summary["ticks"] > 0
        and gap < HB_FREEZE_S,
        f"max gap {gap * 1000:.1f} ms over {summary['ticks']} tick(s), "
        f"bound {HB_FREEZE_S * 1000:.0f} ms; {len(summary['dumps'])} dump(s); "
        f"reloaded={reloaded} (want {want_reload})"
        + (f"; raised {raised}" if raised else ""),
    )


def hb_control_reading(summary: dict) -> tuple[bool, bool, bool]:
    """One try of the control: (gap seen, dump names the spin, sampler rc=0 names it)."""
    named = any("_hb_spin" in d for d in summary["dumps"])
    spied = any(
        "_hb_spin" in d.split("sampler rc=0:", 1)[1]
        for d in summary["dumps"] if "sampler rc=0:" in d
    )
    return summary["max_gap"] >= HB_CONTROL_S, named, spied


def check_hb_positive_control(checks: Checks, summaries: list[dict]) -> None:
    """In one try, the gap is seen and BOTH dumpers name the spin.

    Requiring the sampler's own section (rc=0, naming ``_hb_spin``) is what
    pins the out-of-process read: a heartbeat without a sampler, or one that
    cannot read the process, still dumps the Python stack and would pass on it
    alone.
    A try whose sample hung or missed is counted, not failed.
    """
    readings = [hb_control_reading(s) for s in summaries]
    shown = next((i for i, r in enumerate(readings) if all(r)), len(readings) - 1)
    _, named, spied = readings[shown]
    gap = summaries[shown]["max_gap"]
    checks.check(
        "hb:positive_control",
        any(all(r) for r in readings),
        f"a {HB_CONTROL_S * 1000:.0f} ms spin read as {gap * 1000:.1f} ms; "
        f"dump names the spin: {named}; sampler rc=0 names it: {spied}; "
        f"try {shown + 1} of {len(summaries)} (at most {HB_CONTROL_TRIES})",
    )


def _print_dumps(name: str, dumps: list[str]) -> None:
    # "  ..  " is the prefix the outer half echoes on a green run too.
    for dump in dumps:
        for line in dump.splitlines()[:80]:
            print(f"  ..   {name}| {line}")


def _hb_on_hang(checks: Checks, name: str):
    """A frozen loop never returns to report: say so from the watcher, and exit."""

    def on_hang(hb: LoopHeartbeat) -> None:
        _print_dumps(name, [hb.dump(time.monotonic() - hb._last)])
        for other in HB_INSIDE:
            checks.results.setdefault(other, [False, f"not reached: {name} froze"])
        checks.check(name, False, f"no heartbeat tick for {HB_HANG_S:.0f} s: the loop froze")
        _emit(checks)
        os._exit(1)

    return on_hang


def sample_command() -> list[str] | None:
    """The stall sampler's argv, the pid appended: the interpreter's own unwinder, else py-spy."""
    if importlib.util.find_spec("_remote_debugging") is not None:
        return [sys.executable, "-c", _STDLIB_SAMPLE]
    path = f"{IN_DRIVER_DIR}/py-spy"
    # --nonblocking: a default dump ptrace-stops the process, loop included,
    # and that pause would be added to the gap it reports.
    return [path, "dump", "--nonblocking", "--pid"] if os.access(path, os.X_OK) else None


async def _async_hb_measure(checks: Checks, name: str, drive,
                            **sampling) -> tuple[dict, str | None]:
    hb = LoopHeartbeat(
        asyncio.get_running_loop(), on_hang=_hb_on_hang(checks, name),
        **{"sampler": sample_command(), **sampling},
    )
    hb.start()
    raised = None
    try:
        await drive()
    except Exception as err:  # noqa: BLE001 - a raise fails the scenario by name
        raised = f"{type(err).__name__}: {err}"
    summary = hb.stop()
    _print_dumps(name, summary["dumps"])
    return summary, raised


async def _async_hb_control(checks: Checks, *, tries: int = HB_CONTROL_TRIES,
                            rest: float = HB_CONTROL_REST_S, **sampling) -> list[dict]:
    """The positive control: up to ``tries`` fresh spins, each held until its sample returns."""
    summaries: list[dict] = []
    for _ in range(tries):
        if summaries:
            await asyncio.sleep(rest)
        dumped = threading.Event()

        async def control(dumped=dumped):
            asyncio.get_running_loop().call_soon(_hb_spin, HB_CONTROL_S, dumped)
            await asyncio.sleep(HB_CONTROL_S + 0.2)

        summary, _ = await _async_hb_measure(
            checks, "hb:positive_control", control, dumped=dumped, **sampling
        )
        summaries.append(summary)
        if all(hb_control_reading(summary)):
            break
    check_hb_positive_control(checks, summaries)
    return summaries


async def _async_hb_settle(hass, entry_id: str) -> None:
    """Dwell, then keep measuring until the coordinator has solved, or the bound."""
    await asyncio.sleep(HB_DWELL_S)
    await hass.async_block_till_done()
    deadline = time.monotonic() + HB_SETTLE_S
    while time.monotonic() < deadline:
        entry = hass.config_entries.async_get_entry(entry_id)
        coordinator = getattr(entry, "runtime_data", None)
        if getattr(coordinator, "_optimization_result", None) is not None:
            return
        await asyncio.sleep(0.5)


async def _async_check_hb(checks: Checks, hass, entry) -> None:
    const = _prod_mod("const")
    flows = hass.config_entries.options
    eid = entry.entry_id

    def coordinator():
        return getattr(hass.config_entries.async_get_entry(eid), "runtime_data", None)

    def current() -> dict:
        live = hass.config_entries.async_get_entry(eid)
        return {**dict(live.data), **dict(live.options)}

    await _async_hb_control(checks)

    values = hb_values(float(current()[HB_KEY]), 1 + HB_MENU_SAVES)

    async def untouched():
        result = await _async_open_options_step(hass, entry, HB_PAGE)
        await flows.async_configure(_flow_id(result), option_resubmit(HB_PAGE, current()))
        result = await _async_open_options_step(hass, entry, HB_PAGE)
        flows.async_abort(_flow_id(result))
        await _async_hb_settle(hass, eid)

    async def changed():
        result = await _async_open_options_step(hass, entry, HB_PAGE)
        await flows.async_configure(_flow_id(result), heartbeat_payload(
            HB_PAGE, current(), HB_KEY, values[0], const.AFTER_SAVE_CLOSE))
        await _async_hb_settle(hass, eid)

    async def menu_saves():
        # The first open walks HB_PAGE's menu chain from init; every later one
        # picks HB_PAGE from the menu the save returned to, which real Home
        # Assistant refuses unless that menu lists it.
        flow = _flow_id(await _async_open_options_step(hass, entry, HB_PAGE))
        for i, value in enumerate(values[1:]):
            if i:
                await flows.async_configure(flow, {"next_step_id": HB_PAGE})
            await flows.async_configure(flow, heartbeat_payload(
                HB_PAGE, current(), HB_KEY, value, const.AFTER_SAVE_MENU))
        flows.async_abort(flow)
        await _async_hb_settle(hass, eid)

    for name, drive, want in (
        ("hb:untouched_exit", untouched, False),
        ("hb:changed_save", changed, True),
        ("hb:menu_saves", menu_saves, True),
    ):
        before = coordinator()
        summary, raised = await _async_hb_measure(checks, name, drive)
        check_hb_scenario(checks, name, summary, reloaded=coordinator() is not before,
                          want_reload=want, raised=raised)


def nest_user_sensors_input(user_input: dict, groups) -> dict:
    """Wrap flat entity answers in the setup sections (#824 / #849).

    Real Home Assistant validates ``async_configure`` against the sectioned
    ``user_sensors`` schema before the step runs. A flat payload -- the
    shape stored on the entry -- raises InvalidData
    (``not a valid option at indoor_temp_entity``) so A8's
    ``already_configured`` abort never fires. Weather lives on the
    credentials screen and is omitted by the caller. An already-nested
    payload is returned unchanged.
    """
    group_names = {group for group, _keys in groups}
    if any(
        key in group_names and isinstance(user_input.get(key), dict)
        for key in user_input
    ):
        return dict(user_input)
    nested: dict = {}
    placed: set[str] = set()
    for group, keys in groups:
        bucket = {
            key: user_input[key]
            for key in keys
            if user_input.get(key) not in (None, "")
        }
        if bucket:
            nested[group] = bucket
            placed.update(bucket)
    for key, value in user_input.items():
        if key in placed or key == "weather_entity" or key in group_names:
            continue
        nested[key] = value
    return nested


def a8_sensors_payload(
    data: dict, identity_keys: tuple[str, ...] | list[str] | frozenset[str]
) -> dict:
    """Second-step answers: identity entities the sensors form owns.

    ``weather_entity`` is a user-step key. Posting it again on
    ``user_sensors`` is ``InvalidData`` (2025.2.0: extra keys; stable:
    not a valid option, did you mean a sensors-step key).

    After #849 the form is sectioned (indoor / solar / plant).
    """
    cf = _prod_mod("config_flow")
    flat = {
        key: data[key]
        for key in identity_keys
        if data.get(key) and key != "weather_entity"
    }
    return nest_user_sensors_input(flat, cf._USER_SENSORS_GROUPS)


async def _async_duplicate_user_flow(hass, seed) -> str | None:
    data = seed["data"]
    cf = _prod_mod("config_flow")
    result = await hass.config_entries.flow.async_init(
        PACKAGE_NAME, context={"source": "user"}
    )
    result = await hass.config_entries.flow.async_configure(
        _flow_id(result),
        {"name": "Duplicate", "weather_entity": data["weather_entity"]},
    )
    result = await hass.config_entries.flow.async_configure(
        _flow_id(result), {"tibber_token": data["tibber_token"]})
    sensors = a8_sensors_payload(data, cf._IDENTITY_ENTITY_KEYS)
    result = await hass.config_entries.flow.async_configure(_flow_id(result), sensors)
    return _flow_reason(result)


async def _async_add_second_entry(hass, seed):
    from homeassistant.config_entries import ConfigEntry

    data = dict(seed["data"])
    options = dict(seed["options"])
    if data.get("indoor_temp_entity"):
        data["indoor_temp_entity"] = (
            data.get("outdoor_temp_entity") or "sensor.ci_indoor_temperature_b"
        )
    else:
        data["indoor_temp_entity"] = "sensor.ci_indoor_temperature"
    unique_id = _prod_mod("config_flow").entry_identity(data)
    kwargs = {
        "version": seed["version"],
        "minor_version": 1,
        "domain": PACKAGE_NAME,
        "title": "Nightly second",
        "data": data,
        "options": options,
        "source": "user",
        "unique_id": unique_id,
        "entry_id": A8_SECOND_ENTRY_ID,
        "discovery_keys": {},
        "subentries_data": {},
    }
    extra = None
    attempt = dict(kwargs)
    while extra is None:
        try:
            extra = ConfigEntry(**attempt)
        except TypeError:
            dropped = False
            for key in ("subentries_data", "discovery_keys", "minor_version"):
                if key in attempt:
                    attempt.pop(key)
                    dropped = True
                    break
            if not dropped:
                extra = ConfigEntry(
                    entry_id=kwargs["entry_id"],
                    version=kwargs["version"],
                    domain=kwargs["domain"],
                    title=kwargs["title"],
                    data=kwargs["data"],
                    source=kwargs["source"],
                    unique_id=kwargs["unique_id"],
                    options=kwargs["options"],
                )
    adder = getattr(hass.config_entries, "async_add", None) or getattr(
        hass.config_entries, "async_add_entry", None
    )
    if adder is None:
        raise RuntimeError("config_entries has no async_add")
    await adder(extra)
    await hass.async_block_till_done()
    return hass.config_entries.async_get_entry(A8_SECOND_ENTRY_ID)


def _fail_a8(checks: Checks, detail: str) -> None:
    checks.check("a8:register_once", False, detail)
    checks.check("a8:deregister", False, detail)
    checks.check("a8:already_configured", False, detail)


async def _async_check_a8(checks: Checks, hass, seed, entry) -> None:
    catalog = documented_service_names()
    try:
        reason = await _async_duplicate_user_flow(hass, seed)
    except Exception as err:  # noqa: BLE001
        extra = getattr(err, "schema_errors", None)
        reason = f"{type(err).__name__}: {err}"
        if extra:
            reason = f"{reason} schema_errors={extra!r}"
    check_a8_already_configured(
        checks, reason if reason == "already_configured" else reason
    )
    try:
        second = await _async_add_second_entry(hass, seed)
        if second is None:
            raise RuntimeError("second entry did not register")
        check_a8_register_once(checks, domain_service_names(hass), catalog)
        first_id = seed["entry_id"]
        await hass.config_entries.async_unload(first_id)
        await hass.config_entries.async_unload(A8_SECOND_ENTRY_ID)
        await hass.async_block_till_done()
        check_a8_deregister(checks, domain_service_names(hass), catalog)
    except Exception as err:  # noqa: BLE001
        if "a8:register_once" not in checks.results:
            checks.check("a8:register_once", False, f"{type(err).__name__}: {err}")
        if "a8:deregister" not in checks.results:
            checks.check("a8:deregister", False, f"{type(err).__name__}: {err}")


def _check_a3_published(checks: Checks, hass, entry, *, constructor_defaults: bool) -> None:
    from homeassistant.helpers import entity_registry as er

    registry = er.async_get(hass)
    owned = list(er.async_entries_for_config_entry(registry, entry.entry_id))
    ids = [item.entity_id for item in owned]
    if constructor_defaults:
        records = []
        for item in owned:
            state = hass.states.get(item.entity_id)
            if state is None:
                continue
            records.append(
                {
                    "entity_id": item.entity_id,
                    "state": state.state,
                    "attributes": dict(state.attributes),
                    "device_class": dict(state.attributes).get("device_class"),
                }
            )
        check_a3_no_constructor_defaults(checks, records)
        return
    check_a3_roster(checks, ids)
    dump_items: list[tuple[str, object]] = []
    pairs: list[tuple[str, object, object]] = []
    missing = []
    for item in owned:
        state = hass.states.get(item.entity_id)
        if state is None:
            if getattr(item, "disabled_by", None) is None:
                missing.append(item.entity_id)
            continue
        obj = _state_dump_obj(state)
        dump_items.append((item.entity_id, obj))
        attrs = dict(state.attributes)
        pairs.append((item.entity_id, attrs.get("device_class"), attrs.get("state_class")))
    if missing:
        dump_items.append(("__enabled_without_state__", {"missing": missing, "k": set(missing)}))
    check_a3_orjson(checks, dump_items)
    check_a3_finite(checks, dump_items)
    check_a3_device_class_state_class(checks, pairs)


# ===========================================================================
# The container half
# ===========================================================================


# Cheap at night, dear morning and evening: a curve with something to optimise
# against, and no randomness anywhere, so two runs of this lane differ only by
# the hour they started at.
DIURNAL_PRICE = (
    0.55, 0.50, 0.48, 0.47, 0.50, 0.70, 1.20, 1.60, 1.45, 1.10, 0.90, 0.80,
    0.75, 0.72, 0.78, 0.95, 1.35, 1.70, 1.50, 1.15, 0.95, 0.80, 0.68, 0.60,
)


def _hourly_prices(now: datetime) -> tuple[list[dict], list[dict]]:
    """A deterministic three-day price curve in the Tibber wire shape.

    Starts two hours behind ``now`` so the horizon the optimizer builds is
    fully inside published data rather than inside the learned extrapolation.
    """
    start = now.replace(minute=0, second=0, microsecond=0) - timedelta(hours=2)
    entries = [
        {
            "total": DIURNAL_PRICE[(start + timedelta(hours=i)).hour],
            "startsAt": (start + timedelta(hours=i)).isoformat(),
            "level": "NORMAL",
        }
        for i in range(72)
    ]
    return entries[:24], entries[24:]


def _tibber_body(now: datetime) -> bytes:
    today, tomorrow = _hourly_prices(now)
    return json.dumps(
        {
            "data": {
                "viewer": {
                    "homes": [
                        {
                            "currentSubscription": {
                                "priceInfo": {
                                    "current": today[2],
                                    "today": today,
                                    "tomorrow": tomorrow,
                                }
                            }
                        }
                    ]
                }
            }
        }
    ).encode()


def _self_signed(host: str, workdir: Path) -> tuple[Path, Path]:
    """A certificate for ``host``, trusted by appending it to the CA bundle."""
    from cryptography import x509
    from cryptography.hazmat.primitives import hashes, serialization
    from cryptography.hazmat.primitives.asymmetric import rsa

    key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    name = x509.Name([x509.NameAttribute(x509.oid.NameOID.COMMON_NAME, host)])
    now = datetime.now(timezone.utc)
    cert = (
        x509.CertificateBuilder()
        .subject_name(name)
        .issuer_name(name)
        .public_key(key.public_key())
        .serial_number(x509.random_serial_number())
        .not_valid_before(now - timedelta(days=1))
        .not_valid_after(now + timedelta(days=1))
        .add_extension(x509.SubjectAlternativeName([x509.DNSName(host)]), False)
        .add_extension(x509.BasicConstraints(ca=True, path_length=None), True)
        .sign(key, hashes.SHA256())
    )
    cert_path, key_path = workdir / "price.crt", workdir / "price.key"
    pem = cert.public_bytes(serialization.Encoding.PEM)
    cert_path.write_bytes(pem)
    key_path.write_bytes(
        key.private_bytes(
            serialization.Encoding.PEM,
            serialization.PrivateFormat.TraditionalOpenSSL,
            serialization.NoEncryption(),
        )
    )
    import certifi

    with open(certifi.where(), "ab") as bundle:
        bundle.write(b"\n" + pem)
    return cert_path, key_path


def _serve_prices(workdir: Path) -> None:
    """Answer the real Tibber URL from loopback, over real TLS.

    ``--add-host`` points the hostname here; the certificate above is in the
    bundle ``homeassistant.util.ssl`` hands to the shared aiohttp session. So
    ``TIBBER_API_URL``, the session and the TLS handshake are all the
    production ones, and no module constant is monkeypatched.
    """
    import ssl
    import threading
    from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

    cert, key = _self_signed(TIBBER_HOST, workdir)

    class Handler(BaseHTTPRequestHandler):
        def do_POST(self) -> None:  # noqa: N802 - BaseHTTPRequestHandler's name
            self.rfile.read(int(self.headers.get("Content-Length") or 0))
            if _PRICE_SOURCE_BROKEN:
                self.send_response(500)
                self.send_header("Content-Length", "0")
                self.end_headers()
                return
            now = datetime.now().astimezone()
            body = _tibber_body(now - _ENDED_CURVE_AGE if _PRICE_CURVE_ENDED else now)
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def log_message(self, *args: object) -> None:
            return

    context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    # PROTOCOL_TLS_SERVER still permits TLS 1.0/1.1, which CodeQL flags high
    # (py/insecure-protocol) and which nothing here needs.
    context.minimum_version = ssl.TLSVersion.TLSv1_2
    context.load_cert_chain(cert, key)
    server = ThreadingHTTPServer(("127.0.0.1", 443), Handler)
    server.socket = context.wrap_socket(server.socket, server_side=True)
    threading.Thread(target=server.serve_forever, daemon=True).start()


def _write_config_entries(seed: dict) -> None:
    """Seed ``.storage/core.config_entries`` in Home Assistant's own format.

    The storage version is read from the installed ``config_entries`` module
    rather than written down, so this lane neither triggers a migration it did
    not mean to nor claims a version newer than the image's.
    """
    from homeassistant import config_entries as ce

    now = datetime.now(timezone.utc).isoformat()
    entry = {
        "created_at": now,
        "data": seed["data"],
        "disabled_by": None,
        "discovery_keys": {},
        "domain": PACKAGE_NAME,
        "entry_id": seed["entry_id"],
        "minor_version": 1,
        "modified_at": now,
        "options": seed["options"],
        "pref_disable_new_entities": False,
        "pref_disable_polling": False,
        "source": "user",
        "subentries": [],
        "title": seed["title"],
        "unique_id": seed.get("unique_id"),
        "version": seed["version"],
    }
    store = Path(IN_CONFIG) / ".storage"
    store.mkdir(parents=True, exist_ok=True)
    (store / "core.config_entries").write_text(
        json.dumps(
            {
                "version": ce.STORAGE_VERSION,
                "minor_version": ce.STORAGE_VERSION_MINOR,
                "key": "core.config_entries",
                "data": {"entries": [entry]},
            },
            indent=1,
        )
    )


def _check_shape(checks: Checks) -> None:
    """The deployment shape, asserted rather than assumed.

    Every check below turns green if the package happens to be importable from
    somewhere else, so the shape is proved before anything is measured -- and
    in particular the inherited ``PYTHONPATH`` is proved unable to resolve
    ``custom_components`` on its own, because that is precisely what #511's
    ``_worker_env`` has to supply and an image that supplied it for free would
    make this lane pass while proving nothing.
    """
    pkg = Path(IN_CONFIG) / PACKAGE_REL
    checks.check(
        "shape:package_at_config_path",
        (pkg / "__init__.py").is_file() and (pkg / "manifest.json").is_file(),
        f"{pkg} is not an integration",
    )
    checks.check(
        "shape:no_tests_sibling",
        not (Path(IN_CONFIG) / "tests").exists()
        and not (pkg.parent / "tests").exists(),
        "a tests/ sibling puts _worker_env on the branch no install takes",
    )
    inherited = [p for p in (os.environ.get("PYTHONPATH") or "").split(os.pathsep) if p]
    masks = [p for p in inherited if (Path(p) / CONFIG_DIR_NAME).is_dir()]
    checks.check(
        "shape:inherited_pythonpath_cannot_mask",
        not masks,
        f"inherited PYTHONPATH already resolves {CONFIG_DIR_NAME}: {masks}",
    )


def _check_contracts(checks: Checks) -> None:
    """Run tests/ha_contract.py against BOTH providers and compare them (#536).

    The gate runs that file with ``PYTHONPATH=tests/hastub`` and it can only
    ever answer "the stub does what this file says". Here the same file runs
    against the genuine package, which is what makes the saying honest -- a
    contract that misreads upstream fails on ``contract:real_provider``, and a
    transcribed roster that has drifted fails on ``contract:probes_agree``.

    Run before Home Assistant boots: it costs a second, it needs nothing set
    up, and a failure here explains any entity failure that follows.
    """
    work = Path(tempfile.mkdtemp(prefix="ha-contract-"))
    real_env = {k: v for k, v in os.environ.items() if k != "PYTHONPATH"}
    runs = {
        "real": (real_env, work / "real.json", ["--contracts-only"]),
        "stub": ({**real_env, "PYTHONPATH": IN_HASTUB}, work / "stub.json", []),
    }
    for provider, (env, out, extra) in runs.items():
        completed = subprocess.run(
            [sys.executable, IN_CONTRACT, "--emit-probes", str(out), *extra],
            capture_output=True,
            text=True,
            env=env,
        )
        for line in completed.stdout.splitlines():
            if line[:6] in ("  ok  ", "  FAIL", "  ..  "):
                print("  " + line)
        checks.check(
            f"contract:{provider}_provider",
            completed.returncode == 0 and out.is_file(),
            f"exit {completed.returncode}; "
            + (completed.stdout + completed.stderr).strip()[-600:],
        )
    compared = subprocess.run(
        [
            sys.executable,
            IN_CONTRACT,
            "--compare",
            str(runs["stub"][1]),
            str(runs["real"][1]),
        ],
        capture_output=True,
        text=True,
        env=real_env,
    )
    print(compared.stdout)
    checks.check(
        "contract:probes_agree",
        compared.returncode == 0,
        f"exit {compared.returncode}; " + (compared.stdout + compared.stderr).strip()[-600:],
    )


async def _boot(seed: dict, *, corrupt_stores: bool = False):
    """Boot Home Assistant the way its own entry point does."""
    import dataclasses

    from homeassistant import bootstrap, runner

    wanted = {
        "config_dir": IN_CONFIG,
        "verbose": False,
        "log_rotate_days": None,
        "log_file": str(Path(IN_CONFIG) / LOG_NAME),
        "log_no_color": True,
        "skip_pip": False,
        "recovery_mode": False,
        "debug": False,
        "open_ui": False,
    }
    names = {f.name for f in dataclasses.fields(runner.RuntimeConfig)}
    config = runner.RuntimeConfig(**{k: v for k, v in wanted.items() if k in names})
    _write_config_entries(seed)
    if corrupt_stores:
        write_corrupt_stores(Path(IN_CONFIG), seed["entry_id"])
    hass = await bootstrap.async_setup_hass(config)
    if hass is not None:
        await hass.async_start()
        await hass.async_block_till_done()
    return hass


async def _await_plan(coordinator, deadline: float) -> None:
    """Wait for the background first solve ``async_setup_entry`` scheduled.

    ``async_config_entry_first_refresh`` deliberately skips the solve, so a
    plan exists only after the deferred refresh has run. Waited for rather
    than forced, because the scheduling is part of what this lane observes;
    one explicit refresh follows if the deadline passes, so a slow runner
    reports a solve failure rather than a timeout.
    """
    import asyncio
    import time

    while time.monotonic() < deadline:
        if getattr(coordinator, "_optimization_result", None) is not None:
            return
        await asyncio.sleep(1.0)
    await coordinator.async_refresh()


def _check_entry(checks: Checks, hass, seed: dict):
    from homeassistant.config_entries import ConfigEntryState

    entry = hass.config_entries.async_get_entry(seed["entry_id"])
    state = getattr(entry, "state", None)
    checks.check(
        "entry:loaded",
        state is ConfigEntryState.LOADED,
        f"no entry {seed['entry_id']}: the seed did not reach the manager"
        if entry is None
        else f"entry state is {state} (reason: {getattr(entry, 'reason', None)})",
    )
    return entry


def _self_gated(hass, entity_id: str) -> bool:
    """Whether the entity narrows its own availability past the coordinator's.

    Derived from the class, never listed. Roughly a third of this roster
    overrides ``available`` to mean "the install has no lower floor / no
    battery / no hot water", and on a defaults-only entry those are
    unavailable because they are supposed to be; pinning today's set of them
    would rot on the next entity added. What must never happen is an entity
    going unavailable because the COORDINATOR failed, and that is exactly the
    set this leaves behind. An entity whose object cannot be found counts as
    NOT self-gated, so an unresolvable one fails rather than disappears.
    """
    from homeassistant.helpers.entity import Entity
    from homeassistant.helpers.entity_component import DATA_INSTANCES
    from homeassistant.helpers.update_coordinator import CoordinatorEntity

    component = hass.data.get(DATA_INSTANCES, {}).get(entity_id.split(".")[0])
    entity = component.get_entity(entity_id) if component is not None else None
    if entity is None:
        return False
    return type(entity).available not in (CoordinatorEntity.available, Entity.available)


def _check_entities(checks: Checks, hass, entry) -> None:
    from homeassistant.helpers import entity_registry as er

    registry = er.async_get(hass)
    registered = er.async_entries_for_config_entry(registry, entry.entry_id)
    # The disabled-by-default roster (tests/entities.py's
    # _expected_disabled: the six machinery sensors, the #1335
    # ordinary-install-dead set, and #1669's compatibility duplicate) all
    # set _attr_entity_registry_enabled_default = False.
    # A disabled registry entry has no state object at all, which is the
    # same shape as an entity that failed to add -- so they are excluded
    # here rather than tolerated below, and an ENABLED entity with no state
    # still fails.
    enabled = [e for e in registered if e.disabled_by is None]
    domains = {e.entity_id.split(".")[0] for e in enabled}
    checks.check(
        "entities:registered",
        len(enabled) > 0 and {"sensor", "binary_sensor", "climate"} <= domains,
        f"{len(enabled)} enabled entities across {sorted(domains)}",
    )
    checks.check(
        "entities:coordinator_healthy",
        bool(entry.runtime_data.last_update_success),
        "last_update_success is False: every entity is unavailable at once",
    )
    unavailable = [
        e.entity_id
        for e in enabled
        if (s := hass.states.get(e.entity_id)) is None or s.state == "unavailable"
    ]
    exposed = [e for e in unavailable if not _self_gated(hass, e)]
    print(
        f"  ..   {len(registered)} registered, {len(registered) - len(enabled)} "
        f"disabled by default, {len(unavailable)} unavailable, "
        f"{len(unavailable) - len(exposed)} of those self-gated"
    )
    for item in sorted(registered, key=lambda e: e.entity_id):
        state = hass.states.get(item.entity_id)
        print(f"       {item.entity_id} = {state.state if state else '<no state>'}")
    checks.check(
        "entities:none_unavailable_by_coordinator",
        not exposed,
        f"{len(exposed)} unavailable without gating themselves: {sorted(exposed)[:10]}",
    )


def _check_plan(checks: Checks, hass, entry) -> None:
    """The point of the lane: a plan came out.

    Read from the payload the entities read (``_build_data_dict``) as well as
    from the result object, because #511 left both empty while setup and every
    entity stayed perfectly healthy.
    """
    from homeassistant.helpers import issue_registry as ir

    coordinator = entry.runtime_data
    data = coordinator.data or {}
    result = getattr(coordinator, "_optimization_result", None)
    checks.check(
        "plan:optimization_result",
        result is not None,
        f"no solve completed; solve_failures={getattr(coordinator, '_solve_failures', '?')}",
    )
    checks.check(
        "plan:last_optimization_published",
        data.get("last_optimization") is not None,
        "the payload's last_optimization is the repair notice's em-dash",
    )
    action = data.get("current_action")
    checks.check(
        "plan:current_action_published",
        isinstance(action, dict) and "mode" in action,
        f"current_action={action!r}",
    )
    setpoints = list(getattr(result, "optimal_setpoints", []) or [])
    checks.check(
        "plan:setpoints_non_empty",
        len(setpoints) > 0,
        f"{len(setpoints)} setpoints in the plan",
    )
    raised = {
        repair for (domain, key) in ir.async_get(hass).issues for repair in SOLVE_REPAIRS
        if domain == PACKAGE_NAME and key.startswith(f"{repair}_")
    }
    latch = importlib.import_module(f"custom_components.{PACKAGE_NAME}.log_latch")
    raised |= {repair for key in latch._HELD_CONDITIONS.get(hass, {}) for repair in SOLVE_REPAIRS if key.startswith(f"{repair}:")}
    checks.check(
        "plan:no_solve_repair",
        not (raised & SOLVE_REPAIRS),
        f"solve-route repairs raised: {sorted(raised & SOLVE_REPAIRS)}; "
        f"everything raised: {sorted(raised)}",
    )


async def _inside(seed: dict, budget: float) -> int:
    import time

    checks = Checks()
    _check_shape(checks)
    _check_contracts(checks)
    hass = await _boot(seed, corrupt_stores=True)
    checks.check("ha:home_assistant_is_real", hass is not None, "bootstrap returned None")
    if hass is None:
        return _emit(checks)
    import homeassistant.core as ha_core

    checks.check(
        "ha:core_running",
        hass.state is ha_core.CoreState.running,
        f"core state is {hass.state}",
    )
    entry = _check_entry(checks, hass, seed)
    _check_a6(checks, entry)
    _check_a12(checks, entry)
    _check_a13(checks, hass, entry)
    if getattr(entry, "runtime_data", None) is not None:
        await _await_plan(entry.runtime_data, time.monotonic() + budget)
        await hass.async_block_till_done()
        _check_entities(checks, hass, entry)
        _check_a3_published(checks, hass, entry, constructor_defaults=False)
        await _async_check_a10_published(checks, hass, entry)
        await _async_check_a16(checks, hass, entry)
        _check_plan(checks, hass, entry)
        await _async_check_a4(checks, hass, entry)
        await _async_check_a5(checks, hass, entry)
        entry = await _async_check_a9(checks, hass, entry)
        await _async_check_pub(checks, hass, entry)
        await _async_check_a11(checks, hass)
        await _async_check_a18(checks, hass, entry)
        await _async_check_a8(checks, hass, seed, entry)
    _write_probe_marker(BLOCKING_PROBE_BEGIN)
    _provoke_lazy_on_loop()
    # `_write_probe_marker` flushes, so the END marker's own flush is the one
    # that puts the provoked report on disk.
    _write_probe_marker(BLOCKING_PROBE_END)
    await hass.async_stop()
    return _emit(checks)


async def _inside_a3e(seed: dict) -> int:
    """Second seed: default install, no thermometer entities (A3(e))."""
    checks = Checks()
    hass = await _boot(seed)
    if hass is None:
        checks.check(
            "a3:no_constructor_defaults",
            False,
            "default-install bootstrap returned None",
        )
        return _emit(checks)
    entry = hass.config_entries.async_get_entry(seed["entry_id"])
    if getattr(entry, "runtime_data", None) is None:
        checks.check(
            "a3:no_constructor_defaults",
            False,
            f"default-install entry {seed['entry_id']} has no runtime_data",
        )
        await hass.async_stop()
        return _emit(checks)
    await hass.async_block_till_done()
    _check_a3_published(checks, hass, entry, constructor_defaults=True)
    await hass.async_stop()
    return _emit(checks)


async def _inside_hb(seed: dict, budget: float) -> int:
    """Third seed: two-zone + DHW, the options round-trips under the heartbeat."""
    checks = Checks()
    hass = await _boot(seed)
    entry = hass.config_entries.async_get_entry(seed["entry_id"]) if hass else None
    if getattr(entry, "runtime_data", None) is None:
        for name in HB_INSIDE:
            checks.check(name, False, f"two-zone + DHW entry did not load: {entry}")
    else:
        await _await_plan(entry.runtime_data, time.monotonic() + budget)
        await hass.async_block_till_done()
        await _async_check_hb(checks, hass, entry)
    if hass is not None:
        await hass.async_stop()
    return _emit(checks)


def _write_probe_marker(mark: str) -> None:
    """Put the probe window bound in the log THROUGH Home Assistant's handler.

    An earlier form appended to ``home-assistant.log`` with its own handle and
    fsynced it. That is not where the marker ended up. Home Assistant owns that
    file through a handler with its OWN file offset, so bytes appended behind
    its back are overwritten by its next records: run 34537901814 dumped the
    whole log with neither marker anywhere in it, `partition_blocking_probe`
    therefore found no window, and the two checks that read the halves both
    failed in opposite directions at once -- the probe's own provoked
    ``import_module`` counted as a NEW offender in the pin half, while the
    probe half was empty and reported "cannot tell no-blocking-call from
    cannot-see". A marker that is not in the file cannot bound a window.

    Emitted as a log record instead: the marker and the reports it brackets now
    pass through the same handler in emission order, which is what the split
    needs -- ordering, not flushing. ``_flush_logs`` still runs so the file is
    on disk before the host reads it. It also removes a report this lane caused
    itself: the raw ``open`` on the event loop was reported by
    ``homeassistant.util.loop`` in the same words as a real defect.
    """
    import logging

    print(mark, flush=True)
    logging.getLogger("homeassistant").warning(mark)
    _flush_logs()


def _flush_logs() -> None:
    import logging

    for name in ("", "homeassistant", "homeassistant.util.loop"):
        for handler in logging.getLogger(name).handlers:
            handler.flush()


def _provoke_lazy_on_loop() -> None:
    """Trigger an integration-attributed blocking import on the event loop (#588).

    ``__init__._lazy`` was removed as test-only (#4674). Compiling a relative
    ``import_module`` against ``__init__.py``'s filename keeps Home Assistant's
    stack attribution on this integration. The module does not exist: the
    detector reports the call before the import runs, and ignores a module
    that is loaded, as every real sibling is by now.
    """
    import importlib

    pkg = sys.modules.get("custom_components.heatpump_optimizer")
    if pkg is None:
        try:
            import custom_components.heatpump_optimizer as pkg
        except ImportError:
            print("  ..   blocking probe: package not importable", flush=True)
            return
    try:
        probe = compile(
            f"__importlib.import_module({BLOCKING_PROBE_MODULE!r}, __package__)\n",
            pkg.__file__,
            "exec",
        )
        exec(
            probe,
            {
                "__importlib": importlib,
                "__name__": pkg.__name__,
                "__package__": pkg.__package__,
                "__file__": pkg.__file__,
            },
        )
    except Exception as exc:
        if getattr(exc, "name", None) == f"{pkg.__package__}{BLOCKING_PROBE_MODULE}":
            return
        print(f"  ..   blocking probe raise: {type(exc).__name__}: {exc}", flush=True)


def _emit(checks: Checks) -> int:
    print(MARKER + json.dumps(checks.results), flush=True)
    return 1 if checks.failures() else 0


def _run_inside(args: argparse.Namespace) -> int:
    import asyncio

    seed = json.loads(Path(IN_SEED).read_text())
    _serve_prices(Path(tempfile.mkdtemp()))
    if args.a3e_only:
        return asyncio.run(_inside_a3e(seed))
    if args.heartbeat_only:
        return asyncio.run(_inside_hb(seed, args.plan_budget))
    return asyncio.run(_inside(seed, args.plan_budget))


# ===========================================================================
# The runner half
# ===========================================================================


def _fixture_defaults(pages: dict) -> dict:
    """Every field's recorded default, as a value.

    ``tests/golden/config_flow.json`` stores each default as ``repr``; a field
    whose default is ``null`` (the entity selectors, mostly) is left out
    entirely so the integration's own fallback applies rather than a literal
    ``None`` the config flow would never have written.
    """
    out: dict = {}
    for page in pages.values():
        for name, spec in page.items():
            if not isinstance(spec, dict) or "selector" not in spec:
                continue
            if spec.get("default") is None:
                continue
            try:
                out[name] = ast.literal_eval(spec["default"])
            except (ValueError, SyntaxError):
                continue
    return out


def _live_option_defaults() -> dict:
    """Concrete ``_F.default`` values the golden may have omitted.

    ``section()`` fills ``Optional(..., default=)`` on an empty group.
    If the seed never stored that key, a no-op options walk writes it
    and ``a5:byte_unchanged`` sees the stored bytes move.
    """
    tests_dir = str(Path(__file__).resolve().parent)
    cc = str(ROOT / "custom_components")
    stub = str(Path(tests_dir) / "hastub")
    for path in (stub, tests_dir, cc):
        if path not in sys.path:
            sys.path.insert(0, path)
    from heatpump_optimizer import config_flow as cf

    skip = {cf.STORED, cf.DYNAMIC, _prod_mod("setting_ranges").SUGGESTED}
    out: dict = {}
    for row in cf._OPTION_FIELDS:
        default = row.default
        if default in skip or isinstance(default, (cf.Computed, cf.Follows, cf.Suggested)):
            continue
        if default is None:
            continue
        out[row.key] = default
    return out


def _seed_payload(*, thermometers: bool = True, two_zone_dhw: bool = False) -> dict:
    """The config entry, from the flow's own recorded defaults.

    Driving the nine setup steps is the expensive part of a real-Home-Assistant
    test and it is already paid for: the golden fixture records every page's
    schema, so "the user accepted every default" is a dictionary comprehension
    rather than a UI script. The entity keys the integration reads are then
    pointed at the template entities ``configuration.yaml`` defines, and the
    Tibber token at the local server -- the two things a defaults-only entry
    cannot supply.

    ``thermometers=False`` is A3(e): the shipping flow's default install, no
    thermometer entities. Do not collapse that seed into the thermometer-seeded boot.
    ``two_zone_dhw=True`` is A15's, the install shape #1758 asks the heartbeat
    to be driven with: hot water on (the default seed has none) and two zones
    forced on with a lower-floor thermometer (the default is two-zone only by
    the presence rule ``two_zone_mode="auto"`` reads).
    """
    fixture = json.loads((ROOT / "tests" / "golden" / "config_flow.json").read_text())
    options_pages = {k: v for k, v in fixture.items() if not k.startswith("_")}
    initial_pages = {
        k: v for k, v in fixture["_initial"].items() if "menu" not in v
    }
    const = (ROOT / "custom_components" / PACKAGE_NAME / "const.py").read_text()
    version = re.search(r"CONFIG_ENTRY_VERSION:\s*Final\s*=\s*(\d+)", const)
    if version is None:
        raise SystemExit("const.py no longer declares CONFIG_ENTRY_VERSION")
    # The effective configuration is ``{**entry.data, **entry.options}``
    # (``HeatPumpOptimizerOptionsFlow._current``), so OPTIONS WIN. The first
    # run of this lane put these in ``data`` alone and the fixture's own
    # option default -- ``weather.home``, from the FakeEntry golden.py records
    # against -- silently replaced the weather entity the container defines.
    wiring = {
        "tibber_token": "nightly-ha-local",
        "weather_entity": "weather.ci_weather",
        "heat_pump_power_entity": "sensor.ci_heat_pump_power",
        # No broker here. The shipped topic default is empty, so a
        # defaults-only entry never publishes; the explicit "" below pins the
        # install-without-MQTT case where `heat_curve.publish` skips publishing.
        "ecl110_command_topic": "",
        "ecl110_displace_set_topic": "",
    }
    if thermometers:
        wiring.update(
            {
                "indoor_temp_entity": "sensor.ci_indoor_temperature",
                "outdoor_temp_entity": "sensor.ci_outdoor_temperature",
                "dhw_temp_entity": "sensor.ci_dhw_temperature",
            }
        )
    data = _fixture_defaults(initial_pages)
    data.update({"name": "CI"})
    data.update(wiring)
    options = {
        **_fixture_defaults(options_pages),
        **_live_option_defaults(),
        **wiring,
    }
    if not thermometers:
        for key in THERMOMETER_KEYS:
            data.pop(key, None)
            options.pop(key, None)
    if two_zone_dhw:
        options.update(
            two_zone_mode="on", dhw_enabled=True,
            lower_floor_temp_entity=HB_LOWER_FLOOR_ENTITY,
        )
    return {
        # A well-formed ULID: Home Assistant generates entry ids with one and
        # a stray I, L, O or U here is a shape no installation has.
        "entry_id": "01JHPA9NGHTHACNTNR00000001",
        "title": "Heat Pump Optimizer",
        "version": max(1, int(version.group(1)) - 1),
        "data": data,
        "options": options,
        "unique_id": _seed_unique_id(data),
    }


def _seed_unique_id(data: dict) -> str:
    """``entry_identity`` of the seed; A8's already-configured abort needs it."""
    tests_dir = str(Path(__file__).resolve().parent)
    cc = str(ROOT / "custom_components")
    stub = str(Path(tests_dir) / "hastub")
    for path in (stub, tests_dir, cc):
        if path not in sys.path:
            sys.path.insert(0, path)
    from heatpump_optimizer.config_flow import entry_identity

    return entry_identity(data)


def _forecast_literal(now: datetime) -> str:
    """A 48-hour hourly forecast, written into the template weather entity."""
    start = now.replace(minute=0, second=0, microsecond=0)
    rows = []
    for i in range(48):
        at = start + timedelta(hours=i)
        temp = -1.0 if 0 <= at.hour < 8 else 3.0
        rows.append(
            "{'datetime': '%s', 'condition': 'cloudy', 'temperature': %s, "
            "'wind_speed': 3.0, 'precipitation': 0.0}" % (at.isoformat(), temp)
        )
    return "[" + ", ".join(rows) + "]"


CONFIGURATION_YAML = """\
# Minimal, offline, and deliberately not `default_config`: every component
# here is one the integration reaches. The template entities stand in for the
# house sensors a real entry points at.
homeassistant:
  name: Nightly HA
  latitude: 59.33
  longitude: 18.07
  elevation: 20
  unit_system: metric
  time_zone: Europe/Stockholm
  currency: EUR

http:

logger:
  default: warning
  logs:
    custom_components.heatpump_optimizer: debug

template:
  - sensor:
      - name: "CI indoor temperature"
        unit_of_measurement: "°C"
        device_class: temperature
        state_class: measurement
        state: "21.2"
      - name: "CI outdoor temperature"
        unit_of_measurement: "°C"
        device_class: temperature
        state_class: measurement
        state: "1.5"
      - name: "CI lower floor temperature"
        unit_of_measurement: "°C"
        device_class: temperature
        state_class: measurement
        state: "20.4"
      - name: "CI DHW temperature"
        unit_of_measurement: "°C"
        device_class: temperature
        state_class: measurement
        state: "48.0"
      - name: "CI heat pump power"
        unit_of_measurement: "W"
        device_class: power
        state_class: measurement
        state: "1200"
  # Trigger-based on purpose: a plain template weather entity renders
  # condition and temperature but leaves forecast_hourly_template empty, and
  # `weather.get_forecasts` then returns [] with nothing logged. The start
  # trigger fires inside hass.async_start(), before the solve this lane waits
  # for.
  - trigger:
      - platform: homeassistant
        event: start
      - platform: time_pattern
        minutes: "/5"
    weather:
      - name: "CI weather"
        condition_template: "cloudy"
        temperature_template: "{{ 1.5 }}"
        temperature_unit: "°C"
        humidity_template: "{{ 75 }}"
        forecast_hourly_template: "{{ FORECAST }}"
"""


def stage_py_spy(driver: Path, source: str | None) -> bool:
    """Copy the host's py-spy beside the driver; the container has none."""
    if not source:
        return False
    shutil.copy2(source, driver / "py-spy")
    return True


def _host_py_spy() -> str | None:
    # A Linux host only: the container is Linux, and a macOS binary would not run.
    return shutil.which("py-spy") if sys.platform.startswith("linux") else None


def _stage(
    workdir: Path, *, thermometers: bool = True, two_zone_dhw: bool = False
) -> tuple[Path, Path]:
    """Build the two mounts: a config directory, and the driver's own dir.

    The package is copied from the tracked tree file by file -- never the
    working directory -- so an untracked stray cannot make the container pass,
    and nothing but the package lands under ``custom_components``.
    """
    config = workdir / "config"
    driver = workdir / "opt"
    (config / CONFIG_DIR_NAME).mkdir(parents=True)
    driver.mkdir()
    listed = subprocess.run(
        ["git", "ls-files", f"{PACKAGE_REL}/"],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=True,
    ).stdout.split()
    if not listed:
        raise SystemExit(f"no tracked files under {PACKAGE_REL}/")
    for rel in listed:
        dest = config / CONFIG_DIR_NAME / Path(rel).relative_to(CONFIG_DIR_NAME)
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(ROOT / rel, dest)
    yaml = CONFIGURATION_YAML.replace(
        "FORECAST", _forecast_literal(datetime.now(timezone.utc))
    )
    (config / "configuration.yaml").write_text(yaml)
    shutil.copy2(Path(__file__).resolve(), driver / "nightly_ha.py")
    (driver / "seed.json").write_text(
        json.dumps(
            _seed_payload(thermometers=thermometers, two_zone_dhw=two_zone_dhw), indent=1
        )
    )
    if two_zone_dhw:
        stage_py_spy(driver, _host_py_spy())
    (driver / ROSTER_NAME).write_text(json.dumps(load_committed_roster()))
    # #536: the contract module and the stub it speaks about, mounted beside
    # the driver rather than under /config -- nothing here may become a
    # `tests/` sibling of the package, which is the branch of _worker_env no
    # installation takes and which `shape:no_tests_sibling` exists to refuse.
    shutil.copy2(ROOT / "tests" / "ha_contract.py", driver / "ha_contract.py")
    shutil.copytree(ROOT / "tests" / "hastub", driver / "hastub")
    return config, driver


def docker_command(
    image: str,
    config: Path,
    driver: Path,
    budget: float,
    extra: list[str] | None = None,
    caps: tuple[str, ...] = (),
) -> list[str]:
    return [
        "docker", "run", "--rm",
        "--add-host", f"{TIBBER_HOST}:127.0.0.1",
        "-e", "TZ=Europe/Stockholm",
        "-v", f"{config}:{IN_CONFIG}",
        "-v", f"{driver}:{IN_DRIVER_DIR}:ro",
        *(arg for cap in caps for arg in ("--cap-add", cap)),
        "--entrypoint", "python3",
        image,
        f"{IN_DRIVER_DIR}/nightly_ha.py", "--inside",
        "--plan-budget", str(budget),
        *(extra or ()),
    ]


def _docker(
    image: str,
    config: Path,
    driver: Path,
    budget: float,
    timeout: float,
    extra: list[str] | None = None,
    caps: tuple[str, ...] = (),
):
    command = docker_command(image, config, driver, budget, extra, caps)
    print("$ " + " ".join(command), flush=True)
    return subprocess.run(command, capture_output=True, text=True, timeout=timeout)


def _markers(completed) -> list[str]:
    return [
        line[len(MARKER):]
        for line in completed.stdout.splitlines()
        if line.startswith(MARKER)
    ]


def _merge_completed(first, second):
    """One marker carrying the union, so run:all_checks_ran sees both passes."""
    first_markers = _markers(first)
    if len(first_markers) != 1:
        return first
    inside = json.loads(first_markers[0])
    second_markers = _markers(second)
    if len(second_markers) == 1:
        inside.update(json.loads(second_markers[0]))
    body = "\n".join(
        line
        for src in (first.stdout, second.stdout)
        for line in src.splitlines()
        if not line.startswith(MARKER)
    )
    return types.SimpleNamespace(
        stdout=body + "\n" + MARKER + json.dumps(inside) + "\n",
        stderr=(first.stderr or "") + "\n" + (second.stderr or ""),
        returncode=0 if first.returncode == 0 and second.returncode == 0 else 1,
    )


def partition_blocking_probe(chunks: tuple[str, ...] | list[str]) -> tuple[str, str]:
    """Pin half is outside the begin/end window; the probe half is inside.

    Each stream is split on its own. Concatenating the a3e log onto the first
    run's log before the split would put the second setup after the first
    window and hide an a3e offender from the pin.
    """
    pin_parts: list[str] = []
    probe_parts: list[str] = []
    for chunk in chunks:
        if BLOCKING_PROBE_BEGIN in chunk:
            pre, rest = chunk.split(BLOCKING_PROBE_BEGIN, 1)
            pin_parts.append(pre)
            if BLOCKING_PROBE_END in rest:
                mid, post = rest.split(BLOCKING_PROBE_END, 1)
                probe_parts.append(mid)
                pin_parts.append(post)
            else:
                probe_parts.append(rest)
        else:
            pin_parts.append(chunk)
    return "\n".join(pin_parts), "\n".join(probe_parts)


def check_blocking_positive_control(checks: Checks, probe_text: str) -> None:
    found = set(BLOCKING_CALL.findall(probe_text))
    checks.check(
        BLOCKING_POSITIVE_CONTROL,
        bool(found),
        (
            f"{len(found)} report(s) inside the probe window: {sorted(found)}"
            if found
            else "lane regex saw nothing inside the probe window; "
            "cannot tell no-blocking-call from cannot-see (#588)"
        ),
    )


def _a4_update_failed_traceback(block: str) -> bool:
    """A4's last phase breaks Tibber with HTTP 500 until the prices have run out;
    UpdateFailed is the designed raise.

    Newer Home Assistant logs that raise with a traceback naming this
    package. That is the coordinator doing its job, not an integration
    crash, and counting it made ``log:no_integration_traceback`` fail
    only on ``stable`` after A4 landed.
    """
    return "UpdateFailed" in block and (
        "_tibber_fetch_failed" in block or "_fetch_tibber_prices" in block
    )


def deprecation_reports(text: str) -> list[str]:
    """The log lines in which Home Assistant reports a deprecation on this package."""
    return [
        line
        for line in text.splitlines()
        if (DEPRECATED_MEMBER in line and PACKAGE_NAME in line)
        or any(m.group(1) == PACKAGE_NAME for m in DEPRECATED_USE.finditer(line))
    ]


def _scan_pin(checks: Checks, text: str) -> None:
    for name, needle in FORBIDDEN.items():
        hits = [line for line in text.splitlines() if needle in line]
        checks.check(
            name,
            not hits,
            f"{len(hits)} line(s)" + (f", first: {hits[0][:200]}" if hits else ""),
        )
    # A core that moved an entity API to new names logs, once per class,
    # every class of this package still defining the old one, then stops
    # reading it at the stated removal (the climate temperatures, 2026.11).
    # A deprecated module name this package imports is logged once per use
    # site, and is gone at its stated removal too. Each line is a WARNING
    # with no traceback, so nothing above sees it.
    hits = deprecation_reports(text)
    checks.check(
        "log:no_deprecated_member",
        not hits,
        f"{len(hits)} line(s)" + (f", first: {hits[0][:200]}" if hits else ""),
    )
    # A blocking-call report is a WARNING that carries a stack, not an
    # exception, so the stack after one belongs to the pin below rather than
    # to this check -- otherwise #525 would read as an integration crash.
    parts = text.split(TRACEBACK_HEAD)
    ours = [
        block
        for before, block in zip(parts, parts[1:])
        if PACKAGE_NAME in "\n".join(block.splitlines()[:40])
        and BLOCKING_REPORT not in before[-2000:]
        and not _a4_update_failed_traceback(block)
    ]
    checks.check(
        "log:no_integration_traceback",
        not ours,
        f"{len(ours)} traceback(s) naming {PACKAGE_NAME}"
        + (f"; first:\n{TRACEBACK_HEAD}{ours[0][:600]}" if ours else ""),
    )
    # The loose anchor's matches are the population the pin is computed over,
    # so a line it claims and `BLOCKING_CALL` cannot parse silently shrinks
    # that population to nothing -- which reads as "no offenders" (#533).
    blamed = {line for line in text.splitlines() if BLOCKING_AT_OURS.search(line)}
    unparsed = sorted(line for line in blamed if not BLOCKING_CALL.search(line))
    checks.check(
        "log:blocking_report_parsed",
        not unparsed,
        f"{len(blamed)} report(s) blame this package, {len(unparsed)} unparsed"
        + (f"; first: {unparsed[0][:300]}" if unparsed else ""),
    )
    found = set(BLOCKING_CALL.findall(text))
    checks.check(
        "log:no_new_blocking_call",
        found <= KNOWN_BLOCKING,
        f"{len(found)} offender(s) seen; "
        f"new: {sorted(found - KNOWN_BLOCKING)}",
    )
    checks.check(
        "log:blocking_pin_not_stale",
        KNOWN_BLOCKING <= found,
        f"{len(KNOWN_BLOCKING)} pinned; "
        f"fixed but still pinned: {sorted(KNOWN_BLOCKING - found)}",
    )


def _scan_streams(checks: Checks, *chunks: str) -> None:
    pin, probe = partition_blocking_probe(chunks)
    _scan_pin(checks, pin)
    check_blocking_positive_control(checks, probe)


def _scan(checks: Checks, text: str) -> None:
    _scan_streams(checks, text)


def _report(
    checks: Checks,
    completed,
    config: Path,
    extra_logs: tuple[str, ...] = (),
) -> int:
    reported = [
        line[len(MARKER):]
        for line in completed.stdout.splitlines()
        if line.startswith(MARKER)
    ]
    checks.check(
        "run:driver_reported",
        len(reported) == 1,
        f"{len(reported)} result markers in the container's output",
    )
    # The container's own check lines, always. Without this a green run says
    # only "ALL 20 checks PASSED" and a reader cannot see WHICH twenty ran --
    # which is the shape of a lane nobody trusts and nobody reads.
    print("--- inside the container ---")
    for line in completed.stdout.splitlines():
        if line[:6] in ("  ok  ", "  FAIL", "  ..  "):
            print(line)
    inside = json.loads(reported[0]) if len(reported) == 1 else {}
    if set(inside) != set(INSIDE_CHECKS):
        missing = sorted(set(INSIDE_CHECKS) - set(inside))
        checks.check("run:exit_status", False, f"checks never ran: {missing}")
    else:
        checks.results.update(inside)
        checks.check(
            "run:exit_status",
            completed.returncode == 0,
            f"the container exited {completed.returncode}",
        )
    log = config / LOG_NAME
    log_text = log.read_text(errors="replace") if log.is_file() else ""
    _scan_streams(
        checks,
        completed.stdout or "",
        completed.stderr or "",
        log_text,
        *extra_logs,
    )
    # Both rosters, by name. A driver that died after two checks already fails
    # above; this is the other half -- a check that stopped being reached, or
    # was renamed, on either side of the container boundary (#533).
    ran = set(checks.results) | {"run:all_checks_ran"}
    want = set(INSIDE_CHECKS) | set(OUTSIDE_CHECKS)
    checks.check(
        "run:all_checks_ran",
        ran == want,
        f"{len(ran)} of {len(want)} ran; missing: {sorted(want - ran)}; "
        f"undeclared: {sorted(ran - want)}",
    )
    failed = checks.failures()
    if failed:
        print("\n--- container output ---")
        print(completed.stdout[-20000:])
        print(completed.stderr[-20000:])
        print(f"\nFAILED: {len(failed)} of {len(checks.results)} checks: {failed}")
        return 1
    print(f"\nALL {len(checks.results)} checks PASSED")
    return 0


def _run_outside(args: argparse.Namespace) -> int:
    checks = Checks()
    # mkdtemp and rmtree(ignore_errors), not TemporaryDirectory: Home Assistant
    # runs as root in the container and leaves root-owned files (blueprints,
    # .storage) in the bind mount that the runner's user cannot remove.
    # `ignore_cleanup_errors=True` does not cover that -- its handler calls
    # _resetperms, whose chmod raises PermissionError outside the ignore path,
    # and the lane reported ALL 20 checks PASSED and then exited 1 (measured,
    # job 101525... of run 34047698688). Cleanup is not a verdict.
    tmp = Path(tempfile.mkdtemp(prefix="nightly-ha-"))
    tmp_default = Path(tempfile.mkdtemp(prefix="nightly-ha-a3e-"))
    tmp_hb = Path(tempfile.mkdtemp(prefix="nightly-ha-hb-"))
    try:
        config, driver = _stage(tmp, thermometers=True)
        config_e, driver_e = _stage(tmp_default, thermometers=False)
        config_h, driver_h = _stage(tmp_hb, two_zone_dhw=True)
        try:
            first = _docker(
                args.image, config, driver, args.plan_budget, args.timeout
            )
            second = _docker(
                args.image, config_e, driver_e, args.plan_budget, args.timeout,
                extra=["--a3e-only"],
            )
            # py-spy reads this process from a child of it: ptrace needs the cap.
            third = _docker(
                args.image, config_h, driver_h, args.plan_budget, args.timeout,
                extra=["--heartbeat-only"], caps=("SYS_PTRACE",),
            )
        except subprocess.TimeoutExpired:
            checks.check("run:driver_reported", False, f"no result after {args.timeout}s")
            return 1
        extra_logs = tuple(
            log.read_text(errors="replace")
            for log in (config_e / LOG_NAME, config_h / LOG_NAME)
            if log.is_file()
        )
        merged = _merge_completed(_merge_completed(first, second), third)
        return _report(checks, merged, config, extra_logs=extra_logs)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
        shutil.rmtree(tmp_default, ignore_errors=True)
        shutil.rmtree(tmp_hb, ignore_errors=True)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--image", default="homeassistant/home-assistant:stable")
    parser.add_argument("--inside", action="store_true", help=argparse.SUPPRESS)
    parser.add_argument("--a3e-only", action="store_true", help=argparse.SUPPRESS)
    parser.add_argument("--heartbeat-only", action="store_true", help=argparse.SUPPRESS)
    parser.add_argument("--plan-budget", type=float, default=240.0)
    parser.add_argument("--timeout", type=float, default=1500.0)
    args = parser.parse_args(argv)
    return _run_inside(args) if args.inside else _run_outside(args)


if __name__ == "__main__":
    sys.exit(main())
