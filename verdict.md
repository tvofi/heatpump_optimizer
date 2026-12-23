Fix review: merge fbebb2f23b9ffdeac903bdf8ff94e64230599cc0

Scope: delta, `git diff d1924d8eb4b6d814e2155c8e47f4bb890c9b9993 fbebb2f23b9ffdeac903bdf8ff94e64230599cc0`, plus the findings of the verdict at `d1924d8eb4` (merge). The delta adds one file, the `killed_by` row for `PredictiveInsightSensor.native_value` RETURN_DEL (`ev/delta.patch`). No production, test or harness code moves.

## The row

- Re-run by hand at this head: `custom_components/heatpump_optimizer/sensor.py:1411` `return None` -> `pass`. `tests/typing_ruler.py` goes from rc 0 to rc 1, on `errors did not grow` and `by_code[return] did not grow` (`ev/typing_ruler.head.txt`, `ev/typing_ruler.mutant.txt`). The unmutated head is the control.
- The row equals `pins.json` of `handoff-wip/r12-pins-4851-1of1`, measured on `d1924d8eb4` against `fa69ae2fb1`; its log shows the comment-only null control surviving.
- It is earned by a kill, not by the instrument: the site lost its disposition when this pull request rewrote the method, and the mutant is red today.

## The mutation lane is still red, and not from this pull request

- `tests / mutation` failed at this head: 23 added unpinned sites, in `config_flow.py`, `coordinator.py`, `thermal_model.py` and `topology.py` (`ev/ci_mutation_red.txt`). `sensor.py` is not among them.
- The same instrument with #4852's head `fa69ae2fb1` as its base counts 655 unpinned at both ends, so this pull request adds none (`ev/mutation_vs_4852.txt`). That run was stopped at its time limit after the count and drove no mutant; only the count is cited.
- The 23 are #4852's, on which this branch is stacked. Its body lists them and its own `tests / mutation` is red. This body lists them under Unpinned sites.
- `tests / mutation` and `gate` are required, so this verdict is on the code and does not clear the red: the lane needs #4852's pins first (contract card C8).

## Also measured at this head

- `tests/structure.py`: passed. `env_drift.py --claims-only origin/main`: ok. VERSION, manifest and notes: untouched.
- `git merge-tree` with main `ed93672c04`: exit 0.

## Findings of the earlier verdict

- Not resolved: `docs/configuration.md` lines 1119, 1124 and 1180 still name the duty verdict *unknown*. Note: docs-stale, not blocking. Carry: R12-TEXT-docs-mechanics
- Unchanged: the three survivors dismissed at `c541b389b3`; the delta does not touch their code. Carry: dismissed: ruled on at the reviewed head, unchanged here
- Resolved: `sensor.py:1411 RETURN_DEL` had no pin, as the verdict at `c541b389b3` observed. This delta adds it. Carry: dismissed: resolved by this delta

## New finding

- The body is stale in two places. Head says `d1924d8eb4` "is this PR's head, unchanged" directly after naming `fbebb2f23b`, and Unpinned sites still lists `sensor.py:1411 RETURN_DEL` as awaiting its pin. Note: body-stale, not blocking. Carry: dismissed: paperwork the next body update corrects

## Not run here

The gate, the full mutation table and the finder harnesses: no code they read moved since the reviewed head. Most CI jobs at this head were still queued when this was written.
