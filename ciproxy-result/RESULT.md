VERDICT: FAIL
head=f2af59f1f91d7da1d55335eae35f699adf68cf78
target=ciproxy-hf1111-f2af59f1-features (hotfix v11.1.1, features)
main=638ef80fdb1f990188cb8d0341f410251e81b5bf
tree=f011a9de240ad6601bf2ca7e86de59c5adc91233

Planned commands:
  PYTHONPATH=tests/hastub python3 tests/features.py  -> features.py rc=1 seconds=1529

Verdict reason: 3 FAIL lines and a crash at the end of the run (AttributeError: 'SolveGate' object has no attribute 'rerun', log line 7825). rc=1.

FAIL lines (with 3 lines after):
    |   FAIL D1-s2-04: every cycle-path fence surfaces its persistent failure at WARNING exactly once, repeats at DEBUG, and the cycle survives  [[('_command_frequency', [(30, 'Frequency command skipped: F1.5 fence fa'), (10, 'Frequency command skipped: F1.5 fence fa')]), ('_async_drive_pumps', [(30, 'Pump scheduling skipped: F1.5 fence faul'), (10, 'Pump scheduling skipped: F1.5 fence faul')]), ('_maybe_run_fuse_advisor', [(30, 'Fuse advisor skipped: F1.5 fence fault _')]), ('_maybe_refresh_price_tile', [(30, 'Price tile skipped: F1.5 fence fault _ma')]), ('_async_watch_learning_drift', [(30, 'Snapshot heartbeat skipped: F1.5 fence f'), (10, 'Snapshot heartbeat skipped: F1.5 fence f')])] completed={'_command_frequency': 2, '_async_drive_pumps': 2, '_maybe_run_fuse_advisor': 2, '_maybe_refresh_price_tile': 2, '_async_watch_learning_drift': 2} -- the sweep measured 5 of 5 sites silent at the merge base (dev/audit/rounds/round9/D1/s2/guards.py)]
    | 
    | -- R9 P2: presence answers, not key presence (D12-s3-01, D14-s2-01)
    |   ok   D14-s2-01: the questionnaire derives single-zone physics for two_zone_mode=off however many zone keys survive
    |  --
    |   FAIL UX-5 the price tile and the card's what-if both price the active setback  [None None; day/target per solve [(16.0, 16.0), (16.0, 16.0)]]
    |   ok   #1736 the card's what-if prices with this moment's tariff and DHW inputs, not the last solve's
    |   ok   #1736 post-outage recovery prices a month with no peak reference from zero; outside recovery the term stays off (an infinite threshold)
    |   ok   #1736 a house already over its fuse caps the pump at 0 kW, never below
    |  --
    |   FAIL a re-run requested mid-solve is dropped when a fixed mode superseded the solve, and kept across an AUTO -> COMFORT -> AUTO round trip  [superseded solves=1 mode=comfort; round trip solves=1]
    |   ok   ARCH2-s2 P2: a fixed mode's action reaches boost.adopt_plan already priced, so no field is written onto the plan base afterwards
    |   ok   comfort's fixed action displaces 4 K, held inside a narrower configured ECL110 displace window
    |   ok   ARCH2-s2 P4: an ECL110 message and a peak-guard flip publish a new state; a state held before them keeps its values
    |  --
Crash at end of run (log 7825-7840):
    | Traceback (most recent call last):
    |   File "<repo>/tests/features.py", line 102845, in <module>
    |     _sg_req = _sg_aio.run(_sg_requests())
    |   File "/opt/hpo/python/cpython-3.14.7-linux-x86_64-gnu/lib/python3.14/asyncio/runners.py", line 205, in run
    |     return runner.run(main)
    |            ~~~~~~~~~~^^^^^^
    |   File "/opt/hpo/python/cpython-3.14.7-linux-x86_64-gnu/lib/python3.14/asyncio/runners.py", line 128, in run
    |     return self._loop.run_until_complete(task)
    |            ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~^^^^^^
    |   File "/opt/hpo/python/cpython-3.14.7-linux-x86_64-gnu/lib/python3.14/asyncio/base_events.py", line 720, in run_until_complete
    |     return future.result()
    |            ~~~~~~~~~~~~~^^
    |   File "<repo>/tests/features.py", line 102839, in _sg_requests
    |     during_solve = (len(calls), gate.rerun)
    |                                 ^^^^^^^^^^
    | AttributeError: 'SolveGate' object has no attribute 'rerun'

Last 40 lines of features log:
    |   ok   a list under its quorum lifts nothing however short its one readable room, and a list of sensors has no target to lift by; null control, one readable room of two is a quorum
    |   ok   a room no shorter of its target than the house is of its own lifts nothing; one 0.5 K shorter lifts 0.5 K; one five kelvin shorter lifts the 1.0 K cap
    |   ok   a room less short of its target than the house is of its own holds a lift of zero, never a negative one; null control, a room 0.5 K shorter than the house holds 0.5 K
    |   ok   a negative confidence margin is read as zero, as the solver reads it: the lifted margins equal those with no confidence margin at all, the night band's 1.0 K included
    |   ok   a house under its floor starts the ramp at zero, never below: step 0 takes no lift and step 1 one step of the rate
    |   ok   the ramp starts at the house's margin over step 0's own margin, not a later step's: 19.9 over a floor a 0.3 K margin raised at step 0 alone starts 0.1 K up
    |   ok   the band is read at each step's hour and minute, target and floor both, as the solver's bounds are: a day ending 21:30 gives the 0.5 K day band through 21:15 and the night's 19.25 target over its 19.0 floor, 0.25 K, from 21:30
    |   ok   a first solve holds what the rooms ask, 0.875 K, not a lift it never had; a room asking the deadband exactly, 0.2 K, moves the lift from zero; and a lift record with no lift starts its ramp nowhere
    |   ok   a held 0.5 K lift stays, array and all, while the rooms ask 0.125 K more, moves to 0.75 K when they ask 0.25 K more, drops to zero at once under a gate, and from zero ignores a 0.125 K ask
    |   ok   a holiday date later in the horizon takes no lift at its own steps and leaves today's; null control, the same horizon with no holiday lifts every step
    |   ok   a what-if's margins equal the baseline's after the readings change, and its clip is its own configuration's (a 19.75 target leaves a 0.25 K band over the same 0.1 K anchor); an owner never solved hands back the base; null control, a scheduled solve on the new readings lifts nothing
    |   ok   the rooms block names the lift's size to a hundredth, its room (none while nothing is lifted) and the gate that zeroed it; None before a solve; and no rooms block at all with no list
    |   ok   the scheduled solve is given the lift: held at the 1.0 K cap for room A, starting from the house's own margin over the 19.0 floor and never above 1.0
    |   ok   with the flag off, or never stored, a room list changes nothing: the margins stay None and the plan is the no-list plan step for step; null control, the lifted plan differs
    |   ok   the coordinator's signals each gate the lift, margins None: Economy, a tripped window detector with the relax option off and on, away, away recovering, a manual space pin, the two-zone model
    |   ok   those two away solves were away, the second one recovering, and the Economy one was not
    |   ok   the coordinator publishes the lift its solve was given in the payload's rooms block
    |   ok   R11-OUTSIDE-ROOMS-3B: the scheduled build hands the solve its room lifts, 1.0 K at the cap and never above the margins; null control, the flag off or never stored hands None
    |   ok   R11-OUTSIDE-ROOMS-3B: the what-if build hands its solve the baseline's room lifts, and a 19.5 day target clips them to its 0.5 K band; null control, the flag off hands None
    |   ok   the what-if's build takes the lift the baseline was solved with, the same after the rooms recover, and clips it to its own configuration: a what-if at a 19.5 day target has a 0.5 K band; null control, a coordinator with the flag off gives its what-if None
    |   ok   solve_gate: an idle request is not absorbed and sets nothing; one during a refresh trails it once; a second solve start is refused and recorded the same way
    |   ok   D9-s1-02: one background what-if per main solve -- the second is denied, and the next solve opens a fresh budget
    |   ok   D9-s1-03: of four overlapping user what-ifs only the one in flight and the newest solve; the two overtaken are held, a background caller never waits, and the slot is freed; null control, one ask solves
    |   ok   D9-s1-04: the reference days are one shippable function of the two sides, and the schedule branch reads them -- a moved setpoint prices the pair, an unmoved one is None
    | Traceback (most recent call last):
    |   File "<repo>/tests/features.py", line 102845, in <module>
    |     _sg_req = _sg_aio.run(_sg_requests())
    |   File "/opt/hpo/python/cpython-3.14.7-linux-x86_64-gnu/lib/python3.14/asyncio/runners.py", line 205, in run
    |     return runner.run(main)
    |            ~~~~~~~~~~^^^^^^
    |   File "/opt/hpo/python/cpython-3.14.7-linux-x86_64-gnu/lib/python3.14/asyncio/runners.py", line 128, in run
    |     return self._loop.run_until_complete(task)
    |            ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~^^^^^^
    |   File "/opt/hpo/python/cpython-3.14.7-linux-x86_64-gnu/lib/python3.14/asyncio/base_events.py", line 720, in run_until_complete
    |     return future.result()
    |            ~~~~~~~~~~~~~^^
    |   File "<repo>/tests/features.py", line 102839, in _sg_requests
    |     during_solve = (len(calls), gate.rerun)
    |                                 ^^^^^^^^^^
    | AttributeError: 'SolveGate' object has no attribute 'rerun'
