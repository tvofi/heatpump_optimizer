# Row 21 on v11.2.0, full solves

The unchanged release `ab7f45c2ad693af71ac60614e56cfc76a5e91581`, solved in full every half hour for a day, in the plant of the slow-device harness. Matrix row 21: 50 L tank, 1.0 kW/K, 6 kW pump. A null draw moves each price by at most a millionth. Lower is better in every column.

## Forecast right

| arm | the one number | bill | under the floor, K·h | hours under | hot water short of what is asked, K·steps | worst step, K | starts |
|---|---|---|---|---|---|---|---|
| pump on its own thermostats | 47.33 | 36.85 | 0.00 | 0.0 | 0.63 | 0.63 | 95 |
| full solve, own prices | 42.83 | 20.92 | 0.00 | 0.0 | 2.06 | 2.06 | 14 |
| full solve, null draw 1 | 41.97 | 22.23 | 0.00 | 0.0 | 2.06 | 2.06 | 15 |
| full solve, null draw 2 | 42.60 | 21.51 | 0.00 | 0.0 | 2.06 | 2.06 | 16 |

## Real day 2 K colder than the forecast

| arm | the one number | bill | under the floor, K·h | hours under | hot water short of what is asked, K·steps | worst step, K | starts |
|---|---|---|---|---|---|---|---|
| pump on its own thermostats | 61.27 | 47.19 | 0.00 | 0.0 | 2.89 | 2.89 | 107 |
| full solve, own prices | 116.46 | 30.35 | 1.18 | 10.0 | 3.15 | 2.28 | 12 |
| full solve, null draw 1 | 138.15 | 30.84 | 1.41 | 10.5 | 3.15 | 2.28 | 17 |
| full solve, null draw 2 | 120.87 | 32.41 | 1.14 | 9.5 | 3.15 | 2.28 | 17 |

## Reading

The release loses this house by itself on a healthy computer; the shortened plan is not the cause.
On a right forecast the full solve is better by the one number (42.0 to 42.8 against 47.3) and leaves the tank shorter than the pump alone does. On the colder day it is worse (116.5 to 138.1 against 61.3) and goes under the comfort floor, which the pump alone does not.
Nothing is repaired here, by the coordinator's ruling.

## Commands

`h1120.py` is `dev/audit/harnesses/r12_slow_device_cycles.py` of 992a992328, less what the release lacks: `work_budget`, `work_spent`, `work_dropped` and `work.refusal`. It stands in `dev/audit/harnesses/` of a tree at v11.2.0.

```
export PYTHONPATH=tests/hastub:tests:custom_components OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
for COLD in 0 2; do export COLD
  python3 dev/audit/harnesses/h1120.py play rows OUT-$COLD 0/1 alone,none,none@1,none@2 --only "matrix row 21"
done
```
