Fix review: merge 484125722f45ed08b12804a3d770a0054067e331

pending-ci: gate

The delta from a0fcecb38675, signed at `probe/rev-4915-163556a2`: one merge of 03bf6dfca3, the closure recording the repository's own workflow made on #4914. That verdict and the one it carries (324ee832aae8, `probe/pre-batch-a-324ee832-local`) stand, their notes included.

- The tree is byte for byte git's automatic merge of the two parents (7b939af4947a), recomputed here.
- Three files move, none of product or test code. `tests/closures.json` gains two entries and loses none: `process_worker.py` for `tests/features_actuation.py`, which the coordinator starts as its worker, and `silent_mode.py` for `tests/guard_pins.py`, which `config_flow.py` imports. The other two files are recorded run times.

## Notes

- Note: the `mutation` check is red at a0fcecb38675 on unpinned sites, and this head adds no pins. Carry: dismissed: the next head of this pull request brings them, and gets its own delta
