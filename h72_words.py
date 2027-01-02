"""The finder's h72 span (#5132) with and without the two state changes the pump's mode entity fires, as watch_plant hands them on.
cwd: the group's tree. HEARD=1 delivers hot water at minute 10 and heating at minute 25 to ModeDwell.hear. 2 kWh fall in the first half hour."""
import os, sys
sys.path[:0] = [os.getcwd(), os.path.dirname(os.path.abspath(__file__))]
import h72_heard as h
for on_time in (True, False):
    r = h._run_span(same_cycle_tick=on_time)
    print(f"words heard {bool(os.environ.get('HEARD'))}, counter {'on time' if on_time else 'one read late'}: {r}")
