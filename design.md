# Design: R11-RECUT-cop-ask-band (round 11, size L), revision 1: STOP

Architect note, extended (`dev/governance/roles/designer.md`). Base
69c36b44489d7f647ab64725fc361f0b33a6f4a2 (origin/main at dispatch). Predecessor
R11-OUTSIDE-COP-SOURCE: PR #4013, open, head 051d0440bf (merge base
7c9ffb609d). It touches none of `accuracy.py` and only the store, lift-watch and
diagnostics hunks of `coordinator.py`, so nothing this note reads. Shape source:
design/R11-SEAM-learners revision 3 section 9, approved at c47e10a137. Option C
merged as 95e30c6d40 (#4009), an ancestor of the base. Linux, venv-ci python3,
`OPENBLAS_CORETYPE=Haswell`, one thread.

## 0. The stop

**The finding does not reproduce on the closed twin that option C built, so A has
no failing test (designer.md: "Behaviour you cannot state precisely enough for
a failing test: a stop").**

Finding c25b53cc is open-loop. `repriced_heat1.2_true_0.8_x672` reads
`0/672_scale=1.000 ... verdict=pending` at this base: it learns nothing. Its
closed twin `closed_h3_true_0.8_x672` (cop_duty_floor.py:464) reads
`624/672_scale=0.800 ... probes=2 ... verdict=pending`. That is the true COP,
learned without A. The probe's verdict stays pending, but no fold waits on it.
The window's evidence (`draw_range.ask_evidence`) identifies the pump. The
production plan's own first steps vary: zero on 25 ticks, p1 0.617 kW, p99
4.006 kW. That is wider than `FOLLOW_ASK_SPAN`, so the evidence reads `follows`
on 1059 of 1312 reads, first at tick 57. The scale is at 0.812 by tick 100.

This is not the fixture's start transient. With 200 un-counted warm-up solves
before tick 0, the row still reads `645/672 0.800`: evidence `follows` 1078 of
1317, zero on 24 ticks, p1 0.996 kW, p99 3.953 kW. Enumerator: the spike in
`## Figures`.

The controls hold, so the window path is not reading noise:
- `closed_h3_selfset_2.2_x672` reads `2/672_scale=1.002`: a self-setting pump
  is not mis-learned.
- `closed_h3_true_1.0_x672` reads `70/672_scale=1.000`: unbiased.
- The open-loop row still reproduces the finding. Its asks are a fixed heat
  over the scale, and `flat()` holds them within ±2 %. The finding is a property
  of that drive, not of a planner.

A would move plan steps off the optimum, the cost section 9 states. Its stated
acceptance ("the closed twin ... leaves pending under A") would be bought on a
row whose learned scale is already right. That is a behaviour change no
reproducing finding names. Two things can unblock it; this seat decides
neither:
1. A closed fixture, built by the fixer as step 2's failing test, on which the
   production plan's asks stay inside the window's span and the heat-led
   install still fails to learn. For example a long horizon on flat demand, or
   a price shape the owner names as typical. Then A dispatches on that row as
   its control, with sections 3-6 below.
2. Or the owner rules that the probe's verdict itself must leave pending (an
   ASK_FOLLOWS latch, not the learned scale), which the four nulls below test.

Option A's owner gate is also unmet. `dev/programme/RULINGS.md` at the base
holds only the 2026-11-18 ruling (carry 182 kept in round 11), not the
2026-11-21 ruling that section 9 records as relayed: **pending owner
confirmation**.

## 1. Findings and harnesses read

- c25b53cc (carry 0); 4a5e147b (carry 1); dr4-a2 (carry 2); #3760.
- `dev/audit/harnesses/cop_duty_floor.py`: `ClosedLoop.ask` (:201-213) passes
  no limits. `run(..., closed=True)` draws `asked x scale / true`.
- `dev/audit/harnesses/cop_dither_fabric.py`.
- Code at the base, lines below.

## 2. Owning seam (unchanged, if unblocked)

`accuracy.py` owns the decision: the probe's level, the reference ask and
whether a row was excited. `coordinator.py` carries the band. `optimizer.py`
reads one optional field and owns nothing. No second owner.

## 3. Shape, with four corrections from the code read

Section 9 stands except where the base contradicts it.
- **Comfort is soft.** optimizer.py:4607 says "The comfort and tank floors are
  *soft* penalties". There is no comfort-feasible box to clip against. "Comfort
  wins" rides the breach test of `_safety_release_steps` (optimizer.py:5327).
  If the banded solve breaches `temp_min_bounds`, the band is dropped and solved
  once more. That is one extra solve, on breaching banded cycles only.
- **The floor dies in `_run_bounds`** (optimizer.py:557-570). That function
  re-pins every on-step to (min(floor, high), high) through
  `_apply_pins_to_bounds`. The band's floor applies at every
  `_apply_pins_to_bounds(` call (§5, E2), not only the scope's box. The cap
  rides `_build_space_power_caps` (optimizer.py:4924). A band forces the
  `power_caps` array into existence there, so the None path stays the only
  byte-identical one.
- **No report-back field.** A row's `asked_kw` is `_commanded_power`
  (coordinator.py:4935), space plus hot water. So the accuracy module tells an
  excited row by comparing that ask with the level it owed for the row's slot.
  A row off its level by more than the action's write rounding is taken as an
  unread slot (`ScaleDither.take`'s hold), never as a pair row. That covers the
  comfort drop, a DHW share, an observed-mode zeroing and a second solve in one
  cycle. `OptimizationResult` gains nothing.
- **Absolute, take-once band.** The level is in kW: the reference ask (the
  `asked_kw` of the row that opens the pair) spaced as `ScaleDither.levels`
  (accuracy.py:969) spaces the scale. The clamps are `power_floor_kw(draw,
  params)` and `max_electrical_power`, in place of `COP_SCALE_MIN`/`MAX`. The
  band is that level as both bounds. `MeasuredCop` holds it, not persisted.
  `_solve_record`'s `SolveLimits(` (coordinator.py:6167) takes it once and
  clears it. `_whatif_solve`'s (coordinator.py:11071) never reads it. A
  frozen or unread cycle therefore solves with None. Under A, `owed_scale`
  (accuracy.py:1334) returns `base` once and then None, and the dither's step
  in `ScaleProbe._owed` picks the ask level instead.

Data flow: fold (coordinator.py:5276) → MeasuredCop owes a band → `_solve_record`
→ `SolveLimits` → caps and the pin sites → plan step 0 → the next fold's
`CopInterval.asked_kw` → `ScaleDither.take`.

## 4. Alternatives (lost on the code)

- A relative band applied to the unbanded optimum: two solves per cycle, and the
  optimizer would hold the excitation rule (a second owner).
- A clipped flag on `OptimizationResult`: a second optimizer interface for a fact
  the row's ask already carries.
- A hard comfort box: changes every solve; none exists to reuse.
- The band on a coordinator attribute: `coordinator_attrs` takes the growth;
  `MeasuredCop` already holds the probe's state.
- Option B (planner owner): lost in section 9, on ownership.

## 5. Sibling sites

- E1 `git grep -n 'owed_scale\|ScaleDither\|\.levels(' -- custom_components dev/audit/harnesses tests`:
  every reader of the scale dither. Under A, the open-loop rows of both
  harnesses must honour the band (their ask pinned to it) or they stop
  exciting. Each such row's figure moves, and the move is named.
- E2 `grep -n '_apply_pins_to_bounds(\|_build_space_power_caps(' custom_components/heatpump_optimizer/optimizer.py`:
  569, 600 and 5640 for the floor, 4597 for the cap.
- E3 `grep -n 'SolveLimits(' custom_components/heatpump_optimizer/coordinator.py`:
  6167 (band) and 11071 (None).
- #3907 (fix/r11-outside-start-approach, 9d313a333f) adds
  `MeasuredCop.judge_floor(..., approach)` refusing inside a run's learned
  approach. A banded high step that starts a run is refused there and its slot
  is held. Re-read at its merge.

## 6. Evidence plan (on unblock)

- Failing test, `dev/audit/harnesses/cop_duty_floor.py`: the unblocking closed
  row of §0, unlearned at the base. `ClosedLoop.ask` passes the owed band in
  `SolveLimits`.
- Nulls:
  1. `ScaleDither.levels` returns base twice: pending, and every plan equals
     the no-band plan.
  2. `closed_h3_true_1.0_x672`: follows, scale 1.000.
  3. `closed_h3_selfset_2.2_x672`: does_not_follow.
  4. §3.5 of the R11-SEAM-learners note: `dither_true0.8_*` reach their
     `gate_off_*` twins' samples with tallies equal to `null_dither0_*`.
- `tests/features.py`:
  - `owed_scale` returns the base on an excited cycle (item 9b3d1e33).
  - An off-level row joins no pair.
  - The band is taken once; the what-if solve sees None.
- `tests/golden.py`: None byte-identical, so no claim is expected; a moved
  fixture is claimed (CLAUDE.md rule 3).
- Mutation targets: the off-level check in `take`, the `_owed` base return, the
  floor at each E2 site, the cap, and the breach drop.

## 7. Hot files, order, carries

`accuracy.py`, `coordinator.py`, `optimizer.py`. After R11-OUTSIDE-COP-SOURCE
(#4013, then its part 2, which widens `_admits` to a COP sensor: no probe and
no band there). Open heads touching `optimizer.py` at the base, each merging
first:
- #3907 (also `accuracy.py` and `coordinator.py`, the lines of §3)
- #4014 (36ee0cea99)
- #4037 (b8d6ae0b31)

Carries owed: 0 (§0, stopped), 1 and 2 (`## Figures`, re-taken). #3760 stays
open; it does not close on a stop.

## Figures

At the base, `PYTHONPATH=tests/hastub:custom_components:tests python3 dev/audit/harnesses/cop_duty_floor.py`:
114 RESULT lines, rc 0. `cop_dither_fabric.py`: 32 RESULT lines, rc 0.

Carry 2 (design/R11-OUTSIDE-SELF-SETTING-PUMP section 1, d9100de781): every row
reads its snapshot.

| row | at the base |
|---|---|
| `sub_min_true_0.6_x1440` | 470/1440, 0.599, probes=1, follows |
| `sub_min_true_0.6_x384` / `_x480` | 0/384 / 0/480, 0.933, pending |
| `repriced_heat1.2_true_0.8_x672` | 0/672, 1.000, off5=20, probes=4, pending |
| `heatled_true_0.8_flat_x672` | 672/672, 0.800, probes=1, follows |
| `null_dither0_heatled_true_0.8` | 0/672, 1.000, band 0.000, pending |
| `null_dither0_selfset_2.2` | 0/672, 1.000, band 0.000, pending |
| `true_0.6_max_cycle_move` / `heatled_true_0.68_flat_max_cycle_move` | 0.292 / 0.308 |

Gap checks (that note's rule): `grep RESULT | grep selfset | grep -c verdict=follows`
reads 0 of 57 selfset rows. `grep RESULT | grep heatled | grep -c does_not_follow`
reads 0 of 8 heatled rows.

Carry 1 (fabric):

| row | house samples | refusal tally | its null |
|---|---|---|---|
| `dither_true0.8_2C` | 578 | 94 | 671, tally 1 |
| `dither_true0.8_9C` | 646 | 26 | 671, tally 1 |

Every `gate_off_*` row reads 671. `house_scale=1.1000` on every row.

Closed rows: `closed_h3_true_0.8_x672` 624/672 0.800, probes=2, pending, cpu 19 s.
`closed_h3_true_1.0_x672` 70/672 1.000, probes=4, pending. `closed_h3_selfset_2.2_x672`
2/672 1.002, probes=4, pending.

§0's spike, run as `python3 spike.py <warm> 0.8` from the repository root with
the PYTHONPATH above (it reads 625/672 at warm 0 where the harness row reads 624;
a one-tick difference from the wrapper, which does not move the verdict):

```python
import sys, collections, importlib.util
W, TRUE = int(sys.argv[1]), float(sys.argv[2])
spec = importlib.util.spec_from_file_location('cdf', 'dev/audit/harnesses/cop_duty_floor.py')
m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
import heatpump_optimizer.accuracy as acc
states, first, asks = collections.Counter(), {}, []
oi, oa, oe = m.ClosedLoop.__init__, m.ClosedLoop.ask, acc.ask_evidence
def init(self, c):
    oi(self, c)
    for _ in range(W): oa(self, c)
def ask(self, c):
    a = oa(self, c); asks.append(a); return a
def ev(d):
    s = oe(d); states[s] += 1; first.setdefault(s, len(asks)); return s
m.ClosedLoop.__init__, m.ClosedLoop.ask, acc.ask_evidence = init, ask, ev
st = {}; r = m.run(m.flat(672, None), true=TRUE, closed=True, stats=st)
nz = sorted(a for a in asks if a > 0.05)
print(W, r, st, dict(states), first, len(asks) - len(nz), nz[len(nz)//100], nz[99*len(nz)//100])
```

### Notes for the fixer

- Do not dispatch on this note: §0's stop stands until one of its two
  unblocks lands and the owner gate is in `dev/programme/RULINGS.md`. Carry: R11-RECUT-cop-ask-band
- On unblock, a re-cut of §3 is owed against the then merge base: re-run E1-E3
  and re-read #3907, #4013 and its part 2. Carry: R11-RECUT-cop-ask-band
- The off-level tolerance is the action's write rounding, measured, not a
  fraction of `FOLLOW_SLOPE_MIN`; a partial clip biases the contrast toward
  ignored. Carry: R11-RECUT-cop-ask-band
