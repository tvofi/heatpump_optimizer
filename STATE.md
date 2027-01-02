# State, R13-CHECKS-SAY-RED

Code: refs/heads/handoff-wip/r13-checks-say-red (seven commits, head 387f073caf9c, tree equal to the `-wip` twin). BODY.md and TITLE.txt beside this file are ready; prepr over them is rc 0 at that head.

Done: every finding but #5497 and the two roll-ups; the finders' harnesses at both ends (table in BODY.md); the full gate rc 0; archscore dS +0.0000 NULL; the second reader's two points (a lost verdict is red; the seven self-test steps outside the instrument job run in the wrapper).

Open run: each part's own tree: `tests/entities.py`, `selftest_scope.py static`, `selftest_wiring.py --check`, `tests/layout.py`, in a clone whose origin is this repository's address. Parts 1 and 2 passed in an earlier cut.

Next: read that run; write RESULT.md's first line `Fix done: <head>`; done.

Ruled out: cycle_lane --self-check in the nightly today (its payload2x arm is red, D11-s1-01, R13-MEASURES-HONEST); an entry on the falling list by its line's text (the layout guard reads retired paths out of it, so entries are digests); a clone in entry_exits.py (object reads start the step on every diff).
