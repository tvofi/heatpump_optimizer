VERDICT: INCOMPLETE (features_model done)

head=85255cf1e33cd19cdf69dc060c69cabedecd3052
base=1e387fe8b43698ca7b421966c7eeb04cf19b835d
cpu=Intel(R) Xeon(R) Processor @ 2.30GHz
python=Python 3.14.7
numpy=2.5.5
setup=ok

## Commands (name | rc | minutes)
- pip-install | rc=0 | 0.1 min
- features_model | rc=1 | 8.3 min

## Failing lines
--- features_model rc=1
### features_model: every FAIL line with the 3 lines after it
    |   FAIL no function outside the named few reads the one slab a house may not have, or not alone: a reader loops over emitters.slabs  [{}]
    | 
    | -- R12-OWNER-EMITTER-CONDUCTANCE part 2: kinds as a list, and the law of each
    |   ok   a store raised from 35 to 50 degC moves over 2.5 times the radiators' heat at position 1, (29 / 14) to the power 1.3, and 2.07 times a straight circuit's
### features_model: last 40 lines
    |   ok   valve shift: open keeps max(last, outlet-curve), regulating replaces, caps at max_flow_c, ignores smart_write, expires after 60 min
    |   ok   shifted_flow_set applies only where all rooms are strictly under target (scalar and batch)
    |   ok   observe_valve_shift ignores cached state room temps when reader.read(...).ok is false (1-zone and 2-zone)
    | 
    | -- R12-SEAM-solver-tank-credit: the comfort bounds' corner, rounded or sharp
    |   ok   a rounded corner is the hinge outside its width, w/8 above it at the bound, its slope continuous; width 0 is the hinge bit for bit
    | 
    | -- D3-s1-01: a non-finite sample teaches neither the flow-curve bias nor a heat-loss learner
    |   ok   a non-finite supply or curve temperature books no sample and leaves the bias at zero
    |   ok   ... null control: a finite pair is booked
    |   ok   a non-finite residual yields no Newton step
    |   ok   ... null control: a finite residual yields one
    | 
    | -- Joint gains fold: the hours never sampled in the dark follow the mean the sampled hours hold
    |   ok   an evening above the ceiling: after 360 days the hours never sampled, which all started alike, sit within 0.01 kW of the mean the fold solved for, and have not run off to a clip bound
    |   ok   ... and the learned mean of the sampled hours is that solved mean
    |   ok   a night below zero: after 360 days the hours never sampled, which all started alike, sit within 0.01 kW of the mean the fold solved for, and have not run off to a clip bound
    |   ok   ... and the learned mean of the sampled hours is that solved mean
    | 
    | -- thermal_model: boundary guards for holiday windows, psychrometrics, coil, coast and learner step
    |   ok   thermal model: missing holiday DHW window spec yields None rather than an empty schedule
    |   ok   thermal model: dew point at zero vapour pressure is finite (clamped floor)
    |   ok   thermal model: mold-safe floor handles bone-dry air (including e==1e-9) and clamps surface RH and fRsi
    |   ok   thermal model: DHW coil passes negative draw untouched and tolerates zero setpoint-inlet span
    |   ok   thermal model: DHW coast is 0 h when target is at or above tank temperature even with zero UA
    |   ok   thermal model: learner_newton_step refuses capacity at the 1e-6 floor
    | 
    | -- R12-SURV-b3-accuracy: exact boundaries and non-finite guards in accuracy.py
    |   ok   cost_accuracy evaluates abs(total_act) == 1e-6 and returns None below 1e-6
    |   ok   power_ratio excludes predicted_power_kw == 0.05 and scores above it
    |   ok   delivered_ratio returns None at predicted_power_kw == 0.05 or actual_power_kw == 0.05
    |   ok   note_lead_prediction drops non-finite predicted_temp before appending to lead_pending
    |   ok   score_lead_predictions scores age_h == window, skips non-finite predicted, and leaves pending intact on non-finite actual
    |   ok   sigma keeps the longer bucket at distance == best - 1e-12 and switches to the longer bucket at abs(delta) == 1e-12
    |   ok   summary omits lead_sigma buckets with count 0
    | Traceback (most recent call last):
    |   File "<repo>/tests/features_model.py", line 14492, in <module>
    |     _oy_ev.record_of(_oy_fmark._learned).windows == 0, f"windows={_oy_ev.record_of(_oy_fmark._learned).windows}")
    |     ^^^^^^
    | NameError: name '_oy_ev' is not defined
