STATUS: BLOCKED the sound fix is outside the owning seam: re-referencing the stop memory (any form tried) leaves 10 of 12 supply grid cells above one start; the restarts come from the loop winding a flow target down towards a supply temperature it does not read

# R12 pre-work, issue #4403 (D16-k2-2)

- Base SHA: `346ae68de9e2cdf7ddaffe199717bb5b7afb1b34` (origin/main at 2026-12-19T20:59:14Z).
- Head SHA: the commit that adds this file; it changes no production code.
- Harness: `$EXPORT/dev/audit/rounds/round12pre/D16/k2/m4_effect.py` from `refs/heads/r12pre/find/D16-k2` at `6145088dca516b02d0723536ff2c3fa3234d647d`, sha1 `4dc44c81c9802330c0f556b91a4afde17d05cd9e`, run from the repo root with `PYTHONPATH=tests/hastub:custom_components`.
- PROOF line: none. No fix was made, so there is no mutation proof.

## Harness at the base: it reproduces

`--cell a --ki 0.04`:

| arm | a_starts | a_stop_gap_k | a_mean_kw_steps_3_9 |
|---|---|---|---|
| unperturbed | 5 (plan 1) | -4.6 K | 2.317 |
| `--perturb nofeedback` | 1 | None | 3.544 |
| null `--ki 0.2` | 1 | None | 2.42 |

`--cell grid`, supply arm. Starts per cell, in the harness's order: Ki 0.04/0.08/0.2 x stop margin 0.5/2 K x entity step 0.1/0.5. The plan has 1 run in every cell.

| arm | starts per cell | cells with starts > 1 |
|---|---|---|
| loop on | 6 6 5 5 8 8 2 2 11 11 1 1 | 10 of 12 |
| `--perturb nofeedback` | 4 3 1 1 4 3 1 1 1 1 1 1 | 4 of 12 |

The return arm is unchanged by every variant below: 1 of 12 cells above one start (Ki 0.2, margin 0.5, step 0.1: 2 starts).

## What was measured: the suggested fix does not clear the grid

Each variant was applied in memory by a scratch driver, which patches `pump_arbiter._note_stop` and `_feedback_bounds` and then runs the harness with `runpy`. No production file was edited.

- `none`: no stop bound. This is the judge's no-op `_note_stop`.
- `abs`: the issue's suggestion. The stop memory is the loop target that stopped the run plus `FEEDBACK_STOP_MARGIN_K`, kept as the maximum over stops, and later targets stay above it.
- `switch`: the inlet-referenced bound where the gap is positive, else `abs`.
- `both`: `abs`, plus the inlet bound where the gap is positive.
- `base` / `half`: the gap referenced to today's open-loop target (base - sent_c). The bound is base - gap + margin, or base - gap/2.
- `basefull`: after a loop-caused stop, the loop never writes below base.

| variant | cell a starts | supply grid starts per cell | cells > 1 |
|---|---|---|---|
| base code | 5 | 6 6 5 5 8 8 2 2 11 11 1 1 | 10 |
| none | 2 | 6 6 3 2 8 8 2 2 11 11 1 1 | 10 |
| abs | 2 | 6 6 2 2 8 8 2 2 11 11 1 1 | 10 |
| switch | 2 | 6 6 2 2 8 8 2 2 11 11 1 1 | 10 |
| both | 2 | 6 6 2 2 8 8 2 2 11 11 1 1 | 10 |
| base | 5 | 6 6 5 5 8 8 2 2 11 11 1 1 | 10 |
| half | 5 | 6 6 5 5 7 7 2 2 8 8 1 1 | 10 |
| basefull | 2 | 5 5 2 2 2 6 2 2 2 2 1 1 | 10 |

The suggestion (`abs`) takes cell a from 5 starts to 2, and the stop gap is no longer negative. In the grid it changes only the Ki 0.04, margin 2 K cells, so it does not meet the issue's own acceptance: one planned run gives one start. That acceptance comes from L3 and from the issue's "Suggested fix".

## Cause, as traced

The traces are per-minute logs of power, the written target and the supply, from the harness's `Pump.log`. They are for Ki 0.08, stop margin 0.5 K, entity step 0.5 K.

1. Every post-hoc memory allows at least one loop-caused stop. Its form decides only what happens after that stop, so no change to `_note_stop` can make the first run's start count 1.
2. On a supply-controlled pump, the loop's lowest write is bounded against the return inlet: `inlet - FEEDBACK_DOWN_K` in `_feedback_bounds`. That bound follows the `FEEDBACK_DOWN_K` comment, which models a controller that stops on its inlet. A supply controller stops once its supply passes target plus its margin, or once it sits at the modulation floor with the supply above the target. The supply is the inlet plus the lift at the running power, and the arbiter does not read it on this install, which has a return sensor only.
3. The trace shows the mechanism. The pump runs at P (4 kW, above the booked 2.5 kW), so the loop winds the target down 0.5 K at a time. The rising supply meets the falling target, and the pump's integrator cannot unwind before the supply passes target + 0.5 K, so the pump stops. After the stop the run resets to base, the pump restarts, and the cycle repeats every 14-22 minutes.
4. Holding the loop at or above base after a stop (`basefull`) still gives 6 starts in one cell. There the open-loop base itself is met by a supply that is still rising. The `nofeedback` arm shows the same open-loop restarts in 4 of 12 cells.

## What round 12 must decide before a fixer can proceed

The sound fix bounds a flow target's downward wind-down by the controlled temperature, not by the return inlet. These are the candidates, and each is a design decision beyond `_note_stop`/`_feedback_bounds`:

- A supply-temperature rung for the loop's lower bound, where a supply sensor is configured, or the modulation-floor set-point (`_floor_on_c`, inlet plus the minimum lift) as the floor of the loop's writes on a flow target.
- A declared control variable (supply or inlet) for the installed controller. Today `space_setpoint_unit` says what the number means, not what the controller compares it to. The `FEEDBACK_DOWN_K` comment cites a firmware that stops on its inlet.

Either one changes `pump_arbiter`'s feedback model, so it is a design item for round 12's architect plan (designer.md), not a stop-memory patch. Re-referencing the stop memory to the stopping target (`abs`) is a correct but partial change: it removes the negative gap and the 5-to-2 effect in cell a, and it should land together with the design, not alone.

Tests run: none in the tree. Only the harness and the scratch drivers below were run. No budget, policy or version file was touched.

## Scratch drivers (reproduce the table)

Save these drivers outside the tree, then run them from the repo root:
`PYTHONPATH=tests/hastub:custom_components VARIANT=<v> python3 variant.py $EXPORT/dev/audit/rounds/round12pre/D16/k2/m4_effect.py --cell grid` (or `--cell a --ki 0.04`).
Use `variant.py` for none/abs/switch/both and `variant2.py` for base/half/basefull.

variant.py (sha1 4b8b9977c2b00354686ea9520dfb634b28d4bfc5):

```python
import os, sys, runpy
sys.path.insert(0, "custom_components")
from heatpump_optimizer import pump_arbiter as pa
V = os.environ["VARIANT"]
M = pa.FEEDBACK_STOP_MARGIN_K
orig_bounds = pa._feedback_bounds
def note_stop(held, rec, inlet, base):
    if rec.sent_c is None or rec.sent_c >= base:
        return
    gap = inlet - rec.sent_c
    held.stop_gap_k = gap if held.stop_gap_k is None else min(held.stop_gap_k, gap)
    t = rec.sent_c + M
    f = getattr(held, "_floor", None)
    held._floor = t if f is None else max(f, t)
def bounds(held, rec, inp, inlet):
    g = held.stop_gap_k
    held.stop_gap_k = None
    lo, hi = orig_bounds(held, rec, inp, inlet)
    held.stop_gap_k = g
    extra = []
    f = getattr(held, "_floor", None)
    if f is not None:
        if V == "abs": extra = [f]
        elif V == "switch": extra = [inlet - g + M] if g > 0 else [f]
        elif V == "both": extra = [f] + ([inlet - g + M] if g > 0 else [])
        elif V == "none": extra = []
    return (max([lo] + extra), hi)
pa._note_stop, pa._feedback_bounds = note_stop, bounds
sys.argv = [sys.argv[1]] + sys.argv[2:]
runpy.run_path(sys.argv[0], run_name="__main__")
```

variant2.py (sha1 0437bc4d3515dfb8aad86f938f5014150b836591):

```python
import os, sys, runpy
sys.path.insert(0, "custom_components")
from heatpump_optimizer import pump_arbiter as pa
V = os.environ["VARIANT"]; M = pa.FEEDBACK_STOP_MARGIN_K
orig_bounds, orig_fb = pa._feedback_bounds, pa._feedback
def fb(held, inp, now, base, on):
    held._base = base
    return orig_fb(held, inp, now, base, on)
def note_stop(held, rec, inlet, base):
    if rec.sent_c is None or rec.sent_c >= base:
        return
    g = base - rec.sent_c
    held.stop_gap_k = g if held.stop_gap_k is None else min(held.stop_gap_k, g)
def bounds(held, rec, inp, inlet):
    g = held.stop_gap_k; held.stop_gap_k = None
    lo, hi = orig_bounds(held, rec, inp, inlet); held.stop_gap_k = g
    if g is None: return lo, hi
    b = held._base
    extra = {"base": b - g + M, "basefull": b, "half": b - g/2}[V]
    return max(lo, min(extra, hi)), hi
pa._note_stop, pa._feedback_bounds, pa._feedback = note_stop, bounds, fb
sys.argv = [sys.argv[1]] + sys.argv[2:]
runpy.run_path(sys.argv[0], run_name="__main__")
```
