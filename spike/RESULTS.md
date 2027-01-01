# Figures: base d162a52a against the prototype

```
## open window by rule (window.py); bound.05 is D=0.05
RESULT base round=0.0 opening x1.0 moved=+0.0021 six_hours_later=+0.0029 trips=[None, None, None, None]
RESULT base round=0.0 opening x1.75 moved=+0.1707 six_hours_later=+0.1376 trips=[None, None, None, None]
RESULT base round=0.0 opening x2.2 moved=+0.1713 six_hours_later=+0.1387 trips=[None, None, None, None]
RESULT base round=0.0 opening x2.8 moved=+0.0851 six_hours_later=+0.0781 trips=[7, 11, 8, 7]
RESULT hold round=0.0 opening x1.0 moved=+0.0021 six_hours_later=+0.0029 trips=[None, None, None, None]
RESULT hold round=0.0 opening x1.75 moved=+0.0000 six_hours_later=+0.1353 trips=[None, None, None, None]
RESULT hold round=0.0 opening x2.2 moved=+0.0000 six_hours_later=+0.1119 trips=[None, None, None, 16]
RESULT hold round=0.0 opening x2.8 moved=+0.0000 six_hours_later=+0.0009 trips=[7, 11, 8, 7]
RESULT bound round=0.0 opening x1.0 moved=+0.0019 six_hours_later=+0.0026 trips=[None, None, None, None]
RESULT bound round=0.0 opening x1.75 moved=+0.0320 six_hours_later=+0.0275 trips=[None, None, None, None]
RESULT bound round=0.0 opening x2.2 moved=+0.0320 six_hours_later=+0.0282 trips=[None, None, None, None]
RESULT bound round=0.0 opening x2.8 moved=+0.0165 six_hours_later=+0.0159 trips=[7, 11, 8, 7]
RESULT bound.05 round=0.0 opening x1.0 moved=+0.0017 six_hours_later=+0.0023 trips=[None, None, None, None]
RESULT bound.05 round=0.0 opening x1.75 moved=+0.0160 six_hours_later=+0.0147 trips=[None, None, None, None]
RESULT bound.05 round=0.0 opening x2.2 moved=+0.0160 six_hours_later=+0.0152 trips=[None, None, None, 16]
RESULT bound.05 round=0.0 opening x2.8 moved=+0.0082 six_hours_later=+0.0082 trips=[7, 11, 8, 7]
RESULT hold round=0.1 true x1.0 days_to_5pct=[0.0, 0.0] end=0.9996 spread=0.0034
RESULT hold round=0.1 true x1.3 days_to_5pct=[2.1, 2.1] end=1.2709 spread=0.0037
RESULT bound round=0.1 true x1.0 days_to_5pct=[0.0, 0.0] end=1.0079 spread=0.0043
RESULT bound round=0.1 true x1.3 days_to_5pct=[5.1, 3.9] end=1.2500 spread=0.0068
RESULT hold+bound round=0.1 true x1.0 days_to_5pct=[0.0, 0.0] end=1.0079 spread=0.0043
RESULT hold+bound round=0.1 true x1.3 days_to_5pct=[5.1, 3.9] end=1.2500 spread=0.0068
RESULT bound.05 round=0.1 true x1.0 days_to_5pct=[0.0, 0.0] end=1.0064 spread=0.0041
RESULT bound.05 round=0.1 true x1.3 days_to_5pct=[None, 8.5] end=1.2232 spread=0.0053
RESULT hold+bound round=0.0 opening x1.0 moved=+0.0019 six_hours_later=+0.0026 trips=[None, None, None, None]
RESULT hold+bound round=0.0 opening x1.75 moved=+0.0000 six_hours_later=+0.0289 trips=[None, None, None, None]
RESULT hold+bound round=0.0 opening x2.2 moved=+0.0000 six_hours_later=+0.0242 trips=[None, None, None, 15]
RESULT hold+bound round=0.0 opening x2.8 moved=+0.0000 six_hours_later=+0.0008 trips=[7, 11, 8, 7]
RESULT bound round=0.0 true x1.0 days_to_5pct=[0.0, 0.0] end=1.0015 spread=0.0008
RESULT bound round=0.0 true x1.3 days_to_5pct=[3.0, 3.0] end=1.2604 spread=0.0013
RESULT base round=0.1 true x1.0 days_to_5pct=[0.0, 0.0] end=0.9996 spread=0.0034
RESULT base round=0.1 true x1.3 days_to_5pct=[2.1, 2.1] end=1.2710 spread=0.0037
RESULT prototype opening x1.0 +0.0021, x1.75 +0.0322, x2.2 +0.0322, x2.8 +0.0165
## frost loop: plan, seed, arm, scale (true 1), cycles with a defrost standing, folds (defrost_loop.py)
LOOP any 0 --interval-defrost 0.8846 87 260
LOOP any 0 --never 0.9027 87 599
LOOP any 0 0.9036 87 512
LOOP any 1 --interval-defrost 0.889 81 248
LOOP any 1 --never 0.8953 81 599
LOOP any 1 0.8957 81 518
LOOP any 2 --interval-defrost 0.8816 78 262
LOOP any 2 --never 0.8917 78 599
LOOP any 2 0.892 78 521
LOOP instant 0 --interval-defrost 0.9069 293 154
LOOP instant 0 --never 0.9599 293 599
LOOP instant 0 0.9537 293 306
LOOP instant 1 --interval-defrost 0.9264 306 145
LOOP instant 1 --never 0.9434 306 599
LOOP instant 1 0.9386 306 293
LOOP instant 2 --interval-defrost 0.9085 293 151
LOOP instant 2 --never 0.9293 293 599
LOOP instant 2 0.9268 293 306
LOOP mid 0 --interval-defrost 0.8924 0 306
LOOP mid 0 --never 0.9059 0 599
LOOP mid 0 0.9059 0 599
LOOP mid 1 --interval-defrost 0.8983 0 293
LOOP mid 1 --never 0.8974 0 599
LOOP mid 1 0.8974 0 599
LOOP mid 2 --interval-defrost 0.8814 0 306
LOOP mid 2 --never 0.8901 0 599
LOOP mid 2 0.8901 0 599
## the same at -12 C (defrost_cold.py)
as delivered 0.9273 0.9258, folds 557 550
never refused 0.9280 0.9261, folds 599 599
refused over the interval 0.9197 0.9226, folds 401 383
## the finder's matrix, defrost: base
RESULT defrost_groups=16 count
RESULT defrost_folded_at_instant=1 count
RESULT defrost_folded_mid_only=14 count
prototype
RESULT defrost_groups=16 count
RESULT defrost_folded_at_instant=12 count
RESULT defrost_folded_mid_only=0 count
## idle charge (the finder's, one process per house: idle_cell.py)
base 12.600 kWh over 5 houses; prototype 0.000 in each; pump naming its duty 0.000
```
