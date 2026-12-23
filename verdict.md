Fix review: merge 753dab77fcfb75f32709cc70974715ce3a98ce45

Round 1, full scope: no earlier verdict or probe ref exists for this pull request. Read against main ed93672c0413, which this head contains. No `custom_components/` file changes.

pending-ci: gate

## Checked at this head

- `tools/policy/check-wave-script.mjs`: 314 passed, 0 failed (`ev/check_wave_script.txt`); 16 boxes, 76 seats.
- Five hand mutants of `audit-find.js`, the ones the body lists: 5 of 5 red, each on the check the body names (`ev/mutants.txt`). Dropping the "an owner examined it" filter, main's behaviour, reddens only the carried-item check.
- `tools/audit/check_scopes.py --ref HEAD`: every dimension `ok`, 0 unclassified paths (`ev/check_scopes.txt`).
- `dev/audit/harnesses/r12_seat_capacity.py`: `over=0` here, `over=6` and exit 1 on main's scopes and driver (`ev/capacity_head.txt`, `ev/capacity_main.txt`).
- `leftUnreached`, read: an item leaves only when an owner of that step answered `examined`; one that no owner examined stays once, under its own words. Ids are looked up in the answering seat's own carry list, so equal ids in two seats do not mix.
- A lone bundle path is still accepted, and one relative path in a list refuses the run.
- `git merge-tree` against main: no conflict.

Not run: `tests/entities.py`, `tests/features.py`, `tests/stress.py`, the full gate. The statement that `tests/entities.py` refused two earlier D3 cuts was not re-measured.

## Findings

- Note: finder-cut/README.md still says, under "D11 re-cut", that `resplit.py` "now spreads M4/M5 over all three D11 seats ... with no new seat", and runbook step 0 still runs that script. This pull request replaces that cut with s3 to s7, and its new section does not say so. The step cannot undo the cut by accident: `resplit.py` exits 1 on this head's scopes (`glob tools/pr/** not in seat`), and also on main's, because its D5 moves have landed. One sentence in the new section, that step 0 and the D11 paragraph are superseded, would settle it. Carry: dismissed: paperwork, the stale step refuses instead of writing.
- Note: a seat that owns a shared step but not the item's cell must still answer that item, and an overdue item it leaves is refused in that seat. The body discloses this, and no step of `rotation.json` declares `rotate`, so it cannot fire today. Carry: dismissed: unreached and disclosed.
