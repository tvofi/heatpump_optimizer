Fix review: merge 42da07aaf3198fab8566e80c53c9e35dcb386af9

bus-nonce: 832cb655781d6d82d2b6e27fd5824587

Round 1 (full scope, no earlier reviewed head).

## Evidence

- Scope: a record PR landing the round-11 D3L2 verify box. The three-dot diff against merge base `c037279b0b` touches 85 paths under `dev/audit/`, `dev/programme/delivery/3991.md` (one row) and `tests/closures.json` (7 `inert_reads` entries for the new harness scripts, from the `ci: re-record closures` commit). No `custom_components/`, `VERSION`, `RELEASE_NOTES.md`, golden or claim file changed.
- Copy is faithful: every one of the 85 non-`CHECK.txt` files at box ref `handoff/audit-r11-verify-D3L2` (`cc4defffb5`) has the same blob at this head, and the PR adds no other `dev/audit/` path (ev/box-compare.txt: `RESULT box_files_compared=85 differing=0`, `RESULT pr_dev_audit_files=85`).
- Figures re-derived from `REPORT.json` at the head (ev/figures.txt): 19 votes, 6 verify/medium and 13 weaken/low, over boxes D3-g46, D3-g46-h, D3-g47, D3-g47-h; baseline `92d38ecb64`, main `39c91a61a1`; `head_pin_null` rc 0 with `ALL 251 GUARD PIN CHECKS PASSED` and `ALL 123 FINITE BOUNDARY CHECKS PASSED`. `REPORT.json` and `partial.json` are the same blob (`e9559a09f7`).
- Steps 1-3 (mutation, finder's harness, null control): n/a, the diff writes no production line and makes no behavioural claim; the votes go through the round's judge.
- Step 4/5: no claim file or golden fixture moved; `VERSION`, manifest and notes heading untouched.
- Step 13: `git merge-tree --write-tree origin/main 42da07aaf3` exits 0 (`LEDGER-MERGE: resolved tests/closures.json`), ev/merge-tree.txt.
- Step 11, red checks: the range's red history is `tests / closures` (owed; answered in the body's `## Red checks` as main's no-copies collision fixed by #3989) and `tests / nightly-status` (not in the owed-reds set, ev/owed-reds.txt). The earlier `pr-contract / pr-contract` failure at this head (06:03 UTC) was the body missing that answer; it re-ran green at 06:21 UTC and is answered in the body too.
- `tests/harness_headers.py` could not run locally (no `homeassistant` module in this container); CI's gate covers it.
- Role contracts current: `git diff <merge-base>...origin/main -- dev/governance/roles/` is empty.
- CI: `merge_train.py classify 42da07aaf3 --pr 3991` exits 0: `GREEN 42da07aaf3198fab8566e80c53c9e35dcb386af9 pending: none red: none` (ev/classify.txt). The PR head read live is still `42da07aaf3`.
