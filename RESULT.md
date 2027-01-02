Fix done: a7838d05138e012526f7f80f4865cf921c6f77d2

Group R13-SEAM-HOLD-LEDGER, on refs/heads/handoff-wip/r13-hold-ledger: two commits on handoff-wip/r13-write-door-wip at 8f403f0679. The second is coordinator.py alone. The first does not run without it. Title and body: TITLE.txt, BODY.md.

## Findings
All nine are met: #5238 to #5246. No budget is raised; two fall. No claim file is touched.

## Run at the frozen head
- The finders' harnesses h1, h2, h4, h6, h7, h8, h10, f71, f74, f75, f76: figures in the body. f71 and f76 run through a wrapper, since they import two names that are gone.
- The null control against the base at 8f403f0679: 0 of 1296 houses moved, 1296 with one restore lost.
- tests/entities.py, doc_claims.py, finite_boundary.py, features_surface.py, class_ratchet.py, stress.py (alone): green.
- mutation_table.py --scope changed --max 0 against the base: passed, empty pool.
- prepr.sh, scoped, code and closure steps skipped as ordered: rc=0.
- archscore against the base: dS +0.0056.

## Not run at the frozen head
- The scoped gate (GATE_SCOPE=auto) ran once in full, at 3134eacbff, with the pins beside it. Four scripts were red: features_surface.py and harness_headers.py for real reasons, both repaired; structure.py for a row recorded since; stress.py for load, green alone at the head. There is no second whole run.
- features.py, harness_headers.py, structure.py and guard_pins.py were green on the last product change. After it came one test's order and pins only.
- features_actuation.py was green as the baseline of the last pin run, whose tree lacks only those pins.
- features_model.py and features_dhw.py were green one to three commits before the last product change. features_plan.py, features_inputs.py, features_cycle.py, edge.py, backtest.py, optimality.py, card.mjs and the rest were green in the gate run only.

## To know before the merge
- handoff-wip/r13-write-door-2 (0c899cd370) conflicts with this head in circulation.py, coordinator.py, off_restore.py and tests/features_actuation.py. It was not merged: the brief names r13-write-door-wip.
- main at 15423b9ab7 merges without a conflict. The merged tree was not tested.
- tests/closures.json: hold_migration.py was added to 34 scripts, and the new harness to three, by derivation from their siblings. No run recorded them.
- dev/audit/rounds/round11/product-reads/operation.tsv, round12/product-reads/operation-symbols.json and round4/D6/claims.{json,md} changed: the first two by the new names, the claims by the new module.
- tests/hastub's entity registry entry gained the `id` Home Assistant's has.

## The six points of the roster's carry
1. A renamed entity stays on the plan's value: fixed, 18 cells of duty, exit and registry.
2. The space set-point and the circulation pump after a rename: fixed in the same matrix. The hot-water set-point changed in the options, then Off: fixed. The notice over a restart: dismissed, limit 9 of the body.
3. The compressor frequency and the night hours in cooling: not cured here. It is no hold. Carry: R13-SEAM-STEP-PASS
4. The disinfection switch and the slots' bound: limits 7 and 8 of the body. The value told twice: limit 10, refused.
5. A replaced valve, frequency or circulation pump entity never commanded: fixed; the check is red on the base.
6. A disinfection ON that raised or came late and arrived: fixed in disinfection.py. R13-SEAM-STEP-PASS changes that file too.

## Review
The live review's eleven findings are in, each with a check. It has read up to b0f0e2cc51. New since: the rename by registry id, the everyday set-point read at the hand-back, whose record a restore ends, and the disinfection claim.
