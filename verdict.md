Fix review: merge 27de281a295b5c6eab9898dc1331e1bb68c5778d

bus-nonce: a969a4883195edd62c649d777c72e029
pending-ci: gate

Confirms the merge verdict at this head (`probe/pre-4853-27de281a`) and adds what came later. The chain: blocked at bc7a794f (`probe/pre-4853-bc7a794f`), merge at this head by delta. This reviewer read both and re-measured only what is listed here. The head is now live on the pull request.

## Checked by this reviewer

- The block at bc7a794f, the minimum run lost on a climate supply switch: the first reviewer's probe, run again here, reads `min_run_lost=0`. All six running modes are held, `off` is not (`ev/climate_rerun.txt`).
- The merges with main, #4852, #4851 and #4842, in that landing order, have no conflict.
- Mutation pins: tests/mutation_table.py's own functions, asked on real merges with main c9e0387c0739 (`ev/unpinned.txt`): alone, this head adds 24 unpinned sites. After #4852 at ba97b02c and #4851 at fbebb2f2, it adds 0. They are the same 24 sites as on #4842, 23 of them #4852's and one #4851's.

## Cloud tests

- The combined test on da7d20be5edd (it holds this head) reads **FAIL** on one check: `tests/stress.py`, the whole-sweep ratio, 70.89x and 71.10x against a budget of 68.54x. Its other parts pass (`ev/cloud_result.txt`). `ciproxy/work-count-w1b` reads the same solver work as main in 54 of 54 scenarios; its timing resolves only about 15 %. As relayed by the coordinator: wave 1's product group may land before the speed results, minor regressions go to a follow-up pull request (tvofi, 2026-12-23). The budget check itself stays red.
- Closures pass on da7d20be5edd: a full derive of 45 scripts, `closure.py check` rc 0, `no-copies` rc 0 (`ev/closures_da7d20be.txt`).
- This head merged with main ed93672c, run alone (`ciproxy/4853-27de281a-r2`): 42 scripts, the one red again `tests/stress.py`, 72.77x against 68.54x.
- GitHub's own checks at this head had not started when this was written.

Not run here: any test script in full.

## Findings

- Note: merge-order: this branch holds #4842; the two land together, after #4852 at ba97b02c and #4851 at fbebb2f2, or the mutation lane stays red. Carry: #4852
- Note: test-gap, from the earlier verdict: no check fails when `validate_scenario_input` reads the scenario source raw. Carry: dismissed: only damaged stored values are affected
- Note: rule-reach, from the earlier verdict: `configured_flow_min_lift_k` reads a stored 0 as 5 K. Carry: dismissed: unreachable value, unchanged from main
