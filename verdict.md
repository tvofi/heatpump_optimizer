Fix review: merge fb98d5ad1d808c306424399a9296a9a2ec639453

bus-nonce: 258270b254c3856074c8d888b72db6fe
pending-ci: gate

## Scope

Delta review, round 2: df31c7d8e383fe53bca4a95fc0b758c65394b4ca (merge verdict) .. fb98d5ad1d808c306424399a9296a9a2ec639453, four merges of main and nothing else, as the brief scopes it. No production (`custom_components/`) delta, so nothing widens.

## Evidence

- RESULT 74fdade0 tests/guard_pins.py: `git show --remerge-diff 74fdade0` shows the resolution drops only the three conflict markers and adds the actuation block's closing `}` and blank lines. The branch's R11-D3-PINS-actuation block (`_act_actuation_pins`) and main's R11-D3-PINS-inputs block (`_inp_pins`) are both whole, each defined once and each called once (lines 5884 and 5888 at head). No top-level function name is duplicated, and the file compiles. The PR's own diff of the file against its merge base is line-identical at df31c7d8 (base 69c36b44) and at the head (base e648b60a): 245 added lines and 0 removed. So no main line is lost and no branch line is lost or duplicated. ev/remerge_74fdade0_guard_pins.txt, ev/own_guard_pins_at_head.diff
- RESULT fb98d5ad tests/closures.json ledger merge: inert_reads["tests/harness_headers.py"] has 1672 entries at the head, with no duplicates, in sorted order. That equals main e648b60a's 1670 plus the branch's two additions (dev/audit/rounds/round11/D3/pins-actuation/port_probes.py and run.sh, both present in the tree at the head). The branch removed nothing. No entry from either side is missing and none is extra. Across the whole file, the PR's own change to closures.json is that one key path, with the same delta at both heads. `closure.py canonical` at the head prints "in the layout" and leaves the file byte-unchanged. ev/closures_union.txt (script ev/closures_union.py, my own instrument)
- RESULT 55245e58, 0ba20e72: these add nothing beyond the above. Outside tests/closures.json, the PR's own diff (merge base..head) has the same sorted +/- line digest (b01a662f...) and the same stat at df31c7d8 and at the head: 27 files, +743/-5. ev/checks.txt
- RESULT merge-tree: `git merge-tree --write-tree origin/main(2747609a) fb98d5ad1d808c306424399a9296a9a2ec639453` exits 0, no conflict.
- The roles directory is current: `git diff $(merge-base)...origin/main -- dev/governance/roles/` is empty.
- CI: `merge_train.py classify fb98d5ad1d808c306424399a9296a9a2ec639453 --pr 4041` printed `WAIT fb98d5ad1d808c306424399a9296a9a2ec639453 pending: gate red: none` (exit 3) on every poll for over 30 minutes. That is why the pending-ci line is above. owed-reds set: tests / mutation, tests / typing, validate / validate-hacs (tail as printed). None is red.
- I did not re-run the mutation proof or the harnesses. They were reviewed at df31c7d8, and the PR's own diff is unchanged.
