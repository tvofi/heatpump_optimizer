# Review packet #4286
head: b5659c9617636d30d313bd2d27d2d91a0c3892ea
base: 94b29e25578a916950e934e108498efac0b157bb

Start here (fix-review.md). Re-read the live check state before a verdict: the digest is as read at render.

## Gate digest: green
CodeQL id=151384696194 success
arch-score / arch-score id=151434811840 success
budget-raise-gate / budget-raise-gate id=151434744475 success
cancel-superseded id=151434743071 success
codeql id=151434787872 skipped
codeql / Analyze (actions) id=151422590248 success
codeql / Analyze (javascript-typescript) id=151422591220 success
codeql / Analyze (python) id=151422635503 success
gate id=151434743345 success
governance id=151434790200 skipped
governance / env-matrix id=151422591046 success
governance / instrument-self-tests id=151422626392 success
governance / policy-docs id=151422640968 success
governance / record id=151422650152 skipped
governance / wave-script id=151422626843 success
hassfest id=151434744288 skipped
hassfest / hassfest id=151422644827 success
kernel-points id=151434744659 skipped
pr-contract id=151434744317 skipped
pr-contract / pr-contract id=151433124315 success
prelude id=151434777966 success
sweep-self id=151435380476 skipped
tests id=151434744491 skipped
tests / arch-instrument id=151422592059 success
tests / briefs id=151422647303 success
tests / browser id=151422591803 success
tests / ci-ratchet id=151422592408 skipped
tests / claims-autofix id=151422593028 skipped
tests / closure-scope id=151422591214 success
tests / closures id=151422592327 success
tests / closures-autofix id=151422592405 skipped
tests / coverage id=151422591251 success
tests / coverage-ratchet id=151422592463 success
tests / fast (3.14, 1/4) id=151422591107 success
tests / fast (3.14, 2/4) id=151422592116 success
tests / fast (3.14, 3/4) id=151422592219 success
tests / fast (3.14, 4/4) id=151422591931 success
tests / graders-head-copy id=151422592488 success
tests / lane-proofs id=151422592636 success
tests / mutation id=151422632001 success
tests / mutation-autofix id=151422592461 skipped
tests / mutation-pins id=151422591102 skipped
tests / nightly-ha id=151422592331 skipped
tests / nightly-status id=151422633147 success
tests / replay id=151422589896 success
tests / typing id=151422591066 success
validate id=151434743695 skipped
validate / validate-hacs id=151422629002 success

## Refusals
none

## Advisories
none

## carry_audit at the head
CARRY-AUDIT: 0 finding item(s): 0 routed, 0 unrouted, 0 bad destination(s)

## figure_lint at the head
ok         python3 tests/closure.py select --diff $(git merge-base origin/main HEAD)
             `tests/closure.py` is in the tree at this head
  ok         python3 tests/structure.py
             `tests/structure.py` is in the tree at this head
  ok         python3 tools/audit/archscore/score.py --diff dc0facbae7 HEAD
             `tools/audit/archscore/score.py` is in the tree at this head

FIGURES: 3 resolved, 0 not verified, 0 refused

## Finder's harness: none named
### at the base
not run
### at the head
not run

## Mutation-ledger diff
diff --git a/tests/mutation_ledger/killed_by/debugger.py/_unread.RETURN_DEL.68bfde50.json b/tests/mutation_ledger/killed_by/debugger.py/_unread.RETURN_DEL.68bfde50.json
new file mode 100644
index 0000000000..abae1d2e4d
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/debugger.py/_unread.RETURN_DEL.68bfde50.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/debugger.py:_unread RETURN_DEL 68bfde50",
+  "killed_by": "tests/debug_collect.py",
+  "old": "    return f\"the recorder could not be read: {type(err).__name__}\"",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/debug_collect.py from rc=0 failed=0 to rc=1 failed=2."
+}


## Review scope: full (first round: no --reviewed-head)

## Three-dot diff
diff --git a/.claude/workflows/audit-find.js b/.claude/workflows/audit-find.js
index 84da3c3245..beb811c93b 100644
--- a/.claude/workflows/audit-find.js
+++ b/.claude/workflows/audit-find.js
@@ -554,7 +554,7 @@ Return JSON {quiet_path, d3_confirmed: [{mutant, finding_id, survived, killed_by
 const provisional = accepted.filter((f) => f.provisional || ['cpu', 'wall'].includes(f.evidence?.cpu_or_wall)).map((f) => f.id)
 const intake = await agent(
   `You are the intake step of audit round ${round}. You register findings; you do not merge, cluster or deduplicate them -- that is the judge's first step, measured there. Every finding below gets its own row.${defer.length ? ` This is BATCH 1 of round ${round}: seats ${defer.join(', ')} have not reported and are deferred to a catch-up batch by tvofi's decision of 2026-09-26; list them in the dimension status table as "deferred (catch-up)", and note that the catch-up batch adds their rows and updates their dimensions' rotation entries.` : ''}${judgeFlags ? ` Add a "Judge flags" subsection to the register section with exactly this text: ${JSON.stringify(judgeFlags)}.` : ''}
-1. Validate every accepted finding's JSON against dev/audit/config/finding.schema.json in ${repo} (pip install jsonschema into a venv if needed); one that fails is moved to rejected-at-intake with the validator's message. Already rejected by the driver, with reasons: ${JSON.stringify(rejected)}.
+1. Validate every accepted finding's JSON against dev/audit/config/finding.schema.json in ${repo} with a jsonschema module the environment already has -- never install one by name, which fetches it unpinned; where none is importable, note that in the register section and let the driver's own rejections, from the return schema every finder replied under, stand as the validation; one that fails is moved to rejected-at-intake with the validator's message. Already rejected by the driver, with reasons: ${JSON.stringify(rejected)}.
 2. Write the Round ${round} "Findings register" section of dev/programme/register/audit-2026-09.md in ${repo}, on a branch handoff/audit-r${round}-register created from origin/main in a worktree of your own: the dimension status table (seats reported, findings accepted, rejected at intake), one table per dimension with id, scope, step, severity, class_guess, title, status=reported, provisional (${JSON.stringify(provisional)} are provisional until the judge's batch re-run), a leads table (raised by, owner seat, file, symbol, converted to / closed because), and ${quiet ? `D3's confirmations from ${quiet.quiet_path}: ${JSON.stringify(quiet.d3_confirmed)} -- a D3 finding is registered only if its mutant survived the full gate, otherwise it is rejected at intake with the killing checks` : 'no D3 confirmations (no D3 seat reported)'}.
 3. Copy ${ROUND_DIR}/ into that branch: from ${from ? `the handoff/audit-r${round}-find-<box> branches` : `${prep.exportDir} and the seat worktrees ${JSON.stringify(prep.worktrees)}`}, plus the leads seat's harnesses${quiet ? ` and ${quiet.quiet_path}` : ''}. Set dev/audit/config/rotation.json's rounds["${round}"] for each dimension to exactly ${JSON.stringify(ledgerRound)} (keys sorted, two-space indent, trailing newline); the yield per step is added by the verification pass. Commit and push (git push -u origin HEAD:handoff/audit-r${round}-register).
 The accepted findings: ${JSON.stringify(accepted.map((f) => ({ id: f.id, seat: f.seat, scope: f.scope, step: f.step, severity: f.severity, class_guess: f.class_guess, title: f.title, from_lead: !!f.from_lead })))}; the reports: ${JSON.stringify(Object.fromEntries(REPORTED.map((id) => [id, reports[id].report_path])))}.
diff --git a/custom_components/heatpump_optimizer/const.py b/custom_components/heatpump_optimizer/const.py
index 11f84d3d59..a8db985a28 100644
--- a/custom_components/heatpump_optimizer/const.py
+++ b/custom_components/heatpump_optimizer/const.py
@@ -7,11 +7,11 @@ from numbers import Real
 from typing import Any, Final, NamedTuple, overload
 
 DOMAIN: Final = "heatpump_optimizer"
-#: Entity ids that name a person or a household calendar, anywhere in a
-#: string: the away presence and holiday calendar options hold them, and an
-#: input problem's message repeats the id it is about. Diagnostics redacts
-#: them (R9-UX-7, #1795), so the debug bundle's replay half carries none (#2271).
-PRIVATE_ENTITY_ID: Final = re.compile(r"\b(?:person|calendar)\.[a-z0-9_]+")
+#: Entity ids that name a household member (a person, or a device_tracker,
+#: which away.py reads as one) or a household calendar, anywhere in a string:
+#: the away presence and holiday options hold them, and an input problem echoes
+#: them. Diagnostics redacts them (R9-UX-7, #1795), the replay half too (#2271).
+PRIVATE_ENTITY_ID: Final = re.compile(r"\b(?:person|device_tracker|calendar)\.[a-z0-9_]+")
 # The platforms that set entities up, mirrored from ``PLATFORM_LIST`` in
 # __init__.py. Diagnostics is not one: it is discovered from diagnostics.py.
 PLATFORMS: Final = [
diff --git a/custom_components/heatpump_optimizer/debugger.py b/custom_components/heatpump_optimizer/debugger.py
index fbf607c6c1..3c1b2d7741 100644
--- a/custom_components/heatpump_optimizer/debugger.py
+++ b/custom_components/heatpump_optimizer/debugger.py
@@ -23,13 +23,14 @@ The bundle's replay half (#2271) is an ``hpo-replay/1`` document built at
 download time: the collection's own window, at most ``REPLAY_SPAN``, read
 through the recorder's history API in the recorder's executor, through the one
 allowlist and sanitiser ``tools/replay/export.py`` uses (``replay_doc``). A
-person or calendar entity is left out of it, as diagnostics redacts their ids.
+household member's or calendar entity is left out of it, as diagnostics redacts
+their ids (``PRIVATE_ENTITY_ID``).
 A window too large for the inline cap gives way to the newest shorter one that
 fits (``REPLAY_SPANS``); the manifest says which ran, or why there is none.
 
 The minute trace (R10-DRAW-MAP-EVIDENCE part F) is what the replay half cannot
-carry for a whole week: once a minute, each input the entry maps (person and
-calendar left out) and, where the arbiter publishes one, its pass record, one
+carry for a whole week: once a minute, each input the entry maps (household
+members and calendars left out) and, where the arbiter publishes one, its pass record, one
 text column per config key per day, an empty cell when unchanged. A number
 leaves at two decimals, the replay half's coordinate precision; text only from
 an on/off or selector entity, and only as ``replay_doc.text_ok`` passes it. It
@@ -252,8 +253,8 @@ def _parsed(text: str) -> Any:
 # -- the minute trace (part F): one column per config key, one block per day --
 def trace_columns(config: Mapping[str, Any]) -> dict[str, str]:
     """Column key -> entity id for every value of ``config`` spelled as an entity id:
-    its config key, ``key[i]`` inside a list, ``key/sub`` inside a mapping. A person
-    or a calendar is never one (``_public``), so no column reads either."""
+    its config key, ``key[i]`` inside a list, ``key/sub`` inside a mapping. A household
+    member or a calendar is never one (``_public``), so no column reads either."""
     out: dict[str, str] = {}
 
     def walk(node: Any, key: str) -> None:
@@ -585,7 +586,7 @@ def replay_window(started_at: datetime | None, now: datetime) -> tuple[datetime,
 
 
 def _public(node: Any) -> Any:
-    """``node`` with every value naming a person or a calendar, and every location
+    """``node`` with every value naming a household member or a calendar, and every location
     key (``LOCATION_KEYS``), dropped, at any depth."""
     if isinstance(node, str):
         return None if PRIVATE_ENTITY_ID.search(node) else node
@@ -604,8 +605,8 @@ def registry_rows(registry: Any) -> list[dict[str, Any]]:
 
 
 def replay_entities(entry: dict[str, Any], registry: list[dict[str, Any]]) -> dict[str, Any]:
-    """What the replay half reads for ``entry``: its configuration with no person or
-    calendar in it, the inputs that names, what it publishes, and the Tibber price
+    """What the replay half reads for ``entry``: its configuration with no household
+    member or calendar in it, the inputs that names, what it publishes, and the Tibber price
     sensors to choose from when it fetches its own prices."""
     data, options = _public(entry["data"]), _public(entry["options"])
     config = {**data, **options}
@@ -661,6 +662,12 @@ def replay_document(
 _OVER_CAP = "over the inline cap at every window tried"
 
 
+def _unread(err: Exception) -> str:
+    """Why the replay half is missing, by the error's class alone: its text can
+    carry the entity ids the recorder was asked for, which the bundle masks."""
+    return f"the recorder could not be read: {type(err).__name__}"
+
+
 def _fits(bundle: dict[str, Any], limit: int) -> bool:
     return download_bytes(bundle) + DOWNLOAD_HEADROOM_BYTES <= limit
 
@@ -964,7 +971,7 @@ class DebugCollector:
             except replay_doc.Refused as err:
                 bundle["manifest"]["replay"] = str(err)
             except Exception as err:  # noqa: BLE001 - diagnostics never breaks
-                bundle["manifest"]["replay"] = f"the recorder could not be read: {err!r}"
+                bundle["manifest"]["replay"] = _unread(err)
         return bundle
 
     async def _async_history(
@@ -988,7 +995,7 @@ class DebugCollector:
                 include_start_time_state=True, significant_changes_only=False,
             )) if entity_ids else {}
         except Exception as err:  # noqa: BLE001 - diagnostics never breaks
-            return None, f"the recorder could not be read: {err!r}"
+            return None, _unread(err)
         build = partial(replay_document, wants, registry, history,
                         time_zone=self._hass.config.time_zone, schema=instance.schema_version,
                         conf=replay_doc.conf_keys(vars(const)))
diff --git a/custom_components/heatpump_optimizer/diagnostics.py b/custom_components/heatpump_optimizer/diagnostics.py
index 539845d88a..ce82e25bea 100644
--- a/custom_components/heatpump_optimizer/diagnostics.py
+++ b/custom_components/heatpump_optimizer/diagnostics.py
@@ -38,9 +38,9 @@ setup one.
 R9-UX-7 (#1795) adds what the published payload says about the last cycle:
 the last diagnosis, the input states, a plan summary (counts and totals, no
 per-step series) and the learning view. Two kinds of entity id are an
-exception to "ids are kept": a ``person.*`` id names a member of the
-household and a ``calendar.*`` id a family calendar, and the away and
-holiday options hold them. They are redacted wherever they appear, inside a
+exception to "ids are kept": a ``person.*`` or ``device_tracker.*`` id names
+a member of the household and a ``calendar.*`` id a family calendar, and the
+away and holiday options hold them (``PRIVATE_ENTITY_ID``). They are redacted wherever they appear, inside a
 message string too, because an input problem echoes the id it is about.
 
 R10-DIAG-REDACT: a keyed pass removes a value only under its key, and D15's
@@ -80,7 +80,10 @@ from homeassistant.util import dt as dt_util
 from . import heat_curve
 from . import accuracy, boost, debugger, draw_range, early_cutoff, fault_hold, fault_log, flow_anchor, frost_hold
 from . import pump_arbiter, replay_doc, room_record
-from .const import CONF_COP_SCALE, CONF_TIBBER_TOKEN, DOMAIN, LOCATION_KEYS, PRIVATE_ENTITY_ID
+from .const import (
+    CONF_AWAY_PRESENCE_ENTITY, CONF_AWAY_RETURN_ENTITY, CONF_COP_SCALE, CONF_HOLIDAY_CALENDAR_ENTITY,
+    CONF_TIBBER_TOKEN, DOMAIN, LOCATION_KEYS, PRIVATE_ENTITY_ID,
+)
 from .drift import stored_age_seconds
 from .inputs import OUTRANKS_STALE, describe_problem, health_summary
 from .thermal_model import probe_install
@@ -94,14 +97,23 @@ from .payload import LearningView
 
 _LOGGER = logging.getLogger(__name__)
 
+#: The options holding the household's away entities. The presence picker admits
+#: a binary_sensor, which away.py reads by a presence device class or as a generic
+#: away toggle, and either can follow one person. PRIVATE_ENTITY_ID keys on the
+#: domain and keeps every other binary_sensor, so these go by key. The keyed
+#: passes then remove each value wherever else it appears.
+AWAY_ENTITY_KEYS = frozenset({
+    CONF_AWAY_PRESENCE_ENTITY, CONF_AWAY_RETURN_ENTITY, CONF_HOLIDAY_CALENDAR_ENTITY})
+
 #: Keys whose values never leave the instance, at any depth: the Tibber
 #: credential, the location (``LOCATION_KEYS``), and the entry name, which is
 #: free text the user typed and
 #: which nothing outside the config flow's entry title reads. Redacting
 #: ``name`` at any depth is deliberate even though it is a common key --
 #: blanking an internal label a future summary adds is a far cheaper failure
-#: than publishing a household name, and a privacy control fails safe.
-TO_REDACT = {CONF_TIBBER_TOKEN, CONF_NAME, *LOCATION_KEYS}
+#: than publishing a household name, and a privacy control fails safe. The away
+#: options' entities go by key whatever their domain (``AWAY_ENTITY_KEYS``).
+TO_REDACT = {CONF_TIBBER_TOKEN, CONF_NAME, *LOCATION_KEYS, *AWAY_ENTITY_KEYS}
 
 #: The input watchdog's published keys (the coordinator's input health view).
 INPUT_KEYS = (
@@ -118,7 +130,7 @@ INPUT_KEYS = (
 
 
 def _without_private_ids(value: Any) -> Any:
-    """``value`` with every person and calendar entity id redacted, at any depth."""
+    """``value`` with every ``PRIVATE_ENTITY_ID`` entity id redacted, at any depth."""
     if isinstance(value, str):
         return PRIVATE_ENTITY_ID.sub(REDACTED, value)
     if isinstance(value, Mapping):
diff --git a/custom_components/heatpump_optimizer/open_meteo.py b/custom_components/heatpump_optimizer/open_meteo.py
index f5367e05a1..15ed49b510 100644
--- a/custom_components/heatpump_optimizer/open_meteo.py
+++ b/custom_components/heatpump_optimizer/open_meteo.py
@@ -53,6 +53,7 @@ from .const import (
     OPEN_METEO_TIMEOUT_SECONDS,
 )
 from .drift import utc_instant
+from .replay_doc import MAX_COORDINATE_DECIMALS
 
 _LOGGER = logging.getLogger(__name__)
 
@@ -422,6 +423,14 @@ class OpenMeteoSolar:
             return None
         return data
 
+    def _point(self) -> dict[str, str]:
+        """The coordinate a request sends, at ``MAX_COORDINATE_DECIMALS`` places:
+        the ceiling for a coordinate leaving the install. That is within about
+        half a kilometre of the point, on grids kilometres wide; a further place
+        locates the home more closely than a forecast needs."""
+        return {"latitude": f"{self.latitude:.{MAX_COORDINATE_DECIMALS}f}",
+                "longitude": f"{self.longitude:.{MAX_COORDINATE_DECIMALS}f}"}
+
     async def _fetch_forecast(
         self, session: aiohttp.ClientSession
     ) -> IrradianceSeries:
@@ -430,8 +439,7 @@ class OpenMeteoSolar:
             session,
             OPEN_METEO_FORECAST_URL,
             {
-                "latitude": f"{self.latitude:.6f}",
-                "longitude": f"{self.longitude:.6f}",
+                **self._point(),
                 "minutely_15": _VARIABLE,
                 "hourly": ",".join(
                     (_VARIABLE, _VARIABLE_HUMIDITY, _VARIABLE_SNOWFALL)
@@ -479,8 +487,7 @@ class OpenMeteoSolar:
             session,
             OPEN_METEO_SATELLITE_URL,
             {
-                "latitude": f"{self.latitude:.6f}",
-                "longitude": f"{self.longitude:.6f}",
+                **self._point(),
                 "hourly": _VARIABLE,
                 "models": OPEN_METEO_SATELLITE_MODEL,
                 "timezone": "UTC",
diff --git a/custom_components/heatpump_optimizer/replay_doc.py b/custom_components/heatpump_optimizer/replay_doc.py
index 0509269a65..fed61c719f 100644
--- a/custom_components/heatpump_optimizer/replay_doc.py
+++ b/custom_components/heatpump_optimizer/replay_doc.py
@@ -159,7 +159,10 @@ def choose_price_entity(
     A candidate must also have a numeric state in force during the window
     (``recorded(entity_id)``). The entry's own ``price_entity``, when it names
     one of them, decides between homes; otherwise exactly one must remain,
-    and anything else is refused with the candidates listed.
+    and anything else is refused by count. The refusal names no id, as every
+    refusal here: the debug bundle carries its text, and a Tibber price
+    sensor's id is derived from the home's address. The export names them on
+    its own terminal.
     """
     candidates = tibber_price_candidates(registry)
     live = [c for c in candidates if recorded(c)]
@@ -168,13 +171,10 @@ def choose_price_entity(
         return chosen
     if len(live) == 1:
         return live[0]
-    listed = ", ".join(
-        f"{c}{'' if c in live else ' (no numeric state in the window)'}"
-        for c in candidates) or "none"
     raise Refused(
         f"the Tibber price source needs a recorded price sensor; found "
         f"{len(live)} usable of {len(candidates)} Tibber price sensor(s) in the "
-        f"registry: {listed}. Pass --price-entity SENSOR"
+        f"registry. Pass --price-entity SENSOR"
     )
 
 
diff --git a/tests/closures.json b/tests/closures.json
index b785afa6fe..4cb2e42941 100644
--- a/tests/closures.json
+++ b/tests/closures.json
@@ -628,6 +628,7 @@
    "custom_components/heatpump_optimizer/pv.py",
    "custom_components/heatpump_optimizer/quiet_windows.py",
    "custom_components/heatpump_optimizer/repairs.py",
+   "custom_components/heatpump_optimizer/replay_doc.py",
    "custom_components/heatpump_optimizer/room_history.py",
    "custom_components/heatpump_optimizer/room_record.py",
    "custom_components/heatpump_optimizer/rooms.py",
@@ -903,6 +904,7 @@
    "custom_components/heatpump_optimizer/pv.py",
    "custom_components/heatpump_optimizer/quiet_windows.py",
    "custom_components/heatpump_optimizer/repairs.py",
+   "custom_components/heatpump_optimizer/replay_doc.py",
    "custom_components/heatpump_optimizer/room_history.py",
    "custom_components/heatpump_optimizer/room_record.py",
    "custom_components/heatpump_optimizer/rooms.py",
@@ -1053,6 +1055,7 @@
    "custom_components/heatpump_optimizer/pv.py",
    "custom_components/heatpump_optimizer/quiet_windows.py",
    "custom_components/heatpump_optimizer/repairs.py",
+   "custom_components/heatpump_optimizer/replay_doc.py",
    "custom_components/heatpump_optimizer/room_history.py",
    "custom_components/heatpump_optimizer/room_record.py",
    "custom_components/heatpump_optimizer/rooms.py",
@@ -1372,6 +1375,7 @@
    "custom_components/heatpump_optimizer/pump_signals.py",
    "custom_components/heatpump_optimizer/pv.py",
    "custom_components/heatpump_optimizer/quiet_windows.py",
+   "custom_components/heatpump_optimizer/replay_doc.py",
    "custom_components/heatpump_optimizer/room_history.py",
    "custom_components/heatpump_optimizer/room_record.py",
    "custom_components/heatpump_optimizer/rooms.py",
@@ -3437,6 +3441,7 @@
    "custom_components/heatpump_optimizer/pump_signals.py",
    "custom_components/heatpump_optimizer/pv.py",
    "custom_components/heatpump_optimizer/quiet_windows.py",
+   "custom_components/heatpump_optimizer/replay_doc.py",
    "custom_components/heatpump_optimizer/room_history.py",
    "custom_components/heatpump_optimizer/room_record.py",
    "custom_components/heatpump_optimizer/rooms.py",
@@ -3565,6 +3570,7 @@
    "custom_components/heatpump_optimizer/pump_signals.py",
    "custom_components/heatpump_optimizer/pv.py",
    "custom_components/heatpump_optimizer/quiet_windows.py",
+   "custom_components/heatpump_optimizer/replay_doc.py",
    "custom_components/heatpump_optimizer/room_history.py",
    "custom_components/heatpump_optimizer/room_record.py",
    "custom_components/heatpump_optimizer/rooms.py",
@@ -4594,6 +4600,7 @@
    "custom_components/heatpump_optimizer/pv.py",
    "custom_components/heatpump_optimizer/quiet_windows.py",
    "custom_components/heatpump_optimizer/repairs.py",
+   "custom_components/heatpump_optimizer/replay_doc.py",
    "custom_components/heatpump_optimizer/room_history.py",
    "custom_components/heatpump_optimizer/room_record.py",
    "custom_components/heatpump_optimizer/rooms.py",
@@ -5315,6 +5322,7 @@
    "custom_components/heatpump_optimizer/const.py",
    "custom_components/heatpump_optimizer/drift.py",
    "custom_components/heatpump_optimizer/open_meteo.py",
+   "custom_components/heatpump_optimizer/replay_doc.py",
    "tests/open_meteo.py"
   ],
   "tests/optimality.py": [
@@ -5452,6 +5460,7 @@
    "custom_components/heatpump_optimizer/pv.py",
    "custom_components/heatpump_optimizer/quiet_windows.py",
    "custom_components/heatpump_optimizer/repairs.py",
+   "custom_components/heatpump_optimizer/replay_doc.py",
    "custom_components/heatpump_optimizer/room_history.py",
    "custom_components/heatpump_optimizer/room_record.py",
    "custom_components/heatpump_optimizer/rooms.py",
@@ -5585,6 +5594,7 @@
    "custom_components/heatpump_optimizer/pv.py",
    "custom_components/heatpump_optimizer/quiet_windows.py",
    "custom_components/heatpump_optimizer/repairs.py",
+   "custom_components/heatpump_optimizer/replay_doc.py",
    "custom_components/heatpump_optimizer/room_history.py",
    "custom_components/heatpump_optimizer/room_record.py",
    "custom_components/heatpump_optimizer/rooms.py",
@@ -6078,6 +6088,7 @@
    "custom_components/heatpump_optimizer/pv.py",
    "custom_components/heatpump_optimizer/quiet_windows.py",
    "custom_components/heatpump_optimizer/repairs.py",
+   "custom_components/heatpump_optimizer/replay_doc.py",
    "custom_components/heatpump_optimizer/room_history.py",
    "custom_components/heatpump_optimizer/room_record.py",
    "custom_components/heatpump_optimizer/rooms.py",
@@ -8001,7 +8012,7 @@
   },
   "tests/cycle_lane.py": {
    "rc": 0,
-   "seconds": 64.3
+   "seconds": 239.4
   },
   "tests/debug_collect.py": {
    "rc": 0,
@@ -8041,7 +8052,7 @@
   },
   "tests/features_cycle.py": {
    "rc": 0,
-   "seconds": 1.6
+   "seconds": 4.5
   },
   "tests/features_inputs.py": {
    "rc": 0,
@@ -8097,7 +8108,7 @@
   },
   "tests/open_meteo.py": {
    "rc": 0,
-   "seconds": 0.3
+   "seconds": 1.0
   },
   "tests/optimality.py": {
    "rc": 0,
@@ -8105,11 +8116,11 @@
   },
   "tests/plan_view.py": {
    "rc": 0,
-   "seconds": 1.1
+   "seconds": 5.4
   },
   "tests/solar_alignment.py": {
    "rc": 0,
-   "seconds": 1.2
+   "seconds": 4.2
   },
   "tests/stress.py": {
    "rc": 0,
@@ -8129,7 +8140,7 @@
   },
   "tests/wood_advisor.py": {
    "rc": 0,
-   "seconds": 1.4
+   "seconds": 4.1
   }
  }
 }
diff --git a/tests/config_flow_steps.py b/tests/config_flow_steps.py
index 7b895951ca..d2c93e7ace 100644
--- a/tests/config_flow_steps.py
+++ b/tests/config_flow_steps.py
@@ -9897,7 +9897,10 @@ async def options_settings_text_layout():
 async def options_settings_index_optional_slots():
     """Every optional entity slot, absent and mapped, on the base install:
     a slot its page shows is listed both ways (empty / its entity id), one
-    its page hides is listed neither way; none is dropped or invented."""
+    its page hides is listed neither way; none is dropped or invented. An away
+    option's entity prints redacted, as Download diagnostics prints it."""
+    from heatpump_optimizer.diagnostics import AWAY_ENTITY_KEYS, REDACTED
+
     R.section("options: every optional entity slot, absent and mapped (#4244, D12)")
     slots = config_flow.HeatPumpOptimizerOptionsFlow._OPTIONAL_ENTITY_KEYS
     wrong = {}
@@ -9913,8 +9916,8 @@ async def options_settings_index_optional_slots():
             values = [s.value for s in index_of(flow) if s.key == key]
             rows[arm] = (key in shown, key in lines, values)
         want_absent = (rows["absent"][0], rows["absent"][0], [""] if rows["absent"][0] else [])
-        want_mapped = (rows["mapped"][0], rows["mapped"][0],
-                       [f"sensor.probe_{key}"] if rows["mapped"][0] else [])
+        printed = REDACTED if key in AWAY_ENTITY_KEYS else f"sensor.probe_{key}"
+        want_mapped = (rows["mapped"][0], rows["mapped"][0], [printed] if rows["mapped"][0] else [])
         if rows["absent"] != want_absent or rows["mapped"] != want_mapped:
             wrong[key] = rows
     check("opt_all_settings", "happy",
diff --git a/tests/debug_collect.py b/tests/debug_collect.py
index 97e7f53eea..d342598293 100644
--- a/tests/debug_collect.py
+++ b/tests/debug_collect.py
@@ -1095,6 +1095,24 @@ R.check(
     and _check_download(street_replay) == [],
     str(street["debug"]["manifest"].get("replay")),
 )
+# The away option's entity, whatever its domain, leaves no copy of its id. The
+# presence picker admits a binary_sensor, which away.py reads either by a
+# presence/occupancy device class or as a generic away toggle, and either can
+# follow one person. PRIVATE_ENTITY_ID keys on the domain and keeps every
+# other binary_sensor. A binary_sensor under another option (the wood furnace's
+# heat input) is the over-redaction control: it still reaches the download.
+_AWAY_TOGGLE, _WOOD_ON = "binary_sensor.annas_phone_home", "binary_sensor.wood_burner_on"
+_away_kw = {"plant_entry": {"away_presence_entity": _AWAY_TOGGLE,
+                            "external_heat_entity": _WOOD_ON}}
+_away_dl = asyncio.run(_replay_download(**_away_kw))
+_away_blob = json.dumps(_away_dl, default=str)
+R.check(
+    "a binary_sensor chosen as the away toggle leaves the download redacted wherever it sat, "
+    "while another option's binary_sensor survives",
+    _AWAY_TOGGLE not in _away_blob and _WOOD_ON in _away_blob
+    and _away_dl["config"]["away_presence_entity"] == diagnostics_mod.REDACTED,
+    f"download={_AWAY_TOGGLE in _away_blob} control={_WOOD_ON in _away_blob}",
+)
 no_price = asyncio.run(_replay_download(price_source="tibber"))
 R.check(
     "with the Tibber source and no price sensor the replay half is refused as the export "
@@ -1412,14 +1430,15 @@ except replay_doc.Refused as err:
     _none_chosen = err
 R.check(
     "with two live Tibber homes the entry's own price_entity decides, and without one "
-    "the choice is refused with both candidates listed",
+    "the choice is refused by count, naming neither candidate (the bundle carries the "
+    "text; tests/replay.py pins the export's exit listing both)",
     replay_doc.choose_price_entity({"price_entity": "sensor.price_home2"}, _homes,
                                    lambda e: True) == "sensor.price_home2"
     and replay_doc.choose_price_entity({"price_entity": "sensor.price_home2"}, _homes,
                                        lambda e: e.endswith("home1")) == "sensor.price_home1"
     and isinstance(_none_chosen, replay_doc.Refused)
     and "found 2 usable of 2" in str(_none_chosen)
-    and "sensor.price_home1, sensor.price_home2" in str(_none_chosen),
+    and "price_home" not in str(_none_chosen),
     repr(_none_chosen),
 )
 
@@ -2778,7 +2797,7 @@ R.check(
 
 
 def _boom_doc(*_a, **_k):
-    raise RuntimeError("history broke")
+    raise RuntimeError("history broke reading sensor.price_home1")
 
 
 _saved_doc = debugger.replay_document
@@ -2798,12 +2817,31 @@ async def _no_entry():
 
 
 _bare = asyncio.run(_no_entry())
+
+
+def _boom_history(*_a, **_k):
+    raise RuntimeError("query failed for sensor.price_home1")
+
+
+_saved_history = debugger.recorder_history.get_significant_states
+debugger.recorder_history.get_significant_states = _boom_history
+try:
+    _unqueried = asyncio.run(_replay_download(raw=True))
+finally:
+    debugger.recorder_history.get_significant_states = _saved_history
+R.check(
+    "a recorder history query that fails leaves the manifest saying the recorder could not "
+    "be read, by the error's class and not its text (which named an id)",
+    _unqueried["replay"] is None
+    and _unqueried["manifest"]["replay"] == "the recorder could not be read: RuntimeError",
+    str(_unqueried["manifest"].get("replay")),
+)
 R.check(
     "a replay half that fails to build leaves the manifest saying the recorder could not "
-    "be read and the bundle fitted without it; with no entry the bundle is not fitted "
-    "and has no replay half",
+    "be read, by the error's class and not its text (which named an id), and the bundle "
+    "fitted without it; with no entry the bundle is not fitted and has no replay half",
     _broke["replay"] is None
-    and _broke["manifest"]["replay"] == "the recorder could not be read: RuntimeError('history broke')"
+    and _broke["manifest"]["replay"] == "the recorder could not be read: RuntimeError"
     and _bare["replay"] is None and _bare["manifest"]["replay"] is None
     and _bare["manifest"]["dropped"] == [],
     f"{_broke['manifest'].get('replay')} {_bare['manifest'].get('replay')}",
diff --git a/tests/dst_checks.py b/tests/dst_checks.py
index 13c21b5b57..8b1791635b 100644
--- a/tests/dst_checks.py
+++ b/tests/dst_checks.py
@@ -2375,7 +2375,7 @@ def _imports_of(name):
     return sibs, ext
 
 
-_loaded = ("const", "drift", "open_meteo")
+_loaded = ("const", "drift", "replay_doc", "open_meteo")
 _loader_sibs = set().union(*(_imports_of(m)[0] for m in _loaded))
 _loader_ext = set().union(*(_imports_of(m)[1] for m in _loaded))
 R.check(
diff --git a/tests/entities.py b/tests/entities.py
index 5113890ea4..6e8008424d 100644
--- a/tests/entities.py
+++ b/tests/entities.py
@@ -28592,19 +28592,21 @@ R.check(
 #
 # The download adds the last diagnosis, the input states, a plan summary and
 # the published learning view. The away presence and holiday calendar ids
-# name people and a family calendar, so they leave the instance redacted
-# wherever they sit: in the entry, or echoed in an input problem. The
-# controls: an ordinary sensor id survives in the same lists, and the plan
-# summary carries no per-step series.
+# name people, a person's phone and a family calendar, so they leave the
+# instance redacted wherever they sit: in the entry, or echoed in an input
+# problem. The controls: an ordinary sensor id survives in the same lists, and
+# the plan summary carries no per-step series.
 _UX7_PERSON = "person.anna_lindqvist"
 _UX7_RETURN = "person.erik_lindqvist"
 _UX7_CAL = "calendar.familjen_lindqvist"
+_UX7_TRACKER = "device_tracker.annas_telefon"
 _ux7_data = {
     **_DIAG_DATA,
     const.CONF_AWAY_PRESENCE_ENTITY: _UX7_PERSON,
     const.CONF_HOLIDAY_CALENDAR_ENTITY: _UX7_CAL,
 }
-_ux7_options = {**_DIAG_OPTIONS, const.CONF_AWAY_RETURN_ENTITY: _UX7_RETURN}
+_ux7_options = {**_DIAG_OPTIONS, const.CONF_AWAY_RETURN_ENTITY: _UX7_RETURN,
+                const.CONF_AWAY_PRESENCE_ENTITY: _UX7_TRACKER}
 _ux7_entry = FakeEntry(data=dict(_ux7_data), options=dict(_ux7_options))
 _ux7_entry.runtime_data = integration.HeatPumpOptimizerCoordinator(
     FakeHass(), FakeEntry(data=dict(_ux7_data), options=dict(_ux7_options))
@@ -28620,6 +28622,7 @@ _ux7_entry.runtime_data.data = {
     "problem_inputs": ["sensor.indoor", _UX7_PERSON],
     "problem_messages": [
         *DATA["problem_messages"], f"{_UX7_PERSON}: unavailable",
+        f"{_UX7_TRACKER}: unavailable",
     ],
     "space_plan": {
         "forecast": [dict(_UX7_STEP) for _ in range(4)],
@@ -28658,15 +28661,43 @@ R.check(
     and _diag_at(_ux7_diag, "plan", "mode") == "auto",
     f"plan={_diag_at(_ux7_diag, 'plan')!r}",
 )
-_ux7_leaks = [i for i in (_UX7_PERSON, _UX7_RETURN, _UX7_CAL) if i in _ux7_blob]
+_ux7_leaks = [i for i in (_UX7_PERSON, _UX7_RETURN, _UX7_CAL, _UX7_TRACKER) if i in _ux7_blob]
 R.check(
-    "UX-7: no person or calendar id leaves the instance, from the entry or an input problem",
+    "UX-7: no person, device tracker or calendar id leaves the instance, from the entry "
+    "or an input problem",
     not _ux7_leaks
     and _diag_at(_ux7_diag, "config", const.CONF_AWAY_PRESENCE_ENTITY) == _HA_REDACTED
     and _diag_at(_ux7_diag, "config", const.CONF_HOLIDAY_CALENDAR_ENTITY)
     == _HA_REDACTED,
     f"leaked: {_ux7_leaks!r}",
 )
+# The rule is keyed on the domain, so a picker that admits a domain it does
+# not cover publishes that id. The domains are the ones whose entity follows one person
+# (``away.interpret_presence`` reads person and device_tracker alike) or is a
+# calendar. A binary_sensor the same picker admits, read by a presence device
+# class or as a generic away toggle, can follow one person too. The domain
+# rule would drop every binary_sensor id and trace column, so the away options
+# are redacted by key instead (``diagnostics.AWAY_ENTITY_KEYS``). The census refuses when it no longer finds a picker for each
+# domain, so a reader that stopped seeing the selectors cannot pass it empty.
+_HH_DOMAINS = ("person", "device_tracker", "calendar")
+_hh_pickers = [
+    (row.key, domain)
+    for row in config_flow._OPTION_FIELDS
+    if isinstance(row.widget, config_flow.selector.EntitySelector)
+    for entity_filter in row.widget.config.get("filter") or []
+    for domain in entity_filter.get("domain") or []
+    if domain in _HH_DOMAINS
+]
+_hh_uncovered = [(key, domain) for key, domain in _hh_pickers
+                 if not const.PRIVATE_ENTITY_ID.fullmatch(f"{domain}.someone")]
+_hh_unkeyed = sorted({key for key, _ in _hh_pickers} - _diag_mod.AWAY_ENTITY_KEYS)
+R.check(
+    "every option picker admitting a person, device tracker or calendar is covered by "
+    "PRIVATE_ENTITY_ID, and its key is redacted whatever entity it holds",
+    {domain for _, domain in _hh_pickers} == set(_HH_DOMAINS) and not _hh_uncovered
+    and not _hh_unkeyed,
+    f"pickers {_hh_pickers}; uncovered {_hh_uncovered}; unkeyed {_hh_unkeyed}",
+)
 R.check(
     "UX-7: the over-redaction control -- an ordinary sensor id survives beside them",
     _diag_at(_ux7_diag, "inputs", "problem_inputs", 0) == "sensor.indoor"
diff --git a/tests/mutation_ledger/killed_by/debugger.py/_unread.RETURN_DEL.68bfde50.json b/tests/mutation_ledger/killed_by/debugger.py/_unread.RETURN_DEL.68bfde50.json
new file mode 100644
index 0000000000..abae1d2e4d
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/debugger.py/_unread.RETURN_DEL.68bfde50.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/debugger.py:_unread RETURN_DEL 68bfde50",
+  "killed_by": "tests/debug_collect.py",
+  "old": "    return f\"the recorder could not be read: {type(err).__name__}\"",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/debug_collect.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/open_meteo.py b/tests/open_meteo.py
index c9a3444e9d..3b6043f654 100644
--- a/tests/open_meteo.py
+++ b/tests/open_meteo.py
@@ -84,7 +84,7 @@ def _load_module():
     pkg.__path__ = [SRC]
     sys.modules["hpo"] = pkg
 
-    for name in ("const", "drift", "open_meteo"):
+    for name in ("const", "drift", "replay_doc", "open_meteo"):
         spec = importlib.util.spec_from_file_location(
             f"hpo.{name}", os.path.join(SRC, f"{name}.py")
         )
@@ -565,9 +565,11 @@ class _FakeSession:
     def __init__(self, responses):
         self._responses = list(responses)
         self.calls = []
+        self.params = []
 
     def get(self, url, params=None, timeout=None):
         self.calls.append(url)
+        self.params.append(params)
         item = self._responses.pop(0)
         if isinstance(item, BaseException):
             raise item
@@ -630,6 +632,18 @@ hourly_body = {
     "relative_humidity_2m": [80.0, 80.0, 75.0, 70.0, 65.0, 68.0],
     "snowfall": [0.0, 0.0, 0.0, 0.1, 0.0, 0.0],
 }
+# Both requests send the coordinate at two places, the ceiling for one leaving
+# the install (replay_doc.MAX_COORDINATE_DECIMALS), never the six it was given.
+_point_client = om.OpenMeteoSolar(hass=None, latitude=12.345678, longitude=-45.678912)
+_point_session = _FakeSession([_FakeResponse(500), _FakeResponse(500)])
+run(_point_client._fetch_forecast(_point_session))
+run(_point_client._fetch_observed(_point_session))
+_point_sent = [(p["latitude"], p["longitude"]) for p in _point_session.params]
+check(
+    "the forecast and satellite requests send the coordinate at two decimal places",
+    _point_sent == [("12.35", "-45.68"), ("12.35", "-45.68")],
+    repr(_point_sent),
+)
 fc2 = om.OpenMeteoSolar(hass=None, latitude=60.061, longitude=16.995)
 hourly_series = run(fc2._fetch_forecast(_FakeSession([_FakeResponse(200, {"hourly": hourly_body})])))
 check(
diff --git a/tests/replay.py b/tests/replay.py
index ecea2f0529..af68a1a36c 100644
--- a/tests/replay.py
+++ b/tests/replay.py
@@ -1484,7 +1484,7 @@ def sanitiser_checks(paths: list[Path]) -> list[tuple[str, bool, str]]:
     res.append(("control:sanitise_clears",
                 not export.violations(export.sanitise(raw, conf, dropped), conf),
                 f"dropped {len(dropped)} value(s)"))
-    return res + leak_probes() + tibber_price_checks() + recorder_checks() + mask_checks() + leak_copy_checks() + cut_day_checks()
+    return res + leak_probes() + tibber_price_checks() + away_toggle_checks() + recorder_checks() + mask_checks() + leak_copy_checks() + cut_day_checks()
 
 
 #: The review of #1508's leak probe (the first eleven): shapes of private data a recorder
@@ -1699,7 +1699,58 @@ def tibber_price_checks() -> list[tuple[str, bool, str]]:
                                                "price_entity": "sensor.nordpool_kwh_se3_sek"}),
             lambda o: o.startswith("None rows=")),
     }
-    return [(f"tibber_price:{name}", ok(out), out) for name, (out, ok) in cases.items()]
+    res = [(f"tibber_price:{name}", ok(out), out) for name, (out, ok) in cases.items()]
+    # The refusal itself names no candidate, two homes undecided or one home
+    # unrecorded: the debug bundle carries its text (``debug.manifest.replay``),
+    # and a Tibber price sensor's id is derived from the home's address. Only
+    # the export's exit lists them (``two_homes_refused`` above, the control).
+    import export
+
+    reg = [{"entity_id": r[0], "platform": "tibber", "unique_id": r[1],
+            "translation_key": r[2]} for r in both]
+    said = []
+    for rows, recorded in ((reg, lambda eid: True), (reg[:1], lambda eid: False)):
+        try:
+            said.append(f"chose {export._doc.choose_price_entity({}, rows, recorded)}")
+        except export._doc.Refused as err:
+            said.append(str(err))
+    res.append(("tibber_price:refusal_names_no_candidate",
+                all(t.startswith("the Tibber price source") and a not in t and b not in t
+                    for t in said), " | ".join(said)))
+    return res
+
+
+def away_toggle_checks() -> list[tuple[str, bool, str]]:
+    """A binary_sensor chosen as the away toggle leaves the export only by its role
+    (``mask_ids``): its id, which can follow one person, appears nowhere in the
+    document, while its readings are carried under ``binary_sensor.away_presence``."""
+    import export
+    import synthesize
+
+    toggle = "binary_sensor.annas_phone_home"
+    series, data = synthesize._series, synthesize.ENTRY_DATA
+    synthesize.ENTRY_DATA = {**data, "away_presence_entity": toggle}
+
+    def patched(series=series):
+        out = series()
+        out[toggle] = [(synthesize.DAY + timedelta(hours=h), "on" if h % 2 else "off", {})
+                       for h in range(-1, 24)]
+        return out
+
+    synthesize._series = patched
+    try:
+        with tempfile.TemporaryDirectory() as tmp:
+            db = synthesize.write_install(Path(tmp))
+            with contextlib.redirect_stderr(io.StringIO()):
+                payload = export.build_export(
+                    Path(tmp), db, 1, (synthesize.DAY + timedelta(days=1)).date().isoformat(),
+                    None, [], None)
+        text = json.dumps(payload)
+        return [("away_toggle:export_carries_role_not_id",
+                 "annas_phone" not in text and "binary_sensor.away_presence" in text,
+                 f"id present={'annas_phone' in text}")]
+    finally:
+        synthesize._series, synthesize.ENTRY_DATA = series, data
 
 
 # --- the recorder a ``recorder: db_url`` names, and the masked document --------
@@ -1949,6 +2000,20 @@ def recorder_checks() -> list[tuple[str, bool, str]]:
                     "neither SQLite nor" in bad
                     and not any(c in bad for c in (_CANARY_KEY, _CANARY_USER, "core-mariadb", "ftp:"))
                     and bad == plain, bad[-200:]))
+        # A password holding a URL delimiter, raw as SQLAlchemy's grammar admits
+        # (password: anything up to the first `@`), reaches the driver whole and
+        # is printed nowhere: urlsplit would end the host at it and print the rest
+        # as a port. A delimiter-free password is the control.
+        for name, key in (("slash", "Kq7/zrT2vB"), ("hash", "Kq7#zrT2vB"),
+                          ("query", "Kq7?zrT2vB"), ("plain", "Kq7zrT2vBx")):
+            try:
+                delim, said = _export_mariadb(fake, tmp, db_url=_DB_URL.replace(_CANARY_KEY, key))
+            except ValueError as err:
+                delim, said = None, f"uncaught {err}"
+            res.append((f"recorder:db_url_password_with_delimiter_read:{name}",
+                        delim is not None and fake.kwargs.get("password") == key
+                        and fake.kwargs.get("host") == "core-mariadb"
+                        and "zrT2" not in said, "password fragment printed or not passed whole"))
         flag, _ = _export_mariadb(fake, tmp, db_url=_DB_URL.replace("homeassistant", "hadb"))
         res.append(("recorder:db_url_flag_read", flag is not None
                     and fake.kwargs.get("database") == "hadb", str(fake.kwargs.get("database"))))
diff --git a/tools/audit/seat/cloud-setup.sh b/tools/audit/seat/cloud-setup.sh
index a4e777fe4b..35c908c87d 100644
--- a/tools/audit/seat/cloud-setup.sh
+++ b/tools/audit/seat/cloud-setup.sh
@@ -295,7 +295,13 @@ PYVER=$(python3 -c 'import json, sys; print(json.load(open(sys.argv[1]))["census
 
 # The image's uv 0.8.17 has no build past 3.14.0rc ("No download found for
 # request"), so a current uv comes from PyPI first; it fetches the interpreter.
-python3 -m pip install -q --target "$PREFIX/uv" uv
+# Its pin and hashes are the typing lock's, read from it and not carried (as
+# prepare_baseline.sh reads orjson's), and only a wheel is taken, so no build
+# step fetches anything unhashed.
+mkdir -p "$PREFIX"
+sed -n '/^uv==/,/[^\\]$/p' "$REPO/tests/requirements-typing.txt" > "$PREFIX/uv-requirements.txt"
+python3 -m pip install -q --require-hashes --no-deps --only-binary :all: \
+  --target "$PREFIX/uv" -r "$PREFIX/uv-requirements.txt"
 UV="$PREFIX/uv/bin/uv"
 export UV_PYTHON_INSTALL_DIR="$PREFIX/python"
 "$UV" python install --no-bin "$PYVER"
@@ -305,7 +311,9 @@ PY=$("$UV" python find "$PYVER")
 pins() { # venv, pip arguments...
   local v=$1; shift
   "$PY" -m venv "$PREFIX/$v"
-  "$PREFIX/$v/bin/python" -m pip install -q --upgrade pip
+  # The interpreter's own pip, never an upgrade, which would fetch pip by name
+  # unhashed: --build-constraint needs pip 25.3, and an older pip refuses the
+  # flag, so the install fails rather than builds unconstrained.
   "$PREFIX/$v/bin/python" -m pip install -q --require-hashes \
     --build-constraint "$REPO/tests/requirements-build.txt" "$@"
 }
diff --git a/tools/audit/seat/seat_venv.sh b/tools/audit/seat/seat_venv.sh
index 4ba2321c0b..187fd554e4 100755
--- a/tools/audit/seat/seat_venv.sh
+++ b/tools/audit/seat/seat_venv.sh
@@ -257,6 +257,29 @@ STUB
     "$ROOT/tools/audit/seat/seat_venv.sh")
   grep -qF -- '-m pip install -q --require-hashes' <<< "$prod"
   expect "pins() still hash-pins (venv-ci control)" $?
+  # Every pip install either recipe runs is hash-checked: under --require-hashes
+  # pip refuses a requirement without a hash, so an install by name -- a pip
+  # upgrade, uv from PyPI -- cannot pass. Read over both recipes outside their
+  # self-tests; at least the three hashed installs (uv, and each pins()) must be
+  # found, and a planted pip upgrade is the null.
+  cprod=$(awk '/^self_test\(\)/{p=1; next} p && /^)$/{p=0; next} !p' \
+    "$ROOT/tools/audit/seat/cloud-setup.sh")
+  body=$(grep -v '^[[:space:]]*#' <<< "$prod
+$cprod")
+  installs=$(grep -E 'pip3? +install' <<< "$body")
+  [ "$(grep -c . <<< "$installs")" -ge 3 ] && ! grep -qv -- '--require-hashes' <<< "$installs"
+  expect "every pip install in seat_venv.sh and cloud-setup.sh is hash-checked" $?
+  planted=$(grep -cv -- '--require-hashes' <<< "$installs
+  \"\$PY\" -m pip install -q --upgrade pip")
+  [ $((planted - $(grep -cv -- '--require-hashes' <<< "$installs"))) = 1 ]
+  expect "a planted pip upgrade by name reads as unhashed (null control)" $?
+  uvsed='/^uv==/,/[^\\]$/p'
+  uvreq=$(sed -n "$uvsed" "$ROOT/tests/requirements-typing.txt")
+  grep -qF "sed -n '$uvsed' \"\$REPO/tests/requirements-typing.txt\"" <<< "$cprod" \
+    && [ "$(grep -c '^uv==' <<< "$uvreq")" = 1 ] \
+    && [ "$(grep -cE '^ +--hash=sha256:[0-9a-f]{64}( \\)?$' <<< "$uvreq")" -ge 1 ] \
+    && [ "$(grep -c . <<< "$uvreq")" = $(( $(grep -c -- '--hash=' <<< "$uvreq") + 1 )) ]
+  expect "cloud-setup.sh's uv lock is the typing lock's uv pin and its hashes alone" $?
   grep -qF 'pins "$VENV_HA" --no-deps -r "$ROOT/tests/requirements-typing.txt"' <<< "$prod"
   expect "the build calls pins() for venv-ha with --no-deps from the typing lock" $?
   assertion='import homeassistant.const as c, sys; assert c.__version__ == sys.argv[1], c.__version__'
@@ -336,7 +359,7 @@ pins() {
   dest=$1; shift
   rm -rf "$dest.new"
   "$PY" -m venv "$dest.new"
-  "$dest.new/bin/python" -m pip install -q --upgrade pip
+  # The interpreter's own pip, never an upgrade (cloud-setup.sh's pins()).
   "$dest.new/bin/python" -m pip install -q --require-hashes \
     --build-constraint "$ROOT/tests/requirements-build.txt" "$@"
   rm -rf "$dest" && mv "$dest.new" "$dest"
diff --git a/tools/replay/export.py b/tools/replay/export.py
index 1a7926522c..c670f70acd 100644
--- a/tools/replay/export.py
+++ b/tools/replay/export.py
@@ -106,7 +106,7 @@ import sqlite3
 import sys
 from datetime import datetime, time, timedelta, timezone
 from pathlib import Path
-from urllib.parse import parse_qs, unquote, urlsplit
+from urllib.parse import SplitResult, parse_qs, unquote, urlsplit
 from zoneinfo import ZoneInfo
 
 DOMAIN = "heatpump_optimizer"
@@ -140,11 +140,16 @@ tibber_price_candidates, mapped_entities = _doc.tibber_price_candidates, _doc.ma
 
 
 def choose_price_entity(config: dict, registry: list[dict], recorded) -> str:
-    """``replay_doc.choose_price_entity``, its refusal this command's exit."""
+    """``replay_doc.choose_price_entity``, its refusal this command's exit with
+    the candidates listed: the refusal names none, and this terminal is the
+    person's own, who picks ``--price-entity`` from them."""
     try:
         return _doc.choose_price_entity(config, registry, recorded)
     except _doc.Refused as err:
-        raise SystemExit(str(err)) from None
+        listed = ", ".join(
+            f"{c}{'' if recorded(c) else ' (no numeric state in the window)'}"
+            for c in tibber_price_candidates(registry)) or "none"
+        raise SystemExit(f"{err}, one of: {listed}") from None
 
 
 def entry_keys(*candidates: Path) -> frozenset[str]:
@@ -296,8 +301,26 @@ class Recorder:
 MYSQL_DRIVERS = ("MySQLdb", "pymysql")
 
 
+#: A URL's credentials as SQLAlchemy's URL grammar reads them: the user up to a
+#: ``:`` or ``/``, the password up to the first ``@``.
+_USERINFO = re.compile(r"(?P<user>[^:/]*)(?::(?P<password>[^@]*))?@")
+
+
+def _mysql_url(url: str) -> tuple[SplitResult, str, str]:
+    """``url`` split as SQLAlchemy splits it: the rest without its credentials,
+    the user and the password. The credentials come off first, so a raw ``/``,
+    ``#`` or ``?`` in the password, which that grammar admits, neither ends the
+    host early nor reaches ``urlsplit``, whose errors quote the host part."""
+    scheme, _, rest = url.partition("://")
+    creds = _USERINFO.match(rest)
+    if creds is None:
+        return urlsplit(url), "", ""
+    parts = urlsplit(f"{scheme}://{rest[creds.end():]}")
+    return parts, unquote(creds["user"]), unquote(creds["password"] or "")
+
+
 def _mysql(url: str) -> Recorder:
-    parts, label = urlsplit(url), MYSQL_LABEL
+    (parts, user, password), label = _mysql_url(url), MYSQL_LABEL
     wanted = ("pymysql",) if parts.scheme.endswith("+pymysql") else MYSQL_DRIVERS
     module = None
     for name in wanted:
@@ -312,11 +335,15 @@ def _mysql(url: str) -> Recorder:
             f"{' or '.join(wanted)} module, which the Home Assistant container ships: "
             "run this inside it (the SSH add-on's `docker exec -it homeassistant`)")
     query = {k: v[-1] for k, v in parse_qs(parts.query).items()}
-    kwargs = {"host": parts.hostname or "localhost", "user": unquote(parts.username or ""),
-              "password": unquote(parts.password or ""), "database": parts.path.lstrip("/"),
+    kwargs = {"host": parts.hostname or "localhost", "user": user,
+              "password": password, "database": parts.path.lstrip("/"),
               "charset": query.get("charset", "utf8mb4")}
-    if parts.port:
-        kwargs["port"] = parts.port
+    try:
+        port = parts.port
+    except ValueError:
+        raise SystemExit(f"the recorder {label}'s URL has a port that is not a number") from None
+    if port:
+        kwargs["port"] = port
     if "unix_socket" in query:
         kwargs["unix_socket"] = query["unix_socket"]
     try:

## Before you return the verdict (P275)
Run `python3 -I tools/audit/carry_audit.py check --body <PR body file> --comments <file holding [{"id": 0, "body": <verdict.md text>}]>`. Give every reported item its own `Carry: <GROUP> | #<issue> | O<n> | dismissed: <reason>`;
an evidence line flagged by its wording takes `Carry: dismissed: evidence, not a finding`. Return the verdict only at rc 0.
