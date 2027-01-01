Design review: revise d31ec044a777149217c36cc0c76c79e5b474d552 architecture-unsound

Predecessor 36e63f57c (fb00892a5 plus retired mutation rows; main's last hotfix, #5792, touches the set-point, not the walk); prototype = its patch on that head. Times are Pi s as the note counts them: CPU over this box's `reference_solve`, times 0.115 s. The note's own figures repeat: 35 l 65 (note 66), two tanks 35 l 375 (372), 100 l 184 (228).

| house | predecessor | prototype | predecessor, starts side by side | prototype, starts side by side |
|---|---|---|---|---|
| one tank 35 / 60 / 100 l | 164 / 111 / 63 | 65 / 46 / 28 | 59 / 52 / 31 | **31 / 26 / 15** |
| two tanks 750 / 200 l | 41 / 120 | 32 / 84 | 19 / 39 | **14 / 33** |
| two tanks 100 l | 252 | 184 | 107 | **86** |
| two tanks 60 l | 569 | 364 | 248 (388 rows) | **145** (28 MB; 184 at 388 rows, 16 MB) |
| two tanks 35 l | 545 | 375 | 206 | **161** (37 MB; 183 at 582 rows, 27 MB) |

Every plan field but the clock is equal across each row, and also for `wood_coil`, `valve_upper_direct_slab` and a 35 l house with a COP map.

## Revise
1. **The refused alternative was not in force when measured.** The note refuses "the starts' gradients in one batch (a higher `MAX_BATCH_ROWS`)". At 96 steps no two starts share a batch: `_with_continuation` (`optimizer.py:1585`) runs them in a loop and `_multi_start_minimize` (`:1676`) takes `run_sequentially`, so the constant (`lockstep.py:102`) changes nothing. With both through the existing `run_together`, time falls 2 to 3 times and no plan moves. This alone beats the prototype's walk in every two-tank house and is level with it for one tank. Wanted: make it the design's first step, the walk on top, with a row cap that keeps B5 (without one the solve grew 37 MB at 35 l and 51 MB with joined tanks, limit 32), and the pins in `tests/guard_pins.py` named. Carry: R13-SEAM-SPEED
2. **Shortened solves must keep their order.** `Work.cap` gives each continuation run a quarter of what is left when it starts; side by side each sees more. With a budget of 30,000 units the plan moved in 2 of 3 houses. Wanted: under a budget the starts run in order, or their caps are set beforehand, with a test. Carry: R13-SEAM-SPEED
3. **More kinds are over the limit than the note lists (`class-open`).** It names two tanks at 35 and 100 l. Also over with the prototype: two tanks at 60 l (364, as dear as 35 l) and 200 l (84), and one tank of 35 l with a COP map (241; 76 side by side). Joined tanks at 100 l take 13 sub-steps and 109 even side by side; at 35 l it is 35 sub-steps. A second source at 60 l costs 134 ms a gradient batch against 12 to 13 for other one-tank houses of 60 l (whole solve not measured). Wanted: the list from the setup matrix, each with its figure. Carry: R13-SEAM-SPEED
4. **The walk makes some houses slower, and the note does not say so.** Per gradient batch: a tank at its ceiling 39.7 to 53.0 ms, a wood tank at its ceiling 51.1 to 70.0, a second source 126 to 135. A free run of four steps is thrown away after each bound. The note's own rule forbids a kind to rise. Wanted: stay with the whole law while bounds keep binding, and a row for each. Carry: R13-SEAM-SPEED
5. **One law in two places.** `_ValvedWalk.free` spells again the tank's loss, the valve's draw, the wood tank's share, loss and balance, and the tank's balance, which `_valved_flows`, `nzone_valve_delivery` and `two_tank_rates` own. The note moves only the COP ratio and two constants back. An equality test finds a drift, it does not remove the second owner. Wanted: draw, wood side and balance as functions that both the free step and `_valved_flows` call. With point 1 a call's cost is spread over more rows. Carry: R13-SEAM-SPEED

## The question to the owner
- I found no form that moves no plan and brings two tanks of 35, 60 and 100 l under 60 s; best 183, 145 and 86 inside B5's memory. At 35 l half the walk's time is the wood tank's share worked out in each sub-step. Two tanks of 200 and 750 l and every plain one-tank house do get under it.
- So question 1 stays, with figures about half the note's: decision: owner. It should go after the redesign, with point 3's list. Question 2 (moving plans) is not needed for one tank. Carry: R13-SEAM-SPEED
- Question 3: a quick solve has one start, so side by side does not help it; the walk does. Its estimates stay unmeasured. Carry: R13-QUICK-SOLVE

## Notes
- The design edits `thermal_model.py` and `valve_store.py`; the roster's `files` name neither, and `HOT-FILES.md` gives this group no place in either row. decision: orchestrator. Carry: R13-SEAM-SPEED
- Comparing all fields costs 2.1 µs a lookup against 0.23 with the stamp, so 1.9 more a step, not 1.3: about a tenth of a 19 µs step. Carry: R13-SEAM-SPEED
- Equality to the bit held in 23 kinds of my own, among them the five the note leaves out: three zone groups, bent emitters, COP map, learned derate, second source. Carry: dismissed: claim confirmed
- No stored data of a home changes: the stamp is never saved and the saved solve pace corrects itself. Read, not run. Carry: dismissed: nothing to do

Not run: the call counts, the architecture score and the test suites the note reports. Harness in `harness/`. No token count reported here.
