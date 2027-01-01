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

# Third round: base 4989674191 (base), second-round prototype (old), this prototype (wt)
Hours are 200 half hours a run; rig dev/audit/rounds/round13/D7/s2/m3_learner_freeze.py of handoff/audit-r13-find-B5, copied into each tree.

## the house with defrosts (cop_frost.py)
base counters -6 C,  30 min, defrost every   0: COP folds  99 of 200, counted 2.362, planned 2.362, ratio 1.000; house folds 99 scale 0.995; let through {'metered_space_heat': '200/200', 'store': '400/400', 'ceiling': '199/199'}
old counters -6 C,  30 min, defrost every   0: COP folds  99 of 200, counted 2.362, planned 2.362, ratio 1.000; house folds 99 scale 0.995; let through {'metered_space_heat': '200/200', 'store': '400/400', 'ceiling': '199/199'}
wt counters -6 C,  30 min, defrost every   0: COP folds  99 of 200, counted 2.362, planned 2.362, ratio 1.000; house folds 99 scale 0.995; let through {'metered_space_heat': '200/200', 'store': '400/400', 'ceiling': '199/199'}
base counters -6 C,  30 min, defrost every 180: COP folds  99 of 200, counted 2.285, planned 2.278, ratio 0.997; house folds 99 scale 1.012; let through {'metered_space_heat': '200/200', 'store': '400/400', 'ceiling': '199/199'}
old counters -6 C,  30 min, defrost every 180: COP folds  66 of 200, counted 2.285, planned 2.355, ratio 1.031; house folds 99 scale 1.031; let through {'metered_space_heat': '167/200', 'store': '334/400', 'ceiling': '166/199'}
wt counters -6 C,  30 min, defrost every 180: COP folds  99 of 200, counted 2.285, planned 2.278, ratio 0.997; house folds 99 scale 1.012; let through {'metered_space_heat': '200/200', 'store': '334/400', 'ceiling': '166/199'}
base counters -6 C,  30 min, defrost every  60: COP folds  99 of 200, counted 2.126, planned 2.133, ratio 1.003; house folds 99 scale 1.052; let through {'metered_space_heat': '200/200', 'store': '400/400', 'ceiling': '199/199'}
old counters -6 C,  30 min, defrost every  60: COP folds   0 of 200, counted 2.126, planned 2.284, ratio 1.074; house folds 99 scale 1.096; let through {'metered_space_heat': '101/200', 'store': '202/400', 'ceiling': '100/199'}
wt counters -6 C,  30 min, defrost every  60: COP folds  99 of 200, counted 2.126, planned 2.133, ratio 1.003; house folds 99 scale 1.052; let through {'metered_space_heat': '200/200', 'store': '202/400', 'ceiling': '100/199'}
wt counters -6 C,  30 min, defrost every  90 look=30: COP folds  33 of 200, counted 2.206, planned 2.341, ratio 1.061; house folds 99 scale 1.066; let through {'metered_space_heat': '134/200', 'store': '268/400', 'ceiling': '133/199'}
base counters -6 C,  30 min, defrost every  90: COP folds  99 of 200, counted 2.206, planned 2.207, ratio 1.000; house folds 99 scale 1.032; let through {'metered_space_heat': '200/200', 'store': '400/400', 'ceiling': '199/199'}
old counters -6 C,  30 min, defrost every  90: COP folds  33 of 200, counted 2.206, planned 2.341, ratio 1.061; house folds 99 scale 1.066; let through {'metered_space_heat': '134/200', 'store': '268/400', 'ceiling': '133/199'}
wt counters -6 C,  30 min, defrost every  90: COP folds  99 of 200, counted 2.206, planned 2.207, ratio 1.000; house folds 99 scale 1.032; let through {'metered_space_heat': '200/200', 'store': '268/400', 'ceiling': '133/199'}
base counters -6 C,  60 min, defrost every   0: COP folds  58 of 100, counted 2.362, planned 2.362, ratio 1.000; house folds 58 scale 0.986; let through {'metered_space_heat': '100/100', 'store': '200/200', 'ceiling': '99/99'}
old counters -6 C,  60 min, defrost every   0: COP folds  58 of 100, counted 2.362, planned 2.362, ratio 1.000; house folds 58 scale 0.986; let through {'metered_space_heat': '100/100', 'store': '200/200', 'ceiling': '99/99'}
wt counters -6 C,  60 min, defrost every   0: COP folds  58 of 100, counted 2.362, planned 2.362, ratio 1.000; house folds 58 scale 0.986; let through {'metered_space_heat': '100/100', 'store': '200/200', 'ceiling': '99/99'}
base counters -6 C,  60 min, defrost every 180: COP folds  99 of 100, counted 2.285, planned 2.280, ratio 0.998; house folds 99 scale 1.011; let through {'metered_space_heat': '100/100', 'store': '200/200', 'ceiling': '99/99'}
old counters -6 C,  60 min, defrost every 180: COP folds  66 of 100, counted 2.285, planned 2.356, ratio 1.031; house folds 99 scale 1.030; let through {'metered_space_heat': '67/100', 'store': '134/200', 'ceiling': '66/99'}
wt counters -6 C,  60 min, defrost every 180: COP folds  99 of 100, counted 2.285, planned 2.280, ratio 0.998; house folds 99 scale 1.011; let through {'metered_space_heat': '100/100', 'store': '134/200', 'ceiling': '66/99'}
base counters -6 C,  60 min, defrost every  60: COP folds  99 of 100, counted 2.126, planned 2.132, ratio 1.003; house folds 99 scale 1.052; let through {'metered_space_heat': '100/100', 'store': '200/200', 'ceiling': '99/99'}
old counters -6 C,  60 min, defrost every  60: COP folds   0 of 100, counted 2.126, planned 2.280, ratio 1.072; house folds 99 scale 1.097; let through {'metered_space_heat': '1/100', 'store': '2/200', 'ceiling': '0/99'}
wt counters -6 C,  60 min, defrost every  60: COP folds  99 of 100, counted 2.126, planned 2.132, ratio 1.003; house folds 99 scale 1.052; let through {'metered_space_heat': '100/100', 'store': '2/200', 'ceiling': '0/99'}
base counters -6 C,  60 min, defrost every  90: COP folds  99 of 100, counted 2.206, planned 2.204, ratio 0.999; house folds 99 scale 1.031; let through {'metered_space_heat': '100/100', 'store': '200/200', 'ceiling': '99/99'}
old counters -6 C,  60 min, defrost every  90: COP folds  33 of 100, counted 2.206, planned 2.338, ratio 1.060; house folds 99 scale 1.066; let through {'metered_space_heat': '34/100', 'store': '68/200', 'ceiling': '33/99'}
wt counters -6 C,  60 min, defrost every  90: COP folds  99 of 100, counted 2.206, planned 2.204, ratio 0.999; house folds 99 scale 1.031; let through {'metered_space_heat': '100/100', 'store': '134/200', 'ceiling': '66/99'}
base counters -6 C, 120 min, defrost every   0: COP folds  28 of 50, counted 2.362, planned 2.362, ratio 1.000; house folds 28 scale 0.985; let through {'metered_space_heat': '50/50', 'store': '100/100', 'ceiling': '49/49'}
old counters -6 C, 120 min, defrost every   0: COP folds  28 of 50, counted 2.362, planned 2.362, ratio 1.000; house folds 28 scale 0.985; let through {'metered_space_heat': '50/50', 'store': '100/100', 'ceiling': '49/49'}
wt counters -6 C, 120 min, defrost every   0: COP folds  28 of 50, counted 2.362, planned 2.362, ratio 1.000; house folds 28 scale 0.985; let through {'metered_space_heat': '50/50', 'store': '100/100', 'ceiling': '49/49'}
base counters -6 C, 120 min, defrost every 180: COP folds  49 of 50, counted 2.285, planned 2.295, ratio 1.005; house folds 49 scale 1.006; let through {'metered_space_heat': '50/50', 'store': '100/100', 'ceiling': '49/49'}
old counters -6 C, 120 min, defrost every 180: COP folds  17 of 50, counted 2.285, planned 2.346, ratio 1.027; house folds 49 scale 1.013; let through {'metered_space_heat': '18/50', 'store': '36/100', 'ceiling': '17/49'}
wt counters -6 C, 120 min, defrost every 180: COP folds  49 of 50, counted 2.285, planned 2.295, ratio 1.005; house folds 49 scale 1.006; let through {'metered_space_heat': '50/50', 'store': '68/100', 'ceiling': '33/49'}
base counters -6 C, 120 min, defrost every  60: COP folds  49 of 50, counted 2.126, planned 2.153, ratio 1.013; house folds 49 scale 1.042; let through {'metered_space_heat': '50/50', 'store': '100/100', 'ceiling': '49/49'}
old counters -6 C, 120 min, defrost every  60: COP folds   0 of 50, counted 2.126, planned 2.280, ratio 1.072; house folds 49 scale 1.064; let through {'metered_space_heat': '1/50', 'store': '2/100', 'ceiling': '0/49'}
wt counters -6 C, 120 min, defrost every  60: COP folds  49 of 50, counted 2.126, planned 2.153, ratio 1.013; house folds 49 scale 1.042; let through {'metered_space_heat': '50/50', 'store': '2/100', 'ceiling': '0/49'}
wt counters -6 C, 120 min, defrost every  90 look=30: COP folds  33 of 50, counted 2.206, planned 2.262, ratio 1.025; house folds 49 scale 1.029; let through {'metered_space_heat': '34/50', 'store': '68/100', 'ceiling': '33/49'}
base counters -6 C, 120 min, defrost every  90: COP folds  49 of 50, counted 2.206, planned 2.223, ratio 1.007; house folds 49 scale 1.023; let through {'metered_space_heat': '50/50', 'store': '100/100', 'ceiling': '49/49'}
old counters -6 C, 120 min, defrost every  90: COP folds   0 of 50, counted 2.206, planned 2.308, ratio 1.046; house folds 49 scale 1.037; let through {'metered_space_heat': '1/50', 'store': '2/100', 'ceiling': '0/49'}
wt counters -6 C, 120 min, defrost every  90: COP folds  49 of 50, counted 2.206, planned 2.223, ratio 1.007; house folds 49 scale 1.023; let through {'metered_space_heat': '50/50', 'store': '68/100', 'ceiling': '33/49'}
base counters -1 C,  30 min, defrost every   0: COP folds  99 of 200, counted 2.800, planned 2.800, ratio 1.000; house folds 99 scale 0.994; let through {'metered_space_heat': '200/200', 'store': '400/400', 'ceiling': '32/199'}
old counters -1 C,  30 min, defrost every   0: COP folds  99 of 200, counted 2.800, planned 2.800, ratio 1.000; house folds 99 scale 0.994; let through {'metered_space_heat': '200/200', 'store': '400/400', 'ceiling': '32/199'}
wt counters -1 C,  30 min, defrost every   0: COP folds  99 of 200, counted 2.800, planned 2.800, ratio 1.000; house folds 99 scale 0.994; let through {'metered_space_heat': '200/200', 'store': '400/400', 'ceiling': '32/199'}
base counters -1 C,  30 min, defrost every 180: COP folds  99 of 200, counted 2.708, planned 2.688, ratio 0.993; house folds 99 scale 1.007; let through {'metered_space_heat': '200/200', 'store': '400/400', 'ceiling': '49/199'}
old counters -1 C,  30 min, defrost every 180: COP folds  66 of 200, counted 2.708, planned 2.778, ratio 1.026; house folds 99 scale 1.025; let through {'metered_space_heat': '167/200', 'store': '334/400', 'ceiling': '40/199'}
wt counters -1 C,  30 min, defrost every 180: COP folds  99 of 200, counted 2.708, planned 2.688, ratio 0.993; house folds 99 scale 1.007; let through {'metered_space_heat': '200/200', 'store': '334/400', 'ceiling': '40/199'}
base counters -1 C,  30 min, defrost every  60: COP folds  99 of 200, counted 2.520, planned 2.520, ratio 1.000; house folds 99 scale 1.038; let through {'metered_space_heat': '200/200', 'store': '400/400', 'ceiling': '195/199'}
old counters -1 C,  30 min, defrost every  60: COP folds   0 of 200, counted 2.520, planned 2.573, ratio 1.021; house folds 99 scale 1.052; let through {'metered_space_heat': '101/200', 'store': '202/400', 'ceiling': '98/199'}
wt counters -1 C,  30 min, defrost every  60: COP folds  99 of 200, counted 2.520, planned 2.520, ratio 1.000; house folds 99 scale 1.038; let through {'metered_space_heat': '200/200', 'store': '202/400', 'ceiling': '98/199'}
base counters -1 C,  30 min, defrost every  90: COP folds  99 of 200, counted 2.615, planned 2.611, ratio 0.998; house folds 99 scale 1.024; let through {'metered_space_heat': '200/200', 'store': '400/400', 'ceiling': '195/199'}
old counters -1 C,  30 min, defrost every  90: COP folds  33 of 200, counted 2.615, planned 2.737, ratio 1.047; house folds 99 scale 1.049; let through {'metered_space_heat': '134/200', 'store': '268/400', 'ceiling': '130/199'}
wt counters -1 C,  30 min, defrost every  90: COP folds  99 of 200, counted 2.615, planned 2.611, ratio 0.998; house folds 99 scale 1.024; let through {'metered_space_heat': '200/200', 'store': '268/400', 'ceiling': '130/199'}
base counters -1 C,  60 min, defrost every   0: COP folds  63 of 100, counted 2.800, planned 2.799, ratio 1.000; house folds 63 scale 0.987; let through {'metered_space_heat': '100/100', 'store': '200/200', 'ceiling': '16/99'}
old counters -1 C,  60 min, defrost every   0: COP folds  63 of 100, counted 2.800, planned 2.799, ratio 1.000; house folds 63 scale 0.987; let through {'metered_space_heat': '100/100', 'store': '200/200', 'ceiling': '16/99'}
wt counters -1 C,  60 min, defrost every   0: COP folds  63 of 100, counted 2.800, planned 2.799, ratio 1.000; house folds 63 scale 0.987; let through {'metered_space_heat': '100/100', 'store': '200/200', 'ceiling': '16/99'}
base counters -1 C,  60 min, defrost every 180: COP folds  98 of 100, counted 2.708, planned 2.694, ratio 0.995; house folds 98 scale 1.007; let through {'metered_space_heat': '100/100', 'store': '200/200', 'ceiling': '25/99'}
old counters -1 C,  60 min, defrost every 180: COP folds  65 of 100, counted 2.708, planned 2.781, ratio 1.027; house folds 98 scale 1.025; let through {'metered_space_heat': '67/100', 'store': '134/200', 'ceiling': '16/99'}
wt counters -1 C,  60 min, defrost every 180: COP folds  98 of 100, counted 2.708, planned 2.694, ratio 0.995; house folds 98 scale 1.007; let through {'metered_space_heat': '100/100', 'store': '134/200', 'ceiling': '16/99'}
base counters -1 C,  60 min, defrost every  60: COP folds  99 of 100, counted 2.520, planned 2.516, ratio 0.999; house folds 99 scale 1.039; let through {'metered_space_heat': '100/100', 'store': '200/200', 'ceiling': '97/99'}
old counters -1 C,  60 min, defrost every  60: COP folds   0 of 100, counted 2.520, planned 2.560, ratio 1.016; house folds 99 scale 1.054; let through {'metered_space_heat': '1/100', 'store': '2/200', 'ceiling': '0/99'}
wt counters -1 C,  60 min, defrost every  60: COP folds  99 of 100, counted 2.520, planned 2.516, ratio 0.999; house folds 99 scale 1.039; let through {'metered_space_heat': '100/100', 'store': '2/200', 'ceiling': '0/99'}
base counters -1 C,  60 min, defrost every  90: COP folds  98 of 100, counted 2.615, planned 2.600, ratio 0.994; house folds 98 scale 1.023; let through {'metered_space_heat': '100/100', 'store': '200/200', 'ceiling': '97/99'}
old counters -1 C,  60 min, defrost every  90: COP folds  32 of 100, counted 2.615, planned 2.729, ratio 1.044; house folds 98 scale 1.050; let through {'metered_space_heat': '34/100', 'store': '68/200', 'ceiling': '32/99'}
wt counters -1 C,  60 min, defrost every  90: COP folds  98 of 100, counted 2.615, planned 2.600, ratio 0.994; house folds 98 scale 1.023; let through {'metered_space_heat': '100/100', 'store': '134/200', 'ceiling': '64/99'}
base counters -1 C, 120 min, defrost every   0: COP folds  37 of 50, counted 2.800, planned 2.800, ratio 1.000; house folds 37 scale 0.987; let through {'metered_space_heat': '50/50', 'store': '100/100', 'ceiling': '8/49'}
old counters -1 C, 120 min, defrost every   0: COP folds  37 of 50, counted 2.800, planned 2.800, ratio 1.000; house folds 37 scale 0.987; let through {'metered_space_heat': '50/50', 'store': '100/100', 'ceiling': '8/49'}
wt counters -1 C, 120 min, defrost every   0: COP folds  37 of 50, counted 2.800, planned 2.800, ratio 1.000; house folds 37 scale 0.987; let through {'metered_space_heat': '50/50', 'store': '100/100', 'ceiling': '8/49'}
base counters -1 C, 120 min, defrost every 180: COP folds  49 of 50, counted 2.708, planned 2.707, ratio 1.000; house folds 49 scale 1.001; let through {'metered_space_heat': '50/50', 'store': '100/100', 'ceiling': '12/49'}
old counters -1 C, 120 min, defrost every 180: COP folds  17 of 50, counted 2.708, planned 2.752, ratio 1.016; house folds 49 scale 1.007; let through {'metered_space_heat': '18/50', 'store': '36/100', 'ceiling': '4/49'}
wt counters -1 C, 120 min, defrost every 180: COP folds  49 of 50, counted 2.708, planned 2.707, ratio 1.000; house folds 49 scale 1.001; let through {'metered_space_heat': '50/50', 'store': '68/100', 'ceiling': '8/49'}
base counters -1 C, 120 min, defrost every  60: COP folds  49 of 50, counted 2.520, planned 2.506, ratio 0.994; house folds 49 scale 1.028; let through {'metered_space_heat': '50/50', 'store': '100/100', 'ceiling': '48/49'}
old counters -1 C, 120 min, defrost every  60: COP folds   0 of 50, counted 2.520, planned 2.561, ratio 1.016; house folds 49 scale 1.039; let through {'metered_space_heat': '1/50', 'store': '2/100', 'ceiling': '0/49'}
wt counters -1 C, 120 min, defrost every  60: COP folds  49 of 50, counted 2.520, planned 2.506, ratio 0.994; house folds 49 scale 1.028; let through {'metered_space_heat': '50/50', 'store': '2/100', 'ceiling': '0/49'}
base counters -1 C, 120 min, defrost every  90: COP folds  49 of 50, counted 2.615, planned 2.604, ratio 0.996; house folds 49 scale 1.014; let through {'metered_space_heat': '50/50', 'store': '100/100', 'ceiling': '48/49'}
old counters -1 C, 120 min, defrost every  90: COP folds   0 of 50, counted 2.615, planned 2.641, ratio 1.010; house folds 49 scale 1.021; let through {'metered_space_heat': '1/50', 'store': '2/100', 'ceiling': '0/49'}
wt counters -1 C, 120 min, defrost every  90: COP folds  49 of 50, counted 2.615, planned 2.604, ratio 0.996; house folds 49 scale 1.014; let through {'metered_space_heat': '50/50', 'store': '68/100', 'ceiling': '32/49'}
base instant  -6 C,  30 min, defrost every   0: COP folds 199 of 200, counted 2.362, planned 2.421, ratio 1.025; house folds 199 scale 0.998; let through {'metered_space_heat': '200/200', 'store': '796/796', 'ceiling': '199/199'}
old instant  -6 C,  30 min, defrost every   0: COP folds 199 of 200, counted 2.362, planned 2.421, ratio 1.025; house folds 199 scale 0.998; let through {'metered_space_heat': '200/200', 'store': '796/796', 'ceiling': '199/199'}
wt instant  -6 C,  30 min, defrost every   0: COP folds 199 of 200, counted 2.362, planned 2.421, ratio 1.025; house folds 199 scale 0.998; let through {'metered_space_heat': '200/200', 'store': '796/796', 'ceiling': '199/199'}
base instant  -6 C,  30 min, defrost every 180: COP folds 199 of 200, counted 2.285, planned 2.424, ratio 1.061; house folds 199 scale 1.046; let through {'metered_space_heat': '200/200', 'store': '796/796', 'ceiling': '199/199'}
old instant  -6 C,  30 min, defrost every 180: COP folds 166 of 200, counted 2.285, planned 2.425, ratio 1.061; house folds 199 scale 1.046; let through {'metered_space_heat': '167/200', 'store': '664/796', 'ceiling': '166/199'}
wt instant  -6 C,  30 min, defrost every 180: COP folds 199 of 200, counted 2.285, planned 2.424, ratio 1.061; house folds 199 scale 1.046; let through {'metered_space_heat': '200/200', 'store': '664/796', 'ceiling': '166/199'}
base instant  -6 C,  30 min, defrost every  60: COP folds 199 of 200, counted 2.126, planned 2.449, ratio 1.152; house folds 199 scale 1.157; let through {'metered_space_heat': '200/200', 'store': '796/796', 'ceiling': '199/199'}
old instant  -6 C,  30 min, defrost every  60: COP folds 100 of 200, counted 2.126, planned 2.445, ratio 1.150; house folds 199 scale 1.157; let through {'metered_space_heat': '101/200', 'store': '400/796', 'ceiling': '100/199'}
wt instant  -6 C,  30 min, defrost every  60: COP folds 199 of 200, counted 2.126, planned 2.449, ratio 1.152; house folds 199 scale 1.157; let through {'metered_space_heat': '200/200', 'store': '400/796', 'ceiling': '100/199'}
wt instant  -6 C,  30 min, defrost every  90 look=30: COP folds 133 of 200, counted 2.206, planned 2.437, ratio 1.104; house folds 199 scale 1.098; let through {'metered_space_heat': '134/200', 'store': '532/796', 'ceiling': '133/199'}
base instant  -6 C,  30 min, defrost every  90: COP folds 199 of 200, counted 2.206, planned 2.436, ratio 1.104; house folds 199 scale 1.098; let through {'metered_space_heat': '200/200', 'store': '796/796', 'ceiling': '199/199'}
old instant  -6 C,  30 min, defrost every  90: COP folds 133 of 200, counted 2.206, planned 2.437, ratio 1.104; house folds 199 scale 1.098; let through {'metered_space_heat': '134/200', 'store': '532/796', 'ceiling': '133/199'}
wt instant  -6 C,  30 min, defrost every  90: COP folds 199 of 200, counted 2.206, planned 2.436, ratio 1.104; house folds 199 scale 1.098; let through {'metered_space_heat': '200/200', 'store': '532/796', 'ceiling': '133/199'}
base instant  -6 C,  60 min, defrost every   0: COP folds  99 of 100, counted 2.362, planned 2.420, ratio 1.024; house folds 99 scale 0.994; let through {'metered_space_heat': '100/100', 'store': '396/396', 'ceiling': '99/99'}
old instant  -6 C,  60 min, defrost every   0: COP folds  99 of 100, counted 2.362, planned 2.420, ratio 1.024; house folds 99 scale 0.994; let through {'metered_space_heat': '100/100', 'store': '396/396', 'ceiling': '99/99'}
wt instant  -6 C,  60 min, defrost every   0: COP folds  99 of 100, counted 2.362, planned 2.420, ratio 1.024; house folds 99 scale 0.994; let through {'metered_space_heat': '100/100', 'store': '396/396', 'ceiling': '99/99'}
base instant  -6 C,  60 min, defrost every 180: COP folds  99 of 100, counted 2.285, planned 2.421, ratio 1.060; house folds 99 scale 1.035; let through {'metered_space_heat': '100/100', 'store': '396/396', 'ceiling': '99/99'}
old instant  -6 C,  60 min, defrost every 180: COP folds  66 of 100, counted 2.285, planned 2.414, ratio 1.057; house folds 99 scale 1.035; let through {'metered_space_heat': '67/100', 'store': '264/396', 'ceiling': '66/99'}
wt instant  -6 C,  60 min, defrost every 180: COP folds  99 of 100, counted 2.285, planned 2.421, ratio 1.060; house folds 99 scale 1.035; let through {'metered_space_heat': '100/100', 'store': '264/396', 'ceiling': '66/99'}
base instant  -6 C,  60 min, defrost every  60: COP folds  99 of 100, counted 2.126, planned 2.435, ratio 1.145; house folds 99 scale 1.132; let through {'metered_space_heat': '100/100', 'store': '396/396', 'ceiling': '99/99'}
old instant  -6 C,  60 min, defrost every  60: COP folds   0 of 100, counted 2.126, planned 2.280, ratio 1.072; house folds 99 scale 1.132; let through {'metered_space_heat': '1/100', 'store': '2/396', 'ceiling': '0/99'}
wt instant  -6 C,  60 min, defrost every  60: COP folds  99 of 100, counted 2.126, planned 2.435, ratio 1.145; house folds 99 scale 1.132; let through {'metered_space_heat': '100/100', 'store': '2/396', 'ceiling': '0/99'}
base instant  -6 C,  60 min, defrost every  90: COP folds  99 of 100, counted 2.206, planned 2.426, ratio 1.099; house folds 99 scale 1.081; let through {'metered_space_heat': '100/100', 'store': '396/396', 'ceiling': '99/99'}
old instant  -6 C,  60 min, defrost every  90: COP folds  33 of 100, counted 2.206, planned 2.386, ratio 1.081; house folds 99 scale 1.081; let through {'metered_space_heat': '34/100', 'store': '132/396', 'ceiling': '33/99'}
wt instant  -6 C,  60 min, defrost every  90: COP folds  99 of 100, counted 2.206, planned 2.426, ratio 1.099; house folds 99 scale 1.081; let through {'metered_space_heat': '100/100', 'store': '264/396', 'ceiling': '66/99'}
base instant  -6 C, 120 min, defrost every   0: COP folds  49 of 50, counted 2.362, planned 2.410, ratio 1.020; house folds 49 scale 0.990; let through {'metered_space_heat': '50/50', 'store': '196/196', 'ceiling': '49/49'}
old instant  -6 C, 120 min, defrost every   0: COP folds  49 of 50, counted 2.362, planned 2.410, ratio 1.020; house folds 49 scale 0.990; let through {'metered_space_heat': '50/50', 'store': '196/196', 'ceiling': '49/49'}
wt instant  -6 C, 120 min, defrost every   0: COP folds  49 of 50, counted 2.362, planned 2.410, ratio 1.020; house folds 49 scale 0.990; let through {'metered_space_heat': '50/50', 'store': '196/196', 'ceiling': '49/49'}
base instant  -6 C, 120 min, defrost every 180: COP folds  49 of 50, counted 2.285, planned 2.407, ratio 1.054; house folds 49 scale 1.020; let through {'metered_space_heat': '50/50', 'store': '196/196', 'ceiling': '49/49'}
old instant  -6 C, 120 min, defrost every 180: COP folds  17 of 50, counted 2.285, planned 2.374, ratio 1.039; house folds 49 scale 1.020; let through {'metered_space_heat': '18/50', 'store': '68/196', 'ceiling': '17/49'}
wt instant  -6 C, 120 min, defrost every 180: COP folds  49 of 50, counted 2.285, planned 2.407, ratio 1.054; house folds 49 scale 1.020; let through {'metered_space_heat': '50/50', 'store': '132/196', 'ceiling': '33/49'}
base instant  -6 C, 120 min, defrost every  60: COP folds  49 of 50, counted 2.126, planned 2.399, ratio 1.128; house folds 49 scale 1.088; let through {'metered_space_heat': '50/50', 'store': '196/196', 'ceiling': '49/49'}
old instant  -6 C, 120 min, defrost every  60: COP folds   0 of 50, counted 2.126, planned 2.280, ratio 1.072; house folds 49 scale 1.088; let through {'metered_space_heat': '1/50', 'store': '2/196', 'ceiling': '0/49'}
wt instant  -6 C, 120 min, defrost every  60: COP folds  49 of 50, counted 2.126, planned 2.399, ratio 1.128; house folds 49 scale 1.088; let through {'metered_space_heat': '50/50', 'store': '2/196', 'ceiling': '0/49'}
wt instant  -6 C, 120 min, defrost every  90 look=30: COP folds  33 of 50, counted 2.206, planned 2.384, ratio 1.081; house folds 49 scale 1.052; let through {'metered_space_heat': '34/50', 'store': '132/196', 'ceiling': '33/49'}
base instant  -6 C, 120 min, defrost every  90: COP folds  49 of 50, counted 2.206, planned 2.402, ratio 1.089; house folds 49 scale 1.052; let through {'metered_space_heat': '50/50', 'store': '196/196', 'ceiling': '49/49'}
old instant  -6 C, 120 min, defrost every  90: COP folds   0 of 50, counted 2.206, planned 2.308, ratio 1.046; house folds 49 scale 1.052; let through {'metered_space_heat': '1/50', 'store': '2/196', 'ceiling': '0/49'}
wt instant  -6 C, 120 min, defrost every  90: COP folds  49 of 50, counted 2.206, planned 2.402, ratio 1.089; house folds 49 scale 1.052; let through {'metered_space_heat': '50/50', 'store': '132/196', 'ceiling': '33/49'}
base instant  -1 C,  30 min, defrost every   0: COP folds 199 of 200, counted 2.800, planned 2.811, ratio 1.004; house folds 199 scale 0.998; let through {'metered_space_heat': '200/200', 'store': '796/796', 'ceiling': '32/199'}
old instant  -1 C,  30 min, defrost every   0: COP folds 199 of 200, counted 2.800, planned 2.811, ratio 1.004; house folds 199 scale 0.998; let through {'metered_space_heat': '200/200', 'store': '796/796', 'ceiling': '32/199'}
wt instant  -1 C,  30 min, defrost every   0: COP folds 199 of 200, counted 2.800, planned 2.811, ratio 1.004; house folds 199 scale 0.998; let through {'metered_space_heat': '200/200', 'store': '796/796', 'ceiling': '32/199'}
base instant  -1 C,  30 min, defrost every 180: COP folds 199 of 200, counted 2.708, planned 2.804, ratio 1.036; house folds 199 scale 1.044; let through {'metered_space_heat': '200/200', 'store': '796/796', 'ceiling': '49/199'}
old instant  -1 C,  30 min, defrost every 180: COP folds 166 of 200, counted 2.708, planned 2.808, ratio 1.037; house folds 199 scale 1.044; let through {'metered_space_heat': '167/200', 'store': '664/796', 'ceiling': '40/199'}
wt instant  -1 C,  30 min, defrost every 180: COP folds 199 of 200, counted 2.708, planned 2.804, ratio 1.036; house folds 199 scale 1.044; let through {'metered_space_heat': '200/200', 'store': '664/796', 'ceiling': '40/199'}
base instant  -1 C,  30 min, defrost every  60: COP folds 199 of 200, counted 2.520, planned 2.846, ratio 1.129; house folds 199 scale 1.153; let through {'metered_space_heat': '200/200', 'store': '796/796', 'ceiling': '195/199'}
old instant  -1 C,  30 min, defrost every  60: COP folds 100 of 200, counted 2.520, planned 2.844, ratio 1.129; house folds 199 scale 1.153; let through {'metered_space_heat': '101/200', 'store': '400/796', 'ceiling': '98/199'}
wt instant  -1 C,  30 min, defrost every  60: COP folds 199 of 200, counted 2.520, planned 2.846, ratio 1.129; house folds 199 scale 1.153; let through {'metered_space_heat': '200/200', 'store': '400/796', 'ceiling': '98/199'}
base instant  -1 C,  30 min, defrost every  90: COP folds 199 of 200, counted 2.615, planned 2.824, ratio 1.080; house folds 199 scale 1.096; let through {'metered_space_heat': '200/200', 'store': '796/796', 'ceiling': '195/199'}
old instant  -1 C,  30 min, defrost every  90: COP folds 133 of 200, counted 2.615, planned 2.829, ratio 1.082; house folds 199 scale 1.096; let through {'metered_space_heat': '134/200', 'store': '532/796', 'ceiling': '130/199'}
wt instant  -1 C,  30 min, defrost every  90: COP folds 199 of 200, counted 2.615, planned 2.824, ratio 1.080; house folds 199 scale 1.096; let through {'metered_space_heat': '200/200', 'store': '532/796', 'ceiling': '130/199'}
base instant  -1 C,  60 min, defrost every   0: COP folds  99 of 100, counted 2.800, planned 2.811, ratio 1.004; house folds 99 scale 0.993; let through {'metered_space_heat': '100/100', 'store': '396/396', 'ceiling': '16/99'}
old instant  -1 C,  60 min, defrost every   0: COP folds  99 of 100, counted 2.800, planned 2.811, ratio 1.004; house folds 99 scale 0.993; let through {'metered_space_heat': '100/100', 'store': '396/396', 'ceiling': '16/99'}
wt instant  -1 C,  60 min, defrost every   0: COP folds  99 of 100, counted 2.800, planned 2.811, ratio 1.004; house folds 99 scale 0.993; let through {'metered_space_heat': '100/100', 'store': '396/396', 'ceiling': '16/99'}
base instant  -1 C,  60 min, defrost every 180: COP folds  99 of 100, counted 2.708, planned 2.802, ratio 1.035; house folds 99 scale 1.034; let through {'metered_space_heat': '100/100', 'store': '396/396', 'ceiling': '25/99'}
old instant  -1 C,  60 min, defrost every 180: COP folds  66 of 100, counted 2.708, planned 2.796, ratio 1.033; house folds 99 scale 1.034; let through {'metered_space_heat': '67/100', 'store': '264/396', 'ceiling': '16/99'}
wt instant  -1 C,  60 min, defrost every 180: COP folds  99 of 100, counted 2.708, planned 2.802, ratio 1.035; house folds 99 scale 1.034; let through {'metered_space_heat': '100/100', 'store': '264/396', 'ceiling': '16/99'}
base instant  -1 C,  60 min, defrost every  60: COP folds  99 of 100, counted 2.520, planned 2.813, ratio 1.116; house folds 99 scale 1.129; let through {'metered_space_heat': '100/100', 'store': '396/396', 'ceiling': '97/99'}
old instant  -1 C,  60 min, defrost every  60: COP folds   0 of 100, counted 2.520, planned 2.560, ratio 1.016; house folds 99 scale 1.129; let through {'metered_space_heat': '1/100', 'store': '2/396', 'ceiling': '0/99'}
wt instant  -1 C,  60 min, defrost every  60: COP folds  99 of 100, counted 2.520, planned 2.813, ratio 1.116; house folds 99 scale 1.129; let through {'metered_space_heat': '100/100', 'store': '2/396', 'ceiling': '0/99'}
base instant  -1 C,  60 min, defrost every  90: COP folds  99 of 100, counted 2.615, planned 2.802, ratio 1.071; house folds 99 scale 1.079; let through {'metered_space_heat': '100/100', 'store': '396/396', 'ceiling': '97/99'}
old instant  -1 C,  60 min, defrost every  90: COP folds  33 of 100, counted 2.615, planned 2.745, ratio 1.050; house folds 99 scale 1.079; let through {'metered_space_heat': '34/100', 'store': '132/396', 'ceiling': '32/99'}
wt instant  -1 C,  60 min, defrost every  90: COP folds  99 of 100, counted 2.615, planned 2.802, ratio 1.071; house folds 99 scale 1.079; let through {'metered_space_heat': '100/100', 'store': '264/396', 'ceiling': '64/99'}
base instant  -1 C, 120 min, defrost every   0: COP folds  49 of 50, counted 2.800, planned 2.810, ratio 1.003; house folds 49 scale 0.989; let through {'metered_space_heat': '50/50', 'store': '196/196', 'ceiling': '8/49'}
old instant  -1 C, 120 min, defrost every   0: COP folds  49 of 50, counted 2.800, planned 2.810, ratio 1.003; house folds 49 scale 0.989; let through {'metered_space_heat': '50/50', 'store': '196/196', 'ceiling': '8/49'}
wt instant  -1 C, 120 min, defrost every   0: COP folds  49 of 50, counted 2.800, planned 2.810, ratio 1.003; house folds 49 scale 0.989; let through {'metered_space_heat': '50/50', 'store': '196/196', 'ceiling': '8/49'}
base instant  -1 C, 120 min, defrost every 180: COP folds  49 of 50, counted 2.708, planned 2.792, ratio 1.031; house folds 49 scale 1.018; let through {'metered_space_heat': '50/50', 'store': '196/196', 'ceiling': '12/49'}
old instant  -1 C, 120 min, defrost every 180: COP folds  17 of 50, counted 2.708, planned 2.759, ratio 1.019; house folds 49 scale 1.018; let through {'metered_space_heat': '18/50', 'store': '68/196', 'ceiling': '4/49'}
wt instant  -1 C, 120 min, defrost every 180: COP folds  49 of 50, counted 2.708, planned 2.792, ratio 1.031; house folds 49 scale 1.018; let through {'metered_space_heat': '50/50', 'store': '132/196', 'ceiling': '8/49'}
base instant  -1 C, 120 min, defrost every  60: COP folds  49 of 50, counted 2.520, planned 2.745, ratio 1.089; house folds 49 scale 1.085; let through {'metered_space_heat': '50/50', 'store': '196/196', 'ceiling': '48/49'}
old instant  -1 C, 120 min, defrost every  60: COP folds   0 of 50, counted 2.520, planned 2.561, ratio 1.016; house folds 49 scale 1.085; let through {'metered_space_heat': '1/50', 'store': '2/196', 'ceiling': '0/49'}
wt instant  -1 C, 120 min, defrost every  60: COP folds  49 of 50, counted 2.520, planned 2.745, ratio 1.089; house folds 49 scale 1.085; let through {'metered_space_heat': '50/50', 'store': '2/196', 'ceiling': '0/49'}
base instant  -1 C, 120 min, defrost every  90: COP folds  49 of 50, counted 2.615, planned 2.766, ratio 1.058; house folds 49 scale 1.050; let through {'metered_space_heat': '50/50', 'store': '196/196', 'ceiling': '48/49'}
old instant  -1 C, 120 min, defrost every  90: COP folds   0 of 50, counted 2.615, planned 2.641, ratio 1.010; house folds 49 scale 1.050; let through {'metered_space_heat': '1/50', 'store': '2/196', 'ceiling': '0/49'}
wt instant  -1 C, 120 min, defrost every  90: COP folds  49 of 50, counted 2.615, planned 2.766, ratio 1.058; house folds 49 scale 1.050; let through {'metered_space_heat': '50/50', 'store': '132/196', 'ceiling': '32/49'}
base meter    -6 C,  30 min, defrost every   0: COP folds 199 of 200, counted 2.362, planned 2.421, ratio 1.025; house folds 199 scale 0.998; let through {'metered_space_heat': '200/200', 'store': '796/796', 'ceiling': '199/199'}
old meter    -6 C,  30 min, defrost every   0: COP folds 199 of 200, counted 2.362, planned 2.421, ratio 1.025; house folds 199 scale 0.998; let through {'metered_space_heat': '200/200', 'store': '796/796', 'ceiling': '199/199'}
wt meter    -6 C,  30 min, defrost every   0: COP folds 199 of 200, counted 2.362, planned 2.421, ratio 1.025; house folds 199 scale 0.998; let through {'metered_space_heat': '200/200', 'store': '796/796', 'ceiling': '199/199'}
base meter    -6 C,  30 min, defrost every 180: COP folds 199 of 200, counted 2.285, planned 2.340, ratio 1.024; house folds 199 scale 1.014; let through {'metered_space_heat': '200/200', 'store': '796/796', 'ceiling': '199/199'}
old meter    -6 C,  30 min, defrost every 180: COP folds 166 of 200, counted 2.285, planned 2.425, ratio 1.061; house folds 199 scale 1.014; let through {'metered_space_heat': '167/200', 'store': '664/796', 'ceiling': '166/199'}
wt meter    -6 C,  30 min, defrost every 180: COP folds 199 of 200, counted 2.285, planned 2.340, ratio 1.024; house folds 199 scale 1.014; let through {'metered_space_heat': '200/200', 'store': '664/796', 'ceiling': '166/199'}
base meter    -6 C,  30 min, defrost every  60: COP folds 199 of 200, counted 2.126, planned 2.209, ratio 1.039; house folds 199 scale 1.051; let through {'metered_space_heat': '200/200', 'store': '796/796', 'ceiling': '199/199'}
old meter    -6 C,  30 min, defrost every  60: COP folds 100 of 200, counted 2.126, planned 2.445, ratio 1.150; house folds 199 scale 1.051; let through {'metered_space_heat': '101/200', 'store': '400/796', 'ceiling': '100/199'}
wt meter    -6 C,  30 min, defrost every  60: COP folds 199 of 200, counted 2.126, planned 2.209, ratio 1.039; house folds 199 scale 1.051; let through {'metered_space_heat': '200/200', 'store': '400/796', 'ceiling': '100/199'}
wt meter    -6 C,  30 min, defrost every  90 look=30: COP folds 133 of 200, counted 2.206, planned 2.437, ratio 1.104; house folds 199 scale 1.032; let through {'metered_space_heat': '134/200', 'store': '532/796', 'ceiling': '133/199'}
base meter    -6 C,  30 min, defrost every  90: COP folds 199 of 200, counted 2.206, planned 2.274, ratio 1.031; house folds 199 scale 1.032; let through {'metered_space_heat': '200/200', 'store': '796/796', 'ceiling': '199/199'}
old meter    -6 C,  30 min, defrost every  90: COP folds 133 of 200, counted 2.206, planned 2.437, ratio 1.104; house folds 199 scale 1.032; let through {'metered_space_heat': '134/200', 'store': '532/796', 'ceiling': '133/199'}
wt meter    -6 C,  30 min, defrost every  90: COP folds 199 of 200, counted 2.206, planned 2.274, ratio 1.031; house folds 199 scale 1.032; let through {'metered_space_heat': '200/200', 'store': '532/796', 'ceiling': '133/199'}
base meter    -6 C,  60 min, defrost every   0: COP folds  99 of 100, counted 2.362, planned 2.420, ratio 1.024; house folds 99 scale 0.994; let through {'metered_space_heat': '100/100', 'store': '396/396', 'ceiling': '99/99'}
old meter    -6 C,  60 min, defrost every   0: COP folds  99 of 100, counted 2.362, planned 2.420, ratio 1.024; house folds 99 scale 0.994; let through {'metered_space_heat': '100/100', 'store': '396/396', 'ceiling': '99/99'}
wt meter    -6 C,  60 min, defrost every   0: COP folds  99 of 100, counted 2.362, planned 2.420, ratio 1.024; house folds 99 scale 0.994; let through {'metered_space_heat': '100/100', 'store': '396/396', 'ceiling': '99/99'}
base meter    -6 C,  60 min, defrost every 180: COP folds  99 of 100, counted 2.285, planned 2.262, ratio 0.990; house folds 99 scale 0.980; let through {'metered_space_heat': '100/100', 'store': '396/396', 'ceiling': '99/99'}
old meter    -6 C,  60 min, defrost every 180: COP folds  66 of 100, counted 2.285, planned 2.414, ratio 1.057; house folds 99 scale 0.980; let through {'metered_space_heat': '67/100', 'store': '264/396', 'ceiling': '66/99'}
wt meter    -6 C,  60 min, defrost every 180: COP folds  99 of 100, counted 2.285, planned 2.262, ratio 0.990; house folds 99 scale 0.980; let through {'metered_space_heat': '100/100', 'store': '264/396', 'ceiling': '66/99'}
base meter    -6 C,  60 min, defrost every  60: COP folds  99 of 100, counted 2.126, planned 1.970, ratio 0.927; house folds 99 scale 0.948; let through {'metered_space_heat': '100/100', 'store': '396/396', 'ceiling': '99/99'}
old meter    -6 C,  60 min, defrost every  60: COP folds   0 of 100, counted 2.126, planned 2.280, ratio 1.072; house folds 99 scale 0.948; let through {'metered_space_heat': '1/100', 'store': '2/396', 'ceiling': '0/99'}
wt meter    -6 C,  60 min, defrost every  60: COP folds  99 of 100, counted 2.126, planned 1.970, ratio 0.927; house folds 99 scale 0.948; let through {'metered_space_heat': '100/100', 'store': '2/396', 'ceiling': '0/99'}
base meter    -6 C,  60 min, defrost every  90: COP folds  99 of 100, counted 2.206, planned 2.267, ratio 1.027; house folds 99 scale 1.023; let through {'metered_space_heat': '100/100', 'store': '396/396', 'ceiling': '99/99'}
old meter    -6 C,  60 min, defrost every  90: COP folds  33 of 100, counted 2.206, planned 2.386, ratio 1.081; house folds 99 scale 1.023; let through {'metered_space_heat': '34/100', 'store': '132/396', 'ceiling': '33/99'}
wt meter    -6 C,  60 min, defrost every  90: COP folds  99 of 100, counted 2.206, planned 2.267, ratio 1.027; house folds 99 scale 1.023; let through {'metered_space_heat': '100/100', 'store': '264/396', 'ceiling': '66/99'}
base meter    -6 C, 120 min, defrost every   0: COP folds  49 of 50, counted 2.362, planned 2.410, ratio 1.020; house folds 49 scale 0.990; let through {'metered_space_heat': '50/50', 'store': '196/196', 'ceiling': '49/49'}
old meter    -6 C, 120 min, defrost every   0: COP folds  49 of 50, counted 2.362, planned 2.410, ratio 1.020; house folds 49 scale 0.990; let through {'metered_space_heat': '50/50', 'store': '196/196', 'ceiling': '49/49'}
wt meter    -6 C, 120 min, defrost every   0: COP folds  49 of 50, counted 2.362, planned 2.410, ratio 1.020; house folds 49 scale 0.990; let through {'metered_space_heat': '50/50', 'store': '196/196', 'ceiling': '49/49'}
base meter    -6 C, 120 min, defrost every 180: COP folds  49 of 50, counted 2.285, planned 2.283, ratio 0.999; house folds 49 scale 0.981; let through {'metered_space_heat': '50/50', 'store': '196/196', 'ceiling': '49/49'}
old meter    -6 C, 120 min, defrost every 180: COP folds  17 of 50, counted 2.285, planned 2.374, ratio 1.039; house folds 49 scale 0.981; let through {'metered_space_heat': '18/50', 'store': '68/196', 'ceiling': '17/49'}
wt meter    -6 C, 120 min, defrost every 180: COP folds  49 of 50, counted 2.285, planned 2.283, ratio 0.999; house folds 49 scale 0.981; let through {'metered_space_heat': '50/50', 'store': '132/196', 'ceiling': '33/49'}
base meter    -6 C, 120 min, defrost every  60: COP folds  49 of 50, counted 2.126, planned 2.022, ratio 0.951; house folds 49 scale 0.959; let through {'metered_space_heat': '50/50', 'store': '196/196', 'ceiling': '49/49'}
old meter    -6 C, 120 min, defrost every  60: COP folds   0 of 50, counted 2.126, planned 2.280, ratio 1.072; house folds 49 scale 0.959; let through {'metered_space_heat': '1/50', 'store': '2/196', 'ceiling': '0/49'}
wt meter    -6 C, 120 min, defrost every  60: COP folds  49 of 50, counted 2.126, planned 2.022, ratio 0.951; house folds 49 scale 0.959; let through {'metered_space_heat': '50/50', 'store': '2/196', 'ceiling': '0/49'}
wt meter    -6 C, 120 min, defrost every  90 look=30: COP folds  33 of 50, counted 2.206, planned 2.384, ratio 1.081; house folds 49 scale 1.012; let through {'metered_space_heat': '34/50', 'store': '132/196', 'ceiling': '33/49'}
base meter    -6 C, 120 min, defrost every  90: COP folds  49 of 50, counted 2.206, planned 2.278, ratio 1.032; house folds 49 scale 1.012; let through {'metered_space_heat': '50/50', 'store': '196/196', 'ceiling': '49/49'}
old meter    -6 C, 120 min, defrost every  90: COP folds   0 of 50, counted 2.206, planned 2.308, ratio 1.046; house folds 49 scale 1.012; let through {'metered_space_heat': '1/50', 'store': '2/196', 'ceiling': '0/49'}
wt meter    -6 C, 120 min, defrost every  90: COP folds  49 of 50, counted 2.206, planned 2.278, ratio 1.032; house folds 49 scale 1.012; let through {'metered_space_heat': '50/50', 'store': '132/196', 'ceiling': '33/49'}
base meter    -1 C,  30 min, defrost every   0: COP folds 199 of 200, counted 2.800, planned 2.811, ratio 1.004; house folds 199 scale 0.998; let through {'metered_space_heat': '200/200', 'store': '796/796', 'ceiling': '32/199'}
old meter    -1 C,  30 min, defrost every   0: COP folds 199 of 200, counted 2.800, planned 2.811, ratio 1.004; house folds 199 scale 0.998; let through {'metered_space_heat': '200/200', 'store': '796/796', 'ceiling': '32/199'}
wt meter    -1 C,  30 min, defrost every   0: COP folds 199 of 200, counted 2.800, planned 2.811, ratio 1.004; house folds 199 scale 0.998; let through {'metered_space_heat': '200/200', 'store': '796/796', 'ceiling': '32/199'}
base meter    -1 C,  30 min, defrost every 180: COP folds 199 of 200, counted 2.708, planned 2.707, ratio 1.000; house folds 199 scale 1.013; let through {'metered_space_heat': '200/200', 'store': '796/796', 'ceiling': '49/199'}
old meter    -1 C,  30 min, defrost every 180: COP folds 166 of 200, counted 2.708, planned 2.808, ratio 1.037; house folds 199 scale 1.013; let through {'metered_space_heat': '167/200', 'store': '664/796', 'ceiling': '40/199'}
wt meter    -1 C,  30 min, defrost every 180: COP folds 199 of 200, counted 2.708, planned 2.707, ratio 1.000; house folds 199 scale 1.013; let through {'metered_space_heat': '200/200', 'store': '664/796', 'ceiling': '40/199'}
base meter    -1 C,  30 min, defrost every  60: COP folds 199 of 200, counted 2.520, planned 2.567, ratio 1.019; house folds 199 scale 1.049; let through {'metered_space_heat': '200/200', 'store': '796/796', 'ceiling': '195/199'}
old meter    -1 C,  30 min, defrost every  60: COP folds 100 of 200, counted 2.520, planned 2.844, ratio 1.129; house folds 199 scale 1.049; let through {'metered_space_heat': '101/200', 'store': '400/796', 'ceiling': '98/199'}
wt meter    -1 C,  30 min, defrost every  60: COP folds 199 of 200, counted 2.520, planned 2.567, ratio 1.019; house folds 199 scale 1.049; let through {'metered_space_heat': '200/200', 'store': '400/796', 'ceiling': '98/199'}
base meter    -1 C,  30 min, defrost every  90: COP folds 199 of 200, counted 2.615, planned 2.637, ratio 1.009; house folds 199 scale 1.031; let through {'metered_space_heat': '200/200', 'store': '796/796', 'ceiling': '195/199'}
old meter    -1 C,  30 min, defrost every  90: COP folds 133 of 200, counted 2.615, planned 2.829, ratio 1.082; house folds 199 scale 1.031; let through {'metered_space_heat': '134/200', 'store': '532/796', 'ceiling': '130/199'}
wt meter    -1 C,  30 min, defrost every  90: COP folds 199 of 200, counted 2.615, planned 2.637, ratio 1.009; house folds 199 scale 1.031; let through {'metered_space_heat': '200/200', 'store': '532/796', 'ceiling': '130/199'}
base meter    -1 C,  60 min, defrost every   0: COP folds  99 of 100, counted 2.800, planned 2.811, ratio 1.004; house folds 99 scale 0.993; let through {'metered_space_heat': '100/100', 'store': '396/396', 'ceiling': '16/99'}
old meter    -1 C,  60 min, defrost every   0: COP folds  99 of 100, counted 2.800, planned 2.811, ratio 1.004; house folds 99 scale 0.993; let through {'metered_space_heat': '100/100', 'store': '396/396', 'ceiling': '16/99'}
wt meter    -1 C,  60 min, defrost every   0: COP folds  99 of 100, counted 2.800, planned 2.811, ratio 1.004; house folds 99 scale 0.993; let through {'metered_space_heat': '100/100', 'store': '396/396', 'ceiling': '16/99'}
base meter    -1 C,  60 min, defrost every 180: COP folds  99 of 100, counted 2.708, planned 2.619, ratio 0.967; house folds 99 scale 0.980; let through {'metered_space_heat': '100/100', 'store': '396/396', 'ceiling': '25/99'}
old meter    -1 C,  60 min, defrost every 180: COP folds  66 of 100, counted 2.708, planned 2.796, ratio 1.033; house folds 99 scale 0.980; let through {'metered_space_heat': '67/100', 'store': '264/396', 'ceiling': '16/99'}
wt meter    -1 C,  60 min, defrost every 180: COP folds  99 of 100, counted 2.708, planned 2.619, ratio 0.967; house folds 99 scale 0.980; let through {'metered_space_heat': '100/100', 'store': '264/396', 'ceiling': '16/99'}
base meter    -1 C,  60 min, defrost every  60: COP folds  99 of 100, counted 2.520, planned 2.275, ratio 0.903; house folds 99 scale 0.948; let through {'metered_space_heat': '100/100', 'store': '396/396', 'ceiling': '97/99'}
old meter    -1 C,  60 min, defrost every  60: COP folds   0 of 100, counted 2.520, planned 2.560, ratio 1.016; house folds 99 scale 0.948; let through {'metered_space_heat': '1/100', 'store': '2/396', 'ceiling': '0/99'}
wt meter    -1 C,  60 min, defrost every  60: COP folds  99 of 100, counted 2.520, planned 2.275, ratio 0.903; house folds 99 scale 0.948; let through {'metered_space_heat': '100/100', 'store': '2/396', 'ceiling': '0/99'}
base meter    -1 C,  60 min, defrost every  90: COP folds  99 of 100, counted 2.615, planned 2.618, ratio 1.001; house folds 99 scale 1.022; let through {'metered_space_heat': '100/100', 'store': '396/396', 'ceiling': '97/99'}
old meter    -1 C,  60 min, defrost every  90: COP folds  33 of 100, counted 2.615, planned 2.745, ratio 1.050; house folds 99 scale 1.022; let through {'metered_space_heat': '34/100', 'store': '132/396', 'ceiling': '32/99'}
wt meter    -1 C,  60 min, defrost every  90: COP folds  99 of 100, counted 2.615, planned 2.618, ratio 1.001; house folds 99 scale 1.022; let through {'metered_space_heat': '100/100', 'store': '264/396', 'ceiling': '64/99'}
base meter    -1 C, 120 min, defrost every   0: COP folds  49 of 50, counted 2.800, planned 2.810, ratio 1.003; house folds 49 scale 0.989; let through {'metered_space_heat': '50/50', 'store': '196/196', 'ceiling': '8/49'}
old meter    -1 C, 120 min, defrost every   0: COP folds  49 of 50, counted 2.800, planned 2.810, ratio 1.003; house folds 49 scale 0.989; let through {'metered_space_heat': '50/50', 'store': '196/196', 'ceiling': '8/49'}
wt meter    -1 C, 120 min, defrost every   0: COP folds  49 of 50, counted 2.800, planned 2.810, ratio 1.003; house folds 49 scale 0.989; let through {'metered_space_heat': '50/50', 'store': '196/196', 'ceiling': '8/49'}
base meter    -1 C, 120 min, defrost every 180: COP folds  49 of 50, counted 2.708, planned 2.648, ratio 0.978; house folds 49 scale 0.981; let through {'metered_space_heat': '50/50', 'store': '196/196', 'ceiling': '12/49'}
old meter    -1 C, 120 min, defrost every 180: COP folds  17 of 50, counted 2.708, planned 2.759, ratio 1.019; house folds 49 scale 0.981; let through {'metered_space_heat': '18/50', 'store': '68/196', 'ceiling': '4/49'}
wt meter    -1 C, 120 min, defrost every 180: COP folds  49 of 50, counted 2.708, planned 2.648, ratio 0.978; house folds 49 scale 0.981; let through {'metered_space_heat': '50/50', 'store': '132/196', 'ceiling': '8/49'}
base meter    -1 C, 120 min, defrost every  60: COP folds  49 of 50, counted 2.520, planned 2.311, ratio 0.917; house folds 49 scale 0.959; let through {'metered_space_heat': '50/50', 'store': '196/196', 'ceiling': '48/49'}
old meter    -1 C, 120 min, defrost every  60: COP folds   0 of 50, counted 2.520, planned 2.561, ratio 1.016; house folds 49 scale 0.959; let through {'metered_space_heat': '1/50', 'store': '2/196', 'ceiling': '0/49'}
wt meter    -1 C, 120 min, defrost every  60: COP folds  49 of 50, counted 2.520, planned 2.311, ratio 0.917; house folds 49 scale 0.959; let through {'metered_space_heat': '50/50', 'store': '2/196', 'ceiling': '0/49'}
base meter    -1 C, 120 min, defrost every  90: COP folds  49 of 50, counted 2.615, planned 2.623, ratio 1.003; house folds 49 scale 1.011; let through {'metered_space_heat': '50/50', 'store': '196/196', 'ceiling': '48/49'}
old meter    -1 C, 120 min, defrost every  90: COP folds   0 of 50, counted 2.615, planned 2.641, ratio 1.010; house folds 49 scale 1.011; let through {'metered_space_heat': '1/50', 'store': '2/196', 'ceiling': '0/49'}
wt meter    -1 C, 120 min, defrost every  90: COP folds  49 of 50, counted 2.615, planned 2.623, ratio 1.003; house folds 49 scale 1.011; let through {'metered_space_heat': '50/50', 'store': '132/196', 'ceiling': '32/49'}
base recover  -6 C,  30 min, defrost every   0: COP folds 199 of 200, counted 2.362, planned 2.421, ratio 1.025; house folds 199 scale 0.998; let through {'metered_space_heat': '200/200', 'store': '796/796', 'ceiling': '199/199'}
old recover  -6 C,  30 min, defrost every   0: COP folds 199 of 200, counted 2.362, planned 2.421, ratio 1.025; house folds 199 scale 0.998; let through {'metered_space_heat': '200/200', 'store': '796/796', 'ceiling': '199/199'}
wt recover  -6 C,  30 min, defrost every   0: COP folds 199 of 200, counted 2.362, planned 2.421, ratio 1.025; house folds 199 scale 0.998; let through {'metered_space_heat': '200/200', 'store': '796/796', 'ceiling': '199/199'}
base recover  -6 C,  30 min, defrost every 180: COP folds 199 of 200, counted 2.285, planned 2.322, ratio 1.016; house folds 199 scale 1.009; let through {'metered_space_heat': '200/200', 'store': '796/796', 'ceiling': '199/199'}
old recover  -6 C,  30 min, defrost every 180: COP folds 166 of 200, counted 2.285, planned 2.425, ratio 1.061; house folds 199 scale 1.009; let through {'metered_space_heat': '167/200', 'store': '664/796', 'ceiling': '166/199'}
wt recover  -6 C,  30 min, defrost every 180: COP folds 199 of 200, counted 2.285, planned 2.322, ratio 1.016; house folds 199 scale 1.009; let through {'metered_space_heat': '200/200', 'store': '664/796', 'ceiling': '166/199'}
base recover  -6 C,  30 min, defrost every  60: COP folds 199 of 200, counted 2.126, planned 2.234, ratio 1.051; house folds 199 scale 1.069; let through {'metered_space_heat': '200/200', 'store': '796/796', 'ceiling': '199/199'}
old recover  -6 C,  30 min, defrost every  60: COP folds 100 of 200, counted 2.126, planned 2.445, ratio 1.150; house folds 199 scale 1.069; let through {'metered_space_heat': '101/200', 'store': '400/796', 'ceiling': '100/199'}
wt recover  -6 C,  30 min, defrost every  60: COP folds 199 of 200, counted 2.126, planned 2.234, ratio 1.051; house folds 199 scale 1.069; let through {'metered_space_heat': '200/200', 'store': '400/796', 'ceiling': '100/199'}
wt recover  -6 C,  30 min, defrost every  90 look=30: COP folds 133 of 200, counted 2.206, planned 2.437, ratio 1.104; house folds 199 scale 1.037; let through {'metered_space_heat': '134/200', 'store': '532/796', 'ceiling': '133/199'}
base recover  -6 C,  30 min, defrost every  90: COP folds 199 of 200, counted 2.206, planned 2.286, ratio 1.036; house folds 199 scale 1.037; let through {'metered_space_heat': '200/200', 'store': '796/796', 'ceiling': '199/199'}
old recover  -6 C,  30 min, defrost every  90: COP folds 133 of 200, counted 2.206, planned 2.437, ratio 1.104; house folds 199 scale 1.037; let through {'metered_space_heat': '134/200', 'store': '532/796', 'ceiling': '133/199'}
wt recover  -6 C,  30 min, defrost every  90: COP folds 199 of 200, counted 2.206, planned 2.286, ratio 1.036; house folds 199 scale 1.037; let through {'metered_space_heat': '200/200', 'store': '532/796', 'ceiling': '133/199'}
base recover  -6 C,  60 min, defrost every   0: COP folds  99 of 100, counted 2.362, planned 2.420, ratio 1.024; house folds 99 scale 0.994; let through {'metered_space_heat': '100/100', 'store': '396/396', 'ceiling': '99/99'}
old recover  -6 C,  60 min, defrost every   0: COP folds  99 of 100, counted 2.362, planned 2.420, ratio 1.024; house folds 99 scale 0.994; let through {'metered_space_heat': '100/100', 'store': '396/396', 'ceiling': '99/99'}
wt recover  -6 C,  60 min, defrost every   0: COP folds  99 of 100, counted 2.362, planned 2.420, ratio 1.024; house folds 99 scale 0.994; let through {'metered_space_heat': '100/100', 'store': '396/396', 'ceiling': '99/99'}
base recover  -6 C,  60 min, defrost every 180: COP folds  99 of 100, counted 2.285, planned 2.232, ratio 0.977; house folds 99 scale 0.971; let through {'metered_space_heat': '100/100', 'store': '396/396', 'ceiling': '99/99'}
old recover  -6 C,  60 min, defrost every 180: COP folds  66 of 100, counted 2.285, planned 2.414, ratio 1.057; house folds 99 scale 0.971; let through {'metered_space_heat': '67/100', 'store': '264/396', 'ceiling': '66/99'}
wt recover  -6 C,  60 min, defrost every 180: COP folds  99 of 100, counted 2.285, planned 2.232, ratio 0.977; house folds 99 scale 0.971; let through {'metered_space_heat': '100/100', 'store': '264/396', 'ceiling': '66/99'}
base recover  -6 C,  60 min, defrost every  60: COP folds  99 of 100, counted 2.126, planned 2.033, ratio 0.956; house folds 99 scale 0.979; let through {'metered_space_heat': '100/100', 'store': '396/396', 'ceiling': '99/99'}
old recover  -6 C,  60 min, defrost every  60: COP folds   0 of 100, counted 2.126, planned 2.280, ratio 1.072; house folds 99 scale 0.979; let through {'metered_space_heat': '1/100', 'store': '2/396', 'ceiling': '0/99'}
wt recover  -6 C,  60 min, defrost every  60: COP folds  99 of 100, counted 2.126, planned 2.033, ratio 0.956; house folds 99 scale 0.979; let through {'metered_space_heat': '100/100', 'store': '2/396', 'ceiling': '0/99'}
base recover  -6 C,  60 min, defrost every  90: COP folds  99 of 100, counted 2.206, planned 2.236, ratio 1.014; house folds 99 scale 1.013; let through {'metered_space_heat': '100/100', 'store': '396/396', 'ceiling': '99/99'}
old recover  -6 C,  60 min, defrost every  90: COP folds  33 of 100, counted 2.206, planned 2.386, ratio 1.081; house folds 99 scale 1.013; let through {'metered_space_heat': '34/100', 'store': '132/396', 'ceiling': '33/99'}
wt recover  -6 C,  60 min, defrost every  90: COP folds  99 of 100, counted 2.206, planned 2.236, ratio 1.014; house folds 99 scale 1.013; let through {'metered_space_heat': '100/100', 'store': '264/396', 'ceiling': '66/99'}
base recover  -6 C, 120 min, defrost every   0: COP folds  49 of 50, counted 2.362, planned 2.410, ratio 1.020; house folds 49 scale 0.990; let through {'metered_space_heat': '50/50', 'store': '196/196', 'ceiling': '49/49'}
old recover  -6 C, 120 min, defrost every   0: COP folds  49 of 50, counted 2.362, planned 2.410, ratio 1.020; house folds 49 scale 0.990; let through {'metered_space_heat': '50/50', 'store': '196/196', 'ceiling': '49/49'}
wt recover  -6 C, 120 min, defrost every   0: COP folds  49 of 50, counted 2.362, planned 2.410, ratio 1.020; house folds 49 scale 0.990; let through {'metered_space_heat': '50/50', 'store': '196/196', 'ceiling': '49/49'}
base recover  -6 C, 120 min, defrost every 180: COP folds  49 of 50, counted 2.285, planned 2.325, ratio 1.018; house folds 49 scale 0.994; let through {'metered_space_heat': '50/50', 'store': '196/196', 'ceiling': '49/49'}
old recover  -6 C, 120 min, defrost every 180: COP folds  17 of 50, counted 2.285, planned 2.374, ratio 1.039; house folds 49 scale 0.994; let through {'metered_space_heat': '18/50', 'store': '68/196', 'ceiling': '17/49'}
wt recover  -6 C, 120 min, defrost every 180: COP folds  49 of 50, counted 2.285, planned 2.325, ratio 1.018; house folds 49 scale 0.994; let through {'metered_space_heat': '50/50', 'store': '132/196', 'ceiling': '33/49'}
base recover  -6 C, 120 min, defrost every  60: COP folds  49 of 50, counted 2.126, planned 2.140, ratio 1.007; house folds 49 scale 1.001; let through {'metered_space_heat': '50/50', 'store': '196/196', 'ceiling': '49/49'}
old recover  -6 C, 120 min, defrost every  60: COP folds   0 of 50, counted 2.126, planned 2.280, ratio 1.072; house folds 49 scale 1.001; let through {'metered_space_heat': '1/50', 'store': '2/196', 'ceiling': '0/49'}
wt recover  -6 C, 120 min, defrost every  60: COP folds  49 of 50, counted 2.126, planned 2.140, ratio 1.007; house folds 49 scale 1.001; let through {'metered_space_heat': '50/50', 'store': '2/196', 'ceiling': '0/49'}
wt recover  -6 C, 120 min, defrost every  90 look=30: COP folds  33 of 50, counted 2.206, planned 2.384, ratio 1.081; house folds 49 scale 1.025; let through {'metered_space_heat': '34/50', 'store': '132/196', 'ceiling': '33/49'}
base recover  -6 C, 120 min, defrost every  90: COP folds  49 of 50, counted 2.206, planned 2.319, ratio 1.051; house folds 49 scale 1.025; let through {'metered_space_heat': '50/50', 'store': '196/196', 'ceiling': '49/49'}
old recover  -6 C, 120 min, defrost every  90: COP folds   0 of 50, counted 2.206, planned 2.308, ratio 1.046; house folds 49 scale 1.025; let through {'metered_space_heat': '1/50', 'store': '2/196', 'ceiling': '0/49'}
wt recover  -6 C, 120 min, defrost every  90: COP folds  49 of 50, counted 2.206, planned 2.319, ratio 1.051; house folds 49 scale 1.025; let through {'metered_space_heat': '50/50', 'store': '132/196', 'ceiling': '33/49'}
base recover  -1 C,  30 min, defrost every   0: COP folds 199 of 200, counted 2.800, planned 2.811, ratio 1.004; house folds 199 scale 0.998; let through {'metered_space_heat': '200/200', 'store': '796/796', 'ceiling': '32/199'}
old recover  -1 C,  30 min, defrost every   0: COP folds 199 of 200, counted 2.800, planned 2.811, ratio 1.004; house folds 199 scale 0.998; let through {'metered_space_heat': '200/200', 'store': '796/796', 'ceiling': '32/199'}
wt recover  -1 C,  30 min, defrost every   0: COP folds 199 of 200, counted 2.800, planned 2.811, ratio 1.004; house folds 199 scale 0.998; let through {'metered_space_heat': '200/200', 'store': '796/796', 'ceiling': '32/199'}
base recover  -1 C,  30 min, defrost every 180: COP folds 199 of 200, counted 2.708, planned 2.686, ratio 0.992; house folds 199 scale 1.008; let through {'metered_space_heat': '200/200', 'store': '796/796', 'ceiling': '49/199'}
old recover  -1 C,  30 min, defrost every 180: COP folds 166 of 200, counted 2.708, planned 2.808, ratio 1.037; house folds 199 scale 1.008; let through {'metered_space_heat': '167/200', 'store': '664/796', 'ceiling': '40/199'}
wt recover  -1 C,  30 min, defrost every 180: COP folds 199 of 200, counted 2.708, planned 2.686, ratio 0.992; house folds 199 scale 1.008; let through {'metered_space_heat': '200/200', 'store': '664/796', 'ceiling': '40/199'}
base recover  -1 C,  30 min, defrost every  60: COP folds 199 of 200, counted 2.520, planned 2.597, ratio 1.031; house folds 199 scale 1.067; let through {'metered_space_heat': '200/200', 'store': '796/796', 'ceiling': '195/199'}
old recover  -1 C,  30 min, defrost every  60: COP folds 100 of 200, counted 2.520, planned 2.844, ratio 1.129; house folds 199 scale 1.067; let through {'metered_space_heat': '101/200', 'store': '400/796', 'ceiling': '98/199'}
wt recover  -1 C,  30 min, defrost every  60: COP folds 199 of 200, counted 2.520, planned 2.597, ratio 1.031; house folds 199 scale 1.067; let through {'metered_space_heat': '200/200', 'store': '400/796', 'ceiling': '98/199'}
base recover  -1 C,  30 min, defrost every  90: COP folds 199 of 200, counted 2.615, planned 2.651, ratio 1.014; house folds 199 scale 1.036; let through {'metered_space_heat': '200/200', 'store': '796/796', 'ceiling': '195/199'}
old recover  -1 C,  30 min, defrost every  90: COP folds 133 of 200, counted 2.615, planned 2.829, ratio 1.082; house folds 199 scale 1.036; let through {'metered_space_heat': '134/200', 'store': '532/796', 'ceiling': '130/199'}
wt recover  -1 C,  30 min, defrost every  90: COP folds 199 of 200, counted 2.615, planned 2.651, ratio 1.014; house folds 199 scale 1.036; let through {'metered_space_heat': '200/200', 'store': '532/796', 'ceiling': '130/199'}
base recover  -1 C,  60 min, defrost every   0: COP folds  99 of 100, counted 2.800, planned 2.811, ratio 1.004; house folds 99 scale 0.993; let through {'metered_space_heat': '100/100', 'store': '396/396', 'ceiling': '16/99'}
old recover  -1 C,  60 min, defrost every   0: COP folds  99 of 100, counted 2.800, planned 2.811, ratio 1.004; house folds 99 scale 0.993; let through {'metered_space_heat': '100/100', 'store': '396/396', 'ceiling': '16/99'}
wt recover  -1 C,  60 min, defrost every   0: COP folds  99 of 100, counted 2.800, planned 2.811, ratio 1.004; house folds 99 scale 0.993; let through {'metered_space_heat': '100/100', 'store': '396/396', 'ceiling': '16/99'}
base recover  -1 C,  60 min, defrost every 180: COP folds  99 of 100, counted 2.708, planned 2.584, ratio 0.954; house folds 99 scale 0.970; let through {'metered_space_heat': '100/100', 'store': '396/396', 'ceiling': '25/99'}
old recover  -1 C,  60 min, defrost every 180: COP folds  66 of 100, counted 2.708, planned 2.796, ratio 1.033; house folds 99 scale 0.970; let through {'metered_space_heat': '67/100', 'store': '264/396', 'ceiling': '16/99'}
wt recover  -1 C,  60 min, defrost every 180: COP folds  99 of 100, counted 2.708, planned 2.584, ratio 0.954; house folds 99 scale 0.970; let through {'metered_space_heat': '100/100', 'store': '264/396', 'ceiling': '16/99'}
base recover  -1 C,  60 min, defrost every  60: COP folds  99 of 100, counted 2.520, planned 2.348, ratio 0.932; house folds 99 scale 0.978; let through {'metered_space_heat': '100/100', 'store': '396/396', 'ceiling': '97/99'}
old recover  -1 C,  60 min, defrost every  60: COP folds   0 of 100, counted 2.520, planned 2.560, ratio 1.016; house folds 99 scale 0.978; let through {'metered_space_heat': '1/100', 'store': '2/396', 'ceiling': '0/99'}
wt recover  -1 C,  60 min, defrost every  60: COP folds  99 of 100, counted 2.520, planned 2.348, ratio 0.932; house folds 99 scale 0.978; let through {'metered_space_heat': '100/100', 'store': '2/396', 'ceiling': '0/99'}
base recover  -1 C,  60 min, defrost every  90: COP folds  99 of 100, counted 2.615, planned 2.583, ratio 0.988; house folds 99 scale 1.012; let through {'metered_space_heat': '100/100', 'store': '396/396', 'ceiling': '97/99'}
old recover  -1 C,  60 min, defrost every  90: COP folds  33 of 100, counted 2.615, planned 2.745, ratio 1.050; house folds 99 scale 1.012; let through {'metered_space_heat': '34/100', 'store': '132/396', 'ceiling': '32/99'}
wt recover  -1 C,  60 min, defrost every  90: COP folds  99 of 100, counted 2.615, planned 2.583, ratio 0.988; house folds 99 scale 1.012; let through {'metered_space_heat': '100/100', 'store': '264/396', 'ceiling': '64/99'}
base recover  -1 C, 120 min, defrost every   0: COP folds  49 of 50, counted 2.800, planned 2.810, ratio 1.003; house folds 49 scale 0.989; let through {'metered_space_heat': '50/50', 'store': '196/196', 'ceiling': '8/49'}
old recover  -1 C, 120 min, defrost every   0: COP folds  49 of 50, counted 2.800, planned 2.810, ratio 1.003; house folds 49 scale 0.989; let through {'metered_space_heat': '50/50', 'store': '196/196', 'ceiling': '8/49'}
wt recover  -1 C, 120 min, defrost every   0: COP folds  49 of 50, counted 2.800, planned 2.810, ratio 1.003; house folds 49 scale 0.989; let through {'metered_space_heat': '50/50', 'store': '196/196', 'ceiling': '8/49'}
base recover  -1 C, 120 min, defrost every 180: COP folds  49 of 50, counted 2.708, planned 2.696, ratio 0.996; house folds 49 scale 0.993; let through {'metered_space_heat': '50/50', 'store': '196/196', 'ceiling': '12/49'}
old recover  -1 C, 120 min, defrost every 180: COP folds  17 of 50, counted 2.708, planned 2.759, ratio 1.019; house folds 49 scale 0.993; let through {'metered_space_heat': '18/50', 'store': '68/196', 'ceiling': '4/49'}
wt recover  -1 C, 120 min, defrost every 180: COP folds  49 of 50, counted 2.708, planned 2.696, ratio 0.996; house folds 49 scale 0.993; let through {'metered_space_heat': '50/50', 'store': '132/196', 'ceiling': '8/49'}
base recover  -1 C, 120 min, defrost every  60: COP folds  49 of 50, counted 2.520, planned 2.447, ratio 0.971; house folds 49 scale 1.000; let through {'metered_space_heat': '50/50', 'store': '196/196', 'ceiling': '48/49'}
old recover  -1 C, 120 min, defrost every  60: COP folds   0 of 50, counted 2.520, planned 2.561, ratio 1.016; house folds 49 scale 1.000; let through {'metered_space_heat': '1/50', 'store': '2/196', 'ceiling': '0/49'}
wt recover  -1 C, 120 min, defrost every  60: COP folds  49 of 50, counted 2.520, planned 2.447, ratio 0.971; house folds 49 scale 1.000; let through {'metered_space_heat': '50/50', 'store': '2/196', 'ceiling': '0/49'}
base recover  -1 C, 120 min, defrost every  90: COP folds  49 of 50, counted 2.615, planned 2.670, ratio 1.021; house folds 49 scale 1.024; let through {'metered_space_heat': '50/50', 'store': '196/196', 'ceiling': '48/49'}
old recover  -1 C, 120 min, defrost every  90: COP folds   0 of 50, counted 2.615, planned 2.641, ratio 1.010; house folds 49 scale 1.024; let through {'metered_space_heat': '1/50', 'store': '2/196', 'ceiling': '0/49'}
wt recover  -1 C, 120 min, defrost every  90: COP folds  49 of 50, counted 2.615, planned 2.670, ratio 1.021; house folds 49 scale 1.024; let through {'metered_space_heat': '50/50', 'store': '132/196', 'ceiling': '32/49'}

## the count rule, the emitter row (counts.py)
base COUNT house_heat_loss_scale odd=1.4 zero=1.4 one=1.4 absent=1.4
base COUNT lower_floor_loss_ratio odd=1.3 zero=1.3 one=1.3 absent=1.3
base COUNT cop_scale odd=1.2 zero=1.0 one=1.2 absent=1.2
base COUNT buffer_cooling_rate odd=0.9 zero=0.3959 one=0.9 absent=0.9
base COUNT hot-water cooling_rate (no anchor) odd=0.8 zero=0.5 one=0.8 absent=0.8
base COUNT hot-water cooling_rate (anchor) odd=0.8 zero=0.8 one=0.8 absent=0.8
base COUNT capacity_envelope, count 0 is a measured floor: {0: [6.0, 0]}
base COUNT emitter record (seeded) count=0: loads in use [1.309]; asked by count alone False, by count or seed True
base COUNT emitter record (null: never seeded) count=0: loads in use nothing; asked by count alone False, by count or seed False
wt COUNT house_heat_loss_scale odd=1.4 zero=1.0 one=1.4 absent=1.4
wt COUNT lower_floor_loss_ratio odd=1.3 zero=1.0 one=1.3 absent=1.3
wt COUNT cop_scale odd=1.2 zero=1.0 one=1.2 absent=1.2
wt COUNT buffer_cooling_rate odd=0.9 zero=0.3959 one=0.9 absent=0.9
wt COUNT hot-water cooling_rate (no anchor) odd=0.8 zero=0.5 one=0.8 absent=0.8
wt COUNT hot-water cooling_rate (anchor) odd=0.8 zero=0.5 one=0.8 absent=0.8
wt COUNT capacity_envelope, count 0 is a measured floor: {0: [6.0, 0]}
wt COUNT emitter record (seeded) count=0: loads in use [1.309]; asked by count alone False, by count or seed True
wt COUNT emitter record (null: never seeded) count=0: loads in use nothing; asked by count alone False, by count or seed False

## intervals and a clock set back (the reviewer's clock.py)
base CLOCK   0 days ahead at one defrost, right again: two days later let through {'ceiling': '33/96', 'metered_space_heat': '96/96', 'space_heat': '384/384', 'store': '384/384'}, cop folds 103
base CLOCK 400 days ahead at one defrost, right again: two days later let through {'ceiling': '32/95', 'metered_space_heat': '96/96', 'space_heat': '382/382', 'store': '382/382'}, cop folds 103
base INTERVAL 60 min, defrost every 0 min: {'ceiling': '16/99', 'metered_space_heat': '100/100', 'space_heat': '397/397', 'store': '396/396'} house folds 99 cop folds 99
base INTERVAL 60 min, defrost every 90 min: {'ceiling': '97/99', 'metered_space_heat': '100/100', 'space_heat': '397/397', 'store': '396/396'} house folds 99 cop folds 99
base INTERVAL 120 min, defrost every 0 min: {'ceiling': '8/99', 'metered_space_heat': '100/100', 'space_heat': '397/397', 'store': '396/396'} house folds 99 cop folds 99
base INTERVAL 120 min, defrost every 90 min: {'ceiling': '98/99', 'metered_space_heat': '100/100', 'space_heat': '397/397', 'store': '396/396'} house folds 99 cop folds 99
wt CLOCK   0 days ahead at one defrost, right again: two days later let through {'ceiling': '33/96', 'metered_space_heat': '96/96', 'space_heat': '384/384', 'store': '384/384'}, cop folds 103
wt CLOCK 400 days ahead at one defrost, right again: two days later let through {'ceiling': '32/95', 'metered_space_heat': '96/96', 'space_heat': '382/382', 'store': '382/382'}, cop folds 103
wt INTERVAL 60 min, defrost every 0 min: {'ceiling': '16/99', 'metered_space_heat': '100/100', 'space_heat': '397/397', 'store': '396/396'} house folds 99 cop folds 99
wt INTERVAL 60 min, defrost every 90 min: {'ceiling': '64/99', 'metered_space_heat': '100/100', 'space_heat': '397/397', 'store': '264/396'} house folds 99 cop folds 99
wt INTERVAL 120 min, defrost every 0 min: {'ceiling': '8/99', 'metered_space_heat': '100/100', 'space_heat': '397/397', 'store': '396/396'} house folds 99 cop folds 99
wt INTERVAL 120 min, defrost every 90 min: {'ceiling': '65/99', 'metered_space_heat': '100/100', 'space_heat': '397/397', 'store': '264/396'} house folds 99 cop folds 99

## an ended and a standing defrost (review_cases.py store)
base REV store defrost=none [('ceiling', 'None'), ('metered_space_heat', 'None'), ('store', 'None')]
base REV store defrost=mid [('ceiling', 'None'), ('metered_space_heat', 'None'), ('store', 'None')]
base REV store defrost=standing [('ceiling', 'defrosting'), ('metered_space_heat', 'defrosting'), ('store', 'defrosting')]
wt REV store defrost=none [('ceiling', 'None'), ('metered_space_heat', 'None'), ('store', 'None')]
wt REV store defrost=mid [('ceiling', 'defrosting'), ('metered_space_heat', 'None'), ('store', 'defrosting')]
wt REV store defrost=standing [('ceiling', 'defrosting'), ('metered_space_heat', 'defrosting'), ('store', 'defrosting')]

## finder's matrix, defrost
base RESULT defrost_groups=16 count
base RESULT defrost_folded_at_instant=1 count
base RESULT defrost_folded_mid_only=14 count
old RESULT defrost_groups=16 count
old RESULT defrost_folded_at_instant=12 count
old RESULT defrost_folded_mid_only=0 count
wt RESULT defrost_groups=16 count
wt RESULT defrost_folded_at_instant=12 count
wt RESULT defrost_folded_mid_only=1 count
wt CELL supply:_learned.cop_baseline:defrost level=frozen mid=folds

## every kind of house (houses.py), and with defrosts (the reviewer's frost.py)
base FROST counter            defrost every   0 min: house folds  99 scale 0.9940 earned True cop folds 0 | asks let through {'store': '400/400', 'space_heat': '698/698', 'metered_space_heat': '200/200', 'ceiling': '32/199'}
wt FROST counter            defrost every   0 min: house folds  99 scale 0.9940 earned True cop folds 0 | asks let through {'store': '400/400', 'space_heat': '698/698', 'metered_space_heat': '200/200', 'ceiling': '32/199'}
base FROST counter            defrost every  30 min: house folds  99 scale 1.1328 earned True cop folds 0 | asks let through {'store': '400/400', 'space_heat': '698/698', 'metered_space_heat': '200/200', 'ceiling': '195/199'}
wt FROST counter            defrost every  30 min: house folds  99 scale 1.1328 earned True cop folds 0 | asks let through {'store': '2/400', 'space_heat': '698/698', 'metered_space_heat': '200/200', 'ceiling': '0/199'}
base FROST counter            defrost every  90 min: house folds  99 scale 1.0310 earned True cop folds 0 | asks let through {'store': '400/400', 'space_heat': '698/698', 'metered_space_heat': '200/200', 'ceiling': '195/199'}
wt FROST counter            defrost every  90 min: house folds  99 scale 1.0310 earned True cop folds 0 | asks let through {'store': '268/400', 'space_heat': '698/698', 'metered_space_heat': '200/200', 'ceiling': '130/199'}
base FROST counter_nodefrost  defrost every   0 min: house folds  99 scale 0.9940 earned True cop folds 0 | asks let through {'store': '400/400', 'space_heat': '698/698', 'metered_space_heat': '200/200', 'ceiling': '32/199'}
wt FROST counter_nodefrost  defrost every   0 min: house folds  99 scale 0.9940 earned True cop folds 0 | asks let through {'store': '400/400', 'space_heat': '698/698', 'metered_space_heat': '200/200', 'ceiling': '32/199'}
base FROST counter_nodefrost  defrost every  30 min: house folds  99 scale 1.2978 earned True cop folds 0 | asks let through {'store': '400/400', 'space_heat': '698/698', 'metered_space_heat': '200/200', 'ceiling': '195/199'}
wt FROST counter_nodefrost  defrost every  30 min: house folds  99 scale 1.2978 earned True cop folds 0 | asks let through {'store': '2/400', 'space_heat': '698/698', 'metered_space_heat': '200/200', 'ceiling': '0/199'}
base FROST counter_nodefrost  defrost every  90 min: house folds  99 scale 1.0746 earned True cop folds 0 | asks let through {'store': '400/400', 'space_heat': '698/698', 'metered_space_heat': '200/200', 'ceiling': '195/199'}
wt FROST counter_nodefrost  defrost every  90 min: house folds  99 scale 1.0746 earned True cop folds 0 | asks let through {'store': '268/400', 'space_heat': '698/698', 'metered_space_heat': '200/200', 'ceiling': '130/199'}
base FROST heatmeter          defrost every   0 min: house folds 199 scale 0.9978 earned True cop folds 199 | asks let through {'store': '796/796', 'space_heat': '797/797', 'metered_space_heat': '200/200', 'ceiling': '32/199'}
wt FROST heatmeter          defrost every   0 min: house folds 199 scale 0.9978 earned True cop folds 199 | asks let through {'store': '796/796', 'space_heat': '797/797', 'metered_space_heat': '200/200', 'ceiling': '32/199'}
base FROST heatmeter          defrost every  30 min: house folds 199 scale 1.1224 earned True cop folds 199 | asks let through {'store': '796/796', 'space_heat': '797/797', 'metered_space_heat': '200/200', 'ceiling': '195/199'}
wt FROST heatmeter          defrost every  30 min: house folds 199 scale 1.1224 earned True cop folds 199 | asks let through {'store': '2/796', 'space_heat': '797/797', 'metered_space_heat': '200/200', 'ceiling': '0/199'}
base FROST heatmeter          defrost every  90 min: house folds 199 scale 1.0306 earned True cop folds 199 | asks let through {'store': '796/796', 'space_heat': '797/797', 'metered_space_heat': '200/200', 'ceiling': '195/199'}
wt FROST heatmeter          defrost every  90 min: house folds 199 scale 1.0306 earned True cop folds 199 | asks let through {'store': '532/796', 'space_heat': '797/797', 'metered_space_heat': '200/200', 'ceiling': '130/199'}
base FROST plain              defrost every   0 min: house folds 199 scale 0.9981 earned False cop folds 49 | asks let through {'store': '400/400', 'space_heat': '799/799', 'ceiling': '32/199'}
wt FROST plain              defrost every   0 min: house folds 199 scale 0.9981 earned False cop folds 49 | asks let through {'store': '400/400', 'space_heat': '799/799', 'ceiling': '32/199'}
base FROST plain              defrost every  30 min: house folds 199 scale 1.1597 earned False cop folds 199 | asks let through {'store': '400/400', 'space_heat': '799/799', 'ceiling': '195/199'}
wt FROST plain              defrost every  30 min: house folds 199 scale 1.1597 earned False cop folds 199 | asks let through {'store': '2/400', 'space_heat': '799/799', 'ceiling': '0/199'}
base FROST plain              defrost every  90 min: house folds 199 scale 1.0413 earned False cop folds 73 | asks let through {'store': '400/400', 'space_heat': '799/799', 'ceiling': '195/199'}
wt FROST plain              defrost every  90 min: house folds 199 scale 1.0413 earned False cop folds 73 | asks let through {'store': '268/400', 'space_heat': '799/799', 'ceiling': '130/199'}
base HOUSE heat_meter: house folds 199 scale 0.997799; lower folds 0; cop folds 199 scale 1.003909; buffer 0 0.39588
wt HOUSE heat_meter: house folds 199 scale 0.997799; lower folds 0; cop folds 199 scale 1.003909; buffer 0 0.39588
base HOUSE indoor_only: house folds 199 scale 0.376782; lower folds 0; cop folds 0 scale 1.000000; buffer 0 0.39588
wt HOUSE indoor_only: house folds 199 scale 0.380175; lower folds 0; cop folds 0 scale 1.000000; buffer 0 0.39588
base HOUSE mode_combined: house folds 199 scale 0.998129; lower folds 0; cop folds 49 scale 1.000000; buffer 0 0.39588
wt HOUSE mode_combined: house folds 199 scale 0.998129; lower folds 0; cop folds 49 scale 1.000000; buffer 0 0.39588
base HOUSE mode_flaps: house folds 199 scale 0.998129; lower folds 0; cop folds 49 scale 1.000000; buffer 0 0.39588
wt HOUSE mode_flaps: house folds 199 scale 0.998129; lower folds 0; cop folds 49 scale 1.000000; buffer 0 0.39588
wt HOUSE mode_half_flaps: house folds 100 scale 0.993503; lower folds 0; cop folds 49 scale 0.999989; buffer 0 0.39588
base HOUSE mode_half_flaps: house folds 199 scale 0.998129; lower folds 0; cop folds 49 scale 1.000000; buffer 0 0.39588
base HOUSE mode_steady: house folds 199 scale 0.998129; lower folds 0; cop folds 49 scale 1.000000; buffer 0 0.39588
wt HOUSE mode_steady: house folds 199 scale 0.998129; lower folds 0; cop folds 49 scale 1.000000; buffer 0 0.39588
base HOUSE no_hot_water: house folds 199 scale 0.998129; lower folds 0; cop folds 49 scale 1.000000; buffer 0 0.39588
wt HOUSE no_hot_water: house folds 199 scale 0.998129; lower folds 0; cop folds 49 scale 1.000000; buffer 0 0.39588
base HOUSE no_mode: house folds 199 scale 0.998129; lower folds 0; cop folds 49 scale 1.000000; buffer 0 0.39588
wt HOUSE no_mode: house folds 199 scale 0.998129; lower folds 0; cop folds 49 scale 1.000000; buffer 0 0.39588
base HOUSE no_power: house folds 199 scale 0.376782; lower folds 0; cop folds 0 scale 1.000000; buffer 0 0.39588
wt HOUSE no_power: house folds 199 scale 0.380175; lower folds 0; cop folds 0 scale 1.000000; buffer 0 0.39588
base HOUSE two_zone: house folds 199 scale 1.000501; lower folds 0; cop folds 49 scale 1.000000; buffer 0 0.39588
wt HOUSE two_zone: house folds 199 scale 1.000501; lower folds 0; cop folds 49 scale 1.000000; buffer 0 0.39588
base HOUSE two_zone_lower_dead: house folds 199 scale 0.794790; lower folds 0; cop folds 49 scale 1.000000; buffer 0 0.39588
wt HOUSE two_zone_lower_dead: house folds 199 scale 0.794790; lower folds 0; cop folds 49 scale 1.000000; buffer 0 0.39588
