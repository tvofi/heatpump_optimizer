Fix review: merge d8512edaa3f76a0deb2d0f4517448ffc1d2e64c0

Delta review of `git diff 19c40b7126 d8512edaa3` (three commits, 15 files) after the merge verdict on 19c40b7126. The harnesses are this reviewer's own: `harnesses/mut.py` (run with REPO set to a checkout; one fresh export, one replaced line and one script per case) and `harnesses/sites.py`. Output is in `numbers/`. "Merged" is the head merged with main 2c64fe34c4503cd03de6a694d60c81cb6c48ed44, which has no conflict.

## 1. Production unchanged

`git rev-parse 19c40b7126:custom_components d8512edaa3:custom_components` prints the same tree twice, 3c57617b82bc7ccd2cc16e9ea0238ebd9f159b2f.

## 2. The boundary checks

`mut.py`; unmutated, `features_inputs` passes all 406 at the head and all 403 at 19c40b7126.

| one-line mutant | at 19c40b7126 | at the head | new checks red |
|---|---|---|---|
| `plausible_kw`, `<=` to `<` | survives | red, 1 | the power-ceiling check only |
| `read_flow_kg_s`, upper `<=` to `<` | survives | red, 2 | the flow check, both meters |
| `read_flow_kg_s`, lower `<=` to `<` | red, 4 | red, 6 | the flow check, both meters |
| flow guard off | not run | red, 3 | none |
| power guard off | not run | red, 5 | none |
| `min_kg_s` comparison, `<` to `<=` (unrelated) | not run | red, 1 | none |

Each new check goes red only on the bound it names. The unrelated mutants are caught by older checks.

## 3. The ledger

- Removed, 6 rows: the line each names occurs 0 times in its file at the head (`sites.py`). The table at 19c40b7126 refuses exactly these six as naming no site.
- Added, 10 rows: each names a line present at the head. The sample rule was all of them, so all 10 were driven against their recorded killer, both sites of the row that has two. All are red, and the three killer scripts pass unmutated (`features_inputs` 406, `guard_pins` 1198, `features_actuation` 741).
- `mutation_table.py --scope changed --base 9fdad610b6dde673db474719a0c1ba8b0383131c --max 0`: rc 0, 0 unpinned. The same command on 19c40b7126: rc 1. Merged, with `--base origin/main`: rc 0, 0 unpinned.

## 4. The body

True at the new head where read. Checked here: the head SHA; 406 checks; the table command and its result; the class enumeration grep; that ab997709dd is not an ancestor; that the stale pins it names under Red checks were refused at 19c40b7126; no budget, golden, claim, version or closure file touched. Taken from the earlier review and not re-run: the closed-loop figures, the other suites' counts and the architecture score, all on the same production tree. `policy_lint.mjs --pr-body`: 0 errors. It skipped the red history, which is UNCHECKED here.

Merged: `features_inputs` (406), `guard_pins` (1206) and `structure.py` pass.

The earlier review's findings stay settled: no production line moved and its four notes are unaffected.

Not run: the scoped gate, the full mutation table, `prepr.sh`, the browser suite and CI.

## Notes

- Note: instrument: `--max 0` checks the ledger against the source but drives no mutant ("empty pool"), so its pass does not show that a pin kills. The ten runs in section 3 do. Carry: dismissed: documented tool behaviour, covered by the runs here
- Note: ledger reasons: for three rows the recorded failure count is one above the FAIL lines counted here (`power-boolop` 8 and 7, `power-return-del` 1 and 0, `target-guard-off` 2 and 1). The tool adds one when stderr holds a traceback; the first two runs crash with one, and the third log holds logged ones, though its streams were not separated here. Carry: dismissed: counting rule, every row is killed
