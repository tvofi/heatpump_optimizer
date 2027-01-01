# State of the #5064 hotfix, shape B

Base: `622f26324e` on `handoff-wip/r13-hotfix-setpoint-climb` (main `080843615d` merged). This branch is that commit plus uncommitted work and is not for review or merge.

## Decided

- The hold applies only where the heating start hysteresis is read or given (`space_hysteresis_entity`); unread, every write is main's. Approved by tvofi on 2027-01-01.
- The 2-minute condition on the power entity's `last_reported` stays for the read case. No step condition.
- Take out every clause that changes no row: the day after a stop with `low_stop` and its stored field, the 8 minutes, the 0.3 kW raise limit.
- First a table to the coordinator and the reviewer; commit on the handoff branch only on the coordinator's word.

## Done

- `coarse_gap_k` returns 0 unread; the age condition in `_on_step`; `tests/structure.py` at 16653, its budget.
- On `622f26324e`: `tests/features_actuation.py` in full, 761 checks green; architecture score dS +0.0000 NULL; the 32 new mutants all killed in a run of the #5064 section only, none pinned in the ledger.
- `probe/pre-t-hotfix-r13-setpoint-climb` holds BODY, TITLE and RESULT for `622f26324e`. They describe the older rule.

## Running on hpo-burst

All in `/srv/ci/wt/fix-setpoint`, started by `ab.sh`; rows in `logs/r_<tree>.jsonl`, copied here to `wip-harness/rows/`.

- `b`: merge base. `h`: the work tree, shape B with all clauses.
- `m1`: without the day after a stop. `m2`: without the 8 minutes. `m3`: without the raise limit.
- `rows.py <tree> <out> <procs> full|read` runs the rows; temp files in `/srv/ci/tmp`.

## Next

1. Table: reporting house with 1.5, 2, 3 and 5 K read; #3380 read at all steps; the 216 cells, unread equal to main cell for cell; which clauses change a row.
2. Remove the dead clauses; rewrite the #5064 checks in `tests/features_actuation.py`, which still expect a hold with the hysteresis unread.
3. `docs/configuration.md`: a number helper with the pump's value serves as the hysteresis entity, and what it does; the function is on by default and acts only at Control. The set-point strings in seven language files still say "or 1 K".
4. Structure, full `features_actuation.py`, pins (`tests/mutation_table.py --scope changed --pin-killed`), one commit on `622f26324e`; merge main when #5540 is on it; new BODY and RESULT.
