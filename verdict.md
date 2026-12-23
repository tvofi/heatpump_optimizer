Fix review: merge 604d2b937e0ba9a22510cbeb3bc7c207fe8c8a0e

Round 2 of #4848, a delta review: `git diff c8d0f600 604d2b93` and the findings of the block at c8d0f60023de853937b3fe07c6da70c29bc6edd6 (`probe/rev-4848-2358b4b2`). All of them are resolved.

pending-ci: gate. The CI runs at this head were in `prelude` when I read them.

## Prior findings

1. Resolved: a triaged operator hid the line's other survivor. The triaged set is keyed by file, line and operator. Probe P1 with only CMP_BOUND triaged: 0 active before, now 1 active, `GUARD_OFF`. `survivor_list.py`, whose grammar the router imports, had the same defect and is repaired with a row of its own. Carry: dismissed: resolved at this head
2. Resolved: the producers' own stdout was refused. The captured CI output `ev/real_table_stdout.txt` now exits 0 with 0 briefs, and the header, verdict and `SKIP` lines are read. A run that reached no verdict and a spec-mode `SURVIVED <name>` stay refused with exit 2. The self-test renders the producers' own `print` lines instead of a hand-written log. Carry: dismissed: resolved at this head
3. Resolved: a ledger-equivalent site was kept when `mutant_run.py --diff` printed it. It now counts as `equivalent`, and the brief shows the source line beside the mutated one. Carry: dismissed: resolved at this head
4. Resolved: a stale line record was kept. `GUARD_OFF` on a line without such a site now counts as `stale`. Carry: dismissed: resolved at this head
5. Resolved: the 157 unpinned lines. The body lists 15 left, all `CONST_SWAP`, with a reason for each; I read the reasons and agree. I did not repeat that run of 252 mutants. Carry: dismissed: resolved at this head

## Evidence

- RESULT the earlier reviewer's `producer_probe.py`, unmodified: P1, P2, P3 and P5 as above; both P4 arms still print 1 active (`ev/producer_probe.txt`). The body explains this: the probe's fixture writes an absolute path into the ledger anchor, and anchors are relative to the repository. With that one line of the fixture corrected, both P4 arms print 0 active and `equivalent` 1 (`ev/producer_probe_root.txt`). I checked the explanation by making the change myself.
- RESULT real input the self-test does not hold: the 157 `SURVIVED` lines of the last review's `--diff` run, routed against the tree they were drawn from: exit 0, 157 active, none stale, none malformed (`ev/real_diff_routed.txt`).
- RESULT mutants: 9 of my own on the repaired lines, 9 killed; the null edit passes (`ev/reviewer_mutants.txt`). They cover the operator key, the accepted verdict line, the mutated text, the stale rule, `--repo-root`, the unmeasured count, `PIN NOT REPRODUCED`, an accept-everything pattern and the edit match.
- RESULT self-tests: mutant_router 50 checks, survivor_list 21, 0 failed in both. `selftest_wiring.py --check`: 175 wired, 0 unwired, 0 index gaps. `tests/mutation_survivors.json` routes to 148/457 over 40 modules, as the body says.
- RESULT `selftest_scope.py --self-test`: 173 checks, 0 failed on this machine, against the body's 185. I did not look for the difference; the body's figure is from Linux.
- RESULT `git merge-tree --write-tree` against main ed93672c0413: exit 0, with `tests/closures.json` resolved by the ledger driver.
- `VERSION`, the notes, goldens and `custom_components/` are untouched.
- Not run: `tests/entities.py`, `tests/doc_claims.py`, `tests/harness_headers.py`, `tests/structure.py`, the gate.

The diff changes `.github/workflows/governance.yml`, which is code-owned, so tvofi's approving review is owed.
