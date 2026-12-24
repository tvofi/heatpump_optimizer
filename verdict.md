Fix review: merge 8c4cc0581d0bd9021b9b268486b02cac3d4bedee

pending-ci: gate

The group was read whole and measured at 89a40b4efec6 (`probe/pre-nzone-solver-89a40b4e-local`), blocked there for one copied name alone. This verdict is that reading, whose measurements stand as taken there, and the delta since.

## The delta

- **The block is answered.** `zone_solver._bounds` is now `_band_edges`, and `tests/closure.py no-copies` passes at this head.
- **A house with a group no emitter heats now opens settled**, as asked. Its cells rerun here (`ev/ref2.py`), a store room at 21, 17, 14 and 12 C with no emitter or one per cent, without a valve and behind one, at -5 C: opened level the reference drifts by up to +17.3 kWh a day; opened as the head now does, by -0.9 kWh without a valve, as the stock house, and 0 behind one, in all 16. The old check pinned the exception; its replacement fails when such a house opens level.
- **Batch B at f452357c7f is merged in.** Two test files and the features freeze conflict, no production file. Both sides are kept.
- One line of `tests/features_plan.py` hands the optimizer a model where a check of batch B handed it parameters, as the signature asks.
- The rest is comments cut, and three `silent_mode.py` closure entries.

`tests/structure.py` passes, and the four budgets that move go down. The body now gives the solve time against the stock two floors.

## Notes

- Note: this head holds tank-credit at eacf481480c9, with the red `tests/backtest.py` check the body names. It must not reach a release before that group's repair does. Carry: dismissed: the coordinator's standing condition on #4871 and its repair
- Note: it holds batch B at f452357c7f and nzone-physics as it stood before its second round, not 4623d0edbe48 and 8a9f83efdd14. Carry: dismissed: the batch that joins them reads the joint resolution
- Note: the solve time on the smallest supported machine is not measured; no form stores groups yet. Carry: dismissed: to be measured by the group that first lets a user store groups
- Note: not run by me: the goldens, the whole suites, the mutation sites and the gate. Carry: dismissed: owed by the cloud test, see `pending-ci`
