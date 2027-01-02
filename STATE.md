# State of R13-SEAM-WRITE-DOOR
Head under test: e36625c8885d25c5cad923876b4cb0ef9ca2cd40 (WIP ref `handoff-wip/r13-write-door-wip`).
Done: the door and every writer behind it; every point of the two live reviews built or named: W1 to W9, W10 and NOTE 23, and the blocking note on a change by hand around an outage. That last repair judges each change of the entity when it is heard (`Standing.saw`), as the reviewer's trial patch does: our value shown again ends the outage, only the first value after an outage is the device's, and somebody's value outlives a later outage. The reviewer's `who2.py outages` reads right in every scored row; the 66-case matrix is unchanged; the three `blip_hand 12` rows make no call after the event.
The head after it, a278a0e0cd84a6f7d377948dbd3bf0bd988d309a, changes one sentence of `docs/how-it-works.md`.
Both live reviews: nothing blocking open. Read at e36625c888: the finders' harnesses, the null control (moved 0), the proof and the score, all as in BODY.md; prepr refuses only the missing pins.
Running: the scoped gate, then `mutation_table.py --scope changed --pin-killed`, both on the head above.
Next: commit the pins, `--max 0`, prepr, handoff.
Ruled out: one grace for all devices; a second send on a missing reading; taking back a curve write whose call raised; counting raised calls in the curve's day; Home Assistant in `write_door.py`; a bound on the arbiter's slots here; sending a pump its command again when it merely reads off.
