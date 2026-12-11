Fix review: blocked 35a6f044384a7d880e6b287b8c6636fb0fc5df10 head-moved: measured 35a6f044384a7d880e6b287b8c6636fb0fc5df10, head is d1203b50c7d6eccd00631e7d2b34a4ec8a6e01b4

bus-nonce: 8a480c66c271ea42ac1e59680c8550a6

## Block

While CI ran, the record beat re-derived the branch on main's v10.3.1 stamp (`13ff565ec`): PR head is now d1203b50c7d6eccd00631e7d2b34a4ec8a6e01b4 (`3c6c39a76`, `d1203b50c` `ci: record delivery rows`), and `review_carry.py 35a6f04 d1203b5` prints `review_carry: FRESH-REVIEW`. The CI run at 35a6f04 was cancelled (`gate`, `governance / instrument-self-tests` cancelled 07:06Z) before classify left WAIT, so no CI verdict exists at the measured head. The new head needs its own dispatch. Everything below held at 35a6f04 and is not carried.

## Review at 35a6f04

Round 1, full scope. Record-class diff: 17 files, every one a `dev/programme/delivery/<N>.md` one-line row; no production, test, check, budget, claim or version file changes.

## Findings

- `tools/audit/seat/record_row.py:636` `GROUP_TAIL` (`[A-Z][A-Z0-9.-]*`) refuses a group tail with a lower-case letter, while `row_line` (`record_row.py:142`) writes any roster group id verbatim: at this head `--automerge-check` prints `AUTOMERGE REFUSE #4235: #4164: the row is not the API's facts` for the row `... (R11-SEAM-docs).`, whose group `R11-SEAM-docs` exists in `dev/programme/rosters/wave-r11-groups.json` and whose merge SHA and title match the API. The writer and its checker disagree, so a correct record pull request is sent to manual review; main already carries lower-case tails (#1845 `R9-EG-B5a`, #1980 `R9-RO-2b`, #2051 `R9-RCA-stamp-race`). Instrument finding, not this pull request's defect; no open issue scoped to it was found by REST search. Carry: #3394

## Evidence

- Step 1 (mutation): n/a, no production line; `vacuous_probe.py` at the head: `VACUOUS-PROBE: PASS -- 0 changed production file(s); rule A 0, B 0, C 0` (ev/vacuous_probe.txt).
- Step 2/3 (finder's harness, null control): none named; record-only diff, the body's n/a is accurate.
- Step 4 (claims): no golden or claim file in the diff (ev/diffstat.txt).
- Step 5: `VERSION`, manifest version and `RELEASE_NOTES.md` untouched.
- Step 6 (D12, class): no `custom_components/` or `www/` path; no D12 axis reached.
- Step 7: PR head read over REST is 35a6f044384a7d880e6b287b8c6636fb0fc5df10, the head measured.
- Step 8 (figures): each of the 16 rows re-derived from `GET /pulls/<N>`: merged=true, base main, merge SHA7 and title match the row for all 16 (ev/row-facts.txt); every merge SHA is an ancestor of origin/main. `python3 tests/delivery_status.py` at the head: `DELIVERY STATUS OK — 16 rowed, 0 pending, 0 overdue` (ev/delivery_status.txt). The self-row for #4235 is the generated open row (`--automerge-check` raised no refusal for it).
- Step 13: `git merge-tree --write-tree origin/main <head>` exits 0 (ev/merge_tree.txt).
- Step 14: no budget, ledger, closure or score moves.
- Step 11 (reds): `tests / nightly-status` concluded failure; it is not in `merge_train.py owed-reds`, so it is neither owed nor a block (the body answers it anyway). `gate`'s first run failed with `FAIL run(s) [48730397951] at this head are still being judged; their gate decides` — a gate read while lanes were still running; CI state is per the `merge_train.py classify` line below.
- Comms heartbeat (`seat_comms.sh`) initialised; its failure, if any, blocked nothing.
