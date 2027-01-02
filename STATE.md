STATE: fix-r13-freq-split-3, issue #5209, for v12.1. Code: refs/heads/handoff-wip/r13-freq-split-ready-wip (e107a1307925), a fast-forward of 38e8ece3d670 over the joined repairs (c30f79a4c5) and main 33fe6194ce.

## Done

- `pump_arbiter.barred` also asks which mode the pump shows (`pump_mode.shown`: the slot entity now, else the last cycle's reading). A mode shown for the other duty alone holds the frequency back.
- `pump_arbiter.lead_kw`: while barred, the frequency write first runs the arbiter's pass of its own minute (off, the lead of the switch-on), so a mode taken at once gets its frequency in the same minute. Not where the mode call is already failing (`log_latch.holds`).
- Failing check first: `_fk_shown` in `tests/features_actuation.py`. All `_fk` checks green at the head, the whole file green at 245b9cfee2 (772 checks).
- `tests/structure.py` green, no budget raised.

## Next

1. The whole suites, the probes on the head, the pins (`mutation_table.py --pin-killed`, three old pins whose line is gone removed), `--max 0`.
2. RESULT.md, BODY.md, TITLE.txt; the code to refs/heads/handoff-wip/r13-freq-split-ready.

## Ruled out

- Counting the shown mode only once the arbiter has written the step's mode: at the step's start, and after a call that failed, the record holds the old mode, so one wrong write goes out to a stuck pump.
- Calling `_lead_mode` alone for a running pump: it writes without a command, which takes the context from the switch-cost learner.

## Probes here

stuck_mode.py, sensor_mode.py, kept_leg.py, three.py: in a tree that holds the finder's rig (handoff/audit-r13-find-B11, D16) at dev/audit/rounds/round13/D16, `PYTHONPATH=tests/hastub python3 <probe>`. mix.py with cmp3.py and look.py: seeded houses. mutlist.py: the repair taken apart by hand.
