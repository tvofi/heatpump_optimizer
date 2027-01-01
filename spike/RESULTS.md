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

# Second round: base d162a52a against the final prototype

Apart from counts.py and window.py these ran on the prototype one step before the last; the last steps changed only the reading of a value without a count or with an unreadable one, and the spelling of one set.

```
## heat counter and mode entity; tank warmed by something else (meter.py)
base METER counter_steady house_folds=99 scale=0.9940 basis_earned=True
prototype METER counter_steady house_folds=99 scale=0.9940 basis_earned=True
base METER counter_silent10 house_folds=99 scale=0.9940 basis_earned=True
prototype METER counter_silent10 house_folds=99 scale=0.9940 basis_earned=True
base METER counter_silent3 house_folds=99 scale=0.9940 basis_earned=True
prototype METER counter_silent3 house_folds=99 scale=0.9940 basis_earned=True
base METER counter_silent2 house_folds=99 scale=0.9940 basis_earned=True
prototype METER counter_silent2 house_folds=99 scale=0.9940 basis_earned=True
base METER counter_flap3 house_folds=33 scale=0.9933 basis_earned=True
prototype METER counter_flap3 house_folds=33 scale=0.9933 basis_earned=True
base METER counter_flap2 house_folds=199 scale=0.9976 basis_earned=False
prototype METER counter_flap2 house_folds=100 scale=0.9935 basis_earned=False
base METER coil_power idle=40 house_folds=239 scale=1.0007
prototype METER coil_power idle=40 house_folds=239 scale=1.0007
base METER coil_nopower idle=40 house_folds=239 scale=0.4245
prototype METER coil_nopower idle=40 house_folds=239 scale=0.4520
base METER sun_idle_null_power idle=40 house_folds=239 scale=1.0007
prototype METER sun_idle_null_power idle=40 house_folds=239 scale=1.0007
with the heat-counter exemption of an earlier prototype: counter_flap2 house_folds=199, every other counter case the same
## a pump that idles 6 h a day, mode entity bad only then (idle_flap.py)
base IDLEFLAP none house_folds=90 scale=0.9989 basis_earned=True
prototype IDLEFLAP none house_folds=90 scale=0.9989 basis_earned=True
base IDLEFLAP silent house_folds=90 scale=0.9989 basis_earned=True
prototype IDLEFLAP silent house_folds=90 scale=0.9989 basis_earned=True
base IDLEFLAP flap house_folds=90 scale=0.9989 basis_earned=True
prototype IDLEFLAP flap house_folds=61 scale=0.9767 basis_earned=True
## asks that follow the closed defrost window (review_cases.py store)
base REV store defrost=none [('ceiling', 'None'), ('metered_space_heat', 'None'), ('store', 'None')]
base REV store defrost=mid [('ceiling', 'None'), ('metered_space_heat', 'None'), ('store', 'None')]
base REV store defrost=standing [('ceiling', 'defrosting'), ('metered_space_heat', 'defrosting'), ('store', 'defrosting')]
prototype REV store defrost=none [('ceiling', 'None'), ('metered_space_heat', 'None'), ('store', 'None')]
prototype REV store defrost=mid [('ceiling', 'defrosting'), ('metered_space_heat', 'defrosting'), ('store', 'defrosting')]
prototype REV store defrost=standing [('ceiling', 'defrosting'), ('metered_space_heat', 'defrosting'), ('store', 'defrosting')]
## the count rule (counts.py)
base COUNT house_heat_loss_scale odd=1.4 zero=1.4 one=1.4 absent=1.4
base COUNT lower_floor_loss_ratio odd=1.3 zero=1.3 one=1.3 absent=1.3
base COUNT cop_scale odd=1.2 zero=1.0 one=1.2 absent=1.2
base COUNT buffer_cooling_rate odd=0.9 zero=0.3959 one=0.9 absent=0.9
base COUNT hot-water cooling_rate (no anchor) odd=0.8 zero=0.5 one=0.8 absent=0.8
base COUNT hot-water cooling_rate (anchor) odd=0.8 zero=0.8 one=0.8 absent=0.8
base COUNT capacity_envelope, count 0 is a measured floor: {0: [6.0, 0]}
prototype COUNT house_heat_loss_scale odd=1.4 zero=1.0 one=1.4 absent=1.4
prototype COUNT lower_floor_loss_ratio odd=1.3 zero=1.0 one=1.3 absent=1.3
prototype COUNT cop_scale odd=1.2 zero=1.0 one=1.2 absent=1.2
prototype COUNT buffer_cooling_rate odd=0.9 zero=0.3959 one=0.9 absent=0.9
prototype COUNT hot-water cooling_rate (no anchor) odd=0.8 zero=0.5 one=0.8 absent=0.8
prototype COUNT hot-water cooling_rate (anchor) odd=0.8 zero=0.5 one=0.8 absent=0.8
prototype COUNT capacity_envelope, count 0 is a measured floor: {0: [6.0, 0]}
## rows the D7-s2 twin cannot move, asked by the delivered cycle (twin7.py)
base TWIN7 outdoor read: defrost settlements in 6 cycles 6
base TWIN7 outdoor dead: defrost settlements in 6 cycles 6
base TWIN7 lower floor read: heat-curve samples 1
base TWIN7 lower floor dead: heat-curve samples 1
base TWIN7 home: hot-water promises from before still to be scored 3 of 3
base TWIN7 leaving: hot-water promises from before still to be scored 3 of 3
prototype TWIN7 outdoor read: defrost settlements in 6 cycles 6
prototype TWIN7 outdoor dead: defrost settlements in 6 cycles 0
prototype TWIN7 lower floor read: heat-curve samples 1
prototype TWIN7 lower floor dead: heat-curve samples 0
prototype TWIN7 home: hot-water promises from before still to be scored 3 of 3
prototype TWIN7 leaving: hot-water promises from before still to be scored 0 of 3
## the finders' twins
base RESULT baseline_failing_checks=9 count
prototype RESULT baseline_failing_checks=0 count
base RESULT baseline_admitted=1 flag
prototype RESULT baseline_admitted=0 flag
base RESULT flow_heat_pump_return_temp_entity_swapped_count=0 count
base RESULT indoor_indoor_temp_entity_swapped_count=5 count
base RESULT outdoor_solar_radiation_entity_swapped_count=0 count
prototype RESULT flow_heat_pump_return_temp_entity_swapped_count=6 count
prototype RESULT indoor_indoor_temp_entity_swapped_count=10 count
prototype RESULT outdoor_solar_radiation_entity_swapped_count=1 count
## the D7-s2 twin itself (same on both)
base RESULT defrost_stale_env_ingested=2 count
base RESULT track_comfort_stale_lower_ingested=1 count
base RESULT accuracy_stale_power_ingested=1 count
base RESULT dhw_lead_away_ingested=1 count
base RESULT matrix_cells_admitted=402 count
prototype RESULT defrost_stale_env_ingested=2 count
prototype RESULT track_comfort_stale_lower_ingested=1 count
prototype RESULT accuracy_stale_power_ingested=1 count
prototype RESULT dhw_lead_away_ingested=1 count
prototype RESULT matrix_cells_admitted=420 count
## finder's matrix, defrost
base RESULT defrost_groups=16 count
base RESULT defrost_folded_at_instant=1 count
base RESULT defrost_folded_mid_only=14 count
prototype RESULT defrost_groups=16 count
prototype RESULT defrost_folded_at_instant=12 count
prototype RESULT defrost_folded_mid_only=0 count
## every kind of house (houses.py)
base HOUSE indoor_only: house folds 199 scale 0.376782; lower folds 0; cop folds 0 scale 1.000000; buffer 0 0.39588
prototype HOUSE indoor_only: house folds 199 scale 0.380175; lower folds 0; cop folds 0 scale 1.000000; buffer 0 0.39588
base HOUSE no_mode: house folds 199 scale 0.998129; lower folds 0; cop folds 49 scale 1.000000; buffer 0 0.39588
prototype HOUSE no_mode: house folds 199 scale 0.998129; lower folds 0; cop folds 49 scale 1.000000; buffer 0 0.39588
base HOUSE mode_steady: house folds 199 scale 0.998129; lower folds 0; cop folds 49 scale 1.000000; buffer 0 0.39588
prototype HOUSE mode_steady: house folds 199 scale 0.998129; lower folds 0; cop folds 49 scale 1.000000; buffer 0 0.39588
base HOUSE mode_flaps: house folds 199 scale 0.998129; lower folds 0; cop folds 49 scale 1.000000; buffer 0 0.39588
prototype HOUSE mode_flaps: house folds 199 scale 0.998129; lower folds 0; cop folds 49 scale 1.000000; buffer 0 0.39588
base HOUSE mode_half_flaps: house folds 199 scale 0.998129; lower folds 0; cop folds 49 scale 1.000000; buffer 0 0.39588
prototype HOUSE mode_half_flaps: house folds 100 scale 0.993503; lower folds 0; cop folds 49 scale 0.999989; buffer 0 0.39588
base HOUSE mode_combined: house folds 199 scale 0.998129; lower folds 0; cop folds 49 scale 1.000000; buffer 0 0.39588
prototype HOUSE mode_combined: house folds 199 scale 0.998129; lower folds 0; cop folds 49 scale 1.000000; buffer 0 0.39588
base HOUSE no_power: house folds 199 scale 0.376782; lower folds 0; cop folds 0 scale 1.000000; buffer 0 0.39588
prototype HOUSE no_power: house folds 199 scale 0.380175; lower folds 0; cop folds 0 scale 1.000000; buffer 0 0.39588
base HOUSE no_hot_water: house folds 199 scale 0.998129; lower folds 0; cop folds 49 scale 1.000000; buffer 0 0.39588
prototype HOUSE no_hot_water: house folds 199 scale 0.998129; lower folds 0; cop folds 49 scale 1.000000; buffer 0 0.39588
base HOUSE two_zone: house folds 199 scale 1.000501; lower folds 0; cop folds 49 scale 1.000000; buffer 0 0.39588
prototype HOUSE two_zone: house folds 199 scale 1.000501; lower folds 0; cop folds 49 scale 1.000000; buffer 0 0.39588
base HOUSE two_zone_lower_dead: house folds 199 scale 0.794790; lower folds 0; cop folds 49 scale 1.000000; buffer 0 0.39588
prototype HOUSE two_zone_lower_dead: house folds 199 scale 0.794790; lower folds 0; cop folds 49 scale 1.000000; buffer 0 0.39588
base HOUSE heat_meter: house folds 199 scale 0.997799; lower folds 0; cop folds 199 scale 1.003909; buffer 0 0.39588
prototype HOUSE heat_meter: house folds 199 scale 0.997799; lower folds 0; cop folds 199 scale 1.003909; buffer 0 0.39588
## idle charge (idle_cell.py)
base IDLE 0 idle_booked_space=1.800 other_booked_space=0.357 booked_hot_water=3.243 kWh
prototype IDLE 0 idle_booked_space=0.000 other_booked_space=0.357 booked_hot_water=5.043 kWh
base IDLE 1 idle_booked_space=3.600 other_booked_space=0.095 booked_hot_water=1.705 kWh
prototype IDLE 1 idle_booked_space=0.000 other_booked_space=0.000 booked_hot_water=5.400 kWh
base IDLE 2 idle_booked_space=4.500 other_booked_space=0.000 booked_hot_water=0.900 kWh
prototype IDLE 2 idle_booked_space=0.000 other_booked_space=0.000 booked_hot_water=5.400 kWh
base IDLE 3 idle_booked_space=1.800 other_booked_space=0.878 booked_hot_water=2.722 kWh
prototype IDLE 3 idle_booked_space=0.000 other_booked_space=0.878 booked_hot_water=4.522 kWh
base IDLE 4 idle_booked_space=0.900 other_booked_space=0.972 booked_hot_water=3.528 kWh
prototype IDLE 4 idle_booked_space=0.000 other_booked_space=0.972 booked_hot_water=4.428 kWh
base IDLE null idle_booked_space=0.000 other_booked_space=0.000 booked_hot_water=5.400 kWh
prototype IDLE null idle_booked_space=0.000 other_booked_space=0.000 booked_hot_water=5.400 kWh
## late counter (late_counter.py)
base RESULT none late=0 spans=8 with_space_figure=8 worst_error=0.00 mean_error=+0.00 kW
base RESULT none late=5 spans=8 with_space_figure=8 worst_error=0.12 mean_error=-0.01 kW
base RESULT none late=10 spans=8 with_space_figure=8 worst_error=0.35 mean_error=-0.03 kW
base RESULT none late=15 spans=8 with_space_figure=8 worst_error=0.59 mean_error=-0.06 kW
base RESULT seen late=0 spans=8 with_space_figure=8 worst_error=0.33 mean_error=-0.22 kW
base RESULT seen late=5 spans=8 with_space_figure=8 worst_error=0.21 mean_error=-0.01 kW
base RESULT seen late=10 spans=8 with_space_figure=8 worst_error=0.59 mean_error=+0.29 kW
base RESULT seen late=15 spans=8 with_space_figure=8 worst_error=0.71 mean_error=+0.10 kW
base RESULT unseen late=0 spans=8 with_space_figure=0 worst_error=0.00 mean_error=+0.00 kW
base RESULT unseen late=5 spans=8 with_space_figure=0 worst_error=0.00 mean_error=+0.00 kW
base RESULT unseen late=10 spans=8 with_space_figure=8 worst_error=0.49 mean_error=+0.23 kW
base RESULT unseen late=15 spans=8 with_space_figure=8 worst_error=0.49 mean_error=+0.20 kW
prototype RESULT none late=0 spans=8 with_space_figure=8 worst_error=0.00 mean_error=+0.00 kW
prototype RESULT none late=5 spans=8 with_space_figure=8 worst_error=0.12 mean_error=-0.01 kW
prototype RESULT none late=10 spans=8 with_space_figure=8 worst_error=0.35 mean_error=-0.03 kW
prototype RESULT none late=15 spans=8 with_space_figure=8 worst_error=0.59 mean_error=-0.06 kW
prototype RESULT seen late=0 spans=8 with_space_figure=8 worst_error=0.33 mean_error=-0.22 kW
prototype RESULT seen late=5 spans=8 with_space_figure=8 worst_error=0.21 mean_error=-0.01 kW
prototype RESULT seen late=10 spans=8 with_space_figure=8 worst_error=0.50 mean_error=+0.24 kW
prototype RESULT seen late=15 spans=8 with_space_figure=8 worst_error=0.74 mean_error=+0.24 kW
prototype RESULT unseen late=0 spans=8 with_space_figure=0 worst_error=0.00 mean_error=+0.00 kW
prototype RESULT unseen late=5 spans=8 with_space_figure=0 worst_error=0.00 mean_error=+0.00 kW
prototype RESULT unseen late=10 spans=8 with_space_figure=0 worst_error=0.00 mean_error=+0.00 kW
prototype RESULT unseen late=15 spans=8 with_space_figure=0 worst_error=0.00 mean_error=+0.00 kW
## snapshot day, swaps, small, marks
base DAY none: healthy
base DAY defrost: defrosting
base DAY boost: boost_space
base DAY cooling: pump_cooling
base DAY external_heat: external_heat_source
base DAY offline: pump_offline
base DAY fault: pump_fault
base DAY indoor_unread: unavailable:indoor_temp_entity
prototype DAY none: healthy
prototype DAY defrost: healthy
prototype DAY boost: healthy
prototype DAY cooling: healthy
prototype DAY external_heat: healthy
prototype DAY offline: pump_offline
prototype DAY fault: pump_fault
prototype DAY indoor_unread: unavailable:indoor_temp_entity
base RESULT outlive=17 of 21; null same ids voided=0, upgrade voided=0
prototype RESULT outlive=0 of 21; null same ids voided=0, upgrade voided=0
base SMALL writes named: on/off ['frequency'] | null, modulating ['frequency']
base SMALL comfort keys, lower silent -> missing_entity:lower_floor_temp_entity
base SMALL comfort keys, null, lower read -> None
base SMALL promises from before leaving still waiting: 3 away: True
base SMALL slab estimate less true slab, K: no power meter -2.75, with one -0.05
prototype SMALL writes named: on/off [] | null, modulating ['frequency']
prototype SMALL comfort keys, lower silent -> missing_entity:lower_floor_temp_entity
prototype SMALL comfort keys, null, lower read -> None
prototype SMALL promises from before leaving still waiting: 0 away: True
prototype SMALL slab estimate less true slab, K: no power meter -2.75, with one -0.05
base MARKS without plain clean=10 offline/level=0 offline/mid=4 fault/level=0 fault/mid=4 cooling/level=0 cooling/mid=10 external_heat/level=0 external_heat/mid=10
base MARKS without two_zone clean=11 offline/level=0 offline/mid=4 fault/level=0 fault/mid=4 cooling/level=0 cooling/mid=11 external_heat/level=0 external_heat/mid=11
base MARKS without supply clean=12 offline/level=0 offline/mid=5 fault/level=0 fault/mid=5 cooling/level=0 cooling/mid=12 external_heat/level=0 external_heat/mid=12
prototype MARKS with plain clean=10 offline/level=0 offline/mid=0 fault/level=0 fault/mid=0 cooling/level=0 cooling/mid=0 external_heat/level=0 external_heat/mid=0
prototype MARKS with two_zone clean=11 offline/level=0 offline/mid=0 fault/level=0 fault/mid=0 cooling/level=0 cooling/mid=0 external_heat/level=0 external_heat/mid=0
prototype MARKS with supply clean=12 offline/level=0 offline/mid=0 fault/level=0 fault/mid=0 cooling/level=0 cooling/mid=0 external_heat/level=0 external_heat/mid=0
## what an added sensor voids (static part of the review)
base ADD heat_pump_power_entity ()
base ADD heat_pump_thermal_power_entity ()
base ADD flow_meter_entity ()
base ADD heat_pump_return_temp_entity ()
base ADD solar_radiation_entity ()
base ADD house_flow_meter_entity ()
base ADD house_supply_temp_entity ()
base ADD valve_outlet_temp_entity ()
base ADD heat_pump_supply_temp_entity ('cop_scale', 'cop_baseline_measured', 'cop_health_cusum_measured', 'capacity_envelope', 'flow_bias')
base ADD buffer_tank_temp_entity ('buffer_cooling_rate', 'flow_bias/charge_space', 'flow_bias/coupling')
base ADD lower_floor_temp_entity ('lower_floor_loss_ratio',)
prototype ADD heat_pump_power_entity ('cop_scale', 'cop_baseline_measured', 'cop_health_cusum_measured', 'capacity_envelope', 'emitter_output', 'emitter_evidence', 'accuracy/draw')
prototype ADD heat_pump_thermal_power_entity ('cop_scale', 'cop_baseline_measured', 'cop_health_cusum_measured', 'capacity_envelope', 'emitter_output', 'emitter_evidence')
prototype ADD flow_meter_entity ('cop_scale', 'cop_baseline_measured', 'cop_health_cusum_measured', 'capacity_envelope', 'emitter_output', 'emitter_evidence')
prototype ADD heat_pump_return_temp_entity ('cop_scale', 'cop_baseline_measured', 'cop_health_cusum_measured', 'capacity_envelope', 'emitter_output', 'emitter_evidence')
prototype ADD solar_radiation_entity ('solar_aperture',)
prototype ADD house_flow_meter_entity ('emitter_output', 'emitter_evidence')
prototype ADD house_supply_temp_entity ('emitter_output', 'emitter_evidence')
prototype ADD valve_outlet_temp_entity ('emitter_output', 'emitter_evidence')
prototype ADD heat_pump_supply_temp_entity ('cop_scale', 'cop_baseline_measured', 'cop_health_cusum_measured', 'capacity_envelope', 'flow_bias', 'emitter_output', 'emitter_evidence')
prototype ADD buffer_tank_temp_entity ('flow_bias/charge_space', 'flow_bias/coupling', 'buffer_cooling_rate', 'emitter_output', 'emitter_evidence')
prototype ADD lower_floor_temp_entity ('lower_floor_loss_ratio', 'emitter_output', 'emitter_evidence')
## open window on the delivered rule (window.py open base)
prototype RESULT base round=0.0 opening x1.0 moved=+0.0021 six_hours_later=+0.0029 trips=[None, None, None, None]
prototype RESULT base round=0.0 opening x1.75 moved=+0.0322 six_hours_later=+0.0280 trips=[None, None, None, None]
prototype RESULT base round=0.0 opening x2.2 moved=+0.0322 six_hours_later=+0.0287 trips=[None, None, None, None]
prototype RESULT base round=0.0 opening x2.8 moved=+0.0165 six_hours_later=+0.0160 trips=[7, 11, 8, 7]
```
