# verify-D16-3, audit round 13

All numbers are deterministic counts. V1 runs: load1 2.1 to 2.4, thread_factor 1.00. V2 runs: load1 0.3 to 0.7, thread_factor 1.00.
V1: each finder harness as its header says, with its perturbation and null control. V2: `v_actuators.py` and `v_05_recorder.py`.
Same fault twice: 02 and 73; 03 and 72; 01 and 74 (silent slot); 04 and 75 (register).

## D16-s3-01: verify, medium

- **value**: 12
- **metric_definition**: Of 12 cells (mode, tank, silent x swap, clear x Off, disable) those whose old entity is off its baseline 4 h after Off or right after the disable.
- **method**: v_actuators.py names: real setup, unload, setup, Off, unload; device state is the oracle
- **reproduced**: 8 of 30 live, 14 of 30 gone; --perturb 0 live (14 gone unchanged, as the perturbation does not address that arm); null 0; entity count behind the 8 cells is 3
- **independent_value**: 12 of 12; null 0 of 6
- **attacks**: House: after clearing or swapping the mode select mid heating step the old select stays on Heating, so the pump's own thermostat heats no tank; silent switch stays on. Frequency: only on an options edit made while a step holds the entity. Nothing stops it and no notice is raised. Null, entity unchanged: 0 of 6. Mere entity renames of one device are not affected, which narrows it to two live entities or a cleared option. Shares its root with D16-s3-74 (silent slot only).
- **reachable**: Yes: options edit plus reload, same ConfigEntry object in real HA
- **class**: N-unreleased-hold
- **seam_rule_enumerates**: Yes, for the entries armed without an entity (ROW, SUPPLY, heat-curve offset, MQTT topic); the circulation pumps' restorer is built in circulation.py and is not matched by the grep

## D16-s3-02: weaken, low

- **value**: 24
- **metric_definition**: Of 30 cycles after Off, the mode select out for the first 24, those with the available silent switch still on.
- **method**: v_actuators.py cases
- **reproduced**: 27 over 24 cells; --perturb-order 0; null 0; leave-one-out 25 to 27
- **independent_value**: 24 of 30 (Off), 30 of 30 (disable); null 0 and 0
- **attacks**: House: pump stays in silent mode (reduced capacity) after Off while the mode select is out; it heals in the first cycle after the select returns. After a disable it stays (30 of 30). Severity lowered: mode, tank and silent entities normally belong to one device and drop out together, and then nothing could be written anyway; one slot alone out is the exception. Finder's sum counts 3 let-go kinds x 2 duties of the same few entities; drop the best cell: 25. Same fault as D16-s3-73.
- **reachable**: Yes: one unavailable entity of the row is enough; real HA skips only that entity
- **class**: N-unreleased-hold
- **seam_rule_enumerates**: Yes: lists the one release function and every call of _return_own

## D16-s3-03: weaken, low

- **value**: 5
- **metric_definition**: Of 8 waits (0,1,2,3,4,5,6,8 min after the second ignored write) those at which a disable leaves mode or silent off its baseline.
- **method**: v_actuators.py retry
- **reproduced**: 2; --perturb-retry 0; null 0
- **independent_value**: disable 5 of 8 waits, remove 5 of 8; Off 0; reload 0; waits of 5 min or more 0 (null)
- **attacks**: House: mode stays Heating and silent on after a disable or a removal. Needs a pump that refused two writes, then took the mode, and a disable inside the next 5 minutes. Off heals (0 of 8), a reload that turns duty control off heals (0 of 8), since the retry is not persisted. Severity lowered for that five-minute window behind a refusing pump. Same fault as D16-s3-72.
- **reachable**: Yes, disable and remove only
- **class**: N-unreleased-hold
- **seam_rule_enumerates**: Yes: _held_back has one call site, which the grep prints

## D16-s3-04: verify, medium

- **value**: 48
- **metric_definition**: Of 48 half-hour cycles after the report follows its set-point again, those with control stood down and the register off its first reading.
- **method**: v_actuators.py freq
- **reproduced**: 24 of 24; --perturb 0; null 0
- **independent_value**: 48 of 48; null 0; Off then restores
- **attacks**: House: the compressor register stays on the last commanded value (45 of 70 Hz here), a cap the plan no longer manages, until a person acts. What stops it: the repair notice asks for the manual re-arm, and Off restores the register (measured 1). The latch is documented (README, the repair text); no document says the register is left on the last command. Same fault as the register part of D16-s3-75.
- **reachable**: Yes: three divergent cycles with a separate frequency sensor or a register the pump overwrites
- **class**: N-unreleased-hold
- **seam_rule_enumerates**: Yes: prints the trip, both let-go predicates and every async_cycle call

## D16-s3-05: verify, low

- **value**: 2
- **metric_definition**: HOLD_MODULES whose log_held is not the recorder after the unmodified launch runs a script.
- **method**: v_05_recorder.py: one deliberate log_held per module under the unmodified launch
- **reproduced**: 0 recorded of 2294 site calls, 42 blind cells; --perturb 2294; null 1353
- **independent_value**: 2 of 11 modules unrecorded (inputs, log_latch); 9 recorded; perturbed 0 unrecorded
- **attacks**: Developer only: a ledger row for these holds prints not witnessed whatever check is cited, a false gap and never a false pass. Gate mode and contention do not apply. Note for the fix: patching the already loaded modules naively also makes modules that import log_held later wrap the recorder twice (20 events for 11 holds in my probe).
- **reachable**: Yes, in the audit tool itself; not a Home Assistant path
- **class**: N-silent-zero (nearest; a read that could not see prints as a zero)
- **seam_rule_enumerates**: Yes: prints exactly ['inputs', 'log_latch']

## D16-s3-06: verify, medium

- **value**: 48
- **metric_definition**: Of 48 cycles after the mode turns to cooling, those with the power switch still on the optimizer's earlier OFF.
- **method**: v_actuators.py cool: cycle_pass and the coordinator's own action pass each cycle
- **reproduced**: 24 of 24; --perturb 0; null 0 and 0
- **independent_value**: 48 of 48 (Cooling, Cooling + DHW, and with a hot-water step); null running step 0; SUPPLY registered cooling=True 0
- **attacks**: House: a person selects Cooling while an idle step holds the switch off; the pump does not cool, with no notice while the plan stays idle, which is the usual summer plan. In Cooling + DHW with a hot-water step the switch stays off too (48 of 48), there with the cooling notice. Leaving cooling, a person's switch-on, Off or an unload ends it. The documentation says the switch is written neither on nor off in cooling; it does not say an OFF written before stays. Houses with No cooling circuit are not hit.
- **reachable**: Yes, with a power switch configured and a mode select that still takes a mode while the switch is off
- **class**: N-unreleased-hold
- **seam_rule_enumerates**: Yes: prints every registration and its cooling flag

## D16-s3-71: weaken, medium

- **value**: 2
- **metric_definition**: Row entities off their baseline 24 h after the fault cleared, the entry reloaded with duty control off while the fault was latched.
- **method**: v_actuators.py fault: real unload, setup and remove on one entry
- **reproduced**: 2 on reload, 2 on remove; perturbed 0 and 0
- **independent_value**: 2 (duty off), 2 (observe); null without fault 0; then Off 0; then reload 0; remove with fault live 2, cleared 0
- **attacks**: House: mode stays Heating and silent on, so no hot water from the pump's own thermostat. Needs a fault of 10 min or more and an edit of the duty mode during it. Not permanent: one later reload restores (0), one Off restores (0). The removal arm does not occur as the finder drives it: Home Assistant removes straight after the unload, so the fault cannot clear in between; with the alarm still on the row is left (2), which is the fault hold's own rule, and with it cleared first 0 is left. Hence medium, not high.
- **reachable**: Reload arm yes (same ConfigEntry object, so the remembered latch survives); removal arm as staged no
- **class**: N-unreleased-hold (the finder's N-unload-return is the truthy-callback class and does not fit)
- **seam_rule_enumerates**: No, in part: the 1022 printed cells are service-call and log_held sites; _release_row, _return_own, _held_back, night_before, retry and fault each match 0 lines, so the release gates this finding is about are not listed

## D16-s3-72: weaken, low

- **value**: 5
- **metric_definition**: Of 8 waits after the second ignored write, those at which a disable leaves mode or silent off its baseline.
- **method**: v_actuators.py retry
- **reproduced**: 2 on unload, 2 at once after Off, 1 on cleared windows; perturbed 0, 0, 0
- **independent_value**: disable 5 of 8, remove 5 of 8, Off 0, reload 0; mode left in the finder's own state 0
- **attacks**: The finder counts calls not sent, not entities left: in its own state the pump had fallen back to Heating + DHW and the mode select is at its baseline after the disable (0). Where the pump took the mode late the loss is real. Off is only delayed: 0 of 8 waits left once cycles run. Clearing the silent windows is an options reload, and the retry does not survive one. Same fault as D16-s3-03.
- **reachable**: Yes for disable and remove; the Off and cleared-windows arms heal
- **class**: N-unreleased-hold
- **seam_rule_enumerates**: No, in part: the 1022 printed cells are service-call and log_held sites; _release_row, _return_own, _held_back, night_before, retry and fault each match 0 lines, so the release gates this finding is about are not listed

## D16-s3-73: weaken, low

- **value**: 24
- **metric_definition**: Of 30 cycles after Off, the mode select out for the first 24, those with the available silent switch still on.
- **method**: v_actuators.py cases
- **reproduced**: 3 night registers, 1 silent switch; perturbed 0 and 0
- **independent_value**: 24 of 30 (Off), 30 of 30 (disable); null 0
- **attacks**: House: as D16-s3-02, the same fault: silent mode or night registers stay until the failing slot answers, and stay after a disable. Each released slot needs only a retry, so under Off the delay is the outage. Lowered because the row's entities normally belong to one device and fail together.
- **reachable**: Yes
- **class**: N-unreleased-hold
- **seam_rule_enumerates**: No, in part: the 1022 printed cells are service-call and log_held sites; _release_row, _return_own, _held_back, night_before, retry and fault each match 0 lines, so the release gates this finding is about are not listed

## D16-s3-74: weaken, low

- **value**: 1
- **metric_definition**: Whether the replacement silent switch ends 4 h after Off away from its own first reading.
- **method**: v_actuators.py names, silent switch swapped, old baseline on and off
- **reproduced**: 1 wrong write, old entity restored 0; perturbed 0 and 1
- **independent_value**: 1 with old baseline on, 0 with old baseline off
- **attacks**: House: the new switch is turned on at Off and left on. Only where the two silent switches read differently before the first write: old baseline off gives 0. A silent switch that rested on before the optimizer is unusual, and two live silent switches more so. The old switch left behind is D16-s3-01's fault and counted there.
- **reachable**: Yes, options edit while the slot is held
- **class**: N-unreleased-hold (nearest: no class for a saved value without its entity)
- **seam_rule_enumerates**: No, in part: the 1022 printed cells are service-call and log_held sites; _release_row, _return_own, _held_back, night_before, retry and fault each match 0 lines, so the release gates this finding is about are not listed

## D16-s3-75: weaken, low

- **value**: 1
- **metric_definition**: Whether the stand-down latches from cycles in which the fault hold itself stops every write.
- **method**: v_actuators.py freq, fault arms
- **reproduced**: 0 writes after recovery, tripped 1, restored on trip 0, trips under fault 1; perturbed 1 write
- **independent_value**: trips under fault: running at 85 Hz 1, stopped 0, following 0; 24 h after the fault the mode is observe
- **attacks**: The headline number (0 writes after recovery) is the documented design: README and the repair text state a manual re-arm, and the code comment gives the reason. What is left is two things: the unrestored register, which is D16-s3-04 and counted there, and the trip under a fault hold, which is real but only while the faulted pump reports a running frequency; a stopped pump (0 Hz) does not trip it. House: frequency control stays in observe after such a fault, with a repair notice; heating goes on.
- **reachable**: Yes, for a pump that runs on its own frequency under a latched fault
- **class**: N-unreleased-hold
- **seam_rule_enumerates**: In part: lists _command_frequency's write and holds, not _observe_frequency where the latch is set

## D16-s3-76: weaken, low

- **value**: 0
- **metric_definition**: Whether the mode is off its baseline after Off, an outage and the select's return, the select keeping its options as Home Assistant writes them.
- **method**: v_actuators.py unavail; the state shape read from Home Assistant 2026.12.4's source (helpers/entity.py, components/select/entity.py)
- **reproduced**: row armed 0, restored 0 on Off and on unload; perturbed 1 and 1
- **independent_value**: stranded after Off: options kept 0, options lost 1, absent 1; null 0
- **attacks**: The harness sets the unavailable state with no attributes. Home Assistant writes capability attributes, a select's options among them, before it looks at availability, and restores them from the registry at start. With options kept the row stays armed and Heating + DHW is written back after the outage (0 stranded). The disarm does occur where the select is absent from the state machine or publishes no options (1). A disable during an outage leaves the mode whatever the shape, but there the row stays armed. House: only a select that loses its state altogether at the moment of Off. Hence low, not high.
- **reachable**: Not through an ordinary unavailable select; yes through an absent one (no unique id, reloaded) or one with no options
- **class**: N-unreleased-hold
- **seam_rule_enumerates**: No, in part: the 1022 printed cells are service-call and log_held sites; _release_row, _return_own, _held_back, night_before, retry and fault each match 0 lines, so the release gates this finding is about are not listed

## D16-s3-77: weaken, low

- **value**: 4
- **metric_definition**: False duty-ledger rows noted over 4 cycles in which the power switch is unavailable.
- **method**: v_actuators.py supply
- **reproduced**: 3; perturbed 0
- **independent_value**: 4 dropped calls and 4 false rows each way; wrong after return 0; write_mode calls 0
- **attacks**: House: nothing wrong; one cycle after the switch is back it matches the plan in both directions (0 wrong). The harm is the ledger's rows and a cleared failure latch. The write_mode third of the count is not reachable: its one production caller first needs the live select to read a cooling mode, so an unavailable select makes 0 calls.
- **reachable**: Power switch yes; pump_mode.write_mode no
- **class**: N-record-before-send
- **seam_rule_enumerates**: Yes: lists both writers and every other service call, 42 cells each

## D16-s3-78: weaken, low

- **value**: 6
- **metric_definition**: Of 60 loop-turn offsets between Off and a step's publish, those whose MQTT displace is not 0 after 12 h of Off.
- **method**: v_actuators.py race and window: the real async_set_mode and async_publish_current_action run together, no state set by hand
- **reproduced**: 2 publishes, sent 1, arm 0; perturbed 0
- **independent_value**: 6 of 60; null without publish 0; publish refused while the restore is in flight 0
- **attacks**: Real and lasting: the key is disarmed, so Off never corrects the topic. House: the heat curve stays displaced by the last step (2 K here) until the next Off or On. Frequency: only when a publish starts inside the restore's own two MQTT calls, milliseconds on a live broker: 0 of 40 offsets for a broker that answers at once, 2 at one loop turn, 20 at ten. No lock covers both paths.
- **reachable**: Yes, in a window as long as the restore's two publishes
- **class**: N-restore-race
- **seam_rule_enumerates**: In part: lists the MQTT publish sites, not whether each honours async_arm
