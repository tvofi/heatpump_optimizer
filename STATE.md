# State, design r13-timed-wish
Base d162a52a6ae45f8774d5795d4018bd75d8fc53a0 (handoff-wip/r13-hotfix-joined). Prototype: refs/heads/design/r13-timed-wish-wip.
Done: seven findings read; finder harnesses run at base (F3 10.0 kWh, F4 2, blocked 216, unmetered 1.800, boost top 45 of 55 C); spike: F3 0, F4 0, unmetered 1.000, boost top 55, blocked 0; timer: 25 min past the end before, 0 after; archscore dS +0.0014.
Next: unmodified tests on the production shape (running), null control over the fixtures, the note, then hand off.
Ruled out: per-fixed-mode setback rule for Away (a second control law); optional unused fields in the record; a dict view beside the record in production.
