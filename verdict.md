Fix review: merge 5c977e21b367d329938e1f0bdc8108fb65a5c280

bus-nonce: 64d8f6ab4ef569ac4002f3ef09d9e1b7
pending-ci: gate

Another review seat's verdict, `probe/pre-4896-880f9721`, carried to this head. Everything below the line is that seat's text, unchanged but for a `Carry:` ending on the three items under "Carry destinations", which the poster requires; "this head" there means 880f9721.

The signer checked only this:

- Two merges and nothing else lie between: 2e053924 has the tree of 880f9721, and 5c977e21 merges main d46b45d3 exactly as git and the merge driver do. `review_carry.py` prints CARRY.
- All seven files of the pull request carry the same changed lines before and after.
- Main moved files the seat plan counts, so `r12_seat_capacity.py` was run again: `over=0`. `check_scopes.py` did not finish within 60 s here, so it is not a pass.
- `tests/entities.py` and `check-wave-script.mjs` were not run again.
- The signer wrote the body's "Red checks" section, and none of the code.

---

Round 2, delta. The previous verdict is `merge 753dab77fcfb75f32709cc70974715ce3a98ce45` (refs/heads/probe/pre-4896-753dab77-local). This head is one commit on top of it: a merge of main 957fc661c1da.

## The delta

- `review_carry.py 753dab77 880f9721` prints `CARRY` (`ev/review_carry.txt`).
- `git show --remerge-diff`: no hand-resolved hunk. Six of the pull request's seven files are byte-identical to the reviewed head. The seventh, `tests/closures.json`, is the only file both sides changed, and its merge driver resolved it.
- `tests/closures.json`, checked with a three-way comparison of my own (`ev/closures_merge.py`, not the driver): every list is the set merge of both parents, with no duplicate, and every other value is the side that moved. The pull request adds one path, `dev/audit/harnesses/r12_seat_capacity.py`, to two lists and removes none.
- Budgets: no `*budgets*.json` differs from main 957fc661c1da, so none is raised over both parents.
- No file under `custom_components/` or `tests/golden/`, and neither `VERSION` nor `RELEASE_NOTES.md`, is in the pull request's diff.
- `git merge-tree` against main 0bd38e01a525: no conflict.

## Re-measured at this head, because main changed files these checks read

- `tests/entities.py`: 3291 checks passed, rc 0 (`ev/entities.txt`). The previous round did not run it.
- `tools/policy/check-wave-script.mjs`: 314 passed, 0 failed. The five mutants the body names: 5 of 5 red on the checks it names, and the unmutated control is green (`ev/mutants.txt`, driver `ev/mutants.py`, mine).
- `tools/audit/check_scopes.py --ref HEAD`: every dimension `ok`, 0 unclassified (`ev/check_scopes.txt`).
- `r12_seat_capacity.py`: `over=0` (`ev/capacity_head.txt`). Main moved four row counts since the reviewed head (B14 264 to 265, B15 231 to 228, B16 220 to 149, D11-s4 59 to 60), each still under its cap.

Not run: the full gate, `tests/features.py`, `tests/stress.py`. The pull request's own head on GitHub is still 753dab77, and no check run existed for 880f9721 when I read it.

## Carry destinations

- Body, `seats.py` empty columns: the section "Seats added since round 11" is in `dev/audit/rounds/round12/finder-cut/README.md` at this head and states its null control. Confirmed. Carry: dismissed: confirmed by that seat
- Previous note 1 (superseded `resplit.py` step): `resplit.py` still exits 1 here, `glob tools/pr/** not in seat` (`ev/resplit.txt`), so the dismissal holds. Carry: dismissed: the earlier dismissal holds
- Previous note 2 (overdue item in a seat that does not hold its cell): no step of `rotation.json` declares `rotate` at this head, so the dismissal holds. Carry: dismissed: the earlier dismissal holds

## Findings

- Note: finder-cut/README.md still presents runbook step 0 and its "D11 re-cut" paragraph as current, though this pull request replaces that cut. Carry: dismissed: paperwork, the stale step refuses instead of writing.
- Note: a seat that owns a shared step but not the item's cell would be refused for an overdue item it leaves. Carry: dismissed: unreached and disclosed.
- Note: the body's Head section names 753dab77 as the head and must name 880f9721 once this merge is pushed. Carry: dismissed: paperwork, the update script restamps it.
