COMPLETE
# Probes for the leads left from the seat burst

Each script runs inside a checked-out tree: put the tree's folder beside `run.sh` and call `PYTHON=python3 bash run.sh <tree> <script>`.
`curve_zone.py` takes the folder of `house_run.py` as its argument. Trees: v12.0.0 d04c3bef186, v12.0.1 tree c30f79a4c50, emitter-known f25fe27873a,
settings-table ce3804a5fdc, blueprints 5d1016a5a48.

| script | question | result | control |
|---|---|---|---|
| curve_zone.py | does a cold zone stop the learned lowering of the heat curve? | zone at 16 C, 60 days: shift -2.79 K (v12.0.0), -3.8 K (v12.0.1 tree), no reset | every zone warm: it falls as well (-2.79, -2.78 K); a two-floor house with the same cold floor: 0.0 K |
| zone_start.py | an unmeasured zone after a restart | zone really at 17.5 C, taken for 21.2: 0.6 to 1.0 K colder at 24 h, 2.5 to 5.2 kWh less bought | zone really at 21.2: no difference |
| small.py | does a settings reset keep what the heat meter is? | v12.0.0 and v12.0.1 drop it, settings-table keeps it | never declared: nothing changes |
| day_rank.py | the day's price rank from a list that does not reach back to midnight | no rank | list from midnight: a rank in every hour |
| reference_slab.py | a slab fed around the valve, and a 38 C tank, on emitter-known | saving shown 38.4 % against 37.4 %; 0 steps at full power | both floors behind the valve; a 60 C tank |
| savings_bytes.py | 24 savings rows against the recorder's 16,384 bytes | 16,424 only with every option on and every amount at full width | plain home 8,792 |

Not measured: how much colder the zone in curve_zone.py gets by the lower curve; zone_start.py walks one day's plan with no correction; which price
sources list from now on. In curve_zone.py no minute pass runs, so the pump's supply hold is cleared by hand at each simulated hour.
