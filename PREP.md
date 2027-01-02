# R13-BACKUP-HEATER, prepared for the builder

Read at main 33fe6194ce, R13-HONEST-SAVING wip 13a949ad93, R13-MESSAGE-PATH wip 0a45ec7175, R13-SEAM-FEEDS wip 12ca8d0271. Marks: [M] measured here, [R] read in the code, [J] judgement.

## 1. What the group owes

Brief, whole: "What the electric heater costs, as one line of the same settlement and one row of the message table. No signal, no line." Size S, severity low, no design; findings, issues and carry are all empty in the roster. Two hand-overs stand in its predecessors' designs and are missing from that carry list:

- C1, design/r13-honest-saving: "The electric heater's own line joins as one more part, taken from 'Less electricity'. Carry: R13-BACKUP-HEATER."
- C2, design/r13-message-path: R13-BACKUP-HEATER owes one row of the message table.

The accepted idea (RULINGS.md 2026-12-31, judge card 19) is wider: "The month's page says how many hours it ran and the extra cost, and what would avoid it. If it runs in mild weather you hear the same day." See Q1.

## 2. Is it still true?

- C1: yes, at main and in flight. Honest-saving's head has the parts `cheaper_hours_sek`, `cooler_rooms_sek`, `stored_heat_sek`, `less_energy_sek` and no heater. [R]
- C2: yes. `messages.MESSAGES` has no row for it. [R]
- Main books heater kWh already, as `backup_heater`, `dhw_booster`, `immersion` (payload.py:164-173), cut out of the spot line by `pump_signals.resistive_carve_out` and printed on the receipt. That line is not "what the heater costs": only the draw over 1.15 times the nameplate counts. Compressor 1.5 kW and element 3 kW for one hour book 1.05 kWh of 3 at nameplate 3 kW, and nothing at nameplate 5 kW. [M] Nothing either with both flags on or without a power meter; it is priced at spot without the fee, and it is the whole cost, not the extra over the pump's. [R]
- NEW, F1: a running heater RAISES the published saving. `MonthlyLedger.meter_calibration` (ledger.py:801) divides metered kWh, the heater's included, by the plan's kWh, and `build_savings_row` scales the modelled thermostat with the result. Flat price 1, 720 h, plan 1.0 kW, thermostat 1.2 kW, a 3 kW element on top of an unchanged compressor; main and honest-saving's head print the same: [M]

      heater hours   calibration   published saving   heater's whole cost
        0            1.000         144.00               0
       11            1.046         150.60              33
       24            1.100         158.40              72
       72            1.300         187.20             216
      200            1.833         264.00             600

  The rise is (thermostat kWh / plan kWh - 1) x heater kWh x price, so it is a fall where the plan uses more than the thermostat. The month is made up: it proves the arithmetic, not how often a home meets it. REGISTER.json has no line with "calibrat"; the judge's own list was not searched.

## 3. The fix and its one owner

Owner of the figure: `ledger.py`. Use the kWh the settlement already cuts out (`Metered.resistive`). Do not measure the heater a second way: `PumpElectricHeat.split_draw` reads over the plan's ask, which #2729 showed is mostly compressor. [J]

One memo line `savings_heater`, booked per settled part: extra kWh = heater kWh x (1 - 1/COP of that step), money = extra kWh x the paid price `savings_actual` uses. One meta sum `electric_heater_hours`. The same line answers C1 and F1: the parts are worked out on the pump's own kWh and money, and the calibration leaves the line's kWh out. Months booked before have no such line and do not move.

With C1 alone, the 72 h month would show the heater at -144.00 beside "Less electricity" 331.20. With both it shows 158.40 and -144.00, saving 14.40. [M]

Builder's steps:
1. `ledger.py` and `coordinator.py` as in the sketch below. The coordinator gains two keys in the `priced` dict of `_accumulate_energy`; find it by `"scenario_pieces"`, other branches move it.
2. `payload.SavingsMonth`: `electric_heater_sek` and `electric_heater_hours`, both `NotRequired[float]`.
3. Card: one line in the parts table when `electric_heater_sek` is there. Label `savings.part_heater`: en "Electric heater, extra cost", sv "Elpatronens merkostnad", de "Heizstab, Mehrkosten", fi "Sähkövastuksen lisäkustannus", nb "Elkolbens merkostnad", da "Elpatronens merudgift". The figure is the extra, so do not reuse the receipt's label. Hours without money: show the hours.
4. `sensor.py` needs no edit: `_rows` hands `savings_months` through as it is. [R] The group then has no place in that file's order, and R13-INPUT-RANKING, which waits for it there, need not wait.
5. Message: a notice, not an event. Row `"heater_in_mild_weather": _notice("look", "pump")`. No row's prefix catches that id today, and without a row it falls to the group "other". Detector as in section 4, in `event_watch.py` once R13-SEAM-FEEDS has landed. It counts a cycle when `backup_heater` is True, it is mild outside (Q4), and no disinfection, boost, pump fault or reported capacity limit is on.
   - en "The electric heater runs in mild weather": "The heat pump's electric heater has been on for {hours} hours in the last day, at {outdoor} °C outside. In this weather the pump should manage alone. Check the heater's settings on the pump."
   - sv "Elpatronen går i milt väder": "Värmepumpens elpatron har varit på {hours} timmar det senaste dygnet, vid {outdoor} °C ute. I sådant väder ska pumpen klara sig själv. Kontrollera elpatronens inställningar på pumpen."
   - de, fi, nb, da: by the same pattern.

## 4. The failing tests, written out

They go to `tests/features_surface.py` or a sibling, never to the frozen `tests/features.py`. Run: `PYTHONPATH=tests:tests/hastub:custom_components python3 <file>`.

The money:

```python
from datetime import datetime, timedelta, timezone
from harness import Results
from heatpump_optimizer import ledger as _bh_ledger

R = Results("R13-BACKUP-HEATER")
# What the electric heater costs, as one part of the saving. A made-up month at a flat price of 1:
# plan 1.0 kW, thermostat 1.2 kW, COP 3, and a 3 kW element on top in the first hours.
_BH_T0 = datetime(2026, 11, 1, tzinfo=timezone.utc)
_BH_NOW = datetime(2026, 12, 15, tzinfo=timezone.utc)
_BH_PARTS = ("cheaper_hours_sek", "cooler_rooms_sek", "stored_heat_sek", "less_energy_sek", "electric_heater_sek")


def _bh_row(heater_hours, *, kwh=3.0, wood_heated=None, keys=True):
    book = _bh_ledger.MonthlyLedger()
    for h in range(720):
        runs = h < heater_hours
        pending = {"baseline_kw": 1.2, "power": 1.0, "stored_kw_th": 0.0, "comfort_kw": 0.0, "steady_cop": 3.0,
                   "grid_fee": 0.0, "spot_price": 1.0, "price": 1.0, "wood_heated": wood_heated}
        if keys:
            pending |= {"heater_on": runs, "heater_kwh": kwh if runs else 0.0}
        book.observe_spot_and_settle_savings(
            _BH_T0 + timedelta(hours=h), 1.0, pending, 1.0 + (kwh if runs else 0.0), 1.0)
    return _bh_ledger.build_savings_row(book, "2026-11", _BH_NOW), book


def _bh_is(row, key, want):
    return key in row and row[key] is not None and abs(row[key] - want) < 0.006


_bh_on, _bh_book = _bh_row(72)
R.check("the heater's extra kWh stay out of the calibration, so a running heater lowers the saving",
        _bh_is(_bh_on, "meter_calibration", 1.1) and _bh_is(_bh_on, "savings_sek", 14.40),
        f"calibration {_bh_on['meter_calibration']} saving {_bh_on['savings_sek']}")
R.check("the heater is one part: what it cost beyond the pump's own heat",
        _bh_is(_bh_on, "electric_heater_sek", -144.0) and _bh_is(_bh_on, "less_energy_sek", 158.40),
        f"heater {_bh_on.get('electric_heater_sek')} less {_bh_on.get('less_energy_sek')}")
R.check("the parts still sum to the saving, to the cent",
        "electric_heater_sek" in _bh_on
        and abs(sum(_bh_on.get(k, 0.0) for k in _BH_PARTS) - _bh_on["savings_sek"]) < 0.006,
        repr({k: _bh_on.get(k) for k in _BH_PARTS}))
R.check("the hours it ran, as read", _bh_is(_bh_on, "electric_heater_hours", 72.0),
        repr(_bh_on.get("electric_heater_hours")))
_bh_flag, _ = _bh_row(11, kwh=0.0)
R.check("a signal and no meter gives the hours and no money",
        _bh_is(_bh_flag, "electric_heater_hours", 11.0) and "electric_heater_sek" not in _bh_flag
        and _bh_is(_bh_flag, "savings_sek", 144.0), repr(_bh_flag.get("electric_heater_hours")))
_, _bh_wood = _bh_row(72, wood_heated=False)
_bh_free = _bh_wood.meter_calibration("2026-11", wood_free=True) or 0.0
R.check("the wood-free calibration leaves the heater out as well", abs(_bh_free - 1.1) < 1e-9, repr(_bh_free))
_bh_null, _ = _bh_row(0)
_bh_old, _ = _bh_row(0, keys=False)
_bh_moved = [k for k in _bh_null.keys() | _bh_old.keys() if _bh_null.get(k) != _bh_old.get(k)]
R.check("null: no heater, no key and no figure moved",
        not _bh_moved and not any(k.startswith("electric_heater") for k in _bh_null)
        and _bh_is(_bh_null, "savings_sek", 144.0), f"moved {_bh_moved}")
R.check("the memo is booked, and never a billed or an energy line",
        "savings_heater" in _bh_book.month_summary("2026-11")
        and "savings_heater" not in (*_bh_ledger.BILLED_LINES, *_bh_ledger.ENERGY_LINES))
```

Printed at honest-saving's head, then with the sketch:

```
=== R13-BACKUP-HEATER ===
  FAIL the heater's extra kWh stay out of the calibration, so a running heater lowers the saving  [calibration 1.3 saving 187.2]
  FAIL the heater is one part: what it cost beyond the pump's own heat  [heater None less 187.2]
  FAIL the parts still sum to the saving, to the cent  [{'cheaper_hours_sek': 0.0, 'cooler_rooms_sek': 0.0, 'stored_heat_sek': 0.0, 'less_energy_sek': 187.2, 'electric_heater_sek': None}]
  FAIL the hours it ran, as read  [None]
  FAIL a signal and no meter gives the hours and no money  [None]
  FAIL the wood-free calibration leaves the heater out as well  [1.3]
  ok   null: no heater, no key and no figure moved
  FAIL the memo is booked, and never a billed or an energy line
=== R13-BACKUP-HEATER ===
  ok   the heater's extra kWh stay out of the calibration, so a running heater lowers the saving
  ok   the heater is one part: what it cost beyond the pump's own heat
  ok   the parts still sum to the saving, to the cent
  ok   the hours it ran, as read
  ok   a signal and no meter gives the hours and no money
  ok   the wood-free calibration leaves the heater out as well
  ok   null: no heater, no key and no figure moved
  ok   the memo is booked, and never a billed or an energy line
```

The wiring, through the coordinator:

```python
from datetime import datetime, timezone
from harness import FakeEntry, FakeHass, Results
from heatpump_optimizer.accuracy import AccuracySample
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator
from heatpump_optimizer.pump_signals import PumpElectricHeat, PumpSignals

R = Results("R13-BACKUP-HEATER wiring")
_BH_W = datetime(2026, 2, 1, 12, 0, tzinfo=timezone.utc)


def _bh_settle(heat, metered_kw=6.9):  # nameplate 5 kW: the latch sits at 5.75 kW
    c = HeatPumpOptimizerCoordinator(FakeHass({}), FakeEntry(data={
        "tibber_token": "x", "weather_entity": "weather.home",
        "indoor_temp_entity": "sensor.indoor", "outdoor_temp_entity": "sensor.outdoor"}))
    c._immersion_active = True  # after R13-SEAM-FEEDS: c._immersion.active
    c._pump_signals = PumpSignals(electric_heat=heat)
    c._accumulate_energy(AccuracySample(when=_BH_W, actual_power_kw=metered_kw), 0.5, {
        "price": 2.5, "spot_price": 2.0, "grid_fee": 0.5, "space_power": 1.0, "dhw_power": 1.0, "when": _BH_W,
        "power": 2.0, "baseline_kw": 3.0, "steady_cop": 3.0, "stored_kw_th": 0.0, "comfort_kw": 0.0})
    hours = c._ledger.months["2026-02"]["meta"].get("electric_heater_hours", {}).get("sum", 0.0)
    return c._ledger.line("2026-02", "savings_heater"), hours


_bh_line, _bh_h = _bh_settle(PumpElectricHeat(backup_heater=True))
_bh_kwh = (6.9 - 5.75) * 0.5 * (1 - 1 / 3)
R.check("a settled interval books the heater's extra kWh at spot plus fee, and its hours",
        abs(_bh_line["kwh"] - _bh_kwh) < 1e-9 and abs(_bh_line["sek"] - _bh_kwh * 2.5) < 1e-9
        and abs(_bh_h - 0.5) < 1e-9, f"{_bh_line} hours {_bh_h}")
_bh_line, _bh_h = _bh_settle(PumpElectricHeat(backup_heater=True, dhw_booster=True))
R.check("both heaters on: the hours once, no kWh", _bh_line["kwh"] < 1e-9 and abs(_bh_h - 0.5) < 1e-9,
        f"{_bh_line} hours {_bh_h}")
_bh_line, _bh_h = _bh_settle(PumpElectricHeat(backup_heater=False, dhw_booster=False))
R.check("null: no heater on books nothing", _bh_line["kwh"] < 1e-9 and _bh_h < 1e-9, f"{_bh_line} hours {_bh_h}")
```

Printed at main, then with the sketch:

```
=== R13-BACKUP-HEATER wiring ===
  FAIL a settled interval books the heater's extra kWh at spot plus fee, and its hours  [{'kwh': 0.0, 'sek': 0.0} hours 0.0]
  FAIL both heaters on: the hours once, no kWh  [{'kwh': 0.0, 'sek': 0.0} hours 0.0]
  ok   null: no heater on books nothing
=== R13-BACKUP-HEATER wiring ===
  ok   a settled interval books the heater's extra kWh at spot plus fee, and its hours
  ok   both heaters on: the hours once, no kWh
  ok   null: no heater on books nothing
```

The message's detector, class and test:

```python
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from harness import Results
from heatpump_optimizer.drift import utc_elapsed_seconds


@dataclass
class HeaterInMildWeather:  # goes to event_watch.py
    """The space heater running where the pump should manage alone; kept a day, so the notice outlives the run."""

    ran_h: float = 0.0
    readings: int = 0
    last: datetime | None = None

    def observe(self, now: datetime, hours: float, runs: bool) -> bool:
        """Fold one cycle; True while the notice stands."""
        if self.last is not None and utc_elapsed_seconds(now, self.last) >= 86400.0:
            self.ran_h, self.readings, self.last = 0.0, 0, None
        if runs:
            self.ran_h, self.readings, self.last = self.ran_h + hours, self.readings + 1, now
        return self.readings >= 2 and self.ran_h >= 0.5


R = Results("R13-BACKUP-HEATER message")
_bh_w, _bh_t = HeaterInMildWeather(), datetime(2026, 11, 1, 12, tzinfo=timezone.utc)
_bh_one = _bh_w.observe(_bh_t, 2.0, True)
_bh_two = _bh_w.observe(_bh_t + timedelta(minutes=10), 1 / 6, True)
_bh_kept = _bh_w.observe(_bh_t + timedelta(hours=3), 0.25, False)
_bh_gone = _bh_w.observe(_bh_t + timedelta(hours=25), 0.25, False)
R.check("one reading says nothing; two do; the notice outlives the run and ends a day after it",
        not _bh_one and _bh_two and _bh_kept and not _bh_gone, repr((_bh_one, _bh_two, _bh_kept, _bh_gone)))
```

```
=== R13-BACKUP-HEATER message ===
  ok   one reading says nothing; two do; the notice outlives the run and ends a day after it
```

The sketch, a diff on honest-saving's head 13a949ad93:

```diff
diff --git a/custom_components/heatpump_optimizer/coordinator.py b/custom_components/heatpump_optimizer/coordinator.py
index cde2d9e22a..daf63207a8 100644
--- a/custom_components/heatpump_optimizer/coordinator.py
+++ b/custom_components/heatpump_optimizer/coordinator.py
@@ -7294,7 +7294,9 @@ class HeatPumpOptimizerCoordinator(DataUpdateCoordinator[Payload]):
             self._roll_month(part.when)
             spot = float("nan") if part.spot is None else part.spot
             priced = {**snapshot, "spot_price": part.spot, "grid_fee": part.fee, "scenario_price": part.scenario_price,
-                      "paid_pieces": part.priced(), "scenario_pieces": part.priced(scenario=True)}
+                      "paid_pieces": part.priced(), "scenario_pieces": part.priced(scenario=True),
+                      "heater_on": self._pump_signals.electric_heat.resistive_heat,
+                      "heater_kwh": metered.resistive[1] * fraction if metered else 0.0}
             # The månadsspot shadow column (#23) settles on the month's
             # average spot, so idle intervals sample it too.
             settled = self._ledger.observe_spot_and_settle_savings(part.when, spot, priced, part_kwh, part.hours)
diff --git a/custom_components/heatpump_optimizer/ledger.py b/custom_components/heatpump_optimizer/ledger.py
index d012b3c2d3..7992a589f4 100644
--- a/custom_components/heatpump_optimizer/ledger.py
+++ b/custom_components/heatpump_optimizer/ledger.py
@@ -124,6 +124,10 @@ MIN_CALIBRATION_KWH = 1.0
 #: pending snapshot's ``wood_heated`` False), booked on a wood house only: its
 #: month calibrates from this pair, which no fire moves (R10-SAV-METER-FLOOR).
 SAVINGS_WOOD_FREE_LINES = ("savings_plan_wood_free", "savings_actual_wood_free")
+# What the electric heaters bought beyond what the pump would have for the same heat: a memo of
+# ``savings_actual``, never billed, and kept out of the calibration.
+SAVINGS_HEATER_LINE = "savings_heater"
+HEATER_HOURS_META = "electric_heater_hours"
 
 #: A heat source's fuel against the saving (owner ruling, 2026-12-02): one
 #: line per source, ``FUEL_LINE_PREFIX`` plus its name, its modelled heat kWh
@@ -246,6 +250,8 @@ class SettleTerms(NamedTuple):
     export_price: float | None = None
     #: Wood did not heat it: the ``SAVINGS_WOOD_FREE_LINES`` pair books too.
     wood_free: bool = False
+    #: The electric heaters' share of the interval's metered kWh.
+    heater_kwh: float = 0.0
 
 
 class Metered(NamedTuple):
@@ -643,10 +649,12 @@ class MonthlyLedger:
         """
         if dt > 0:
             self.observe_meta_mean(when, SETTLED_HOURS_META, dt)
+            if pending.get("heater_on") or pending.get("heater_kwh"):
+                self.observe_meta_mean(when, HEATER_HOURS_META, dt)
         self.observe_meta_mean(when, SPOT_PRICE_META, spot)
         price, over = snapshot_price(pending, spot, "paid_pieces")
         first = "savings_baseline" not in self.months.get(month_key(when), {}).get("lines", {})
-        terms = SettleTerms(over, pending.get("pv_export_price"), pending.get("wood_heated") is False)
+        terms = SettleTerms(over, pending.get("pv_export_price"), pending.get("wood_heated") is False, pending.get("heater_kwh") or 0.0)
         settled = self.add_savings_settlement(
             when, actual_kwh=actual_kwh, spot=price, dt=dt,
             planned_kw=pending.get("power"), terms=terms,
@@ -704,13 +712,17 @@ class MonthlyLedger:
         actual = drawn(over, export_price, float(actual_kwh) / max(float(dt), 1e-9))
         book_priced(self, when, "savings_baseline", float(baseline_kw) * float(dt), base, export_price)
         book_priced(self, when, "savings_actual", float(actual_kwh), actual, export_price)
+        extra_kwh = _heater_extra_kwh(terms.heater_kwh, float(actual_kwh), steady_cop)
+        if extra_kwh > 0:
+            self.add(when, SAVINGS_HEATER_LINE, kwh=extra_kwh, sek=extra_kwh * actual[0])
         if calibrated and planned_kw is not None and np.isfinite(planned_kw):
             plan = drawn(over, export_price, float(planned_kw))[0]
             plan_kwh = float(planned_kw) * float(dt)
             self.add(when, SAVINGS_PLAN_LINE, kwh=plan_kwh, sek=plan_kwh * plan)
             if terms.wood_free:
                 self.add(when, SAVINGS_WOOD_FREE_LINES[0], kwh=plan_kwh, sek=plan_kwh * plan)
-                self.add(when, SAVINGS_WOOD_FREE_LINES[1], kwh=float(actual_kwh), sek=float(actual_kwh) * actual[0])
+                pump_kwh = float(actual_kwh) - extra_kwh
+                self.add(when, SAVINGS_WOOD_FREE_LINES[1], kwh=pump_kwh, sek=pump_kwh * actual[0])
         if stored_kw_th is not None and steady_cop is not None and np.isfinite(steady_cop):
             self.add(when, SAVINGS_STORED_LINE, kwh=float(stored_kw_th) * float(dt), sek=0.0)
             self.observe_meta_mean(when, STEADY_COP_META, max(float(steady_cop), 1e-3))
@@ -809,7 +821,8 @@ class MonthlyLedger:
         plan_kwh = self.line(month, plan_line)["kwh"]  # 0.0 where never booked
         if plan_kwh < MIN_CALIBRATION_KWH:
             return None
-        return self.line(month, actual_line)["kwh"] / plan_kwh
+        heater_kwh = 0.0 if wood_free else self.line(month, SAVINGS_HEATER_LINE)["kwh"]  # the pair books without it
+        return (self.line(month, actual_line)["kwh"] - heater_kwh) / plan_kwh
 
     def savings_months(
         self, now: datetime, *, wood_configured: bool = False, hybrid_configured: bool = False,
@@ -929,6 +942,25 @@ def book_metered(
             "total_cost": (space_kwh + dhw_kwh) * price}
 
 
+def _heater_extra_kwh(heater_kwh: float, actual_kwh: float, steady_cop: float | None) -> float:
+    """The heaters' kWh beyond what the pump would have drawn for the same heat, 0 without a COP."""
+    if heater_kwh <= 0 or steady_cop is None or not np.isfinite(steady_cop):
+        return 0.0
+    return min(heater_kwh, actual_kwh) * (1.0 - 1.0 / max(float(steady_cop), 1.0))
+
+
+def _heater_columns(ledger: MonthlyLedger, key: str, line_factor: float) -> SavingsMonth:
+    """The electric heaters' hours as read and their extra cost; no key where neither was booked."""
+    hours = (ledger.months[key].get("meta") or {}).get(HEATER_HOURS_META, {}).get("sum", 0.0)
+    sek = round(ledger.line(key, SAVINGS_HEATER_LINE)["sek"] * line_factor, 2)
+    row: SavingsMonth = {}
+    if hours > 0:
+        row["electric_heater_hours"] = round(float(hours), 1)
+    if sek > 0:
+        row["electric_heater_sek"] = -sek
+    return row
+
+
 def _room_share(ledger: MonthlyLedger, key: str) -> float:
     """The rooms' share of the month's metered kWh, 0 where none is booked."""
     rooms, water = (max(0.0, ledger.line(key, name)["kwh"]) for name in ("space", "dhw"))
@@ -990,12 +1022,15 @@ def build_savings_row(
         ledger.line(key, baseline_name)["kwh"], actual["kwh"])
     stated = None if old_basis or below_floor or unpriced else saved
     stored_sek, comfort_sek = round(stored_sek, 2), round(comfort_sek, 2)
+    extra |= _heater_columns(ledger, key, line_factor)
     if stated is not None:
         baseline = ledger.line(key, baseline_name)
-        hours = actual["kwh"] * baseline["sek"] / baseline["kwh"] - actual["sek"] if baseline["kwh"] > 0 else 0.0
-        fuel_off = stated + sum(extra.get("fuel_sek", {}).values())
+        heater, heater_sek = ledger.line(key, SAVINGS_HEATER_LINE), -extra.get("electric_heater_sek", 0.0)
+        pump_kwh, pump_sek = actual["kwh"] - heater["kwh"], actual["sek"] - heater["sek"]
+        hours = pump_kwh * baseline["sek"] / baseline["kwh"] - pump_sek if baseline["kwh"] > 0 else 0.0
+        fuel_off = stated + heater_sek + sum(extra.get("fuel_sek", {}).values())
         extra |= _saving_parts(fuel_off, round(hours * line_factor, 2), stored_sek, comfort_sek,
-                               actual_sek * _room_share(ledger, key))
+                               (actual_sek - heater_sek) * _room_share(ledger, key))
     return {
         "month": key,
         "baseline_sek": baseline_sek,
```

## 5. Traps

1. An id beginning `pump_` or `dhw_` is caught by those rows of `messages.MESSAGES`: the longest prefix wins.
2. `messages.STEADY` tells a "look" notice only after its cause has stood an hour. A cause that ends with the heater is never told, hence the day's memory.
3. Add the heater's extra back BEFORE the cap on "cooler rooms", or it cuts that part. The sketch does.
4. The memo never joins `BILLED_LINES` or `ENERGY_LINES`: it would be billed twice (R9-UX-6). It does reach the receipt's `lines` through `month_summary`; the card prints only names in `basis`, so it does not show. [R]
5. F1's fix reaches only the kWh the carve-out knows. A heater that stays under the threshold, or has no flag, still lifts the calibration.
6. After F1 the whole extra is charged to the plan, though a thermostat might have called the heater too in the coldest hours. The saving then errs to the low side.
7. Flags are read when a cycle closes and go unknown after 30 minutes without a report (ruled; #4493 stays closed): hours are a lower bound where a pump reports only on change.
7b. The month that is open at the upgrade is corrected only from then on: its earlier heater hours stay in the calibration.
8. The COP is the plan step's (`steady_cop`). Without one, no money is booked, only hours.
9. Ratchets have no headroom: `build_savings_row` must not gain branches (hence `_heater_columns`), `add_savings_settlement` no parameter (hence the field on `SettleTerms`), and the two lines in `coordinator.py` must be paid for.
10. No heater: no key in the row and no figure moved. The null check pins it; golden files must stay byte for byte.
11. If the same element is also set up as the home's second heat source, its cost could stand in two parts. Not examined.

## 6. Waits for

- R13-HONEST-SAVING: `_saving_parts`, the row's keys, the card's parts table. The sketch is cut against its head.
- R13-MESSAGE-PATH: the table; under it R13-SEAM-NOTICES and R13-CARD-HELPERS.
- R13-SEAM-FEEDS, in practice: `_immersion_active` becomes `_immersion.active`, and `event_watch.py` is the detector's home.
- R13-DAY-RECORD respells the carve-out call in `_accumulate_energy`: re-find it, do not carry the old text.

Left out, because a branch in flight changes it: the latch's names, the fee arithmetic in `book_metered` (honest-saving), and where notices are raised (R13-SEAM-NOTICES).

## 7. Questions for the lead, each with a default

- Q1: hours and "what would avoid it" are in the accepted idea and not in the brief. Default: hours yes, advice no.
- Q2: F1 moves a published total. Default: build it here as its own commit, closed months unchanged. Until it is answered, do not ship C1 alone.
- Q3: the heater's kWh are a lower bound. Default: keep the carve-out, and let the docs say "at least".
- Q4: what is mild? `const.py` has no such limit. Default: 5 degrees or more outside, space heater only, not the tank booster.

## 8. Left

Not run: any suite, gate, type check or the existing tests over the edited functions. Not read: the card's and the docs' sentences about the parts. Searched for heater hand-overs: eight of the separate designs (hybrid-source, look-back, one-record, first-hour, hot-water-step, hot-water-wish, input-ranking: none; day-record: only the respelled call in the first four matches). The other 49 separate designs were searched too: no new hand-over. The help page (help-page-v3) will say whether the heater is on now and does not price it; input-ranking names the file order; power-loop names existing code; message-path-wip has one matching line, read only in part (its hand-over is C2).
