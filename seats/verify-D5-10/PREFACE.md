Tree: $HOME/audit-r13-baseline; its code equals commit 9b111749 (22 of 18758 files differ, those shown being audit evidence). The export also holds macOS `._*.py` files that stop tests/features_model.py and tests/features.py with a UnicodeDecodeError, so test runs were taken in clean clones of the commit.
Method for D5-s10-06 to -51: the 326 units were read one by one against the code. Read-only helpers fetched the code lines; the verifier decided every unit a helper doubted, and the helper's answer was not taken where the code said otherwise. Counts do not move with load; the box ran at load1 1.5 to 10.

## Miss rate of the seat's ledgers (30 `true` rows each, seed 13; sample_ledgers.py)

- ledger_m3.tsv: 1 of 30 false (3 %). Lead: tests/features_model.py#0ff5c7471d, line 11547, "one 2.1 h after a two-hour sample is [folded]": the sample 2.1 h earlier (4.5 h) is a half-hour one; the folded sample is the two-hour one.
- ledger_m4.tsv: 2 of 30 false (7 %). Leads: tools/policy/check-wave-script.mjs#65750be3b6, line 637, "the 'deadbeef' null control below": it stands above, at line 590, and the later matches are an unrelated 'deadbeefcafe'; tests/gate_lock.py#4c8703449f, line 1702, "origin/main's copy ..., where the ordering arms fail because the base lease ignores ... priority": the baseline is main's own commit and its lease reads the priority.
- The other 57 rows: no contradiction found. Commit hashes and issue numbers they cite were not resolved.
