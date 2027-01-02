# STATE: design of R13-SAFE-STOP (name: safe-stop)

Written 2027-01-02T01:45Z. **Done:** the note is on `refs/heads/design/r13-safe-stop` (`66275b9d3bdd`), with `spike/spike.patch`, `spike/rig.py` and `spike/recipes.md` beside it.

Base: hold ledger `b0f0e2cc516aad77682c63b50a2ef86ff537d372`, main `33fe6194ce6a`. Measured at `01e5fb170141`; repeated at the base with the same result: the null control, the crash day, the late orders, the person's own off, the late reading at a switch-on.

Run the rig in a worktree of that base with the patch applied: `PYTHONPATH=tests:tests/hastub python rig.py <part>`; parts: steady, crash, lend, one, late, own_off, hung, cut, restart, left, tank, kinds, null, flip.

For whoever goes on (F1 to F8 are the live review's findings):
1. In the prototype `off_again` asks whether the last order that LANDED was our on. An on that raised leaves `Hold.written` empty, so the off still goes out after it (second half of F7). Note the order before the call, and renew nothing while `supply_owed`.
2. Ages are taken with `now - sent` in `power_switch.py`, four places: change them to `drift.utc_elapsed_seconds` (F3).
3. The lend has no time limit and is repeated at every try of a refused off (F2, F4).
4. `renew` does not ask for Off or a pause (F8). `TIMED` is not run at an orderly stop (F1).
5. The time of the last off is kept in memory only.
6. Structure budgets, prototype: `class_excess_loc` 13922 over 13921, `dead_top_level_symbols` 1 over 0, `functions_cc_over_15` 24 over 23; `module_excess_loc` 16560 under 16597. The base holds all rows.
7. The note quotes the ledger's warning loosely. Its text is "The last run ended without switching %s back on; the first plan decides on it now" (`off_restore.py`).
