"""The COP learner's own classes in the order ThermalLearning._fold_cop calls them (release and fold, owed_scale, judge_floor, walk_ratio,
judge_ratio, fold), one row an interval, in seconds: no coordinator, no optimizer. Power meter, no heat reading, configured scale 1.0.
Plants: heat (delivers the heat the plan priced: draws ask x scale / TRUE), power (draws GAIN x ask), own (draws OWN kW whatever is asked).
Both trees: PYTHONPATH=custom_components:tests:tests/hastub, this file's first argument is the scenario:
  restart  <true> <intervals a day> <days> <comma list of days between restarts, 0 never> [seeds]
  replaced <true> <gain>            30 days of pump A, then 60 of pump B, with and without other limits
  kinds    <summer|winter> <true> <comma list of the hot water's own power, in shares of 2.4 kW, 0: it delivers the heat asked> <flat|moving|plan180|plan300>
           (plan180, plan300: the running steps the real plan gave a 180 and a 300 litre tank over two summer days at spot prices)
  maximum  <true> <share of a day's intervals asked at the maximum> <days> [seeds]
  scatter  <true> <comma list of the draw's scatter, one standard deviation> <days> [seeds]
  cycling  <true> <comma list of litres between pump and house> <fixed|inverter> <days> [seeds]   (a thermostat's own on and off, 5 K, minute by minute)
  two      <true> <scatter of heating> <scatter of hot water> <days between restarts, 0 never> <summer days> <winter days> [hot water asks: moving|flat|max] [seeds]
           (both kinds deliver the heat asked; 4 hot-water intervals a day, 26 of heating in winter)
  season   <true> <swing, a share> <period, days> <days> [seeds]   (the entered curve is off by more in cold weather than in warm)
  walked   <power|heat> <gain or true> <comma list of scales v12.0.0 had learned> <days> [intervals a day]
  step     <comma list of true before:true after> <days before> <days after> [seeds]   (another pump, a flow temperature set otherwise)
  apart    <true of heating> <true of hot water> <comma list of days, heating season first> [hot-water intervals a day] [seeds]
  any of them with real as the last word: the real coordinator, its stores and its order of calls (real_house.py)"""
import sys
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace
import numpy as np
import homeassistant.util.dt  # noqa: F401
from heatpump_optimizer import accuracy as acc, const, draw_range as dr, flow_meter as fm
import heatpump_optimizer as pkg

T0, NAME = datetime(2027, 1, 5, tzinfo=timezone.utc), pkg.__file__.split("/")[-4]
TOP, CONFIGURED, NOISE = 3.0, 1.0, 0.02


def const_of(name):
    for mod in (const, acc, fm):
        if hasattr(mod, name):
            return float(getattr(mod, name))
    from heatpump_optimizer import thermal_learning
    return float(getattr(thermal_learning, name))


ALPHA, STEP = const_of("COP_LEARNING_ALPHA"), const_of("COP_LEARNING_MAX_STEP")


def limits(top=TOP):
    return SimpleNamespace(min_electrical_power=0.2 * top, max_electrical_power=top, nameplate_power_floor_kw=top / 3, flow_lift_power_floor_kw=0.2 * top)


class House:
    def __init__(self, seed=1, top=TOP):
        self.cop, self.draw, self.scale, self.folds, self.p = acc.MeasuredCop(), dr.DrawRange(), CONFIGURED, 0, limits(top)
        self.rng, self.first, self.n = np.random.default_rng(seed), None, 0

    def restart(self):
        self.cop, self.draw = acc.MeasuredCop.from_dict(self.cop.as_dict()), dr.DrawRange.from_dict(self.draw.as_dict())

    def _fold(self, row):
        target = fm.cop_evidence(3.0, row.asked_kw, row.drawn_kw, None, row.cop_scale, None)[1]
        self.scale = float(np.clip(fm.cop_scale_step(self.scale, target, ALPHA, STEP), 0.5, 1.6))
        self.folds += 1

    def cycle(self, now, ask, drew, hot=False):
        """One interval: the plan asked ``ask`` at the scale in force and ``drew`` was metered."""
        self.n += 1
        drew *= 1 + NOISE * self.rng.standard_normal()
        drew = min(drew, self.p.max_electrical_power)
        dr.fold(self.draw, drew, (0.0, ask) if hot else (ask, 0.0), self.p, frozen=False, distorted=False, defrost=False)
        priced = self.scale
        for row in self.cop.release(self.draw, self.p, now, False):
            self._fold(row)
        owed = self.cop.owed_scale(lambda: CONFIGURED, now, True)
        if owed is not None:
            self.scale = owed
        self.cop.refusal = acc.MeasuredCop.judge_floor(ask, drew, self.p, self.draw, False, False)
        if self.cop.refusal is None:
            row = acc.CopInterval(ask, drew, (3.0, hot, None), priced, now)
            self.cop.refusal = self.cop.judge_ratio(self.cop.walk_ratio(row.ratio), row, self.p, self.draw, False)
            if self.cop.refusal is None:
                self._fold(row)
        if self.first is None and self.cop.scale_response != "pending":
            self.first = self.n, self.cop.scale_response

    def state(self):
        return f"scale {self.scale:.3f}, verdict {self.cop.scale_response}, window {dr.ask_evidence(self.draw)}, folds {self.folds}"


def ask_of(h, a_day_share_at_max=0.0):
    """What the plan asks: 1.0 to 2.6 of 3 kW, or the maximum."""
    top = h.p.max_electrical_power
    return top if h.rng.random() < a_day_share_at_max else float(h.rng.uniform(0.34, 0.86) * top)


def restart(true, a_day, days, periods, seeds=2):
    for period in periods:
        for seed in range(1, seeds + 1):
            h, path, low, high = House(seed), [], 9.0, 0.0
            for i in range(int(days * a_day)):
                if period and i and i % max(1, int(round(period * a_day))) == 0:
                    h.restart()
                ask = ask_of(h)
                h.cycle(T0 + timedelta(days=i // a_day, minutes=30 * (i % a_day)), ask, ask * h.scale / true)
                if i >= (days - 5) * a_day:
                    low, high = min(low, h.scale), max(high, h.scale)
                if i % (10 * a_day) == 10 * a_day - 1:
                    path.append(round(h.scale, 3))
            print(NAME, f"heat-led, true {true}, {a_day} intervals a day, restart every {period or 'never'} d, seed {seed}: each 10 days {path}, "
                  f"last 5 days {low:.3f}-{high:.3f}; {h.state()}; first verdict (interval, which) {h.first}", flush=True)


def replaced(true, gain):
    for a, b in (("power", "heat"), ("heat", "power")):
        for move in (True, False):
            h, path, was = House(), [], ""
            for i in range(90 * 30):
                if i == 30 * 30:
                    was = h.state()
                    h.restart()
                    if move and hasattr(h, "config"):
                        h.restart(heat_pump_max_power=TOP + 1.5)
                    elif move:
                        h.p = limits(TOP + 1.5)
                ask = ask_of(h)
                kind = a if i < 900 else b
                h.cycle(T0 + timedelta(days=i // 30, minutes=30 * (i % 30)), ask, ask * h.scale / true if kind == "heat" else gain * ask)
                if i >= 900 and i % 300 == 299:
                    path.append(round(h.scale, 3))
            print(NAME, f"pump A {a}-led, pump B {b}-led (true {true}, gain {gain}), limits changed {move}: A ends at [{was}]; B each 10 days {path}; {h.state()}", flush=True)


PLANS = {"plan180": [0.72, 0.36, 0.49, 0.36, 0.36, 1.13, 0.36, 0.42, 0.61, 0.92, 0.46, 0.59, 1.32, 0.36, 0.49, 0.36, 0.36, 1.13, 0.36, 0.42, 0.61, 0.92, 0.46, 0.59],
         "plan300": [1.43, 0.36, 0.51, 1.99, 0.36, 0.44, 0.8, 0.46, 0.61, 2.4, 0.52, 0.51, 1.99, 0.36, 0.44, 0.8, 0.46, 0.61]}


def kinds(order, true, shares, asks):
    runs, k = 4 if asks not in PLANS else len(PLANS[asks]) // 2, 0
    for share in shares:
        h, path, marks, day = House(), [], [], 0
        for phase, days in ([("dhw", 60), ("heat", 60)] if order == "summer" else [("heat", 60), ("dhw", 120)]):
            for _ in range(days):
                space = 26 if phase == "heat" else 0
                for i in range(space + runs):
                    hot = i >= space
                    if hot:
                        ask = PLANS[asks][k % len(PLANS[asks])] if asks in PLANS else (0.8 if asks == "flat" else 1.0 if asks == "max" else h.rng.uniform(0.5, 0.9)) * TOP
                        k += 1
                        drew = share * 0.8 * TOP if share else ask * h.scale / true
                    else:
                        ask = ask_of(h)
                        drew = ask * h.scale / true
                    h.cycle(T0 + timedelta(days=day, minutes=30 * i), float(ask), drew, hot)
                day += 1
                if day % 10 == 0:
                    path.append(round(h.scale, 3))
            marks.append(f"after {phase}: {h.state()}")
        print(NAME, f"{order} first, space heat-led (true {true}), hot water at its own {2.4 * share:.2f} kW, {asks} asks: each 10 days {path}; {marks}", flush=True)


def maximum(true, share, days, seeds=3):
    for seed in range(1, seeds + 1):
        h, path = House(seed), []
        for i in range(days * 30):
            ask = ask_of(h, share)
            drew = min(ask * h.scale / true, TOP)
            h.cycle(T0 + timedelta(days=i // 30, minutes=30 * (i % 30)), ask, drew)
            if i % 150 == 149:
                path.append(round(h.scale, 3))
        print(NAME, f"heat-led, true {true}, {share} of the intervals at the maximum, seed {seed}: each 5 days {path}; {h.state()}{watch(h)}; first verdict {h.first}", flush=True)


def contrasts_of(h):
    """Every pair's contrast, kept beside the learner's own list (head only)."""
    kept, cls = [], getattr(acc, "ScaleDither", None)
    if cls is None or not hasattr(cls, "take"):
        return kept
    real = cls.take

    def take(row, *args, **kw):
        n = len(h.cop.probe.dither.contrasts)
        real(h.cop.probe.dither, row, *args, **kw)
        kept.extend(h.cop.probe.dither.contrasts[n:])
    h.cop.probe.dither.take = take
    return kept


def line(h, path, kept, what):
    c = f"; {len(kept)} pairs, mean contrast {np.mean(kept):.2f} (1 follows the heat, 0 does not, 0.5 decides)" if kept else ""
    print(NAME, f"{what}: each 10 days {path}; {h.state()}; first verdict {h.first}{c}", flush=True)


def scatter(true, sds, days, seeds=3):
    global NOISE
    for sd in sds:
        NOISE = sd
        for seed in range(1, seeds + 1):
            h, path = House(seed), []
            kept = contrasts_of(h)
            for i in range(days * 48):
                ask = ask_of(h)
                h.cycle(T0 + timedelta(minutes=30 * i), ask, ask * h.scale / true)
                if i % 480 == 479:
                    path.append(round(h.scale, 3))
            line(h, path, kept, f"heat-led, true {true}, scatter {sd}, seed {seed}")


def cycling(true, litres, kind, days, seeds=2):
    """The heat the plan priced leaves the water; the pump holds it within 5 K by its own thermostat."""
    global NOISE
    NOISE, cop = 0.0, 3.5
    for volume in litres:
        for seed in range(1, seeds + 1):
            h, path, band, e, on, ratios = House(seed), [], volume * 1.163e-3 * 5.0, 0.0, False, []
            kept = contrasts_of(h)
            for i in range(days * 48):
                ask = ask_of(h)
                need = ask * h.scale * cop  # kW of heat, what the plan priced
                used = 0.0
                for _ in range(30):
                    on = True if e <= 0.0 else False if e >= band else on
                    kw = 0.0 if not on else TOP if kind == "fixed" else min(TOP, max(0.5 * TOP, need / (cop * true)))
                    e += (kw * cop * true - need) / 60
                    used += kw / 30
                ratios.append(used / (ask * h.scale / true))
                h.cycle(T0 + timedelta(minutes=30 * i), ask, used)
                if i % 480 == 479:
                    path.append(round(h.scale, 3))
            line(h, path, kept, f"heat-led {kind} pump on its own thermostat, {volume:.0f} l, true {true}, seed {seed}, scatter of the half-hour draw {np.std(ratios):.2f} round {np.mean(ratios):.2f}")


def parts(h):
    """What each question stands at, on a tree that asks two."""
    asks = getattr(h.cop, "asks", None)
    if asks is None:
        return ""
    return "; " + ", ".join(f"{n}: {p.response}, base {None if p.base is None else round(p.base, 3)}, runs {p.running}, pairs {len(p.dither.contrasts)}"
                            for n, p in (("heating", asks.space), ("hot water", asks.hot_water))) + f", held {len(h.cop.held)}"


def two(true, sd_space, sd_hot, period, summer, winter, asks="moving", seeds=2):
    global NOISE
    for seed in range(1, seeds + 1):
        h, path, day, k, at_end = House(seed), [], 0, 0, []
        for phase, days in (("summer", summer), ("winter", winter)):
            for _ in range(days):
                space = 26 if phase == "winter" else 0
                if period and day and day % period == 0:
                    h.restart()
                for i in range(space + 4):
                    hot = i >= space
                    NOISE = sd_hot if hot else sd_space
                    share = h.rng.uniform(0.3, 0.8) if asks == "moving" else 0.7 if asks == "flat" else 1.0
                    ask = float(share * TOP) if hot else ask_of(h)
                    h.cycle(T0 + timedelta(days=day, minutes=30 * i), ask, min(TOP, ask * h.scale / true), hot)
                day += 1
                if day % 10 == 0:
                    path.append(round(h.scale, 3))
            at_end.append(f"{phase} ends: folds {h.folds}{parts(h)}")
        print(NAME, f"true {true}, scatter heating {sd_space} hot water {sd_hot}, hot-water asks {asks}, restart each {period or 'never'} d, seed {seed}: each 10 days {path}; {at_end}", flush=True)


def season(true, swing, period, days, seeds=3):
    """A heat-led pump whose entered curve is off by more in cold weather than in warm: the true scale swings round the mean."""
    for seed in range(1, seeds + 1):
        h, path, worst = House(seed), [], 0.0
        for i in range(days * 30):
            now_true = true * (1 + swing * np.sin(2 * np.pi * i / (30.0 * period)))
            ask = ask_of(h)
            h.cycle(T0 + timedelta(days=i // 30, minutes=30 * (i % 30)), ask, ask * h.scale / now_true)
            if i >= 30 * period:
                worst = max(worst, abs(float(np.log(h.scale / now_true))))
            if i % 300 == 299:
                path.append(f"{h.scale:.3f}/{now_true:.2f}")
        print(NAME, f"heat-led, true {true} +-{swing:.0%} each {period:.0f} d, seed {seed}: each 10 days scale/true {path}; worst after the first period {worst:.3f}; {h.state()}{watch(h)}; first verdict {h.first}", flush=True)


def walked(kind, number, starts, days, a_day=30, seeds=1):
    """The first start of this tree on what v12.0.0 had learned: kind power (number: the gain) or heat (number: the true scale)."""
    for start in starts:
        for seed in range(1, seeds + 1):
            h, path = House(seed), []
            if hasattr(h, "updated"):
                h.updated(start)
            else:
                h.scale = start
            for i in range(days * a_day):
                ask = ask_of(h)
                h.cycle(T0 + timedelta(days=i // a_day, minutes=30 * (i % a_day)), ask, ask * h.scale / number if kind == "heat" else number * ask)
                if i % (5 * a_day) == 5 * a_day - 1:
                    path.append(round(h.scale, 3))
            print(NAME, f"{kind}-led ({number}), updated at scale {start}, seed {seed}: each 5 days {path}; {h.state()}{watch(h)}; first verdict {h.first}", flush=True)


def watch(h):
    """The passive watch's state, on a tree that has one."""
    e = getattr(h.cop, "echo", None)
    if e is None or not hasattr(e, "began_scale"):
        return ""
    r = lambda v: None if v is None else round(v, 3)  # noqa: E731
    return f"; watch: echo {r(e.echo)}, began {r(e.began_scale)}/{r(e.began_ratio)}, now {r(e.scale)}/{r(e.ratio)}, rows {e.rows}, reseeded {e.reseeded}"


def step(pairs, before, after, seeds=2, a_day=30, stored=False):
    """A heat-led pump whose true scale steps once, from a to b, and stays: another pump, a flow temperature set otherwise, a nominal COP typed anew."""
    for a, b in pairs:
        for seed in range(1, seeds + 1):
            h, path, was = House(seed), [], None
            if stored:
                h.updated(a)
            for i in range((before + after) * a_day):
                now_true = a if i < before * a_day else b
                if i == before * a_day:
                    was = round(h.scale, 3)
                ask = ask_of(h)
                h.cycle(T0 + timedelta(days=i // a_day, minutes=30 * (i % a_day)), ask, ask * h.scale / now_true)
                if i >= before * a_day and (i + 1 - before * a_day) % (5 * a_day) == 0:
                    path.append(round(h.scale, 3))
            print(NAME, f"heat-led, true {a} for {before} d ({'stored by v12.0.0' if stored else 'learned'} {was}), then {b}, seed {seed}: each 5 days after {path}; {h.state()}{watch(h)}", flush=True)


def apart(true, true_hot, seasons, hot_day=4, seeds=2):
    """Both kinds deliver the heat asked, each with its own true scale (radiators at 50 C beside a tank the model prices right)."""
    for seed in range(1, seeds + 1):
        h, path, day, err, rows = House(seed), [], 0, 0.0, 0
        for k, days in enumerate(seasons):
            for _ in range(int(days)):
                space = 26 if k % 2 == 0 else 0
                for i in range(space + hot_day):
                    hot = i >= space
                    ask = float(h.rng.uniform(0.3, 0.8) * TOP) if hot else ask_of(h)
                    if not hot:
                        err, rows = err + abs(float(np.log(h.scale / true))), rows + 1
                    h.cycle(T0 + timedelta(days=day, minutes=30 * i), ask, min(TOP, ask * h.scale / (true_hot if hot else true)), hot)
                day += 1
                if day % 5 == 0:
                    path.append(round(h.scale, 3))
        print(NAME, f"heat-led, heating true {true}, hot water true {true_hot}, seasons {seasons} (heating first), seed {seed}: each 5 days {path}; "
              f"mean error while heating {err / max(rows, 1):.3f}; {h.state()}{watch(h)}", flush=True)


if "real" in sys.argv:
    sys.argv.remove("real")
    sys.modules["m6"] = sys.modules[__name__]
    from real_house import RealHouse

    class House(RealHouse):  # noqa: F811
        def __init__(self, seed=1, top=TOP):
            super().__init__(seed, top)
A = sys.argv[2:]
nums = lambda s: [float(x) for x in s.split(",")]  # noqa: E731
if sys.argv[1] == "restart":
    restart(float(A[0]), int(A[1]), int(A[2]), nums(A[3]), int(A[4]) if len(A) > 4 else 2)
elif sys.argv[1] == "replaced":
    replaced(float(A[0]), float(A[1]))
elif sys.argv[1] == "kinds":
    kinds(A[0], float(A[1]), nums(A[2]), A[3])
elif sys.argv[1] == "season":
    season(float(A[0]), float(A[1]), float(A[2]), int(A[3]), int(A[4]) if len(A) > 4 else 3)
elif sys.argv[1] == "step":
    step([tuple(float(x) for x in q.split(":")) for q in A[0].split(",")], int(A[1]), int(A[2]), int(A[3]) if len(A) > 3 else 2, stored="stored" in A)
elif sys.argv[1] == "apart":
    apart(float(A[0]), float(A[1]), nums(A[2]), int(A[3]) if len(A) > 3 else 4, int(A[4]) if len(A) > 4 else 2)
elif sys.argv[1] == "walked":
    walked(A[0], float(A[1]), nums(A[2]), int(A[3]), int(A[4]) if len(A) > 4 else 30)
elif sys.argv[1] == "two":
    two(float(A[0]), float(A[1]), float(A[2]), int(A[3]), int(A[4]), int(A[5]), A[6] if len(A) > 6 else "moving", int(A[7]) if len(A) > 7 else 2)
elif sys.argv[1] == "scatter":
    scatter(float(A[0]), nums(A[1]), int(A[2]), int(A[3]) if len(A) > 3 else 3)
elif sys.argv[1] == "cycling":
    cycling(float(A[0]), nums(A[1]), A[2], int(A[3]), int(A[4]) if len(A) > 4 else 2)
else:
    maximum(float(A[0]), float(A[1]), int(A[2]), int(A[3]) if len(A) > 3 else 3)
