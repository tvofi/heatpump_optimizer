"""Stress the optimizer across realistic combinations, and check the economics.

    PYTHONPATH=tests/hastub python tests/stress.py

The other suites each answer a narrow question. `validate.py` checks a fixed
list of scenarios, `golden.py` checks that behaviour has not *changed*, and
`features.py` checks each module in isolation. None of them asks the question
that actually matters:

    across the whole space of houses, seasons, tariffs and feature
    combinations a real user might have, does this thing behave sensibly?

So this sweeps a combinatorial matrix and asserts the invariants that must hold
everywhere. Failures here are the interesting ones: they are conditions nobody
thought to write a scenario for.

Three families of check:

* **Physical.** Power within bounds, temperatures finite, tank never boiled,
  energy conserved between the schedule and the slot summaries. A violation is
  unambiguously a bug.
* **Economic.** Cheaper than a thermostat when there is price spread to exploit;
  never worse than one; costs reconcile with the schedule. These are the claims
  the integration makes, checked rather than assumed.
* **Comfort.** The floor is respected to within the tolerance the soft penalty
  allows, and hot water is available when it was promised. A cheaper plan that
  is colder is not a better plan.
"""
from __future__ import annotations

import array
import ast
import concurrent.futures
import contextlib
import copy
import dataclasses
import gc
import inspect
import io
import itertools
import json
import os
import re
import resource
import shutil
import subprocess
import sys
import tempfile
import textwrap
import time
import tracemalloc
import warnings
from datetime import datetime, timedelta

from harness import Results
from profiles import solve_inputs  # noqa: E402
# The recorded-number barrier every ratchet shares (#1583's review).
from structure import cap_problem

# Pinned BEFORE numpy is imported, because OpenBLAS reads these once when
# the library loads and ignores them afterwards. harness only imports
# stdlib, so this is still the first chance.
#
# Two reasons, and the second is the one that bites. time.process_time()
# sums CPU over every thread in the process, and OpenBLAS worker threads
# SPIN-WAIT rather than sleep: measured on this box, one reference solve
# burned 349.6 ms of process CPU for 105.0 ms of this thread's CPU -- a
# thread factor of 3.33, nearly all of it threads busy-waiting on 96-element
# vectors no BLAS should have bothered to thread. That inflates the number
# the solve-time guard budgets, and it inflates it by an amount that depends
# on how many cores are idle, which is exactly the load-dependence the guard
# exists to remove. Pinning makes process CPU mean work done again.
#
# And it makes the budgets portable: a runner with a different core count
# would otherwise record a different thread factor for identical work, so
# ratios calibrated on one machine would be wrong on another.
#
# setdefault, not assignment: an operator investigating threading can still
# override from the environment, and the guard's own parallelism check will
# then tell them what it did to the measurement. Numerics are unaffected --
# the drift gate's numeric probe hashes identically at one, two and default
# threads on this build.
for _threads in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
                 "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_threads, "1")

import numpy as np
from scipy.optimize import minimize

from profiles import DT, SOLVE_SHAPES, house, prices, weather
from heatpump_optimizer import mixing_valve, zone_groups, zone_physics
from heatpump_optimizer import work as solve_work
from heatpump_optimizer import optimizer as optimizer_module
from heatpump_optimizer.valve_store import SecondSource
from heatpump_optimizer.thermal_model import WeatherSeries
from heatpump_optimizer import pv as pv_model

# ===========================================================================
# The solve-time guard: relative to this machine, not to a stopwatch
# ===========================================================================
#
# This check used to compare every scenario's solve against an absolute
# millisecond budget (STRESS_SOLVE_BUDGET_MS). An absolute budget cannot
# tell "this change made the solver slower" from "this machine is busy",
# and only the first of those is a bug. On a shared box it answers the
# second one: the check has failed five times in one day for load it could
# not see, twice needing a hand-built interleaved A/B against a pristine
# main to prove the branch innocent, and once failing on pristine main with
# WORSE timings than the branch under test. A guard that fires on the
# machine's mood is not a guard; it is a tax on every reader of its output.
#
# Two changes, and the first matters more than the second.
#
# THE CLOCK. The budgets are denominated in CPU time, not wall clock.
# Wall clock counts time spent waiting for a busy machine; CPU time counts
# work done. Measured on this box by putting three extra CPU hogs on it
# while re-solving the same scenario:
#
#     scenario wall time   1694 ms -> 5224 ms   (3.08x)
#     scenario CPU time    1044 ms -> 1038 ms   (0.99x)
#
# One of those two numbers is about the code and the other is about the
# neighbours. result.solve_time_ms is the wall-clock one, so stress.py
# times the solve itself with time.process_time() and budgets that. This
# is the whole trick; everything below is refinement.
#
# THE RULER. CPU time still depends on how fast the machine is, which is
# why an absolute CPU budget would go wrong on a slow CI runner in the
# same way an absolute wall budget goes wrong on a busy one. So it is
# normalised: immediately before each scenario's solve this file times a
# REFERENCE SOLVE -- a fixed, seeded L-BFGS-B minimisation over a 96-step
# vector, built out of the same numpy shapes and operations the optimizer's
# own objective uses -- and budgets the ratio between them. Two properties
# make it the right ruler:
#
#   * It is defined HERE, in the test suite, not in custom_components. No
#     change to the integration can make it slower or faster, so it never
#     moves for the reason the guard is watching for.
#   * It is the same kind of work the solver does -- bounded L-BFGS-B over
#     a small dense vector with a Python objective -- so CPU contention,
#     thermal throttling and a noisy neighbour move it and the real solve
#     together.
#
# A ruler has to be steadier than what it measures, and the first version
# of this one was not: see reference_solve for the measurements that sized
# it. On the same three-hog experiment the two ratios behaved like this:
#
#     wall-clock ratio     3.0 -> 6.4   (2.12x -- absorbs only part of it)
#     CPU-time ratio       2.9 -> 3.0   (1.03x)
#
# which is why the check is denominated in CPU. A wall-clock ratio was
# tried first and rejected on this evidence rather than on taste.
#
# There are two relative checks, because they catch different things.
#
#   * Per scenario: a solve fails when it exceeds STRESS_SOLVE_RATIO times
#     STRESS_SOLVE_WOBBLE times the reference measured alongside it
#     (median of a short trailing window, so a single hiccup in either
#     direction cannot decide the run). The wobble is the measured CI
#     expansion when the tiny reference does not scale with a real solve.
#     This catches one scenario going pathological. Its budget has
#     to be wide enough for the most expensive scenario in the sweep, so
#     the cheap ones sit far under it -- which is exactly the weakness the
#     old absolute budget had, for the same reason.
#   * Whole sweep: total solve time against total reference time, under
#     STRESS_SWEEP_RATIO. Totals average the per-scenario spread away, so
#     this margin is far tighter, and it is what notices a change that
#     made everything moderately slower -- the regression that would
#     otherwise hide under a budget sized for the worst case.
#
# Load lifts the reference and both budgets with it. A solver that
# genuinely got slower does not lift the reference at all, so the ratios --
# and only the ratios -- blow up. That is exactly the question worth asking.
#
# The absolute ceiling stays as a backstop, and stays on the WALL clock,
# because the thing it is there to catch -- a solve that has stopped
# converging and will never return -- is a wall-clock problem. It is
# deliberately far above anything load can produce: it exists for a hung
# solve, not for a busy afternoon, and it is no longer the primary signal.
#
# For scale, from a real run of this file on unmodified code, on a
# four-CPU box carrying five other test suites: the dearest scenario took
# 87 977 ms of wall clock against the 90 000 ms absolute budget the release
# gate passes in. Two seconds of headroom, on code that had changed
# nothing. That is the false failure this rewrite removes, caught in the
# act.
#
# STRESS_SOLVE_BUDGET_MS is retired. It is still read, and a run that sets
# it says so loudly, because the old value would otherwise look like it was
# still doing something.

#: A scenario may cost this many times the reference solve's CPU.
#:
#: DERIVED, not chosen. Every budget in this file now sits at the GEOMETRIC
#: MIDPOINT between what the sweep costs today and the smallest regression
#: the gate is required to see (DETECTION_TARGET, below): a budget of
#: sqrt(DETECTION_TARGET) x the measured cost leaves the same ratio-margin
#: against a false failure as against missing that regression. At
#: DETECTION_TARGET = 2 the multiplier is 1.41421.
#:
#: The measurement, five consecutive runs of the sweep on one Apple M1
#: 8-core with the box verified exclusive by process count (no other
#: tests/*.py running), load1 1.56-2.60, thread factor 1.000 on every run:
#: the worst scenario is shoulder/tariff+pv+cycle at a mean 553.04x its
#: reference, sd 4.40, cv 0.80 %. 1.41421 x 553.04 = 782.11. The budget
#: therefore stands 52 standard deviations above a clean run and 37 below a
#: doubled one, and the smallest uniform regression it can see is 1.414x.
#:
#: It replaces 1400, which was sized when the two dearest scenarios cost
#: 655x and 662x. The batched jacobian then made every combination 10-20x
#: cheaper and nobody re-derived the ceiling, so by v6.3.x it stood at 2.8x
#: the worst observed cost and an injected exact 2x regression passed it
#: untouched (#287). The detection check at the end of the sweep exists so
#: that cannot happen quietly again.
#:
#: RE-DERIVED for #1208 (owner override, issue comment 5748462577,
#: 2026-09-20: "But I want you to implement it with budget raise.").
#: Polish-every-candidate adds up to three full-budget restarts inside the
#: candidate loop, and a restart that descends anew costs a solve's worth
#: of evaluations on the dearest scenarios, so the 782.11 floor refused
#: the branch at 886x-1106x. Three consecutive clean sweeps at the #1208
#: head (this box, load1 5-10, thread factor 1.000) measured the dearest
#: scenario, shoulder/tariff+pv+cycle, at 1106.2x / 965.9x / 1071.7x its
#: beside-it reference -- mean 1047.93x, so the floor was 1482.00.
#:
#: RE-DERIVED again for R9 F2.5, which made the dearest scenarios 5-6x
#: cheaper by batching the capacity-tariff twin (the plan is bit-identical
#: everywhere, 0 of 51 scenarios re-planned). The 1482.00 floor then stood
#: at 8x the dearest observed cost -- the same quiet-blindness shape that
#: replaced 1400 above -- and the 2x-detection check refused it. Three
#: sweeps at the F2.5 head (hpo-ci Linux container, CPython 3.14, one of
#: them under the closure recorder's audit hook) measured the dearest
#: scenario, shoulder/tariff+cycle, at 185.4x / 160.9x / 171.4x its
#: beside-it reference -- mean 172.58x. Applying this file's own rule,
#: sqrt(DETECTION_TARGET) x the measured mean, the floor is
#: 1.41421 x 172.58 = 244.07: 41 % over the mean sample and 29 % under a
#: doubled one. The budget table is re-recorded in the same change (its
#: dearest recorded ratio is now 185.44, and the wobble cap below requires
#: the live ceiling, 244.07 x 1.10 = 268.5x, to stay under 2 x 185.44,
#: which it does).
#:
#: RE-SCALED for R11-D0-SOLVER-BASINS-P2: the two-zone DHW path's first space
#: solve refines seven starts, not five (D0-s1-01). One 4-core Linux box read
#: the dearest scenario, shoulder/tariff+pv+cycle, at 189.58x on main and
#: 273.53x on the branch, a factor of 1.4428: 244.07 x 1.4428 = 352.15. The
#: budget table's DHW rows are scaled by each row's own factor in the same
#: change, and its space rows, which the branch does not reach, stay put.
#:
#: RE-DERIVED for R13-SEAM-SPEED, whose starts descend in one batch. The
#: dearest scenario is now winter/1z/space/valve-hybrid. 3 sweeps on one
#: 16-core Linux box of the kind where the reference solve runs fastest read it
#: at 165.4x / 140.9x / 145.3x, a mean of 150.53x; main reads 191x and
#: 208x there, and another kind of processor reads 87x to 94x. This file's rule
#: gives 1.41421 x 150.53 = 212.88, where 352.15 stood.
SOLVE_BUDGET_RATIO = float(os.environ.get("STRESS_SOLVE_RATIO", "212.88"))

#: The reference solve (96-element L-BFGS) does not scale with a real
#: ``optimize()`` call. On CI ubuntu-latest that inflates the observed
#: ratio when the ruler is at the fast end of its own spread. Measured
#: 2026-09-05 on consecutive main pushes of the same tree:
#: ``shoulder/tariff+pv+cycle`` at 775.5x (pass, ref 52.3 ms) vs 808.2x
#: and 817.7x (fail, ref 42.7-43.7 ms) against this 782.11 ceiling.
#: 817.7 / 782.11 = 1.046. 1.10 covers that expansion with 5 % spare and
#: keeps the live ceiling (860x) under ``DETECTION_TARGET`` times the
#: dearest recorded ratio (2 x 546.76 = 1094), so the 2x detection
#: check still binds. The 782.11 constant stays the M1 derivation.
#: (For #1208 the floor is 1482.00 and the live ceiling 1630x; the
#: budget table is re-recorded in the same change, so the dearest
#: recorded ratio is again the branch's own measured cost and the same
#: 2x-detection inequality holds -- see SOLVE_BUDGET_RATIO above.)
SOLVE_RATIO_WOBBLE = float(os.environ.get("STRESS_SOLVE_WOBBLE", "1.10"))


def live_solve_budget_ratio() -> float:
    """The ceiling the sweep compares each scenario to, this run.

    ``SOLVE_BUDGET_RATIO`` is the M1-derived detection floor. This is
    that floor times the measured CI ruler-vs-real expansion.
    """
    return SOLVE_BUDGET_RATIO * SOLVE_RATIO_WOBBLE

#: The whole sweep may cost this many times the reference work timed
#: alongside it. Totals average the per-scenario spread away -- and average
#: the ruler's own noise away with it, over fifty-odd samples -- so this is
#: the steadiest number the run produces: cv 0.61 % over the same five runs
#: (0.12 % against the trailing median rather than the raw samples). It is what catches a change
#: that made everything moderately slower, which is the shape a solver
#: regression usually has.
#:
#: Same derivation: 1.41421 x the measured mean of 94.9804 = 134.32, which
#: is 67 standard deviations above a clean run. The 450 it replaces came
#: with its own instruction -- "deliberately generous for a first release of
#: this check ... tighten it once a few runs' aggregate ratios are on
#: record". Five runs are now on record and this is that tightening.
#:
#: One thing this figure is NOT: a verdict on #291. This sweep ratio is
#: 94.98 against 52.67 at the round-2 baseline, and the difference is the
#: two-zone DHW solve getting 2.33x slower. Sizing the budget on today's
#: cost is correct -- today's cost is what the gate has to watch for change
#: -- but it does bake that regression into the baseline, which is why #291
#: is tracked separately and must be judged on its own evidence, not on
#: this file's silence.
#: Re-derived with R9 F2.5's budget table by the same rule: the table's
#: mean recorded ratio is 37.08x, so 1.41421 x 37.08 = 52.44 keeps the
#: same margin over the mean sample the 134.32 derivation held over its
#: 94.98.
#: Re-scaled with SOLVE_BUDGET_RATIO for R11-D0-SOLVER-BASINS-P2: the same box
#: read the whole sweep at 49.63x on main and 64.87x on the branch, so
#: 52.44 x 64.87 / 49.63 = 68.54.
SWEEP_BUDGET_RATIO = float(os.environ.get("STRESS_SWEEP_RATIO", "68.54"))

#: Backstop only: a solve this slow is pathological whatever the machine is
#: doing -- a non-converging objective, not a busy box.
SOLVE_CEILING_MS = float(os.environ.get("STRESS_SOLVE_CEILING_MS", "600000"))

#: The size of regression this gate is REQUIRED to be able to see, and the
#: reason every budget below is a measured figure rather than a comfortable
#: one. Each budget is checked against this run's own observed cost at the
#: end of the sweep (see the detection check): a budget more than this many
#: times what the run actually cost cannot detect a regression of this size,
#: and fails the run. That is the half of the question every check here used
#: to leave out -- "is it slower than the budget" was asked, "could the
#: budget ever notice" was not, and the answer was no: at 1400x/450x against
#: an observed 553x/95x the two global checks could see 2.53x at best, and
#: with #145's x3 per-scenario table the whole gate could see 2.09x. An
#: injected exact 2x tripped none of the three (#287). Together with the budget checks themselves this pins every
#: observed figure into (budget / DETECTION_TARGET, budget]; widening a
#: budget to make a red run pass now turns the run red here instead.
DETECTION_TARGET = float(os.environ.get("STRESS_DETECTION_TARGET", "2.0"))

#: Per-scenario budgets (D9-03). The single SOLVE_BUDGET_RATIO above has to
#: clear the dearest scenario in the sweep (553.04x its reference on this
#: box today, against 3.05x for the cheapest -- a 181-fold spread), which
#: means the cheapest one -- a few multiples -- could regress by three
#: orders of magnitude and still pass: exactly the hole the old absolute
#: budget had, rebuilt one level up. Each scenario therefore carries its OWN
#: budget, recorded in tests/stress_budgets.json as a clean run's ratio
#: against the reference solve (a pure work ratio: the reference is timed on
#: the same machine, in the same run, so the number travels). A scenario may
#: cost this many times its own recorded ratio.
#:
#: STAYS AT 3.0, and the attempt to tighten it is the useful part of the
#: record. On one machine this number could be 1.4142 -- the same sqrt(2)
#: derivation as the two budgets above, and over five clean consecutive
#: sweeps it would have been comfortable: the median scenario's ratio has a
#: cv of 0.44 %, the 90th percentile 0.73 %, the noisiest single scenario
#: (winter/1z/dhw) 6.04 %, and the largest deviation of any scenario from
#: its own five-run mean was +10.8 %.
#:
#: It does not survive a second machine, and the reason is not noise. CI
#: ran shoulder/tariff+cycle at 352.7x its reference against a recorded
#: 154.4x -- 2.28x the work, on a runner whose own reference solve was
#: steady at 51.4 / 52.1 / 59.3 ms over 58 samples with a thread factor of
#: 1.000 on both sides. A steady ruler and 2.3x the work means the SOLVE
#: was different: the multi-start method landed in another basin and did
#: more iterations, which floating-point differences between platforms can
#: decide. The same family swings the other way too -- against a table
#: recorded elsewhere, winter/tariff measured 1.435x its record here and
#: shoulder/tariff+cycle 0.865x.
#:
#: So a per-scenario budget cannot be both portable and under 2x: some
#: scenarios' cost is bimodal across platforms. 3.0 covers the measured
#: 2.28x with 31 % to spare. What carries the 2x detection instead is the
#: SWEEP budget, which averages the basin flips away -- 94.98x here, 77.96x
#: and 84.02x on two CI runners, all far under its 134.32 -- and that is
#: what makes the gate's smallest detectable UNIFORM regression 1.42x
#: rather than the 2.09x it was. A single scenario doubling on its own is
#: caught at 3.0x, and honestly recorded as such.
SCENARIO_BUDGET_FACTOR = float(os.environ.get("STRESS_SCENARIO_FACTOR", "3.0"))
#: ...and a scenario that has become CHEAPER than its record by more than
#: this factor makes the table stale-high: a later regression back to the
#: old cost would pass unnoticed. Like the golden-claims file, the table is
#: re-recorded deliberately (`--record-budgets`), not inherited.
#:
#: Raised 3.0 -> 3.5 on 2026-09-05 after CI ubuntu-latest ran
#: shoulder/tariff+cycle at 162.6x then 159.0x vs the recorded 520.2x
#: (3.20-3.27x cheaper). The same runner already sits at 2.28x on the
#: expensive side of this label (see SCENARIO_BUDGET_FACTOR); the cheap
#: side is the same bimodal machine, not a plan change. Re-record is
#: refused. SCENARIO_BUDGET_FACTOR and SOLVE_BUDGET_RATIO stay put.
SCENARIO_STALE_FACTOR = float(os.environ.get("STRESS_STALE_FACTOR", "3.5"))
#: The SINGLE-SCENARIO detection statistic (#346), measured in SOLVER WORK
#: rather than in CPU time -- and the first per-scenario number in this
#: file that was allowed to sit under DETECTION_TARGET
#: (SCENARIO_KERNEL_FACTOR below, added for round-5 D9-07, is the second).
#:
#: SCENARIO_BUDGET_FACTOR above cannot be tightened, and its own comment is
#: the record of why: CI ran shoulder/tariff+cycle at 2.28x its recorded
#: cost on a ruler that was steady to a millisecond, because the multi-start
#: solver landed in another basin. #371 then measured that no value of that
#: factor moves this file's detection floor at all, and closed. So a 2x
#: regression confined to ONE scenario passed the whole gate: an injected
#: 1.99x tripped 0 of 38 checks, because 1.99 < 3.0 and the sweep budget is
#: a MEAN that divides one scenario's doubling by fifty-one.
#:
#: Three CPU-denominated candidates were measured on the audit box before
#: this one, and all three failed on this box's own numbers -- the measured
#: spreads are in the PR for #346:
#:
#:   * the per-scenario CPU ratio, repeated: identical work (bit-identical
#:     objective, so the same iterates) cost 1.10x to 1.44x of itself over
#:     six consecutive solves. A 1.5x factor has 4 % of margin over that;
#:   * the same ratio normalised by the sweep's own median, which does
#:     remove the up-to-1.7x compression of the reference solve between
#:     machines: over three clean sweeps it still ranged 0.60x to 1.81x,
#:     with a run-to-run spread of 2.03x on one scenario;
#:   * CPU per solver evaluation, which cancels a basin flip but also
#:     cancels the injection the finding is written against -- calling
#:     optimize() twice doubles the evaluations with it.
#:
#: What is stable is the COUNT. The solver's evaluations are integers
#: produced by the iterate path, not by the machine: over the six repeats
#: above every scenario's count was bit-identical, spread 1.000, while its
#: CPU moved by up to 44 %. A count carries no ruler, so it cannot compress
#: between an M1 and a runner, and it cannot drift with a core's clock. That
#: is what makes a factor under DETECTION_TARGET defensible here when three
#: attempts at one in CPU were not.
#:
#: 1.5, not 1.05: the count is exact on one machine but the iterate path is
#: not identical across platforms -- floating-point differences can add or
#: drop a line-search step, which is the same mechanism that makes strict
#: golden mode non-reproducible off the recording machine (tests/README.md).
#: 1.5 leaves 50 % for that and still sees the 1.99x the finding injected;
#: the detection check below holds it under DETECTION_TARGET so it cannot be
#: widened past the thing it exists to catch.
#:
#: The COUNT has two channels since #1229, judged against this one factor.
#: The second exists because the evaluation count is blind to work that
#: changes no answer: running the batched finite-difference gradient twice
#: returns the same gradient, adds no scipy evaluations and leaves every
#: plan bit-identical -- measured at 1.0000x of the evaluation count --
#: while the kernel does twice the simulating (1.9868x of the simulate
#: count on the probe case; round-5 D9-01's harness measured both). So
#: SolverWork also counts simulate step-equivalents (one per
#: simulate_step call, rows x steps per simulate_trajectory_batch call,
#: charged what the batch replaces), and the checks below judge both
#: channels. Every argument above for trusting a count over a clock
#: applies to this one unchanged: it is an integer the production path
#: produces and the machine does not touch.
#:
#: 1.80, not 1.5, since #1208 (owner override, issue comment 5748462577,
#: 2026-09-20: "But I want you to implement it with budget raise.").
#: Polish-every-candidate runs one extra full-budget restart per solved
#: candidate inside the loop, so an UNCHANGED plan legitimately costs the
#: evaluations and simulate steps of those restarts. Measured at the
#: #1208 head on the dev box (three clean sweeps against the merge-base
#: baseline captured beside each run), the worst unchanged-plan ratios
#: were flat/1z/space 658/426 = 1.54x and typical_slab/shoulder 846/490 =
#: 1.73x on the evaluation channel, the same two scenarios at the same
#: 1.54x/1.73x on the simulate channel (integer counts, deterministic per
#: tree pair). The first CI run of PR #1282 (head 317d46e, job 106089813679)
#: then measured the same check on its own runner pair at
#: winter/tariff+cycle and winter/tariff+pv+cycle 906/504 = 1.80x solver
#: evaluations and 4219392/2347584 = 1.80x simulate step-equivalents, on
#: an unchanged plan (objective 218.3908665 both sides) -- the runner's
#: float environment makes the polish loop iterate more on those two
#: bimodal scenarios than the dev box does, which is exactly the
#: platform-variance headroom the original 1.5-vs-1.05 ruling reserved
#: this factor's slack for. 1.80 covers the runner-measured worst with
#: nothing spare and stays under DETECTION_TARGET, so a 2x regression
#: confined to one scenario is still seen on both channels; the 1.5x
#: history above is the pre-#1208 record of the same argument.
SCENARIO_WORK_FACTOR = float(os.environ.get("STRESS_WORK_FACTOR", "1.80"))
#: The kernel-cost twin of the factor above (round-5 D9-07): what the two
#: simulate seams cost in CPU per call, judged against the baseline
#: captured beside this run. Both channels above are integers the machine
#: does not touch, which is what lets SCENARIO_WORK_FACTOR sit under
#: DETECTION_TARGET; kernel CPU seconds are NOT machine-independent --
#: identical work cost 1.10x to 1.44x of itself over six consecutive
#: solves on one box (the #346 measurement that rejected every solve-wide
#: CPU statistic) -- so this one is never judged against the recorded
#: table, where the same scenario reads 1.435x its record on one machine
#: and 0.865x on another (the bimodality SCENARIO_BUDGET_FACTOR records),
#: but against the baseline that solved the same scenarios on this
#: machine minutes ago. 1.80 clears the measured same-box movement with
#: 25 % to spare, and what it sees that no count can: an exact 2x of
#: PER-CALL kernel cost -- D9-07's injection, both seams run twice per
#: call -- leaves both count channels at 1.0000x and the plan
#: bit-identical while the seams' own time doubles, so the signal sits at
#: 2.0x = 1.11x over this factor, the same razor SCENARIO_WORK_FACTOR
#: rides for the 2x work injection. The whole-SOLVE CPU cannot carry this
#: check at any factor: the same 2x injection moved solve CPU only
#: 1.49-1.54x (the seams are about half the solve), inside the 1.44x
#: clean movement -- #346's refusal of solve-wide CPU holds unchanged
#: here. Count growth the counts themselves vouch for is divided out
#: before the comparison (kernel_cost_over_verdict), so #1208's restarts,
#: which legitimately sit at 1.80x of both counts on an unchanged plan,
#: do not false-red. Two growths that each stay under their own factor multiply
#: (D9-s3-76). Over a kind of house the time itself is held to 1.41x
#: (judge_kind_time); one scenario may still take 1.80 x 1.41 = 2.5x the time
#: where its kind's sum does not show it.
SCENARIO_KERNEL_FACTOR = float(os.environ.get("STRESS_KERNEL_FACTOR", "1.80"))
#: How far this run's objective value may sit from the recorded one and
#: still count as the same basin, relative.
#:
#: This is the hinge, so it is worth saying what it separates, and the
#: separation was measured rather than assumed. A performance regression
#: does not move the plan -- if it did the golden gate would fail first, and
#: that is a different failure with a different owner. A multi-start basin
#: flip does move it, because a different local minimum is the whole reason
#: _multi_start_minimize exists. Below both sits the last-decimal drift of
#: the SAME basin re-evaluated on another platform, which tests/README.md
#: records as why strict golden mode does not reproduce off the recording
#: machine.
#:
#: Fifteen genuine basin changes were executed on shoulder/cycle to size
#: this, by perturbing the multi-start guess through the production symbol
#: _price_guess_weights (reversed, flat, alternating, ramped, rolled, and
#: six random starts). Every one landed in a different minimum, and the
#: objective moved by 4.41e-5 to 2.24e-3 relative -- the SMALLEST of them,
#: a random start that also did 1.28x the work, is the number that sets
#: this constant.
#:
#: 1e-6 sits 44x under that smallest measured flip and three or more orders
#: over same-basin float drift. 1e-4, the first value tried here, would have
#: read that 4.41e-5 flip as the same basin and judged its 1.28x as a
#: regression; 1e-9 would read float drift as a flip and quietly empty the
#: check, which SCENARIO_WORK_MIN_COVERED then refuses to let happen
#: silently.
#:
#: Since #387 both objectives being compared are COMPUTED, in one process
#: tree on one machine, so two unchanged solves agree bit for bit and the
#: tolerance is not carrying a platform difference any more. It is carrying
#: the last-decimal move an unrelated production change on the branch can
#: make to a solve whose plan is otherwise the same one -- the same width,
#: for a smaller job, which is why it did not need re-sizing.
SCENARIO_BASIN_TOLERANCE = float(
    os.environ.get("STRESS_BASIN_TOLERANCE", "1e-6")
)
#: ...and the floor under how many scenarios the work check must still
#: COVER, or it is reported blind instead of passing on whatever is left. A
#: check that silently narrows to the scenarios that happen to still agree
#: is a check that reports success for doing nothing, which this file has
#: shipped five times.
#:
#: WHAT IT COUNTS CHANGED IN #387; THE NUMBER DID NOT. It used to count
#: scenarios whose objective matched a RECORDED basin, which made it a
#: statement about the runner rather than about the branch. The table held
#: two basins for each bimodal scenario -- this box and one CI runner --
#: and a third runner model reaches a third basin for ALL of them at once,
#: leaving 51 - 22 = 29 covered, eleven under this floor, on every machine
#: not already in the table. Main went red on two of the four full-scope
#: pushes after #378 (runs 33840988749 and 33841375106 red, 33840144200 and
#: 33847813156 green) on commits whose only differences were in docs/,
#: .claude/ and tools/ -- inert, unreachable from the solver, so the code
#: under test was identical and the runner was the variable.
#:
#: The 22 that flipped were exactly the 22 the table gave a second basin,
#: because they share ONE cause: the CPU model and its BLAS kernels
#: choosing which multi-start basin a solve falls into. They move as a
#: cohort, so the eleven scenarios of slack this floor was sized with --
#: "a third platform may hold a third basin FOR SOME SCENARIO" -- never
#: existed. Recording the new basins does not close it either: the
#: ubuntu-latest fleet is not enumerable, and each new runner model
#: contributes another basin for all 22.
#:
#: It now counts scenarios whose plan is unchanged against the BASELINE
#: CAPTURED BESIDE THIS RUN (capture_baseline_work). Both halves solve on
#: the same machine with the same BLAS, so the runner's basin choice
#: cancels instead of being enumerated, and what is left uncovered is a
#: scenario THIS BRANCH re-planned -- a statement about the diff, and the
#: same population tests/env_drift.py already makes a branch claim. 40 of
#: 51 stays the number: a branch that has moved a dozen plans has moved the
#: ground this check stands on and should be told the check no longer
#: covers most of the sweep, rather than shown a green tick.
#:
#: NON-TUNABLE, by the #387 ruling on its sixth acceptance criterion (issue
#: comment 5541519696). The floor's job -- telling a branch that has
#: re-planned more than eleven of the fifty-one that the check no longer
#: covers most of the sweep -- does not depend on being tunable, and an
#: environment override is reachable from a workflow `env:` line, a
#: runner-level variable or a helper script without ever appearing in a PR
#: body where a human would see it. So this is a literal, not a read.
SCENARIO_WORK_MIN_COVERED = 40


def coverage_floors(
    table: dict, n_population: int, n_sweep: int
) -> tuple[int, int, str | None]:
    """``(work_floor, calls_floor, cites)``: the two coverage floors, one rule.

    The literal above, or the owner's override for THIS branch -- a committed
    ``coverage_floor_override`` entry in the budget table that may only LOWER
    the floor, must cite the ruling that sanctioned it, and is ignored in
    favour of the stricter literal when malformed (``cites`` is None then).
    The production-call check's floor is the same share of its population
    (one scenario per family) as the work floor is of the sweep, rounded up,
    so an override reaches both checks or neither: a re-plan the owner
    sanctioned for the solver-work floor re-plans the same families under
    the production-call meter (#201 comment 6240984157, step 3).

    An override may also carry ``calls_floor``, the production-call floor as
    measured, for when the share of the work floor rounds above it; it may
    only lower that floor below the share of the override's own work floor,
    so withdrawing it never lowers the floor, and a malformed one is the
    share rule.
    """
    def share(f: int) -> int:
        return -(-n_population * f // n_sweep)

    def lowers(v: object, literal: int) -> bool:
        return (isinstance(v, int) and not isinstance(v, bool)
                and 0 < v < literal)

    floor, cites = SCENARIO_WORK_MIN_COVERED, None
    override = table.get("coverage_floor_override")
    if isinstance(override, dict):
        ov_floor, ov_cites = override.get("floor"), override.get("cites")
        if (lowers(ov_floor, SCENARIO_WORK_MIN_COVERED)
                and isinstance(ov_cites, str) and ov_cites.strip()):
            floor, cites = ov_floor, ov_cites
            ov_calls = override.get("calls_floor")
            if lowers(ov_calls, share(floor)):
                return floor, ov_calls, cites
    return floor, share(floor), cites

#: The baseline half of the solver-work comparison: the tree this run's
#: counts are judged against. GOLDEN_REF, because this is the same question
#: tests/env_drift.py asks about the same pair of trees -- tests/run.sh
#: exports it, and .github/workflows/tests.yml sets it to the pull
#: request's merge base, or to HEAD^1 on a push to main.
WORK_DRIFT_REF = os.environ.get("GOLDEN_REF") or "origin/main"

#: A floor under the per-scenario budget, for a machine whose cheap
#: scenarios are noisy enough that the factor above cannot hold them.
#:
#: RETIRED to 0.0, on measurement. It was 10.0, sized against "a scenario
#: recorded at 2x is not failed for normal solver jitter at 2.5x" -- a
#: plausible worry, and false here. At 10.0 with the factor at 1.4142 the
#: floor, not the factor, would be the budget for every scenario recorded
#: below 7.07x: TEN of the fifty-one, the cheapest of them recorded at
#: 3.05x and therefore free to cost 3.3x its record before failing. That is
#: the D9-03 hole -- a budget wide enough for the dearest scenario applied
#: to the cheapest -- rebuilt at the bottom of the table. And the jitter it
#: guards against is not there: the five-run cv of those ten scenarios is
#: 0.44-5.16 %, no worse than the sweep's median, so the factor clears them
#: by eight to ninety standard deviations on its own. Cheap does not mean
#: noisy on this box; summer/1z/space, the cheapest at 3.05x, has a cv of
#: 0.45 %.
#: The knob stays, at zero, for a machine that measures otherwise -- but it
#: has to be set from a measured spread, and the detection check refuses a
#: floor that would blind a scenario to a DETECTION_TARGET-fold regression.
SCENARIO_BUDGET_FLOOR_RATIO = float(
    os.environ.get("STRESS_SCENARIO_FLOOR", "0.0")
)

#: Memory instrumentation (D9-04). tracemalloc slows allocation-heavy code,
#: so it must never run inside the timed sweep; the memory pass re-runs
#: every recorded scenario afterwards, untimed, and reports the traced
#: allocation peak and the process's RSS watermark growth. Peaks are
#: budgeted against the same recorded table, at this factor, over the
#: SCENARIO-ATTRIBUTABLE component: probe watermark minus the empty-probe
#: baseline measured in the same run (#949). The factor is held under
#: DETECTION_TARGET by the detection check -- a 2x regression must fail,
#: which no additive floor on either axis survives.
MEMORY_BUDGET_FACTOR = float(os.environ.get("STRESS_MEMORY_FACTOR", "1.5"))

#: The committed per-scenario budget table, read from the repo root (the
#: suite always runs from there, per tests/run.sh). Contents: {"scenario":
#: {"ratio": <clean-run work ratio>, "rss_peak_mb": ..., "rss_attrib_mb":
#: <probe watermark minus the same run's empty-probe baseline>,
#: "traced_peak_mb": ...}}. Recorded by `stress.py --record-budgets`, which
#: prints the table for shell capture (see print_budget_table), or
#: memory-only by `stress.py --record-memory` (see record_memory_table);
#: a missing or renamed scenario fails the check run loudly rather than
#: falling back to the global budget, because a silent fallback is how the
#: cheapest scenario regressed 2626x unnoticed in the first place.
BUDGET_TABLE_PATH = "tests/stress_budgets.json"

#: How many reference samples the trailing median runs over. Wide enough
#: that the ruler varies less than the solves it judges (see
#: reference_solve), narrow enough to still follow the machine's load
#: through a sweep that takes tens of minutes.
CALIBRATION_WINDOW = int(os.environ.get("STRESS_CALIBRATION_WINDOW", "7"))

_RETIRED_BUDGET = os.environ.get("STRESS_SOLVE_BUDGET_MS")

_CAL_N = 96
_cal_rng = np.random.default_rng(4711)
_CAL_WEIGHTS = np.abs(_cal_rng.standard_normal(_CAL_N)) + 0.5
_CAL_TARGET = 21.0 + 0.5 * _cal_rng.standard_normal(_CAL_N)
_CAL_START = np.full(_CAL_N, 1.5)
_CAL_BOUNDS = [(0.0, 5.0)] * _CAL_N


def _reference_objective(x: np.ndarray) -> float:
    """A stand-in for the space-heating objective, fixed for all time.

    Same shapes and same kinds of operation as the real one -- a cumulative
    sum for stored energy, a squared penalty against a comfort target, a
    smoothness term over the differences, an exponential response curve --
    so it responds to machine load the way a real solve does. Its arithmetic
    is nobody's business but this file's: it must never be "improved", or
    the ruler moves and every historical ratio stops meaning anything.
    """
    stored = np.cumsum(x) * 0.25
    return float(
        np.sum(_CAL_WEIGHTS * x)
        + np.sum((stored - _CAL_TARGET) ** 2)
        + 0.05 * np.sum(np.diff(x) ** 2)
        + np.sum(np.exp(-x / 3.0))
    )


def reference_solve() -> tuple[float, float, float]:
    """One reference solve: (wall ms, process CPU ms, this-thread CPU ms).

    Both CPU clocks, because they answer different questions.
    ``process_time`` sums CPU over every thread of the process, so a numpy
    build that runs BLAS on N threads records roughly N times the
    single-threaded figure. ``thread_time`` counts only this thread. Their
    ratio is the effective parallelism of the timed section, and the guard
    checks that the reference's matches the scenarios' -- see the
    parallelism check at the end of the sweep for why that matters.
    """
    started = time.perf_counter()
    started_cpu = time.process_time()
    started_thread = time.thread_time()
    # The iteration cap is not a convergence setting: it makes the amount of
    # work FIXED. L-BFGS-B stops on the limit rather than on a tolerance, so
    # every call costs the same number of objective evaluations whatever the
    # machine, which is what a ruler has to do. Numerical gradients
    # (eps=1e-4, as the real solver uses) over 96 bounded variables are most
    # of that cost.
    #
    # The SIZE was measured, not guessed, and the first guess was wrong. At
    # maxiter=3 the call took ~78 ms and had a coefficient of variation of
    # 19-29 % on a loaded box, while the scenario solves it was meant to
    # judge varied by only 9.5 %: the ruler wobbled more than the thing it
    # measured, so dividing by it made the measurement worse rather than
    # better. A call that short is at the mercy of a single scheduling
    # quantum. Measured against the same box: ~78 ms -> CV 19 %, ~610 ms ->
    # CV 10 %, ~1.6 s -> CV 4.5 %. maxiter=12 lands in the middle at a few
    # hundred milliseconds, and the trailing median over CALIBRATION_WINDOW
    # samples takes it below the solves' own variation, at a cost of one
    # sample per scenario rather than a rerun of anything.
    minimize(
        _reference_objective,
        _CAL_START,
        method="L-BFGS-B",
        bounds=_CAL_BOUNDS,
        options={"maxiter": 12, "ftol": 1e-6, "eps": 1e-4},
    )
    return ((time.perf_counter() - started) * 1000.0,
            (time.process_time() - started_cpu) * 1000.0,
            (time.thread_time() - started_thread) * 1000.0)


class Calibration:
    """A rolling measurement of how much work this machine does per unit CPU.

    Keeps both clocks. CPU time is what the budgets are denominated in --
    it is what does not move when the box gets busy -- and wall time is
    kept only so the run can report its own overhead honestly.
    """

    def __init__(self, window: int) -> None:
        self.window = max(1, window)
        self.samples: list[float] = []      # CPU ms, trailing window
        self.all_cpu: list[float] = []
        self.all_wall: list[float] = []
        self.all_thread: list[float] = []
        self.overhead_ms = 0.0              # wall, for reporting
        self.count = 0

    def warm_up(self) -> None:
        """Pay scipy's first-call costs, then fill the window with samples.

        The very first call measures imports and page faults rather than the
        machine's speed, so it is timed as overhead and thrown away.
        """
        started = time.perf_counter()
        reference_solve()
        self.overhead_ms += (time.perf_counter() - started) * 1000.0
        for _ in range(self.window):
            self.sample()

    def sample(self) -> float:
        started = time.perf_counter()
        wall, cpu, thread = reference_solve()
        self.samples.append(cpu)
        self.all_cpu.append(cpu)
        self.all_wall.append(wall)
        self.all_thread.append(thread)
        if len(self.samples) > self.window:
            self.samples.pop(0)
        self.count += 1
        self.overhead_ms += (time.perf_counter() - started) * 1000.0
        return cpu

    @property
    def unit_ms(self) -> float:
        """Trailing median reference CPU time -- the current machine unit."""
        return float(np.median(self.samples))

    def budget_ms(self) -> float:
        return live_solve_budget_ratio() * self.unit_ms

    def spread(self) -> tuple[float, float, float]:
        arr = np.asarray(self.all_cpu, dtype=float)
        return float(arr.min()), float(np.median(arr)), float(arr.max())

    def wall_spread(self) -> tuple[float, float, float]:
        arr = np.asarray(self.all_wall, dtype=float)
        return float(arr.min()), float(np.median(arr)), float(arr.max())

    @property
    def parallelism(self) -> float:
        """Process CPU over this-thread CPU: the reference's thread factor."""
        thread = float(np.median(self.all_thread)) if self.all_thread else 0.0
        cpu = float(np.median(self.all_cpu)) if self.all_cpu else 0.0
        return cpu / thread if thread > 1e-9 else 1.0
from heatpump_optimizer.dhw_schedule import hour_in_windows, parse_windows
from heatpump_optimizer.optimizer import HeatPumpOptimizer, OptimizationConfig
from heatpump_optimizer.presets import (
    BuildingPreset,
    EMITTER_FLOOR,
    EMITTER_RADIATORS,
    ERA_1960_1980,
    ERA_POST_2005,
    ERA_PRE_1960,
    STRUCTURE_CONCRETE_SLAB,
    STRUCTURE_MASONRY,
    STRUCTURE_TIMBER_CRAWLSPACE,
    derive,
)
from heatpump_optimizer.thermal_model import (
    ThermalModel,
    ThermalParameters,
    ThermalState,
    channel_heating_steps,
)

R = Results("Stress and economics")

#: Set by `tests/closure.py record`, and by nothing that grades. A recording
#: wants this run's file reads; its CPU and wall-clock verdicts measure the
#: recorder instead -- two other lanes on the runner and an audit hook on every
#: open (PR #1987: 329x against the 268x budget where the gate, alone on the
#: box, read 247.5x). Failing on one exits 1 from a run that reached its end,
#: which `closures-autofix` reads as a truncated recording.
CLOSURE_RECORDING_ENV = "HPO_CLOSURE_RECORDING"


def timing_check(name, condition, detail="", *, results=None, recording=None):
    """`R.check` for a verdict on this machine's CPU time or wall clock.

    Binding wherever the suite grades. Under the closure recorder a miss is
    printed and not counted, so the recording's rc says only whether the run
    got to its end; every other check still counts there.
    """
    results = R if results is None else results
    if recording is None:
        recording = os.environ.get(CLOSURE_RECORDING_ENV) == "1"
    if recording and not condition:
        print(f"  note {name} -- not graded under the closure recorder  [{detail}]")
        return False
    return results.check(name, condition, detail)

START = datetime(2026, 1, 15, 0, 0)

# Season -> (price profile, weather profile). Paired because a summer price
# curve with a January weather profile is not a case any user has.
SEASONS = {
    "winter": ("winter_typical", "winter_cold"),
    "winter_extreme": ("winter_extreme", "winter_cold"),
    "winter_mild": ("winter_typical", "winter_mild"),
    "shoulder": ("shoulder", "shoulder"),
    "summer": ("summer_typical", "summer_warm"),
    "summer_negative": ("summer_negative", "summer_warm"),
    "flat": ("flat", "winter_cold"),
}

# Building archetypes covering the light/heavy and leaky/tight corners.
BUILDINGS = {
    "light_new": BuildingPreset(
        structure=STRUCTURE_TIMBER_CRAWLSPACE,
        era=ERA_POST_2005,
        heated_area_m2=120,
        lower_emitter=EMITTER_RADIATORS,
    ),
    "heavy_old": BuildingPreset(
        structure=STRUCTURE_MASONRY,
        era=ERA_PRE_1960,
        heated_area_m2=200,
        lower_emitter=EMITTER_FLOOR,
    ),
    "typical_slab": BuildingPreset(
        structure=STRUCTURE_CONCRETE_SLAB,
        era=ERA_1960_1980,
        heated_area_m2=150,
        lower_emitter=EMITTER_FLOOR,
    ),
}


class SolverWork:
    """Counts the solver's own work across one optimize() call, in two channels.

    ``evaluations`` sums the scipy ``nfev``/``njev`` every L-BFGS-B run
    reports through ``optimizer._scoped_minimize`` -- the single seam every
    run in the package goes through, from both the DHW and the space stage
    and from every multi-start guess. Four calls per solve on the sweep's
    scenarios, so the instrument costs four Python-level function calls
    against hundreds of objective evaluations; it is measured as unchanged
    CPU in the PR for #346 rather than argued to be free.

    ``simulate_steps`` counts the simulation kernel itself, in step
    equivalents (#1229): one per ``ThermalModel.simulate_step`` call (the
    scalar objective path) and ``rows x steps`` per
    ``simulate_trajectory_batch`` call (the batched finite-difference
    gradient's 97 schedules), charged at the batch's own geometry because
    that is what the batch replaces -- the scalar parity contract in
    simulate_trajectory_batch's own docstring is the licence for grading a
    batch at the work it stands in for. Because a batch is charged at
    ``rows x steps`` -- exactly what the rows of scalar calls it replaces
    would record -- this channel cannot tell a batched solve from a scalar
    one for the same plan: a solve that stops batching moves
    ``simulate_steps`` by fractions of a percent while its ``kernel_ms`` and
    its evaluation count both move by an order of magnitude (D9-03). It is a
    WORK channel, not a COST channel; read the other two to see a
    batched-vs-scalar swap. The channel exists because the
    evaluation count is BLIND to cost that changes no answer: running the
    batched gradient twice returns the same gradient, adds no scipy
    evaluations and leaves every plan bit-identical -- round-5 D9-01
    measured 1.0000x of the evaluation count against 1.9868x of this one.

    The candidate SCORING loop in ``_multi_start_minimize`` evaluates the
    objective directly and is therefore not counted on the evaluation
    channel -- but it does simulate, and its simulate steps ARE counted,
    because the kernel meter sits under the objective rather than over the
    iterate path. That is deliberate: the point of the second channel is to
    see work the iterate path never reports.

    Hooking private symbols is a coupling, so it is one that fails loudly:
    the class body below resolves all four at import, so a rename stops
    the whole file rather than leaving a counter that silently reports
    zero -- and the sweep additionally refuses a scenario whose count came
    back zero.
    """

    _wrapped = optimizer_module._scoped_minimize
    _step_wrapped = ThermalModel.simulate_step
    _batch_wrapped = ThermalModel.simulate_trajectory_batch
    _dhw_step_wrapped = ThermalModel.simulate_dhw_step

    def __init__(self) -> None:
        self.evaluations = 0
        self.calls = 0
        self.simulate_steps = 0
        self.kernel_ms = 0.0
        #: The hot-water step's part of both, judged apart (D9-s3-74).
        self.dhw_steps, self.dhw_kernel_ms = 0, 0.0

    def __enter__(self) -> "SolverWork":
        outer = self

        def counting(*args, **kwargs):
            res = SolverWork._wrapped(*args, **kwargs)
            outer.calls += 1
            outer.evaluations += int(getattr(res, "nfev", 0) or 0)
            outer.evaluations += int(getattr(res, "njev", 0) or 0)
            return res

        def counting_step(*args, **kwargs):
            # One call is one step: this is the scalar objective path.
            outer.simulate_steps += 1
            # The per-call-cost channel (round-5 D9-07): the same clock
            # the solve guard budgets (process_time, load-free), around
            # the kernel only. A kernel that got slower per call moves
            # no count and leaves the plan bit-identical; only this
            # moves. Metered around the class attribute, so wrapping the
            # seam itself (the injection shape) is inside the meter.
            _t0 = time.process_time()
            res = SolverWork._step_wrapped(*args, **kwargs)
            outer.kernel_ms += (time.process_time() - _t0) * 1000.0
            return res

        def counting_batch(*args, **kwargs):
            # Assigning a plain function to the class makes it a
            # descriptor, so a positional call arrives as
            # (instance, initial_state, power_matrix, ...) and the matrix
            # is args[2]. Both production call sites pass every argument
            # by keyword, which is why the kwargs fallback is the one that
            # fires today; get it wrong and the KeyError is immediate
            # rather than a quietly miscounted batch.
            matrix = args[2] if len(args) > 2 else kwargs["power_matrix"]
            outer.simulate_steps += int(matrix.shape[0] * matrix.shape[1])
            _t0 = time.process_time()
            res = SolverWork._batch_wrapped(*args, **kwargs)
            outer.kernel_ms += (time.process_time() - _t0) * 1000.0
            return res

        def counting_dhw_step(*args, **kwargs):
            # One call is one DHW step: the tank kernel the space-step
            # channel is blind to (round-6 D9-02). Same clock as the space
            # kernel, so a dearer DHW kernel moves the cost channel too.
            outer.simulate_steps += 1
            _t0 = time.process_time()
            res = SolverWork._dhw_step_wrapped(*args, **kwargs)
            _ms = (time.process_time() - _t0) * 1000.0
            outer.kernel_ms += _ms
            outer.dhw_steps += 1
            outer.dhw_kernel_ms += _ms
            return res

        optimizer_module._scoped_minimize = counting
        ThermalModel.simulate_step = counting_step
        ThermalModel.simulate_trajectory_batch = counting_batch
        ThermalModel.simulate_dhw_step = counting_dhw_step
        return self

    def __exit__(self, *exc) -> bool:
        optimizer_module._scoped_minimize = SolverWork._wrapped
        ThermalModel.simulate_step = SolverWork._step_wrapped
        ThermalModel.simulate_trajectory_batch = SolverWork._batch_wrapped
        ThermalModel.simulate_dhw_step = SolverWork._dhw_step_wrapped
        return False


def _simulate_surface() -> tuple[set[str], dict[str, set[str]], set[str]]:
    """ThermalModel's simulation surface and call graph, derived from source.

    The surface is the set of ``ThermalModel`` methods that advance simulated
    state, by name: ``simulate*``, ``_simulate_step_*`` and ``extend_*``. The
    call graph records which surface member each member calls -- including a
    call made through a method-local alias (``x = self.simulate_dhw_step``
    then ``x(...)``), which is how ``extend_dhw_temps`` reaches the DHW
    primitive. The leaves are the members with no outgoing edge: the
    primitives that advance state directly rather than by calling another
    simulate method.

    Returns ``(surface, edges, leaves)``.
    """
    source = textwrap.dedent(inspect.getsource(ThermalModel))
    tree = ast.parse(source)
    cls = next(
        node for node in tree.body
        if isinstance(node, ast.ClassDef) and node.name == "ThermalModel"
    )

    def _is_simulate(name: str) -> bool:
        return (
            name.startswith("simulate")
            or name.startswith("_simulate_step_")
            or name.startswith("extend_")
        )

    surface = {
        node.name
        for node in cls.body
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))
        and _is_simulate(node.name)
    }
    edges: dict[str, set[str]] = {name: set() for name in surface}
    for node in cls.body:
        if (
            not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))
            or node.name not in surface
        ):
            continue
        aliases: dict[str, str] = {}
        for sub in ast.walk(node):
            if (
                isinstance(sub, ast.Assign)
                and len(sub.targets) == 1
                and isinstance(sub.targets[0], ast.Name)
                and isinstance(sub.value, ast.Attribute)
                and isinstance(sub.value.value, ast.Name)
                and sub.value.value.id == "self"
                and sub.value.attr in surface
            ):
                aliases[sub.targets[0].id] = sub.value.attr
        for sub in ast.walk(node):
            if not isinstance(sub, ast.Call):
                continue
            fn = sub.func
            if (
                isinstance(fn, ast.Attribute)
                and isinstance(fn.value, ast.Name)
                and fn.value.id == "self"
                and fn.attr in surface
            ):
                edges[node.name].add(fn.attr)
            elif isinstance(fn, ast.Name) and fn.id in aliases:
                edges[node.name].add(aliases[fn.id])
    leaves = {name for name in surface if not edges[name]}
    return surface, edges, leaves


def _metered_simulate_seams() -> set[str]:
    """The simulate seams ``SolverWork`` hooks, derived from its class body.

    A seam is metered iff it is a ``ThermalModel`` function bound as a
    ``SolverWork`` class attribute -- the ``_*_wrapped`` set, read rather
    than hand-listed, so a seam wrapped here but forgotten in the cut check
    is exactly as visible as a seam the model gained but the meter did not.
    """
    metered: set[str] = set()
    for value in vars(SolverWork).values():
        if not callable(value):
            continue
        qualname = getattr(value, "__qualname__", "")
        if qualname.startswith("ThermalModel."):
            metered.add(qualname[len("ThermalModel."):])
    return metered


def metered_seam_cut(
    metered: set[str] | None = None, extra_leaf: str | None = None
) -> tuple[set[str], set[str], set[str]]:
    """The cut every leaf of the simulation surface must survive, or fail.

    A leaf -- a simulate method that calls no other simulate method -- is
    covered iff it is itself metered, or every one of its callers is covered
    (recursively). ``uncovered`` is the leaves no meter reaches; it is the
    population the check refuses, by name.

    ``metered`` and ``extra_leaf`` exist only for the self-check's
    adversarial arms: dropping a metered seam must move something to
    ``uncovered``, and an injected, un-metered leaf must be reported -- the
    closure, not a hard-coded ``simulate_dhw_step`` assertion.

    Returns ``(leaves, metered, uncovered)``.
    """
    surface, edges, leaves = _simulate_surface()
    if metered is None:
        metered = _metered_simulate_seams()
    if extra_leaf is not None:
        surface = set(surface) | {extra_leaf}
        leaves = set(leaves) | {extra_leaf}
        edges = dict(edges)
        edges[extra_leaf] = set()
    callers: dict[str, set[str]] = {name: set() for name in surface}
    for caller, callees in edges.items():
        for callee in callees:
            callers[callee].add(caller)
    covered = set(metered) & surface
    changed = True
    while changed:
        changed = False
        for name in surface:
            if name in covered:
                continue
            if callers[name] and callers[name] <= covered:
                covered.add(name)
                changed = True
    return leaves, set(metered), leaves - covered


def build_case(
    *,
    season: str,
    building: str | None = None,
    two_zone: bool = False,
    dhw: bool = True,
    tariff: bool = False,
    pv: bool = False,
    cycling: float = 0.0,
    cop_scale: float = 1.0,
    hours: int = 24,
    state: dict | None = None,
    config: dict | None = None,
    power_cap_kw: float | None = None,
    pin_off_steps: tuple[int, ...] | None = None,
    hybrid_cost: float | None = None,
    stop_probability: float = 0.0,
    work_budget: float | None = None,
):
    """One fully specified run of the optimizer.

    ``power_cap_kw`` supplies a flat per-step ``power_caps_extra`` -- the fuse
    guard's channel, a ceiling on space *plus* hot water -- and
    ``pin_off_steps`` supplies a manual-plan ``space_pins`` array with those
    steps forced off. Both produce a ZERO-RANGE BOUND (``lo == hi`` on the
    forced steps) (#286). Since D9-01 the batched jacobian serves that shape:
    ``_bounds_supported_by_batch`` no longer carves ``lo == hi`` out, and
    ``_batch_fd_gradient`` returns an exact 0.0 at a fixed variable, so these
    scenarios sample the batched path, not scipy's n-scalar-call finite
    differences -- the scalar-FD fallback is no longer in the sweep at all.
    Nothing in ``stress.py`` or ``optimality.py`` passed either argument
    before, so a regression confined to that shape was invisible to the whole
    gate (#287) -- not under-budgeted, UNSAMPLED.

    ``stop_probability`` is the learned chance that a switch between heating and
    hot water stops the compressor. With a price on a start (``cycling``) it is
    what makes the solver run its second descent and its switch candidate.

    ``work_budget`` cuts the solve short after that much counted work, as the
    product does on a machine too slow for the full one (``work.Work``).
    """
    price_key, weather_key = SEASONS[season]
    cfg = house(two_zone=two_zone, dhw=dhw)
    if building:
        preset = BuildingPreset(**{**vars(BUILDINGS[building]), "two_zone": two_zone})
        derived = derive(preset)
        derived.pop("heating_response_hours", None)
        cfg.update(derived)
    cfg.update(config or {})

    params = ThermalParameters.from_config(cfg)
    params.dhw_enabled = dhw
    params.cop_scale = cop_scale

    opt_cfg = OptimizationConfig(
        horizon_hours=hours,
        time_step_minutes=15,
        target_temp=cfg["target_temperature"],
        min_temp=cfg["min_temperature"],
        max_temp=cfg["max_temperature"],
        cycling_cost=cycling,
        duty_switch_stop_probability=(stop_probability, stop_probability),
    )
    if tariff:
        opt_cfg.peak_price_per_kw = 20.0
        opt_cfg.peak_threshold_kw = 3.0
        opt_cfg.baseline_load_kw = 1.5

    n = int(hours / DT)

    def fit(arr):
        arr = np.asarray(arr, dtype=float)
        if len(arr) >= n:
            return arr[:n]
        return np.tile(arr, int(np.ceil(n / len(arr))))[:n]

    price_series = fit(prices(price_key, START))
    outdoor, wind, rain, solar = (fit(a) for a in weather(weather_key, START))

    surplus = None
    if pv:
        production = np.clip(solar / 1000.0 * 8.0 * 0.8, 0, 8.0)
        surplus = np.clip(production - 1.0, 0.0, None)
        # Prices stay the raw import series. Since v3.8.0 the optimizer
        # prices the surplus-covered energy at the export compensation
        # itself, piecewise per step, exactly as the coordinator wires it —
        # substituting a cliff price into the series here would double-count
        # the discount.
        opt_cfg.pv_export_price = 0.25

    initial = ThermalState(
        room_temperature=21.0,
        slab_temperature=22.0,
        outdoor_temperature=float(outdoor[0]),
        upper_floor_temperature=21.0,
        lower_floor_temperature=21.0,
        dhw_temperature=50.0,
        dhw_hours_since_legionella=20.0,
        buffer_tank_temperature=40.0,
    )
    for key, value in (state or {}).items():
        setattr(initial, key, value)

    # The zero-range-bound channels (#286/#287). Both are shipped inputs:
    # power_caps_extra is what the fuse guard and the monthly fuse advisor
    # pass, space_pins is what a manual plan passes. A flat cap below the
    # DHW run power (0.8 x p_max = 4.8 kW on the default 6 kW pump -- a 16 A
    # single-phase supply is 3.68 kW) leaves IDENTICALLY ZERO space headroom
    # at every planned DHW step, and one forced-off pin is one (0, 0) bound.
    # Either is enough to take the whole solve off the batched jacobian.
    caps_extra = None
    if power_cap_kw is not None:
        caps_extra = np.full(n, float(power_cap_kw))
    space_pins = None
    if pin_off_steps:
        space_pins = np.full(n, float("nan"))
        for _step in pin_off_steps:
            space_pins[int(_step)] = 0.0
    second_source = source_cost = None
    if hybrid_cost is not None:
        second_source = SecondSource(capacity_kw=np.full(n, 12.0), design_spread_k=5.0)
        source_cost = np.full(n, float(hybrid_cost))

    model = ThermalModel(params)
    optimizer = HeatPumpOptimizer(model, opt_cfg)
    # CPU time, measured here rather than taken from result.solve_time_ms,
    # which is wall clock. Wall clock counts time spent waiting for a busy
    # machine; CPU time counts work done. Measured on this box: putting
    # three extra CPU hogs on it moved a scenario's wall time 3.08x and its
    # CPU time 0.99x. Only one of those two numbers is about the code.
    work = SolverWork()
    _cpu_before = time.process_time()
    _thread_before = time.thread_time()
    with work:
        result = optimizer.optimize(inputs=solve_inputs(
            initial_state=initial,
            prices=price_series,
            outdoor_temps=outdoor,
            wind_speeds=wind,
            precipitation=rain,
            solar_radiation=solar,
            start_time=START,
            pv_surplus=surplus,
            space_pins=space_pins,
            power_caps_extra=caps_extra,
            second_source=second_source,
            source_cost=source_cost,
            work_budget=work_budget,
        ))
    solve_cpu_ms = (time.process_time() - _cpu_before) * 1000.0
    solve_thread_ms = (time.thread_time() - _thread_before) * 1000.0
    return {
        "result": result,
        "solve_cpu_ms": solve_cpu_ms,
        "solve_thread_ms": solve_thread_ms,
        # The machine-independent half of the cost (#346): what the solver
        # actually did, as opposed to how long this core took to do it.
        "solver_evals": work.evaluations,
        "solver_calls": work.calls,
        # ...and the kernel half of the same claim (#1229): step
        # equivalents the simulate channels actually ran, so a cost-only
        # regression that moves no evaluation can still be seen.
        "solver_simulate_steps": work.simulate_steps,
        # ...and the per-call-cost channel those counts cannot carry
        # (round-5 D9-07): CPU milliseconds spent inside the two simulate
        # seams. A kernel that got slower per call moves no count and
        # leaves the plan bit-identical; only its own time moves.
        "solver_kernel_ms": work.kernel_ms,
        "solver_dhw": (work.dhw_steps, work.dhw_kernel_ms),
        "model": model,
        "params": params,
        "config": opt_cfg,
        "cfg": cfg,
        "prices": price_series,
        "outdoor": outdoor,
        "wind": wind,
        "rain": rain,
        "solar": solar,
        "initial": initial,
        "optimizer": optimizer,
        "surplus": surplus,
        "n": n,
        "power_caps_extra": caps_extra,
        "space_pins": space_pins,
        "second_source": second_source,
        "source_cost": source_cost,
        "work_budget": work_budget,
    }


# ---------------------------------------------------------------------------
# Build each distinct scenario once
# ---------------------------------------------------------------------------
# ``build_case`` is a pure function of its arguments -- same season, same
# seeded profiles, same deterministic solve -- so asking for the same
# scenario twice buys nothing but CPU. This file asked a lot: the plain
# winter one-zone space case was built NINE times (the thermostat loop, the
# price-spread loop, four times inside the comfort-weight loop and twice
# inside the solver-noise loop, where each iteration then threw its solve
# away and re-optimized, plus `standard`), and three of the economics cases
# repeat a sweep combination exactly. None of those repeats asserted
# anything the first did not, so collapsing them gives up no coverage:
# measured, the Economics section falls from 28 solves and 13.9 s of CPU to
# 15 solves and 7.3 s.
#
# The key is the FULLY DEFAULTED argument tuple, so
# ``build_case(season="winter", two_zone=True, dhw=True, tariff=True)`` and
# the sweep's ``dict(..., tariff=True, pv=False, cycling=0.0)`` are
# recognised as the same scenario rather than missing each other over a
# default nobody wrote down.
_CASE_SIGNATURE = inspect.signature(build_case)
_case_cache: dict[tuple, dict] = {}


def case_key(spec: dict) -> tuple:
    bound = _CASE_SIGNATURE.bind(**spec)
    bound.apply_defaults()
    return tuple(sorted((k, repr(v)) for k, v in bound.arguments.items()))


def case(**spec) -> dict:
    """``build_case``, memoised on the fully defaulted arguments."""
    key = case_key(spec)
    run = _case_cache.get(key)
    if run is None:
        run = _case_cache[key] = build_case(**spec)
    return run


# ===========================================================================
# Invariants that must hold in every scenario
# ===========================================================================


def check_invariants(label: str, run: dict) -> list[str]:
    """Return a list of violations. Empty means the plan is sound."""
    problems = []
    result = run["result"]
    params = run["params"]
    cfg = run["config"]
    n = run["n"]

    space = np.asarray(result.power_schedule, dtype=float)
    dhw = np.asarray(result.dhw_power_schedule or np.zeros(n), dtype=float)
    p_max = params.max_electrical_power

    # --- physical ---------------------------------------------------------
    if not np.all(np.isfinite(space)):
        problems.append("space power is not finite")
    if not np.all(np.isfinite(dhw)):
        problems.append("DHW power is not finite")
    if space.min() < -1e-6:
        problems.append(f"negative space power {space.min():.3f}")
    if dhw.size and dhw.min() < -1e-6:
        problems.append(f"negative DHW power {dhw.min():.3f}")
    # The compressor serves one circuit at a time, so the *sum* is what the
    # hardware has to deliver.
    combined = space + (dhw if dhw.size == space.size else 0.0)
    if combined.max() > p_max + 1e-3:
        problems.append(
            f"combined power {combined.max():.3f} exceeds the {p_max:.1f} kW pump"
        )

    for name, trajectory in (
        ("room", result.room_temp_trajectory),
        ("slab", result.slab_temp_trajectory),
        ("upper", result.upper_temp_trajectory),
        ("lower", result.lower_temp_trajectory),
        ("dhw", result.dhw_temp_trajectory),
    ):
        if not trajectory:
            continue
        arr = np.asarray(trajectory, dtype=float)
        if not np.all(np.isfinite(arr)):
            problems.append(f"{name} trajectory is not finite")
        elif arr.min() < -50 or arr.max() > 120:
            problems.append(
                f"{name} trajectory left physical reality "
                f"({arr.min():.1f}..{arr.max():.1f} °C)"
            )

    # --- the zero-range-bound channels (#286/#287) ------------------------
    # Only meaningful when the scenario supplied them, and worth asserting
    # for their own sake: a fuse cap that the plan quietly exceeds would burn
    # the fuse, and a forced-off pin the plan quietly ignores would be the
    # optimizer overriding a manual plan without saying so. The optimizer
    # MAY release a pin to keep the house above its floor -- it says which
    # steps in manual_released_space -- so the invariant is over the steps it
    # did NOT release.
    caps_extra = run.get("power_caps_extra")
    if caps_extra is not None:
        over = float(np.max(combined - np.asarray(caps_extra)[: combined.size]))
        if over > 1e-3:
            problems.append(
                f"combined power exceeds the {float(caps_extra[0]):.2f} kW "
                f"external cap by {over:.3f} kW"
            )
    pins = run.get("space_pins")
    if pins is not None:
        released = set(result.manual_released_space)
        honoured = [
            i
            for i in range(min(len(pins), space.size))
            if float(pins[i]) == 0.0 and i not in released
        ]
        breached = [i for i in honoured if space[i] > 1e-6]
        if breached:
            problems.append(
                f"{len(breached)} forced-off space pins were neither honoured "
                f"nor reported as released (steps {breached[:4]})"
            )
        if not result.manual_pins_active:
            problems.append("manual pins were supplied but not reported active")

    if result.dhw_temp_trajectory:
        peak = float(np.max(result.dhw_temp_trajectory))
        # A tank that *starts* above its rating cannot be brought down by a
        # plan -- there is no way to un-heat water, only to stop adding heat
        # and let it coast. So the bound is the rating or the starting
        # temperature, whichever is higher. The RATING, not the everyday
        # charge limit: a disinfection cycle is meant to exceed the limit
        # (v5.1.10 split the two).
        ceiling = max(params.dhw_hard_max_temp, run["initial"].dhw_temperature)
        if peak > ceiling + 1.0:
            problems.append(
                f"tank reached {peak:.1f} °C, over its {ceiling:.0f} °C ceiling"
            )

    # --- accounting -------------------------------------------------------
    # With PV surplus the cost is piecewise — covered energy at the export
    # compensation, the rest at import — so the plain price-times-power sum
    # is only the right reference when there is no surplus. Written out on
    # the live ``pv.import_margin`` helper: the ``pv.piecewise_cost`` wrapper
    # this oracle used to call was production-dead and removed (#226), and
    # the point here is to re-derive the figure INDEPENDENTLY of the
    # optimizer's inline version anyway.
    surplus = run.get("surplus")
    if surplus is not None:
        _ref_prices = np.asarray(result.prices)
        _ref_power = np.asarray(combined, dtype=float)
        _ref_covered = np.minimum(
            _ref_power, np.asarray(surplus)[: combined.size]
        )
        _ref_margin = pv_model.import_margin(
            _ref_prices, run["config"].pv_export_price
        )
        recomputed = float(
            (np.sum(_ref_prices * _ref_power) - np.sum(_ref_margin * _ref_covered))
            * DT
        )
    else:
        recomputed = float(np.sum(np.asarray(result.prices) * combined * DT))
    if abs(recomputed - result.predicted_cost) > max(0.05, abs(recomputed) * 0.01):
        problems.append(
            f"predicted cost {result.predicted_cost:.2f} does not match the "
            f"schedule's {recomputed:.2f}"
        )
    if result.baseline_cost < -1e-6:
        problems.append(f"negative baseline cost {result.baseline_cost:.2f}")
    if not -100.0 <= result.savings_percentage <= 100.0:
        problems.append(f"savings {result.savings_percentage:.1f}% out of range")

    # --- provenance and reporting ----------------------------------------
    if len(result.price_known) != len(result.prices):
        problems.append("price provenance mask does not cover the horizon")
    if len(result.space_reasons) != n:
        problems.append("reason codes do not cover the horizon")
    else:
        # A heating step is one the owner says the space channel heats at
        # (channel_heating_steps: its own draw over CHANNEL_ACTIVE_KW on a step
        # the plan runs the pump at all), never a raw-draw copy of that line:
        # a share on a step the plan calls off is idle to the classifier, as
        # it is to the switch schedule (D8-s1-01).
        heats = channel_heating_steps(
            space, dhw if dhw.size == space.size else None
        )
        unexplained = sum(
            1
            for i, on in enumerate(heats)
            if on and result.space_reasons[i] == "idle"
        )
        if unexplained:
            problems.append(f"{unexplained} heating steps have no reason code")

    return problems


#: How far below the comfort floor a plan may sit before it counts as a
#: failure rather than as the soft constraint doing its job.
COMFORT_TOLERANCE_DEGREE_HOURS = 1.5


def best_possible_violation(run: dict) -> float:
    """Degree-hours below the floor with the pump running flat out.

    An undersized pump in a leaky house cannot hold the comfort floor at all,
    and calling that a planning bug would be blaming the optimizer for physics.
    """
    model = run["model"]
    room, _, upper, lower, _, _, _, _, _ = model.simulate_trajectory(
        initial_state=run["initial"],
        power_schedule=np.full(run["n"], run["params"].max_electrical_power),
        weather=WeatherSeries(
            outdoor_temps=run["outdoor"],
            wind_speeds=run["wind"],
            precipitation=run["rain"],
            solar_radiation=run["solar"],
        ),
        dt_hours=DT,
    )
    if run["params"].two_zone_enabled:
        indoor = np.minimum(upper[1:], lower[1:])
    else:
        indoor = room[1:]
    cfg = run["config"]
    floor = np.array(
        [cfg.get_temp_bounds((i * DT) % 24)[0] for i in range(len(indoor))]
    )
    return float(np.sum(np.maximum(0.0, floor - indoor)) * DT)


def comfort_violation(run: dict) -> float:
    """Degree-hours below the comfort floor, in the coldest zone."""
    result = run["result"]
    cfg = run["config"]
    if result.upper_temp_trajectory and result.lower_temp_trajectory:
        indoor = np.minimum(
            np.asarray(result.upper_temp_trajectory[1:]),
            np.asarray(result.lower_temp_trajectory[1:]),
        )
    else:
        indoor = np.asarray(result.room_temp_trajectory[1:])
    floor = np.array(
        [cfg.get_temp_bounds((i * DT) % 24)[0] for i in range(len(indoor))]
    )
    return float(np.sum(np.maximum(0.0, floor - indoor)) * DT)


def dhw_shortfall(run: dict) -> float:
    """Worst shortfall below the usable minimum inside a demand window, °C."""
    result = run["result"]
    if not result.dhw_temp_trajectory:
        return 0.0
    windows = parse_windows(run["cfg"].get("dhw_windows", "") or "")
    if not windows:
        return 0.0
    temps = np.asarray(result.dhw_temp_trajectory[1:])
    hours = [(START.hour + i * DT) % 24 for i in range(len(temps))]
    inside = np.array([hour_in_windows(h, windows) for h in hours])
    if not inside.any():
        return 0.0
    return float(max(0.0, run["params"].dhw_min_temp - temps[inside].min()))


# ===========================================================================
# The per-scenario budget table (D9-03) and the memory pass (D9-04)
# ===========================================================================
#: The recorded fields of one scenario's row. Each is a strictly positive
#: finite number: a zero or negative one already reads as unrecorded (and
#: fails), and a NaN or Infinity one compared as within budget.
BUDGET_TABLE_FIELDS = ("ratio", "rss_attrib_mb", "rss_peak_mb", "traced_peak_mb")
#: Minimum attributable-RSS budget (MiB) accepted in tests/stress_budgets.json.
#: Cross-process ru_maxrss minus baseline reads 0.0-0.5 MiB at the CI import
#: floor (attributable_reads_the_tree), so smaller records sit in noise (P807).
#: traced_peak_mb is excluded because tracemalloc spreads by ~1%.
MIN_RSS_ATTRIB_MB = 1.0


def budget_table_problems(table: dict) -> list[str]:
    """Every recorded cost in the table that cannot serve as a budget.

    Through `structure.cap_problem`, the barrier every ratchet shares (#1583's
    review): `ratio > max(nan * factor, floor)` is False -- `max` returns its
    NaN first argument -- so a NaN ratio passed any regression, and a NaN or
    Infinity memory figure did the same for its threshold. A field that is
    ABSENT is left to the check run, which already fails it as unrecorded;
    `coverage_floor_override` is validated where it is read and falls back to
    the stricter literal when malformed.
    """
    out: list[str] = []
    for label, entry in sorted(table.items()):
        if label == "coverage_floor_override":
            continue
        if not isinstance(entry, dict):
            out.append(f"{BUDGET_TABLE_PATH}: {label}={entry!r} is not a "
                       f"scenario row")
            continue
        for field in BUDGET_TABLE_FIELDS:
            if field in entry:
                problem = cap_problem(BUDGET_TABLE_PATH, entry, field,
                                      low_open=True)
                if problem:
                    out.append(problem.replace(": ", f": {label} ", 1))
                elif (field == "rss_attrib_mb"
                      and float(entry[field]) < MIN_RSS_ATTRIB_MB):
                    out.append(
                        f"{BUDGET_TABLE_PATH}: {label} {field}="
                        f"{entry[field]!r} is below {MIN_RSS_ATTRIB_MB:.1f} MiB "
                        f"(sits in import-floor noise, P807)")
        if "blas_ratios" in entry:
            br = entry["blas_ratios"]
            if not isinstance(br, dict) or not br:
                out.append(f"{BUDGET_TABLE_PATH}: {label} blas_ratios={br!r} "
                           f"is not a non-empty mapping")
            else:
                seen_arches: dict[str, str] = {}
                for arch_name, val in sorted(br.items(), key=lambda kv: str(kv[0])):
                    if not isinstance(arch_name, str) or not arch_name.strip():
                        out.append(f"{BUDGET_TABLE_PATH}: {label} blas_ratios "
                                   f"key {arch_name!r} is not a non-empty string")
                        continue
                    norm_arch = arch_name.strip().lower()
                    if norm_arch in seen_arches:
                        out.append(
                            f"{BUDGET_TABLE_PATH}: {label} blas_ratios has "
                            f"duplicate arch key {arch_name!r} "
                            f"(collides with {seen_arches[norm_arch]!r})"
                        )
                    else:
                        seen_arches[norm_arch] = arch_name
                    problem = cap_problem(BUDGET_TABLE_PATH, br, arch_name,
                                          low_open=True)
                    if problem:
                        out.append(problem.replace(
                            ": ", f": {label} blas_ratios.", 1
                        ))
        if "simulate_allowance" in entry:
            allow = entry["simulate_allowance"]
            factor = allow.get("factor") if isinstance(allow, dict) else None
            below = allow.get("baseline_below") if isinstance(allow, dict) else None
            if (isinstance(factor, bool) or not isinstance(factor, (int, float))
                    or not np.isfinite(factor) or factor <= 0
                    or isinstance(below, bool) or not isinstance(below, int)
                    or below <= 0):
                out.append(f"{BUDGET_TABLE_PATH}: {label} simulate_allowance="
                           f"{allow!r} needs a finite factor > 0 and an "
                           f"integer baseline_below > 0")
    return out


def load_budget_table(path: str = BUDGET_TABLE_PATH) -> dict:
    """The committed per-scenario budgets, or {} when not yet recorded.

    A table that parses but carries a cost no comparison can use is REFUSED
    here, at the one place every consumer reads it through, rather than
    returned to comparisons that would read it as within budget.
    """
    try:
        with open(path, encoding="utf-8") as fh:
            table = json.load(fh)
    except (OSError, ValueError):
        return {}
    if not isinstance(table, dict):
        return {}
    problems = budget_table_problems(table)
    if problems:
        raise SystemExit(
            "stress budget table REFUSED -- a recorded cost that cannot be "
            "compared:\n  - " + "\n  - ".join(problems)
            + "\nRestore the recorded value, or re-record with "
            "`stress.py --record-budgets`.")
    return table


def print_budget_table(table: dict) -> None:
    """Emit the budget table between markers, for shell capture.

    Recording never writes into the repository itself: the JSON goes to
    stdout between BEGIN/END BUDGET TABLE markers and the operator (or
    the workflow) captures it --

        python3 tests/stress.py --record-budgets \\
          | sed -n '/^BEGIN BUDGET TABLE$/,/^END BUDGET TABLE$/p' \\
          | grep -v BUDGET TABLE > tests/stress_budgets.json

    A recording is read as a diff like any golden fixture, and the extra
    step keeps that reading deliberate.
    """
    ordered = {label: table[label] for label in sorted(table)}
    print("BEGIN BUDGET TABLE")
    print(json.dumps(ordered, indent=1, sort_keys=True))
    print("END BUDGET TABLE")


def _memory_probe_env(root: str | None = None) -> dict:
    """The environment every memory probe launches with, builder-stub first."""
    env = dict(os.environ)
    repo_root = root or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    tests_dir = os.path.join(repo_root, "tests")
    for part in (os.path.join(tests_dir, "hastub"),
                 os.path.join(repo_root, "custom_components")):
        env["PYTHONPATH"] = part + os.pathsep + env.get("PYTHONPATH", "")
    return env


def _run_memory_probe(mode_args: list[str], env: dict, root: str | None = None) -> dict:
    """Launch one probe subprocess (--memory-probe / --memory-baseline).

    The gate's own entry point, byte for byte: the same file, interpreter
    and environment a gate run exercises, so what comes back is what the
    memory pass would have measured itself. Raises on anything but a
    parsable last line, with the child's tail in the message.
    """
    proc = subprocess.run(
        [sys.executable,
         os.path.join(root, "tests", "stress.py") if root else os.path.abspath(__file__)]
        + mode_args,
        capture_output=True, text=True, env=env, cwd=root,
    )
    try:
        return json.loads(proc.stdout.strip().splitlines()[-1])
    except (ValueError, IndexError):
        raise RuntimeError(
            f"probe {' '.join(mode_args[:1])} produced no parsable output: "
            f"{(proc.stderr or proc.stdout or 'nothing')[-400:]}"
        ) from None


def record_memory_table(combos: list[dict]) -> None:
    """`--record-memory`: re-record ONLY the memory half of the budget table.

    Probes every scenario plus the empty baseline in subprocesses and
    prints the memory fields between markers, for the same deliberate
    shell capture as print_budget_table --

        python3 tests/stress.py --record-memory \\
          | sed -n '/^BEGIN MEMORY TABLE$/,/^END MEMORY TABLE$/p' \\
          | grep -v MEMORY TABLE > /tmp/memory-half.json

    The block is then merged into tests/stress_budgets.json BY HAND, one
    field per scenario (rss_peak_mb, rss_attrib_mb, traced_peak_mb); the
    CPU `ratio` field is deliberately not re-measured here.

    Why a separate mode (#949): `--record-budgets` re-records the CPU
    ratios from the sweep it runs, which belongs beside a quiet, locked,
    exclusive sweep -- while the memory fields are subprocess probes
    whose values do not depend on any sweep this process ran first.

    The attributable column is a MAXIMUM over five probes, not a single
    sample, for every scenario, because check mode compares every one
    (D9-s3-01): ru_maxrss is a max statistic whose
    clean spread is solver-path dependent (the same basin bimodality the
    CPU concession above SCENARIO_BUDGET_FACTOR documents -- nine
    same-box probes of one scenario measured 6.7-14.1 MiB), so a single
    low draw as the record would false-red the first high draw at any
    factor under the spread. Recording the observed maximum is measuring
    the statistic, not padding it; a later probe above record x
    MEMORY_BUDGET_FACTOR still reds honestly, and the remedy is this
    mode again.
    """
    combos_by_label = {
        c["label"]: {k: v for k, v in c.items() if k != "label"}
        for c in combos
    }
    env = _memory_probe_env()
    print(f"  recording memory budgets for {len(combos_by_label)} scenarios "
          f"(a full solve each, under tracemalloc)")
    baseline = float(_run_memory_probe(["--memory-baseline"], env)["rss_mb"])
    table: dict[str, dict] = {}
    ordered = sorted(combos_by_label)

    def _probe_attrib(label: str) -> tuple[float, float, float]:
        probe = _run_memory_probe(
            ["--memory-probe", json.dumps(combos_by_label[label])], env
        )
        rss_peak = float(probe["rss_mb"])
        traced_peak = float(probe["traced_mb"])
        if probe.get("imported"):
            # The record would carry first-call setup as the scenario's peak
            # (solve_window_imports): refuse it rather than write it.
            raise SystemExit(
                f"--record-memory: {label}'s solve imported "
                f"{', '.join(probe['imported'])} inside the traced window"
            )
        return rss_peak, max(0.0, rss_peak - baseline), traced_peak

    # Five passes, not three: the 2026-09-13 gate-context draw of
    # winter/cycle (14.4) sat 53 % above its three-pass recording maximum
    # (9.4), so three passes under-sample a statistic whose clean spread
    # reaches 2.1x (see rss_attrib_fail_threshold). The probes share a
    # pool, one worker per core; every field is bytes.
    passes = 5
    with concurrent.futures.ThreadPoolExecutor(os.cpu_count() or 1) as pool:
        draws = list(pool.map(
            _probe_attrib, [label for label in ordered for _ in range(passes)]
        ))
    for i, label in enumerate(ordered):
        mine = draws[i * passes:(i + 1) * passes]
        rss_peak, _first, traced_peak = mine[0]
        attrib = max(round(a, 1) for _r, a, _t in mine)
        table[label] = {
            "rss_peak_mb": round(rss_peak, 1),
            "rss_attrib_mb": attrib,
            "traced_peak_mb": round(traced_peak, 2),
        }
        print(f"  [{i + 1:>2}/{len(ordered)}] {label:<34} "
              f"RSS {rss_peak:7.1f} MiB, attributable max {attrib:5.1f} MiB "
              f"over {passes} passes, traced {traced_peak:5.2f} MiB")
    print(f"  empty-probe baseline for that run: {baseline:.1f} MiB of RSS "
          f"(same imports, no scenario); the attributable column above is "
          f"each probe minus this")
    print("BEGIN MEMORY TABLE")
    print(json.dumps(table, indent=1, sort_keys=True))
    print("END MEMORY TABLE")


def live_blas_arch() -> str | None:
    """Return the active BLAS kernel architecture name (e.g. 'SkylakeX', 'Haswell').

    Queries ``threadpoolctl.threadpool_info()`` first so the reported value
    matches the actually loaded OpenBLAS kernel; falls back to
    ``OPENBLAS_CORETYPE`` if threadpoolctl is unavailable or reports none.
    """
    try:
        import threadpoolctl
        archs = [
            info["architecture"].strip()
            for info in threadpoolctl.threadpool_info()
            if info.get("user_api") == "blas"
            and isinstance(info.get("architecture"), str)
            and info["architecture"].strip()
        ]
        if archs:
            return archs[0]
    except Exception:
        pass
    env_arch = (os.environ.get("OPENBLAS_CORETYPE") or "").strip()
    return env_arch or None


def _scenario_ratio_entry(
    label: str, table: dict, blas_arch: str | None = None
) -> tuple[float, str | None] | None:
    """Return ``(recorded_ratio, matched_blas_arch)`` for ``label``, or None."""
    entry = table.get(label)
    if not isinstance(entry, dict):
        return None
    arch = live_blas_arch() if blas_arch is None else blas_arch
    br = entry.get("blas_ratios")
    if arch and isinstance(br, dict):
        arch_key = arch.strip().lower()
        for name, val in br.items():
            if isinstance(name, str) and name.strip().lower() == arch_key:
                if isinstance(val, bool):
                    return None
                try:
                    recorded = float(val)
                except (TypeError, ValueError):
                    return None
                return (recorded, name) if np.isfinite(recorded) and recorded > 0.0 else None
    raw_ratio = entry.get("ratio", 0.0)
    if isinstance(raw_ratio, bool):
        return None
    recorded = float(raw_ratio)
    if not np.isfinite(recorded) or recorded <= 0.0:
        return None
    return recorded, None


def scenario_recorded_ratio(
    label: str, table: dict, blas_arch: str | None = None
) -> float | None:
    """Recorded CPU ratio for ``label``, honoring ``blas_ratios`` for the active BLAS arch."""
    found = _scenario_ratio_entry(label, table, blas_arch=blas_arch)
    return None if found is None else found[0]


def scenario_budget(
    label: str, table: dict, blas_arch: str | None = None
) -> float | None:
    """This scenario's allowed work ratio, or None when unrecorded.

    The floor is a per-machine escape hatch for a box whose cheap scenarios
    are noisier than the factor tolerates; it is 0.0 here because this one's
    are not (see SCENARIO_BUDGET_FLOOR_RATIO). Whenever it is non-zero it,
    not the factor, is the budget for every scenario recorded below
    floor / factor -- which is why the detection check refuses a floor that
    would let any recorded scenario reach DETECTION_TARGET times its cost.
    """
    recorded = scenario_recorded_ratio(label, table, blas_arch=blas_arch)
    if recorded is None:
        return None
    return max(
        recorded * SCENARIO_BUDGET_FACTOR, SCENARIO_BUDGET_FLOOR_RATIO
    )


def scenario_verdict(
    label: str,
    ratio: float,
    table: dict[str, dict],
    blas_arch: str | None = None,
) -> tuple[str | None, str | None] | None:
    """One scenario's budget verdict: (over-budget line, stale-cheap line).

    None when the scenario has no recorded budget. Lifted out of the sweep in
    `__main__` so a check can import it (R9 D7-s1-02): deleting the per-scenario
    comparison there left every runnable check green, and `scenario_budget`
    itself ran zero times under both drivers that reach this file.
    """
    found = _scenario_ratio_entry(label, table, blas_arch=blas_arch)
    if found is None:
        return None
    recorded, matched_arch = found
    allowed = max(recorded * SCENARIO_BUDGET_FACTOR, SCENARIO_BUDGET_FLOOR_RATIO)
    arch_tag = f" [BLAS {matched_arch}]" if matched_arch else ""
    over = stale = None
    if ratio > allowed:
        over = (f"{label} at {ratio:.1f}x its reference vs its own "
                f"budget {allowed:.1f}x (recorded {recorded:.1f}x "
                f"x {SCENARIO_BUDGET_FACTOR:.0f}){arch_tag}")
    if stale_cheap_verdict(ratio, recorded):
        stale = (f"{label} at {ratio:.1f}x vs recorded {recorded:.1f}x "
                 f"(cheaper by more than {SCENARIO_STALE_FACTOR:g}x: "
                 f"re-record, or a regression back to the old cost "
                 f"would pass unnoticed){arch_tag}")
    return over, stale


def stale_cheap_verdict(observed: float, recorded: float) -> bool:
    """Has this figure fallen far enough that its record is stale-high?

    Extracted from the sweep loop so both ends of its range are exercised by
    a check rather than by the sweep happening to contain an example, and
    shared by the cost and the solver-work tables so they cannot drift
    apart. Two later groups (#288, #289) make scenarios cheaper on purpose;
    this is the rule that has to keep saying so instead of being quietly
    re-fitted around.
    """
    return observed < recorded / SCENARIO_STALE_FACTOR


#: Re-solves a scenario whose single solve reading exceeded its own
#: recorded budget (SCENARIO_BUDGET_FACTOR) is judged on, before the
#: reading fails the run (round-9, #1947). One solve's ratio against the
#: recorded table is one reading of the machine: the same nightly burst
#: that read the null control's kernel at 2.13x read its solve at 8.0x its
#: reference against a 7.9x budget, over by the width of one noisy solve.
#: The budget itself stays at 3.0 -- it is sized to the measured 2.28x
#: cross-platform bimodality, and a raise to clear the observed 3.04x
#: single reading would leave under 10 % and price every genuine
#: single-scenario regression past 3.3x. The median of this many re-solves
#: decides instead: a runner burst lifts one solve, not the median of
#: three; a scenario genuinely over its budget re-measures over it.
BUDGET_REMEASURE_ROUNDS = 3


def budget_remeasure_verdicts(
    rows: list[tuple[str, float, str]],
    combos_by_label: dict[str, dict],
    budget_table: dict[str, dict],
    unit,
    rounds: int = BUDGET_REMEASURE_ROUNDS,
    solve=None,
    sample=None,
) -> tuple[list[str], list[str]]:
    """Re-measure over-budget readings; return the verdicts that stand.

    One solve's ratio against the recorded table is one reading of the
    machine, and the nightly's null control died on exactly that (#1947):
    a runner burst read summer/1z/dhw/fuse-cap at 8.0x its reference
    against a 7.9x budget, over by the width of one noisy solve, on an
    unchanged plan two same-day runs passed. Each row is (label, ratio,
    message) -- a scenario_verdict ``over`` line from the sweep. Every
    over-budget scenario is re-solved ``rounds`` times on the sweep
    loop's own ruler, in the loop's own order: take a fresh reference
    sample (``sample`` -- the sweep passes ``calibration.sample``, the
    same hook it takes before every solve it judges, whose reading is
    what updates the trailing median), then read the unit as it then
    stands (``unit()``), then solve, then divide by it. That is the loop
    comment's own doctrine -- the ruler and the thing being measured see
    the same machine -- and #1954's review refused the shape where the
    sample hook was claimed in four places and wired nowhere: without
    the sample the divisor is a unit frozen before any re-solve ran, a
    ruler the sweep itself does not use. A burst lifts one solve, not a
    median of three; a scenario genuinely over its budget re-measures
    over it, so the channel's floor stays where SCENARIO_BUDGET_FACTOR
    put it. Returns (kept, notes): ``kept`` the over lines that stand
    (each marked with its confirming median), ``notes`` the scenarios
    whose median cleared, reported rather than failed.
    ``solve(combo)`` returns one solve's CPU ms, ``sample()`` takes one
    reference sample and ``unit()`` reads the divisor; the stubs are how
    the decision and its wiring are pinned without a clock, the shape
    per_call_cost_rounds's ``solve`` established.
    """
    kept: list[str] = []
    notes: list[str] = []
    for label, ratio, message in rows:
        combo = combos_by_label[label]
        one_solve = solve if solve is not None else (
            lambda c: float(build_case(**c)["solve_cpu_ms"])
        )
        take_sample = sample if sample is not None else (lambda: None)
        ratios = []
        for _ in range(rounds):
            take_sample()
            ratios.append(float(one_solve(combo)) / unit())
        median = float(np.median(ratios))
        re_verdict = scenario_verdict(label, median, budget_table)
        re_over = None if re_verdict is None else re_verdict[0]
        if re_over is None:
            notes.append(
                f"{label} re-solved {rounds}x on the sweep's own ruler -- "
                f"a fresh reference sample, then the trailing-median unit "
                f"that sample updates, then the solve -- median {median:.1f}x "
                f"its reference (min {min(ratios):.1f}x, max "
                f"{max(ratios):.1f}x), within its budget -- the sweep's "
                f"single reading of {ratio:.1f}x was runner variance, not a "
                f"regression (#1947)"
            )
        else:
            kept.append(
                f"{message}; confirmed at median {median:.1f}x over "
                f"{rounds} re-solves (min {min(ratios):.1f}x, max "
                f"{max(ratios):.1f}x)"
            )
    return kept, notes


def work_over_verdict(
    observed: int, recorded: int, factor: float = SCENARIO_WORK_FACTOR
) -> bool:
    """Has this scenario's solver work grown past its recorded count?

    The sweep and the checks that prove the sweep can fail both call this
    one function, so a test cannot pass by re-implementing the comparison it
    is meant to pin (tests/README.md). Deleting the body's comparison turns
    four named checks red; the mutation proof is in the PR for #346.
    """
    return observed > recorded * factor


def vouched_work(evals: int, base_evals: int, simulate: int | None, base_simulate: int | None) -> float:
    """How much more a solve may cost for the work it was counted doing: the larger count ratio, never under 1.

    A solve also costs what no count moves. One that drops evaluations is
    cheaper and dearer per evaluation, so work saved lowers no allowance: the
    baseline's own cost stays allowed.
    """
    ratio = evals / base_evals
    if isinstance(base_simulate, int) and base_simulate > 0 and simulate is not None:
        ratio = max(ratio, int(simulate) / base_simulate)
    return max(1.0, ratio)


def simulate_work_factor(table: dict, label: str, base_sim: int) -> float:
    """The simulate-channel factor for one scenario: its recorded allowance
    where one applies, else SCENARIO_WORK_FACTOR.

    The allowance is one scenario's recorded raise for a change that
    legitimately multiplies its simulate work on an unchanged plan
    (R11-SEAM-solver, D0-s2-01: the wood-covered start set; owner-mandate
    raise, CLAUDE.md rule 2). It applies only while the live baseline still
    reads the pre-change count (below ``baseline_below``, the geometric mean
    of the pre-change 37824 and post-change 122592 counts), so once main
    carries the change the global factor judges the scenario again and the
    allowance is inert -- it never widens the gate on any other scenario or
    channel.
    """
    row = table.get(label)
    allow = row.get("simulate_allowance") if isinstance(row, dict) else None
    if isinstance(allow, dict) and base_sim < allow["baseline_below"]:
        return float(allow["factor"])
    return SCENARIO_WORK_FACTOR


#: A hot-water kernel reading below this many ms is one the clock cannot judge:
#: a few hundred 5-10 us calls, each timed by two reads of the same clock.
DHW_KERNEL_MIN_MS = 5.0


def kernel_parts(
    here_ms: float, base_ms: float, vouched: float,
    here_dhw: tuple[int, float] | None, base_dhw: tuple[int | None, float | None],
) -> list[tuple[str, float, float, float]]:
    """``(name, here, baseline, vouched work)`` of each kernel judged on its own (D9-s3-74).

    The hot-water step is a small share of the kernel seconds, so twice its cost
    never reaches SCENARIO_KERNEL_FACTOR in the sum; it is judged on its own
    steps. ``*_dhw`` is ``(steps, ms)``. A baseline that does not meter it apart
    is judged on the sum, as before.
    """
    base_steps, base_dhw_ms = base_dhw
    if here_dhw is None or not base_steps or base_dhw_ms is None or base_dhw_ms < DHW_KERNEL_MIN_MS:
        return [("kernel", here_ms, base_ms, vouched)]
    steps, dhw_ms = here_dhw
    parts = [("space kernel", here_ms - dhw_ms, base_ms - base_dhw_ms, vouched),
             ("hot-water kernel", dhw_ms, base_dhw_ms, max(1.0, steps / base_steps))]
    return [part for part in parts if part[2] > 0.0]


def kernel_cost_over_verdict(
    observed_ms: float, baseline_ms: float, vouched_ratio: float = 1.0
) -> bool:
    """Has the kernel's own CPU cost grown past what its counts vouch for?

    Round-5 D9-07's shape: both count channels at 1.0000x, the plan
    bit-identical, the seams twice as dear per call. ``vouched_ratio`` is
    the larger count ratio the same solve already reported (evaluations,
    simulate step-equivalents): work the counts saw may spend
    proportionally more kernel CPU (#1208's restarts sit at 1.80x of both
    counts on an unchanged plan), so what this judges is the PER-CALL
    cost -- kernel CPU per unit of counted work, with the work divided
    out. Judged against the baseline captured beside the run, never the
    recorded table; SCENARIO_KERNEL_FACTOR above records why. Shared by
    the sweep's comparison and the checks that prove the comparison can
    fail, for the same reason work_over_verdict is.
    """
    return observed_ms > baseline_ms * vouched_ratio * SCENARIO_KERNEL_FACTOR


#: The whole-solve CPU channel (R10 D9-s3-01). Every channel above meters a
#: named quantity -- scipy's evaluations, the simulate step-equivalents, the
#: three kernels' own seconds, the production calls -- or the solve's CPU
#: against the recorded table at SCENARIO_BUDGET_FACTOR 3.0. A per-call
#: slowdown in code outside the kernels (the objective assembly, the cost
#: terms, L-BFGS-B's Python, the multi-start bookkeeping: about half the
#: solve) moves none of the named quantities, and an injected exact 2x of
#: the whole solve tripped no check on 5 of 5 scenarios.
#:
#: One scenario's solve CPU against the baseline beside it still moves
#: 1.10-1.44x of itself (#346), which is why capture_work_rows refused it
#: per scenario. The MEDIAN over the covered scenarios does not: the same
#: machine solves both halves minutes apart, a runner's basin choice cancels
#: as it does for the counts, the work the counts vouch for is divided out
#: per scenario as kernel_cost_over_verdict does, and one scenario's noise
#: reaches the median not at all. The factor is this file's derivation for
#: every budget it holds to DETECTION_TARGET: the geometric midpoint between
#: an unchanged tree (1.0) and the regression the gate must see, so the
#: margin against a false failure equals the margin against a miss. What it
#: does not see is a slowdown confined to fewer than half the covered
#: scenarios. The same ratios are therefore also read per scenario
#: (judge_solve_cpu, D9-s3-71), and the time itself per kind of house and day
#: (judge_kind_time, D9-s3-02). A reading over the factor is solved again on both
#: trees before it counts.
SWEEP_SOLVE_CPU_FACTOR = DETECTION_TARGET ** 0.5
#: A Raspberry Pi 4 core's time over this machine's, the assumption
#: dev/governance/dimensions/criteria/D9-criteria.md states. Printed, never judged.
PI4_FACTOR = 5.0


def solve_cpu_ratios(
    observed_ms: dict[str, float],
    observed_evals: dict[str, int],
    observed_simulate: dict[str, int],
    baseline: dict[str, dict],
    covered: list[str],
) -> dict[str, float]:
    """Each ``covered`` scenario's solve CPU over the baseline's, on work the counts vouch for.

    ``covered`` is work_drift_compare's population (same plan both sides).
    A scenario with no positive solve CPU on either side is not judged, and
    has no entry.
    """
    ratios = {}
    for label in covered:
        entry = baseline.get(label) or {}
        base_ms = entry.get("solve_cpu_ms")
        got_ms = observed_ms.get(label, 0.0)
        if not isinstance(base_ms, (int, float)) or base_ms <= 0.0 or got_ms <= 0.0:
            continue
        vouched = vouched_work(observed_evals[label], entry["evals"], observed_simulate[label], entry.get("simulate"))
        ratios[label] = got_ms / (float(base_ms) * vouched)
    return ratios


def drifted_rows(ratios: dict[str, float], table: dict[str, dict]) -> list[str]:
    """The rows that cost over SWEEP_SOLVE_CPU_FACTOR times their record, the most drifted first (#5508).

    Printed, never red: each merge is judged against its own parent, so growth since a row was recorded is seen here
    while it is still inside SCENARIO_BUDGET_FACTOR, before clock noise alone can carry the row over its budget.
    """
    over = {label: ratio / recorded for label, ratio in ratios.items()
            if (recorded := scenario_recorded_ratio(label, table)) is not None and ratio > SWEEP_SOLVE_CPU_FACTOR * recorded}
    return [f"{label} at {ratios[label]:.2f}x, {over[label]:.2f} times its record" for label in sorted(over, key=over.__getitem__, reverse=True)]


def solve_cpu_median(
    observed_ms: dict[str, float],
    observed_evals: dict[str, int],
    observed_simulate: dict[str, int],
    baseline: dict[str, dict],
    covered: list[str],
) -> tuple[float | None, int]:
    """The median of solve_cpu_ratios, and how many it judged; None when none
    were. Shared by the sweep and the checks that prove it can fail, so a test
    cannot pass by re-implementing the statistic it pins.
    """
    ratios = solve_cpu_ratios(observed_ms, observed_evals, observed_simulate, baseline, covered)
    return (float(np.median(list(ratios.values()))) if ratios else None), len(ratios)


def judge_solve_cpu(ratios: dict[str, float], remeasure) -> tuple[list[str], str]:
    """``(slow scenarios, note)`` of solve_cpu_ratios.

    One reading of one solve moves by up to 1.44x on unchanged work (#346), so
    a scenario over SWEEP_SOLVE_CPU_FACTOR is solved again on both trees and its
    medians decide. ``remeasure(labels)`` returns ``(ratios, note)``, the ratios
    None when the re-solve failed: the first readings then stand.
    """
    doubt = sorted(label for label, ratio in ratios.items() if solve_cpu_over_verdict(ratio))
    note = "no scenario's solve CPU over the factor"
    if doubt:
        again, note = remeasure(doubt)
        ratios = {**ratios, **(again or {})}
    return [f"{label}: {ratio:.2f}x" for label, ratio in sorted(ratios.items()) if solve_cpu_over_verdict(ratio)], note


def judge_kind_time(
    observed_ms: dict[str, float], baseline: dict[str, dict], kinds: dict[str, tuple[str, ...]], remeasure,
) -> tuple[dict[str, tuple[float, int]], list[str], str]:
    """``({kind: (time ratio, scenarios)}, kinds without a baseline, note)`` over solve_kinds' names.

    A kind's time is its scenarios' solve CPU, summed on both trees, whatever
    work the solves took and whether or not a plan changed, as
    sweep_budget_verdict reads the sweep. So neither more work at a dearer price
    nor a cheap day that kept its plan can hide a dearer heating day. A kind over
    SWEEP_SOLVE_CPU_FACTOR has a scenario over it; those are solved again first.
    ``remeasure(labels)`` returns ``({label: (ms here, ms there)}, note)``, or
    None for the readings when it failed: the first then stand.

    Meant stricter than the count channels: growth they pass is refused here
    where a kind takes longer by it. It sees one re-planned scenario only as
    far as that moves its kind's sum; the sweep prints each one apart.
    """
    read = {label: (ms, float(baseline[label]["solve_cpu_ms"])) for label, ms in observed_ms.items()
            if float((baseline.get(label) or {}).get("solve_cpu_ms") or 0.0) > 0.0}
    members: dict[str, list[str]] = {}
    for label, names in kinds.items():
        for kind in names:
            members.setdefault(kind, [])
            if label in read:
                members[kind].append(label)

    def grown() -> dict[str, tuple[float, int]]:
        return {kind: (sum(read[lb][0] for lb in labels) / sum(read[lb][1] for lb in labels), len(labels))
                for kind, labels in sorted(members.items()) if labels}

    doubt = sorted({lb for kind, (ratio, _) in grown().items() if solve_cpu_over_verdict(ratio)
                    for lb in members[kind] if solve_cpu_over_verdict(read[lb][0] / read[lb][1])})
    note = "no kind's solve time over the factor"
    if doubt:
        again, note = remeasure(doubt)
        read.update(again or {})
    return grown(), sorted(kind for kind, labels in members.items() if not labels), note


def second_look(
    repo: str, ref: str, labels: list[str], rounds: int = BUDGET_REMEASURE_ROUNDS
) -> tuple[dict[str, dict] | None, dict[str, dict] | None, str]:
    """``(this tree's rows, ref's rows, note)`` of ``labels``, each side solved ``rounds`` times
    in turn in a fresh process, with the median solve CPU; rows None when a solve failed."""
    sides: dict[str, list[dict]] = {"base": [], "here": []}
    started = time.perf_counter()
    with baseline_worktree(repo, ref) as (worktree, tmp, where):
        if worktree is None:
            return None, None, f"no worktree to re-solve {labels} in: {where}"
        for turn in range(rounds):
            for side, root in (("base", worktree), ("here", repo)):
                rows, note = capture_work_rows(root, os.path.join(tmp, f"cpu{turn}{side}.json"), labels)
                if rows is None or set(labels) - set(rows):
                    return None, None, f"re-solving {labels} ({side}) failed: {note}"
                sides[side].append(rows)
    here, base = (
        {lb: {**got[0][lb], "solve_cpu_ms": float(np.median([rows[lb]["solve_cpu_ms"] for rows in got]))}
         for lb in labels}
        for got in (sides["here"], sides["base"])
    )
    return here, base, (
        f"solve CPU: re-solved {len(labels)} scenario(s) {rounds}x on both trees in "
        f"{time.perf_counter() - started:.1f} s; "
        + "; ".join(f"{lb} median {here[lb]['solve_cpu_ms']:.0f} ms against {base[lb]['solve_cpu_ms']:.0f} ms"
                    for lb in labels)
    )


def second_ratios(here: dict[str, dict] | None, base: dict[str, dict] | None) -> dict[str, float] | None:
    """solve_cpu_ratios of a second look's rows; None when it failed."""
    if here is None or base is None:
        return None
    columns = ({lb: row[key] for lb, row in here.items()} for key in ("solve_cpu_ms", "evals", "simulate"))
    return solve_cpu_ratios(*columns, base, list(here))


def solve_cpu_over_verdict(ratio: float) -> bool:
    """Did the sweep's solve CPU, by median or by sum, grow past
    SWEEP_SOLVE_CPU_FACTOR?"""
    return ratio > SWEEP_SOLVE_CPU_FACTOR


def sweep_budget_verdict(
    sweep_ratio: float,
    observed_cpu_ms: dict[str, float],
    baseline_work: dict[str, dict],
) -> tuple[bool, str, str]:
    """Judge the whole sweep on one host's baseline, or fall back to SWEEP_BUDGET_RATIO.

    Returns ``(ok, summary, detail)``. Solve CPU summed over the scenarios
    both trees solved, against SWEEP_SOLVE_CPU_FACTOR (P845): the ratio to
    the reference solve does not travel between hosts, and an unchanged tree
    has read over its fixed budget on some of them. The sum adds two things
    to solve_cpu_median at the same factor: a scenario this branch re-planned
    is in it, and a slowdown confined to a dear minority of scenarios moves
    it, where the median holds still.
    """
    head_total = 0.0
    base_total = 0.0
    shared = 0
    for label, got_ms in observed_cpu_ms.items():
        base_ms = (baseline_work.get(label) or {}).get("solve_cpu_ms")
        if (
            isinstance(base_ms, (int, float))
            and not isinstance(base_ms, bool)
            and np.isfinite(base_ms)
            and base_ms > 0.0
            and isinstance(got_ms, (int, float))
            and not isinstance(got_ms, bool)
            and np.isfinite(got_ms)
            and got_ms > 0.0
        ):
            head_total += float(got_ms)
            base_total += float(base_ms)
            shared += 1
    if base_total > 0.0:
        ratio = head_total / base_total
        ok = not solve_cpu_over_verdict(ratio)
        summary = (
            f"same-host sweep CPU: {head_total / 1000.0:.1f} s vs baseline "
            f"{base_total / 1000.0:.1f} s = {ratio:.4f}x over {shared} "
            f"scenario(s); factor is {SWEEP_SOLVE_CPU_FACTOR:.3f}x "
            f"(reference ratio {sweep_ratio:.2f}x vs fallback "
            f"{SWEEP_BUDGET_RATIO:.2f}x)"
        )
        detail = (
            f"{head_total / 1000.0:.1f} s vs baseline {base_total / 1000.0:.1f} s "
            f"= {ratio:.4f}x over {shared} scenario(s), over the "
            f"{SWEEP_SOLVE_CPU_FACTOR:.3f}x same-host factor"
        )
        return ok, summary, detail
    ok = sweep_ratio <= SWEEP_BUDGET_RATIO
    summary = (
        f"fallback budget is {SWEEP_BUDGET_RATIO:.2f}x (no same-host baseline)"
    )
    detail = (
        f"sweep ratio {sweep_ratio:.2f}x, over the "
        f"{SWEEP_BUDGET_RATIO:.2f}x fallback budget"
    )
    return ok, summary, detail


#: Interleaved rounds the per-call-cost arm solves (round-5 D9-07). One
#: plain solve against one doubled solve is a ratio of two single ~50 ms
#: kernel readings, and under contention one reading moves by more than
#: the 1.11x a 2x clears SCENARIO_KERNEL_FACTOR by, so the arm missed on
#: runners (x1.51, x1.57). The median of each arm's rounds is its reading,
#: and the rounds interleave so slow drift lands on every arm.
KERNEL_ARM_ROUNDS = 7
#: At most this many batches of KERNEL_ARM_ROUNDS when a median lands in the
#: kernel doubt band (per_call_cost_rounds); an arm outside it pays one.
KERNEL_ARM_BATCHES = 3
#: The sweep's own kernel rule reads one solve per scenario per tree, so
#: it rides the same razor: one reading of a real 2x went as low as x1.518
#: under forced contention (the arm's single-pair shape, in the PR that
#: added this), below the factor. A scenario whose single reading lands
#: between this floor and SCENARIO_KERNEL_FACTOR is re-solved on both trees
#: and judged on the median of KERNEL_DOUBT_ROUNDS interleaved readings.
#: The floor sits under that lowest real-2x reading, and above the highest
#: reading of an unchanged solve on the same load
#: (dev/audit/harnesses/d907_kernel_band.py's clean arm), so a clean
#: tree is not re-solved. It only decides what gets measured again; the
#: factor alone decides what fails.
#: Since #1947 a single reading OVER the factor is re-measured the same
#: way instead of failing the run: the nightly's null control read one
#: 2.13x on an unchanged plan (99 ms of kernel CPU against a 47 ms
#: baseline, run 37189092011) -- one reading's noise floor measured ABOVE
#: the factor, so headroom sized to clear it would sit past
#: DETECTION_TARGET and hide a real 2x. The medians decide instead.
KERNEL_DOUBT_FLOOR = 1.50
KERNEL_DOUBT_ROUNDS = 3


def cpu_scaler(factor: float = 2.0):
    """A wrapper factory that makes each call of a seam cost ``factor``
    times its CPU.

    The wrapped seam runs once and then burns ``factor - 1`` times its own
    measured CPU, net of the three clock reads the burn adds inside the
    meter (its two own and the loop's last), which on ~8 us step calls
    would otherwise read as a few percent over.
    """
    started = time.process_time()
    for _ in range(1000):
        time.process_time()
    clock = (time.process_time() - started) / 1000.0

    def doubled(seam):
        def _twice(*args, **kwargs):
            started = time.process_time()
            res = seam(*args, **kwargs)
            ended = time.process_time()
            until = ended + (factor - 1.0) * (ended - started) - 3.0 * clock
            while time.process_time() < until:
                pass
            return res
        return _twice
    return doubled


def per_call_cost_rounds(
    probe: dict, rounds: int = KERNEL_ARM_ROUNDS, solve=None,
    seams: tuple[str, ...] = ("_batch_wrapped", "_step_wrapped"),
    channel=lambda run: float(run.get("solver_kernel_ms", 0.0)),
):
    """Solve ``probe`` plain, with every kernel seam call's CPU doubled, and
    plain again, ``rounds`` times interleaved; return the three arms' median
    kernel milliseconds and the last doubled and second-plain runs. While
    either median sits in the kernel doubt band after a batch of ``rounds``,
    another batch is solved and the medians are taken over all of them, up
    to KERNEL_ARM_BATCHES batches; a median outside the band stops it.

    The first plain arm is the baseline, the doubled arm the injection
    (through the class attributes SolverWork hooks), and the second plain
    arm an independent null solved beside them -- a null compared with its
    own numbers cannot fire, so it pins nothing.

    The injection spends each seam call's own CPU a second time, rather
    than repeating the call as the finder did: a repeat of an identical
    call runs on warm caches and costs less than the first under
    contention (medians in the PR that added this), so "twice" delivered
    a few percent under 2x of a margin that is only 11 %. Burning the
    measured CPU is 2x per call on any machine, net of the clock reads
    the burn itself adds.

    ``solve(kind)`` returns one run dict for ``kind`` in "base", "slow" and
    "null"; left None it is the real solve above. A stub is how the round
    and batch decisions are pinned without a clock. ``seams`` are the
    SolverWork attributes doubled and ``channel`` reads the meter off a run.
    """
    saved = {seam: getattr(SolverWork, seam) for seam in seams}
    _cost_twice = cpu_scaler(2.0) if solve is None else None

    def _real(kind: str) -> dict:
        if kind != "slow":
            return build_case(**probe)
        for seam, real in saved.items():
            setattr(SolverWork, seam, _cost_twice(real))
        try:
            return build_case(**probe)
        finally:
            for seam, real in saved.items():
                setattr(SolverWork, seam, real)
            # build_case's own __exit__ re-published the wrappers onto the
            # production seams, so restoring the class attributes alone
            # would leave the doublers reachable from the module.
                setattr(ThermalModel, real.__name__, real)

    solve = solve or _real
    base_ms, slow_ms, null_ms = [], [], []
    slower = null = None

    def _in_doubt() -> bool:
        # Either median inside the kernel doubt band: the same band the
        # sweep re-solves (judge_work), for the same reason -- a 2x median
        # read at x1.780 on an idle Linux runner at seven rounds.
        base = float(np.median(base_ms))
        return any(
            base * KERNEL_DOUBT_FLOOR < float(np.median(arm))
            <= base * SCENARIO_KERNEL_FACTOR
            for arm in (slow_ms, null_ms)
        )

    for _ in range(rounds * KERNEL_ARM_BATCHES):
        if len(base_ms) >= rounds and len(base_ms) % rounds == 0 and not _in_doubt():
            break
        base_ms.append(channel(solve("base")))
        slower = solve("slow")
        slow_ms.append(channel(slower))
        null = solve("null")
        null_ms.append(channel(null))
    return (float(np.median(base_ms)), float(np.median(slow_ms)),
            float(np.median(null_ms)), slower, null)


def rss_attrib_fail_threshold(recorded_attrib: float) -> float:
    """The scenario-attributable RSS growth (MiB) a probe may show before
    the check fails.

    The input is the RECORDED attributable component (probe watermark
    minus the same run's empty-probe baseline), never the absolute
    watermark: the ~75-95 MiB of interpreter+numpy every probe carries is
    platform-shaped, and budgeting it is what made the old 150-MiB floor
    the whole rule -- a scenario had to reach 2.53-2.64x its record
    before failing, against DETECTION_TARGET 2.0 (#949, round 4 D9-06).

    One measured concession, the memory twin of the basin-bimodality
    note above SCENARIO_BUDGET_FACTOR: the clean attributable watermark
    is solver-path dependent -- nine same-box probes of winter/pv
    measured 6.7-14.1 MiB, a 2.1x spread on an unchanged tree -- so the
    recorded value is the observed MAXIMUM over the recorder's passes
    (see record_memory_table), and this threshold keeps 50 % of margin
    above that maximum. A sub-2x regression can therefore hide in the
    clean spread on a single low draw, and the traced arm -- whose clean
    spread is ~1 % -- is the precise detector for Python-side growth;
    this arm is the one that sees what tracemalloc cannot, at the
    multiples that make a genuine watermark move unmistakable (the #949
    demonstration: a doubling of the recorded peak lands 8-9x over its
    attributable record).

    The maximum must be sampled DEEP, and across contexts, not merely
    often: on 2026-09-13 winter/cycle's three recorder passes topped at
    9.4 MiB and a clean gate-context draw the same day reached 14.4 --
    a first quiet full run reds on a record taken only under one context,
    which is a sampling defect, not a regression. The recorder now takes
    five passes on every scenario (record_memory_table), and a clean gate
    run's own probes are samples too: re-record with the gate draw
    folded in when a red names a scenario whose record is thinner than
    that. A red that survives a re-record on a deeper sample is the
    regression this arm exists for.

    Shared by the memory pass's comparison and the detection check below,
    for the same reason work_over_verdict is: a budget the check cannot
    see drifting is a budget nobody re-derives, and a rule that only
    exists at its call site cannot be held to DETECTION_TARGET by
    anything. No additive floor on either axis, for the reason
    SCENARIO_BUDGET_FLOOR_RATIO is 0.0: a floor that dominates the factor
    blinds the smallest records, and the detection check refuses it.
    """
    return recorded_attrib * MEMORY_BUDGET_FACTOR


#: How many slots short of its rebuild `intern_fill_readings` leaves the
#: interned-string table before a probe's traced window. Each of the seven
#: probed solves consumes three slots on the cloud seat's image (forked counts
#: around build_case; filled 1-3 short a traced solve crossed in 9 of 9 runs,
#: 4 or 6 short in none of 4), so one is the edge any solve that interns at
#: all crosses.
INTERN_FILL_SHORT = 1
#: How far a fill-perturbed probe may read from the clean probe of the same
#: scenario, in MiB: under a third of the smallest table step measured (1.83
#: MiB, CI) and over ten times the same-box spread (2.05-2.07, five probes).
INTERN_FILL_TOLERANCE_MIB = 0.5

#: B4 of `dev/governance/dimensions/criteria/D9-criteria.md`: retained growth
#: at most 10 MiB over the 52,560 cycles of a year at the shortest interval,
#: in bytes per solve (one full solve per cycle, the floor of B1's count).
#: Production runs every solve in ONE long-lived worker interpreter
#: (coordinator ``_ensure_worker``). Bytes a solve retains there accumulate
#: until the worker restarts. A one-solve probe reads a peak and cannot see
#: them (#4594: a 2 KiB/solve leak left every probe verdict ``pass``).
RETAIN_BUDGET_B_PER_SOLVE = 10 * 1024 * 1024 / 52560
#: Untraced solves before the retention arm's trace starts: B4's 200
#: warm-up cycles, filling the solve's own caches at untraced speed.
RETAIN_WARMUP_SOLVES = 200
#: Traced solves discarded before the measured window. Starting the trace
#: reads as growth: bounded interpreter and library caches turn their
#: untraced entries over for traced ones. One snapshot diff named scipy's
#: constraint and line-search arrays, threadpoolctl symbol names and
#: attribute-name strings. So the slope decays with TRACED solves, not with
#: solves. On summer/1z/space, three draws each (#4594), the next 60 solves
#: read 334-427 B/solve after 400 untraced and 10 traced, over B4. They read
#: 89-131 after 200 untraced and 120 traced, and 42-79 after 180 traced.
RETAIN_TRACED_WARMUP = 180
#: The measured window B4 names: 60 solves.
RETAIN_WINDOW = 60
#: The arm's in-process positive control: bytes appended to a list per
#: optimize() call for RETAIN_PERTURB_WINDOW further traced solves, about
#: ten times B4 -- the leak #4594 showed every one-solve probe passing.
RETAIN_PERTURB_BYTES = 2048
RETAIN_PERTURB_WINDOW = 30


def retained_slope_b_per_solve(readings) -> float:
    """Least-squares slope of traced-current readings, bytes per solve.

    One reading per solve, each taken after ``gc.collect()``; a slope, not
    last-minus-first, so one solve's transient tail does not decide it.
    """
    n = len(readings)
    if n < 2:
        raise ValueError(f"a slope needs two readings, got {n}")
    mean_x = (n - 1) / 2.0
    mean_y = sum(readings) / n
    num = sum((x - mean_x) * (y - mean_y) for x, y in enumerate(readings))
    den = sum((x - mean_x) ** 2 for x in range(n))
    return num / den


def retention_over_budget(slope_b_per_solve: float) -> bool:
    """Whether a retained-growth slope breaks B4 (RETAIN_BUDGET_B_PER_SOLVE).

    The one verdict both retention checks of the memory pass call: the
    clean window must not break it and the perturbed window must.
    """
    return slope_b_per_solve > RETAIN_BUDGET_B_PER_SOLVE


def retention_readings(spec: dict, env: dict) -> dict:
    """One long-lived process's retained growth per solve, and its control.

    Launches ``--memory-retain``: RETAIN_WARMUP_SOLVES untraced and
    RETAIN_TRACED_WARMUP traced solves of ``spec`` in one interpreter, the
    way the production worker accumulates them. Returns the traced window's
    slope (``slope_b``). Also returns the slope of a further window with
    RETAIN_PERTURB_BYTES retained per optimize() call
    (``perturbed_slope_b``), which must read over B4 or the clean slope
    proves nothing.
    """
    out = _run_memory_probe(["--memory-retain", json.dumps(spec)], env)
    return {
        "slope_b": float(out["slope_b"]),
        "perturbed_slope_b": float(out["perturbed_slope_b"]),
        "optimize_calls": int(out["optimize_calls"]),
    }


def intern_fill_readings(spec: dict, env: dict) -> dict:
    """One scenario's traced peak with the interned table left nearly full.

    The traced arm's second precondition: the reading belongs to the tree,
    not to where the probe process's import fill left the interpreter's
    interned-string table. A solve interns a handful of fresh strings; a
    probe whose fill sits that close to the table's rebuild is charged the
    whole new table (1.83 MiB on CI), and the fill moves a few slots from
    one process to the next, so one tree read 2.1 MiB in one run and 3.9 in
    the next (R10-HOTFIX-STRESS-MEM-PEAK-2). This puts the probe on that
    edge: INTERN_FILL_SHORT slots short of the rebuild, counted in the
    probe's own forked child. ``bare`` is the same fill with the probe's
    headroom step skipped -- the null control that shows the fill lands.
    """
    args = [
        "--memory-probe", json.dumps(spec),
        "--intern-fill-short", str(INTERN_FILL_SHORT),
    ]
    filled = _run_memory_probe(args, env)
    bare = _run_memory_probe(args + ["--no-intern-headroom"], env)
    return {
        "interns_to_rebuild": int(filled["interns_to_rebuild"]),
        "filled_mb": float(filled["traced_mb"]),
        "bare_mb": float(bare["traced_mb"]),
    }


def traced_fail_threshold(recorded_traced: float) -> float:
    """The traced peak (MiB) a probe may reach before the check fails.

    The old `+ 2` additive went with the 150-MiB RSS floor: it put the
    threshold at 2.59x on a 1.83 MiB record and 3.77x on the smallest
    (0.88 MiB), blind to the target in both; the measured run-to-run
    spread of the traced peak is a tenth of a MiB or so (3.46-3.47 over
    five same-box repetitions, 3.4 on a Linux CI runner, against a 3.46
    record), which a bare factor absorbs with an order of magnitude to
    spare.
    """
    return recorded_traced * MEMORY_BUDGET_FACTOR


def import_floor_over_verdict(here_mb: float, base_mb: float) -> bool:
    """Did the empty probe's watermark grow past MEMORY_BUDGET_FACTOR times
    the baseline tree's, measured on this host? The attributable rule
    subtracts it, so nothing else limits import-time memory (D9-s3-04).
    """
    return here_mb > base_mb * MEMORY_BUDGET_FACTOR


def base_import_floor_mb(repo: str, ref: str) -> tuple[float | None, str]:
    """``ref``'s own empty-probe watermark, or None and why not."""
    with baseline_worktree(repo, ref) as (worktree, _tmp, where):
        if worktree is None:
            return None, where
        try:
            probe = _run_memory_probe(
                ["--memory-baseline"], _memory_probe_env(worktree), worktree
            )
        except RuntimeError as err:
            return None, str(err)[-200:]
        return float(probe["rss_mb"]), where


def attributable_reads_the_tree(
    rss_attrib: float, rss_peak: float, recorded_rss_peak: float
) -> bool:
    """Is an attributable-RSS reading about the scenario, or about the floor?

    The attributable is a difference of two SEPARATELY launched probe
    watermarks (`max(0.0, rss_peak - baseline_rss)`, see the memory
    pass), so it is floor-relative in a way the record is not, and a
    reading at that floor is the RSS arm's blindness rather than a
    cheaper tree:

      * exactly at it. A scenario probe whose ru_maxrss high-water mark
        lands at or below the empty probe's reads 0.00 MiB, and
        `_memory_baseline_main` already records that the RSS arm "says
        nothing about that scenario below the import peak".
      * and one tick above it, which is the same blindness and not a
        second thing. The watermark is rounded to 0.1 MiB, so a probe
        that clears the empty base by ONE tick reads a positive
        attributable no zero-guard can refuse. Measured on `fast (3.14)`
        run 35664329700, job 106546561583 (2026-09-21): the empty probe
        read 95.2 MiB and all six probed scenarios read 95.2-95.7 MiB,
        an attributable of 0.0-0.5 MiB against records of 9.4-16.7 MiB
        -- every scenario's whole recorded footprint below that
        platform's import floor. The traced arm refutes a cheaper tree
        independently in the same run (3.5 MiB against 3.4-3.5
        recorded, unchanged), so what that difference measures is the
        floor.

    What makes a reading the scenario's own is the watermark it was
    taken from. One empty-probe baseline is subtracted from every probe
    of a run, so a fall in the difference is a fall in the watermark;
    conversely a watermark that did not fall below its record says the
    attributable did not fall either, and whatever moved was the
    platform's own resident. The memory pass counts those readings as
    declinations rather than as judged, and prints how many.

    A tree that genuinely got cheaper lowers both, which is why this is
    a precondition rather than a floor.
    """
    return rss_attrib > 0.0 and rss_peak < recorded_rss_peak


def memory_stale_axes(
    rss_attrib: float,
    traced_peak: float,
    recorded_attrib: float,
    recorded_traced: float,
    rss_peak: float,
    recorded_rss_peak: float,
):
    """Yield (axis, observed, recorded) per memory field left stale-high.

    The CPU ratio channel has had a stale-cheap rule since D9-03
    (stale_cheap_verdict, in the sweep loop); the memory fields had none
    (round-5 D9-08), so a 3.5x memory improvement left the table
    stale-high and a later regression back to the old peak passed at
    1.0x of a record under the 1.5x over-thresholds. Same rule, same
    factor and same remedy as the ratio arm: re-record the memory half
    (`--record-memory`). A generator so the memory pass can format each
    axis with its own observed and recorded values, and so the selftest
    arms can drive it on synthetic probe recordings without launching
    the pass's subprocess probes.

    The attributable-RSS arm is judged only where its reading measures
    the scenario (`attributable_reads_the_tree`, given the probe's
    watermark and its record beside the difference): a reading that is
    the platform's import floor -- 0.00 MiB, or the 0.1-MiB tick above
    it that no zero-guard can refuse -- is not a cheaper tree. The
    traced arm takes no such witness, because it needs none: it is the
    statistic that travels (a ~1 % clean spread, and 3.5 / 1.8
    identical on the CI runner and in the record), which is why
    `rss_attrib_fail_threshold`'s docstring calls it the precise
    detector for Python-side growth.
    """
    if attributable_reads_the_tree(
        rss_attrib, rss_peak, recorded_rss_peak
    ) and stale_cheap_verdict(rss_attrib, recorded_attrib):
        yield "attributable RSS", rss_attrib, recorded_attrib
    if stale_cheap_verdict(traced_peak, recorded_traced):
        yield "traced peak", traced_peak, recorded_traced


#: What a quick solve's row is called: its scenario's label and this. The sweep
#: prints these rows and grades none: one descent's evaluations hang on the last
#: bit of a price (70, or 108 to 208, on shoulder/one-store/dhw), and no product
#: code solves this way yet. R13-QUICK-SOLVE brings both the solve and its limit.
QUICK = " (quick solve)"


def solve_again(stress, run, quick=False):
    """Solve ``run``'s house once more with its own plan in hand, as the next cycle does.

    ``quick`` is the answer to a wish: the day a degree warmer, each descent
    from one start, the plan in hand (ADR-R13-007). Until the product has such a
    solve of its own, this is where the one it will have is read. Returns the
    keys of build_case the meters need. The source is embedded in both capture
    drivers, so both trees are solved by the same text.
    """
    import dataclasses as _dc
    import inspect as _inspect
    import time as _time
    import numpy as _np
    from heatpump_optimizer import optimizer as _opt
    from heatpump_optimizer.thermal_model import ThermalModel as _Model

    config, several = run["config"], _opt._multi_start_minimize
    if quick:
        config = _dc.replace(config, **{
            name: getattr(config, name) + 1.0 for name in ("target_temp", "comfort_temp_day", "comfort_temp_night")})
    opt = _opt.HeatPumpOptimizer(_Model(run["params"]), config)
    opt._prev_shipped_plan = _np.asarray(run["result"].power_schedule, dtype=float).copy()

    def from_one(objective, candidates, *args, move_starts=None, **kwargs):
        return several(objective, candidates[:1], *args, **kwargs)

    given = {
        "initial_state": run["initial"], "prices": run["prices"], "outdoor_temps": run["outdoor"],
        "wind_speeds": run["wind"], "precipitation": run["rain"], "solar_radiation": run["solar"],
        "start_time": stress.START, "pv_surplus": run["surplus"], "space_pins": run["space_pins"],
        "power_caps_extra": run["power_caps_extra"],
        "second_source": run.get("second_source"), "source_cost": run.get("source_cost"),
        "work_budget": run.get("work_budget"),
    }
    known = _inspect.signature(stress.solve_inputs).parameters
    inputs = stress.solve_inputs(**{k: v for k, v in given.items() if k in known})
    work = stress.SolverWork()
    if quick:
        _opt._multi_start_minimize = from_one
    try:
        before = _time.process_time()
        with work:
            result = opt.optimize(inputs=inputs)
        cpu_ms = (_time.process_time() - before) * 1000.0
    finally:
        _opt._multi_start_minimize = several
    return {
        "result": result, "solve_cpu_ms": cpu_ms, "solver_evals": work.evaluations, "solver_calls": work.calls,
        "solver_simulate_steps": work.simulate_steps, "solver_kernel_ms": work.kernel_ms,
        "solver_dhw": (work.dhw_steps, work.dhw_kernel_ms) if hasattr(work, "dhw_steps") else None,
    }


#: The worker that captures one tree's solver work, run as a fresh
#: interpreter against a repository root.
#:
#: `python3 -c` rather than this file with a flag, and that is forced
#: rather than stylistic: the code being captured IS tests/stress.py, and a
#: module cannot import a second copy of itself -- `import stress` inside a
#: process that was started from tests/stress.py returns the copy already
#: in sys.modules. So the driver is the three lines tests/env_drift.py's
#: capture worker uses (chdir into the root, put its own paths first,
#: import from it), executed in a child that has never imported anything
#: from this tree. Both halves of the comparison run identical driver code
#: over each tree's own sweep_combinations() and build_case(), which is
#: what makes the two counts comparable.
#:
#: tests/harness.py inserts the RELATIVE paths "tests" and
#: "custom_components", so the chdir is what makes the baseline import its
#: own production code rather than this one's; PYTHONPATH is rewritten to
#: the baseline's stub for the same reason.
WORK_PROBE_DRIVER = '''
import json, os, sys, time
root, out_path = sys.argv[1], sys.argv[2]
# An optional JSON list of labels: the kernel doubt band's re-solve
# (KERNEL_DOUBT_FLOOR) solves only the scenarios it names.
only = json.loads(sys.argv[3]) if len(sys.argv) > 3 else None
# The scenarios whose quick solve is read beside the full one.
quick = json.loads(sys.argv[4]) if len(sys.argv) > 4 else []
os.chdir(root)
for part in ("custom_components", os.path.join("tests", "hastub"), "tests"):
    sys.path.insert(0, os.path.join(root, part))
import stress
from heatpump_optimizer.thermal_model import ThermalModel
''' + textwrap.dedent(inspect.getsource(solve_again)) + f"QUICK = {QUICK!r}\n" + '''
# The simulate-work meter is counted HERE, by the driver over the seams,
# rather than read out of the tree's SolverWork (#1229): the baseline half
# of the comparison is an older tree whose build_case() may predate the
# channel, and the driver code is the half both trees share. One per
# simulate_step call, rows x steps per simulate_trajectory_batch call --
# the same convention as SolverWork's own channel, which the two windows
# were measured to agree on (196128 both on the probe case; equal by
# construction, since both wrap the same optimize() call). The kernel's
# own CPU seconds are metered here too (round-5 D9-07), with the same
# clock and around the same region SolverWork's meter times in this
# tree's own run, so the per-call-cost channel compares like with like.
_STEP = ThermalModel.simulate_step
_BATCH = ThermalModel.simulate_trajectory_batch
_DHW_STEP = ThermalModel.simulate_dhw_step
count = 0
dhw_count = 0
kernel_ms = 0.0
dhw_kernel_ms = 0.0

def counting_step(*args, **kwargs):
    global count, kernel_ms
    count += 1
    _t0 = time.process_time()
    res = _STEP(*args, **kwargs)
    kernel_ms += (time.process_time() - _t0) * 1000.0
    return res

def counting_batch(*args, **kwargs):
    global count, kernel_ms
    matrix = args[2] if len(args) > 2 else kwargs["power_matrix"]
    count += int(matrix.shape[0] * matrix.shape[1])
    _t0 = time.process_time()
    res = _BATCH(*args, **kwargs)
    kernel_ms += (time.process_time() - _t0) * 1000.0
    return res

def counting_dhw_step(*args, **kwargs):
    # One DHW step per call, the space-step channel's blind side (round-6
    # D9-02); its own kernel seconds metered with the same clock.
    global dhw_count, dhw_kernel_ms
    dhw_count += 1
    _t0 = time.process_time()
    res = _DHW_STEP(*args, **kwargs)
    dhw_kernel_ms += (time.process_time() - _t0) * 1000.0
    return res

def install():
    ThermalModel.simulate_step = counting_step
    ThermalModel.simulate_trajectory_batch = counting_batch
    ThermalModel.simulate_dhw_step = counting_dhw_step

# A tree whose SolverWork hooks the seams captures them into CLASS
# ATTRIBUTES at import (_step_wrapped / _batch_wrapped) and rebinds the
# module seams around those for every solve -- which silently bypasses
# the wrappers above for exactly the trees that have their own channel:
# their counts come back in the run dict, but a channel the tree lacks
# (kernel seconds, on trees between #1229 and round-5 D9-07) would have
# nowhere to come from: measured, 51 of 51 rows at 0.0 ms against a
# bc5d62b baseline. Patch the class attributes too, so this meter sits
# around the raw kernel whichever indirection the tree installs; a tree
# without the hook leaves the module-level patch doing that job.
#
# But NOT for a tree that already times the kernel itself: there this
# wrapper would sit INSIDE the tree's own meter, and its call and clock
# reads were charged to the baseline's kernel seconds and never to the
# in-process sweep it is compared with, which pulled a real 2x toward the
# factor (dev/audit/harnesses/d907_kernel_band.py prints both drivers'
# readings side by side).
_tree_meters_kernel = "kernel_ms" in vars(stress.SolverWork())
if not _tree_meters_kernel and hasattr(
    stress.SolverWork, "_step_wrapped"
) and hasattr(stress.SolverWork, "_batch_wrapped"):
    stress.SolverWork._step_wrapped = counting_step
    stress.SolverWork._batch_wrapped = counting_batch
if not _tree_meters_kernel and hasattr(stress.SolverWork, "_dhw_step_wrapped"):
    stress.SolverWork._dhw_step_wrapped = counting_dhw_step

_tree_meters_dhw = hasattr(stress.SolverWork, "_dhw_step_wrapped")

rows = {}
for combo in stress.sweep_combinations():
    combo = dict(combo)
    label = combo.pop("label")
    if only is not None and label not in only:
        continue
    count = 0
    dhw_count = 0
    kernel_ms = 0.0
    dhw_kernel_ms = 0.0
    # Re-installed before every build: a tree that HAS its own simulate
    # channel restores these class attributes when it leaves its own hook
    # (SolverWork.__exit__), which would otherwise drop this wrapper after
    # the first scenario. A tree without one leaves the wrapper in place
    # and count is simply the count.
    install()
    run = stress.build_case(**combo)
    sim = run.get("solver_simulate_steps")
    kms = run.get("solver_kernel_ms")
    # The tree's own count when it has the channel -- the same
    # convention the sweep judges -- and this driver's count when the
    # tree predates it. A channel that reports zero is kept as zero so
    # that a broken one fails the baseline check loudly instead of
    # being papered over by the fallback. A tree whose own channel
    # predates the DHW metering (round-6 D9-02) reports space-only, so
    # the DHW steps and seconds this driver metered are added back --
    # both halves of the comparison must carry the same, complete
    # convention.
    tree_sim = int(sim) if isinstance(sim, int) else int(count)
    tree_kms = (
        float(kms)
        if isinstance(kms, (int, float)) and not isinstance(kms, bool)
        else kernel_ms
    )
    if not _tree_meters_dhw:
        tree_sim += dhw_count
        tree_kms += dhw_kernel_ms
    rows[label] = {
        "evals": int(run["solver_evals"]),
        "simulate": tree_sim,
        "objective": float(run["result"].objective_value),
        # The kernel's own CPU seconds, same convention: the tree's own
        # meter when it has the channel, this driver's when it predates
        # it (round-5 D9-07), plus the DHW kernel when the tree's own
        # channel does not meter it.
        "kernel_ms": round(tree_kms, 3),
        # The whole solve's CPU (R10 D9-s3-01), judged only as the sweep's
        # MEDIAN against this tree's: see solve_cpu_drift().
        "solve_cpu_ms": round(float(run.get("solve_cpu_ms") or 0.0), 3),
    }
    # The hot-water kernel apart, from a tree that meters it so (D9-s3-74).
    if run.get("solver_dhw"):
        rows[label]["dhw_steps"], rows[label]["dhw_kernel_ms"] = run["solver_dhw"]
    if label in quick:
        again = solve_again(stress, run, quick=True)
        rows[label + QUICK] = {"solve_cpu_ms": round(again["solve_cpu_ms"], 3)}
with open(out_path, "w") as fh:
    json.dump(rows, fh, indent=1, sort_keys=True)
'''


# ===========================================================================
# The production-call channel (round 9: N-solve-recompute, N-cpu-gate-blind)
# ===========================================================================
#
# Every other channel here meters a NAMED seam -- scipy's evaluations, the
# three simulate kernels -- or a CPU ratio that cannot see under 3.0x per
# scenario (#346). Work outside the named seams was invisible below that, and
# each audit round found the next unnamed place: #985's per-row cost twins,
# peak_cost_batch at 62 % of a capacity-tariff solve, a confined non-kernel 2x
# (R9 D9-s2-03). This channel names nothing: it counts every call production
# bytecode executes, per production file, so the package is the population.
# The count is exact -- two captures of one tree agree to the call -- which is
# what lets its allowance sit far under the CPU factors. Growth the evaluation
# and simulate counts vouch for (more iterations, #1208's restarts) is divided
# out, as kernel_cost_over_verdict does for kernel CPU.
#
#: The share of a scenario's baseline production calls that unvouched growth
#: may reach on an unchanged plan. Two histories, both merge against first
#: parent. The round-9 RCA's, #1091..#1605: the largest legitimate unvouched
#: growth outside two flagged merges was 2.2 %; #1370 (+12.7 %, a per-step
#: derivation inside the substep loop -- this class's own shape) and #1282
#: (+11.4 %, the owner-sanctioned per-candidate polish) fire, and #985's
#: per-row twin fires at 5.7-12.6 %. Re-derived at F10.2's merge base over
#: the thirteen first-parent solver merges since, on this population: 253
#: scenario pairs, the largest legitimate growth 2.35 %, and one merge
#: firing -- #1711 (+18.4 % on the direct-slab valve plant, +5.9 % and
#: +5.3 % on two more), whose continuation solves inside multi-start add
#: work no evaluation counts. That is the channel's job: cost the counts do
#: not vouch for. So the ceiling is ~12 %, where the class goes silent, and
#: the floor is the ~2.3 % noise.
#:
#: A legitimate firing passes for ONE pull request, never by a raise. The
#: comparison is against that pull request's merge base, so once it merges
#: the next one is measured from the dearer tree and the channel is quiet
#: again; the pass is tvofi's approving review on the red channel, the
#: verdict naming the merge and the measured growth. This constant is never
#: raised for a single firing -- unlike SCENARIO_WORK_FACTOR's permanent
#: raise for #1282 -- because a raise to an #1711-sized 18 % silences the
#: class for every pull request after it.
SCENARIO_CALLS_GROWTH = 0.05


def production_calls(fn, package_dir):
    """Run ``fn()`` and count the calls production bytecode executes.

    Returns ``(fn's result, {file basename: count})``: every function entry
    (``PY_START``) in a file under ``package_dir`` -- a property getter's
    body included, which no ``CALL`` reaches -- plus every call site
    (``CALL``) such a file's bytecode executes, a numpy call in a per-row
    loop included. A location outside the package returns ``DISABLE`` on
    first sight, so the meter costs one callback per production event. Its
    source is embedded in CALLS_PROBE_DRIVER, so both trees are counted by
    the same text.
    """
    import os as _os
    import sys as _sys

    mon = _sys.monitoring
    tool = 4
    if mon.get_tool(tool) is not None:
        raise RuntimeError(f"sys.monitoring tool {tool} is taken by {mon.get_tool(tool)!r}")
    prefix = _os.path.abspath(package_dir) + _os.sep
    counts = {}
    disable = mon.DISABLE

    def count(code, *_):
        name = code.co_filename
        if not name.startswith(prefix):
            return disable
        counts[name] = counts.get(name, 0) + 1

    mon.use_tool_id(tool, "hpo-production-calls")
    try:
        mon.register_callback(tool, mon.events.PY_START, count)
        mon.register_callback(tool, mon.events.CALL, count)
        mon.set_events(tool, mon.events.PY_START | mon.events.CALL)
        result = fn()
    finally:
        mon.set_events(tool, 0)
        mon.register_callback(tool, mon.events.PY_START, None)
        mon.register_callback(tool, mon.events.CALL, None)
        mon.free_tool_id(tool)
        mon.restart_events()
    return result, {_os.path.basename(k): v for k, v in sorted(counts.items())}


def calls_population(combos: list[dict], table: dict) -> list[dict]:
    """The scenarios the production-call channel judges: one per family.

    A family is a spec with its season and label taken away -- the code path
    a scenario exercises, which a call count needs one covered member of to
    see -- and its member is the one the recorded table says is cheapest,
    so the channel costs the sweep's cheapest path per family rather than
    its dearest (tvofi, card C8: the subset form). Derived from
    sweep_combinations() and the table, so a new family is judged the day
    it is added.
    """
    families: dict[tuple, dict] = {}
    for combo in combos:
        spec = {k: v for k, v in combo.items() if k != "label"}
        key = tuple(item for item in case_key({**spec, "season": "x"}))
        cost = (table.get(combo["label"]) or {}).get("ratio", float("inf"))
        held = families.get(key)
        if held is None or cost < held[0]:
            families[key] = (cost, combo)
    return sorted((combo for _, combo in families.values()), key=lambda c: c["label"])


CALLS_PROBE_DRIVER = '''
import json, os, sys
root, out_path, specs_path = sys.argv[1:4]
os.chdir(root)
for part in ("custom_components", os.path.join("tests", "hastub"), "tests"):
    sys.path.insert(0, os.path.join(root, part))
import inspect, stress
from heatpump_optimizer import optimizer as _opt
PACKAGE = os.path.dirname(os.path.abspath(_opt.__file__))
''' + textwrap.dedent(inspect.getsource(production_calls)) + textwrap.dedent(inspect.getsource(solve_again)) + '''
rows = {}
with open(specs_path, encoding="utf-8") as fh:
    specs = json.load(fh)
for combo in specs:
    label = combo.pop("label")
    try:  # a tree whose build_case lacks an argument the spec names
        inspect.signature(stress.build_case).bind(**combo)
    except TypeError as exc:
        rows[label] = {"unbuildable": str(exc)}
        continue
    run, files = production_calls(lambda: stress.build_case(**combo), PACKAGE)
    warm, warm_files = production_calls(lambda: solve_again(stress, run), PACKAGE)
    rows[label] = {
        "calls": files,
        "evals": int(run["solver_evals"]),
        "simulate": int(run.get("solver_simulate_steps") or 0),
        "objective": float(run["result"].objective_value),
        "warm": {
            "calls": warm_files,
            "evals": int(warm["solver_evals"]),
            "simulate": int(warm["solver_simulate_steps"]),
            "objective": float(warm["result"].objective_value),
        },
    }
with open(out_path, "w") as fh:
    json.dump(rows, fh, indent=1, sort_keys=True)
'''


def project_warm_calls(rows: dict[str, dict]) -> dict[str, dict]:
    """Project warm captures per label, preserving ``unbuildable`` entries."""
    return {
        label: ({"unbuildable": r["unbuildable"]} if "unbuildable" in r
                else r.get("warm", {}))
        for label, r in rows.items()
    }


def calls_over_verdict(
    observed: dict[str, int], baseline: dict[str, int], vouched: float
) -> str | None:
    """Did production calls grow past what the work counts vouch for?

    ``vouched`` is the larger of the evaluation and simulate ratios on the
    same scenario. Returns None, or the verdict naming the files that grew
    most. Shared by the sweep and the checks that prove it can fail.
    """
    base_total, got_total = sum(baseline.values()), sum(observed.values())
    if base_total <= 0 or got_total <= base_total * vouched * (1.0 + SCENARIO_CALLS_GROWTH):
        return None
    grew = sorted(
        ((observed.get(f, 0) - baseline.get(f, 0) * vouched, f)
         for f in set(observed) | set(baseline)),
        reverse=True,
    )
    named = ", ".join(f"{f} +{int(d)}" for d, f in grew[:3] if d > 0)
    return (
        f"{got_total} production calls against the baseline's {base_total} "
        f"= {got_total / base_total:.3f}x on work the counts vouch at "
        f"{vouched:.3f}x, over the {1.0 + SCENARIO_CALLS_GROWTH:.2f}x allowance ({named})"
    )


def calls_drift(here: dict[str, dict], baseline: dict[str, dict]) -> dict[str, list[str]]:
    """Judge two CALLS_PROBE_DRIVER captures of the same specs, per scenario.

    Every label lands in exactly one of ``covered``, ``replanned`` (this
    branch changed the plan: env_drift's question, not this one's),
    ``only_here`` (the baseline tree cannot build the spec, so this branch
    added what it needs) and ``unmetered`` (a capture that counted nothing,
    which must fail rather than shrink the population); ``over`` is the
    verdict within ``covered``.
    """
    out: dict[str, list[str]] = {
        k: [] for k in ("covered", "replanned", "only_here", "unmetered", "over")
    }
    for label in sorted(set(here) | set(baseline)):
        h, b = here.get(label) or {}, baseline.get(label) or {}
        if "unbuildable" in b and "calls" in h:
            out["only_here"].append(label)
            continue
        if not sum((h.get("calls") or {}).values()) or not sum(
            (b.get("calls") or {}).values()
        ) or b.get("evals", 0) <= 0:
            out["unmetered"].append(label)
            continue
        if not same_basin(h["objective"], b["objective"]):
            out["replanned"].append(label)
            continue
        out["covered"].append(label)
        vouched = vouched_work(h["evals"], b["evals"], h["simulate"], b["simulate"])
        verdict = calls_over_verdict(h["calls"], b["calls"], vouched)
        if verdict:
            out["over"].append(f"{label}: {verdict}")
    return out


def capture_calls_pair(
    repo: str, ref: str, specs: list[dict]
) -> tuple[dict | None, dict | None, str]:
    """This tree's and ``ref``'s production calls on ``specs``, side by side.

    Two child processes started together, each solving in a fresh
    interpreter by the same driver text on this tree's specs -- so neither
    half is timed, the in-process sweep stays unmetered, and both halves see
    the same machine at the same moment.
    """
    with baseline_worktree(repo, ref) as (worktree, tmp, where):
        if worktree is None:
            return None, None, where
        specs_path = os.path.join(tmp, "specs.json")
        with open(specs_path, "w", encoding="utf-8") as fh:
            json.dump(specs, fh)
        outs = (os.path.join(tmp, "calls_here.json"), os.path.join(tmp, "calls_base.json"))
        procs = [
            subprocess.Popen(
                [sys.executable, "-c", CALLS_PROBE_DRIVER, root, out, specs_path],
                stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
                env={**os.environ, "PYTHONPATH": os.path.join(root, "tests", "hastub")},
            )
            for root, out in zip((repo, worktree), outs)
        ]
        rows = []
        for proc, path in zip(procs, outs):
            out, err = proc.communicate()
            if proc.returncode != 0:
                return None, None, (
                    f"a production-call capture exited {proc.returncode}: "
                    f"{(err or out or '').strip()[-300:]}"
                )
            with open(path, encoding="utf-8") as fh:
                rows.append(json.load(fh))
        return rows[0], rows[1], where


def repository_root() -> str:
    """The checkout this file belongs to, however the run was started."""
    return os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def git_commit(repo: str, rev: str) -> str | None:
    """``rev`` as a commit SHA in ``repo``, or None if it names nothing."""
    proc = subprocess.run(
        ["git", "rev-parse", "--verify", "--quiet", f"{rev}^{{commit}}"],
        cwd=repo, capture_output=True, text=True,
    )
    return proc.stdout.strip() or None


def capture_work_rows(
    root: str, out_path: str, labels: list[str] | None = None, quick: list[str] | None = None
) -> tuple[dict | None, str]:
    """Run one tree's sweep in a child process and read back its work rows.

    ``{label: {"evals": int, "simulate": int, "objective": float,
    "kernel_ms": float, "solve_cpu_ms": float}}`` -- the numbers the
    comparison needs and nothing more (the simulate count added for #1229,
    the kernel seconds for round-5 D9-07, the solve CPU for R10 D9-s3-01).
    One scenario's CPU moves between two runs of the same box (1.10x to
    1.44x over six repeats of bit-identical work, measured for #346) while
    the counts do not move at all, so CPU is judged here only where the
    signal clears that movement: the kernel seconds per scenario, because
    an exact 2x of per-call kernel cost doubles them with both counts flat
    (SCENARIO_KERNEL_FACTOR 1.80 sits between), and the whole solve as the
    sweep's median, or per scenario once solved again (judge_solve_cpu).
    ``quick`` names the scenarios whose quick solve gets a row of its own.
    """
    env = dict(os.environ)
    env["PYTHONPATH"] = os.path.join(root, "tests", "hastub")
    proc = subprocess.run(
        [sys.executable, "-c", WORK_PROBE_DRIVER, root, out_path]
        + [json.dumps(None if labels is None else sorted(labels)), json.dumps(quick or [])],
        capture_output=True, text=True, env=env,
    )
    if proc.returncode != 0:
        tail = (proc.stderr or proc.stdout or "no output").strip()[-400:]
        return None, f"the capture exited {proc.returncode}: {tail}"
    try:
        with open(out_path, encoding="utf-8") as fh:
            rows = json.load(fh)
    except (OSError, ValueError) as err:
        return None, f"the capture wrote nothing readable: {err}"
    if not isinstance(rows, dict) or not rows:
        return None, "the capture produced no scenarios"
    return rows, f"{len(rows)} scenarios"


@contextlib.contextmanager
def baseline_worktree(repo: str, ref: str):
    """A pristine detached worktree of ``ref`` for the capture driver.

    Yields ``(worktree, tmp, note)``: ``worktree`` is None when there is
    none to be had and ``note`` says why, else ``tmp`` is a private
    directory beside it for the driver's output. Both are removed on exit
    whatever happened inside, so a sweep that re-creates one for the kernel
    doubt band (KERNEL_DOUBT_FLOOR) leaves nothing behind either.
    """
    ref_sha = git_commit(repo, ref)
    head_sha = git_commit(repo, "HEAD")
    if ref_sha is None:
        yield None, None, (
            f"{ref} does not resolve to a commit here. Set GOLDEN_REF to the "
            "tree this one should be judged against (the merge base on a "
            "branch, HEAD^1 on main)."
        )
        return
    if ref_sha == head_sha:
        yield None, None, (
            f"{ref} IS this commit ({head_sha[:12]}). A tree compared against "
            "itself reports no drift whatever it did, so there is nothing to "
            "learn here; run with GOLDEN_REF=HEAD^1."
        )
        return
    tmp = tempfile.mkdtemp(prefix="stress_work_")
    worktree = os.path.join(tmp, "baseline")
    # Checked out at the resolved SHA rather than at the ref NAME, for the
    # reason env_drift.py records: a `git fetch` in another worktree
    # sharing this .git can move origin/main between the two calls, and a
    # baseline that is not the one it names is worse than none.
    add = subprocess.run(
        ["git", "worktree", "add", "--detach", worktree, ref_sha],
        cwd=repo, capture_output=True, text=True,
    )
    try:
        if add.returncode != 0:
            yield None, None, (
                f"git worktree add {ref_sha[:12]} failed: "
                f"{add.stderr.strip()[-300:]}"
            )
        else:
            yield worktree, tmp, f"{ref} ({ref_sha[:12]})"
    finally:
        if add.returncode == 0:
            subprocess.run(
                ["git", "worktree", "remove", "--force", worktree],
                cwd=repo, capture_output=True,
            )
        shutil.rmtree(tmp, ignore_errors=True)


def capture_baseline_work(
    repo: str, ref: str, labels: list[str] | None = None, quick: list[str] | None = None
) -> tuple[dict | None, str]:
    """The baseline half of the comparison: ``ref``'s own solver work.

    Captured HERE, now, on this machine, in a pristine worktree of ``ref``
    -- never read from a committed table. That is the whole of #387. A
    recorded evaluation count is a recorded solver float outcome, and
    tests/env_drift.py exists because those do not travel between BLAS
    builds: the fingerprint table repeated the mistake env_drift had
    already fixed, and made main red on half its merges. Two solves of the
    same scenario on the same box in the same minute cannot disagree about
    which basin they fell into, so nothing here has to know what basins
    exist.

    Returns (rows, note). ``rows`` is None when there is no baseline to be
    had, and the note says why in the terms the caller prints; a run
    without a baseline FAILS the check rather than passing it, because a
    comparison that did not happen is not a comparison that agreed.
    """
    with baseline_worktree(repo, ref) as (worktree, tmp, where):
        if worktree is None:
            return None, where
        rows, note = capture_work_rows(
            worktree, os.path.join(tmp, "baseline.json"), labels, quick
        )
        if rows is None:
            return None, f"the baseline capture failed -- {note}"
        return rows, f"{note} from {where}"


class WorkDrift:
    """The scenario-by-scenario verdict of the solver-work comparison.

    Every scenario the sweep ran lands in exactly one of ``covered``,
    ``replanned`` and ``only_here``; ``over``, ``stale``, ``sim_over``
    and ``cost_over`` are the verdicts within ``covered``, and
    ``only_baseline`` names scenarios the baseline had and this tree does
    not. ``over`` and ``sim_over`` are the same rule on the two channels
    SolverWork counts -- scipy evaluations and simulation steps (#1229)
    -- so a scenario can be over on either, both, or neither;
    ``cost_over`` is the per-call-cost rule on the kernel's own CPU
    seconds (round-5 D9-07), the quantity that moves when neither count
    does. The three uncovered populations are
    LISTS, not a count, because the failure this file keeps having is a
    check that quietly narrowed to whatever still agreed -- a blind spot
    has to be printable by name before anyone can argue about it.
    """

    __slots__ = ("covered", "replanned", "only_here", "only_baseline",
                 "over", "stale", "sim_over", "cost_over", "cost_doubt")

    def __init__(self) -> None:
        self.covered: list[str] = []
        self.replanned: list[str] = []
        self.only_here: list[str] = []
        self.only_baseline: list[str] = []
        self.over: list[str] = []
        self.stale: list[str] = []
        self.sim_over: list[str] = []
        self.cost_over: list[str] = []
        # Labels whose kernel reading is named for a re-measure instead of
        # judged on its own: between KERNEL_DOUBT_FLOOR and
        # SCENARIO_KERNEL_FACTOR, where a real 2x can land on one reading,
        # and -- since #1947, when judge_work drives this -- over the
        # factor, where one reading of an UNCHANGED kernel has been
        # measured to land (2.13x on the nightly's runner). judge_work
        # re-solves both kinds and judges the medians.
        self.cost_doubt: list[str] = []


def work_drift_compare(
    observed_evals: dict[str, int],
    observed_simulate: dict[str, int],
    observed_objective: dict[str, float],
    observed_kernel: dict[str, float],
    baseline: dict[str, dict],
    doubt_over_factor: bool = False,
    table: dict | None = None,
    observed_dhw: dict[str, tuple[int, float]] | None = None,
) -> WorkDrift:
    """Judge this tree's solver work against the baseline's, per scenario.

    Computed against computed. The sweep and the checks that prove the
    sweep can fail both call this one function, so a test cannot pass by
    re-implementing the comparison it is meant to pin (tests/README.md).

    Three channels are judged on every covered scenario: scipy
    evaluations (``over``), simulation steps (``sim_over``, #1229 -- the
    evaluation count is blind to a kernel that is run twice without
    adding evaluations, and the simulate channel is the one that moves)
    and the kernel's own CPU seconds (``cost_over``, round-5 D9-07 -- a
    kernel that got slower PER CALL moves no count at all, so both count
    channels are blind to it and only its time moves).

    ``doubt_over_factor`` (round-9, #1947) sends a kernel reading over the
    factor to ``cost_doubt`` -- the same re-measure the doubt band already
    gives a reading between the floor and the factor -- instead of failing
    the scenario on that one reading. The nightly's null control read a
    single 2.13x on runner noise, over the 1.80x factor, and the sweep
    refused with no re-measure: the noise floor of ONE kernel reading
    (2.13x measured, run 37189092011) sits above the 1.80x factor, so a
    factor that cleared it would sit past DETECTION_TARGET and a real 2x
    would be invisible. The re-measured MEDIANS are what decide, through
    the re-judge below with this False: still over the factor, the reading
    fails; back under it, the scenario passes. Direct callers -- the
    checks that pin the rule -- keep the single-reading shape, which is
    what the default False preserves.

    A scenario is judged only where the two trees produced the SAME PLAN,
    which is what same_basin() decides on the objective value. That
    exemption is not a platform allowance any more -- both solves ran in
    this process tree, on this machine, on the same BLAS -- so a scenario
    lands in ``replanned`` for exactly one reason: this branch changed what
    the solver does with it. Which is a behaviour change, belongs to
    tests/env_drift.py and the golden gate, and cannot be judged as a
    performance regression because there is no longer one thing being
    compared.
    """
    verdict = WorkDrift()
    for label in sorted(observed_evals):
        entry = baseline.get(label)
        base_evals = entry.get("evals") if isinstance(entry, dict) else None
        base_objective = (
            entry.get("objective") if isinstance(entry, dict) else None
        )
        if not isinstance(base_evals, int) or base_evals <= 0:
            # No usable baseline solve for this scenario: either this
            # branch added it, or the baseline's own solve failed and
            # reported no evaluations. Either way there is nothing to
            # compare it with, so it is reported and never judged.
            verdict.only_here.append(label)
            continue
        got = observed_evals[label]
        objective = observed_objective.get(label)
        if not same_basin(objective, base_objective):
            verdict.replanned.append(
                f"{label} (objective {_fmt_objective(objective)} here vs "
                f"{_fmt_objective(base_objective)} at the baseline; "
                f"{got} evaluations vs {base_evals})"
            )
            continue
        verdict.covered.append(label)
        if work_over_verdict(got, base_evals):
            verdict.over.append(
                f"{label} took {got} solver evaluations against the "
                f"baseline's {base_evals} = {got / base_evals:.2f}x, over "
                f"the {SCENARIO_WORK_FACTOR:.2f}x factor, on an unchanged "
                f"plan (objective {_fmt_objective(objective)})"
            )
        # The kernel channel (#1229). A baseline row without a usable
        # simulate count is not judged HERE -- the sweep checks separately
        # that every baseline row carries one, so that hole cannot open
        # silently -- and a cost-only regression that fired while the
        # plan moved is exempt with the plan.
        base_sim = entry.get("simulate") if isinstance(entry, dict) else None
        got_sim = observed_simulate[label]
        sim_factor = (
            simulate_work_factor(table or {}, label, base_sim)
            if isinstance(base_sim, int) and base_sim > 0
            else SCENARIO_WORK_FACTOR
        )
        if (isinstance(base_sim, int) and base_sim > 0
                and work_over_verdict(int(got_sim), base_sim, sim_factor)):
            verdict.sim_over.append(
                f"{label} stepped the simulation {int(got_sim)} "
                f"step-equivalents against the baseline's {base_sim} = "
                f"{int(got_sim) / base_sim:.2f}x, over the "
                f"{sim_factor:.2f}x factor, on an unchanged "
                f"plan (objective {_fmt_objective(objective)})"
            )
        # The hot-water steps on their own, a few hundred among the many
        # thousands above: their kernel is judged on them (kernel_parts).
        base_wet = entry.get("dhw_steps")
        got_wet = (observed_dhw or {}).get(label, (0, 0.0))[0]
        if isinstance(base_wet, int) and base_wet > 0 and work_over_verdict(got_wet, base_wet):
            verdict.sim_over.append(
                f"{label} took {got_wet} hot-water steps against the baseline's {base_wet} = "
                f"{got_wet / base_wet:.2f}x, over the {SCENARIO_WORK_FACTOR:.2f}x factor, on an "
                f"unchanged plan (objective {_fmt_objective(objective)})"
            )
        # The per-call-cost channel (round-5 D9-07). The counts above
        # vouch for the WORK this solve did; this judges what each unit
        # of that work cost in kernel CPU, against the baseline captured
        # beside this run. A baseline row without usable kernel seconds
        # is not judged here -- the sweep checks separately that every
        # baseline row carries them, so that hole cannot open silently.
        base_kernel = entry.get("kernel_ms") if isinstance(entry, dict) else None
        got_kernel = float(observed_kernel.get(label, 0.0))
        if (isinstance(base_kernel, (int, float))
                and not isinstance(base_kernel, bool)
                and base_kernel > 0.0):
            over, doubtful = [], False
            for name, here_ms, base_ms, vouched in kernel_parts(
                got_kernel, float(base_kernel), vouched_work(got, base_evals, got_sim, base_sim),
                (observed_dhw or {}).get(label), (entry.get("dhw_steps"), entry.get("dhw_kernel_ms")),
            ):
                if kernel_cost_over_verdict(here_ms, base_ms, vouched):
                    over.append(
                        f"{label} spent {here_ms:.0f} ms of {name} CPU "
                        f"against the baseline's {base_ms:.0f} ms = "
                        f"{here_ms / base_ms:.2f}x, over the "
                        f"{SCENARIO_KERNEL_FACTOR:.2f}x factor on work the "
                        f"counts vouch at {vouched:.2f}x, on an unchanged plan "
                        f"(objective {_fmt_objective(objective)})"
                    )
                elif here_ms > base_ms * vouched * KERNEL_DOUBT_FLOOR:
                    doubtful = True
            # One reading over the factor is where the nightly's null control
            # died (#1947); it is re-measured with the band's scenarios and the
            # medians decide. The label is reported either way -- in cost_doubt
            # for the re-measure, in cost_over if the medians confirm.
            if over and not doubt_over_factor:
                verdict.cost_over.extend(over)
            elif over or doubtful:
                verdict.cost_doubt.append(label)
        if stale_cheap_verdict(got, base_evals):
            # REPORTED, NOT FAILED, and the asymmetry is the point (#387).
            # The stale rule exists because a RECORD can go stale-high and
            # then hide a later regression back to the old cost, and its
            # remedy is `--record-budgets`. A baseline captured from the
            # merge base on every run cannot go stale -- it tracks main by
            # construction -- so the premise is gone, and with it the
            # remedy: there is no table to re-record. Left as a failure it
            # would turn a real optimisation red with nothing the author
            # could do, and #317 is exactly that PR: it made three
            # scenarios 6.2x to 12.4x cheaper on plans it did not move.
            # The stale rule itself is untouched in the CPU channel above,
            # where the recorded `ratio` still can go stale and re-record
            # is still the answer.
            verdict.stale.append(
                f"{label} took {got} solver evaluations against the "
                f"baseline's {base_evals} = {got / base_evals:.2f}x, "
                f"cheaper by more than {SCENARIO_STALE_FACTOR:g}x on an "
                f"unchanged plan"
            )
    for label in sorted(baseline):
        if label not in observed_evals:
            verdict.only_baseline.append(label)
    return verdict



def judge_work(
    observed_evals: dict[str, int],
    observed_simulate: dict[str, int],
    observed_objective: dict[str, float],
    observed_kernel: dict[str, float],
    baseline: dict[str, dict],
    repo: str,
    ref: str,
    combos_by_label: dict[str, dict],
    rounds: int = KERNEL_DOUBT_ROUNDS,
    remeasure=None,
    table: dict | None = None,
    observed_dhw: dict[str, tuple[int, float]] | None = None,
) -> tuple[WorkDrift, bool, str]:
    """work_drift_compare, with the kernel doubt band re-measured.

    A scenario in ``cost_doubt`` -- one reading in the kernel doubt band,
    or, since #1947, one reading over the factor -- is re-solved ``rounds``
    times on both trees, interleaved -- the baseline in a re-created
    pristine worktree of ``ref`` through the same capture driver, this tree
    in this process -- and judged again on the two medians. Nothing else is
    re-solved, so a tree with no scenario in the band pays nothing.
    Returns (drift, ok, note); ``ok`` is False when the band held a
    scenario that could not be re-measured, which the sweep fails rather
    than reading as agreement.

    ``remeasure(labels)`` returns ``(here_ms, base_ms)`` -- per label, the
    re-measured kernel-ms readings of this tree and of the baseline -- and
    replaces the worktree re-solve entirely. It is how the doubt decisions
    are pinned without a clock (the shape per_call_cost_rounds's ``solve``
    established); left None the real re-solve runs.
    """
    drift = work_drift_compare(
        observed_evals, observed_simulate, observed_objective,
        observed_kernel, baseline, doubt_over_factor=True, table=table,
        observed_dhw=observed_dhw,
    )
    doubt = list(drift.cost_doubt)
    if not doubt:
        return drift, True, "no scenario in the kernel doubt band"
    base_ms: dict[str, list[float]] = {label: [] for label in doubt}
    here_ms: dict[str, list[float]] = {label: [] for label in doubt}
    base_dhw: dict[str, list[float]] = {label: [] for label in doubt}
    here_dhw: dict[str, list[float]] = {label: [] for label in doubt}
    started = time.perf_counter()
    if remeasure is None:
        with baseline_worktree(repo, ref) as (worktree, tmp, where):
            if worktree is None:
                return drift, False, f"no worktree to re-solve {doubt} in: {where}"
            for turn in range(rounds):
                rows, note = capture_work_rows(
                    worktree, os.path.join(tmp, f"doubt{turn}.json"), doubt
                )
                if rows is None or set(doubt) - set(rows):
                    return drift, False, f"re-solving {doubt} at {where} failed: {note}"
                for label in doubt:
                    base_ms[label].append(float(rows[label].get("kernel_ms", 0.0)))
                    run = build_case(**combos_by_label[label])
                    here_ms[label].append(float(run.get("solver_kernel_ms", 0.0)))
                    if label in (observed_dhw or {}) and "dhw_kernel_ms" in rows[label]:
                        base_dhw[label].append(float(rows[label]["dhw_kernel_ms"]))
                        here_dhw[label].append(float(run["solver_dhw"][1]))
        where = f"a worktree of {ref}"
    else:
        here_ms, base_ms = remeasure(doubt)
        where = "a stubbed re-measure"
    kernel, dhw = dict(observed_kernel), dict(observed_dhw or {})
    rebased = dict(baseline)
    for label in doubt:
        kernel[label] = float(np.median(here_ms[label]))
        rebased[label] = dict(
            baseline[label], kernel_ms=float(np.median(base_ms[label]))
        )
        if base_dhw[label]:
            dhw[label] = (dhw[label][0], float(np.median(here_dhw[label])))
            rebased[label]["dhw_kernel_ms"] = float(np.median(base_dhw[label]))
    judged = work_drift_compare(
        observed_evals, observed_simulate, observed_objective, kernel, rebased,
        table=table, observed_dhw=dhw,
    )
    return judged, True, (
        f"kernel doubt band: re-solved {len(doubt)} scenario(s) "
        f"{rounds}x on both trees in {time.perf_counter() - started:.1f} s "
        f"({where}); "
        + "; ".join(
            f"{label} median {kernel[label]:.0f} ms against "
            f"{rebased[label]['kernel_ms']:.0f} ms"
            for label in doubt
        )
    )


def _fmt_objective(value) -> str:
    """An objective for a message, whatever shape it arrived in."""
    try:
        return f"{float(value):.10g}"
    except (TypeError, ValueError):
        return "none"


def same_basin(observed: float | None, reference: float | None) -> bool:
    """Did these two solves land in the same local minimum?

    The objective value answers it and nothing cheaper does. Cost cannot:
    that is exactly the observation that reverted the 1.4142 factor, a
    scenario costing 2.28x on a steady ruler because the plan changed. Nor
    can the evaluation count, which moves WITH the basin -- which is why it
    is the thing being judged here rather than the thing doing the judging.

    Both arguments are COMPUTED since #387 -- this tree's solve and the
    baseline's, taken minutes apart on one machine. Before that the second
    one came out of tests/stress_budgets.json, which is what made the
    answer depend on which runner GitHub happened to allocate.
    """
    if observed is None or reference is None:
        return False
    if not (np.isfinite(observed) and np.isfinite(reference)):
        return False
    scale = max(abs(float(reference)), 1e-12)
    return abs(float(observed) - float(reference)) <= SCENARIO_BASIN_TOLERANCE * scale


def rss_mb() -> float:
    """The process's resident set high-water mark, in MiB (platform-tuned)."""
    ru = resource.getrusage(resource.RUSAGE_SELF)
    # macOS reports bytes, Linux reports KiB.
    div = 1024.0 * 1024.0 if sys.platform == "darwin" else 1024.0
    return float(ru.ru_maxrss) / div


def _memory_probe_main(argv: list[str]) -> int:
    """`--memory-probe <json>`: build one scenario, print its memory peaks.

    Runs in a SUBPROCESS on purpose: tracemalloc sees only Python-object
    allocations (numpy's allocator is largely invisible to it -- the whole
    sweep traced ~1.8 MiB while actually holding tens of MiB of arrays),
    and ru_maxrss in the parent is a watermark every earlier scenario
    already raised. A fresh process gives each scenario an honest
    high-water mark.

    The interpreter+numpy baseline a probe also contains does NOT cancel
    in the comparison (#949, round 4 D9-06): the old rule compared the
    absolute watermark against recorded-plus-a-150-MiB floor, and that
    floor -- sized for a baseline that was supposed to cancel -- is what
    let a 2x regression pass on all fifty-one scenarios. The baseline is
    now MEASURED, by `--memory-baseline` in the same run, and subtracted:
    what the memory pass budgets is the scenario-attributable growth, not
    the watermark it rides on.
    """
    spec = json.loads(argv[argv.index("--memory-probe") + 1])
    interns_to_rebuild = None
    if "--intern-fill-short" in argv:
        short = int(argv[argv.index("--intern-fill-short") + 1])
        interns_to_rebuild = _count_interns_to_rebuild()
        _intern_until_rebuild("fill", limit=interns_to_rebuild - short)
    if "--no-intern-headroom" not in argv:
        give_interned_table_headroom()
    modules_before = set(sys.modules)
    tracemalloc.start()
    build_case(**spec)
    _cur, traced_peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    print(
        json.dumps(
            {
                "rss_mb": round(rss_mb(), 1),
                "traced_mb": round(traced_peak / (1024.0 * 1024.0), 2),
                "imported": solve_window_imports(modules_before, sys.modules),
                "interns_to_rebuild": interns_to_rebuild,
            }
        )
    )
    return 0


#: The smallest one-step growth of the traced current that reads as the
#: interned-string table being rebuilt, in bytes. The table is the
#: interpreter's largest dict: 1.83 MiB on the CI runner, 3.67 MiB on the
#: cloud seat's image; one fresh interned string costs well under 1 KiB.
INTERN_REBUILD_STEP_BYTES = 512 * 1024
#: Fresh interns after which a search for the rebuild gives up: an order of
#: magnitude past the ~44,000 the cloud seat's image needs from its import fill.
INTERN_REBUILD_SEARCH_LIMIT = 2_000_000


def _intern_until_rebuild(tag: str, limit: int | None = None) -> tuple[int, bool]:
    """Intern fresh strings, one at a time, until the interned table rebuilds.

    Returns how many were interned and whether the rebuild was seen. Each
    string is dropped as soon as it is interned: the table deletes a mortal
    interned string's key on its free and leaves a dummy, so the slot stays
    spent while the memory is reused for the next string. Keeping them
    instead held ~11 MiB of strings and trace records under the probe's RSS
    watermark, which hid every solve's growth below it (attributable
    8.6-8.9 -> 0.7-0.9 MiB on three probed scenarios). ``limit`` stops
    short of the search bound: ``--intern-fill-short`` leaves the table that
    many slots short of its rebuild. Seen under tracemalloc, the one
    instrument that sees the table's allocation.
    """
    bound = INTERN_REBUILD_SEARCH_LIMIT if limit is None else limit
    tracemalloc.start()
    try:
        prev = tracemalloc.get_traced_memory()[0]
        for count in range(1, bound + 1):
            sys.intern(f"__stress_intern_{tag}_{count}")
            cur = tracemalloc.get_traced_memory()[0]
            if cur - prev > INTERN_REBUILD_STEP_BYTES:
                return count, True
            prev = cur
        return bound, False
    finally:
        tracemalloc.stop()


def _count_interns_to_rebuild() -> int:
    """How many fresh interns this process's table takes to its rebuild.

    Counted in a forked child, which shares this process's exact table and
    leaves it untouched: a second process lands its own import fill a few
    slots either side (43669-43674 over ten processes of one tree, the
    hash seed fixed or not), more than a solve consumes, so a count taken
    there cannot place this one's fill.
    """
    if not hasattr(os, "fork"):
        raise RuntimeError("--intern-fill-short needs os.fork")
    read_fd, write_fd = os.pipe()
    with warnings.catch_warnings():
        # 3.12+ warns on forking a process with threads (BLAS pools here);
        # the child only interns strings and leaves through os._exit.
        warnings.simplefilter("ignore", DeprecationWarning)
        pid = os.fork()
    if pid == 0:
        os.close(read_fd)
        count, rebuilt = _intern_until_rebuild("fill")
        os.write(write_fd, str(count if rebuilt else -1).encode())
        os._exit(0)
    os.close(write_fd)
    with os.fdopen(read_fd) as reader:
        count = int(reader.read() or "-1")
    os.waitpid(pid, 0)
    if count < 0:
        raise RuntimeError("the forked count never saw the table rebuild")
    return count


def give_interned_table_headroom() -> int:
    """Rebuild the interned-string table now, before a probe's traced window.

    The table is interpreter-global and is rebuilt in one step when its free
    slots run out; a solve interns a handful of fresh strings (three slots,
    traced, on the cloud seat's image), so whichever traced window crosses
    the rebuild is charged the whole new table. Where the import-time fill
    leaves the table moves a few slots from one process to the next, so
    one tree read 2.1 MiB in one run and 3.9 in the next
    (R10-HOTFIX-STRESS-MEM-PEAK-2). Interning fresh strings until the
    rebuild is seen leaves the table freshly rebuilt, and the slots it then
    has free -- tens of thousands -- are headroom no probed solve comes
    near. Returns the interns it took; refuses a search that never saw the
    rebuild.
    """
    count, rebuilt = _intern_until_rebuild("room")
    if not rebuilt:
        raise RuntimeError(
            f"no interned-table rebuild in {count} fresh interns: the "
            f"probe's traced window is not insulated from the runner's fill"
        )
    return count


def solve_window_imports(before: set, after) -> list[str]:
    """The modules a probe's traced window imported, sorted: owed empty.

    The traced arm's precondition, asserted rather than assumed. An import
    inside the window is not the scenario's memory: it is process-wide
    first-call setup, and it grows interpreter-global tables -- the
    interned-string table above all, which unmarshalling a module's code
    fills. That table is rebuilt in one step, so a tree that sits just under
    the rebuild point is charged the whole new table, ~1.8 MiB, by whichever
    probe crosses it (R10-HOTFIX-STRESS-MEM-PEAK: threadpoolctl's per-call
    ``ThreadpoolController`` imported ``ctypes.util`` in the first solve off
    Linux, and churned fresh interned symbol names on every call on Linux,
    until optimizer.py built one at import; a diff that added strings
    anywhere then read 3.47 -> 5.31 MiB on scenarios it never touched). The
    churn shape has no import to see: tests/features.py pins its one known
    source (``_blas_pin_shared_controller``). The budget is per solve;
    first-call setup belongs to the import, which no probe budgets.
    """
    return sorted(set(after) - set(before))


def _memory_baseline_main(argv: list[str]) -> int:
    """`--memory-baseline`: the empty probe -- same imports, no scenario.

    Everything `--memory-probe` pays before build_case runs: this file's
    own module-level imports (numpy, scipy, the integration modules) and
    nothing else. The parent launches it with the same interpreter and
    environment as the real probes, in the same memory pass, and the
    difference of the two watermarks is the scenario-attributable RSS the
    budget judges. Measured per run rather than recorded, because the
    baseline is exactly the part that does not travel between platforms.

    One honest limit, stated where it is designed in: ru_maxrss is a
    high-water mark, so on a platform whose import peak already exceeds a
    scenario's build_case peak the attributable component reads as zero
    and the RSS arm says nothing about that scenario below the import
    peak. The traced arm is the one that sees Python-side growth there;
    the RSS arm still sees any regression that pushes past the import
    peak -- which every regression of the recorded peak's own size does,
    the case DETECTION_TARGET is sized for.
    """
    del argv  # the flag alone selects this mode
    # The probe's headroom step, paid here too, so the table it grows is
    # in both watermarks and cancels out of the attributable difference.
    give_interned_table_headroom()
    print(json.dumps({"rss_mb": round(rss_mb(), 1)}))
    return 0


def _traced_current_per_solve(spec: dict, discard: int, keep: int) -> list[int]:
    """Traced current after each of ``discard + keep`` solves, last ``keep``.

    Stored in a preallocated C array, so recording a reading allocates no
    traced Python object and the record is not read as retained growth.
    """
    readings = array.array("q", [0] * keep)
    for i in range(discard + keep):
        build_case(**spec)
        gc.collect()
        if i >= discard:
            readings[i - discard] = tracemalloc.get_traced_memory()[0]
    return list(readings)


def _memory_retain_main(argv: list[str]) -> int:
    """`--memory-retain <json>`: one process's retained bytes per solve.

    See retention_readings, its parent-side launcher. The untraced warm-up
    runs first, then the trace starts, so the slope is of bytes retained
    across solves in a process that has already run hundreds -- the
    production worker's state -- not of first-call setup.
    """
    spec = json.loads(argv[argv.index("--memory-retain") + 1])
    real = optimizer_module.HeatPumpOptimizer.optimize
    calls = [0]
    held: list[bytes] = []
    perturb = [False]

    def counted(self, *args, **kwargs):
        calls[0] += 1
        if perturb[0]:
            held.append(bytes(RETAIN_PERTURB_BYTES))
        return real(self, *args, **kwargs)

    optimizer_module.HeatPumpOptimizer.optimize = counted
    try:
        for _ in range(RETAIN_WARMUP_SOLVES):
            build_case(**spec)
        gc.collect()
        tracemalloc.start()
        try:
            clean = _traced_current_per_solve(
                spec, RETAIN_TRACED_WARMUP, RETAIN_WINDOW)
            perturb[0] = True
            perturbed = _traced_current_per_solve(
                spec, 0, RETAIN_PERTURB_WINDOW)
        finally:
            tracemalloc.stop()
    finally:
        optimizer_module.HeatPumpOptimizer.optimize = real
    print(json.dumps({
        "slope_b": round(retained_slope_b_per_solve(clean), 1),
        "perturbed_slope_b": round(retained_slope_b_per_solve(perturbed), 1),
        "optimize_calls": calls[0],
    }))
    return 0


if "--memory-probe" in sys.argv:
    sys.exit(_memory_probe_main(sys.argv))

if "--memory-baseline" in sys.argv:
    sys.exit(_memory_baseline_main(sys.argv))

if "--memory-retain" in sys.argv:
    sys.exit(_memory_retain_main(sys.argv))


def sweep_combinations() -> list[dict]:
    """The build_case() specs the sweep runs, in order.

    A module-level function rather than a block inside ``__main__`` so
    that the checks below, and any harness re-deriving this file's
    numbers, see exactly the list the gate runs. A second, hand-copied
    list is how a budget table and the sweep it was recorded from drift
    apart without either one being wrong on its own.
    """
    combinations = []
    for season, two_zone, dhw in itertools.product(
        SEASONS, (False, True), (False, True)
    ):
        combinations.append(
            dict(season=season, two_zone=two_zone, dhw=dhw, label=f"{season}/{'2z' if two_zone else '1z'}/{'dhw' if dhw else 'space'}")
        )

    # Feature combinations, on the seasons where each actually bites.
    for season in ("winter", "shoulder"):
        for tariff, pv, cycling in itertools.product(
            (False, True), (False, True), (0.0, 1.0)
        ):
            if not (tariff or pv or cycling):
                continue
            flags = "+".join(
                f for f, on in (("tariff", tariff), ("pv", pv), ("cycle", cycling)) if on
            )
            combinations.append(
                dict(
                    season=season, two_zone=True, dhw=True, tariff=tariff, pv=pv,
                    cycling=cycling, label=f"{season}/{flags}",
                )
            )

    # Building archetypes.
    for building, season in itertools.product(BUILDINGS, ("winter", "shoulder")):
        combinations.append(
            dict(season=season, building=building, dhw=True,
                 label=f"{building}/{season}")
        )

    # Zero-range bounds (#286/#287). Every scenario above leaves every
    # variable a strictly positive range, so until these three were added
    # EVERY solve in this file and in optimality.py did -- and a bound with
    # lo == hi takes a different path through the gradient.
    #
    # How much that mattered, measured here across #317 (D9-01's fix, which
    # treats a fixed variable as fixed instead of abandoning the batched
    # jacobian for scipy's scalar finite differences): the same three
    # scenarios cost 68.0x / 34.5x / 54.1x their reference at 890ecbd and
    # 7.4x / 5.5x / 4.3x at 0026f22 -- 9.0x, 6.2x and 12.4x. That is the
    # size of the thing this file could not see, and these three are still
    # the only samples of that path anywhere in the gate: if #317 is ever
    # reverted or broken they go back to costing six to twelve times their
    # recorded budget, and now something says so. Before them the class was
    # not merely under-budgeted by a global ratio, it was UNSAMPLED, and no
    # re-sizing of a global constant could have found it.
    #
    # Three scenarios, because there are three distinct producers:
    #
    #   * a flat external power cap below the DHW run power (0.8 x 6.0 kW =
    #     4.8 kW here) -- what the fuse guard and the monthly fuse advisor
    #     pass for a 16 A single-phase supply. The DHW run power is clamped
    #     to the cap and solve_space subtracts it from the same cap, so the
    #     space headroom is identically zero at every planned DHW step;
    #   * a forced-off manual pin on a two-zone DHW solve -- the production
    #     topology, one (0, 0) bound out of 96;
    #   * the same pin on a space-only solve, which reaches the (0, 0) bound
    #     through _apply_pins_to_bounds rather than through the DHW stage.
    #
    # They are deliberately the CHEAPEST members of their class (summer, one
    # zone where the shape allows): the per-scenario budget judges each
    # against its own recorded cost, so a cheap sample detects a regression
    # exactly as well as a dear one. They cost the sweep 17.2 reference
    # units -- 0.3 s of CPU -- against the ~150 the winter two-zone members
    # of the same class would, and against the 157 the same three cost
    # before #317.
    _FUSE_CAP_KW = 3.68          # 16 A x 230 V, a shipped single-phase supply
    _PIN_STEP = 90               # 22:30 on a 24 h/15 min horizon
    combinations.extend(
        [
            dict(season="summer", two_zone=False, dhw=True,
                 power_cap_kw=_FUSE_CAP_KW, label="summer/1z/dhw/fuse-cap"),
            dict(season="summer", two_zone=True, dhw=True,
                 pin_off_steps=(_PIN_STEP,), label="summer/2z/dhw/pin-off"),
            dict(season="winter", two_zone=False, dhw=False,
                 pin_off_steps=(_PIN_STEP,), label="winter/1z/space/pin-off"),
        ]
    )

    # Throttling-valve plants (R9 D9-s2-71). No scenario above builds one, so
    # the valve path -- 1.3-2.9x a same-family solve's CPU, measured -- had no
    # budget at any factor; plant_axes() below now refuses a selectable
    # layout or valve mode nothing reaches. One member per layout, each
    # carrying one valve mode, at the cheapest season and zone count the
    # layout allows, as the zero-range trio is (tvofi, card C9 "Cheaper").
    # The plants are tests/golden.py's own valve configurations. Residual,
    # recorded rather than sampled: a regression only a valve's winter
    # two-zone path exercises (card C9).
    _valve = {"buffer_tank_volume": 750.0, "buffer_max_temperature": 70.0}
    _wood = {"wood_tank_top_entity": "sensor.wood_top", "wood_tank_volume": 500.0}
    for two_zone, mode, extra, label in (
        (False, "manual", {}, "summer/1z/space/valve"),
        (True, "smart_read", {"topology_layout": "valve_upper_direct_slab"},
         "summer/2z/space/valve-direct-slab"),
        (True, "smart_write", _wood, "summer/2z/space/wood-two-tank"),
    ):
        combinations.append(
            dict(season="summer", two_zone=two_zone, dhw=False,
                 config={**_valve, "mixing_valve_mode": mode, **extra},
                 state={"buffer_tank_temperature": 32.0,
                        **({"wood_tank_temperature": 55.0} if extra is _wood else {})},
                 label=label)
        )
    # Hybrid second source behind a mixing valve (#4967 late review): a winter
    # house whose tank drops under the curve so _step_series_lift runs on the
    # active path and catches a kernel-cost regression (substep count is pinned in guard_pins.py).
    combinations.append(
        dict(season="winter", two_zone=False, dhw=False,
             config={"buffer_tank_volume": 500.0, "buffer_max_temperature": 70.0,
                     "mixing_valve_mode": "manual", "hybrid_source_enabled": True},
             state={"buffer_tank_temperature": 32.0},
             hybrid_cost=1.2,
             label="winter/1z/space/valve-hybrid")
    )
    # One house of the setup matrix per shape of solve the houses above never
    # run (profiles.SOLVE_SHAPES, D9-s3-01), in the cheapest season that runs it:
    # a valve is held back only where a dear hour is worth waiting for.
    for season, shape, dhw in (
        ("summer", "zone-groups", False), ("summer", "zone-groups", True),
        ("winter", "valve-hold", False), ("summer", "wood-coil", True),
        ("summer", "one-store", True),
    ):
        plant = SOLVE_SHAPES[shape]
        combinations.append(
            dict(season=season, two_zone=plant["two_zone"], dhw=dhw, config=plant["config"],
                 state=plant["state"], label=f"{season}/{shape}/{'dhw' if dhw else 'space'}")
        )
    # Two solves a plain day never needs (D9-s3-73): a manual plan so cold that
    # its pins are released round by round until none is left, and a learned
    # stop at a switch between heating and hot water.
    _FREE = (5, 11, 21, 22, 27, 28, 31)
    combinations.extend([
        dict(season="winter", building="heavy_old", dhw=False, hours=8, state={"slab_temperature": 19.0},
             pin_off_steps=tuple(i for i in range(32) if i not in _FREE), label="winter/1z/space/pins-released"),
        dict(season="winter", building="typical_slab", dhw=True, hours=16, cycling=0.5,
             stop_probability=0.5, label="winter/1z/dhw/priced-stop"),
    ])
    # Every other kind of house there is (house_kind), a summer day each. A day of
    # 24 hours, as a home plans it: under 16 the solver runs its starts in
    # another way.
    _groups = SOLVE_SHAPES["zone-groups"]
    _stores = {
        "tank": {"dhw": False, "config": {**_valve, "mixing_valve_mode": "manual"}, "state": {"buffer_tank_temperature": 32.0}},
        "small-tank": {"dhw": False, "config": {**_valve, "buffer_tank_volume": 35.0, "mixing_valve_mode": "manual"},
                       "state": {"buffer_tank_temperature": 32.0}},
        "wood-tank": {"dhw": False, "config": {**_valve, **_wood, "mixing_valve_mode": "manual"},
                      "state": {"buffer_tank_temperature": 32.0, "wood_tank_temperature": 55.0}},
        **{name: {"dhw": True, **{k: SOLVE_SHAPES[name][k] for k in ("config", "state")}} for name in ("wood-coil", "one-store")},
    }
    for zones, two_zone, more, names in (
        ("1z", False, {"config": {}, "state": {}}, ("small-tank",)),
        ("2z", True, {"config": {}, "state": {}}, ("small-tank", "one-store")),
        ("groups", False, _groups, tuple(_stores)),
    ):
        for name in names:
            combinations.append(
                dict(season="summer", two_zone=two_zone, dhw=_stores[name]["dhw"],
                     config={**_stores[name]["config"], **more["config"]}, state={**_stores[name]["state"], **more["state"]},
                     label=f"summer/{zones}/{name}")
            )
    # Little water behind a valve (#5434): the walk takes four to nine sub-steps
    # a step, and a winter day of it is the dearest solve there is, 42 s here for
    # two zones. So the day is whole and the solve is cut short: the rows see
    # what each evaluation costs. How many there are is fixed by the budget; only
    # the summer days above show that, and a heating day that takes more of them
    # in a house with a small tank is not seen.
    _CUT_SHORT = solve_work.LEAST_UNITS / 16
    for label, two_zone, name, more in (
        ("1z/small-tank", False, "small-tank", {}),
        ("2z/small-tank", True, "small-tank", {}),
        ("groups/small-tank", False, "small-tank", _groups),
        ("2z/two-tanks-100l", True, "wood-tank", {"config": {"buffer_tank_volume": 100.0, "wood_tank_volume": 100.0}}),
        ("1z/hybrid-60l", False, "small-tank", {"config": {"buffer_tank_volume": 60.0, "hybrid_source_enabled": True}}),
    ):
        combinations.append(
            dict(season="winter", two_zone=two_zone, dhw=False, work_budget=_CUT_SHORT,
                 config={**_stores[name]["config"], **more.get("config", {})},
                 state={**_stores[name]["state"], **more.get("state", {})},
                 **({"hybrid_cost": 1.2} if "hybrid" in label else {}), label=f"winter/{label}")
        )
    # A day with heating for five more kinds of house. Above they stand in summer,
    # where a quick solve is over after two evaluations. Eight kinds still have no
    # heating day solved whole, and a solver that takes more evaluations on one
    # passes there: the three with little water, zone groups with each other store,
    # and two zones with one tank for both. Their winter days cost 150 to 2600
    # reference solves each; R13-SEAM-SPEED owes them for its limit per kind.
    for label in ("summer/2z/space/valve-direct-slab", "summer/2z/space/wood-two-tank", "summer/zone-groups/dhw",
                  "summer/wood-coil/dhw", "summer/one-store/dhw"):
        summer = next(c for c in combinations if c["label"] == label)
        combinations.append({**summer, "season": "shoulder", "label": label.replace("summer", "shoulder")})
    return combinations



# ===========================================================================
# Plant-axis coverage (round 9, N-cpu-gate-blind / D9-s2-71)
# ===========================================================================
#
# The sweep is a hand list, and a path it does not build has no budget at all.
# This derives the axis values from production -- every selectable topology
# layout and every mixing-valve mode -- and names each one no sweep scenario's
# built plant reaches, read off the ThermalParameters build_case hands
# optimize(), never off the spec text.


class _PlantSeen(Exception):
    pass


def built_plants(combos: list[dict]) -> dict[str, tuple]:
    """``{label: (optimizer, inputs)}`` as build_case hands them to optimize().

    optimize() is replaced by a sentinel for the duration, so nothing is
    solved; a combo whose build never reaches optimize() raises, rather than
    being left out of the population it was meant to cover.
    """
    real = optimizer_module.HeatPumpOptimizer.optimize

    def sentinel(self, *args, inputs, **kwargs):
        raise _PlantSeen((self, inputs))

    seen: dict[str, tuple] = {}
    optimizer_module.HeatPumpOptimizer.optimize = sentinel
    try:
        for combo in combos:
            try:
                build_case(**{k: v for k, v in combo.items() if k != "label"})
            except _PlantSeen as hit:
                seen[combo["label"]] = hit.args[0]
            else:
                raise AssertionError(f"{combo['label']} never reached optimize()")
    finally:
        optimizer_module.HeatPumpOptimizer.optimize = real
    return seen


def plant_axes(combos: list[dict]) -> dict[str, tuple[str, str]]:
    """``{label: (mixing_valve_mode, topology_layout)}`` of each built plant."""
    return {
        label: (opt.model.params.mixing_valve_mode, opt.model.params.topology_layout)
        for label, (opt, _) in built_plants(combos).items()
    }


#: What house_kind may name: each of these zones with each of these stores.
HOUSE_ZONES = ("one zone", "two zones", "zone groups")
HOUSE_STORES = ("no tank", "a tank", "a small tank behind a valve", "a wood tank", "a coil in the wood tank", "a tank for both")
#: Kinds no scenario is, with the reason.
UNBUILT_KINDS = dict.fromkeys(
    ("one zone, a wood tank", "one zone, a coil in the wood tank"),
    "the model plans a wood tank only beside two heating circuits: in one zone the same house is 'one zone, a tank'",
)


def house_kind(params) -> str:
    """The kind of house a plant is, by what its heat passes: its zones and its stores."""
    zones = HOUSE_ZONES[2 if params.nzone_active else 1 if params.two_zone_enabled else 0]
    store = HOUSE_STORES[
        5 if params.one_store
        else 4 if params.dhw_coil_active
        else 3 if params.two_tank_modelled
        else 1 if params.buffer_is_store
        else 2 if mixing_valve.is_throttling(params.mixing_valve_mode)
        else 0]
    return f"{zones}, {store}"


def unswept_kinds(swept) -> list[str]:
    """The kinds of house that neither stand in ``swept`` nor in ``UNBUILT_KINDS``."""
    every = {f"{zones}, {store}" for zones, store in itertools.product(HOUSE_ZONES, HOUSE_STORES)}
    return sorted(every - set(swept) - set(UNBUILT_KINDS))


def solve_kinds(opt, inputs) -> tuple[str, ...]:
    """What one solve belongs to: its kind of house first, then each part of the
    day that adds work of its own. Read off the built plant, never off the label."""
    parts = {
        "hot water": opt.model.params.dhw_enabled,
        "a second source": inputs.forecast.second_source is not None,
        "a power tariff": opt.config.peak_price_per_kw > 0,
        "own solar": inputs.forecast.pv_surplus is not None,
        "priced starts": opt.config.start_price > 0,
        "pinned steps": inputs.limits.space_pins is not None,
        "a power cap": inputs.limits.power_caps_extra is not None,
    }
    return (house_kind(opt.model.params), *(name for name, on in parts.items() if on))


def sub_steps(opt) -> int:
    """How many sub-steps the plant's walk takes in one step: over one only behind a valve with little water."""
    p = opt.model.params
    return zone_physics.nzone_substeps(p, zone_groups.zone_arrays(p.zones), DT, p.two_tank_modelled)


def quick_population(kinds: dict[str, tuple[str, ...]], table: dict) -> list[str]:
    """The dearest scenario on record of each kind of house: the one its quick solve is read on."""
    def cost(label: str) -> float:
        return float((table.get(label) or {}).get("ratio", 0.0))

    dearest: dict[str, str] = {}
    for label, (kind, *_) in kinds.items():
        if kind not in dearest or cost(label) > cost(dearest[kind]):
            dearest[kind] = label
    return sorted(dearest.values())


def solve_seams(source: str = optimizer_module.__file__) -> dict[int, str]:
    """``{line: call}`` of every solve call inside the solver's module.

    ``enumerate.py d9-solves`` names them. It is handed a tree that holds the
    solver's module alone: an entry from another module runs the same optimize().
    """
    package = os.path.join("custom_components", "heatpump_optimizer")
    with tempfile.TemporaryDirectory() as tree:
        os.makedirs(os.path.join(tree, package))
        shutil.copy(source, os.path.join(tree, package, "optimizer.py"))
        printed = subprocess.run(
            [sys.executable, os.path.join(repository_root(), "tools", "audit", "enumerate.py"),
             "d9-solves", "--repo", tree],
            capture_output=True, text=True, check=True,
        ).stdout
    found = re.findall(r"^\S+ (\S+) <- \S+:(\d+) (.+)$", printed, re.M)
    return {int(line): f"{callee} <- {scope}" for callee, line, scope in found}


#: Solve calls no scenario runs, by what ``solve_seams`` prints, with the reason.
UNSWEPT_SEAMS = {
    "optimize <- optimize_in_process": "the worker's door to the optimize() every scenario runs",
}


@contextlib.contextmanager
def lines_reached(path: str, wanted):
    """The ``wanted`` lines of ``path`` that run inside the block, as a set that fills.

    Each place reports once and is then switched off, so a timed solve pays nothing for it.
    """
    mon, tool, hit = sys.monitoring, 3, set()

    def on_line(code, line):
        if code.co_filename == path and line in wanted:
            hit.add(line)
        return mon.DISABLE

    mon.use_tool_id(tool, "hpo-solve-seams")
    try:
        mon.register_callback(tool, mon.events.LINE, on_line)
        mon.set_events(tool, mon.events.LINE)
        yield hit
    finally:
        mon.set_events(tool, 0)
        mon.register_callback(tool, mon.events.LINE, None)
        mon.free_tool_id(tool)
        mon.restart_events()


def unswept_seams(seams: dict[int, str], hit: set[int]) -> list[str]:
    """The solve calls that neither ran nor stand in ``UNSWEPT_SEAMS``, by name and line."""
    return [f"{call} (line {line})" for line, call in sorted(seams.items())
            if line not in hit and call not in UNSWEPT_SEAMS]


def unsampled_plant_axes(seen: dict[str, tuple[str, str]]) -> list[str]:
    """Production axis values no sampled plant reaches, by name."""
    from heatpump_optimizer import topology

    required = {f"layout:{key}" for key, lay in topology.LAYOUTS.items() if lay.selectable}
    required |= {f"valve_mode:{mode}" for mode in mixing_valve.MODES}
    reached = {f"layout:{layout}" for _, layout in seen.values()}
    reached |= {f"valve_mode:{mode or mixing_valve.MODE_NONE}" for mode, _ in seen.values()}
    return sorted(required - reached)


# R11-OUTSIDE-ROOMS-P3 (#3616): the room history at its largest -- the options
# page's 32 rooms (rooms.ROOMS_MAX) by the ring's 14 days of half hours -- in
# memory, on disk and through the report, beside one reference solve.
#: 1.5x the largest history's observed 323 KiB stored and 1.72 MiB held
#: (D9-s3-04), so a doubled history fails either limit.
ROOM_HISTORY_STORED_MAX = 485 * 1024
ROOM_HISTORY_HELD_MAX = int(2.6 * 1024 * 1024)


def room_history_within(held_bytes: int, stored_bytes: int) -> bool:
    return (held_bytes <= ROOM_HISTORY_HELD_MAX
            and stored_bytes <= ROOM_HISTORY_STORED_MAX)


def _room_history_at_scale(rows_factor: int = 1):
    import json as _rh_json
    import tracemalloc
    from heatpump_optimizer import room_history as rh
    from heatpump_optimizer.rooms import ROOMS_MAX
    rng = np.random.default_rng(3616)
    width = rh.HISTORY_LENGTH * rows_factor
    tracemalloc.start()
    history = rh.History(
        times=[rh.PERIOD_MIN * k for k in range(width)],
        rooms={f"climate.room_{r}": {
            "t": [int(v) for v in rng.integers(1800, 2300, width)],
            "target": [2100] * width,
            "call": [int(v) for v in rng.choice([0, 3333, 6667, 10000], width)],
        } for r in range(ROOMS_MAX)},
        house={"outdoor": [int(v) for v in rng.integers(-1500, 1000, width)], "return": [3000] * width,
               "power": [int(v) for v in rng.integers(0, 500, width)], "space": [10000] * width},
    )
    held_bytes = tracemalloc.get_traced_memory()[0]
    tracemalloc.stop()
    stored_bytes = len(_rh_json.dumps(rh.stored(history), indent=2))
    spent = []
    for _ in range(3):  # the median of three: the first call pays numpy's warm-up
        started = time.perf_counter()
        rh.identifiability_report(history)
        spent.append((time.perf_counter() - started) * 1000.0)
    return held_bytes, stored_bytes, sorted(spent)[1]


#: The day record (R13-DAY-RECORD): one fixed ring, 16 columns of 1,344 quarters, 4 bytes a cell, and its file.
#: B4 of D9-criteria.md: 199 bytes of retained growth a cycle.
DAY_RECORD_STORED_MAX = 110 * 1024
DAY_RECORD_HELD_MAX = 100 * 1024
DAY_RECORD_GROWTH_MAX = 199


def _day_record_at_scale(cells=None):
    """(file bytes, every cell full and at indent 2; fixed bytes held; retained bytes a cycle while the ring fills).

    ``cells`` replaces the fixed columns, for the positive control."""
    import gc
    import json as _dyr_json
    import tracemalloc
    from datetime import timezone
    from types import SimpleNamespace
    from heatpump_optimizer import day_record as dr, ledger
    start = datetime(2026, 12, 1, tzinfo=timezone.utc)
    full = dr.Ring(codes=["a_reason_of_usual_length"] * 30)
    for name, (scale, _lo, hi) in dr.COLUMNS.items():
        top = {"lap": 1338, "price": 6 * scale, "cost": 3 * scale}.get(name, 29 if name in dr.WHY else min(hi, 3 * scale))
        for place in range(dr.QUARTERS):
            full.cells[name][place] = top
    stored = len(_dyr_json.dumps(dr.stored(full), indent=2))
    reader = SimpleNamespace(read=lambda _key: SimpleNamespace(ok_value=20.5))
    tracemalloc.start()
    rec = dr.DayRecord(None)
    if cells is not None:
        rec.ring.cells = cells()
    held = tracemalloc.get_traced_memory()[0]

    def cycle(k):
        at = start + timedelta(minutes=10 * k)
        rec.note_action({"mode": "optimizing", "space_reason": "cheap_price", "dhw_reason": "idle"}, at)
        rec.note_settled(SimpleNamespace(actual_power_kw=1.9, actual_temp=21.0),
                         ledger.interval_parts({"when": at, "spot_price": 1.234567, "grid_fee": 0.1}, 1 / 6),
                         ledger.Metered(0.3, 0.1, 1 / 3, ("", 0.0), 1.9), None, reader)
        rec.take()
        rec.note_run((at, k % 2 == 0))

    for k in range(200):
        cycle(k)
    gc.collect()
    before = tracemalloc.get_traced_memory()[0]
    for k in range(200, 800):
        cycle(k)
    gc.collect()
    growth = (tracemalloc.get_traced_memory()[0] - before) / 600
    tracemalloc.stop()
    return stored, held, growth


def _day_record_growing():
    """Columns that hold a row per cell ever written: what a list that grows to its bound would keep."""
    from heatpump_optimizer import day_record as dr

    class Growing(dict):
        def __setitem__(self, place, value):
            super().__setitem__(place, value)
            self.setdefault("rows", []).append((place, value))

        def __missing__(self, _place):
            return dr.NONE

    return {name: Growing() for name in dr.COLUMNS}


if __name__ == "__main__":
    R.section("Plant-axis coverage (round 9, D9-s2-71)")
    _axes_started = time.perf_counter()
    _plants = plant_axes(sweep_combinations())
    _unsampled = unsampled_plant_axes(_plants)
    print(f"  {len(_plants)} built plants read in {time.perf_counter() - _axes_started:.1f} s")
    R.check(
        "every production plant axis value is sampled by the sweep",
        not _unsampled,
        f"unsampled: {', '.join(_unsampled)} -- a plant no scenario builds "
        f"has no budget in this file at any factor",
    )
    R.check(
        "plant-axis coverage: an axis nobody samples is named",
        unsampled_plant_axes({"x": ("none", "no_valve")}) != [],
        "a sweep of one no-valve plant must leave the valve axes unsampled",
    )

    _walked: dict[str, int] = {}  # by kind, the solves a work budget cuts short left out
    for _opt, _inputs in built_plants(sweep_combinations()).values():
        if _inputs.limits.work_budget is None:
            _kind = house_kind(_opt.model.params)
            _walked[_kind] = max(_walked.get(_kind, 0), sub_steps(_opt))
    R.check(
        "the sweep walks several sub-steps a step behind a small tank, a kind of its own for each kind of zones (#5434)",
        {kind for kind, steps in _walked.items() if steps > 1}
        >= {f"{zones}, a small tank behind a valve" for zones in HOUSE_ZONES},
        repr(_walked),
    )
    _one_zone_wood = built_plants([dict(
        season="summer", two_zone=False, dhw=True, label="x",
        **{k: SOLVE_SHAPES["wood-coil"][k] for k in ("config", "state")})])["x"][0].model.params
    R.check(
        "every kind of house house_kind can name is in the sweep with a solve no budget "
        "cuts short, or cannot be built; one that left the sweep is named",
        not unswept_kinds(_walked)
        and unswept_kinds(set(_walked) - {"zone groups, a tank"}) == ["zone groups, a tank"]
        and not set(UNBUILT_KINDS) & set(_walked)
        and house_kind(_one_zone_wood) == "one zone, a tank",
        f"missing {unswept_kinds(_walked)}; one zone with a wood tank is {house_kind(_one_zone_wood)!r}",
    )
    _seams = solve_seams()
    R.check(
        "solve-call coverage: a call nothing ran is named, one that ran is not, "
        "and every exemption names a call that exists (D9-s3-73)",
        len(unswept_seams(_seams, set())) == len(_seams) - len(UNSWEPT_SEAMS) > 0
        and not unswept_seams(_seams, set(_seams))
        and set(UNSWEPT_SEAMS) <= set(_seams.values()),
        f"{len(_seams)} calls, exempt {sorted(UNSWEPT_SEAMS)}",
    )

    # The recorder's exemption, narrow in both directions: a timing miss fails
    # a graded run, is printed and not counted under the closure recorder, and
    # a pass counts in both -- so a recording still says the run got to its end.
    with contextlib.redirect_stdout(io.StringIO()):
        _graded, _recorded = Results("graded"), Results("recorded")
        timing_check("probe", False, results=_graded, recording=False)
        timing_check("probe", False, results=_recorded, recording=True)
        timing_check("probe", True, results=_recorded, recording=True)
        # ...and the default, which is what every real call site uses: the
        # environment alone decides, unset grading and "1" recording.
        _saved = os.environ.pop(CLOSURE_RECORDING_ENV, None)
        try:
            _env_graded, _env_recorded = Results("env unset"), Results("env 1")
            timing_check("probe", False, results=_env_graded)
            os.environ[CLOSURE_RECORDING_ENV] = "1"
            timing_check("probe", False, results=_env_recorded)
        finally:
            os.environ.pop(CLOSURE_RECORDING_ENV, None)
            if _saved is not None:
                os.environ[CLOSURE_RECORDING_ENV] = _saved
    R.check(
        "a timing miss fails a graded run and only prints under the closure "
        "recorder, where a pass still counts (#1987)",
        (_graded.failures, _recorded.failures, _recorded.checks) == (1, 0, 1),
        f"graded {_graded.failures} failure(s); recorded "
        f"{_recorded.failures} of {_recorded.checks}",
    )
    R.check(
        f"with {CLOSURE_RECORDING_ENV} unset a timing miss fails, and only "
        "\"1\" exempts it -- the environment, not a default, decides (#2018)",
        (_env_graded.failures, _env_recorded.failures) == (1, 0),
        f"unset: {_env_graded.failures} failure(s); set to 1: "
        f"{_env_recorded.failures}",
    )

    # ===========================================================================
    # The single-scenario detection statistic (#346), compared in one
    # environment rather than against a recorded table (#387)
    # ===========================================================================
    # The sweep below MEASURES; this section checks that the instrument
    # doing the measuring can see what it claims to, on synthetic captures,
    # in milliseconds. Every case is a run that actually happened somewhere
    # and is named with its number, because this file's two historical
    # failure modes are a check that cannot fail and a check that
    # false-fails on the second machine -- and the second one is what
    # reverted the 1.4142 factor, closed #371, and then came back as #387.
    R.section("Single-scenario detection (#346, #387)")

    # The production-call channel can fail, and does not fail on flat or
    # vouched work. Figures are the round-9 RCA's measured winter/2z/space
    # counts: 4,641,468 with #985's per-row comfort twin, 4,123,689 with it
    # row-vectorised.
    _files = {"optimizer.py": 1_279_542, "thermal_model.py": 3_224_625}
    R.check(
        "production calls: an identical count is not over",
        calls_over_verdict(_files, dict(_files), 1.0) is None,
        "a tree compared with itself must pass",
    )
    R.check(
        "production calls: #985's per-row twin against its vectorised fix is over",
        calls_over_verdict({"x.py": 4_641_468}, {"x.py": 4_123_689}, 1.0) is not None,
        f"4641468/4123689 = {4641468 / 4123689:.3f}x must exceed "
        f"{1.0 + SCENARIO_CALLS_GROWTH:.2f}x",
    )
    R.check(
        "production calls: growth the evaluation count vouches for is not over",
        calls_over_verdict({k: int(v * 1.8) for k, v in _files.items()}, _files, 1.8) is None,
        "#1208's restarts: 1.80x of evaluations and of calls on one plan",
    )
    _row = {"calls": _files, "evals": 10, "simulate": 0, "objective": 1.0}
    _cd = calls_drift(
        {"a": _row, "b": _row, "c": {**_row, "calls": {}}},
        {"a": _row, "b": {"unbuildable": "x"}, "c": _row},
    )
    R.check(
        "production calls: a spec the baseline cannot build is new, and a "
        "capture that counted nothing is unmetered",
        (_cd["covered"], _cd["only_here"], _cd["unmetered"]) == (["a"], ["b"], ["c"]),
        repr(_cd),
    )
    _w_here = {
        "a": {**_row, "warm": {**_row, "calls": {k: v * 2 for k, v in _files.items()}, "evals": 20}},
        "b": {**_row, "warm": _row},
        "c": {**_row},
    }
    _w_base = {
        "a": {**_row, "warm": _row},
        "b": {"unbuildable": "x"},
        "c": {**_row, "warm": _row},
    }
    _wp_here, _wp_base = project_warm_calls(_w_here), project_warm_calls(_w_base)
    _wcd = calls_drift(_wp_here, _wp_base)
    _w_in = {lb: r["warm"] for lb, r in _w_here.items() if "warm" in r}
    _wwd = work_drift_compare(
        {lb: r["evals"] for lb, r in _w_in.items()},
        {lb: r["simulate"] for lb, r in _w_in.items()},
        {lb: r["objective"] for lb, r in _w_in.items()},
        {},
        _wp_base,
    )
    R.check(
        "warm production calls: unbuildable routes to only_here and work_drift_compare catches 2x warm evals",
        (_wcd["covered"], _wcd["only_here"], _wcd["unmetered"], _wcd["over"]) == (["a"], ["b"], ["c"], [])
        and _wwd.only_here == ["b"]
        and len(_wwd.over) == 1 and _wwd.over[0].startswith("a "),
        f"cd={_wcd!r} wd_over={_wwd.over!r} wd_only={_wwd.only_here!r}",
    )
    _pop = calls_population(sweep_combinations(), load_budget_table())
    _fam = {case_key({**{k: v for k, v in c.items() if k != "label"}, "season": "x"})
            for c in sweep_combinations()}
    R.check(
        "production calls: the population is one member of every sweep family",
        len(_pop) == len(_fam)
        and {case_key({**{k: v for k, v in c.items() if k != "label"}, "season": "x"})
             for c in _pop} == _fam,
        f"{len(_pop)} members for {len(_fam)} families",
    )

    # The owner's coverage-floor override reaches BOTH coverage floors (#201
    # comment 6240984157, step 3): until then it lowered the solver-work
    # floor only, so a sanctioned re-plan still reddened the production-call
    # floor, which is the same share of the families. Driven through the one
    # function both checks read, and pinned at the two sites that read it.
    _n_sweep = len(sweep_combinations())
    _lit = coverage_floors({}, len(_pop), _n_sweep)
    _ov = coverage_floors(
        {"coverage_floor_override": {"floor": 30, "cites": "ruling"}},
        len(_pop), _n_sweep,
    )
    _bad = [
        coverage_floors({"coverage_floor_override": o}, len(_pop), _n_sweep)
        for o in ({"floor": 45, "cites": "r"}, {"floor": True, "cites": "r"},
                  {"floor": 30, "cites": " "}, {"floor": 30.0, "cites": "r"}, 30)
    ]
    R.check(
        "coverage floors: an override lowers the production-call floor with "
        "the solver-work floor, and a malformed one is the literal for both",
        _lit == (SCENARIO_WORK_MIN_COVERED,
                 -(-len(_pop) * SCENARIO_WORK_MIN_COVERED // _n_sweep), None)
        and _ov == (30, -(-len(_pop) * 30 // _n_sweep), "ruling")
        and _ov[1] < _lit[1]
        and all(b == _lit for b in _bad),
        f"literal {_lit}, override {_ov}, malformed {_bad}",
    )
    # An override may also name the production-call floor outright (D2-s2-01,
    # the orchestrator's ruling on #201 comment 6240984157 step 3): CI judged
    # 18 of 54 and 6 of 20, and the share rule rounds 18 of 54 up to 7 of 20,
    # so an override at the measured work count still reddened the calls
    # check. An explicit floor is held as written; one that is malformed or
    # not below the share of the override's own work floor falls back to the
    # share rule -- so withdrawing it never lowers the floor, which is what
    # lets budget_raise_gate.py read a withdrawal as routine (#2368 review).
    _lit_calls = _lit[1]
    _both = coverage_floors(
        {"coverage_floor_override": {"floor": 18, "calls_floor": 6,
                                     "cites": "ruling"}},
        len(_pop), _n_sweep,
    )
    _share18 = (18, -(-len(_pop) * 18 // _n_sweep), "ruling")
    _bad_calls = [
        coverage_floors({"coverage_floor_override": {
            "floor": 18, "calls_floor": c, "cites": "ruling"}},
            len(_pop), _n_sweep)
        for c in (_lit_calls, _lit_calls + 3, _share18[1], _share18[1] + 3,
                  0, -1, True, 6.0, "6", None)
    ]
    R.check(
        "coverage floors: an override naming both floors is held to both, "
        "and a malformed production-call floor is the share rule",
        _both == (18, 6, "ruling")
        and all(b == _share18 for b in _bad_calls),
        f"both {_both}, share {_share18}, malformed calls {_bad_calls}",
    )
    _floor_reads = {
        t.id: getattr(getattr(n.value, "func", None), "id", None)
        for n in ast.walk(ast.parse(open(__file__, encoding="utf-8").read()))
        if isinstance(n, ast.Assign)
        for t in (n.targets[0].elts if isinstance(n.targets[0], ast.Tuple)
                  else n.targets)
        if isinstance(t, ast.Name) and t.id in ("_floor", "_calls_floor")
    }
    R.check(
        "coverage floors: both coverage checks take their floor from "
        "coverage_floors, so an override cannot reach one and not the other",
        _floor_reads == {"_floor": "coverage_floors",
                         "_calls_floor": "coverage_floors"},
        f"assignments read {_floor_reads}",
    )

    # 2026-09-05 CI ubuntu-latest, consecutive main pushes, same tree:
    # shoulder/tariff+pv+cycle at 775.5x (pass, ref 52.3 ms) vs 808.2x /
    # 817.7x (fail, ref 42.7-43.7 ms) against the 782.11 M1 ceiling.
    # The ruler and a real optimize() do not scale together; 817.7 is that
    # expansion, not a slower plan (solver-work 51/51, 0 re-planned). That
    # absolute ratio belongs to the pre-F2.5 costs; R9 F2.5 made the dearest
    # scenario 5.6x cheaper, and this floor moved with it (see
    # SOLVE_BUDGET_RATIO). The transferable part of the measurement is the
    # expansion FACTOR -- 817.7/782.11 = 1.0455 of the dev-derived ceiling --
    # so the re-derived bound is this tree's ceiling times the same factor:
    # 212.88 x 1.0455 = 222.6, which 234.2 (the live ceiling) covers. The
    # next CI observation of the dearest scenario re-measures this the way
    # 817.7 itself was measured.
    R.check(
        "the live ceiling covers the measured CI ruler-vs-real expansion",
        live_solve_budget_ratio() >= 222.6,
        f"{live_solve_budget_ratio():.2f}x vs measured 222.6x",
    )
    _wobble_recorded = [
        float(entry["ratio"])
        for entry in load_budget_table().values()
        if isinstance(entry, dict) and float(entry.get("ratio", 0.0)) > 0.0
    ]
    _wobble_worst = max(_wobble_recorded) if _wobble_recorded else 0.0
    R.check(
        "and the wobble still leaves a 2x detection floor on the recorded worst",
        live_solve_budget_ratio() < DETECTION_TARGET * _wobble_worst,
        f"live {live_solve_budget_ratio():.1f}x vs "
        f"{DETECTION_TARGET:.0f} x {_wobble_worst:.1f} recorded",
    )

    # A synthetic baseline capture: what capture_baseline_work() hands the
    # comparison. Fifty-one scenarios, an evaluation count, the
    # simulate-equivalent count of the same solve (#1229, a separate channel
    # so the two can be moved independently), the objective value that
    # identifies the plan it came from, and the kernel's own CPU seconds
    # (round-5 D9-07, movable independently of both counts for the same
    # reason).
    _SYN = {
        f"synthetic/{i:02d}": {
            "evals": 20 + 7 * i,
            "simulate": 400 + 11 * i,
            "objective": 100.0 + i,
            "kernel_ms": 30.0 + 5.0 * i,
            "solve_cpu_ms": 60.0 + 9.0 * i,
        }
        for i in range(51)
    }
    _SYN_LABELS = sorted(_SYN)
    # The cohort #387 measured: 22 of the 51 are the multi-start family,
    # and a runner's BLAS decides their basin for all of them at once.
    _COHORT = _SYN_LABELS[:22]
    _VICTIM = _SYN_LABELS[7]

    def _capture(work=1.0, objective=1.0, sim=1.0, kernel=1.0, only=None,
                 drop=(), baseline=None):
        """One tree's capture, perturbed off the baseline it is compared to.

        ``only`` restricts the perturbation to a set of scenarios; passing
        the same ``objective`` shift to BOTH captures is how a runner that
        holds a basin no table has ever seen is expressed, because that is
        what such a runner does -- it moves both halves together. ``work``
        scales the evaluation count, ``sim`` the simulate-equivalent count
        and ``kernel`` the seams' own CPU seconds -- the three channels
        SolverWork meters (#1229, round-5 D9-07) -- and they are perturbed
        independently because the regressions that motivated the last two
        each move one while the first sits still (a doubled
        finite-difference gradient moves only the simulate count, round-5
        D9-01; a dearer kernel per call moves only the seconds, round-5
        D9-07).
        """
        rows = baseline if baseline is not None else _SYN
        evals, simulate, objectives, kernels = {}, {}, {}, {}
        for label, row in rows.items():
            if label in drop:
                continue
            hot = only is None or label in only
            evals[label] = int(round(row["evals"] * (work if hot else 1.0)))
            simulate[label] = int(
                round(row["simulate"] * (sim if hot else 1.0))
            )
            objectives[label] = row["objective"] * (objective if hot else 1.0)
            kernels[label] = float(row["kernel_ms"]) * (kernel if hot else 1.0)
        return evals, simulate, objectives, kernels

    def _shifted(factor, only=None):
        """The same baseline as solved by a machine with different kernels."""
        return {
            label: {
                "evals": row["evals"],
                "simulate": row["simulate"],
                "kernel_ms": row["kernel_ms"],
                "objective": row["objective"] * (
                    factor if (only is None or label in only) else 1.0
                ),
            }
            for label, row in _SYN.items()
        }

    def _verdict(baseline=None, **kw):
        base = _SYN if baseline is None else baseline
        return work_drift_compare(*_capture(baseline=base, **kw), base)

    # (a) the null: an unchanged tree fires nothing on any channel
    # (#1229, round-5 D9-07) and covers everything.
    _null = _verdict()
    R.check(
        "an unchanged sweep fires the work check on no scenario, on any "
        "channel, and covers all of them",
        not _null.over
        and not _null.sim_over
        and not _null.cost_over
        and len(_null.covered) == len(_SYN),
        f"{len(_null.over)} fired, {len(_null.sim_over)} fired on the "
        f"simulate channel, {len(_null.cost_over)} on the kernel-cost "
        f"channel, {len(_null.covered)} of {len(_SYN)} covered",
    )

    # (b) the finding itself, executed at 1.99x on one scenario. Before
    # #346 that tripped 0 of 38 checks: 1.99 < SCENARIO_BUDGET_FACTOR, and
    # the sweep budget is a mean over fifty-one.
    _one_2x = _verdict(work=1.99, only={_VICTIM})
    R.check(
        "a 2x regression confined to one scenario is seen",
        [f.split()[0] for f in _one_2x.over] == [_VICTIM],
        f"{_one_2x.over or 'nothing fired'} at 1.99x one scenario's "
        f"{_SYN[_VICTIM]['evals']} evaluations",
    )
    R.check(
        "...and it is still under the per-scenario CPU factor, so this is "
        "the gap #346 records and not a different one",
        1.99 <= SCENARIO_BUDGET_FACTOR,
        f"1.99x against SCENARIO_BUDGET_FACTOR {SCENARIO_BUDGET_FACTOR:.2f}",
    )

    # (b2) the same 1.99x, on the KERNEL channel (#1229): the regression
    # the evaluation count cannot see. Round-5 D9-01 doubled the batched
    # finite-difference gradient and measured 1.0000x of the evaluation
    # count -- the same plan, bit for bit, evaluated the same number of
    # times -- against 1.9868x of the simulate count. This arm pins that
    # the rule fires from the simulate channel ALONE, with no evaluation
    # movement for it to lean on.
    _sim_2x = _verdict(sim=1.99, only={_VICTIM})
    R.check(
        "a cost-only regression confined to one scenario is seen on the "
        "simulate channel, with the evaluation count flat (#1229)",
        [f.split()[0] for f in _sim_2x.sim_over] == [_VICTIM]
        and not _sim_2x.over,
        f"sim_over={_sim_2x.sim_over or 'nothing fired'}, "
        f"over={_sim_2x.over or 'nothing fired'} on a tree whose "
        f"evaluation count for {_VICTIM} is unchanged at "
        f"{_SYN[_VICTIM]['evals']}",
    )

    # (b3) the per-call-cost arm (round-5 D9-07): the regression BOTH
    # count channels are blind to. Doubling what each kernel call costs
    # leaves the evaluation count and the simulate count at 1.0000x with
    # a bit-identical plan -- the finder measured the whole solve's CPU
    # at only 1.51x, inside the 1.44x clean movement that made #346
    # refuse every solve-wide CPU statistic -- while the kernel's own
    # seconds double. This arm pins that the rule fires from the
    # kernel-cost channel ALONE, with no count movement to lean on.
    _kernel_2x = _verdict(kernel=1.99, only={_VICTIM})
    R.check(
        "a per-call kernel slowdown confined to one scenario is seen on "
        "the kernel-cost channel, with both count channels flat (round-5 "
        "D9-07)",
        [f.split()[0] for f in _kernel_2x.cost_over] == [_VICTIM]
        and not _kernel_2x.over
        and not _kernel_2x.sim_over,
        f"cost_over={_kernel_2x.cost_over or 'nothing fired'}, "
        f"over={_kernel_2x.over or 'nothing fired'}, sim_over="
        f"{_kernel_2x.sim_over or 'nothing fired'} on a tree whose counts "
        f"for {_VICTIM} are unchanged at {_SYN[_VICTIM]['evals']} "
        f"evaluations and {_SYN[_VICTIM]['simulate']} step-equivalents",
    )
    R.check(
        "...and kernel seconds that grow only with the counts do not "
        "fire it: the vouching is what makes this a per-CALL channel",
        not _verdict(kernel=1.99, sim=1.99, only={_VICTIM}).cost_over,
        "kernel seconds at 1.99x moved by counted work fired the "
        "per-call channel",
    )

    # (b4) the whole-solve CPU channel (R10 D9-s3-01): a slowdown outside
    # every named seam moves no count and no kernel second, only the solve.
    def _solve_median(cpu=1.0, work=1.0, only=None):
        hot = lambda label: only is None or label in only  # noqa: E731
        got = {l: r["solve_cpu_ms"] * (cpu if hot(l) else 1.0) for l, r in _SYN.items()}
        evals = {l: int(round(r["evals"] * (work if hot(l) else 1.0))) for l, r in _SYN.items()}
        sims = {l: int(round(r["simulate"] * (work if hot(l) else 1.0))) for l, r in _SYN.items()}
        return solve_cpu_median(got, evals, sims, _SYN, _SYN_LABELS)

    _sc_null, _sc_n = _solve_median()
    _sc_2x, _ = _solve_median(cpu=1.99)
    R.check(
        "a 2x whole-solve slowdown with every count flat fires the solve-CPU "
        "channel, and an unchanged sweep does not (R10 D9-s3-01)",
        solve_cpu_over_verdict(_sc_2x) and not solve_cpu_over_verdict(_sc_null)
        and _sc_n == len(_SYN),
        f"median {_sc_2x:.3f}x at 1.99x, {_sc_null:.3f}x unchanged, "
        f"{_sc_n} of {len(_SYN)} judged",
    )
    R.check(
        "...solve CPU that grows only with the counts does not fire it, and "
        "one scenario's reading does not move the median",
        not solve_cpu_over_verdict(_solve_median(cpu=1.99, work=1.99)[0])
        and not solve_cpu_over_verdict(_solve_median(cpu=3.0, only={_VICTIM})[0]),
        "the vouching or the median let a counted or single-scenario "
        "movement through",
    )
    # ...and the doubt band under the factor, where one reading of a real
    # 2x can land: named for a re-solve, never failed on one reading, and
    # empty for a clean tree, a reading under the floor, or one already
    # over the factor (this is the rule's DIRECT shape -- judge_work, which
    # is what the sweep runs, sends an over-factor reading to the same
    # re-measure since #1947; the checks below pin that path).
    _in_band = _verdict(kernel=1.60, only={_VICTIM})
    R.check(
        "a kernel reading between the doubt floor and the factor is sent "
        "to the re-solve and fails nothing on its own (round-5 D9-07)",
        _in_band.cost_doubt == [_VICTIM]
        and not _in_band.cost_over
        and not _verdict().cost_doubt
        and not _verdict(kernel=1.40, only={_VICTIM}).cost_doubt
        and not _kernel_2x.cost_doubt,
        f"at 1.60x cost_doubt={_in_band.cost_doubt}, cost_over="
        f"{_in_band.cost_over}; floor {KERNEL_DOUBT_FLOOR:.2f}, factor "
        f"{SCENARIO_KERNEL_FACTOR:.2f}",
    )

    # (b3b) a single reading OVER the factor, judge_work's path (round-9,
    # #1947). The nightly's null control read 2.13x on runner noise and
    # the sweep refused with no re-measure; the rule now sends that
    # reading to the same re-measure and the MEDIANS decide. Stubbed
    # re-measures drive judge_work -- no clock, no worktree. The #1947
    # shape is first reading 2.13x of the baseline's 47 ms (run
    # 37189092011: 99 ms against 47 ms) with clean re-measured medians;
    # the detection arm is the same first reading with 2x re-measured
    # medians, which must still fail.
    def _judge_stub(first_x, remeasured_here_x, remeasured_base_x=1.0):
        base_ms = _SYN[_VICTIM]["kernel_ms"]
        return judge_work(
            *_capture(kernel=first_x, only={_VICTIM}),
            {k: dict(v) for k, v in _SYN.items()},
            "<no worktree is built>", "<by the stub>",
            {_VICTIM: {}},
            remeasure=lambda labels: (
                {label: [base_ms * remeasured_here_x] * KERNEL_DOUBT_ROUNDS
                 for label in labels},
                {label: [base_ms * remeasured_base_x] * KERNEL_DOUBT_ROUNDS
                 for label in labels},
            ),
        )

    _noise_cleared, _noise_ok, _noise_note = _judge_stub(2.13, 1.0)
    R.check(
        "a single kernel reading over the factor whose re-measured "
        "medians read clean on both trees fails nothing (round-9 #1947: "
        "the nightly's 2.13x null)",
        not _noise_cleared.cost_over and _noise_ok
        and _noise_cleared.cost_doubt == [],
        f"cost_over={_noise_cleared.cost_over}, ok={_noise_ok}, "
        f"note={_noise_note[:120]}",
    )
    _noise_slow, _slow_ok, _slow_note = _judge_stub(2.13, 1.99)
    R.check(
        "...and a reading over the factor whose re-measured medians sit "
        "over it still fails, so a genuinely slower kernel is caught "
        "through the same path (round-5 D9-07's intent)",
        [f.split()[0] for f in _noise_slow.cost_over] == [_VICTIM]
        and _slow_ok,
        f"cost_over={_noise_slow.cost_over}, ok={_slow_ok}, "
        f"note={_slow_note[:120]}",
    )

    # (b3c) the budget channel's re-measure (round-9, #1947): the same
    # nightly burst read fuse-cap at 8.0x its reference against a 7.9x
    # budget (recorded 2.63x x 3.0) -- a single solve reading over by the
    # width of one noisy solve. The over line is re-measured on the median
    # of BUDGET_REMEASURE_ROUNDS re-solves before it fails the run: the
    # noise shape clears, a genuinely over-budget scenario re-measures
    # over and stands. Stubbed solve/unit/sample -- no clock, no solve.
    _BUDGET_LABEL = "summer/1z/dhw/fuse-cap"
    _BUDGET_TABLE = {_BUDGET_LABEL: {"ratio": 2.63}}
    _BUDGET_UNIT = 1000.0  # ms of reference CPU per unit of ratio

    def _budget_row(sweep_ratio, re_solve_ratios):
        seq = iter(re_solve_ratios * BUDGET_REMEASURE_ROUNDS)
        over, _ = scenario_verdict(_BUDGET_LABEL, sweep_ratio, _BUDGET_TABLE)
        return budget_remeasure_verdicts(
            [(_BUDGET_LABEL, sweep_ratio, over)],
            {_BUDGET_LABEL: {}}, _BUDGET_TABLE,
            unit=lambda: _BUDGET_UNIT,
            solve=lambda combo: float(next(seq)) * _BUDGET_UNIT,
            sample=lambda: None,
        )

    # varied re-solves, so the median decides and a mutant that judges
    # any single re-solve is killed: first re-solve 9.0x is over the
    # budget, the median of [9.0, 2.6, 2.6] is 2.6x, within it
    _cleared_kept, _cleared_notes = _budget_row(8.0, [9.0, 2.6, 2.6])
    R.check(
        "an over-budget budget-channel reading whose re-solves read "
        "within the budget on their median is reported, not failed "
        "(round-9 #1947: the nightly's 8.0x against a 7.9x budget)",
        not _cleared_kept and len(_cleared_notes) == 1,
        f"kept={_cleared_kept}, notes={_cleared_notes}",
    )
    _confirmed_kept, _confirmed_notes = _budget_row(8.0, [8.0])
    R.check(
        "...and a scenario that re-measures over its own budget still "
        "fails it, its over line naming the confirming median",
        len(_confirmed_kept) == 1 and "median 8.0x" in _confirmed_kept[0],
        f"kept={_confirmed_kept}",
    )

    # (b3d) the re-measure's ruler is the sweep loop's own ORDERING --
    # sample, then read the unit as it then stands, then solve -- and
    # the sample hook is actually invoked, once per re-solve. The sweep
    # wiring passes calibration.sample and a live unit reader; this arm
    # pins that wiring on the stub: the unit CHANGES between re-solves,
    # so a mutant that skips the sample hook (sample count 0) or divides
    # by a unit frozen at call time (all ratios 8.0x, median over
    # budget) dies here instead of shipping a ruler the sweep never
    # used -- the claim-stronger-than-the-check class #1954's review
    # refused.
    _wired_samples: list[int] = []
    _wired_units = iter([1000.0, 2000.0, 4000.0])
    _wired_solves = iter([8000.0] * BUDGET_REMEASURE_ROUNDS)
    _wired_over, _ = scenario_verdict(_BUDGET_LABEL, 8.0, _BUDGET_TABLE)
    _wired_kept, _wired_notes = budget_remeasure_verdicts(
        [(_BUDGET_LABEL, 8.0, _wired_over)],
        {_BUDGET_LABEL: {}}, _BUDGET_TABLE,
        unit=lambda: float(next(_wired_units)),
        solve=lambda combo: float(next(_wired_solves)),
        sample=lambda: _wired_samples.append(1),
    )
    R.check(
        "the budget re-measure takes a fresh reference sample before "
        "each re-solve and divides by the unit as it then stands, not "
        "one frozen at call time (round-9 #1954)",
        len(_wired_samples) == BUDGET_REMEASURE_ROUNDS
        and not _wired_kept
        and "median 4.0x" in _wired_notes[0],
        f"samples taken={len(_wired_samples)}, kept={_wired_kept}, "
        f"notes={_wired_notes}",
    )

    # (b4) the per-call-cost arm's round and batch decisions, on stubbed
    # readings through the production per_call_cost_rounds -- no clock, no
    # solve. Each case is (base, slow, null) kernel ms per round, a list
    # read in order (the last value repeats), and the rounds and medians
    # the arm must land on. The edges are the band's own: 1.50x is outside
    # it (floor exclusive) and 1.80x inside (factor inclusive, since the
    # factor fires only strictly above).
    def _arm_stub(base, slow, null):
        seq = {"base": base, "slow": slow, "null": null}
        seen = {"base": 0, "slow": 0, "null": 0}

        def _solve(kind):
            vals = seq[kind]
            v = vals[min(seen[kind], len(vals) - 1)]
            seen[kind] += 1
            return {"solver_kernel_ms": float(v)}

        got = per_call_cost_rounds({}, solve=_solve)
        return seen["base"], seen["slow"], seen["null"], got[:3]

    _R = KERNEL_ARM_ROUNDS
    _arm_cases = [
        # clean 2x, both medians outside the band: one batch
        ("out of band", [50], [100], [50], _R, (50.0, 100.0, 50.0)),
        # the doubled median in the band all along: every batch
        ("slow in band", [50], [85], [50], _R * KERNEL_ARM_BATCHES,
         (50.0, 85.0, 50.0)),
        # the null median in the band: every batch too
        ("null in band", [50], [100], [80], _R * KERNEL_ARM_BATCHES,
         (50.0, 100.0, 80.0)),
        # exactly on the floor: outside
        ("on the floor", [50], [75], [50], _R, (50.0, 75.0, 50.0)),
        # exactly on the factor: inside
        ("on the factor", [50], [90], [50], _R * KERNEL_ARM_BATCHES,
         (50.0, 90.0, 50.0)),
        # in band after batch 1 (median 85 of 4x85, 3x200), out after
        # batch 2: stops on the batch boundary, not on the first round
        # whose running median left the band
        ("leaves at a boundary", [50], [85] * 4 + [200] * 3 + [200], [50],
         _R * 2, (50.0, 200.0, 50.0)),
        # batch 2 alone is out of band (100 = 2.0x) but the median over
        # both batches (90 = 1.8x) is in: a third batch, and the reading is
        # the median of all 21 (7x80, 7x100, 7x110), not of the last batch
        ("median over all rounds", [50], [80] * 7 + [100] * 7 + [110],
         [50], _R * KERNEL_ARM_BATCHES, (50.0, 100.0, 50.0)),
    ]
    _arm_bad = []
    for _name, _b, _s, _n, _want_rounds, _want_med in _arm_cases:
        _nb, _ns, _nn, _med = _arm_stub(_b, _s, _n)
        if (_nb, _ns, _nn) != (_want_rounds,) * 3 or tuple(_med) != _want_med:
            _arm_bad.append(
                f"{_name}: {_nb}/{_ns}/{_nn} rounds, medians {_med}; want "
                f"{_want_rounds} rounds, {_want_med}"
            )
    R.check(
        "the per-call-cost arm solves one batch outside the kernel doubt "
        "band and up to KERNEL_ARM_BATCHES inside it, on the medians of "
        "every round (round-5 D9-07, stubbed readings)",
        not _arm_bad,
        "; ".join(_arm_bad),
    )

    # (c) THE #387 acceptance bar, and the reason the recorded fingerprint
    # table is gone. On CI run 33841375106 all 22 bimodal scenarios solved
    # into a basin no recording held -- 51 - 22 = 29 covered against a
    # floor of 40 -- and main went red on a commit whose only difference
    # from a green one was in docs/, .claude/ and tools/. The runner moves
    # BOTH halves of a computed-vs-computed comparison, so the same event
    # is now a no-op: 1.003 is above SCENARIO_BASIN_TOLERANCE and inside
    # the 4.41e-5 to 2.24e-3 band the fifteen executed basin changes moved
    # the objective by, i.e. a genuinely different local minimum.
    _foreign = _shifted(1.003, only=_COHORT)
    _foreign_verdict = _verdict(baseline=_foreign)
    R.check(
        "a runner whose basins are in no table changes no verdict at all",
        len(_foreign_verdict.covered) == len(_SYN)
        and not _foreign_verdict.over
        and not _foreign_verdict.sim_over
        and not _foreign_verdict.replanned,
        f"{len(_foreign_verdict.covered)} of {len(_SYN)} covered with the "
        f"{len(_COHORT)}-scenario multi-start cohort in a third basin, "
        f"{len(_foreign_verdict.replanned)} exempted",
    )
    R.check(
        "...and it still sees the one-scenario 2x from there, which is what "
        "makes it a check rather than a machine that always says yes",
        [
            f.split()[0]
            for f in _verdict(
                baseline=_foreign, work=1.99, only={_VICTIM}
            ).over
        ] == [_VICTIM],
        "the 1.99x went unseen on a runner holding an unrecorded basin",
    )
    R.check(
        "...and every scenario moving at once is still not a coverage "
        "collapse, however far the objectives move",
        len(_verdict(baseline=_shifted(1.5)).covered) == len(_SYN),
        "a whole-sweep basin shift emptied the check",
    )

    # (d) the exemption that remains, and it is now about the BRANCH rather
    # than the machine: this tree re-planned a scenario, so its work is not
    # comparable and is named instead of judged. That is what CI saw on
    # shoulder/tariff+cycle at 2.28x -- a different local minimum doing
    # more iterations -- and it must not fire. The exemption carries the
    # simulate channel with it (#1229): both channels are properties of the
    # same solve, so a plan that moved exempts both rather than judging one.
    _replan = _verdict(work=2.28, sim=2.28, objective=1.01, only={_VICTIM})
    R.check(
        "a scenario this branch re-planned is exempted and named, not judged",
        not _replan.over
        and not _replan.sim_over
        and [f.split()[0] for f in _replan.replanned] == [_VICTIM]
        and _VICTIM not in _replan.covered,
        f"over={_replan.over}, sim_over={_replan.sim_over}, "
        f"replanned={_replan.replanned}",
    )
    R.check(
        "...and 2.28x is still inside the loose per-scenario CPU factor, so "
        "the gate stays green on it rather than exempting it twice",
        2.28 <= SCENARIO_BUDGET_FACTOR,
        f"2.28x against SCENARIO_BUDGET_FACTOR {SCENARIO_BUDGET_FACTOR:.2f}",
    )

    # The tolerance has to separate those two populations with room on both
    # sides, or it is a knife-edge wearing a constant's clothes.
    # Both anchors are measured, not chosen: 1e-9 is same-basin float drift,
    # and 4.41e-5 is the SMALLEST of fifteen executed basin changes on
    # shoulder/cycle (see SCENARIO_BASIN_TOLERANCE).
    R.check(
        "the basin tolerance sits between float drift and the smallest "
        "measured flip",
        same_basin(1234.5, 1234.5 * (1.0 + 1e-9))
        and not same_basin(1234.5, 1234.5 * (1.0 + 4.41e-5))
        and not same_basin(1234.5, 1234.5 * 1.01),
        f"tolerance {SCENARIO_BASIN_TOLERANCE:g} does not separate a 1e-9 "
        "last-decimal difference from the 4.41e-5 flip that was executed",
    )
    R.check(
        "a missing or non-finite fingerprint is 'cannot tell', never 'agrees'",
        not same_basin(1.0, None)
        and not same_basin(None, 1.0)
        and not same_basin(float("nan"), 1.0)
        and not same_basin(1.0, float("inf")),
        "same_basin() agreed with a fingerprint it does not have",
    )

    # (e) the check may not narrow itself to whatever still agrees. A
    # baseline that captured nothing exempts every scenario, and that has
    # to be a failure rather than fifty-one silent passes.
    _blind = work_drift_compare(*_capture(), {})
    R.check(
        "a comparison with no baseline covers nothing, and says so",
        not _blind.covered
        and len(_blind.only_here) == len(_SYN)
        and len(_SYN) - len(_blind.covered) > (
            len(_SYN) - SCENARIO_WORK_MIN_COVERED
        ),
        f"{len(_blind.covered)} scenarios still covered from an empty "
        f"baseline, against a {SCENARIO_WORK_MIN_COVERED} floor",
    )
    # ...and the two asymmetric populations are reported rather than judged
    # or silently dropped: a scenario this branch added has nothing to be
    # compared with, and one it deleted is a fact about the diff.
    _added = work_drift_compare(
        *_capture(), {k: v for k, v in _SYN.items() if k != _VICTIM}
    )
    _deleted = work_drift_compare(*_capture(drop={_VICTIM}), _SYN)
    R.check(
        "a scenario on only one side is named, not judged against nothing",
        _added.only_here == [_VICTIM]
        and not _added.over
        and _deleted.only_baseline == [_VICTIM]
        and len(_deleted.covered) == len(_SYN) - 1,
        f"added: {_added.only_here}, deleted: {_deleted.only_baseline}",
    )

    # (e2) the per-scenario simulate allowance: self-expiring, one scenario,
    # one channel.
    _AL, _OT = "allowed/scenario", "other/scenario"
    _al_table = {
        _AL: {"simulate_allowance": {"factor": 3.25, "baseline_below": 68093}},
        _OT: {"ratio": 1.0},
    }

    def _al_rule(label, base_sim, grown):
        return work_drift_compare(
            {label: 100}, {label: int(base_sim * grown)}, {label: 1.0},
            {label: 0.0},
            {label: {"evals": 100, "simulate": base_sim, "objective": 1.0}},
            table=_al_table,
        )

    _al_pre = _al_rule(_AL, 37824, 3.2)
    _al_post = _al_rule(_AL, 122592, 3.2)
    _al_other = _al_rule(_OT, 37824, 2.0)
    R.check(
        "a simulate allowance excuses its scenario while the baseline "
        "predates the change",
        not _al_pre.sim_over and _al_pre.covered == [_AL],
        f"3.2x on a pre-change baseline fired {_al_pre.sim_over}",
    )
    R.check(
        "...and is inert once the baseline carries the change",
        [f.split()[0] for f in _al_post.sim_over] == [_AL],
        f"3.2x on a post-change baseline fired {_al_post.sim_over}",
    )
    R.check(
        "...and never widens the gate on a scenario without one",
        [f.split()[0] for f in _al_other.sim_over] == [_OT],
        f"2.0x on a scenario with no allowance fired {_al_other.sim_over}",
    )
    R.check(
        "a malformed simulate allowance is refused by the budget table check",
        len(budget_table_problems(
            {_AL: {"simulate_allowance": {"factor": float("nan"),
                                          "baseline_below": 5}}})) == 1
        and len(budget_table_problems(
            {_AL: {"simulate_allowance": {"factor": 3.0}}})) == 1
        and not budget_table_problems(_al_table),
        "a NaN factor or a missing baseline_below was accepted",
    )

    # (e3) attributable-RSS floor (P807): records below 1.0 MiB sit inside
    # the cross-process import-floor noise (0.0-0.5 MiB on CI), so the static
    # check refuses them while the committed table passes.
    R.check(
        "a doubled import-time peak fails the floor rule and run noise passes",
        import_floor_over_verdict(217.0, 108.5)
        and not import_floor_over_verdict(108.9, 108.5),
    )
    _low_row = {"ratio": 1.54, "rss_attrib_mb": 0.2,
                "rss_peak_mb": 76.3, "traced_peak_mb": 0.81}
    _edge_row = {**_low_row, "rss_attrib_mb": 0.99}
    _floor_row = {**_low_row, "rss_attrib_mb": MIN_RSS_ATTRIB_MB}
    _committed_table = load_budget_table()
    R.check(
        "an attributable-RSS budget below 1.0 MiB is refused while the "
        "committed table passes (P807)",
        len(budget_table_problems({"planted/low": _low_row})) == 1
        and len(budget_table_problems({"planted/edge": _edge_row})) == 1
        and not budget_table_problems({"planted/floor": _floor_row})
        and bool(_committed_table)
        and not budget_table_problems(_committed_table),
        f"0.2 MiB={budget_table_problems({'planted/low': _low_row})!r}, "
        f"0.99 MiB={budget_table_problems({'planted/edge': _edge_row})!r}, "
        f"1.0 MiB={budget_table_problems({'planted/floor': _floor_row})!r}, "
        f"committed={budget_table_problems(_committed_table)!r}",
    )
    _br_row = {"ratio": 69.09, "blas_ratios": {"Haswell": 229.15}}
    _br_tab = {"winter/tariff+cycle": _br_row}
    _br_bad = [
        budget_table_problems({"p": {"ratio": 1.0, "blas_ratios": "Haswell"}}),
        budget_table_problems({"p": {"ratio": 1.0, "blas_ratios": {}}}),
        budget_table_problems({"p": {"ratio": 1.0, "blas_ratios": {"": 1.0}}}),
        budget_table_problems({"p": {"ratio": 1.0, "blas_ratios": {"Haswell": 1.0, "haswell": 2.0}}}),
        budget_table_problems({"p": {"ratio": 1.0, "blas_ratios": {"Haswell": float("nan")}}}),
        budget_table_problems({"p": {"ratio": 1.0, "blas_ratios": {"Haswell": 0.0}}}),
        budget_table_problems({"p": {"ratio": 1.0, "blas_ratios": {"Haswell": True}}}),
    ]
    _br_bool_none = scenario_verdict(
        "p", 1.0, {"p": {"ratio": 1.0, "blas_ratios": {"Haswell": True}}}, blas_arch="Haswell"
    ) is None
    _br_sk_ok = scenario_verdict("winter/tariff+cycle", 148.73, _br_tab, blas_arch="SkylakeX")
    _br_sk_red = scenario_verdict("winter/tariff+cycle", 229.15, _br_tab, blas_arch="SkylakeX")
    _br_hw_ok = scenario_verdict("winter/tariff+cycle", 229.15, _br_tab, blas_arch="Haswell")
    _br_hw_case = scenario_verdict("winter/tariff+cycle", 229.15, _br_tab, blas_arch="haswell")
    _br_hw_red = scenario_verdict(
        "winter/tariff+cycle", 229.15 * SCENARIO_BUDGET_FACTOR + 1.0, _br_tab, blas_arch="Haswell"
    )
    _br_fb_ok = scenario_verdict("winter/tariff+cycle", 148.73, _br_tab, blas_arch="UnknownArch")
    _br_fb_red = scenario_verdict("winter/tariff+cycle", 229.15, _br_tab, blas_arch="UnknownArch")
    R.check(
        "per-row blas_ratios selects Haswell without weakening SkylakeX and "
        "refuses malformed entries",
        all(_br_bad)
        and _br_bool_none
        and _br_sk_ok == (None, None)
        and _br_sk_red is not None and _br_sk_red[0] is not None and "BLAS" not in _br_sk_red[0]
        and _br_hw_ok == (None, None)
        and _br_hw_case == (None, None)
        and _br_hw_red is not None and _br_hw_red[0] is not None and "[BLAS Haswell]" in _br_hw_red[0]
        and _br_fb_ok == (None, None)
        and _br_fb_red is not None and _br_fb_red[0] is not None,
        f"bad={[bool(x) for x in _br_bad]} sk_ok={_br_sk_ok} sk_red={_br_sk_red} "
        f"hw_ok={_br_hw_ok} hw_red={_br_hw_red}",
    )

    # (e3b) a row that drifted from its record is named before it reaches its budget (#5508).
    _dr_table = {"stale": {"ratio": 1.54}, "near": {"ratio": 10.0}, "worse": {"ratio": 2.0}}
    _dr_rows = drifted_rows({"stale": 4.2, "near": 14.1, "worse": 6.0, "unrecorded": 99.0}, _dr_table)
    R.check(
        "a row over the per-merge factor of its record is named, the most drifted first; one under it, or without a record, is not",
        [row.split(" at ")[0] for row in _dr_rows] == ["worse", "stale"] and scenario_verdict("stale", 4.2, _dr_table) == (None, None),
        f"{_dr_rows}",
    )

    # (e4) same-host sweep budget (P845). Each row of _sb_clean is a
    # recorded reading of an unchanged solver: the reference ratio (60.0 where
    # none was recorded), then its same-host pair, this tree and the baseline.
    def _sb(reference, head, base):
        return sweep_budget_verdict(
            reference, {"a": head}, {"a": {"solve_cpu_ms": base}})[0]

    _sb_clean = {
        "#4301 71.98x, B/A 1.003": _sb(71.98, 1003.0, 1000.0),
        "#4349 69.93x against 69.69x": _sb(69.93, 69.93, 69.69),
        "#4850 1.0659x": _sb(60.0, 113.7, 106.7),
        "#4850 1.0508x": _sb(60.0, 115.6, 110.0),
        "#4867 70.4x against 69.6x": _sb(70.4, 70.4, 69.6),
    }
    _sb_slow = _sb(60.0, 1000.0 * SWEEP_SOLVE_CPU_FACTOR * 1.01, 1000.0)
    _sb_fb_ok = sweep_budget_verdict(SWEEP_BUDGET_RATIO, {"a": 1000.0}, {})[0]
    _sb_fb_over = sweep_budget_verdict(71.98, {"a": 1000.0}, {})[0]
    R.check(
        "the same-host sweep check passes the recorded readings of an "
        "unchanged solver, fails a slowdown over the factor, and falls back "
        "to SWEEP_BUDGET_RATIO without a baseline (P845)",
        all(_sb_clean.values()) and not _sb_slow
        and _sb_fb_ok and not _sb_fb_over,
        f"clean={_sb_clean} slow={_sb_slow} "
        f"fb_ok={_sb_fb_ok} fb_over={_sb_fb_over}",
    )
    # ...and what it sees that the median at the same factor does not: the
    # dearest scenarios at 1.99x, re-planned (so not covered) or covered.
    _sb_dear = set(sorted(_SYN, key=lambda l: _SYN[l]["solve_cpu_ms"])[-25:])
    _sb_got = {l: r["solve_cpu_ms"] * (1.99 if l in _sb_dear else 1.0)
               for l, r in _SYN.items()}
    _sb_medians = [
        solve_cpu_median(
            _sb_got, {l: r["evals"] for l, r in _SYN.items()},
            {l: r["simulate"] for l, r in _SYN.items()}, _SYN, covered)[0]
        for covered in ([l for l in _SYN_LABELS if l not in _sb_dear],
                        _SYN_LABELS)
    ]
    _sb_sum = sweep_budget_verdict(60.0, _sb_got, _SYN)
    R.check(
        "the same-host sweep check fails a slowdown confined to the dearest "
        "scenarios, re-planned or not, which the median does not see (P845)",
        not _sb_sum[0]
        and not any(solve_cpu_over_verdict(m) for m in _sb_medians),
        f"sweep: {_sb_sum[2]}; medians {_sb_medians}",
    )

    # (f) the cheaper side, at both ends of its range. #288 and #289 make
    # scenarios cheaper on purpose; this rule is what stops the comparison
    # being quietly re-fitted around them.
    R.check(
        "a figure more than the stale factor cheaper is still caught",
        stale_cheap_verdict(100.0 / (SCENARIO_STALE_FACTOR + 0.5), 100.0)
        and stale_cheap_verdict(4, 4 * SCENARIO_STALE_FACTOR + 4),
        f"{SCENARIO_STALE_FACTOR + 0.5:.1f}x cheaper passed the stale rule",
    )
    R.check(
        "...and one less than the stale factor cheaper is still allowed",
        not stale_cheap_verdict(100.0 / (SCENARIO_STALE_FACTOR - 0.5), 100.0)
        and not stale_cheap_verdict(100.0, 100.0),
        f"{SCENARIO_STALE_FACTOR - 0.5:.1f}x cheaper failed the stale rule",
    )

    # (f2) the memory twin of (f), on both axes the memory pass judges
    # (round-5 D9-08): the ratio channel has had a stale-cheap rule since
    # D9-03; rss and traced had none, so a 3.5x memory improvement left
    # the table stale-high and a regression back to the old peak passed
    # at 1.0x under the 1.5x over-thresholds. Driven on synthetic probe
    # recordings through memory_stale_axes -- the same decision path the
    # memory pass calls -- because the real pass probes in subprocesses
    # after the sweep.
    R.check(
        "a memory peak more than the stale factor cheaper is caught, on "
        "both axes (round-5 D9-08)",
        [
            axis
            for axis, _observed, _recorded in memory_stale_axes(
                100.0 / (SCENARIO_STALE_FACTOR + 0.5),
                100.0 / (SCENARIO_STALE_FACTOR + 0.5),
                100.0,
                100.0,
                100.0 / (SCENARIO_STALE_FACTOR + 0.5),
                100.0,
            )
        ]
        == ["attributable RSS", "traced peak"],
        f"{SCENARIO_STALE_FACTOR + 0.5:.1f}x cheaper passed the memory "
        f"stale rule",
    )
    R.check(
        "...and one less than the stale factor cheaper is still allowed "
        "on the memory axes",
        not list(
            memory_stale_axes(
                100.0 / (SCENARIO_STALE_FACTOR - 0.5),
                100.0 / (SCENARIO_STALE_FACTOR - 0.5),
                100.0,
                100.0,
                100.0 / (SCENARIO_STALE_FACTOR - 0.5),
                100.0,
            )
        ),
        f"{SCENARIO_STALE_FACTOR - 0.5:.1f}x cheaper failed the memory "
        f"stale rule",
    )
    # ...and the floor of the RSS axis's own input, which is the other end
    # (round-1's review): the attributable is a difference of two
    # separately launched probe watermarks, clamped at zero, so a probe at
    # or below the empty probe reads exactly 0.00 MiB -- the arm's
    # blindness below the import peak, not a 3.5x cheaper tree. Judging
    # that floor against a positive record red-zones every recorded value
    # (measured at all six CI probes and one local probe), so the stale
    # rule declines where its input is the clamp. The watermark here IS
    # below its record, so the clamp alone is what declines it.
    R.check(
        "...and an attributable RSS at the instrument's floor reads "
        "nothing: a probe clamped to 0.00 MiB against the empty probe is "
        "the RSS arm's blindness, not a >3.5x cheaper tree, so it fires "
        "nothing against a positive record (round-5 D9-08)",
        not list(memory_stale_axes(0.0, 100.0, 100.0, 100.0, 40.0, 100.0)),
        "a 0.00 MiB attributable reading fired the memory stale rule "
        "against a positive record -- the false red this arm pins",
    )
    # ...and its second end, the one round-1's guard missed: a reading one
    # tick clear of the empty probe is the SAME blindness, because the
    # watermark is rounded to 0.1 MiB and no zero-guard can refuse a
    # positive tick. These are `fast (3.14)` run 35664329700's own numbers
    # for winter/pv+cycle -- attributable 0.50 MiB against a 12.90 MiB
    # record, on a probe whose watermark (95.7) did NOT fall below its own
    # record (82.3), while the traced axis read 3.5 against 3.5 recorded
    # (the independent refutation of "cheaper tree" in the same run). The
    # arm below it is the same attributable with the watermark fallen,
    # which still fires: both ends of the reading's range.
    R.check(
        "...and a tick above that floor is the same blindness, not a "
        "third thing: the CI reading of 0.50 MiB against a 12.90 MiB "
        "record is the platform's import floor, because the probe did not "
        "fall below its own record's 82.3 MiB (round-5 D9-08, round-1 "
        "follow-up)",
        not list(memory_stale_axes(0.5, 3.5, 12.9, 3.5, 95.7, 82.3)),
        "a 0.50 MiB attributable reading fired the memory stale rule "
        "while the same run's watermark sat 13.4 MiB above its record -- "
        "the false red this arm pins",
    )
    R.check(
        "...and the same attributable with a fallen watermark DOES fire, "
        "which is what keeps this a check: a scenario whose own RSS fell "
        "lowers the probe watermark with it",
        [
            axis
            for axis, _observed, _recorded in memory_stale_axes(
                3.5, 3.5, 12.9, 12.0, 79.0, 82.3
            )
        ]
        == ["attributable RSS"],
        "a 3.7x cheaper attributable with a 3.3 MiB lower watermark did "
        "not fire the attributable stale arm",
    )
    R.check(
        "...and a regression back to a stale record passes the over side, "
        "which is why the stale rule has to fire while the tree is cheap",
        not list(memory_stale_axes(100.0, 100.0, 100.0, 100.0, 50.0, 100.0))
        and 100.0 <= rss_attrib_fail_threshold(100.0 * SCENARIO_STALE_FACTOR)
        and 100.0 <= traced_fail_threshold(100.0 * SCENARIO_STALE_FACTOR),
        "a probe back at a record that is stale-high was caught by the "
        "over side, or the at-record null fired the stale rule",
    )

    # (g) the instrument itself, end to end: the hook has to reach the
    # solver and the count has to move with the work. A counter that
    # reports a plausible constant is the failure this file exists to
    # refuse.
    _probe = dict(sweep_combinations()[0])
    _probe_label = _probe.pop("label")
    _plain = build_case(**_probe)
    # ``.get`` with a zero default, not ``[...]``: on a tree without the
    # simulate channel the checks below fail BY NAME with the zero in
    # their detail instead of the run dying in a KeyError (#1229's own
    # failing-first shape).
    _plain_sim = int(_plain.get("solver_simulate_steps", 0))
    _orig_optimize = optimizer_module.HeatPumpOptimizer.optimize

    def _twice(self, *a, **k):
        _orig_optimize(self, *a, **k)
        return _orig_optimize(self, *a, **k)

    optimizer_module.HeatPumpOptimizer.optimize = _twice
    try:
        _doubled = build_case(**_probe)
    finally:
        optimizer_module.HeatPumpOptimizer.optimize = _orig_optimize
    R.check(
        "the solver-work counter sees a real solve, and doubles with it",
        _plain["solver_evals"] > 0
        and 1.9 <= _doubled["solver_evals"] / _plain["solver_evals"] <= 2.1,
        f"{_plain['solver_evals']} evaluations plain, "
        f"{_doubled['solver_evals']} with optimize() run twice",
    )
    # ...and the second channel of the same instrument (#1229), on the
    # regression that motivated it: running the batched finite-difference
    # gradient a second time gives the SAME answer -- same plan, same
    # evaluation count, measured at 1.0000x in round-5 D9-01 -- while
    # doing twice the simulation work. That asymmetry is the whole point
    # of the channel, and it is executed here rather than argued.
    _orig_batch = optimizer_module._batch_fd_gradient

    def _batch_twice(*a, **k):
        _orig_batch(*a, **k)
        return _orig_batch(*a, **k)

    optimizer_module._batch_fd_gradient = _batch_twice
    try:
        _costly = build_case(**_probe)
    finally:
        optimizer_module._batch_fd_gradient = _orig_batch
    _costly_sim = int(_costly.get("solver_simulate_steps", 0))
    _doubled_sim = int(_doubled.get("solver_simulate_steps", 0))
    R.check(
        "the simulate-work meter sees a real solve, and doubles on the "
        "cost-only arm the evaluation count is blind to (#1229)",
        _plain_sim > 0
        and _costly["solver_evals"] == _plain["solver_evals"]
        and _costly_sim / _plain_sim >= 1.5,
        f"{_plain['solver_evals']} evaluations and {_plain_sim} simulate "
        f"step-equivalents plain; {_costly['solver_evals']} evaluations and "
        f"{_costly_sim} simulate step-equivalents with the batched "
        f"gradient run twice",
    )
    # (g2) what the descent's softened capacity threshold costs or saves in the
    # committed solve (R11-HOTFIX-SOLVE-COST). It is printed and not judged. Over
    # 160 random houses the softplus took 4.4 % MORE evaluations than the hard
    # hinge, so no saving is claimed for it. Both arms run here, on this
    # process's BLAS kernel. _mts_pin_descent_topk (guard_pins) holds the
    # descent's smooth top-k itself.
    _hinge = next(
        dict(c) for c in sweep_combinations()
        if c["label"] == "shoulder/tariff+pv+cycle")
    _hinge.pop("label")
    _soft = build_case(**_hinge)["solver_evals"]
    _orig_hinge_kw = getattr(optimizer_module, "DESCENT_HINGE_KW", None)
    optimizer_module.DESCENT_HINGE_KW = None
    try:
        _hard = build_case(**_hinge)["solver_evals"]
    finally:
        optimizer_module.DESCENT_HINGE_KW = _orig_hinge_kw
    print(f"  shoulder/tariff+pv+cycle committed solve: {_soft} evaluations softplus, "
          f"{_hard} hard hinge (not judged)")
    R.check(
        "...and the hook is restored, so nothing downstream is left wrapped",
        all(
            getattr(SolverWork, attr, None) is seam
            for attr, seam in (
                ("_wrapped", optimizer_module._scoped_minimize),
                ("_step_wrapped", ThermalModel.simulate_step),
                ("_batch_wrapped", ThermalModel.simulate_trajectory_batch),
                ("_dhw_step_wrapped", ThermalModel.simulate_dhw_step),
            )
        ),
        "SolverWork left a seam it hooks replaced (getattr default None: a "
        "tree without the simulate seams fails by name here, #1229)",
    )
    # The seam-coverage cut (round-6 D9-02 / #1411): the simulate-work
    # meter's hooked set must be a derived cut of ThermalModel's simulation
    # call graph -- every leaf primitive metered, or reached only through
    # metered callers. Both halves are derived, not carried: the surface
    # from the model's own source, the metered set from SolverWork's class
    # body. A seam the model gains without a meter here fails by name, and
    # a seam re-wired to bypass a meter fails the same way -- the blindness
    # #1411 closes.
    _cut_leaves, _cut_metered, _cut_uncovered = metered_seam_cut()
    R.check(
        "the simulation surface is non-empty -- the source scan found the "
        "model's state-advancing methods to cut over",
        bool(_cut_leaves),
        "the source scan found no simulate entry points on ThermalModel; "
        "a rename that erases the surface must fail, not pass on nothing",
    )
    R.check(
        "every call-graph leaf of the simulation surface is metered, or "
        "reached only through metered seams (round-6 D9-02)",
        not _cut_uncovered,
        "unmetered leaf seams: " + ", ".join(sorted(_cut_uncovered))
        + " (metered: " + ", ".join(sorted(_cut_metered)) + ")",
    )
    R.check(
        "...and dropping a metered seam from the hook set moves its leaves "
        "to uncovered (green is not unconditional)",
        bool(metered_seam_cut(metered=_cut_metered - {"simulate_step"})[2]),
        "dropping simulate_step from the metered set left every leaf "
        "covered -- the cut would pass on an emptied hook",
    )
    R.check(
        "...and a leaf primitive added to the model is reported even with "
        "the DHW seam metered (it is a closure, not one seam)",
        "simulate_future_primitive"
        in metered_seam_cut(extra_leaf="simulate_future_primitive")[2],
        "an injected simulate_future_primitive leaf was not reported "
        "uncovered",
    )
    # ...and the loop closes on REAL solves, through the same function the
    # sweep calls: the plain run is the baseline, the doubled run is the
    # tree, both solved in this process a second apart. Cases (a)-(f) are
    # the statistic's properties; this one is the finding, and it is also
    # the whole shape of #387 executed rather than argued -- two computed
    # captures, no recorded number anywhere in it.
    _plain_kernel = float(_plain.get("solver_kernel_ms", 0.0))
    _real_base = {
        _probe_label: {
            "evals": int(_plain["solver_evals"]),
            "simulate": _plain_sim,
            "objective": float(_plain["result"].objective_value),
            "kernel_ms": _plain_kernel,
        }
    }
    _real_null = work_drift_compare(
        {_probe_label: int(_plain["solver_evals"])},
        {_probe_label: _plain_sim},
        {_probe_label: float(_plain["result"].objective_value)},
        {_probe_label: _plain_kernel},
        _real_base,
    )
    _real_2x = work_drift_compare(
        {_probe_label: int(_doubled["solver_evals"])},
        {_probe_label: _doubled_sim},
        {_probe_label: float(_doubled["result"].objective_value)},
        {_probe_label: float(_doubled.get("solver_kernel_ms", 0.0))},
        _real_base,
    )
    R.check(
        "a real 2x on one scenario reaches the rule the sweep applies, and "
        "an unchanged one does not",
        not _real_null.over
        and _real_null.covered == [_probe_label]
        and [f.split()[0] for f in _real_2x.over] == [_probe_label],
        f"{_probe_label}: plain {_plain['solver_evals']}, doubled "
        f"{_doubled['solver_evals']}, factor {SCENARIO_WORK_FACTOR:.2f}; "
        f"null fired {_real_null.over}, doubled fired {_real_2x.over}",
    )
    # ...and the rule-level arm for the channel the evaluation count is
    # blind to (#1229): the cost-only tree's REAL counts through the same
    # work_drift_compare the sweep calls, beside the same-tree null.
    _cost_only_rule = work_drift_compare(
        {_probe_label: int(_costly["solver_evals"])},
        {_probe_label: _costly_sim},
        {_probe_label: float(_costly["result"].objective_value)},
        {_probe_label: float(_costly.get("solver_kernel_ms", 0.0))},
        _real_base,
    )
    R.check(
        "the cost-only arm reaches the rule the sweep applies, and an "
        "unchanged solve does not (#1229)",
        not _real_null.sim_over
        and _real_null.covered == [_probe_label]
        and [f.split()[0] for f in _cost_only_rule.sim_over] == [_probe_label]
        and not _cost_only_rule.over,
        f"{_probe_label}: {_plain_sim} simulate step-equivalents plain, "
        f"{_costly_sim} with the batched gradient run twice, factor "
        f"{SCENARIO_WORK_FACTOR:.2f}; null fired {_real_null.sim_over}, "
        f"cost-only fired {_cost_only_rule.sim_over}",
    )
    # ...and the per-call-cost arm for the channel both counts are blind
    # to (round-5 D9-07): every call of both kernel seams costs twice its
    # own CPU, through the same class attributes SolverWork hooks. The
    # counts see one call each, the plan does not move, and only the
    # kernel's own seconds double -- which the whole solve's CPU carries
    # at just 1.49-1.54x. Medians over interleaved rounds, beside an
    # independent plain null (per_call_cost_rounds says why both).
    _saved_seam_batch = SolverWork._batch_wrapped
    _saved_seam_step = SolverWork._step_wrapped
    _kbase_ms, _kslow_ms, _knull_ms, _slower, _knull = per_call_cost_rounds(
        _probe
    )
    _kbase = {_probe_label: dict(_real_base[_probe_label], kernel_ms=_kbase_ms)}

    def _kernel_rule(run, kernel_ms):
        return work_drift_compare(
            {_probe_label: int(run["solver_evals"])},
            {_probe_label: int(run.get("solver_simulate_steps", 0))},
            {_probe_label: float(run["result"].objective_value)},
            {_probe_label: kernel_ms},
            _kbase,
        )

    _slower_rule = _kernel_rule(_slower, _kslow_ms)
    _knull_rule = _kernel_rule(_knull, _knull_ms)
    R.check(
        "the per-call-cost arm reaches the rule the sweep applies, with "
        "both count channels flat, and an unchanged solve does not "
        "(round-5 D9-07)",
        not _knull_rule.cost_over
        and _knull_rule.covered == [_probe_label]
        and [f.split()[0] for f in _slower_rule.cost_over] == [_probe_label]
        and not _slower_rule.over
        and not _slower_rule.sim_over,
        f"{_probe_label}, median of {KERNEL_ARM_ROUNDS} interleaved rounds: "
        f"{_kbase_ms:.0f} ms of kernel CPU plain, {_knull_ms:.0f} ms plain "
        f"again (x{_knull_ms / max(_kbase_ms, 1e-9):.2f}), {_kslow_ms:.0f} "
        f"ms with every seam call's CPU doubled "
        f"(x{_kslow_ms / max(_kbase_ms, 1e-9):.2f}); evaluations "
        f"{_plain['solver_evals']} vs {_slower['solver_evals']}, simulate "
        f"{_plain_sim} vs {_slower.get('solver_simulate_steps', 0)}; factor "
        f"{SCENARIO_KERNEL_FACTOR:.2f}; null fired "
        f"{_knull_rule.cost_over}, per-call-cost fired "
        f"{_slower_rule.cost_over}",
    )
    # ...and the sweep's doubt band end to end, through the function the
    # sweep calls: a real per-call regression whose single reading landed
    # in the band (1.6x, below the factor) is re-solved on both trees --
    # the baseline in a re-created worktree of WORK_DRIFT_REF, this tree
    # with every seam call's CPU tripled -- and confirmed on the medians.
    # Tripled, not doubled: this pins the re-solve's WIRING, and a 2x
    # rides the 1.11x margin whose miss rate under load is
    # dev/audit/harnesses/d907_kernel_band.py's to measure, not a gate's.
    # The second reading, 2.13x, is OVER the factor -- the nightly null's
    # reading (#1947) -- and pins that the over-factor re-route takes the
    # same real re-solve and still confirms a genuinely slower kernel on
    # the medians.
    _doubler = cpu_scaler(3.0)
    SolverWork._batch_wrapped = _doubler(_saved_seam_batch)
    SolverWork._step_wrapped = _doubler(_saved_seam_step)
    try:
        _band_drift, _band_ok, _band_note = judge_work(
            {_probe_label: int(_slower["solver_evals"])},
            {_probe_label: int(_slower.get("solver_simulate_steps", 0))},
            {_probe_label: float(_slower["result"].objective_value)},
            {_probe_label: _kbase_ms * 1.6},
            _kbase, repository_root(), WORK_DRIFT_REF,
            {_probe_label: _probe},
        )
        _over_drift, _over_ok, _over_note = judge_work(
            {_probe_label: int(_slower["solver_evals"])},
            {_probe_label: int(_slower.get("solver_simulate_steps", 0))},
            {_probe_label: float(_slower["result"].objective_value)},
            {_probe_label: _kbase_ms * 2.13},
            _kbase, repository_root(), WORK_DRIFT_REF,
            {_probe_label: _probe},
        )
    finally:
        SolverWork._batch_wrapped = _saved_seam_batch
        SolverWork._step_wrapped = _saved_seam_step
        ThermalModel.simulate_trajectory_batch = _saved_seam_batch
        ThermalModel.simulate_step = _saved_seam_step
    R.check(
        "a real per-call regression read once inside the kernel doubt band "
        "is re-solved on both trees and confirmed by the rule the sweep "
        "applies (round-5 D9-07)",
        _band_ok
        and [f.split()[0] for f in _band_drift.cost_over] == [_probe_label],
        f"{_band_note}; per-call-cost fired {_band_drift.cost_over}",
    )
    R.check(
        "...and one whose single reading is over the factor -- the "
        "nightly null's 2.13x (#1947) -- takes the same real re-solve "
        "and is confirmed on the medians, not waved through",
        _over_ok
        and [f.split()[0] for f in _over_drift.cost_over] == [_probe_label],
        f"{_over_note}; per-call-cost fired {_over_drift.cost_over}",
    )
    # ...and the hot-water kernel (D9-s3-74): the same arm on a house with hot
    # water, judged by the same rule with the hot-water seconds handed in.
    _by_label = {c["label"]: {k: v for k, v in c.items() if k != "label"} for c in sweep_combinations()}
    _wet_label = "summer/1z/dhw"
    _wbase_ms, _wslow_ms, _wnull_ms, _wslow, _wnull = per_call_cost_rounds(
        _by_label[_wet_label], seams=("_dhw_step_wrapped",), channel=lambda run: run["solver_dhw"][1])
    _wrow = {
        "evals": int(_wnull["solver_evals"]), "simulate": int(_wnull["solver_simulate_steps"]),
        "objective": float(_wnull["result"].objective_value),
        "kernel_ms": float(_wnull["solver_kernel_ms"]), "dhw_kernel_ms": _wbase_ms, "dhw_steps": _wnull["solver_dhw"][0],
    }

    def _wet_rule(run, dhw_ms):
        # The space kernel held at the baseline's, so that only the hot-water part moves.
        return work_drift_compare(
            {_wet_label: int(run["solver_evals"])}, {_wet_label: int(run["solver_simulate_steps"])},
            {_wet_label: float(run["result"].objective_value)}, {_wet_label: _wrow["kernel_ms"] - _wbase_ms + dhw_ms},
            {_wet_label: _wrow}, observed_dhw={_wet_label: (run["solver_dhw"][0], dhw_ms)},
        ).cost_over

    R.check(
        "a hot-water kernel twice as dear per call fires, and the unchanged one does "
        "not (D9-s3-74)",
        len(_wet_rule(_wslow, _wslow_ms)) == 1 and not _wet_rule(_wnull, _wnull_ms),
        f"{_wet_label}: {_wbase_ms:.1f} ms of hot-water kernel plain, {_wnull_ms:.1f} ms plain again, "
        f"{_wslow_ms:.1f} ms doubled, of {_wrow['kernel_ms']:.1f} ms in both kernels",
    )

    # A solver that does less is never slower for it. A tenth of the evaluations
    # at half the CPU, as one start instead of several reads on a summer day,
    # with the hot-water kernel untouched; and twice the hot-water steps, which
    # the many thousand space steps beside them would hide.
    _less = {"evals": 10, "simulate": 1000, "objective": 1.0, "kernel_ms": 30.0, "dhw_steps": 300, "dhw_kernel_ms": 20.0}
    _more = {**_less, "evals": 100, "simulate": 10000, "kernel_ms": 60.0}

    def _fired(here, base, apart=True):
        columns = [{"x": here[key]} for key in ("evals", "simulate", "objective", "kernel_ms")]
        judged = work_drift_compare(
            *columns, {"x": base}, observed_dhw={"x": (here["dhw_steps"], here["dhw_kernel_ms"])} if apart else None)
        return len(judged.sim_over), len(judged.cost_over)

    _wet_2x = {**_more, "kernel_ms": 80.0, "dhw_kernel_ms": 40.0}
    R.check(
        "...a third of the kernel time made twice as dear fires apart, and the sum of "
        "both kernels does not see it (D9-s3-74)",
        _fired(_wet_2x, _more) == (0, 1) and _fired(_wet_2x, _more, apart=False) == (0, 0),
        f"apart {_fired(_wet_2x, _more)}, in the sum {_fired(_wet_2x, _more, apart=False)}",
    )

    R.check(
        "a solver that drops evaluations and gets cheaper fires no cost verdict, and "
        "twice the hot-water steps fire the work one",
        solve_cpu_ratios({"x": 50.0}, {"x": 10}, {"x": 1000}, {"x": {**_more, "solve_cpu_ms": 100.0}}, ["x"]) == {"x": 0.5}
        and _fired(_less, _more) == (0, 0)
        and calls_over_verdict({"a.py": 500}, {"a.py": 1000}, vouched_work(10, 100, 1000, 10000)) is None
        and _fired({**_more, "dhw_steps": 600, "dhw_kernel_ms": 40.0}, _more) == (1, 0),
        f"less work {_fired(_less, _more)}, twice the hot-water steps "
        f"{_fired({**_more, 'dhw_steps': 600, 'dhw_kernel_ms': 40.0}, _more)}",
    )

    # The solve's time per kind and per scenario, on the sweep's own kinds and
    # the recorded costs: some scenarios ``factor`` times as dear, the rest as
    # recorded. ``again`` is what the second look reads for a slow one.
    _sweep_kinds = {label: solve_kinds(*built) for label, built in built_plants(sweep_combinations()).items()}
    _cost = {label: float(entry["ratio"]) for label, entry in load_budget_table().items() if label in _sweep_kinds}

    def _of(kind):
        # The recorded rows alone: a new scenario reaches --record-budgets below.
        return sorted((lb for lb in _cost if kind in _sweep_kinds[lb]), key=_cost.__getitem__)

    def _slow_kinds_of(slow, factor, again=None, drop=()):
        base = {label: {"solve_cpu_ms": ms} for label, ms in _cost.items() if label not in drop}
        here = {label: ms * (factor if label in slow else 1.0) for label, ms in _cost.items()}
        times, unread, _ = judge_kind_time(
            here, base, _sweep_kinds, lambda labels: (again and dict.fromkeys(labels, (again, 1.0)), "stub"))
        return [kind for kind, (ratio, _) in times.items() if solve_cpu_over_verdict(ratio)], unread

    _taxed, _tanked = _of("a power tariff"), _of("two zones, a tank")
    _sum_2x = sum(_cost[lb] * (2 if lb in _taxed else 1) for lb in _cost) / sum(_cost.values())
    R.check(
        "twice the solve CPU on every scenario with a power tariff fires for that "
        "kind of day, where the sweep's sum does not (D9-s3-02)",
        "a power tariff" in _slow_kinds_of(_taxed, 2.0)[0] and not solve_cpu_over_verdict(_sum_2x),
        f"{_slow_kinds_of(_taxed, 2.0)[0]}, the sweep's sum {_sum_2x:.2f}x",
    )
    _every_house = sorted({_sweep_kinds[lb][0] for lb in _cost})
    R.check(
        "1.79x the work at 1.40x the cost of each, both under their factors, fires for "
        "every kind of house it can fall on (D9-s3-76)",
        all(kind in _slow_kinds_of(_of(kind), 1.79 * 1.40)[0] for kind in _every_house),
        repr({kind: _slow_kinds_of(_of(kind), 1.79 * 1.40)[0] for kind in _every_house}),
    )
    R.check(
        "a dearer heating day fires for its kind beside a cheap day left as it was; an "
        "unchanged sweep and a dearer cheap day pass, a second look clears a reading, "
        "and a kind the baseline never solved is named",
        _slow_kinds_of(_tanked[1:], 2.9) == (["two zones, a tank"], [])
        and _slow_kinds_of([], 1.0) == _slow_kinds_of(_tanked[:1], 2.9) == ([], [])
        and _slow_kinds_of(_tanked, 2.9, again=1.0) == ([], [])
        and _slow_kinds_of(_tanked, 2.9, drop=_tanked) == ([], ["two zones, a tank"]),
        f"{_tanked}: {_slow_kinds_of(_tanked[1:], 2.9)}, {_slow_kinds_of(_tanked[:1], 2.9)}",
    )

    def _slow_ones(slow, again=lambda reading: reading):
        ratios = {label: 2.0 if label in slow else 1.0 for label in _sweep_kinds}
        lines, _ = judge_solve_cpu(ratios, lambda labels: (again({lb: ratios[lb] for lb in labels}), "stub"))
        return [line.split(":")[0] for line in lines]

    R.check(
        "twice the solve CPU on one scenario fires for that scenario (D9-s3-71)",
        _slow_ones(["shoulder/pv"]) == ["shoulder/pv"], repr(_slow_ones(["shoulder/pv"])),
    )
    R.check(
        "...a reading the second look does not confirm fires nothing, one that "
        "could not be taken again stands, and an unchanged sweep is not re-solved",
        _slow_ones(_taxed, lambda reading: dict.fromkeys(reading, 1.1)) == []
        and _slow_ones(_taxed, lambda reading: None) == sorted(_taxed)
        and _slow_ones([], lambda reading: 1 / 0) == [],
        "the second look decides only what it measured",
    )
    # The sweep takes minutes to show that a verdict lost its result; the source
    # shows it here, as it does for the coverage floors above.
    _source = ast.parse(open(__file__, encoding="utf-8").read())
    _set = {ast.unparse(n.targets[0]): ast.unparse(n.value) for n in ast.walk(_source) if isinstance(n, ast.Assign)}
    _graded = {ast.unparse(n.args[1]) for n in ast.walk(_source)
               if isinstance(n, ast.Call) and getattr(n.func, "id", "") == "timing_check" and len(n.args) > 1}
    R.check(
        "the sweep fails on what judge_solve_cpu and judge_kind_time return, over the factor",
        {"not _slow_solves", "not _slow_kinds"} <= _graded
        and _set.get("(_slow_solves, _cpu_note)", "").startswith("judge_solve_cpu(")
        and _set.get("(_kind_times, _unread_kinds, _kind_note)", "").startswith("judge_kind_time(")
        and _set.get("_slow_kinds", "").endswith("in _kind_times.items() if solve_cpu_over_verdict(ratio)]"),
        f"graded {sorted(_graded)}; _slow_kinds = {_set.get('_slow_kinds')}",
    )
    *_again_rows, _again_note = second_look(repository_root(), WORK_DRIFT_REF, [_probe_label], rounds=1)
    _again_ratios = second_ratios(*_again_rows)
    R.check(
        "the second look solves a named scenario on both trees",
        _again_ratios is not None and list(_again_ratios) == [_probe_label] and _again_ratios[_probe_label] > 0.0,
        _again_note,
    )
    R.check(
        "every shape of solve the setup matrix hands over is a kind of house of its own",
        len({_sweep_kinds[label][0] for label in _by_label for shape in SOLVE_SHAPES if f"/{shape}/" in label}) == len(SOLVE_SHAPES),
        repr({label: kinds[0] for label, kinds in _sweep_kinds.items()}),
    )
    # The quick solve is one descent from the plan in hand: on a day whose full
    # solve ranks several starts it takes fewer evaluations than the next
    # cycle's solve from the same plan.
    _full = build_case(**_by_label["winter/2z/space"])
    _next, _fast = (solve_again(sys.modules[__name__], _full, quick=q) for q in (False, True))
    R.check(
        "a quick solve descends from fewer starts than the next cycle's, and leaves the solver as it was",
        0 < _fast["solver_calls"] < _next["solver_calls"]
        and optimizer_module._multi_start_minimize.__name__ == "_multi_start_minimize",
        f"{_fast['solver_calls']} descents and {_fast['solver_evals']} evaluations against "
        f"{_next['solver_calls']} and {_next['solver_evals']}",
    )

    # ===========================================================================
    # The sweep
    # ===========================================================================
    R.section("Combination sweep")

    combinations = sweep_combinations()
    record_mode = "--record-budgets" in sys.argv
    _kinds = {label: solve_kinds(*built) for label, built in built_plants(combinations).items()}
    _quick = quick_population(_kinds, load_budget_table())

    if "--record-memory" in sys.argv:
        # Memory-only recording (#949): no sweep, no solver-work baseline,
        # no economics -- just the probes and the empty baseline, exiting
        # before anything timed starts.
        record_memory_table(combinations)
        sys.exit(0)

    # THE BASELINE HALF OF THE SOLVER-WORK COMPARISON (#387), captured
    # before this tree solves anything so that a broken ref or an
    # unbuildable worktree is reported in seconds rather than after the
    # sweep. It costs the sweep's solve time again, and that is the price
    # of the shape: tests/env_drift.py pays exactly this for exactly this
    # reason -- solver floats do not travel between BLAS builds, so a
    # comparison against numbers recorded on another machine is a
    # comparison against the machine. The fingerprint table this replaces
    # made main red on two of the four full-scope pushes that followed it.
    baseline_work: dict = {}
    baseline_quick: dict = {}
    if record_mode:
        baseline_note = "skipped: --record-budgets has nothing to compare"
        print(f"  solver-work baseline: {baseline_note}")
    else:
        # Announced BEFORE it starts. The capture is a whole sweep of
        # solves, so it is minutes of silence otherwise, and a gate that
        # goes quiet for that long is indistinguishable from a hung one.
        print(
            f"  solver-work baseline: solving {len(combinations)} scenarios "
            f"from {WORK_DRIFT_REF} in a pristine worktree, to compare "
            f"computed against computed (#387); this is the sweep's cost "
            f"again"
        )
        _baseline_started = time.perf_counter()
        baseline_work, baseline_note = capture_baseline_work(
            repository_root(), WORK_DRIFT_REF, quick=_quick
        )
        _baseline_s = time.perf_counter() - _baseline_started
        if baseline_work is None:
            baseline_work = {}
            print(f"  solver-work baseline: NONE -- {baseline_note}")
        else:
            print(
                f"  solver-work baseline: {baseline_note}, captured in "
                f"{_baseline_s:.0f} s on this machine"
            )
            # The quick rows apart: printed, never graded (QUICK).
            baseline_quick = {lb: baseline_work.pop(lb) for lb in list(baseline_work) if lb.endswith(QUICK)}
            if len(baseline_work) != len(_kinds):
                print(
                    f"    NOTE: the baseline solved {len(baseline_work)} "
                    f"scenarios and this tree runs {len(_kinds)}; the "
                    f"difference is named scenario by scenario below"
                )

    failures = 0
    comfort_failures: list[str] = []
    worst_dhw = 0.0
    slow: list[str] = []
    pathological: list[str] = []
    ratios: list[tuple[float, str, float, float]] = []
    sweep_reference_ms = 0.0
    sweep_solve_ms = 0.0
    sweep_solve_thread_ms = 0.0

    if _RETIRED_BUDGET is not None:
        print(
            f"  NOTE: STRESS_SOLVE_BUDGET_MS={_RETIRED_BUDGET} is set but no longer\n"
            "        decides anything. An absolute budget cannot separate a slower\n"
            "        solver from a busier machine, which is the only question this\n"
            "        guard exists to answer, so the check is now relative to a\n"
            "        reference solve timed on this machine beside every scenario.\n"
            "        Tune it with STRESS_SOLVE_RATIO (multiple of the reference)\n"
            "        and STRESS_SOLVE_CEILING_MS (the pathological backstop)."
        )

    calibration = Calibration(CALIBRATION_WINDOW)
    calibration.warm_up()
    print(
        f"  solve-time guard: reference solve {calibration.unit_ms:.1f} ms of CPU "
        f"on this machine, budget {live_solve_budget_ratio():.0f}x that per scenario "
        f"(= {calibration.budget_ms() / 1000.0:.1f} s of CPU), sweep budget "
        f"{SWEEP_BUDGET_RATIO:.0f}x, absolute wall ceiling {SOLVE_CEILING_MS:.0f} ms"
    )

    # D9-03: each scenario is ALSO judged against its own recorded work
    # ratio (tests/stress_budgets.json). The global budget above has to
    # clear the dearest scenario, so alone it let the cheapest one regress
    # by three orders of magnitude; the per-scenario table closes that. In
    # record mode the sweep's measurements become the new table instead of
    # being judged.
    budget_table = load_budget_table()
    unrecorded: list[str] = []
    stale_cheap: list[str] = []
    row_ratios: dict[str, float] = {}
    # (label, ratio, message) for every over-budget reading; the messages
    # that stand are decided after the loop by budget_remeasure_verdicts
    # (#1947): one solve's ratio is one reading of the machine, and the
    # median of BUDGET_REMEASURE_ROUNDS re-solves decides.
    over_budget_rows: list[tuple[str, float, str]] = []
    over_budget: list[str] = []
    new_table: dict[str, dict] = {}
    observed_evals: dict[str, int] = {}
    observed_simulate: dict[str, int] = {}
    observed_kernel: dict[str, float] = {}
    observed_dhw: dict[str, tuple[int, float]] = {}
    observed_objective: dict[str, float] = {}
    observed_solve_cpu: dict[str, float] = {}
    if not record_mode and not budget_table:
        print(
            "  NOTE: no budget table found; run `stress.py --record-budgets`\n"
            "        on a clean tree to give every scenario its own budget."
        )
    # The loop below pops "label" out of each combo; the memory pass re-runs
    # a subset by label afterwards and needs the build arguments intact.
    combos_by_label = {
        c["label"]: {k: v for k, v in c.items() if k != "label"}
        for c in combinations
    }

    # Three sweep combinations are re-solved verbatim by the economics
    # section below. The sweep's own run is kept for them -- three
    # dictionaries against the 245 reference units the three solves cost --
    # and `case()` hands it back when economics asks. Every other run is
    # dropped as before, so the sweep's memory profile is unchanged.
    # The sweep must NOT go through `case()` wholesale: it would retain all
    # fifty-one runs to save nothing, since no sweep combination repeats.
    REUSED_BY_ECONOMICS = ("winter/2z/dhw", "winter/tariff", "winter/1z/dhw")

    quick_ms: dict[str, float] = {}
    _reached: set[int] = set()
    for combo in combinations:
        label = combo.pop("label")
        # Time the reference immediately before the solve it will judge, so the
        # ruler and the thing being measured see the same machine.
        sample_ms = calibration.sample()
        unit_ms = max(calibration.unit_ms, 1e-6)
        budget_ms = live_solve_budget_ratio() * unit_ms
        with lines_reached(optimizer_module.__file__, _seams) as _hit:
            run = build_case(**combo)
        _reached |= _hit
        if label in _quick and not record_mode:
            # The quick solve, read beside the full one it follows.
            quick_ms[label] = solve_again(sys.modules[__name__], run, quick=True)["solve_cpu_ms"]
        if label in REUSED_BY_ECONOMICS:
            _case_cache[case_key(combo)] = run
        solve_ms = float(run["solve_cpu_ms"])          # CPU: the load-free clock
        wall_ms = float(run["result"].solve_time_ms)   # wall: for the ceiling only
        ratio = solve_ms / unit_ms
        ratios.append((ratio, label, solve_ms, unit_ms))
        # The machine-independent channel (#346). The count is what the
        # iterate path did; the CPU above is what this core charged for it.
        evals = int(run["solver_evals"])
        observed_evals[label] = evals
        # The kernel half of the same instrument (#1229): step-equivalents
        # the simulate channels actually ran. ``.get`` with a zero default
        # for the failing-first reason spelled out at the probe section.
        observed_simulate[label] = int(run.get("solver_simulate_steps", 0))
        # ...and the seams' own CPU seconds (round-5 D9-07): the channel
        # that moves when neither count does, ``.get`` for the same
        # failing-first reason.
        observed_kernel[label] = float(run.get("solver_kernel_ms", 0.0))
        observed_dhw[label] = run["solver_dhw"]
        # NaN when the solve failed, which same_basin() reads as "cannot
        # tell" rather than as agreement.
        observed_objective[label] = float(run["result"].objective_value)
        observed_solve_cpu[label] = solve_ms
        sweep_reference_ms += sample_ms
        sweep_solve_ms += solve_ms
        sweep_solve_thread_ms += float(run["solve_thread_ms"])
        if record_mode:
            # A ratio, and no fingerprint. The recorded evaluation count and
            # objective this used to write were removed in #387: both are
            # recorded SOLVER FLOAT OUTCOMES, which tests/env_drift.py
            # exists because they do not travel between BLAS builds, and
            # judging a runner's solve against them made main red on half
            # its merges. The work comparison captures its own baseline in
            # this environment instead (capture_baseline_work).
            new_table[label] = {"ratio": round(ratio, 2)}
        else:
            row_ratios[label] = ratio
            verdict = scenario_verdict(label, ratio, budget_table)
            if verdict is None:
                unrecorded.append(label)
            else:
                over, stale = verdict
                if over:
                    over_budget_rows.append((label, ratio, over))
                if stale:
                    stale_cheap.append(stale)
        if solve_ms > budget_ms:
            slow.append(
                f"{label} used {solve_ms:.0f} ms of CPU = {ratio:.0f}x the "
                f"{unit_ms:.1f} ms reference measured beside it "
                f"(budget {live_solve_budget_ratio():.0f}x)"
            )
        if wall_ms > SOLVE_CEILING_MS:
            pathological.append(f"{label} took {wall_ms:.0f} ms of wall clock")
        problems = check_invariants(label, run)
        violation = comfort_violation(run)
        shortfall = dhw_shortfall(run)
        worst_dhw = max(worst_dhw, shortfall)
        if violation > COMFORT_TOLERANCE_DEGREE_HOURS:
            achievable = best_possible_violation(run)
            if violation > achievable + COMFORT_TOLERANCE_DEGREE_HOURS:
                comfort_failures.append(
                    f"{label}: {violation:.2f} vs {achievable:.2f} achievable"
                )

        # The comfort floor is a soft constraint, so a small breach is by design.
        # A large one means the penalty is not doing its job -- unless the pump
        # physically cannot hold the house, in which case no plan can, and the
        # honest comparison is against what running flat out would achieve.
        if violation > COMFORT_TOLERANCE_DEGREE_HOURS:
            achievable = best_possible_violation(run)
            if violation > achievable + COMFORT_TOLERANCE_DEGREE_HOURS:
                problems.append(
                    f"{violation:.2f} degree-hours below the comfort floor, "
                    f"against {achievable:.2f} achievable at full power"
                )
        if shortfall > 2.0:
            problems.append(f"hot water {shortfall:.1f} °C short inside a demand window")

        if problems:
            failures += 1
            print(f"  FAIL {label}")
            for p in problems:
                print(f"         {p}")

    R.check(
        f"all {len(combinations)} combinations satisfy the invariants",
        failures == 0,
        f"{failures} failed",
    )
    R.check(
        "the comfort floor is never breached beyond what physics forces",
        not comfort_failures,
        "; ".join(comfort_failures),
    )
    R.check(
        "hot water is available when promised",
        worst_dhw <= 2.0,
        f"worst shortfall {worst_dhw:.1f} °C",
    )
    _unswept = unswept_seams(_seams, _reached)
    R.check(
        "every solve call inside the solver ran in some scenario, or is exempt by "
        "name (D9-s3-01, D9-s3-73)",
        not _unswept,
        f"never ran: {'; '.join(_unswept)} -- a solve no scenario reaches can get "
        "slower in any amount and no channel here moves",
    )
    # The guard can only mean something if the ruler was actually measured. A
    # calibration that silently produced nothing would turn the check below into
    # one more test that cannot fail, which is a failure mode this suite has
    # shipped five times already.
    R.check(
        "the solve-time guard calibrated against a reference solve per scenario",
        calibration.count >= len(combinations) + CALIBRATION_WINDOW
        and calibration.unit_ms > 0.0,
        f"{calibration.count} reference samples for {len(combinations)} scenarios, "
        f"unit {calibration.unit_ms:.3f} ms",
    )
    _worst = max(ratios) if ratios else (0.0, "-", 0.0, 0.0)
    _lo, _mid, _hi = calibration.spread() if calibration.all_cpu else (0.0, 0.0, 0.0)
    _wlo, _wmid, _whi = (
        calibration.wall_spread() if calibration.all_wall else (0.0, 0.0, 0.0)
    )
    print(
        f"  reference solve over the sweep: {_lo:.1f} / {_mid:.1f} / {_hi:.1f} ms of "
        f"CPU (min/median/max of {calibration.count} samples); the same samples in "
        f"wall clock: {_wlo:.1f} / {_wmid:.1f} / {_whi:.1f} ms -- the wall spread is "
        f"the machine's load, the CPU spread is all the guard has to tolerate"
    )
    print(
        f"  calibration overhead: {calibration.overhead_ms / 1000.0:.1f} s of wall "
        f"clock for {calibration.count} samples"
    )
    print(
        f"  worst scenario: {_worst[1]} used {_worst[2]:.0f} ms of CPU = "
        f"{_worst[0]:.1f}x its {_worst[3]:.1f} ms reference; budget is "
        f"{live_solve_budget_ratio():.0f}x"
    )
    timing_check(
        "every scenario's solve costs what it should, in CPU, for this machine",
        not slow,
        "; ".join(slow),
    )
    # D9-03's per-scenario half. The global check above has to accommodate
    # the dearest scenario in the sweep, which is exactly why the cheapest
    # one could regress 2626x under it alone; these two hold every scenario
    # to its own recorded cost. Unrecorded scenarios fail rather than fall
    # back -- a silent fallback to the global budget is the hole itself.
    if record_mode:
        print(
            f"  budget table: recorded {len(new_table)} scenarios; writing "
            "tests/stress_budgets.json -- read the diff before "
            f"committing it, exactly as you would a golden fixture"
        )
    else:
        R.check(
            "every scenario has a per-scenario budget on record",
            not unrecorded,
            f"{len(unrecorded)} unrecorded: {', '.join(unrecorded[:8])}"
            + (" ..." if len(unrecorded) > 8 else "")
            + "; run `stress.py --record-budgets` on a clean tree",
        )
        for drifted in drifted_rows(row_ratios, budget_table):
            print(f"  drifted from its record, re-record with the reason or pay: {drifted}")
        # The over-budget readings are re-measured before they fail the
        # run (#1947): one solve's ratio is one reading of the machine,
        # and the median of BUDGET_REMEASURE_ROUNDS re-solves decides.
        # The re-solves run on the loop's own ruler: calibration.sample
        # beside each one, the unit read as it then stands (#1954 -- a
        # unit frozen here would be a ruler the sweep itself never uses).
        if over_budget_rows:
            over_budget, _re_measured = budget_remeasure_verdicts(
                over_budget_rows, combos_by_label, budget_table,
                unit=lambda: max(calibration.unit_ms, 1e-6),
                sample=calibration.sample,
            )
            for _line in _re_measured:
                print(f"  {_line}")
        timing_check(
            "no scenario exceeds its own recorded cost by the budget factor",
            not over_budget,
            "; ".join(over_budget),
        )
        timing_check(
            "no scenario got dramatically cheaper without a re-record",
            not stale_cheap,
            "; ".join(stale_cheap),
        )

        # -- the single-scenario statistic (#346), compared against a
        #    baseline captured beside this run (#387) -------------------
        # Everything above judges a scenario's CPU against its own record
        # times a constant, and that constant has to be 3.0: it must clear
        # the most bimodal scenario on the least similar machine, so 1.99x
        # on one scenario passes it by design. This judges the SOLVER WORK
        # instead -- counts of what the solver did, evaluations and (since
        # #1229) simulate step-equivalents, integers the iterate path
        # produces and the machine does not touch -- and can therefore run
        # at a factor under DETECTION_TARGET. See SCENARIO_WORK_FACTOR for
        # the three CPU-denominated statistics measured and rejected first.
        #
        # WHAT IT IS COMPARED AGAINST CHANGED IN #387. It used to be a
        # count recorded in tests/stress_budgets.json, with a list of the
        # basins two machines had been seen to reach; a third runner model
        # reaches a third basin for the whole 22-scenario multi-start
        # cohort at once, and the check then covered 29 of 51 and failed
        # its own floor -- on main, on half the merges, with no code
        # difference between a red run and a green one. Enumerating basins
        # cannot fix that: the ubuntu-latest fleet is not enumerable.
        #
        # So the baseline is CAPTURED, not recorded: the merge base solves
        # the same scenarios in a pristine worktree, on this
        # machine, minutes before this tree does. A runner's basin choice
        # then moves both halves together and cancels, exactly as
        # tests/env_drift.py's doctrine says it must -- that file exists
        # because solver floats do not reproduce across BLAS builds, and a
        # recorded evaluation count is a recorded solver float outcome.
        #
        # The exemption that remains is about the DIFF, not the machine: a
        # scenario whose plan this branch changed has no comparable work,
        # and is named rather than judged.
        drift, _doubt_ok, _doubt_note = judge_work(
            observed_evals, observed_simulate, observed_objective,
            observed_kernel, baseline_work, repository_root(),
            WORK_DRIFT_REF, combos_by_label, table=budget_table,
            observed_dhw=observed_dhw,
        )
        print(f"  {_doubt_note}")
        R.check(
            "every scenario in the kernel doubt band was re-measured on "
            "both trees (round-5 D9-07)",
            _doubt_ok,
            _doubt_note,
        )
        _work_covered = len(drift.covered)
        print(
            f"  solver work: {_work_covered} of {len(observed_evals)} "
            f"scenarios judged against the baseline captured beside this "
            f"run, at {SCENARIO_WORK_FACTOR:.2f}x; "
            f"{len(drift.replanned)} re-planned by this branch, "
            f"{len(drift.only_here)} new here, "
            f"{len(drift.only_baseline)} dropped"
        )
        for _exempt in drift.replanned:
            print(f"    re-planned by this branch: {_exempt}")
        for _new in drift.only_here:
            print(f"    new here, no baseline solve to compare: {_new}")
        for _gone in drift.only_baseline:
            print(f"    dropped here, the baseline solved it: {_gone}")
        for _cheaper in drift.stale:
            # Reported by name, not failed: see work_drift_compare().
            print(f"    cheaper than the baseline: {_cheaper}")
        R.check(
            "the solver-work counter counted something for every scenario",
            all(v > 0 for v in observed_evals.values()),
            f"{sum(1 for v in observed_evals.values() if v <= 0)} scenarios "
            "reported zero solver evaluations -- SolverWork's hook on "
            "optimizer._scoped_minimize has stopped reaching the solver, so "
            "the check below cannot fail and means nothing",
        )
        R.check(
            "the simulate-work meter and the kernel-cost meter counted "
            "something for every scenario (#1229, round-5 D9-07)",
            bool(observed_simulate)
            and all(v > 0 for v in observed_simulate.values())
            and bool(observed_kernel)
            and all(v > 0.0 for v in observed_kernel.values()),
            f"{sum(1 for v in observed_simulate.values() if v <= 0)} "
            "scenarios reported zero simulate step-equivalents and "
            f"{sum(1 for v in observed_kernel.values() if v <= 0.0)} zero "
            "kernel seconds -- SolverWork's hooks on "
            "ThermalModel.simulate_step and simulate_trajectory_batch have "
            "stopped reaching the kernel, so the checks below cannot fail "
            "and mean nothing",
        )
        _wet = [label for label, kinds in _kinds.items()
                if "hot water" in kinds and min(observed_dhw[label]) <= 0]
        R.check(
            "the hot-water kernel was metered apart in every solve with hot water (D9-s3-74)",
            not _wet,
            f"no hot-water kernel seconds: {', '.join(_wet)}",
        )
        R.check(
            "this tree's solver work has a baseline to be judged against",
            bool(baseline_work),
            f"no baseline was captured, so the checks below compared "
            f"nothing: {baseline_note}",
        )
        _sim_base_missing = [
            label
            for label, entry in baseline_work.items()
            if not (
                isinstance(entry, dict)
                and isinstance(entry.get("simulate"), int)
                and entry["simulate"] > 0
                and isinstance(entry.get("kernel_ms"), (int, float))
                and not isinstance(entry.get("kernel_ms"), bool)
                and entry["kernel_ms"] > 0.0
                and isinstance(entry.get("solve_cpu_ms"), (int, float))
                and entry["solve_cpu_ms"] > 0.0
            )
        ]
        if not baseline_work:
            _sim_why = f"no baseline was captured ({baseline_note})"
        else:
            _sim_why = (
                f"{len(_sim_base_missing)} of {len(baseline_work)} baseline "
                f"rows carry no positive simulate count, kernel seconds or "
                f"solve CPU "
                f"({', '.join(_sim_base_missing[:5])}"
                + (" ..." if len(_sim_base_missing) > 5 else "")
                + "), so the simulate and kernel-cost checks judged nothing "
                "for them; the capture worker (WORK_PROBE_DRIVER) counts and "
                "times the two kernel seams itself so that an older baseline "
                "tree needs no channel of its own"
            )
        R.check(
            "the baseline capture carries simulate counts, kernel seconds "
            "and solve CPU this meter can read (#1229, round-5 D9-07, R10 "
            "D9-s3-01)",
            bool(baseline_work) and not _sim_base_missing,
            _sim_why,
        )
        R.check(
            "no scenario's solver work grew on an unchanged plan",
            not drift.over,
            "; ".join(drift.over)
            + "; this is the localised-regression check -- the sweep budget "
            "is a mean over fifty-one and cannot see one scenario double, "
            "and the per-scenario CPU factor is 3.0 because bimodal "
            "scenarios need it there (#346)",
        )
        R.check(
            "no scenario's simulate work grew on an unchanged plan (#1229)",
            not drift.sim_over,
            "; ".join(drift.sim_over)
            + "; this is the run-twice half of the localised cost check -- "
            "the evaluation count cannot see a kernel that is run twice "
            "without adding evaluations (round-5 D9-01 measured a doubled "
            "batched gradient at 1.0000x of the evaluation count and "
            "1.9868x of this one)",
        )
        timing_check(
            "no scenario's simulate kernel got slower per call on an "
            "unchanged plan (round-5 D9-07)",
            not drift.cost_over,
            "; ".join(drift.cost_over)
            + "; this is the per-call-cost half -- a kernel that got "
            "slower PER CALL moves no count at all, and round-5 D9-07 "
            "measured both count channels at 1.0000x with the solve CPU "
            "at 1.49-1.54x passing every budget in this file, so the "
            "kernel's own CPU seconds against the baseline captured "
            "beside this run is the only channel that moves",
        )
        _solve_median, _solve_judged = solve_cpu_median(
            observed_solve_cpu, observed_evals, observed_simulate,
            baseline_work, drift.covered,
        )
        print(
            f"  whole-solve CPU: median "
            + ("n/a" if _solve_median is None else f"{_solve_median:.3f}x")
            + f" of the baseline beside this run over {_solve_judged} of "
            f"{len(drift.covered)} covered scenarios, on work the counts "
            f"vouch for; factor {SWEEP_SOLVE_CPU_FACTOR:.3f}x"
        )
        R.check(
            "the whole-solve CPU channel judged every covered scenario "
            "(R10 D9-s3-01)",
            _solve_median is not None and _solve_judged == len(drift.covered),
            f"{_solve_judged} of {len(drift.covered)} judged",
        )
        timing_check(
            "the sweep's solves did not get slower per unit of counted work, "
            "median over the covered scenarios (R10 D9-s3-01)",
            _solve_median is None or not solve_cpu_over_verdict(_solve_median),
            f"median {_solve_median}x of the baseline's solve CPU on work the "
            f"counts vouch for, over the {SWEEP_SOLVE_CPU_FACTOR:.3f}x factor; "
            "a slowdown outside the named seams moves no count, no kernel "
            "second and no production call, so this is the only channel "
            "that sees it under SCENARIO_BUDGET_FACTOR",
        )
        # The time per kind of house and day, and the same ratios per scenario,
        # after a second look at each reading over the factor (D9-s3-02,
        # D9-s3-71). A scenario both ask about is solved again once.
        _looked: dict[str, tuple[dict, dict]] = {}

        def _look(labels):
            note = "already solved again"
            if new := [lb for lb in labels if lb not in _looked]:
                here, base, note = second_look(repository_root(), WORK_DRIFT_REF, new)
                if here is None:
                    return None, None, note
                _looked.update({lb: (here[lb], base[lb]) for lb in new})
            return {lb: _looked[lb][0] for lb in labels}, {lb: _looked[lb][1] for lb in labels}, note

        def _look_ratios(labels):
            here, base, note = _look(labels)
            return second_ratios(here, base), note

        def _look_ms(labels):
            here, base, note = _look(labels)
            return here and {lb: (here[lb]["solve_cpu_ms"], base[lb]["solve_cpu_ms"]) for lb in here}, note

        _slow_solves, _cpu_note = judge_solve_cpu(
            solve_cpu_ratios(observed_solve_cpu, observed_evals, observed_simulate, baseline_work, drift.covered),
            _look_ratios,
        )
        _kind_times, _unread_kinds, _kind_note = judge_kind_time(observed_solve_cpu, baseline_work, _kinds, _look_ms)
        print(f"  {_cpu_note}\n  {_kind_note}")
        for _kind, (_ratio, _n) in _kind_times.items():
            print(f"    {_kind}: {_ratio:.3f}x the solve time over {_n} scenario(s)")
        _moved = {
            lb: ms / baseline_work[lb]["solve_cpu_ms"] for lb, ms in sorted(observed_solve_cpu.items())
            if lb in baseline_work and lb not in drift.covered}
        for _label, _ratio in _moved.items():
            if solve_cpu_over_verdict(_ratio):
                print(f"    re-planned and {_ratio:.2f}x the solve time, one reading, not graded: {_label}")
        if _unread_kinds:
            print(f"    NOT JUDGED, the baseline solved none of them: {'; '.join(_unread_kinds)}")
        _slow_kinds = [f"{kind}: {ratio:.2f}x" for kind, (ratio, _) in _kind_times.items() if solve_cpu_over_verdict(ratio)]
        timing_check(
            "no kind of house and no kind of day the baseline also solved takes longer "
            "to solve (D9-s3-02)",
            not _slow_kinds,
            f"{'; '.join(_slow_kinds)}; over the {SWEEP_SOLVE_CPU_FACTOR:.3f}x factor. "
            "A change that means to cost this says so in its pull request and "
            "passes on tvofi's approving review of this red, as the "
            "production-call check does; once merged it is the baseline",
        )
        timing_check(
            "no single scenario got slower to solve per unit of counted work (D9-s3-71)",
            not _slow_solves,
            f"{'; '.join(_slow_solves)}; over the {SWEEP_SOLVE_CPU_FACTOR:.3f}x factor",
        )
        print(f"  the quick solve beside the full one, each kind's dearest scenario; "
              f"seconds of a Pi 4 at {PI4_FACTOR:.0f}x this machine (D9-criteria.md):")
        for _label in _quick:
            _quick_s, _full_s = (ms * PI4_FACTOR / 1000.0 for ms in (quick_ms[_label], observed_solve_cpu[_label]))
            _there = baseline_quick.get(_label + QUICK)
            _beside = f", {quick_ms[_label] / _there['solve_cpu_ms']:.2f}x the baseline's, not graded" if _there else ""
            _spec = combos_by_label[_label]
            _cut = ", cut short by a work budget" if _spec.get("work_budget") else ""
            print(f"    {_kinds[_label][0]}: {_quick_s:.1f} s quick{_beside}; {_full_s:.1f} s full "
                  f"({_label}, {_spec.get('hours', 24)} h{_cut})")
        # The production-call channel (round 9): every call production
        # bytecode executes, both trees, one scenario per family.
        _calls_pop = calls_population(sweep_combinations(), budget_table)
        _calls_started = time.perf_counter()
        _calls_here, _calls_base, _calls_where = capture_calls_pair(
            repository_root(), WORK_DRIFT_REF, _calls_pop
        )
        R.check(
            "production calls were captured on this tree and the baseline",
            _calls_here is not None,
            f"no capture, so the production-call check compared nothing: {_calls_where}",
        )
        if _calls_here is not None:
            _cd = calls_drift(_calls_here, _calls_base)
            print(
                f"  production calls: {len(_cd['covered'])} of {len(_calls_pop)} "
                f"family members judged against {_calls_where} in "
                f"{time.perf_counter() - _calls_started:.0f} s; re-planned: "
                f"{_cd['replanned']}; new on this branch: {_cd['only_here']}"
            )
            R.check(
                "the production-call meter counted every scenario on both trees",
                not _cd["unmetered"],
                f"unmetered: {', '.join(_cd['unmetered'])} -- a scenario the "
                f"meter did not count cannot fail the check below",
            )
            R.check(
                "no scenario's production calls grew past what its work "
                "counts vouch for, on an unchanged plan (round 9)",
                not _cd["over"],
                "; ".join(_cd["over"])
                + "; interpreter work outside the named seams -- a per-row "
                "loop, an uncached property, a repeated pass -- moves no "
                "evaluation or simulate count and sits under the 3.0x CPU "
                "factor, so this is the only channel that sees it",
            )
            # The work check's own floor, as a share: a branch that re-plans
            # more of the families than it may of the sweep is told so.
            # The owner's override reaches this floor too (coverage_floors).
            _, _calls_floor, _ = coverage_floors(
                budget_table, len(_calls_pop), len(sweep_combinations())
            )
            R.check(
                f"the production-call check covers at least {_calls_floor} "
                f"of {len(_calls_pop)} families",
                len(_cd["covered"]) >= _calls_floor,
                f"{len(_cd['covered'])} covered; re-planned: {', '.join(_cd['replanned'])}",
            )
            # Warm-start captures (#4593): calls_drift divides out eval growth,
            # so work_drift_compare judges warm evals/simulate separately.
            # No kernel seconds are read here (D9-s3-72): the kernels know
            # nothing of a solve's start, so one that got dearer is dearer in
            # the cold solves too, where the sweep judges it.
            _warm_here = project_warm_calls(_calls_here)
            _warm_base = project_warm_calls(_calls_base)
            _wcd = calls_drift(_warm_here, _warm_base)
            print(
                f"  warm production calls: {len(_wcd['covered'])} of "
                f"{len(_calls_pop)} family members judged; re-planned: "
                f"{_wcd['replanned']}; new on this branch: {_wcd['only_here']}"
            )
            R.check(
                "the warm production-call meter counted every scenario on both trees",
                not _wcd["unmetered"],
                f"unmetered: {', '.join(_wcd['unmetered'])}",
            )
            R.check(
                "no warm scenario's production calls grew past what its work counts vouch for",
                not _wcd["over"],
                "; ".join(_wcd["over"]),
            )
            R.check(
                f"the warm production-call check covers at least {_calls_floor} "
                f"of {len(_calls_pop)} families",
                len(_wcd["covered"]) >= _calls_floor,
                f"{len(_wcd['covered'])} covered; re-planned: {', '.join(_wcd['replanned'])}",
            )
            _warm_rows = {lb: r["warm"] for lb, r in _calls_here.items() if "warm" in r}
            _wd_warm = work_drift_compare(
                {lb: r["evals"] for lb, r in _warm_rows.items()},
                {lb: r["simulate"] for lb, r in _warm_rows.items()},
                {lb: r["objective"] for lb, r in _warm_rows.items()},
                {},
                _warm_base,
            )
            R.check(
                "no warm scenario's solver evaluations grew past SCENARIO_WORK_FACTOR",
                not _wd_warm.over,
                "; ".join(_wd_warm.over),
            )
            R.check(
                "no warm scenario's simulate steps grew past SCENARIO_WORK_FACTOR",
                not _wd_warm.sim_over,
                "; ".join(_wd_warm.sim_over),
            )
            R.check(
                f"the warm solver-work check covers at least {_calls_floor} "
                f"of {len(_calls_pop)} families",
                len(_wd_warm.covered) >= _calls_floor,
                f"{len(_wd_warm.covered)} covered; re-planned: {', '.join(_wd_warm.replanned)}",
            )
        # Two different failures wear this check's name, and telling a
        # reader they made a behaviour change when the baseline simply
        # never arrived would send them looking in the wrong place.
        if not baseline_work:
            _cover_why = (
                f"there was no baseline at all, so nothing could be judged: "
                f"{baseline_note}. The check above says the same thing; this "
                f"one is here because a comparison that did not happen must "
                f"not read as a comparison that agreed"
            )
        else:
            _cover_why = (
                f"{len(drift.replanned)} were re-planned by this branch and "
                f"{len(drift.only_here)} have no baseline solve (each "
                f"printed above with both objectives). Those are properties "
                f"of this diff, not of the runner -- the baseline solved the "
                f"same scenarios on this same machine minutes ago -- so the "
                f"golden drift gate is where a deliberate one is claimed, "
                f"and this floor is the statement that so many of them "
                f"leave the work check covering less than most of the "
                f"sweep -- a statement about THIS DIFF, the same population "
                f"tests/env_drift.py already makes a branch claim about. "
                f"There is no environment variable that reaches this floor "
                f"any more (#387 ruling, comment 5541519696): a branch that "
                f"re-plans this much on purpose says so in its PR body -- "
                f"how many plans moved and why -- the way a moved fixture "
                f"is claimed, rather than reaching for a variable that no "
                f"longer exists"
            )
        # The floor itself stays the #387 literal 40; the owner's override
        # for THIS branch is a committed entry in the budget table (#1207
        # comment 3e26fc3 / node IC_kwDOT-9fds8AAAABVuDeMg, ruling (a),
        # 2026-09-20: CI's 38/51 vs the floor of 40 is the same
        # runner-conditional variance as the drift set -- 13 re-planned on
        # CI against 11 on the dev box) -- an entry in the pull request's
        # own diff, which is exactly the visibility the retired environment
        # variable lacked (#387, comment 5541519696). The entry may only
        # LOWER the floor below the literal, never above it, must cite the
        # ruling that sanctioned it, and anything malformed is ignored in
        # favour of the stricter literal.
        _floor, _, _ov_cites = coverage_floors(budget_table, 1, 1)
        if _ov_cites is not None and baseline_work:
            _cover_why = (
                f"owner override active: floor {_floor} per "
                f"{_ov_cites}; {len(drift.replanned)} re-planned by "
                f"this branch here, {len(drift.only_here)} with no "
                f"baseline solve"
            )
        R.check(
            "the solver-work check still covers most of the sweep",
            _work_covered >= _floor,
            f"only {_work_covered} of {len(observed_evals)} scenarios are "
            f"judged, against a floor of {_floor}: "
            + _cover_why,
        )
        # The #387 ruling on the sixth acceptance criterion (comment
        # 5541519696) restored this floor to a hard-coded backstop
        # specifically because a runtime override is reachable from a
        # workflow env: line without ever appearing in a PR body where a
        # human would see it. Pinning "the default is still 40" is not
        # enough -- os.environ.get(name, "40") also evaluates to 40 with no
        # override set, so a mutation that puts the read back would pass
        # that alone. This scans this file's own source for the retired
        # read instead. The name is split across two adjacent literals so
        # that THIS check's own text does not contain the very string the
        # mutation proof is looking for -- if it did, restoring the deleted
        # read would add nothing new for the scan to find.
        _retired_env_name = "STRESS_WORK" "_MIN_COVERED"
        _own_source = open(__file__, encoding="utf-8").read()
        R.check(
            "the solver-work floor is a literal, not an environment override",
            SCENARIO_WORK_MIN_COVERED == 40
            and isinstance(SCENARIO_WORK_MIN_COVERED, int)
            and _retired_env_name not in _own_source,
            f"SCENARIO_WORK_MIN_COVERED is {SCENARIO_WORK_MIN_COVERED!r}, or "
            f"the retired environment variable name is back in this file -- "
            f"either way the #387 ruling (comment 5541519696) is violated: "
            f"this floor must be a hard-coded 40 that no environment "
            f"variable, workflow env: line or helper script can move",
        )

    # R11-OUTSIDE-ROOMS-P3 (#3616): the room history at its largest, beside
    # one reference solve. Timed, so it runs before the memory pass loads
    # every core (D9-s3-01).
    _rh_held, _rh_stored, _rh_report_ms = _room_history_at_scale()
    _rh_solve_ms = reference_solve()[0]
    R.check(
        "the room history at 32 rooms by 672 rows stores under 485 KiB at indent 2 and holds under 2.6 MiB",
        room_history_within(_rh_held, _rh_stored),
        f"stored {_rh_stored / 1024:.0f} KiB, held {_rh_held / 1024:.0f} KiB",
    )
    _rh_two_held, _rh_two_stored, _ = _room_history_at_scale(rows_factor=2)
    R.check(
        "a doubled room history fails both room-history limits",
        _rh_two_held > ROOM_HISTORY_HELD_MAX
        and _rh_two_stored > ROOM_HISTORY_STORED_MAX,
        f"stored {_rh_two_stored / 1024:.0f} KiB, held {_rh_two_held / 1024:.0f} KiB",
    )
    _dyr_stored, _dyr_held, _dyr_growth = _day_record_at_scale()
    R.check(
        "the day record, full, stores under 110 KiB at indent 2, holds under 100 KiB, and grows under 199 bytes a cycle",
        _dyr_stored <= DAY_RECORD_STORED_MAX and _dyr_held <= DAY_RECORD_HELD_MAX and _dyr_growth <= DAY_RECORD_GROWTH_MAX,
        f"stored {_dyr_stored / 1024:.0f} KiB, held {_dyr_held / 1024:.0f} KiB, growth {_dyr_growth:.1f} B a cycle",
    )
    _dyr_grown = _day_record_at_scale(_day_record_growing)[2]
    R.check("a day record that grew a row per write fails that growth limit", _dyr_grown > DAY_RECORD_GROWTH_MAX,
            f"growth {_dyr_grown:.0f} B a cycle")
    timing_check(
        "its report costs less than one reference solve",
        _rh_report_ms < _rh_solve_ms,
        f"report {_rh_report_ms:.1f} ms vs reference solve {_rh_solve_ms:.1f} ms",
    )

    # -- D9-04: memory instrumentation -----------------------------------
    # tracemalloc slows allocation-heavy code by more than the solve-time
    # budgets tolerate, and it only sees Python objects anyway, so the
    # memory pass re-runs every recorded scenario UNTIMED in SUBPROCESSES
    # after the sweep: each probe reports its own ru_maxrss (a real
    # high-water mark, numpy included) and its traced allocation peak.
    # Both are budgeted from the same recorded table, at
    # MEMORY_BUDGET_FACTOR over the SCENARIO-ATTRIBUTABLE component: the
    # empty-probe baseline is measured in the same run and subtracted,
    # because it does not cancel on its own -- budgeting the absolute
    # watermark against a 150-MiB floor is what blinded the old rule to a
    # 2x regression on all fifty-one scenarios (#949, round 4 D9-06).
    R.section("Memory (D9-04)")
    # Both modes probe every recorded row (D9-s3-01). Check mode used to
    # probe the six recorded leaders, half per axis (#287), and a 2x
    # regression confined to any other row passed; the coverage check after
    # the pass holds it. The probes share a pool, one worker per core: every
    # verdict is bytes (a child's traced peak, and its RSS watermark over
    # the empty probe's), which contention does not move, and no timing
    # channel of this script runs after this pass.
    _by_cost = sorted(((r[1], r[0]) for r in ratios), key=lambda kv: -kv[1])

    def _memory_probe_labels() -> list[str]:
        """Every recorded row, in the table's order."""
        return [
            label for label, entry in budget_table.items()
            if isinstance(entry, dict)
        ]

    if record_mode:
        mem_labels = [label for label, _ in _by_cost]
    else:
        mem_labels = [
            label
            for label in _memory_probe_labels()
            if label in combos_by_label
        ]
    rss_before_mb = rss_mb()
    mem_over: list[str] = []
    mem_stale: list[str] = []
    mem_imported: list[str] = []
    traced_by_label: dict[str, float] = {}
    mem_unrecorded: list[str] = []
    # Readings the attributable stale arm declines because the difference
    # is the platform's import floor rather than the scenario
    # (attributable_reads_the_tree). Named, not merely dropped: a platform
    # whose floor sits above a record makes that arm say nothing, and the
    # pass prints the count instead of counting those probes as judged.
    mem_floor_declined: list[str] = []
    probe_env = _memory_probe_env()

    # The empty probe, launched FIRST and in the SAME run as the probes it
    # judges (#949): the interpreter+numpy baseline is the part of every
    # watermark that is platform-shaped, so it is measured live and
    # subtracted rather than recorded or absorbed into a floor.
    baseline_rss = float(
        _run_memory_probe(["--memory-baseline"], probe_env)["rss_mb"]
    )
    print(
        f"  empty-probe baseline (same imports, no scenario): "
        f"{baseline_rss:.1f} MiB of RSS, subtracted from every probe below"
    )
    if not record_mode:
        _floor_base, _floor_where = base_import_floor_mb(
            repository_root(), WORK_DRIFT_REF
        )
        R.check(
            f"the empty probe's peak stays within {MEMORY_BUDGET_FACTOR:.1f}x "
            "of the baseline tree's on this host (D9-s3-04)",
            _floor_base is not None
            and not import_floor_over_verdict(baseline_rss, _floor_base),
            f"{baseline_rss:.1f} MiB here against {_floor_base} MiB at {_floor_where}",
        )

    def _probe_or_error(label: str) -> dict | RuntimeError:
        try:
            return _run_memory_probe(
                ["--memory-probe", json.dumps(combos_by_label[label])],
                probe_env,
            )
        except RuntimeError as err:
            return err

    # The retention arm (#4594): the one-solve probes read a peak in a
    # fresh process, while production solves in one long-lived worker, so
    # bytes a solve retains reach no probe. One long-lived probe on the
    # cheapest recorded row (the fill check's rule below) judges the
    # retained slope against B4; submitted first, it overlaps the pool.
    retain_label = None
    if not record_mode and mem_labels:
        retain_label = min(
            mem_labels,
            key=lambda lb: float(budget_table[lb].get("ratio", 0.0)),
        )

    def _retain_or_error(label: str) -> dict | RuntimeError:
        try:
            return retention_readings(combos_by_label[label], probe_env)
        except RuntimeError as err:
            return err

    with concurrent.futures.ThreadPoolExecutor(os.cpu_count() or 1) as _pool:
        _retain_future = (
            _pool.submit(_retain_or_error, retain_label)
            if retain_label is not None else None
        )
        _probes = list(_pool.map(_probe_or_error, mem_labels))
        _retain = _retain_future.result() if _retain_future else None
    for label, probe in zip(mem_labels, _probes):
        if isinstance(probe, RuntimeError):
            R.check(f"the memory probe for {label} ran", False, str(probe)[-200:])
            continue
        rss_peak = float(probe["rss_mb"])
        traced_peak = float(probe["traced_mb"])
        traced_by_label[label] = traced_peak
        if probe.get("imported"):
            mem_imported.append(f"{label}: {', '.join(probe['imported'])}")
        rss_attrib = max(0.0, rss_peak - baseline_rss)
        entry = new_table.get(label) if record_mode else budget_table.get(label)
        recorded_rss = float(entry.get("rss_peak_mb", 0.0)) if entry else 0.0
        recorded_traced = (
            float(entry.get("traced_peak_mb", 0.0)) if entry else 0.0
        )
        recorded_attrib = (
            float(entry.get("rss_attrib_mb", 0.0)) if entry else 0.0
        )
        if record_mode:
            new_table[label]["rss_peak_mb"] = round(rss_peak, 1)
            new_table[label]["rss_attrib_mb"] = round(rss_attrib, 1)
            new_table[label]["traced_peak_mb"] = round(traced_peak, 2)
        else:
            if (
                recorded_rss <= 0.0
                or recorded_traced <= 0.0
                or recorded_attrib <= 0.0
            ):
                # A scenario with no rss_attrib_mb is a table recorded
                # before #949: refuse loudly rather than fall back to the
                # absolute watermark, which is the rule this fix retired.
                mem_unrecorded.append(label)
                continue
            if rss_attrib > rss_attrib_fail_threshold(recorded_attrib):
                mem_over.append(
                    f"{label} attributable RSS {rss_attrib:.1f} MiB vs "
                    f"recorded {recorded_attrib:.1f} MiB "
                    f"(x{MEMORY_BUDGET_FACTOR:.1f} headroom; probe "
                    f"{rss_peak:.1f} MiB over a {baseline_rss:.1f} MiB "
                    f"baseline)"
                )
            if traced_peak > traced_fail_threshold(recorded_traced):
                mem_over.append(
                    f"{label} traced peak {traced_peak:.1f} MiB vs recorded "
                    f"{recorded_traced:.1f} MiB "
                    f"(x{MEMORY_BUDGET_FACTOR:.1f})"
                )
            # The stale-cheap side (round-5 D9-08), mirroring the rule the
            # CPU ratio channel has carried since D9-03: a table left
            # stale-high by a memory improvement would pass a regression
            # back to the old peak at 1.0x under the over-thresholds
            # above, so the cheap observation itself has to fail here. An
            # attributable reading that is the platform's import floor is
            # declined rather than judged, and named for the pass to count.
            if not attributable_reads_the_tree(rss_attrib, rss_peak, recorded_rss):
                mem_floor_declined.append(label)
            for axis, observed, recorded in memory_stale_axes(
                rss_attrib,
                traced_peak,
                recorded_attrib,
                recorded_traced,
                rss_peak,
                recorded_rss,
            ):
                mem_stale.append(
                    f"{label} {axis} {observed:.2f} MiB vs recorded "
                    f"{recorded:.2f} MiB (cheaper by more than "
                    f"{SCENARIO_STALE_FACTOR:g}x: re-record the memory half "
                    f"with `stress.py --record-memory`, or a regression "
                    f"back to the old peak would pass unnoticed)"
                )
        print(
            f"  {label:<34} RSS peak {rss_peak:7.1f} MiB, attributable "
            f"{rss_attrib:5.1f} MiB, traced {traced_peak:5.1f} MiB"
            + (
                f" (recorded {recorded_rss:.0f} / {recorded_attrib:.0f} "
                f"/ {recorded_traced:.1f})"
                if recorded_rss > 0.0
                else " (unrecorded)"
            )
        )
    R.check(
        "no probed solve imports a module inside the traced window "
        "(first-call setup is the import's cost, not the scenario's)",
        not mem_imported,
        "; ".join(mem_imported)
        + " -- see solve_window_imports: build it at import time",
    )
    if not record_mode and traced_by_label:
        # The cheapest probed scenario by recorded work ratio carries the
        # fill check: three extra probe processes, in every gate pass.
        fill_label = min(
            traced_by_label,
            key=lambda lb: float(budget_table[lb].get("ratio", 0.0)),
        )
        fill = intern_fill_readings(combos_by_label[fill_label], probe_env)
        clean_traced = traced_by_label[fill_label]
        print(
            f"  interned-table fill ({fill_label}): "
            f"{fill['interns_to_rebuild']} interns to the rebuild; filled to "
            f"{INTERN_FILL_SHORT} short: traced {fill['filled_mb']:.2f} MiB, "
            f"{fill['bare_mb']:.2f} without the probe's headroom step, "
            f"{clean_traced:.2f} clean"
        )
        R.check(
            "the interned-table fill perturbation lands: without the probe's "
            "headroom step a nearly-full table charges the solve its rebuild",
            fill["bare_mb"] - clean_traced
            > INTERN_REBUILD_STEP_BYTES / (1024.0 * 1024.0),
            f"{fill_label}: bare {fill['bare_mb']:.2f} MiB vs clean "
            f"{clean_traced:.2f} MiB -- the fill check below is vacuous",
        )
        R.check(
            "a probe's traced peak does not depend on where the runner's "
            "import fill left the interned-string table",
            abs(fill["filled_mb"] - clean_traced) <= INTERN_FILL_TOLERANCE_MIB,
            f"{fill_label}: filled {fill['filled_mb']:.2f} MiB vs clean "
            f"{clean_traced:.2f} MiB (tolerance {INTERN_FILL_TOLERANCE_MIB} "
            f"MiB) -- see intern_fill_readings",
        )
    if isinstance(_retain, RuntimeError):
        R.check(f"the retention probe for {retain_label} ran", False,
                str(_retain)[-200:])
    elif _retain is not None:
        print(
            f"  retained growth ({retain_label}, one process, after "
            f"{RETAIN_WARMUP_SOLVES} untraced + {RETAIN_TRACED_WARMUP} traced "
            f"solves): {_retain['slope_b']:.1f} B/solve over {RETAIN_WINDOW} "
            f"solves; {_retain['perturbed_slope_b']:.1f} B/solve with "
            f"{RETAIN_PERTURB_BYTES} B retained per optimize(); B4 "
            f"{RETAIN_BUDGET_B_PER_SOLVE:.1f} B/solve; "
            f"{_retain['optimize_calls']} optimize() calls"
        )
        R.check(
            "the retention arm's perturbation lands: "
            f"{RETAIN_PERTURB_BYTES} B retained per solve reads over B4",
            retention_over_budget(_retain["perturbed_slope_b"]),
            f"{retain_label}: perturbed slope "
            f"{_retain['perturbed_slope_b']:.1f} B/solve -- the retention "
            f"check below is vacuous",
        )
        R.check(
            "the retention arm solved in one process: every warm-up, window "
            "and perturbed solve reached optimize()",
            _retain["optimize_calls"] == RETAIN_WARMUP_SOLVES
            + RETAIN_TRACED_WARMUP + RETAIN_WINDOW + RETAIN_PERTURB_WINDOW,
            f"{retain_label}: {_retain['optimize_calls']} optimize() calls",
        )
        R.check(
            "a long-lived process retains no more per solve than B4 "
            "(10 MiB over a year of 10-minute cycles)",
            not retention_over_budget(_retain["slope_b"]),
            f"{retain_label}: {_retain['slope_b']:.1f} B/solve vs "
            f"{RETAIN_BUDGET_B_PER_SOLVE:.1f} -- a solve keeps bytes alive "
            f"in the worker interpreter (snapshot-diff the window with "
            f"tracemalloc to find the owner)",
        )
    rss_growth_mb = rss_mb() - rss_before_mb
    print(
        f"  parent RSS watermark growth over the memory pass: "
        f"{rss_growth_mb:.1f} MiB (ru_maxrss is a high-water mark; growth "
        f"here means the pass itself retained memory)"
    )
    if not record_mode:
        # A regression confined to an unprobed row is invisible to every
        # check below, while the detection arithmetic further down sizes
        # the budgets of every recorded row; so the pass probes every
        # recorded row (D9-s3-01), which also holds each axis's recorded
        # maximum.
        _mem_unprobed = [
            name
            for name, entry in budget_table.items()
            if isinstance(entry, dict) and name not in mem_labels
        ]
        R.check(
            "the memory pass probes every recorded row",
            not _mem_unprobed,
            f"{len(_mem_unprobed)} recorded row(s) not probed, so a "
            f"regression confined to one passes: " + "; ".join(_mem_unprobed),
        )
        if mem_floor_declined:
            # Said rather than implied: on a
            # platform whose import floor sits at or above a scenario's
            # record the attributable is unreadable, and this says which
            # probes the stale arm declined instead of leaving them to
            # read as judged-and-fine.
            print(
                f"  attributable RSS: {len(mem_floor_declined)} of "
                f"{len(mem_labels)} probe(s) read at this platform's import "
                f"floor, so the stale arm says nothing about them (probe "
                f"watermark not below the record): "
                + "; ".join(mem_floor_declined)
            )
        R.check(
            "the probed scenarios' memory peaks stay within their "
            "recorded budgets",
            not mem_over,
            "; ".join(mem_over),
        )
        R.check(
            "no probed scenario's memory got dramatically cheaper without "
            "a re-record",
            not mem_stale,
            "; ".join(mem_stale),
        )
        R.check(
            "every memory-pass scenario has recorded peaks",
            not mem_unrecorded,
            f"unrecorded: {mem_unrecorded}",
        )
        R.check(
            "the memory pass retains less than 512 MiB of RSS in the parent",
            rss_growth_mb < 512.0,
            f"RSS watermark grew {rss_growth_mb:.1f} MiB across "
            f"{len(mem_labels)} probe launches",
        )

    if record_mode:
        print_budget_table(new_table)
        print(
            "ALL BUDGETS RECORDED -- capture the block above into "
            "tests/stress_budgets.json and read its diff before committing; "
            "a recording is a decision, not a reflex"
        )
        sys.exit(0)
    _sweep_ratio = sweep_solve_ms / max(sweep_reference_ms, 1e-6)
    _sweep_ok, _sweep_summary, _sweep_detail = sweep_budget_verdict(
        _sweep_ratio, observed_solve_cpu, baseline_work
    )
    print(
        f"  whole sweep: {sweep_solve_ms / 1000.0:.1f} s of solver CPU against "
        f"{sweep_reference_ms / 1000.0:.1f} s of reference CPU = "
        f"{_sweep_ratio:.2f}x; {_sweep_summary}"
    )
    timing_check(
        "the sweep as a whole costs what it has always cost, relative to this machine",
        _sweep_ok,
        _sweep_detail,
    )

    # -- can the budgets SEE a regression? (#287) -------------------------
    # The other half of every check above. They ask whether the run exceeded
    # its budget; this one asks whether the budget sits close enough to the
    # observed cost to be capable of noticing. A budget nobody re-derives
    # drifts away from the code it guards -- the two global ones were sized
    # when the dearest scenario cost 655x, the batched jacobian made every
    # combination 10-20x cheaper, and nothing brought them back down -- and a
    # gate that cannot fail is not a gate.
    # It is judged against the RECORDED table, not against this run's own
    # observation, and that distinction was executed rather than reasoned.
    # The first version of this check compared the budgets to the run's own
    # figures; it passed here and FAILED on CI, because the ratio itself
    # does not travel. On the M1 the reference solve is 18.1 ms and the
    # dearest scenario 10056 ms -- a ratio of 553x. On a GitHub runner the
    # same scenario costs 10846 ms (1.08x more) against a 33.5 ms reference
    # (1.85x more), a ratio of 324x. The runner is disproportionately slow
    # at the tiny 96-element reference, so every ratio COMPRESSES by up to
    # 1.7x there. A budget is a property of the recording; an observation is
    # a property of the machine, and judging the first by the second is
    # exactly the false failure this file's whole design exists to avoid.
    # Both figures are printed below so a reader sees the machine's own
    # headroom too -- and note what that compression costs: where the table
    # detects a 1.41x regression on the machine it was recorded on, it
    # detects 1.5-2.4x on a runner whose ratios compress. Re-record there if
    # that matters.
    _recorded = [
        float(entry["ratio"])
        for entry in budget_table.values()
        if isinstance(entry, dict) and float(entry.get("ratio", 0.0)) > 0.0
    ]
    _rec_worst = max(_recorded) if _recorded else _worst[0]
    _rec_sweep = sum(_recorded) / len(_recorded) if _recorded else _sweep_ratio
    _blind: list[str] = []
    if SOLVE_BUDGET_RATIO >= DETECTION_TARGET * _rec_worst:
        _blind.append(
            f"the per-scenario ceiling is {SOLVE_BUDGET_RATIO:.0f}x against a "
            f"dearest recorded {_rec_worst:.1f}x: it cannot see a "
            f"{SOLVE_BUDGET_RATIO / max(_rec_worst, 1e-9):.2f}x regression, "
            f"let alone a {DETECTION_TARGET:.0f}x one"
        )
    if SWEEP_BUDGET_RATIO >= DETECTION_TARGET * _rec_sweep:
        _blind.append(
            f"the sweep budget is {SWEEP_BUDGET_RATIO:.0f}x against a recorded "
            f"mean of {_rec_sweep:.2f}x: it cannot see a "
            f"{SWEEP_BUDGET_RATIO / max(_rec_sweep, 1e-9):.2f}x regression"
        )
    # The per-scenario factor is NOT held to DETECTION_TARGET, and that is a
    # measured concession rather than a comfortable one: some scenarios' cost
    # is bimodal across platforms (see SCENARIO_BUDGET_FACTOR), so a factor
    # under 2 false-fails on a runner where the solver picks another basin.
    # What must see a DETECTION_TARGET-fold UNIFORM regression is the gate as
    # a whole -- in practice the sweep budget, which averages basin flips
    # away. The floor, though, may never be looser than the factor: that
    # would rebuild D9-03's hole at the bottom of the table, where a budget
    # sized for the dearest scenario gets applied to the cheapest.
    _floor_blind = [
        (label, float(entry["ratio"]))
        for label, entry in budget_table.items()
        if isinstance(entry, dict)
        and float(entry.get("ratio", 0.0)) > 0.0
        and SCENARIO_BUDGET_FLOOR_RATIO
        > SCENARIO_BUDGET_FACTOR * float(entry["ratio"])
    ]
    if _floor_blind:
        _worst_floored = min(_floor_blind, key=lambda kv: kv[1])
        _blind.append(
            f"the per-scenario floor is {SCENARIO_BUDGET_FLOOR_RATIO:.2f}x and "
            f"is looser than the {SCENARIO_BUDGET_FACTOR:.2f}x factor for "
            f"{len(_floor_blind)} scenario(s) -- {_worst_floored[0]} is "
            f"recorded at {_worst_floored[1]:.2f}x and could reach "
            f"{SCENARIO_BUDGET_FLOOR_RATIO / _worst_floored[1]:.1f}x its cost "
            f"before failing, against the "
            f"{SCENARIO_BUDGET_FACTOR:.1f}x every other scenario gets"
        )
    print(
        f"  detection against the RECORDED costs: per-scenario ceiling "
        f"{SOLVE_BUDGET_RATIO / max(_rec_worst, 1e-9):.2f}x, sweep budget "
        f"{SWEEP_BUDGET_RATIO / max(_rec_sweep, 1e-9):.2f}x, per-scenario "
        f"table {SCENARIO_BUDGET_FACTOR:.2f}x -- the smallest of those is the "
        f"smallest UNIFORM regression this gate can see where it was "
        f"recorded; a regression confined to one scenario is seen at "
        f"{SCENARIO_WORK_FACTOR:.2f}x of that scenario's recorded solver "
        f"work instead, or at {SCENARIO_KERNEL_FACTOR:.2f}x of the kernel "
        f"CPU the baseline spent beside it (round-5 D9-07)"
    )
    # The memory rules owe the same answer (#949, round 4 D9-06): a 2x
    # memory regression -- the DETECTION_TARGET -- passed all sixty-two
    # checks on every one of the fifty-one scenarios while this very check
    # printed green three lines below the silent memory section, because
    # no arm here held the memory thresholds to the target. The multiples
    # are exact rationals of the committed table and the module constants,
    # so like the arms above this is machine-independent arithmetic judged
    # against the recording, never against this run's own probes.
    _mem_have_attrib = [
        label
        for label, entry in budget_table.items()
        if isinstance(entry, dict)
        and float(entry.get("rss_peak_mb", 0.0)) > 0.0
    ]
    _mem_rss_mult = {
        label: rss_attrib_fail_threshold(float(entry["rss_attrib_mb"]))
        / float(entry["rss_attrib_mb"])
        for label, entry in budget_table.items()
        if isinstance(entry, dict)
        and float(entry.get("rss_attrib_mb", 0.0)) > 0.0
    }
    _mem_no_attrib = [
        label for label in _mem_have_attrib if label not in _mem_rss_mult
    ]
    if _mem_no_attrib:
        _blind.append(
            f"{len(_mem_no_attrib)} recorded scenario(s) have an RSS peak "
            f"but no rss_attrib_mb budget (first: "
            f"{sorted(_mem_no_attrib)[0]}): the attributable rule cannot "
            f"judge them -- re-record the memory half with "
            f"`stress.py --record-memory`"
        )
    _mem_traced_mult = {
        label: traced_fail_threshold(float(entry["traced_peak_mb"]))
        / float(entry["traced_peak_mb"])
        for label, entry in budget_table.items()
        if isinstance(entry, dict)
        and float(entry.get("traced_peak_mb", 0.0)) > 0.0
    }
    _mem_blind_rss = [
        label for label, m in _mem_rss_mult.items() if m >= DETECTION_TARGET
    ]
    if _mem_blind_rss:
        _blind.append(
            f"the memory RSS budget cannot see a {DETECTION_TARGET:.0f}x "
            f"regression on {len(_mem_blind_rss)} of {len(_mem_rss_mult)} "
            f"recorded scenario(s): the tightest threshold sits at "
            f"{min(_mem_rss_mult[l] for l in _mem_blind_rss):.2f}x the "
            f"recorded attributable peak, so anything smaller passes green"
        )
    _mem_blind_traced = [
        label for label, m in _mem_traced_mult.items() if m >= DETECTION_TARGET
    ]
    if _mem_blind_traced:
        _blind.append(
            f"the memory traced budget cannot see a "
            f"{DETECTION_TARGET:.0f}x regression on "
            f"{len(_mem_blind_traced)} of {len(_mem_traced_mult)} recorded "
            f"scenario(s): the tightest threshold sits at "
            f"{min(_mem_traced_mult[l] for l in _mem_blind_traced):.2f}x the "
            f"recorded peak, so anything smaller passes green"
        )
    if _mem_rss_mult and _mem_traced_mult:
        print(
            f"  detection for MEMORY: attributable-RSS budget "
            f"{min(_mem_rss_mult.values()):.2f}x, traced budget "
            f"{min(_mem_traced_mult.values()):.2f}x of the recorded peak, "
            f"over the {len(mem_labels)} scenario(s) this pass probes -- a "
            f"regression smaller than these multiples passes the memory "
            f"section green"
        )
    print(
        f"  detection on THIS machine: per-scenario ceiling "
        f"{live_solve_budget_ratio() / max(_worst[0], 1e-9):.2f}x "
        f"({SOLVE_BUDGET_RATIO:.0f}x x {SOLVE_RATIO_WOBBLE:g} wobble), "
        f"sweep budget "
        f"{SWEEP_BUDGET_RATIO / max(_sweep_ratio, 1e-9):.2f}x -- these move "
        f"with the machine because the reference solve does not scale with "
        f"the real ones (measured 1.7x of ratio compression between an M1 "
        f"and a CI runner); re-record here to get the figures above"
    )
    if SWEEP_SOLVE_CPU_FACTOR >= DETECTION_TARGET:
        _blind.append(
            f"the whole-solve CPU factor is {SWEEP_SOLVE_CPU_FACTOR:.2f}x: it "
            f"cannot see a {DETECTION_TARGET:.0f}x slowdown outside the "
            f"named seams (R10 D9-s3-01)"
        )
    _smallest = min(
        SOLVE_BUDGET_RATIO / max(_rec_worst, 1e-9),
        SWEEP_BUDGET_RATIO / max(_rec_sweep, 1e-9),
        SCENARIO_BUDGET_FACTOR,
    )
    if _smallest >= DETECTION_TARGET:
        _blind.append(
            f"the smallest uniform regression any budget could see is "
            f"{_smallest:.2f}x, against a required {DETECTION_TARGET:.0f}x"
        )
    # The other half of the same question, and the one #346 was opened on:
    # what is the smallest regression this gate sees when it is confined to
    # ONE scenario? Not the min() above. Its sweep term is a mean over
    # fifty-one, so a single scenario's doubling reaches it divided by
    # fifty-one, and its per-scenario term is 3.0 for reasons no code change
    # can move -- #371 measured the min() at 1.420 for every value of that
    # factor from 3.0 to 100.0 and closed on it, which is what a decorative
    # check looks like. It is SCENARIO_WORK_FACTOR, and that constant IS
    # free to be tightened, so this check can bind on it -- as is
    # SCENARIO_KERNEL_FACTOR, the kernel-CPU twin round-5 D9-07 added,
    # which carries the one regression shape no count can see.
    if SCENARIO_WORK_FACTOR >= DETECTION_TARGET or (
        SCENARIO_KERNEL_FACTOR >= DETECTION_TARGET
    ):
        _blind.append(
            f"a regression confined to ONE scenario is invisible below "
            f"{SCENARIO_WORK_FACTOR:.2f}x of its recorded solver work or "
            f"{SCENARIO_KERNEL_FACTOR:.2f}x of the kernel CPU the baseline "
            f"spent beside it, against a required "
            f"{DETECTION_TARGET:.0f}x"
        )
    R.check(
        f"the budgets are tight enough to see a {DETECTION_TARGET:.0f}x "
        "regression, uniform or confined to one scenario",
        not _blind,
        "; ".join(_blind)
        + "; re-derive the budgets from a measured quiet run "
        "(tests/stress.py prints its own figures) rather than widening them",
    )

    # The thread factor has to cancel, or the budgets do not travel.
    #
    # time.process_time() sums CPU over every thread in the process. A numpy
    # built against a threaded BLAS records roughly N times the single-threaded
    # figure for work big enough to parallelise. That is perfectly stable on one
    # machine and completely unstable across machines -- CI has a different core
    # count -- so a ratio calibrated here would be systematically wrong there.
    #
    # It cancels in the ratio only if the reference and the scenarios are
    # parallelised to the SAME degree, and they need not be: the reference works
    # on 96-element vectors that no BLAS bothers to thread, while a scenario
    # solve touches larger arrays that one might. So rather than assume it, the
    # run measures both factors and says so. If they diverge the ratio is not a
    # pure work ratio any more and the budget below is not portable -- which is
    # a thing to be told, loudly, not to discover as a mystery failure on a
    # runner with a different core count. Pinning OMP_NUM_THREADS and
    # OPENBLAS_NUM_THREADS to 1 makes both factors 1 and the question go away.
    _ref_parallel = calibration.parallelism
    _solve_parallel = (
        sweep_solve_ms / sweep_solve_thread_ms if sweep_solve_thread_ms > 1e-9 else 1.0
    )
    print(
        f"  thread factor (process CPU / this-thread CPU): reference "
        f"{_ref_parallel:.3f}, scenarios {_solve_parallel:.3f} -- these must "
        f"match for the ratio above to be a pure work ratio that travels to "
        f"another machine"
    )
    R.check(
        "the reference and the scenarios are parallelised alike, so the thread "
        "factor cancels in the ratio",
        abs(_ref_parallel - _solve_parallel) <= 0.25 * max(_ref_parallel, 1.0),
        f"reference runs at {_ref_parallel:.2f} threads' worth of CPU and the "
        f"scenarios at {_solve_parallel:.2f}; the ratio then carries a thread "
        f"factor that will differ on a machine with another core count. Pin "
        f"OMP_NUM_THREADS=1 and OPENBLAS_NUM_THREADS=1 for this suite, or "
        f"recalibrate STRESS_SOLVE_RATIO and STRESS_SWEEP_RATIO on this machine",
    )

    # Not redundant, whatever it looks like. A CPU-time budget measures work
    # done, so it is blind to a regression that makes the solver WAIT rather
    # than compute -- a lock held across a solve, an I/O stall, a retry loop
    # with a sleep in it, a solve that never converges and never returns. Those
    # consume no CPU and would sail through every check above while making the
    # gate take an hour longer. The wall clock is the only thing that sees them,
    # which is why this ceiling stays on the wall clock and stays in the file.
    timing_check(
        "no scenario hits the absolute pathological-solve ceiling",
        not pathological,
        f"wall-clock ceiling {SOLVE_CEILING_MS:.0f} ms: " + "; ".join(pathological),
    )


    # ===========================================================================
    # Economics: the claims the integration makes
    # ===========================================================================
    R.section("Economics")


    def thermostat_cost(run: dict) -> tuple[float, ThermalState]:
        """What a plain setpoint-holding thermostat spends from the same initial state, and its end state."""
        power, end = run["optimizer"]._compute_baseline_power(
            WeatherSeries(outdoor_temps=run["outdoor"], wind_speeds=run["wind"],
                          precipitation=run["rain"], solar_radiation=run["solar"]),
            run["initial"], DT, start=run["initial"],
        )
        return float(np.sum(run["prices"] * np.asarray(power) * DT)), end


    for season in ("winter", "winter_extreme", "shoulder"):
        run = case(season=season, two_zone=False, dhw=False)
        result = run["result"]
        baseline, base_end = thermostat_cost(run)
        opt = run["optimizer"]
        params = opt.model.params
        cop_end = opt.model.compute_cop(float(run["outdoor"][-1]))
        stored_credit = (
            (result.slab_temp_trajectory[-1] - base_end.slab_temperature) * params.slab_thermal_mass
            + (result.room_temp_trajectory[-1] - base_end.room_temperature) * params.room_thermal_mass
        ) / cop_end * float(run["prices"][-1])
        net_cost = result.predicted_cost - stored_credit
        R.check(
            f"{season}: cheaper than holding the setpoint",
            net_cost < baseline,
            f"{net_cost:.2f} vs {baseline:.2f} (raw {result.predicted_cost:.2f}, stored credit {stored_credit:+.2f})",
        )

    # With a flat price curve there is nothing to arbitrage, so the optimizer
    # should not be *worse* than a thermostat -- but neither should it claim a
    # large saving, which would mean it is simply running colder.
    flat = case(season="flat", two_zone=False, dhw=False)
    R.check(
        "a flat price curve produces no fictitious saving",
        flat["result"].savings_percentage < 35.0,
        f"claimed {flat['result'].savings_percentage:.1f}%",
    )
    R.check(
        "a flat price curve still respects comfort",
        comfort_violation(flat) <= COMFORT_TOLERANCE_DEGREE_HOURS,
        f"{comfort_violation(flat):.2f} degree-hours",
    )

    # More price spread must buy more saving. If it does not, the optimizer is not
    # actually responding to price.
    spread_savings = {}
    for season in ("flat", "winter", "winter_extreme"):
        run = case(season=season, two_zone=False, dhw=False)
        prices_arr = np.asarray(run["result"].prices)
        spread = float(prices_arr.max() - prices_arr.min())
        spread_savings[season] = (spread, run["result"].savings_percentage)

    R.check(
        "a wider price spread yields a larger saving",
        spread_savings["winter_extreme"][1] > spread_savings["winter"][1]
        > spread_savings["flat"][1],
        ", ".join(
            f"{k}: spread {v[0]:.2f} -> {v[1]:.0f}%" for k, v in spread_savings.items()
        ),
    )

    # Comfort weight is the money/degrees exchange rate, and the README publishes
    # a table of what it buys. That table is the contract, so it is what gets
    # checked -- over the documented range, where the signal is far larger than the
    # solver noise discussed below.
    # One case, four re-optimizations. It used to build the case inside the
    # loop, which solved it a fifth, sixth, seventh and eighth time and read
    # none of those four results -- the loop wants the case's model, config
    # and inputs, never its plan. The config is COPIED rather than mutated
    # in place: it is now shared with every other user of this scenario, and
    # leaving comfort_weight at 40 behind would silently change them.
    comfort_curve = []
    _comfort_base = case(season="winter", two_zone=False, dhw=False)
    for weight in (5.0, 10.0, 20.0, 40.0):
        run = _comfort_base
        weighted = copy.copy(run["config"])
        weighted.comfort_weight = weight
        optimizer = HeatPumpOptimizer(run["model"], weighted)
        result = optimizer.optimize(inputs=solve_inputs(
            initial_state=run["initial"],
            prices=run["prices"],
            outdoor_temps=run["outdoor"],
            wind_speeds=run["wind"],
            precipitation=run["rain"],
            solar_radiation=run["solar"],
            start_time=START,
        ))
        comfort_curve.append(
            (weight, float(np.mean(result.room_temp_trajectory)),
             result.savings_percentage)
        )

    temps = [t for _, t, _ in comfort_curve]
    savings = [s for _, _, s in comfort_curve]
    R.check(
        "a higher comfort weight is warmer, across the documented range",
        all(a < b for a, b in zip(temps, temps[1:])),
        ", ".join(f"w={w:.0f}: {t:.2f}°C" for w, t, _ in comfort_curve),
    )
    R.check(
        "a higher comfort weight saves less, across the documented range",
        all(a > b for a, b in zip(savings, savings[1:])),
        ", ".join(f"w={w:.0f}: {s:.0f}%" for w, _, s in comfort_curve),
    )
    # The README's own table, reproduced. If this drifts, either the optimizer
    # changed or the documentation is now lying to users.
    documented = {5.0: (19.4, 53), 10.0: (19.8, 51), 20.0: (20.2, 49), 40.0: (20.4, 47)}
    drift = [
        f"w={w:.0f}: {t:.1f}°C/{s:.0f}% vs documented "
        f"{documented[w][0]}°C/{documented[w][1]}%"
        for w, t, s in comfort_curve
        if abs(t - documented[w][0]) > 0.15 or abs(s - documented[w][1]) > 2
    ]
    R.check("the README's comfort-weight table still holds", not drift, "; ".join(drift))

    # Solver noise, measured directly. The objective is non-convex -- the
    # comfort penalty is one-sided and the price signal creates several distinct
    # "charge here, coast there" patterns that are each locally optimal -- so a
    # meaningless perturbation can in principle drop the solver into a different
    # basin. This used to be measured between comfort weights 2 and 5, on the
    # observation that nearby weights differ only by basin noise (~1%). The
    # v3.8.0 wind-default correction gave the comfort trade room to be real:
    # weight 2 vs 5 now buys 0.3 K of average warmth for 17% of cost, and even
    # 5 vs 5.25 moves 0.7 kWh of genuine energy, so no weight pair isolates
    # noise from signal any more. An economically nil perturbation does: a
    # ±1e-6 wobble on the prices changes the optimal cost by nothing a user
    # could ever see, so whatever it moves is pure solver instability.
    adjacent = []
    for scale in (0.0, 1.0):
        # Same case both times, by construction: the wobble is the only
        # thing that differs, which is the whole point of the measurement.
        # Rebuilding it inside the loop also re-solved it twice over,
        # unread.
        run = case(season="winter", two_zone=False, dhw=False)
        optimizer = HeatPumpOptimizer(run["model"], run["config"])
        wobble = np.where(np.arange(run["n"]) % 2 == 0, 1e-6, -1e-6) * scale
        result = optimizer.optimize(inputs=solve_inputs(
            initial_state=run["initial"],
            prices=run["prices"] + wobble,
            outdoor_temps=run["outdoor"],
            wind_speeds=run["wind"],
            precipitation=run["rain"],
            solar_radiation=run["solar"],
            start_time=START,
        ))
        adjacent.append(result.predicted_cost)
    R.check(
        "solver noise under an economically nil perturbation stays small",
        abs(adjacent[0] - adjacent[1]) / max(adjacent) < 0.02,
        f"{adjacent[0]:.2f} vs {adjacent[1]:.2f}",
    )

    # The capacity tariff must actually flatten the peak it is priced against.
    plain = case(season="winter", two_zone=True, dhw=True)
    tariffed = case(season="winter", two_zone=True, dhw=True, tariff=True)
    plain_peak = plain["result"].projected_peak_kw
    tariff_peak = tariffed["result"].projected_peak_kw
    R.check(
        "a capacity tariff lowers the projected peak",
        tariff_peak <= plain_peak + 1e-6,
        f"{plain_peak:.2f} kW -> {tariff_peak:.2f} kW",
    )
    R.check(
        "and does not wreck comfort doing it",
        comfort_violation(tariffed) <= COMFORT_TOLERANCE_DEGREE_HOURS,
        f"{comfort_violation(tariffed):.2f} degree-hours",
    )

    # A cycling cost must reduce cycling.
    smooth = case(season="winter", two_zone=False, dhw=True, cycling=3.0)
    rough = case(season="winter", two_zone=False, dhw=True, cycling=0.0)
    R.check(
        "a cycling cost reduces compressor starts",
        smooth["result"].compressor_starts <= rough["result"].compressor_starts,
        f"{rough['result'].compressor_starts} -> {smooth['result'].compressor_starts}",
    )

    # PV surplus must pull consumption into the surplus hours.
    sunny = case(season="shoulder", two_zone=False, dhw=True, pv=True)
    R.check(
        "PV surplus is self-consumed",
        sunny["result"].pv_self_consumed_kwh > 0.0,
        f"{sunny['result'].pv_self_consumed_kwh:.2f} kWh",
    )

    # A better heat pump must never leave the house worse off. It is tempting to
    # assert simply that it costs less, and that was the check here until v3.9.0 --
    # but it is not an invariant of an optimizer that values comfort, and it fails
    # for a legitimate reason.
    #
    # `winter_typical` has a six-hour cheap night block, which is exactly 24
    # quarter-hour steps; both plans saturate it, so both buy 36.00 kWh and both
    # spend 23.28 SEK. What the efficient pump does with that identical energy is
    # deliver more heat: the same money buys a house 0.95 K warmer on average and
    # 1.21 K warmer at its coldest. Efficiency is converted into whichever of
    # money or comfort the user's `comfort_weight` says is worth more, and here
    # the price structure means the cheap window binds before the money does.
    #
    # So the honest invariant is dominance: never worse on either axis, and
    # strictly better on at least one.
    efficient = case(season="winter", two_zone=False, dhw=False, cop_scale=1.4)
    standard = case(season="winter", two_zone=False, dhw=False, cop_scale=1.0)


    def _warmth(run):
        """Mean indoor temperature the plan actually delivers."""
        result = run["result"]
        series = [
            s
            for s in (result.upper_temp_trajectory, result.lower_temp_trajectory)
            if s
        ] or [result.room_temp_trajectory]
        return float(np.mean([np.mean(np.asarray(s)[1:]) for s in series]))


    _eff_cost = efficient["result"].predicted_cost
    _std_cost = standard["result"].predicted_cost
    _eff_warm, _std_warm = _warmth(efficient), _warmth(standard)
    R.check(
        "a more efficient heat pump is never worse, and is better somewhere",
        _eff_cost <= _std_cost + 1e-6
        and _eff_warm >= _std_warm - 1e-6
        and (_eff_cost < _std_cost - 1e-6 or _eff_warm > _std_warm + 1e-6),
        f"cost {_std_cost:.2f} -> {_eff_cost:.2f}, "
        f"mean indoor {_std_warm:.2f} -> {_eff_warm:.2f} °C",
    )

    # A leakier house must cost more than a tight one, all else equal.
    tight = case(season="winter", building="light_new", dhw=False)
    leaky = case(season="winter", building="heavy_old", dhw=False)
    R.check(
        "a leakier, larger house costs more to heat",
        leaky["result"].predicted_cost > tight["result"].predicted_cost,
        f"{tight['result'].predicted_cost:.2f} vs {leaky['result'].predicted_cost:.2f}",
    )


    # ===========================================================================
    # Edge conditions
    # ===========================================================================
    R.section("Edge conditions")

    edges = {
        "very cold start": dict(
            season="winter", state={"room_temperature": 10.0,
                                    "upper_floor_temperature": 10.0,
                                    "lower_floor_temperature": 10.0,
                                    "slab_temperature": 11.0}),
        "overheated start": dict(
            season="summer", state={"room_temperature": 30.0,
                                    "upper_floor_temperature": 30.0,
                                    "lower_floor_temperature": 30.0}),
        "empty tank": dict(season="winter", state={"dhw_temperature": 10.0}),
        "boiling tank": dict(season="winter", state={"dhw_temperature": 70.0}),
        "legionella overdue": dict(
            season="winter", state={"dhw_hours_since_legionella": 400.0}),
        "collapsed comfort band": dict(
            season="winter",
            config={"min_temperature": 21.0, "target_temperature": 21.0,
                    "max_temperature": 21.0}),
        "enormous band": dict(
            season="winter",
            config={"min_temperature": 5.0, "max_temperature": 35.0}),
        "tiny pump": dict(season="winter", config={"heat_pump_max_power": 0.5}),
        "huge pump": dict(season="winter", config={"heat_pump_max_power": 40.0}),
        "tiny tank": dict(season="winter", config={"dhw_tank_volume": 20.0}),
        "enormous tank": dict(season="winter", config={"dhw_tank_volume": 2000.0}),
        "no demand windows": dict(season="winter", config={"dhw_windows": ""}),
        "all-day window": dict(season="winter", config={"dhw_windows": "00:00-24:00"}),
        "six hour horizon": dict(season="winter", hours=6),
        "48 hour horizon": dict(season="winter", hours=48),
        "negative prices": dict(season="summer_negative"),
        "external heat": dict(
            season="winter", state={"external_heat_active": True,
                                    "dhw_temperature": 60.0}),
    }

    edge_failures = 0
    for label, spec in edges.items():
        try:
            run = case(**spec)
        except Exception as err:  # noqa: BLE001 - a crash is the finding
            edge_failures += 1
            print(f"  FAIL {label}: raised {type(err).__name__}: {err}")
            continue
        problems = check_invariants(label, run)
        if problems:
            edge_failures += 1
            print(f"  FAIL {label}")
            for p in problems:
                print(f"         {p}")

    R.check(
        f"all {len(edges)} edge conditions produce a sound plan",
        edge_failures == 0,
        f"{edge_failures} failed",
    )

    # A pump that physically cannot keep up must still produce its best effort
    # rather than an infeasible or nonsensical plan.
    tiny = case(season="winter", config={"heat_pump_max_power": 0.5}, dhw=False)
    R.check(
        "an undersized pump runs flat out rather than giving up",
        float(np.mean(tiny["result"].power_schedule)) > 0.3,
        f"mean {float(np.mean(tiny['result'].power_schedule)):.3f} kW of 0.5 kW",
    )

    # Negative prices mean being paid to consume; the plan should take some.
    negative = case(season="summer_negative", dhw=True)
    cheapest = float(np.min(negative["result"].prices))
    if cheapest < 0:
        total = np.asarray(negative["result"].power_schedule) + np.asarray(
            negative["result"].dhw_power_schedule or 0.0
        )
        negative_steps = np.asarray(negative["result"].prices) < 0
        R.check(
            "negative prices are exploited rather than ignored",
            float(np.sum(total[negative_steps])) > 0.0,
            "nothing was consumed while being paid to consume",
        )

    # External heat must suppress discretionary electric hot water. The
    # suppression only zeroes planned DHW steps inside its 2 h coasting horizon,
    # and only where coasting on nothing would still meet the requirement — so
    # the energy it can remove is by construction DISCRETIONARY: pre-heating
    # ahead of a window, never a run the floor is forcing. The scenario has to
    # put exactly that kind of power in the first two hours, which is why the
    # guard below exists: a pair of already-hot tanks would produce
    # byte-identical plans and a check that can never fail.
    #
    # The default windows do it. START is midnight and the first window opens at
    # 06:00, so the first two hours are the night trough (0.62 SEK against a
    # 2.85 peak) and a tank three degrees under its charge limit pre-buys there
    # for the morning — 3.1 kW of it — while coasting alone still clears the
    # floor, so the fire can take all of it away.
    #
    # A window opening AT t=0 was used here until v5.1.10 and no longer works.
    # With the disinfection temperature out of `dhw_max_temp` the everyday
    # ceiling is the user's 55 °C charge limit, so a tank starting at 52 °C
    # inside a demand window has three degrees of headroom rather than eight:
    # it is already above the floor, and the plan buys later in the window
    # instead of immediately. Baseline and fire then both plan 0.00 kW in the
    # first two hours and the suppression check measures nothing — which is
    # precisely what the guard caught.
    _fire_spec = dict(season="winter")
    with_fire = case(
        **_fire_spec, state={"external_heat_active": True, "dhw_temperature": 52.0}
    )
    without_fire = case(**_fire_spec, state={"dhw_temperature": 52.0})
    _horizon_steps = int(round(2.0 / DT))
    _fire_early = float(np.sum(with_fire["result"].dhw_power_schedule[:_horizon_steps]))
    _base_early = float(
        np.sum(without_fire["result"].dhw_power_schedule[:_horizon_steps])
    )
    R.check(
        "the baseline scenario plans electric hot water inside the 2 h horizon",
        _base_early > 1e-6,
        f"only {_base_early:.2f} kW planned; the suppression check would be vacuous",
    )
    R.check(
        "an external heat source suppresses electric hot water",
        _fire_early < _base_early - 1e-6,
        f"first 2 h: {_base_early:.2f} -> {_fire_early:.2f} kW (no suppression)",
    )
    R.check(
        "suppression lowers total electric DHW energy, not just moves it",
        float(np.sum(with_fire["result"].dhw_power_schedule))
        < float(np.sum(without_fire["result"].dhw_power_schedule)) - 1e-6,
        f"{float(np.sum(without_fire['result'].dhw_power_schedule)):.2f} -> "
        f"{float(np.sum(with_fire['result'].dhw_power_schedule)):.2f}",
    )


    sys.exit(R.close("STRESS CHECKS"))
