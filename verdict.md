Fix review: merge 4549481ee7ca2b6246b268823419e60d350aef53

pending-ci: gate

Read as a delta from 40dc2bb2a75b (`probe/pre-learners-sysid-f-40dc2bb2-local`), blocked there because an experiment's last command stood for the whole configured interval. What that verdict found sound stands as measured there.

## The delta

- **The block is answered.** `step` now records when it gave a command, and the experiment's interval stays in force while that command is younger than one of those intervals. Rerun with my own driver (`ev/sylast.py`): a probe, a sweep and a fit at 30, 60 and 120 minutes give the same commands, each standing 30 minutes, the last one too. A probe sized 2.0 h runs 2.0 h at every interval; at 40dc2bb2a75b it ran 3.5 h at 120 minutes.
- **On a driven coordinator** at 120 minutes the cycle that ends the probe asks for 30 more, the next one for 120. The published next update, the early cut-off's cycle and the quiet credit agree with it in every cycle.
- **The tests now take the end from the recorded interval**, for every experiment kind at 30, 60, 90 and 120 minutes, with a null control for no command, an expired one, and a clock set back.
- **Two merges of batch B**, to 4623d0edbe48. The only conflict is the structure budgets' file; `tests/structure.py` passes at this head. No production line was resolved by hand. Three closure entries follow for `silent_mode.py`.

## Notes

- Note: an update forced within half an hour after the last command also asks for a 30-minute cycle, once. It is harmless. Carry: dismissed: one earlier update, no command
- Note: not run by me: the whole suites, the mutation sites and the gate. Carry: dismissed: owed by the cloud test, see `pending-ci`
