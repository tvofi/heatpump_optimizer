# R13-MESSAGE-FORM, prepared for the builder

Read at main 33fe6194ce6a, R13-MESSAGE-PATH 0a45ec7175de, R13-SETTINGS-TABLE 76ab98b6155f, design r13-message-path da1a06c1d66e, roster 9a6fa3a5d829.
Both branches still move, so this names functions and keys, not lines. "Run" means run on a prototype on 0a45ec7175de; "read" means read only.

## 1. What is asked, and is it still true

The group has no finding, no issue and no carry. It has its note: "The choices of the messages in the form: which urgency reaches the phone, and quiet hours that queue. Rows of the one settings table, never rows of their own. Until it lands the messages use the settings there are today." ADR-R13-011 says the same. Both are still to be built (read):

| choice | R13-MESSAGE-PATH today | R13-SETTINGS-TABLE today |
|---|---|---|
| which urgency reaches the phone | no choice; the blueprint has one switch a group (`notify_comfort` and so on), and urgency only decides what passes its quiet hours | no row |
| quiet hours that queue | two blueprint inputs, `quiet_start` 22:00 and `quiet_end` 07:00; it drops what comes in them and asks `get_messages` at their end | no row |

## 2. The fix and its one owner

Owner: the integration. Two rows in `setting_ranges.py`, two fields in `EntryConfig`, one rule in `messages.py` (`held_h`), used by `Notifier.tell`. The blueprint cannot own them, because an automation cannot read the options of a config entry.

The rule is one question: for how many more hours does only `act_now` go out? While the answer is over 0, `due` returns only the `act_now` ids, and nothing else is fired or marked as told. It follows that
- at the end `due` returns what still stands, one message a group;
- what ended in the meantime is never told;
- a restart loses nothing, because what was not sent was never marked as sent.

`tell` must also wake at the end of the hours. Cycles are 10 to 120 minutes apart and `_wake_later` holds one timer, so it is armed with the smaller of `Outbox.next_s` and the hours' end.

| key | stored values | default | why |
|---|---|---|---|
| `message_urgency` | `look`, `act_now` | `look` | `log` never goes out, so two values are all there are |
| `message_hold_windows` | the hot water time frames' grammar, or empty for none | `22:00-07:00` | the blueprint's own default: a home that changed nothing sees no change, with the old blueprint or the new one |

Refused: default "none". A home that imports the new blueprint would then be rung at night. Refused: two time fields. They cannot say weekdays, and the table has no time field.

## 3. File by file

1. `const.py`, `entry_config.py`, `messages.py`, `notifier.py`: the diff in section 8.
2. `setting_ranges.py`, in `OPTION_ROWS` (read, not run). The pattern is `CONF_SILENT_MODE_WINDOWS`:
```python
    Row("messages", c.CONF_MESSAGE_URGENCY, c.DEFAULT_MESSAGE_URGENCY, Choice("message_urgency")),
    Row("messages", c.CONF_MESSAGE_HOLD_WINDOWS, Suggested(c.DEFAULT_MESSAGE_HOLD_WINDOWS, ""), TEXT),
```
3. `config_flow.py` (read, not run): `_CHOICES["message_urgency"]` from `MESSAGE_URGENCIES`; a page `messages` in `_MENU_NODES` under `_OVERVIEW`, not under `init`, which has its tested maximum of 7 entries; `_SAVES["messages"]` with a check that refuses hours that cannot be read, with the error `invalid_dhw_windows` that exists.
4. `strings.json` and every file in `translations/`: section 4.
5. `blueprints/automation/notifications.yaml`: remove `quiet_start`, `quiet_end`, the trigger at their end, the trigger at start and the `get_messages` branch. Keep the target, `phone_action` and the switches. Every event that arrives is sent, if its group's switch is on.
6. `get_messages` stays: a home keeps the v12.1 blueprint until it imports the new one.
7. Docs: `docs/automations.md` (the blueprint's quiet hours), `docs/configuration.md` (the table of pages and a section for the page), and the page counts in `README.md`, `docs/architecture.md` and `docs/configuration.md`. `tests/entities.py` and `tests/doc_claims.py` check them.
8. Release note: "The hours in which messages wait, and how urgent a message must be, are now in the integration's settings, under System overview & setup, Messages to your phone. They start as 22:00-07:00. If you chose other hours in the notification blueprint, set them there too, and import the blueprint again."

## 4. Texts (English)

- page and menu entry `messages`: "Messages to your phone"
- description: "The notification blueprint sends these messages to your phone. Here you choose what is sent, and when."
- `message_urgency`: "What is sent". Help: "What needs you now is heat or hot water that fails now."
- options: `look` "What needs me now, and what can wait"; `act_now` "Only what needs me now"
- `message_hold_windows`: "Hours when messages wait". Help: "In these hours only what needs you now is sent. The rest is sent when they end, without what has ended in the meantime. Written like the hot water time frames, for example \"22:00-07:00\". Leave empty to get every message at once."
- `after_save`: as on every other page

## 5. Tests that must fail first

- `due(..., hold=True)`: a `look` id is not returned, an `act_now` id is; the same call without `hold` still returns both.
- `held_h("look", "22:00-07:00", now)`: 9 h at 22:00, 8 h at 23:00, 0 at 07:00 and at 21:59; 0 for an empty and for an unreadable spec; 7 h at 23:00 on 2027-03-27 and 9 h on 2027-10-30 in Europe/Stockholm; infinite for `act_now`.
- notifier: a `look` notice raised at 22:30 is neither fired nor stored as told; the timer is armed for 07:00; at 07:00 it is told once. One that ended at 03:00 is never told. `house_cold` at 02:00 is told at once. A restart at 05:45 changes nothing.
- form: the page renders; a save without a change stores nothing; emptied hours are stored as "" and stay none; unreadable hours are refused on their field.
- blueprint: no quiet input is left, and each group's switch routes its events.

## 6. Traps

- The night checks of R13-MESSAGE-PATH go red with the new default (run): "a message quiet hours held back is not lost to a restart ..." and "a reader that missed a night is given that night too ...". Their homes start at 12:00 and pass 22:00. They test the v12.1 blueprint's reader, so give `_MpHome` the setting `message_hold_windows: ""`; do not change what they expect.
- "Quiet" is taken. `quiet_windows.py`, `CONF_QUIET_SILENT_WINDOWS` and `CONF_QUIET_OFF_WINDOWS` are the pump's silent and off hours. Use no `quiet_` key and no "quiet hours" in the form.
- At the wake only notices are told. `comfort`, `input_stale` and `plan_stale` wait for the next cycle that read the sensors (`Outbox._fresh`), so a test must run a cycle after 07:00 for them.
- A stored "" must mean none. `_spec` keeps it; `_or_default` would turn it into the default.
- `tell` also runs from the registry listener, at start and from the timer, without a config in hand. That is why the notifier is given a function, not a value.
- The message hours are not bound to the plan's 15-minute step: no "too short" refusal.
- The five old events are not touched by either choice.

## 7. Order

- Start after R13-MESSAGE-PATH (v12.1.0) and R13-SETTINGS-TABLE are merged. Steps 1, 5 and 6 of section 3 need only the first; steps 2 to 4 need the second.
- `config_flow.py`: after R13-INPUT-RANKING, before R13-PRICE-SOURCES, R13-FIRST-HOUR, R13-NZONE-FORM and R13-NZONE-BARE-FORM. `strings.json`: after R13-HOT-WATER-STEP and R13-INPUT-RANKING, before R13-ONE-FACT-ONE-OWNER and R13-PRICE-SOURCES.
- R13-HELP-PAGE adds a page to the same menu, `_OVERVIEW`. Take the page count after it.
- Left out because a branch in flight changes it: line numbers, the page count itself, the golden form fixture's content, and whether `const_modules_over_50` moves (R13-SETTINGS-TABLE already needs a raise there).

One open point for the lead: the design says "target and quiet hours would need form fields, which are R13-MESSAGE-FORM's". The roster's note names only urgency and hours. This plan leaves the target in the blueprint.

## 8. The prototype's diff (on 0a45ec7175de)

```diff
diff --git a/custom_components/heatpump_optimizer/const.py b/custom_components/heatpump_optimizer/const.py
index 7535f2b..3abbb91 100644
--- a/custom_components/heatpump_optimizer/const.py
+++ b/custom_components/heatpump_optimizer/const.py
@@ -637,6 +637,12 @@ DEFAULT_MODBUS_PREFILL_PREFIX: Final = "hp"
 #: (any entry that has it on switches the offer on). Read only by
 #: ``config_flow.py``; the plan reads nothing of it.
 CONF_PREFILL_OFFER: Final = "prefill_offer"
+# The messages to the phone (R13-MESSAGE-FORM): the least urgent kind that is sent, and the hours in which only the urgent are.
+CONF_MESSAGE_URGENCY: Final = "message_urgency"
+MESSAGE_URGENCIES: Final = ("look", "act_now")
+DEFAULT_MESSAGE_URGENCY: Final = "look"
+CONF_MESSAGE_HOLD_WINDOWS: Final = "message_hold_windows"
+DEFAULT_MESSAGE_HOLD_WINDOWS: Final = "22:00-07:00"
 DEFAULT_PREFILL_OFFER: Final = False
 CONF_OUTAGE_RECOVERY_ENABLED: Final = "outage_recovery_enabled"
 DEFAULT_OUTAGE_RECOVERY_ENABLED: Final = False
diff --git a/custom_components/heatpump_optimizer/entry_config.py b/custom_components/heatpump_optimizer/entry_config.py
index f880339..37053af 100644
--- a/custom_components/heatpump_optimizer/entry_config.py
+++ b/custom_components/heatpump_optimizer/entry_config.py
@@ -459,6 +459,8 @@ class EntryConfig(Mapping[str, Any]):
     pump_duty_mode: str = _key(const.DEFAULT_PUMP_DUTY_MODE, _OneOf(frozenset(const.PUMP_DUTY_MODES)))
     mode_leg_heat_min_minutes: float = _key(const.DEFAULT_MODE_LEG_MIN_MINUTES, _leg_minutes)
     mode_leg_dhw_min_minutes: float = _key(const.DEFAULT_MODE_LEG_MIN_MINUTES, _leg_minutes)
+    message_urgency: str = _key(const.DEFAULT_MESSAGE_URGENCY, _OneOf(frozenset(const.MESSAGE_URGENCIES)))
+    message_hold_windows: str = _key(const.DEFAULT_MESSAGE_HOLD_WINDOWS, _spec)
     silent_mode_windows: Any = _key(const.DEFAULT_SILENT_MODE_WINDOWS, _or_default)
     solar_forecast_source: str = _key(const.DEFAULT_SOLAR_FORECAST_SOURCE, _text)
     solar_location: Any = _key(None, _as_stored)
diff --git a/custom_components/heatpump_optimizer/messages.py b/custom_components/heatpump_optimizer/messages.py
index 0fcbb9f..289d9f5 100644
--- a/custom_components/heatpump_optimizer/messages.py
+++ b/custom_components/heatpump_optimizer/messages.py
@@ -9,9 +9,12 @@ Free of Home Assistant imports.
 from __future__ import annotations
 
 from collections.abc import Container, Mapping
-from datetime import timedelta
+from datetime import datetime, timedelta
+from math import inf
 from typing import Final, Literal, NamedTuple
 
+from .dhw_schedule import DHWWindowError, Window, hours_until_next_window, parse_weekly_windows, parse_windows, windows_for_day
+
 Urgency = Literal["act_now", "look", "log"]
 #: The page a message's button opens: Repairs, which has a notice's whole text, or the integration's own.
 Button = Literal["repairs", "integration"]
@@ -129,17 +132,41 @@ def again_after(key: str, times: int) -> timedelta | None:
     return None if waits is None else waits[min(times, len(waits)) - 1]
 
 
+def _between(windows: list[Window]) -> list[Window]:
+    """The hours of a day outside ``windows``, which are in order and do not overlap."""
+    edges = [0.0, *(edge for window in windows for edge in window), 24.0]
+    return [(start, end) for start, end in zip(edges[::2], edges[1::2]) if end > start]
+
+
+def held_h(urgency: str, spec: str, now: datetime) -> float:
+    """How much longer only ``act_now`` goes out, in real hours: 0 while every message does.
+
+    ``urgency`` is the least urgent kind the owner wants on the phone; ``spec`` the hours in which the rest waits, in the hot
+    water time frames' grammar. What waits is not told, so at the end it goes out if it still stands.
+    """
+    if urgency == "act_now":
+        return inf
+    try:
+        every_day, weekly = parse_windows(spec), parse_weekly_windows(spec)
+    except DHWWindowError:  # a store edited by hand: what cannot be read holds nothing back
+        return 0.0
+    today, tomorrow = (_between(windows_for_day(weekly, day.weekday(), every_day)) for day in (now, now + timedelta(days=1)))
+    left = hours_until_next_window(now, today, tomorrow)
+    return 24.0 if left is None else left
+
+
 def due(
     standing: Mapping[str, str], sent: Mapping[str, str], late: Container[str] = (), fresh: Container[str] = (),
+    hold: bool = False,
 ) -> list[list[str]]:
     """What to send now, trouble first: each ``act_now`` by itself, and what else is new as one message a group.
 
     ``standing`` and ``sent`` map a message's id to the key of its occurrence; ``late`` are ids to tell again, ``fresh`` those
-    whose cause has not stood for its :func:`stands_for`.
+    whose cause has not stood for its :func:`stands_for`. ``hold``: only ``act_now`` goes out (:func:`held_h`); the rest stays due.
     """
     explained = {below for above in standing for below in EXPLAINS.get(above, ())}
     new = [k for k, occurrence in standing.items()
-           if row_of(k).urgency != "log" and k not in explained and (k in late or sent.get(k) != occurrence and k not in fresh)]
+           if row_of(k).urgency in (("act_now",) if hold else ("act_now", "look")) and k not in explained and (k in late or sent.get(k) != occurrence and k not in fresh)]
     urgent = [[k] for k in new if row_of(k).urgency == "act_now"]
     groups: dict[str, list[str]] = {}
     for k in new:
diff --git a/custom_components/heatpump_optimizer/notifier.py b/custom_components/heatpump_optimizer/notifier.py
index 0f693e5..2100377 100644
--- a/custom_components/heatpump_optimizer/notifier.py
+++ b/custom_components/heatpump_optimizer/notifier.py
@@ -29,6 +29,7 @@ its state, in the same store.
 """
 from __future__ import annotations
 
+import math
 import math
 import time
 from collections.abc import Callable, Container, Coroutine, Iterable, Mapping
@@ -372,7 +373,7 @@ class Outbox:
 
     def sync(
         self, standing: Mapping[str, str], now: datetime, age_s: float, answered: Container[str], urging: Iterable[str] = (),
-        measured: bool = False,
+        measured: bool = False, hold: bool = False,
     ) -> tuple[list[list[str]], bool]:
         """What to tell now, a list of ids a message, and whether the kept state changed.
 
@@ -384,7 +385,8 @@ class Outbox:
         for oid in ended:
             del self.told[oid]
         late = {k for k in urging if k in self.told and self._wait_over(k, now)}
-        new = messages.due(standing, {k: told.key for k, told in self.told.items()}, late, self._fresh(standing, age_s, measured))
+        new = messages.due(standing, {k: told.key for k, told in self.told.items()}, late,
+                           self._fresh(standing, age_s, measured), hold)
         for oid in (o for message in new for o in message):
             self.told[oid] = Told(standing[oid], now, self.told[oid].times + 1 if oid in late else 1)
         return new, bool(new or ended)
@@ -463,10 +465,13 @@ class Notifier:
         entry_id: str,
         spawn: Callable[[Coroutine[Any, Any, None]], object],
         title: str = "",
+        held_h: Callable[[], float] = lambda: 0.0,
     ) -> None:
         self._hass = hass
         self._entry_id = entry_id
         self._title = title
+        #: how much longer only what needs the owner now goes out (``messages.held_h``)
+        self._held_h = held_h
         self._spawn = spawn
         self._store: QuarantiningStore[dict[str, Any]] = QuarantiningStore(
             hass, NOTIFIER_STORE_VERSION, f"{DOMAIN}_{entry_id}_notifier",
@@ -570,12 +575,13 @@ class Notifier:
             return
         now, age_s = dt_util.utcnow(), time.monotonic() - self._born
         urging = (ISSUE_HOUSE_COLD,) if cold_watch.measured(self._cold, now) else ()
-        new, changed = self._outbox.sync(self._standing(), now, age_s, self._seen, urging, measured)
+        held_s = self._held_h() * 3600.0
+        new, changed = self._outbox.sync(self._standing(), now, age_s, self._seen, urging, measured, held_s > 0)
         for message in new:
             self._hass.bus.async_fire(EVENT_MESSAGE, dict(self._message(message)))
         if changed:
             self._spawn(self._async_save())
-        self._wake_later(self._outbox.next_s(age_s))
+        self._wake_later(min((s for s in (self._outbox.next_s(age_s), held_s) if s and s < math.inf), default=None))
 
     def _wake_later(self, wait_s: float | None) -> None:
         """Look again when the next notice is due: no listener is called while one update after another fails."""
@@ -670,6 +676,7 @@ async def async_setup_notifier(
             hass, coro, name="heatpump_optimizer_notifier_save"
         ),
         entry.title,
+        lambda: messages.held_h(coordinator.effective_config.message_urgency, coordinator.effective_config.message_hold_windows, dt_util.now()),
     )
     await notifier.async_load()
     note_unmeasured(hass, entry, coordinator.effective_config)
```
