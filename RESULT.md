INCOMPLETE: the code and its tests are done and can be reviewed. Running: the scoped gate, the full null matrix, the mutation run.

Code head: 9a93d4e6fc1411841c19b41a1300ae50b00258df on refs/heads/handoff-wip/r13-hotfix-loop-reading, base f7caa76e9c (r13-hotfix-joined).

- Cause: read_fields named the house's only slab as the sensor's, also where that slab is upstairs and the sensor sits in the radiator loop below.
- Repair: read_fields names the lower floor's slab or a one-zone house's, never the upper floor's. Production code is smaller than before; no budget raised, two recorded down.
- Since: 11.3.4.
- Finder's harness, 38 C: 0.00 kWh at the base, 16.54 at the head, 16.54 without the sensor. Mirrored house 21.28 at both ends.
- tests/features_model.py: 3 of 1228 red with the base's code, all pass at the head. tests/guard_pins.py: 1248 pass.
- Gate: running.
