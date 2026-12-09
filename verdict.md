Fix review: merge f84cb1d65d6a089906b3d56087160bc33290fb5c

bus-nonce: 37b46adb30d698a1f3ee0fa5472f6292

## Evidence

- Round 1 (first review of this head); scope full. Diff at `git diff $(git merge-base origin/main f84cb1d65d6a089906b3d56087160bc33290fb5c)...f84cb1d65d6a089906b3d56087160bc33290fb5c`: 13 files, all `dev/programme/delivery/<N>.md` row files (12 rows flipped open -> merged, one new row for #4204). No production, test, check or claim file; VERSION, manifest version, RELEASE_NOTES heading and tests/golden untouched.
- Every merge SHA the rows state was re-derived through REST `pulls/<N>` (merged=true, merge_commit_sha prefix) and is an ancestor of origin/main: #4136 02e8a1e, #4161 8b023e8, #4162 1f49ccb, #4169 14c9247, #4170 f2a3169, #4174 b1c63d0, #4180 436c55a, #4187 da79d96, #4188 8ce7dae, #4189 d6da72a, #4190 584a1f9, #4191 e9204b7; titles match the rows.
- Step 1 mutation proof: n/a (record-only diff, no production line); round-note probe: VACUOUS-PROBE: PASS, rule A 0, B 0, C 0 (ev/vacuous_probe.txt).
- Steps 2, 3, 6, 16: no finder's harness, null control, D12 axis or actuator path reached (no custom_components/ or www/ change).
- Figure: `python3 tests/delivery_status.py` at the head exits 0, "every merge in the window carries a row" (ev/delivery_status.txt).
- `record_row.py --automerge-check --pr 4204 --head f84cb1d65d6a089906b3d56087160bc33290fb5c`: AUTOMERGE OK (ev/automerge_check.txt).
- Step 7: PR head via REST is f84cb1d65d6a089906b3d56087160bc33290fb5c, as measured; body's Head section names it.
- Step 13: `git merge-tree --write-tree origin/main f84cb1d65d6a089906b3d56087160bc33290fb5c` exit 0; mergeable_state clean.
- Step 11: `merge_train.py classify f84cb1d65d6a089906b3d56087160bc33290fb5c --pr 4204`: GREEN pending: none red: none (rc 0, ev/classify.txt). The only red in the packet digest, `tests / nightly-status`, is outside the `merge_train.py owed-reds` set, so it is owed no answer and blocks nothing.
- review_packet refused head-ready only because its classify path calls GraphQL (HTTP 403 in this session); classify re-run directly read GREEN.
- carry_audit at the head (packet): 0 finding items.
