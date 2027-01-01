#!/usr/bin/env python3
"""D6-s6 harness: does the German title of the set-up check's building question state the direction of what was measured?

Metric: raised "building" questions whose German title says the house loses LESS heat than the answers give while the
  learned scale production judged says it loses MORE. The rule raises at both ends of the learner's range.
Key: setup_check.building's delivered Verdict.value against the delivered de.json title.
Run:  PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s6/h_building_title_direction.py
Expected (exact): questions_raised=2, german_title_contradicts=1, english_title_contradicts=0.
Perturbation: --perturb reads the title as "Das Haus verliert Waerme nicht so, wie die Hausangaben sagen"; the number goes to 0.
Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894; machine: cloud container, 4 cores, Linux, CPython 3.14.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import json, sys, time
sys.path[:0] = [os.getcwd(), "tests/hastub", "tests"]
_c0, _t0 = time.process_time(), time.thread_time()
import harness  # noqa: F401  (registers the package)
from heatpump_optimizer import const, setup_check

title = {lang: json.load(open(f"custom_components/heatpump_optimizer/translations/{lang}.json"))
         ["issues"]["setup_check_building"]["title"] for lang in ("de", "en")}
if "--perturb" in sys.argv:
    title["de"] = "Das Haus verliert Waerme nicht so, wie die Hausangaben sagen"
says_less = {"de": "nicht so viel" in title["de"], "en": "not lose as much" in title["en"]}
raised = [v for scale in (const.HOUSE_HEAT_LOSS_SCALE_MIN, 1.0, const.HOUSE_HEAT_LOSS_SCALE_MAX)
          for v in setup_check.building(setup_check.Evidence(c={}, entity={}, loss_answered=True, loss_scale=scale))
          if v.state == setup_check.QUESTION]
wrong = {lang: sum(says_less[lang] and v.value > 1.0 for v in raised) for lang in title}
print("INFO", title, [setup_check.measured(v) for v in raised])
print(f"RESULT questions_raised={len(raised)} count")
print(f"RESULT german_title_contradicts={wrong['de']} count")
print(f"RESULT english_title_contradicts={wrong['en']} count")
cpu, thr = time.process_time() - _c0, max(time.thread_time() - _t0, 1e-9)
print(f"RESULT thread_factor={cpu / thr:.3f}")
print(f"RESULT load1={os.getloadavg()[0]:.2f}")
print("RESULT swapins=" + next(l.split()[1] for l in open("/proc/vmstat") if l.startswith("pswpin ")) + " count")
