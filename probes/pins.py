"""The pins of this group alone: usage pins.py <tree>"""
import os, sys, time
t = sys.argv[1]
sys.path[:0] = [t + "/tests/hastub", t + "/tests", t + "/custom_components"]
os.chdir(t)
began = time.process_time()
import guard_pins
got = guard_pins._r13_solve_record_pins()
for k, v in got.items():
    print("ok  " if v else "FAIL", k)
print("PINS", len(got), "failed", sum(not v for v in got.values()), "cpu", round(time.process_time() - began, 1))
