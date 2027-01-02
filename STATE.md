# STATE: design of R13-SAFE-STOP (name: safe-stop)

Written 2027-01-02T00:32Z. **Still nothing measured.** The prototype is built and parses; its runs wait in a queue for a test server to fall under its start limit.

Base: hold ledger `fc364c14c2fa5af9d7c5e3237999941c4bd63f77` (the write door is in it), main `4989674191b5`.
Work in progress: `refs/heads/design/r13-safe-stop-wip`: the note's draft, `spike/spike.patch` (applies to that base), `spike/rig.py` (a house, its relay and its Home Assistant, minute by minute), `spike/recipes.md` (the makers' documents).

Settled by reading the code:
1. Only an orderly stop gives a switched-off pump back. After a crash, a power cut or a lost network it stays off.
2. The off that stands is sent again by the cycle only, also where a person turned the switch off.
3. A timed switch alone does not bring room heat back where the mode select or the heating set-point is driven too. Both are therefore put back before such an off. The hold stays: ending it would read the owner's value anew at every switch-on, when some pumps still report a number of their own.
4. That put-back starts an arbiter pass, which could write the plan's value again before the off lands. So both run under the arbiter's lock, and an off just sent counts as off.
5. An on order of our own, exactly N minutes after an off, must not count as the switch coming back. The time is dropped before an on is sent.

Next: the runs (`python rig.py` names them), then the note's figures.
