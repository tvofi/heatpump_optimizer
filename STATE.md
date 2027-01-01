# State of R13-SEAM-WRITE-DOOR
Done: the door and every writer behind it; the live review's W1, W2, W3, W5, W7 repaired and settled by the reviewer, W4 and W6 named in BODY.md; finders' harnesses at both ends; the null control; class ratchet; closures of the new files; `tests/features_actuation.py` whole.
Running: the scoped gate; `mutation_table.py --scope changed --pin-killed` with `tests/features_actuation.py`, which a quick screen of the same block says kills every new site.
Next: commit the pins, `--max 0`, prepr, body figures, handoff.
Ruled out: one grace for all devices; a second send on a missing reading; taking back a curve write whose call raised (it may have arrived); Home Assistant in `write_door.py` (it would reach the solve process); a bound on the arbiter's slots here (their retry table holds back a release).
