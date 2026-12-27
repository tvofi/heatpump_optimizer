Fix review: merge 65dbe3ac52ab73b93115bfbbeb7ae0b1a3df5ef0

Delta review of Tools Batch 4 (`refs/heads/handoff/r12-batch-tools-4` at `65dbe3ac52ab73b93115bfbbeb7ae0b1a3df5ef0`, body `25a01bcefc5f1bcee0eafd5bdeb5127154fbdeac`).

Included members (all carrying `Fix review: merge`):
- `r12-owner-round-playbook` (`75e91b6f67500465dd91a42e51df902e45547f5c`, verdict `cae8cb27774c`)
- `r12-owner-stateless-docs` (`a3524eab85c2df956307d90e275df9ecd1d0ac08`, verdict `41e9936ce784`)
- `r12-class-close-gov-p1` (`da9e22602b7c3ec6e6cbeb985b506d733ada5b56`, verdict `049b3c2cdc44`)

## Verification

1. Ancestors and scope:
   - All 3 member SHAs are ancestors of `65dbe3ac52ab73b93115bfbbeb7ae0b1a3df5ef0`.
   - Zero `custom_components/`, `VERSION`, `manifest.json`, `RELEASE_NOTES.md`, or `*_budgets.json` files touched in `df1b732a1bc4...65dbe3ac52ab`.
   - All 29 non-`dev/audit/README.md` files match their respective member commit byte-for-byte.
2. Conflict resolution (`dev/audit/README.md`):
   - Preserves `r12-owner-round-playbook` stateless `## Running a round: the playbook` and `## Round start` sections while dropping retired `standing-roster.md` from phase 5 contract per `r12-class-close-gov-p1`.
   - Zero dropped changes or merge corruption.
3. Checks:
   - `node tools/policy/policy_lint.mjs`: exit 0 (`TOTAL: 0 error(s) across 58 policy file(s)`, `FIXTURE ok`).
   - `node tools/policy/policy_lint.mjs --budgets`: exit 0.
   - `node tools/policy/brief_lint.mjs`: exit 0 (`PLAYBOOK ok`, `REPIN ok`, `CONTROL ok`, `LEGACY-CONTROL ok`, `LEGACY-LISTED-CLEAN ok`, `TREEREV ok`).
   - `node tools/policy/rules_sync.mjs --check`: exit 0 (`RULES-SYNC ok`).
   - `python3 tests/structure.py`: exit 0 (`STRUCTURE RATCHET PASSED`, `115 counting rules hold`).
   - `python3 -I tools/audit/seat/ref_privacy.py --check`: exit 0 (`0 refused`).
   - `python3 -I tools/audit/seat/tmp_paths.py --check`: exit 0 (`0 refused`).
   - `git merge-tree --write-tree origin/main HEAD`: exit 0 (`e89191c66649e84c73ef67f2ddb0f3aec3bbe4c6`, clean merge).
