"""D4-k2 A / F3 seam: an ordered numeric pair saved inverted with no error key.

Measures: on every config-flow numeric page and every options page, each pair
of NumberSelector fields whose keys differ only by a swap in PAIR_SWAPS
(min<->max, start<->end, night<->day) -- the rule that enumerates the seams.
For each pair the low member is posted at the highest value both selectors
admit and the high member at the lowest (each inside its own range, so the
selector cannot refuse it), through the page's data_schema then its step.
A pair counts as ``accepted`` when the page saves (no error key re-rendered).
Seam consequence for the accepted ones (instrumented production symbol
freq_control:FrequencyMap.observe): 200 readings 30..110 Hz at 0.04 kW/Hz
folded under the range the options entry STORED after the save; the count of
readings the map keeps.

Count's key: the page result (form-with-errors vs saved) and the stored
options the save wrote; never the field names alone.

Run:  PYTHONPATH=tests/hastub python3 dev/audit/rounds/r12pre/D4-k2/A/inverted_pairs.py
      ... --perturb-drop-power-check   (config_flow._power_errors -> {}: the
      three heat_pump_min/max_power pairs lose their check; accepted must rise by 3)
Baseline 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674, Linux sandbox.
Expected at baseline: pairs=14 caught=13 accepted=1 folded_under_saved=0 folded_under_ordered=200.
RESULT lines: pairs, caught, accepted, folded_under_saved, folded_under_ordered,
thread_factor, load1, swapins.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _drive import *  # noqa: E402,F403
from unittest import mock  # noqa: E402
from heatpump_optimizer.freq_control import FrequencyMap  # noqa: E402

PAIR_SWAPS = (("_min_", "_max_"), ("_min", "_max"), ("min_", "max_"), ("start", "end"), ("night", "day"))
CONFIG_PAGES = ("temperature", "building_extras", "thermal", "zones", "dhw", "weather_sensitivity", "building_describe", "quick_setup")


def partner(key, names):
    for low, high in PAIR_SWAPS:
        if low in key:
            other = key.replace(low, high)
            if other != key and other in names:
                return other
    return None


def fold(hz_min, hz_max):
    fm = FrequencyMap()
    kept = 0
    for i in range(200):
        hz = 30.0 + 80.0 * i / 199
        before = sum(int(e[1]) for e in fm.buckets.values())
        fm.observe(hz, 0.04 * hz, hz_min, hz_max)
        kept += sum(int(e[1]) for e in fm.buckets.values()) > before
    return kept


def main():
    t0, c0 = time.time(), time.process_time()
    pages = [("config", s) for s in CONFIG_PAGES] + [("options", p.step) for p in cf._OPTION_PAGES]
    pairs = caught = accepted = 0
    folded_saved = folded_ordered = None
    for tag, step in pages:
        fl = new_config() if tag == "config" else new_options()
        schema = run(getattr(fl, f"async_step_{step}")(None)).get("data_schema")
        nums = {k: v for _s, k, _m, v in fields(schema) if kind(v) == "NumberSelector"}
        for low, sel in nums.items():
            high = partner(low, nums)
            if high is None:
                continue
            a = min(sel.config.get("max", 1e9), nums[high].config.get("max", 1e9))
            b = max(sel.config.get("min", -1e9), nums[high].config.get("min", -1e9))
            if a <= b:
                print(f"  {tag}/{step} {low}/{high}: ranges admit no inversion")
                continue
            pairs += 1
            fl = new_config() if tag == "config" else new_options()
            outcome = submit(fl, step, {low: a, high: b})
            if outcome[0] == "error":
                caught += 1
                print(f"  caught   {tag}/{step} {low}={a} {high}={b} -> {sorted(set(outcome[1].values()))}")
                continue
            accepted += 1
            stored = fl._entry.options if tag == "options" else fl._data
            print(f"  ACCEPTED {tag}/{step} {low}={a} {high}={b} -> {outcome}; stored {low}={stored.get(low)} {high}={stored.get(high)}")
            if "freq" in low:
                folded_saved = fold(stored.get(low), stored.get(high))
                folded_ordered = fold(stored.get(high), stored.get(low))
    print(f"RESULT pairs={pairs} count")
    print(f"RESULT caught={caught} count")
    print(f"RESULT accepted={accepted} count")
    print(f"RESULT folded_under_saved={folded_saved} readings")
    print(f"RESULT folded_under_ordered={folded_ordered} readings")
    footer(t0, c0)


if __name__ == "__main__":
    if "--perturb-drop-power-check" in sys.argv:
        with mock.patch.object(cf, "_power_errors", lambda *a, **k: {}):
            main()
    else:
        main()
