# Runs of the prototype of R13-PAUSE

`PYTHONPATH=tests/hastub python3 spike/pause_runs.py SECTION ...` in the tree with the prototype and the test rig of the round's dimension D17; the solver on its least budget.

## gap, window, cold, line, prices, away: at `a9d9da261a`

```
## gap
pause of 20 min: [('auto', 'off', []), ['set_value number.dhw 40', 'set_value number.flow 25']]
pause of 45 min: [('auto', 'off', []), ['set_value number.dhw 40', 'set_value number.flow 25']]
pause of 80 min: [('auto', 'off', []), ['set_value number.dhw 40', 'set_value number.flow 25']]
pause of 120 min: [('auto', 'off', []), ['select_option select.mode Heating + DHW', 'set_value number.dhw 55', 'set_value number.flow 35']]
(69 s)
## window
pause of 45 min, boost  every look ends the pause: mode auto, written ['select_option select.mode DHW (Hot Water)', 'set_value number.dhw 55', 'set_value number.flow 25', 'turn_on switch.hp'] 
pause of 45 min, boost  only a cycle ends it     : mode off, written [] 
pause of 45 min, cancel every look ends the pause: mode auto, written ['set_value number.dhw 40', 'set_value number.flow 25', 'turn_off switch.hp'] 
pause of 45 min, cancel only a cycle ends it     : mode off, written [] 
pause of 120 min, boost  every look ends the pause: mode auto, written ['select_option select.mode DHW (Hot Water)', 'set_value number.dhw 55', 'set_value number.flow 25'] 
pause of 120 min, boost  only a cycle ends it     : mode off, written [] 
pause of 120 min, cancel every look ends the pause: mode auto, written ['select_option select.mode Heating + DHW', 'set_value number.dhw 55', 'set_value number.flow 35'] 
pause of 120 min, cancel only a cycle ends it     : mode off, written [] 
(61 s)
## cold
room over the line, -3 out                   line 17.8: stands; mode off; notice False 
room at the line                             line 17.8: ended; mode auto; notice True after a restart True, past the time chosen False
room over the line, -25 out                  line 17.8: stands; mode off; notice False 
room over the line, -25 out, frost hold on   line 17.8: stands; mode off; notice False 
no room sensor, -25 out                      line 17.8: stands; mode off; notice False 
room sensor falls silent, -25 out            line 17.8: stands; mode off; notice False 
lower floor at the line, its own sensor      line 17.8: stands; mode off; notice False 
lower floor over the line                    line 17.8: stands; mode off; notice False 
lower floor without a sensor, -25 out        line 17.8: stands; mode off; notice False 
pressed with the room at the line            line 17.8: refused (pause_room_too_cold); mode auto; notice False 
(48 s)
## line
minimum 19.0, room 18.0, at home, 15 degrees always: floor in force 19.0: stands
minimum 19.0, room 18.0, at home, never over its floor: floor in force 19.0: stands
minimum 14.0, room 14.6, at home, 15 degrees always: floor in force 14.0: refused (pause_room_too_cold)
minimum 14.0, room 14.6, at home, never over its floor: floor in force 14.0: stands
minimum 19.0, room 13.0, away at 12.0, 15 degrees always: floor in force 12.0: refused (pause_room_too_cold)
minimum 19.0, room 13.0, away at 12.0, never over its floor: floor in force 12.0: stands
minimum 19.0, room 16.0, away at 16.0, 15 degrees always: floor in force 16.0: stands
minimum 19.0, room 16.0, away at 16.0, never over its floor: floor in force 16.0: stands
(43 s)
## crash
chosen   shape, stop before the record       : half an hour after the start, and after the time chosen: ('mode economy, chosen economy, held 4', 'mode economy')
chosen   shape, stop before the hand-back    : half an hour after the start, and after the time chosen: ('mode off, chosen economy, held 0', 'mode economy')
chosen   shape, stop after all               : half an hour after the start, and after the time chosen: ('mode off, chosen economy, held 0', 'mode economy')
refused  shape, stop between its two records : half an hour after the start, and after the time chosen: ('mode off, chosen off, held 0', 'mode off')
(54 s)
## restart
down for 30 min: at the start (('off', True), [], ('off', 'off', True), [])
down for 180 min: at the start (('economy', False), ['select_option select.mode Heating', 'set_value number.dhw 55', 'set_value number.flow 35', 'turn_on switch.hp'], ('economy', 'economy', False), [])
(18 s)
## prices
pause of 45 min in a price outage: a minute past its end (('auto', False, []), ('auto', 'auto', True))
pause of 120 min in a price outage: a minute past its end (('auto', False, []), ('auto', 'auto', True))
(15 s)
## away
select.mode  answers  7 min after the press, as the ledger alone  : others left [], back after 0 min at Heating + DHW
select.mode  answers  7 min after the press, owed entities watched: others left [], back after 0 min at Heating + DHW
select.mode  answers 16 min after the press, as the ledger alone  : others left [], back after 0 min at Heating + DHW
select.mode  answers 16 min after the press, owed entities watched: others left [], back after 0 min at Heating + DHW
number.flow  answers  7 min after the press, as the ledger alone  : others left [], back after 0 min at 35
number.flow  answers  7 min after the press, owed entities watched: others left [], back after 0 min at 35
number.flow  answers 16 min after the press, as the ledger alone  : others left [], back after 0 min at 35
number.flow  answers 16 min after the press, owed entities watched: others left [], back after 0 min at 35
number.dhw   answers  7 min after the press, as the ledger alone  : others left [], back after 0 min at 55
number.dhw   answers  7 min after the press, owed entities watched: others left [], back after 0 min at 55
number.dhw   answers 16 min after the press, as the ledger alone  : others left [], back after 0 min at 55
number.dhw   answers 16 min after the press, owed entities watched: others left [], back after 0 min at 55
switch.hp    answers  7 min after the press, as the ledger alone  : others left [], back after 0 min at on
switch.hp    answers  7 min after the press, owed entities watched: others left [], back after 0 min at on
switch.hp    answers 16 min after the press, as the ledger alone  : others left [], back after 0 min at on
switch.hp    answers 16 min after the press, owed entities watched: others left [], back after 0 min at on
(112 s)
## cold
room over the line, -3 out                   line 17.8: stands; mode off; notice False 
room at the line                             line 17.8: ended; mode auto; notice True after a restart True, past the time chosen False
room over the line, -25 out                  line 17.8: stands; mode off; notice False 
room over the line, -25 out, frost hold on   line 17.8: stands; mode off; notice False 
no room sensor, -25 out                      line 17.8: stands; mode off; notice False 
room sensor falls silent, -25 out            line 17.8: stands; mode off; notice False 
lower floor at the line, its own sensor      line 17.8: ended; mode auto; notice True after a restart True, past the time chosen False
lower floor over the line                    line 17.8: stands; mode off; notice False 
lower floor without a sensor, -25 out        line 17.8: stands; mode off; notice False 
pressed with the room at the line            line 17.8: refused (pause_room_too_cold); mode auto; notice False 
(90 s)
## gap
pause ended      after 45 min, a tick in the first solve: [('auto', 'off', []), []]
Off left by hand after 45 min, a tick in the first solve: [('auto', 'off', []), []]
pause ended      after 45 min, a pass in the first solve: [('auto', 'off', []), ['set_value number.dhw 40', 'set_value number.flow 25']]
Off left by hand after 45 min, a pass in the first solve: [('auto', 'off', []), ['set_value number.dhw 40', 'set_value number.flow 25']]
pause ended      after 120 min, a tick in the first solve: [('auto', 'off', []), []]
Off left by hand after 120 min, a tick in the first solve: [('auto', 'off', []), []]
pause ended      after 120 min, a pass in the first solve: [('auto', 'off', []), ['select_option select.mode Heating + DHW', 'set_value number.dhw 55', 'set_value number.flow 35']]
Off left by hand after 120 min, a pass in the first solve: [('auto', 'off', []), ['select_option select.mode Heating + DHW', 'set_value number.dhw 55', 'set_value number.flow 35']]
(114 s)
## press
all entities           auto     held 4, left [], values as Off leaves them True; writes at the press 3, in the two hours 0; Off shown, auto back after 120 min True; own {'select.mode': 'HEATDHW', 'number.dhw': 55.0, 'number.flow': 35.0, 'switch.hp': 1.0} 
all entities           economy  held 4, left [], values as Off leaves them True; writes at the press 3, in the two hours 0; Off shown, economy back after 120 min True; own {'select.mode': 'HEATDHW', 'number.dhw': 55.0, 'number.flow': 35.0, 'switch.hp': 1.0} 
all entities           comfort  held 3, left [], values as Off leaves them True; writes at the press 1, in the two hours 0; Off shown, comfort back after 120 min True; own {'select.mode': 'HEATDHW', 'number.dhw': 55.0, 'number.flow': 35.0} 
all entities           boost    held 3, left [], values as Off leaves them True; writes at the press 1, in the two hours 0; Off shown, boost back after 120 min True; own {'select.mode': 'HEATDHW', 'number.dhw': 55.0, 'number.flow': 35.0} 
all entities           off      held 0, left [], values as Off leaves them True; writes at the press 0, in the two hours 0; Off shown, auto back after 120 min True; own {} 
```

## crash, restart, others: at `60e249c98d`

```
## crash
chosen   shape, stop before the record       : half an hour after the start, and after the time chosen: ('mode economy, chosen economy, held 4', 'mode economy')
chosen   shape, stop before the hand-back    : half an hour after the start, and after the time chosen: ('mode off, chosen economy, held 0', 'mode economy')
chosen   shape, stop after all               : half an hour after the start, and after the time chosen: ('mode off, chosen economy, held 0', 'mode economy')
refused  shape, stop between its two records : half an hour after the start, and after the time chosen: ('mode off, chosen off, held 0', 'mode off')
(94 s)
## restart
down for 30 min: at the start (('off', True), [], ('off', 'off', True), [])
down for 180 min: at the start (('economy', False), ['select_option select.mode Heating', 'set_value number.dhw 55', 'set_value number.flow 35', 'turn_on switch.hp'], ('economy', 'economy', False), [])
(32 s)
## early
    early = chosen.done()
      ^^^^^^^^^^^^^^^^^^^
    return runner.run(main)
           ~~~~~~~~~~^^^^^^
    return self._loop.run_until_complete(task)
           ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~^^^^^^
    return future.result()
           ~~~~~~~~~~~~~^^
    real, gate = boost.restore, asyncio.Event()
               ^^^^^^^^^^^^^^^^^^^^
AttributeError: 'FakeEntry' object has no attribute 'runtime_data'
## early
    globals()[name]()
    ~~~~~~~~~~~~~~~^^
    print(asyncio.run(_early(True)), flush=True)
          ~~~~~~~~~~~^^^^^^^^^^^^^^
    return runner.run(main)
           ~~~~~~~~~~^^^^^^
    return self._loop.run_until_complete(task)
           ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~^^^^^^
    return future.result()
           ~~~~~~~~~~~~~^^
    chosen = asyncio.ensure_future(r.c.async_set_mode("comfort", refresh=False))
                                   ^^^
    return self.entry.runtime_data
           ^^^^^^^^^^^^^^^^^^^^^^^
AttributeError: 'FakeEntry' object has no attribute 'runtime_data'
## others
number.valve      answers  7 min after the press, as the ledger alone  : others left [], back after 23 min at 20
number.valve      answers  7 min after the press, owed entities watched: others left [], back after 0 min at 20
number.valve      answers 16 min after the press, as the ledger alone  : others left [], back after 14 min at 20
number.valve      answers 16 min after the press, owed entities watched: others left [], back after 0 min at 20
Pump switch.vvc does not keep what it is told: told again every 6 h
switch.space_pump answers  7 min after the press, as the ledger alone  : others left [], back after 0 min at on
Pump switch.vvc does not keep what it is told: told again every 6 h
switch.space_pump answers  7 min after the press, owed entities watched: others left [], back after 0 min at on
Pump switch.vvc does not keep what it is told: told again every 6 h
switch.space_pump answers 16 min after the press, as the ledger alone  : others left [], back after 0 min at on
Pump switch.vvc does not keep what it is told: told again every 6 h
switch.space_pump answers 16 min after the press, owed entities watched: others left [], back after 0 min at on
Pump switch.vvc does not keep what it is told: told again every 6 h
switch.vvc        answers  7 min after the press, as the ledger alone  : others left [], back after 23 min at on
Pump switch.vvc does not keep what it is told: told again every 6 h
switch.vvc        answers  7 min after the press, owed entities watched: others left [], back after 0 min at on
Pump switch.vvc does not keep what it is told: told again every 6 h
switch.vvc        answers 16 min after the press, as the ledger alone  : others left [], back after 14 min at on
Pump switch.vvc does not keep what it is told: told again every 6 h
switch.vvc        answers 16 min after the press, owed entities watched: others left [], back after 0 min at on
Pump switch.vvc does not keep what it is told: told again every 6 h
number.hz         answers  7 min after the press, as the ledger alone  : not held; held ['number.dhw', 'number.flow', 'select.mode', 'switch.hp', 'switch.space_pump', 'switch.vvc']
Pump switch.vvc does not keep what it is told: told again every 6 h
number.hz         answers  7 min after the press, owed entities watched: not held; held ['number.dhw', 'number.flow', 'select.mode', 'switch.hp', 'switch.space_pump', 'switch.vvc']
Pump switch.vvc does not keep what it is told: told again every 6 h
number.hz         answers 16 min after the press, as the ledger alone  : not held; held ['number.dhw', 'number.flow', 'select.mode', 'switch.hp', 'switch.space_pump', 'switch.vvc']
Pump switch.vvc does not keep what it is told: told again every 6 h
number.hz         answers 16 min after the press, owed entities watched: not held; held ['number.dhw', 'number.flow', 'select.mode', 'switch.hp', 'switch.space_pump', 'switch.vvc']
(87 s)
```

## inflight, window, prices, press (a press in Off was still accepted): at `1e94b24b06`

```
## inflight
auto    : in the solve [], written by that cycle [], after it mode off, shown off, []
economy : in the solve [], written by that cycle [], after it mode off, shown off, []
(44 s)
## window
pause of 45 min, boost  every look ends the pause: mode auto, written ['select_option select.mode DHW (Hot Water)', 'set_value number.dhw 55', 'set_value number.flow 25', 'turn_on switch.hp'] 
pause of 45 min, boost  only a cycle ends it     : mode off, written [] 
pause of 45 min, cancel every look ends the pause: mode auto, written ['set_value number.dhw 40', 'set_value number.flow 25', 'turn_off switch.hp'] 
pause of 45 min, cancel only a cycle ends it     : mode off, written [] 
pause of 120 min, boost  every look ends the pause: mode auto, written ['select_option select.mode DHW (Hot Water)', 'set_value number.dhw 55', 'set_value number.flow 25'] 
pause of 120 min, boost  only a cycle ends it     : mode off, written [] 
pause of 120 min, cancel every look ends the pause: mode auto, written ['select_option select.mode Heating + DHW', 'set_value number.dhw 55', 'set_value number.flow 35'] 
pause of 120 min, cancel only a cycle ends it     : mode off, written [] 
(77 s)
## prices
pause of 45 min in a price outage: a minute past its end (('auto', False, []), ('auto', 'auto', True))
pause of 120 min in a price outage: a minute past its end (('auto', False, []), ('auto', 'auto', True))
(23 s)
## press
all entities           auto     held 4, left [], values as Off leaves them True; writes at the press 3, in the two hours 0; Off shown, auto back after 120 min True; own {'select.mode': 'HEATDHW', 'number.dhw': 55.0, 'number.flow': 35.0, 'switch.hp': 1.0} 
all entities           economy  held 4, left [], values as Off leaves them True; writes at the press 3, in the two hours 0; Off shown, economy back after 120 min True; own {'select.mode': 'HEATDHW', 'number.dhw': 55.0, 'number.flow': 35.0, 'switch.hp': 1.0} 
all entities           comfort  held 3, left [], values as Off leaves them True; writes at the press 1, in the two hours 0; Off shown, comfort back after 120 min True; own {'select.mode': 'HEATDHW', 'number.dhw': 55.0, 'number.flow': 35.0} 
all entities           boost    held 3, left [], values as Off leaves them True; writes at the press 1, in the two hours 0; Off shown, boost back after 120 min True; own {'select.mode': 'HEATDHW', 'number.dhw': 55.0, 'number.flow': 35.0} 
all entities           off      held 0, left [], values as Off leaves them True; writes at the press 0, in the two hours 0; Off shown, auto back after 120 min True; own {} 
no power switch        auto     held 3, left [], values as Off leaves them True; writes at the press 2, in the two hours 0; Off shown, auto back after 120 min True; own {'select.mode': 'HEATDHW', 'number.dhw': 55.0, 'number.flow': 35.0} 
no power switch        economy  held 3, left [], values as Off leaves them True; writes at the press 2, in the two hours 0; Off shown, economy back after 120 min True; own {'select.mode': 'HEATDHW', 'number.dhw': 55.0, 'number.flow': 35.0} 
no power switch        comfort  held 3, left [], values as Off leaves them True; writes at the press 1, in the two hours 0; Off shown, comfort back after 120 min True; own {'select.mode': 'HEATDHW', 'number.dhw': 55.0, 'number.flow': 35.0} 
no power switch        boost    held 3, left [], values as Off leaves them True; writes at the press 1, in the two hours 0; Off shown, boost back after 120 min True; own {'select.mode': 'HEATDHW', 'number.dhw': 55.0, 'number.flow': 35.0} 
no power switch        off      held 0, left [], values as Off leaves them True; writes at the press 0, in the two hours 0; Off shown, auto back after 120 min True; own {} 
only a power switch    auto     held 1, left [], values as Off leaves them True; writes at the press 1, in the two hours 0; Off shown, auto back after 120 min True; own {'switch.hp': 1.0} 
only a power switch    economy  held 1, left [], values as Off leaves them True; writes at the press 1, in the two hours 0; Off shown, economy back after 120 min True; own {'switch.hp': 1.0} 
only a power switch    comfort  held 0, left [], values as Off leaves them True; writes at the press 0, in the two hours 0; Off shown, comfort back after 120 min True; own {} 
only a power switch    boost    held 0, left [], values as Off leaves them True; writes at the press 0, in the two hours 0; Off shown, boost back after 120 min True; own {} 
only a power switch    off      held 0, left [], values as Off leaves them True; writes at the press 0, in the two hours 0; Off shown, auto back after 120 min True; own {} 
no hot water           auto     held 3, left [], values as Off leaves them True; writes at the press 3, in the two hours 0; Off shown, auto back after 120 min True; own {'select.mode': 'HEATDHW', 'number.flow': 35.0, 'switch.hp': 1.0} 
no hot water           economy  held 3, left [], values as Off leaves them True; writes at the press 3, in the two hours 0; Off shown, economy back after 120 min True; own {'select.mode': 'HEATDHW', 'number.flow': 35.0, 'switch.hp': 1.0} 
no hot water           comfort  held 2, left [], values as Off leaves them True; writes at the press 1, in the two hours 0; Off shown, comfort back after 120 min True; own {'select.mode': 'HEATDHW', 'number.flow': 35.0} 
no hot water           boost    held 2, left [], values as Off leaves them True; writes at the press 1, in the two hours 0; Off shown, boost back after 120 min True; own {'select.mode': 'HEATDHW', 'number.flow': 35.0} 
no hot water           off      held 0, left [], values as Off leaves them True; writes at the press 0, in the two hours 0; Off shown, auto back after 120 min True; own {} 
no room sensor         auto     held 4, left [], values as Off leaves them True; writes at the press 3, in the two hours 0; Off shown, auto back after 120 min True; own {'select.mode': 'HEATDHW', 'number.dhw': 55.0, 'number.flow': 35.0, 'switch.hp': 1.0} 
no room sensor         economy  held 4, left [], values as Off leaves them True; writes at the press 3, in the two hours 0; Off shown, economy back after 120 min True; own {'select.mode': 'HEATDHW', 'number.dhw': 55.0, 'number.flow': 35.0, 'switch.hp': 1.0} 
no room sensor         comfort  held 3, left [], values as Off leaves them True; writes at the press 1, in the two hours 0; Off shown, comfort back after 120 min True; own {'select.mode': 'HEATDHW', 'number.dhw': 55.0, 'number.flow': 35.0} 
no room sensor         boost    held 3, left [], values as Off leaves them True; writes at the press 1, in the two hours 0; Off shown, boost back after 120 min True; own {'select.mode': 'HEATDHW', 'number.dhw': 55.0, 'number.flow': 35.0} 
no room sensor         off      held 0, left [], values as Off leaves them True; writes at the press 0, in the two hours 0; Off shown, auto back after 120 min True; own {} 
two zones, smart valve auto     held 5, left [], values as Off leaves them True; writes at the press 4, in the two hours 0; Off shown, auto back after 120 min True; own {'select.mode': 'HEATDHW', 'number.dhw': 55.0, 'number.flow': 35.0, 'number.valve': 20.0, 'switch.hp': 1.0} 
two zones, smart valve economy  held 5, left [], values as Off leaves them True; writes at the press 4, in the two hours 0; Off shown, economy back after 120 min True; own {'select.mode': 'HEATDHW', 'number.dhw': 55.0, 'number.flow': 35.0, 'number.valve': 20.0, 'switch.hp': 1.0} 
two zones, smart valve comfort  held 4, left [], values as Off leaves them True; writes at the press 2, in the two hours 0; Off shown, comfort back after 120 min True; own {'select.mode': 'HEATDHW', 'number.dhw': 55.0, 'number.flow': 35.0, 'number.valve': 20.0} 
two zones, smart valve boost    held 4, left [], values as Off leaves them True; writes at the press 2, in the two hours 0; Off shown, boost back after 120 min True; own {'select.mode': 'HEATDHW', 'number.dhw': 55.0, 'number.flow': 35.0, 'number.valve': 20.0} 
two zones, smart valve off      held 0, left [], values as Off leaves them True; writes at the press 0, in the two hours 0; Off shown, auto back after 120 min True; own {} 
reads only             auto     held 0, left [], values as Off leaves them True; writes at the press 0, in the two hours 0; Off shown, auto back after 120 min True; own {} 
reads only             economy  held 0, left [], values as Off leaves them True; writes at the press 0, in the two hours 0; Off shown, economy back after 120 min True; own {} 
reads only             comfort  held 0, left [], values as Off leaves them True; writes at the press 0, in the two hours 0; Off shown, comfort back after 120 min True; own {} 
reads only             boost    held 0, left [], values as Off leaves them True; writes at the press 0, in the two hours 0; Off shown, boost back after 120 min True; own {} 
reads only             off      held 0, left [], values as Off leaves them True; writes at the press 0, in the two hours 0; Off shown, auto back after 120 min True; own {} 
press totals: {'runs': 35, 'held': 70, 'left': 0, 'unlike_off': 0, 'during': 0, 'back': 35}
(854 s)
```

## inoff, turnon, crash, gap: at `33972c6cc8`

```
## inoff
in Off, switch : refused pause_is_off; after the second tap mode off, written []
in Off, time   : refused pause_is_off; after the second tap mode off, written []
(6 s)
## turnon
economy OptimizerEnableSwitch       : paused off, turned on economy, turned off and on without a pause auto []
economy HeatPumpOptimizerClimate    : paused off, turned on economy, turned off and on without a pause auto []
auto    OptimizerEnableSwitch       : paused off, turned on auto, turned off and on without a pause auto []
auto    HeatPumpOptimizerClimate    : paused off, turned on auto, turned off and on without a pause auto []
(67 s)
## crash
chosen   shape, stop before the record       : half an hour after the start, and after the time chosen: ('mode economy, chosen economy, held 4', 'mode economy')
chosen   shape, stop before the hand-back    : half an hour after the start, and after the time chosen: ('mode off, chosen economy, held 0', 'mode economy')
chosen   shape, stop after all               : half an hour after the start, and after the time chosen: ('mode off, chosen economy, held 0', 'mode economy')
refused  shape, stop between its two records : half an hour after the start, and after the time chosen: ('mode off, chosen off, held 0', 'mode off')
(62 s)
## gap
pause ended      after 45 min, a tick in the first solve: [('auto', 'off', []), []]
Off left by hand after 45 min, a tick in the first solve: [('auto', 'off', []), []]
pause ended      after 45 min, a pass in the first solve: [('auto', 'off', []), ['set_value number.dhw 40', 'set_value number.flow 25']]
Off left by hand after 45 min, a pass in the first solve: [('auto', 'off', []), ['set_value number.dhw 40', 'set_value number.flow 25']]
pause ended      after 120 min, a tick in the first solve: [('auto', 'off', []), []]
Off left by hand after 120 min, a tick in the first solve: [('auto', 'off', []), []]
pause ended      after 120 min, a pass in the first solve: [('auto', 'off', []), ['select_option select.mode Heating + DHW', 'set_value number.dhw 55', 'set_value number.flow 35']]
Off left by hand after 120 min, a pass in the first solve: [('auto', 'off', []), ['select_option select.mode Heating + DHW', 'set_value number.dhw 55', 'set_value number.flow 35']]
(109 s)
```

## Null control: `spike/null.py` at the base and at `169c0d1ff6`, compared by `spike/nullcmp.py`

```
cells compared 168 (two cycles each)
added: datetime.pause_until 168, switch.pause 168, in both cycles
gone: nothing
moved: sensor.optimization_status solve_time_ms 168, in both cycles; nothing else
```

## Structure and score at `33972c6cc8`

```
class_excess_loc 13921 (budget 13936), inherited_excess_loc 747, max_class_loc 5422 (budget 5438); no budget breached
Architecture score: dS +0.9805 WORSENS (inadmissible: coord_footprint 2057->2085)
coord_footprint 2057 -> 2085  -0.0195
coordinator_private_reach 1 -> 0  +1.0000
```
