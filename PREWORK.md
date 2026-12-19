STATUS: BLOCKED fix needs a design for the loop's down authority on an inlet-integrating controller (FEEDBACK_DOWN_K's stop-hysteresis rationale against level tracking; controller kind not observable); no in-seam retuning meets the property without multiplying starts

# R12 pre-work: issue #4402 (D16-k2-1)

- Base SHA (origin/main): `346ae68de9e2cdf7ddaffe199717bb5b7afb1b34` (measured 2026-12-19 20:57 UTC)
- Head SHA: the commit that adds this file (no production change)
- Harness: `dev/audit/rounds/round12pre/D16/k2/m4_effect.py` from `refs/heads/r12pre/find/D16-k2`
  at `6145088dca516b02d0723536ff2c3fa3234d647d`, sha1 `4dc44c81c9802330c0f556b91a4afde17d05cd9e`,
  copied into the base checkout at that path, run, then removed (not committed).

## Harness at the base: reproduces

`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12pre/D16/k2/m4_effect.py --cell a --cv return`

```
# a per-step mean measured space kW: [0.0, 0.0, 3.634, 4.0, 4.0, 3.921, 3.771, 3.674, 3.652, 3.653]
# a per-step written space set-points: [(25.0, 25.0), (25.0, 25.0), (40.5, 42.5), (37.5, 40.5), (34.5, 37.5), (34.0, 36.5), (36.5, 38.0), (38.0, 38.5), (39.0, 39.0), (39.0, 39.5)]
RESULT a_booked_kw=2.5 kW
RESULT a_mean_kw_steps_3_9=3.81 kW
RESULT a_steps_outside_0.25kW=8 steps
RESULT a_starts=1 runs
```

Perturbation `--perturb nofeedback`: `a_mean_kw_steps_3_9=4.0 kW` (the loop moves the metric).
These match the issue's numbers exactly.

`--cell grid` at the base: `grid_return_cells_outside_0.25kW=12 cells_of_12` (range 3.431-3.911 kW),
`grid_supply_cells_outside_0.25kW=0 cells_of_12` (range 2.317-2.423 kW), `grid_supply_cells_starts_gt_1=10`.

## Mechanism measured (per-minute trace, cell a, cv=return, Ki 0.08, entity step 0.5)

1. The run's start hold writes the open-loop base, 42.5 degC, on a 20 degC inlet. After the hold the
   loop descends from there at FEEDBACK_RATE_K_PER_MIN = 0.2 K/min; it first reaches the inlet bound
   at minute ~78, about 50 minutes later, and the controller sits at P = 4.0 kW throughout.
2. Once at the bound the target is `inlet - FEEDBACK_DOWN_K` (0.3 K), which `_bounded(..., lo=lo)` puts
   on the entity's 0.5 K grid at or above `lo`: the written value ranged from 0.15 K below to 0.2 K above
   the inlet (e.g. minute 141: inlet 39.34, write 39.5). The controller's mean error is about zero, so
   the draw plateaus at ~3.65 kW. With a 0.1 K grid the error is -0.3 K, so at Ki 0.08 the draw falls
   only 0.024 kW/min (grid step-0.1 cells: 3.43-3.70 kW).

## Candidates tried (in memory, harness `--cell grid`, both controlled temperatures)

Driver (below; run from the repo root with the harness in place): `V=<variant> PYTHONPATH=tests/hastub:custom_components python3 variants.py --cell grid`,
with V one of `none`, `prop3`, `prop6`, `prop10`, `downk1.0`, `prop6downk2.0`, `prop10downk3.0`. The seed row patched `_feedback` in the
working tree: on the first pass past the start hold, `rec.w_c = min(rec.w_c, inlet)` (a `seeded` flag on `FeedbackRun`), since reverted.

```python
import sys, os, math, runpy, io, contextlib, re
from heatpump_optimizer import pump_arbiter as pa
V=os.environ["V"]
orig=pa._nudged
if V.startswith("prop"):
    cap=float(V[4:].split("downk")[0])
    def nud(rec, inp, now, minutes):
        planned = float(pa._step_kw(inp.plan, now) or 0.0)
        floor = pa.finite_float(pa._band_kw(inp)[0]) or 0.0
        band = max(planned, floor)*pa.FEEDBACK_DEADBAND_SHARE
        error = sum(kw for _a, kw in rec.samples)/len(rec.samples) - planned
        if abs(error) <= band: return rec.w_c
        return rec.w_c - math.copysign(pa.FEEDBACK_RATE_K_PER_MIN*min(cap, abs(error)/band)*minutes, error)
    pa._nudged=nud
if "downk" in V:
    pa.FEEDBACK_DOWN_K=float(V.split("downk")[1])
sys.argv=[ "m4_effect.py"]+sys.argv[1:]
runpy.run_path("dev/audit/rounds/round12pre/D16/k2/m4_effect.py", run_name="__main__")
```

| candidate | return: cells outside 0.25 kW / range | return: cells with >1 start | supply: cells outside / range | supply: max starts |
|---|---|---|---|---|
| base | 12/12, 3.431-3.911 | 1 | 0/12, 2.317-2.423 | 11 |
| seed the run at `min(base, inlet)` at the end of the start hold (the issue's suggestion) | 11/12, 1.477-3.774 | 6 | **12/12, 1.17-1.849** | 12 |
| rate proportional to error/deadband, capped x3 | 12/12, 3.14-3.811 | 6 | 2/12 | 12 |
| same, capped x6 | 12/12, 2.939-3.776 | 6 | 0/12 | 13 |
| same, capped x10 | 12/12, 2.969-3.776 | 6 | 0/12 | 12 |
| FEEDBACK_DOWN_K 1.0 | 12/12, 3.26-3.606 | 6 | 0/12 | 11 |
| proportional x6 + DOWN_K 2.0 | 10/12, 2.725-3.028 | **12** | 0/12 | 13 |
| proportional x10 + DOWN_K 3.0 | 9/12, 2.725-3.027 | **12** | 0/12 | 12 |

What the table shows:
- Seeding near the inlet: on a supply-controlled pump (the `--cv supply` arm, which meets the property
  at the base) a target at the return-side inlet sits several K below the supply, so the compressor stops.
  The supply arm moves from 0/12 to 12/12 cells outside. Its return arm also gains starts.
  The loop cannot tell the two controllers apart: both are `space_setpoint_unit: flow`, and the
  inlet it reads is the same sensor.
- No retune gets the return arm inside 0.25 kW on most cells. Every retune with more down authority
  adds starts, and the ones that come closest double them on every cell. They also use a DOWN_K of
  2-3 K, which breaks FEEDBACK_DOWN_K's documented invariant: a write 0.3 K below the inlet cannot
  stop the compressor at the firmware's minimum heating hysteresis of 0.5 K (#3372 comment 6756915104).
- At the stated tolerance the property needs a draw correction of 1.5 kW within a 15-minute step.
  At Ki 0.04 kW/(K*min) that takes an error of about 2.5 K below the inlet, which a 0.5 K stop
  hysteresis cannot allow. So on this controller the property cannot be met within the hysteresis
  constraint, except at steady state after convergence.

## Why this stops here (brief step 3.6 / fixer.md step 17)

A sound fix is not a retune of the three constants. It needs:
1. **Controller identification.** Whether the space controller integrates on target minus inlet or on
   supply. The loop can only seed near the inlet and size its down bound for the first kind. A seed that
   is safe for both needs this known, from configuration or learned from the response to the start hold.
   That is a new input or learner (D12 matrix axis), a design decision.
2. **The down bound against the real stop hysteresis.** The 0.3 K constant encodes an owner-relayed
   firmware minimum. Widening it relies on `stop_gap_k` learning, which accepts one loop-caused stop
   per arbiter-state life. Whether a start can be traded for level tracking is a ruling, not a fixer
   choice. A read of the stop hysteresis in effect, where the controller publishes one (the comment
   names input 10107 for the start threshold), would let the bound be sized per install.
3. **Grid-aware bounding.** On a coarse entity grid (0.5 K), `lo = inlet - 0.3` rounds up to as much
   as 0.2 K above the inlet, which leaves the loop no down authority. The only lower grid value can
   pass a 0.5 K hysteresis. Which way to round is a choice between the same two costs as item 2.

This is an L-size design. Under `designer.md` it goes to a designer before a fixer. No budget raise,
policy-file change or module move was needed to reach this conclusion.

## Tests run

None of the gate. The branch carries no production change, only this file. The harness runs above are
the measurements.

## What round 12's fixer must still do

- Route #4402 to a designer (`dev/governance/roles/designer.md`), with the three items above as the
  design's questions and the owner rulings they need (items 1-2). The harness's `--cell grid` over both
  `--cv` arms is the acceptance check: the return arm meets the property, the supply arm stays 0/12,
  and the number of starts is no worse.
- Delete this file before opening any pull request from this branch.
