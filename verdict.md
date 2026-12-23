Fix review: merge 0cef5d1fad7bce355aee96e1306a54a9d80546cc

bus-nonce: 0835cfaad40dae713642bf5fb631bb29
pending-ci: gate

Confirms the merge verdict at this head (`probe/pre-4842-0cef5d1f`) and adds what came later. The chain: blocked at 24f868b2 (`probe/rev-4842-0705be6a`), merge at d7bd2488, merge at this head. This reviewer read those verdicts and re-measured only what is listed here.

## Checked by this reviewer

- The pull request's own patch is unchanged since the reviewed d7bd2488: the same added and removed lines at both heads (`ev/own_patch.txt`). Two test files, `tests/entities.py` and `tests/wood_advisor.py`, were settled by hand in the merge of the batch below; no production file was.
- The merges with main, #4852, #4851 and #4853, in that landing order, have no conflict.

## GitHub's red `tests / mutation`

The log names 24 unpinned sites, not 23 (`ev/github_mutation.txt`). 23 are #4852's. The other is `sensor.py:1411` RETURN_DEL, which #4851 pins at fbebb2f2; this branch holds #4851 one commit earlier, at d1924d8e. None is a line of this pull request. tests/mutation_table.py's own functions, asked on real merges with main c9e0387c0739 (`ev/unpinned.txt`): alone, this head adds 24 unpinned sites. After #4852 at ba97b02c and #4851 at fbebb2f2, it adds 0. So the red is settled by landing order, not by a change here.

GitHub's `gate` is red too, only because it ran while run 51409633782, the one holding this mutation job, was still being judged. It names no other fault.

## Cloud tests

- The combined test on da7d20be5edd (it holds this head) reads **FAIL** on one check: `tests/stress.py`, the whole-sweep ratio, 70.89x and 71.10x against a budget of 68.54x. Its other parts pass (`ev/cloud_result.txt`). `ciproxy/work-count-w1b` reads the same solver work as main in 54 of 54 scenarios; its timing resolves only about 15 %. As relayed by the coordinator: wave 1's product group may land before the speed results, minor regressions go to a follow-up pull request (tvofi, 2026-12-23). The budget check itself stays red.
- Closures pass on da7d20be5edd: a full derive of 45 scripts, `closure.py check` rc 0, `no-copies` rc 0 (`ev/closures_da7d20be.txt`).
- An earlier stand-in run of this head alone, stopped before its end, had 1 of 6487 `tests/features.py` checks red. Its record holds only the last lines of the output and says the name was not identified, so this verdict cannot name it. `tests/features.py` has since passed on two trees that hold this head: da7d20be5edd, and 27de281a merged with main ed93672c.

Not run here: any test script in full.

## Findings

- Note: merge-order: land after both #4852 at ba97b02c and #4851 at fbebb2f2, or the mutation lane stays red. Carry: #4852
- Note: unnamed-red: the one red feature check above was never identified; two later green runs suggest it is not steady, and do not explain it. Carry: dismissed: not reproduced on two trees holding this head
- Note: from the earlier verdict: the display unit in `scenario_offer._extract_series`, not introduced here. Carry: #4732
