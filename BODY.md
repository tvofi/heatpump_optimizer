Lands the mutpin drain's two pins for `custom_components/heatpump_optimizer/prefill_offer.py` (R11-MUTPIN-prefill-offer; drain at `seats/prefill_offer` of f7f4be83ece7f6f7c5bf3033d3219a59f88218d6, box head 004f30d3f5), re-keyed against this tree by `mutation_table.apply_drained`. Ledger-only diff: no production or test code changes, so no D12 combination matrix is reachable (null control: production tree byte-identical, `git diff --stat $(git merge-base origin/main HEAD)...HEAD -- custom_components/ www/` prints nothing).

Kill rate for the module: 2 killed / 2 sites in scope (100% classified); equivalent 0; gap 0. Re-measured at the merge base f6ac703681: both drained anchors were still unpinned and on the same lines (84, 101), none pinned by another PR, none moved; the survivor register held 0 rows for this module and the drain left 0 survivors.

## Head

a01842e911afbe2b7af8c3a21b3dc2ee2689a2ea (code head; origin/main at f6ac703681eb68fc7d03ea01a0b4e97d13dccf40, 2026-12-06T02:11Z).

## Mutation proof

`PYTHONPATH=tests/hastub python3 tools/audit/seat/mutant_run.py --spec <spec> --cmd 'python3 tests/config_flow_steps.py'`, spec: `qualifies_RETURN_DEL` (`    return tabled > 0 or fallback_roles(resolution) >= minimum` -> `    pass`), `offered_GUARD_OFF` (`        if qualifies(resolution, minimum):` -> `        if False:`):

    SURVIVED NULL
    KILLED qualifies_RETURN_DEL
    KILLED offered_GUARD_OFF

Each kill fails for the behaviour the pin claims (the wizard's pre-fill offer), read off `tests/config_flow_steps.py` under each mutant by hand:
- `offered GUARD_OFF 7bbf3a7d`: 1 of 765 FAIL, "with the switch on the wizard offers the pre-fill, asking which device to read".
- `qualifies RETURN_DEL 26f86aef`: 3 FAIL, the same check plus "the offered device's entities are suggested, with the disclaimer naming the source" and "the offered page presents the same keys the options flow does for that device".

No test is added, so no pinned test can pass with a fix reverted; the pins are ledger rows recorded against existing checks.

## Null control

Unmutated tree: the spec run's `SURVIVED NULL` (`tests/config_flow_steps.py` green on the unedited head). Unmutated main: the drain's own baseline, `tests/config_flow_steps.py` rc=0 failed=0, and its NULL_COMMENT at prefill_offer.py:54 surviving every driver (drain.log).

## Figures

- prefill_offer.py unpinned sites, before (merge base f6ac703681) 2, after (head) 0: `python3 tests/mutation_table.py --list RETURN_DEL` and `python3 tests/mutation_table.py --list GUARD_OFF`, read per line `custom_components/heatpump_optimizer/prefill_offer.py`: at the base `UNPINNED ...:84 RETURN_DEL` and `UNPINNED ...:101 GUARD_OFF`; at the head both read `pinned`. Totals the same commands print: RETURN_DEL 109 -> 108 unpinned, GUARD_OFF 302 -> 301 unpinned. Null control: every other prefill_offer.py site (line 103 RETURN_DEL and the CMP_BOUND row) reads `pinned` at both ends.
- module sites 5, unpinned 0 at the head: `mutation_table.unpinned_sites(mutation_table.load_budgets(), mutation_table.inventory([prefill_offer.py]))`, run from `tests/`; the same call at the base prints 2.
- scope: `python3 tests/closure.py select --diff $(git merge-base origin/main HEAD)` prints `MODE: SCOPED -- 1 script(s) run`, `tests/entities.py`, run green on the head.
- `python3 tests/structure.py`: STRUCTURE RATCHET PASSED.

## Red checks

none

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
