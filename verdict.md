Fix review: merge aa6e19261f95ee93ab3d95f2fa0478ac3c0bd2d7

bus-nonce: 57b0d43251bfaaba22757cfeb684fe16

## Summary

Round 1 (first review, full scope). PR #4150 (R11-MUTPIN-ledger) adds three `killed_by` pins for `custom_components/heatpump_optimizer/ledger.py` and one delivery line. It changes no production code. Each pin names a mutant that an existing `tests/features.py` check kills, and kills for the reason the body gives.

## Evidence

- RESULT mutation-proof: I re-ran the `# --- #23 + ledger arithmetic` block of `tests/features.py` with `tools/audit/seat/features_block.py` at the head, once unmutated and once per mutant, applied by hand to the pinned `old` line (ev/mutation-proof.txt). Unmutated (null): `ALL 14 FEATURES BLOCK PASSED`, rc=0. CMP_BOUND ledger.py:285 (`>= 1` -> `> 1`): `4 of 14 FEATURES BLOCK FAILED`, the four #1518 checks with `months kept: ['2025-06', '2025-07']`. RETURN_DEL ledger.py:437: `TypeError: unsupported operand type(s) for -: 'NoneType' and 'float'`, rc=1. GUARD_OFF ledger.py:582 (`if False:`): `8 of 14 FEATURES BLOCK FAILED`, `months kept: []`. All three are KILLED and match the body's per-mutant failures. I ran the block, not the whole of `tests/features.py`, whose recorded runtime is 2235 s. The pinned checks sit inside that block.
- RESULT vacuous-probe: `VACUOUS-PROBE: PASS -- 0 changed production file(s); rule A 0, B 0, C 0` (ev/vacuous-probe.txt). There is no production fix, so the check that no pinned test passes with the fix reverted does not apply.
- RESULT figures, re-derived at base 0718b3c629 and at head (ev/figures.txt). Unpinned ledger.py sites from `mutation_table.py --list`: CMP_BOUND 1 -> 0 (16 sites), GUARD_OFF 1 -> 0 (40), RETURN_DEL 1 -> 0 (22), BOOLOP/CLAMP_DROP/CONST 0 -> 0 (8/6/6), RAISE_DEL 0 sites. That is 98 sites, as the body states. `mutation_survivors.json` has 0 ledger.py rows at both ends, and `survivor_triage/ledger.py` holds 4 at both ends. All match.
- RESULT scope and structure: `MODE: SCOPED -- 1 script(s) run, 39 scoped out.` and `STRUCTURE RATCHET PASSED` (ev/scope-structure.txt). The diff touches 4 files and none of `VERSION`, the manifest or the RELEASE_NOTES heading. There are no golden or claim-file moves.
- RESULT merge: `git merge-tree --write-tree origin/main aa6e1926` exits 0, so it merges cleanly.
- RESULT CI: `GREEN aa6e19261f95ee93ab3d95f2fa0478ac3c0bd2d7 pending: none red: none` (ev/classify.txt). `tests / nightly-status` is red in the check list, but it is not in the `merge_train.py owed-reds` set, so it is neither answered nor a block. `tests / mutation` is green.
- RESULT D12: n/a. No `custom_components/` or `www/` line changes, so no axis is reached.
- RESULT class: the population is the base's UNPINNED ledger.py rows over every listed operator, and the head reads 0 for every operator. The class is closed.
- RESULT harness: the finder's harness here is the mutation table's `--list` inventory, which I ran at both ends. No separate finder harness is named.
- review_packet refused `head-ready` because classify was unreadable through GraphQL from this host. I read classify directly over REST, and it printed GREEN.

## Findings

none
