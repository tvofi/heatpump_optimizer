Mutation test debt for `custom_components/heatpump_optimizer/config_flow.py` (group R11-MUTPIN-config-flow, owner order "Start 1-3", 2026-12-05). The mutpin box b08 drain (`handoff/mutpin-b08` dd2bb8eb, 47 sites at 004f30d3f5) was killed at the session limit with nothing recorded; this re-measures at the fix's own merge base and classifies every site.

Kill rate: **34 of 35 sites killed and pinned** under `killed_by`, **0 equivalent, 0 gap**; the 35th site (`HeatPumpOptimizerOptionsFlow BOOLOP 3b6ebe92`, the `_ENTITIES_PUMP_KEYS` filter) is removed with the unused view it sat in. Of the 34: 16 were already killed by `tests/config_flow_steps.py` and only lacked their ledger row; 18 needed a new check, now in `helper_boundaries()`. The 12 sites between b08's 47 and this base's 35 were pinned or moved by other merges before a5dbe3d3a0 and are out of scope.

`_ENTITIES_PUMP_KEYS` was read only by `tests/entities.py`'s "can be cleared again once set" check, which tested membership in that view rather than the clearing itself: `_clear_absent` clears a slot from the registry rows, so the check now calls `_clear_absent({}, "entities_pump", {key: stored})` and requires `None`, and the view is deleted. Alternatives considered: pinning the view's contents in `config_flow_steps.py` re-implements its comprehension (pins nothing, `tests/README.md`); a `gap` triage would keep dead code and a check that cannot fail on an over-wide view.

D12 combination matrix: the only production change deletes a class attribute no production code reads, so it reaches no D12 axis (buffer, secondary heat, mixing valve, DHW, control surface, optional sensors, emitters, zones, cooling). Null control: the goldens are unchanged against the merge base under `GOLDEN_MODE=drift` (below).

Carry 0 (gap rows carry `owner` and `due`, moved from R11-MUTATION-SURVIVOR-ROUTING): this diff writes no `survivor_triage` row, so no gap row exists to route; its control `python3 tests/mutation_table.py --routing` exits 0 at the head (0 unrouted, 0 gap unowned, 0 gap past due).

## Head

d32672569de10fcf93004712f22a4fd017aead2d, merge base a5dbe3d3a034ea81adbedcbfd967bed407465dd1 (origin/main's tip when measured, 2026-12-10 UTC). `tests/config_flow_steps.py`, `tests/entities.py` and the spec proofs ran at the parent commits, whose trees differ from this head only in `tests/structure_budgets.json` and the ledger rows.

## Mutation proof

`tools/audit/seat/mutant_run.py --spec <18 survivor sites> --cmd 'python3 tests/config_flow_steps.py'` at the head prints `SURVIVED NULL` and `KILLED` for each of the 18 mutants: 563 RETURN_DEL, 826 BOOLOP, 826 GUARD_OFF, 836 CMP_BOUND, 838 CMP_BOUND, 911 GUARD_OFF, 1106 GUARD_OFF, 1369 GUARD_OFF, 2196 CMP_BOUND (both sites), 2350 BOOLOP, 2609 BOOLOP, 2614 BOOLOP, 2619 RETURN_DEL, 3331 GUARD_OFF, 3333 RETURN_DEL, 3901 GUARD_OFF, 3903 GUARD_OFF (line numbers at the base). The same spec at the base prints `SURVIVED NULL` and `SURVIVED` for all 18: each new check is red on its mutant and was absent before.

The 16 pre-existing kills: `python3 tests/mutation_table.py --anchor '<anchor>' --scripts tests/config_flow_steps.py` at the base printed `killed by tests/config_flow_steps.py` for each, beside the comment-only null control (`config_flow.py:292 NULL_COMMENT`) surviving.

Two survivors were not equivalent although they looked it: 836/838 CMP_BOUND (`<` to `<=`) assign an equal float to the bound, which `_on_grid` then returns as `0.0` for a declared `0` once the other bound widens; the golden fingerprint records selector config verbatim, so the check compares `repr` of the untouched bound. 826 GUARD_OFF on an unbounded field converts every stored value, and `float(10**400)` raises `OverflowError`; the check feeds that value. The bounded arm converts the same way, which a NumberSelector makes unreachable: it coerces every saved value to a float, and `float(10**400)` is refused at the form.

## Null control

At the head, unmutated: `tests/config_flow_steps.py` passes all its checks, `tests/entities.py` passes, `tests/doc_claims.py` passes, `tests/structure.py` is green after recording the two rows the deletion lowered. Each spec run's automatic NULL mutant survived at both ends.

## Figures

- config_flow.py unpinned sites, base 35 -> head 0: `python3 -c` over `mutation_table.unpinned_sites(load_budgets(), inventory())` filtered to `file == custom_components/heatpump_optimizer/config_flow.py`, run in a checkout of each end.
- package unpinned sites, base 551 -> head 516: `python3 tests/mutation_table.py --pin-killed --base origin/main` (its header line).
- class_excess_loc 16985 -> 16980 and module_excess_loc 21559 -> 21554: `python3 tests/structure.py`.
- Architecture score dS +0.0000: `python3 tools/audit/archscore/score.py --diff a5dbe3d3a034ea81adbedcbfd967bed407465dd1`.
- Golden drift, 56 scenarios, none unclaimed, none stale: `GOLDEN_MODE=drift GOLDEN_REF=a5dbe3d3a034ea81adbedcbfd967bed407465dd1 python3 tests/golden.py`.
- Kernels, red on none of SkylakeX Haswell Sandybridge Nehalem: `bash tools/audit/seat/cloud-setup.sh --kernels python3 tests/config_flow_steps.py`.

## Red checks

none

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`.
