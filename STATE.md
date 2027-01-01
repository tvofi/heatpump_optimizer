# State, design r13-timed-wish
Base: origin/main 4989674191b5 (holds the three hotfixes). Prototype: refs/heads/design/r13-timed-wish-wip at 9a09b2b30b46c6372cacdba1f157ee6bdca4ba6c.
Done: seven findings at both ends (F3 10.0 to 0 kWh, F4 2 to 0, blocked 216 to 0, unmetered 1.800 to 1.000, boost top 45 to 55 C, first boost 0 to 900 s, unmeasured tank block held off to not); a boost outlives its end 20 min before, 0 after; the away switch as a wish with its one-time store move, measured over five modes, restart, clock back, end while down (design/timed-wish/away.py).
Running: unmodified tests with an adapter for the old spellings (five of eighteen scripts green so far), archscore, budgets.
Next: null control over the houses, the note, hand off.
Ruled out: a setback rule of its own for Comfort (a second control law); unused fields in the record; a dict view beside the record in production; the return time set ahead of the press as a wish (a presence entity reads it too).
