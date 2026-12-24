Fix review: merge 69b0f0a4b9fc8551d477d361d73d33ec1c6b091d

pending-ci: gate

Read against the design at 3dfeec06887d and its verdict, on main b3809bfe1a. The merge of batch B is not in this head and gets its own delta review. One finding below should be answered in that head.

## In a real Home Assistant

`ev/realha.py` loads the integration as a config entry in the real 2026.12 core, solves a plan, sends the pump's switch off through the production writer, then unloads, reloads, removes or stops. Only the broker, the recorder and the web server are stand-ins.

| The off call | main b3809bfe1a | this head |
|---|---|---|
| lands after 2 s | the call is cancelled, the unload ends in 0.02 s, the switch is on | the off lands, then the on; the unload ends in 1.7 s |
| runs in a thread and lands after the unload | **the switch ends off** | the unload waits, the switch ends on |
| never returns: unload | ends in 0.01 s | **still waiting when the run stopped it (30 s)** |
| never returns: reload, remove | not run | still waiting at 15 s, entry in `UNLOAD_IN_PROGRESS` |
| never returns: Home Assistant stops | 0.06 s | 0.09 s |
| never returns: a stop while the unload waits | - | 0.03 s, and the on is sent as the core cancels the call |

So a call that never returns holds this entry's unload, reload and removal for good, and never Home Assistant's own stop.

## Every actuator write

Own search of every service call and MQTT send, the writes of #4914's base, #4855 and the pump arbiter included: supply switch, arbiter row, night registers, space set-point, mode return, valve, frequency, both heat-curve forms, both MQTT topics, circulation pumps and the disinfection switch. Each opens a block and asks inside it whether the entry still commands, by its arm or by `may_write`. Outside a block are only the unload's own last writes, the button of a repair a person presses, which the design accepts, and two calls that write nothing to a device (the AI task, the weather forecast). No block waits on itself.

## The rest

- `unload_probe.py`, 11 arms, and `write_probe.py`, 6 arms, run by me here: every reading is the one the body's table gives. They cover a call that ignores its cancel, the reload, the offers, the late ledger load, a load under a save, a failed setup and a task that never ends. The MQTT arm needs a parsed config and was read, not run.
- **The worker's send deadline**, against a real worker (`ev/pipe.py`): 8 MiB arrives whole, twice on one pipe. A reader that wakes after 5 s is served under a 20 s deadline and refused under 2 s, a stopped worker is refused at the deadline, a dead one at once. A real solve sends 13 kB, less than the pipe holds, so a slow start of the worker can never meet the 60 s.
- `tests/closure.py no-copies` and `tests/structure.py` pass here. The budgets only go down.

## Notes

- Finding: the wait for writes in flight says nothing. The owner of the house sees an entry that cannot be reloaded, disabled or removed, and no line in the log tells why. A slow turn-off is not rare: a template switch returns when its script ends. The wait without a bound is the approved decision and stays. But `async_close` should log one warning after `END_WAIT_S`, naming the consumer it waits for, and go on waiting. Carry: dismissed: asked for in the head that merges batch B, which moves anyway
- Note: saves still running 5 s into an unload are now cancelled, where main let them run on. The design states it, and a write already in a thread still lands. Carry: dismissed: stated design
- Note: not run by me: the whole suites, the mutation sites and the gate. Carry: dismissed: owed by the cloud test, see `pending-ci`
