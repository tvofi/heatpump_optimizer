# R13-MESSAGE-FORM, prepared for the builder

Read at main 33fe6194ce6a, R13-MESSAGE-PATH 0a45ec7175de, R13-SETTINGS-TABLE 76ab98b6155f, design r13-message-path da1a06c1d66e, roster 9a6fa3a5d829.
Both branches still move, so this names functions and keys, not lines. "Run" means run on a prototype on 0a45ec7175de; "read" means read only; "written" means written here and never run.

## 1. What is asked, and is it still true

The group has no finding, no issue and no carry. It has its note: "The choices of the messages in the form: which urgency reaches the phone, and quiet hours that queue. Rows of the one settings table, never rows of their own. Until it lands the messages use the settings there are today." ADR-R13-011 says the same. Both are still to be built (read):

| choice | R13-MESSAGE-PATH today | R13-SETTINGS-TABLE today |
|---|---|---|
| which urgency reaches the phone | no choice; the blueprint has one switch a group (`notify_comfort` and so on), and urgency only decides what passes its quiet hours | no row |
| quiet hours that queue | two blueprint inputs, `quiet_start` 22:00 and `quiet_end` 07:00 (the same time in both turns them off); it drops what comes in them and asks `get_messages` at their end | no row |

## 2. The fix and its one owner

Owner: the integration. Two rows in `setting_ranges.py`, two fields in `EntryConfig`, one rule in `messages.py` (`held_h`), used by `Notifier.tell`. The blueprint cannot own them, because an automation cannot read the options of a config entry.

The rule is one question: for how many more hours does only `act_now` go out? While the answer is over 0, `due` returns only the `act_now` ids, and nothing else is fired or marked as told. It follows that
- at the end `due` returns what still stands, one message a group;
- what ended in the meantime is never told;
- a restart loses nothing, because what was not sent was never marked as sent.

`tell` must also wake at the end of the hours. Cycles are 10 to 120 minutes apart and `_wake_later` holds one timer, so it is armed with the smaller of `Outbox.next_s` and the hours' end. `next_s` counts only waits over 0, so a held notice whose own wait is over does not make the timer spin (read).

| key | stored values | default | why |
|---|---|---|---|
| `message_urgency` | `look`, `act_now` | `look` | `log` never goes out, so two values are all there are |
| `message_hold_windows` | the hot water time frames' grammar, or empty for none | `22:00-07:00` | the blueprint's own default: a home that changed nothing sees no change, with the old blueprint or the new one |

Refused: default "none". A home that imports the new blueprint would then be rung at night. Refused: two time fields. They cannot say weekdays, and the table has no time field.

## 3. File by file

1. `const.py`, `entry_config.py`, `messages.py`, `notifier.py`: the diff in section 9. Run: the hours start at 22:00 with nothing stored, and 62 of R13-MESSAGE-PATH's 64 message checks still pass; section 6 has the other two. The end of the hours, the wake and the nights the clock changes are run by the tests of section 5.
2. `setting_ranges.py`, in `OPTION_ROWS` (written). The pattern is `CONF_SILENT_MODE_WINDOWS`:
```python
    Row("messages", c.CONF_MESSAGE_URGENCY, c.DEFAULT_MESSAGE_URGENCY, Choice("message_urgency")),
    Row("messages", c.CONF_MESSAGE_HOLD_WINDOWS, Suggested(c.DEFAULT_MESSAGE_HOLD_WINDOWS, ""), TEXT),
```
3. `config_flow.py` (written). The page goes under `_OVERVIEW` (`menu_overview_setup`), not under `init`, which has its tested maximum of 7 entries. The pattern is `grid_connection`:
```python
    # _MENU_NODES, after quick_setup
    _P("messages", "Messages to your phone", _OVERVIEW),
    # _CHOICES
    "message_urgency": MESSAGE_URGENCIES,
    # in HeatPumpOptimizerOptionsFlow
    async_step_messages = _registry_step("messages", lambda _hass, _current: _WINDOW_PLACEHOLDERS)

    async def _message_window_errors(self, submit: dict[str, Any], _current: dict[str, Any]) -> dict[str, str]:
        problem = dhw_spec_problem(submit.get(CONF_MESSAGE_HOLD_WINDOWS, ""))
        return {CONF_MESSAGE_HOLD_WINDOWS: problem} if problem and problem != DHW_ERROR_TOO_SHORT else {}
    # _SAVES
    "messages": partial(_registry_save, check=HeatPumpOptimizerOptionsFlow._message_window_errors),
```
4. `strings.json` and `translations/` (da, de, en, fi, nb, sv): section 4. A page has `options.step.messages` with `title`, `description`, `data` and `data_description`, its menu label in `options.step.menu_overview_setup.menu_options`, and the choice's words in `selector.message_urgency.options`.
5. `blueprints/automation/notifications.yaml` (written as a list). Remove the inputs `quiet_start` and `quiet_end`; the variables that come from them (`quiet`, `ended`, the night's start); the trigger at `quiet_end`; the trigger at start with its 15 minutes; the `get_messages` branch. The condition that is left is that the event's group is in `groups`. Keep the target, `phone_action` and the switches. Two sentences in the inputs' help say "through quiet hours": write "at once, also in the hours when other messages wait". Say in the description which version it needs (section 6).
6. `get_messages` stays: a home keeps the v12.1 blueprint until it imports the new one.
7. Docs: `docs/automations.md` (the blueprint's quiet hours), `docs/configuration.md` (the table of pages and a section for the page), and the page counts in `README.md`, `docs/architecture.md` and `docs/configuration.md`. `tests/entities.py` and `tests/doc_claims.py` check them. Text for `docs/automations.md`: "In the hours you choose under System overview & setup, Messages to your phone, only what needs you now is sent. The rest waits in the integration and is sent when the hours end, one message for each group, without what has ended in the meantime. A restart of Home Assistant in those hours loses nothing."
8. Release note: "The hours in which messages wait, and how urgent a message must be, are now in the integration's settings, under System overview & setup, Messages to your phone. They start as 22:00-07:00. If you chose other hours in the notification blueprint, or none, set them there too, and import the blueprint again."

## 4. Texts

Eight texts a language, in this order: title and menu entry; the page's description; label of `message_urgency`; its help; option `look`; option `act_now`; label of `message_hold_windows`; its help. `after_save` is as on every other page. Escape the quotation marks in JSON. Use each file's own words for the hot water time frames and its own form of address where they differ from these.

- en: "Messages to your phone" / "The notification blueprint sends these messages to your phone. Here you choose what is sent, and when." / "What is sent" / "What needs you now is heat or hot water that fails now." / "What needs me now, and what can wait" / "Only what needs me now" / "Hours when messages wait" / "In these hours only what needs you now is sent. The rest is sent when they end, without what has ended in the meantime. Written like the hot water time frames, for example "22:00-07:00". Leave empty to get every message at once."
- sv: "Meddelanden till din telefon" / "Aviseringarnas blueprint skickar de här meddelandena till din telefon. Här väljer du vad som skickas och när." / "Vad som skickas" / "Det som behöver dig nu är värme eller varmvatten som inte fungerar just nu." / "Det som behöver mig nu och det som kan vänta" / "Bara det som behöver mig nu" / "Tider då meddelanden väntar" / "Under de här tiderna skickas bara det som behöver dig nu. Resten skickas när tiden är slut, utom det som har gått över under tiden. Skrivs som varmvattentiderna, till exempel "22:00-07:00". Lämna tomt för att få alla meddelanden direkt."
- da: "Beskeder til din telefon" / "Blueprintet til notifikationer sender beskederne til din telefon. Her vælger du, hvad der sendes, og hvornår." / "Hvad der sendes" / "Det, der kræver dig nu, er varme eller varmt vand, der svigter lige nu." / "Det, der kræver mig nu, og det, der kan vente" / "Kun det, der kræver mig nu" / "Tider, hvor beskeder venter" / "I disse tider sendes kun det, der kræver dig nu. Resten sendes, når tiden er slut, undtagen det, der er ovre i mellemtiden. Skrives som tiderne for varmt vand, for eksempel "22:00-07:00". Lad feltet være tomt for at få alle beskeder med det samme."
- nb: "Meldinger til telefonen din" / "Blueprinten for varsler sender meldingene til telefonen din. Her velger du hva som sendes, og når." / "Hva som sendes" / "Det som trenger deg nå, er varme eller varmtvann som svikter akkurat nå." / "Det som trenger meg nå, og det som kan vente" / "Bare det som trenger meg nå" / "Tider da meldinger venter" / "I disse tidene sendes bare det som trenger deg nå. Resten sendes når tiden er over, bortsett fra det som har gått over i mellomtiden. Skrives som varmtvannstidene, for eksempel "22:00-07:00". La feltet stå tomt for å få alle meldinger med en gang."
- de: "Nachrichten auf dein Telefon" / "Der Blueprint für Benachrichtigungen schickt diese Nachrichten auf dein Telefon. Hier wählst du, was geschickt wird und wann." / "Was geschickt wird" / "Dringend ist, wenn Heizung oder Warmwasser gerade ausfällt." / "Dringendes und was warten kann" / "Nur Dringendes" / "Zeiten, in denen Nachrichten warten" / "In diesen Zeiten wird nur Dringendes geschickt. Der Rest kommt, wenn sie enden, ohne das, was sich inzwischen erledigt hat. Geschrieben wie die Warmwasserzeiten, zum Beispiel "22:00-07:00". Leer lassen, um jede Nachricht sofort zu bekommen."
- fi: "Viestit puhelimeesi" / "Ilmoitusten blueprint lähettää nämä viestit puhelimeesi. Tässä valitset, mitä lähetetään ja milloin." / "Mitä lähetetään" / "Heti hoidettavaa on se, että lämmitys tai lämmin vesi ei juuri nyt toimi." / "Heti hoidettavat ja ne, jotka voivat odottaa" / "Vain heti hoidettavat" / "Ajat, jolloin viestit odottavat" / "Näinä aikoina lähetetään vain heti hoidettavat. Muut lähetetään, kun aika päättyy, paitsi ne, jotka ovat sillä välin menneet ohi. Kirjoitetaan kuten lämpimän veden ajat, esimerkiksi "22:00-07:00". Jätä tyhjäksi, niin saat kaikki viestit heti."

## 5. Tests that must fail first

In `tests/features_surface.py`, after the block of R13-MESSAGE-PATH, with its `_mp_` names. Run once on the prototype with the 64 older checks and the empty hours of section 6 in `_MpHome`: all 67 pass:
```python
# -- R13-MESSAGE-FORM: the owner's two choices: what is sent, and the hours in which the rest waits --------------------
R.section("R13-MESSAGE-FORM: what is sent, and the hours in which messages wait")
from zoneinfo import ZoneInfo as _MfZone  # noqa: E402

_mf_two = {"price_feed_stale": "up", "house_cold": "up"}
_mf_wrong = [(hold, got) for hold, want in ((True, [["house_cold"]]), (False, [["house_cold"], ["price_feed_stale"]]))
             if (got := _mp_me.due(_mf_two, {}, hold=hold)) != want]
R.check("while messages wait only what needs the owner now is due; without the wait both are", not _mf_wrong, f"{_mf_wrong}")

_MF_NIGHT = "22:00-07:00"
_mf_held = (  # urgency, hours, local time, how much longer in real hours
    ("look", _MF_NIGHT, (2027, 1, 11, 21, 59), 0.0),
    ("look", _MF_NIGHT, (2027, 1, 11, 22, 0), 9.0),
    ("look", _MF_NIGHT, (2027, 1, 11, 23, 0), 8.0),
    ("look", _MF_NIGHT, (2027, 1, 12, 7, 0), 0.0),
    ("look", _MF_NIGHT, (2027, 3, 27, 23, 0), 7.0),  # the clock goes forward in this night
    ("look", _MF_NIGHT, (2027, 10, 30, 23, 0), 9.0),  # and back in this one
    ("look", "", (2027, 1, 11, 23, 0), 0.0),
    ("look", "not a time", (2027, 1, 11, 23, 0), 0.0),
    ("act_now", "", (2027, 1, 11, 12, 0), float("inf")),
)
_mf_wrong = [(row, got) for row in _mf_held
             if round(got := _mp_me.held_h(row[0], row[1], _MpDt(*row[2], tzinfo=_MfZone("Europe/Stockholm"))), 3) != row[3]]
R.check("the hours end in real time, in the nights the clock changes too; hours that cannot be read hold nothing", not _mf_wrong, f"{_mf_wrong}")


async def _mf_nights():
    out = {}
    with _mp_world() as home:
        h = await home("mf_night", message_hold_windows=_MF_NIGHT).start()  # 12:00
        await h.cycle(10.5)  # 22:30
        h.say("price_feed_stale"), h.say("freq_watchdog")
        out["night"] = await h.cycle(0.5)  # 23:00
        out["wake_h"] = round(h.hass.timers[-1][0] / 3600.0, 3)
        h.say("freq_watchdog", up=False), h.say("pump_fault_hold")
        out["now"] = await h.cycle(3.0)  # 02:00
        h.pass_by(5.0)  # 07:00
        before = len(h.hass.bus.fired)
        await h.timer()
        out["morning"], out["after"] = h.told(before), await h.cycle(0.5)
        h = await home("mf_restart", message_hold_windows=_MF_NIGHT).start()
        await h.cycle(10.5)
        h.say("price_feed_stale")
        await h.cycle(0.5)
        h.pass_by(6.75)  # 05:45
        await h.start()
        h.say("price_feed_stale")
        out["restart"] = [await h.cycle(0.5), await h.cycle(0.75), await h.cycle(0.5)]  # 06:15, 07:00, 07:30
        h = await home("mf_urgent", message_hold_windows="", message_urgency="act_now").start()
        h.say("price_feed_stale"), h.say("pump_fault_hold")
        out["urgent"] = await h.cycle(0.5) + await h.cycle(24.0)
        h = await home("mf_none", message_hold_windows="").start()
        await h.cycle(10.5)
        h.say("price_feed_stale")
        out["none"] = await h.cycle(0.5)
    return out


_mf_want = {"night": [], "wake_h": 8.0, "now": ["pump_fault_hold"], "morning": ["price_feed_stale"], "after": [],
            "restart": [[], ["price_feed_stale"], []], "urgent": ["pump_fault_hold"], "none": ["price_feed_stale"]}
_mf_got = _mp_aio.run(_mf_nights())
R.check("what can wait is told when the hours end, once and if it still stands, over a restart too; what needs the owner now goes at once",
        not {k: v for k, v in _mf_got.items() if v != _mf_want[k]}, f"{_mf_got}")
```
Further, in `tests/config_flow_steps.py` and its golden: the page renders; a save without a change stores nothing; emptied hours are stored as "" and read back as none; hours that cannot be read are refused on their field; a window of 5 minutes is accepted. In `tests/features.py`, the check of the shipped blueprint: no quiet input is left, and each group's switch routes its events.

Mutations that must die: the `hold` choice in `due`; the `inf`, `0.0` and `24.0` of `held_h`; the edges of `_between`; `held_s > 0` and the `min` in `tell`.

## 6. Traps

- The night checks of R13-MESSAGE-PATH go red with the new default (run: 64 of 64 pass without the change, 62 with it): "a message quiet hours held back is not lost to a restart ..." and "a reader that missed a night is given that night too ...". Their homes start at 12:00 and pass 22:00. They test the v12.1 blueprint's reader, so put `"message_hold_windows": ""` into the config of `_MpHome.__init__`, before `**config`; do not change what they expect.
- The new blueprint has no quiet hours of its own, and the import links in `README.md` and `docs/automations.md` point at the main branch (read). So from the merge on, a home on v12.1 that imports it is rung at night, before the release is out too. Say in its description which version it needs, and merge this group close to its release.
- The older blueprint keeps its own hours beside the form's. By reading, each message still comes once: what the form holds is fired after the blueprint's hours or is asked for at their end. The case to test is the same end for both, 07:00: the event and the blueprint's question fall in the same second. `Outbox.held_back` takes only what was told before the end, so a message told at 07:00 is not given twice (read).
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

## 8. One open point for the lead

The design says "target and quiet hours would need form fields, which are R13-MESSAGE-FORM's". The roster's note names only urgency and hours. This plan leaves the target in the blueprint.

## 9. The prototype's diff (on 0a45ec7175de)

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
