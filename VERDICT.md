Fix review: merge ba97b02c870c43faed4157113d0d4d571c276afa

bus-nonce: 73390488309c2f5a3ee1afddec627ccf
pending-ci: gate

Delta review of fa69ae2fb1992634530fb69c4fd98d22a882fb55..ba97b02c870c43faed4157113d0d4d571c276afa, after the merge verdict at fa69ae2f. The head is live on the pull request.

## Does production code change

No. `git diff fa69ae2f ba97b02c -- custom_components` is empty. The delta is one new check in `tests/config_flow_steps.py`, one in `tests/features_model.py`, and 23 added rows under `tests/mutation_ledger/killed_by/`. No row, check or budget is removed or changed.

## Are the pins real

Six mutants of this reviewer's choosing, each applied alone and driven by the check block its row's script holds (`ev/spot.txt`, `ev/slices.py`). Unmutated, the three blocks pass. All six are killed, each by a named check:

| site | mutant | killed in |
|---|---|---|
| `thermal_model.py:1458` `fully_metered` | RETURN_DEL | `features.py`, 2 checks |
| `thermal_model.py:1640` `levels_clamped` | RETURN_DEL | `features.py`, 2 checks |
| `thermal_model.py:1503` `probe_install` | BOOLOP | `features_model.py`, the new check |
| `thermal_model.py:1702` `heat_loss_basis` | BOOLOP | `features_model.py` |
| `thermal_model.py:1388` `metered_heat_basis` | BOOLOP | `features_model.py` |
| `thermal_model.py:1231` `dhw_windows_save_updates` | GUARD_OFF | `config_flow_steps.py`, the new check |

Both new checks drive the shipped functions and hold rows that answer each way. The other 17 rows were read, not driven.

## Are the merges automatic

- The delta holds one merge, c6e64a89cf39, of the pull request's own pin commit. It equals git's automatic merge.
- Main is not merged in this delta. A trial merge with main is clean: `tests/features.py` has 106190 lines and the frozen budget records 106190, and the line of each of the 23 rows is still in the merged tree (`ev/merge_main.txt`).

## Cloud tests

- The combined test on da7d20be5edd (it holds fa69ae2f, not this head; the difference is the two new checks and 23 mutation rows, which it did not run) reads **FAIL** on one check: `tests/stress.py`, the whole-sweep ratio, 70.89x and 71.10x against a budget of 68.54x. Its other parts pass (`ev/cloud_result.txt`). `ciproxy/work-count-w1b` reads the same solver work as main in 54 of 54 scenarios; its timing resolves only about 15 %. As relayed by the coordinator: wave 1's product group may land before the speed results, minor regressions go to a follow-up pull request (tvofi, 2026-12-23). The budget check itself stays red on that tree. On the later combined tree a19c1343, which also holds fa69ae2f, `tests/stress.py` passes at 66.16x (`ciproxy/batch-r12-w2b-a19c1343-a`, 5193ff5d).
- Closures pass on da7d20be5edd: a full derive of 45 scripts, `closure.py check` rc 0, `no-copies` rc 0 (`ev/closures_da7d20be.txt`).
- `tests/features.py` passes with this head's content: 6487 checks, rc 0, on da7d20be5edd plus this repair's delta (tree 084aaecc6878, `ciproxy/pre-4852-features`). That record calls itself FAIL only because its setup commands' return codes were not captured; the tree matched.

## This head's content in the cloud, tree 084aaecc6878

`ciproxy/pre-4852-rest`, 6d620bcb, PASS: six scripts, each rc 0 (`ev/cloud_rest.txt`). The tree is da7d20be5edd plus this repair's delta.

- `tests/config_flow_steps.py` and `tests/features_model.py`, which hold the two new checks.
- `tests/entities.py`. Its log has 58 lines that begin with FAIL. This reviewer checked what they are: all carry the labels of `tests/nightly_ha.py`'s own checks, printed by that module's separate recorder while `tests/entities.py` feeds it planted bad data. A failed check of `tests/entities.py` itself is counted and makes the script return 1.
- `tests/structure.py`, `tests/class_ratchet.py`.
- `tests/mutation_table.py` against ed93672c: 0 survivors of 8 evaluated. On this head merged with main d92805c8 (tree 025de8c64824) the coordinator's run counts 632 unpinned sites against 632 on main, so this pull request adds none.

The same scripts were also run on a macOS arm64 host (`ev/static_checks.txt`). Two checks fail there and pass in the cloud, both for the host's reason:

- `tests/features_model.py`: a strict xfail of `tests/physics_metamorphic.py`, "flat-price 1z valved (carnot=True)", does not reproduce. This reviewer ran that one solve on that host at the merge base, without this pull request, and at this head: the results are equal to the last bit (`ev/oracle_control.txt`).
- `tests/entities.py`: the recarry-chain check. `tools/pr/app_approve.sh` line 537 does not parse under macOS's bash 3.2 and does under bash 5 (`ev/bash_parse.txt`). That run was stopped before its end.

GitHub's one concluded red at this head is `gate`: it ran while run 51413120549 was still being judged and names no other fault. The head merges with main a1bc021e without conflict; no run has tested that exact merge.

Not run by this reviewer: any test script in full, the 17 other mutants, the full gate.

## Findings

- Note: host-dependent-xfail: the strict xfail above turns `tests/features_model.py` red on a macOS arm64 host on main's code too. It is not in this pull request's diff. Carry: dismissed: reported to the coordinator for routing
