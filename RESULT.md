Fix review: merge 33e2da68713ca20c1ddd967d29b511bd2b4ebfea
bus-nonce: none was given with this job

Round 1 of this pull request's review. Read: only what came after the approved 39df9e3498359090889f76c38d31ca8b4080880b. That commit is an ancestor of the head. Nothing in the head blocks; five notes below, four of them on words in the record.

## 1. EVALUATION.json against 39df9e3498

Parsed and compared key by key. `reviewer` and `review` are filled; `decision` and `ruling` are filled on 18 of 18 cards; `gates_finders` is added on the 17 accepted ones. No other value differs. The file equals the one at e5585be6e2, as the body says. `review` names the approved commit, round 2 and the review's own commit c4cf99c258, all right.

Each ruling against the lead's log:

- Every answer in quotation marks reads as in the log, on all 18 cards. No quotation holds words the owner did not choose. The lead's own words stand outside the marks.
- Decisions: 17 accepted, 1 rejected (E13-PRODUCT-GREEN, "No"). E13-ROLE-CLAUSES is accepted against the evaluator's defer, as logged.
- E13-ESCAPE-FIELDS: the seven groups and the two different answers ("Yes, missed bug (Recommended)" on six, "Yes, missed bug" on R12-OWNER-COMBI-LAYERED for issue 4942) are as logged.

Where the lead's own words say less, or more, than the log, a note follows.

Note: record: E13-ESCAPE-FIELDS leaves out the dimension that owns each missed bug, which the log has for six of the seven. Five of them stand in the card's accepted proposal. D17 for R12-OWNER-DISINFECTION-CYCLE stands nowhere in the file, and for R12-OWNER-COMBI-LAYERED neither the log nor the file names a dimension, nor whether the owner or an outside user found it. The seat that writes `found_by` and `owned_by` needs these.
Carry: R12-OWNER-BUG-CAUSE

Note: record: E13-PRODUCT-GREEN's ruling is the bare "No". The log adds what it decides: no full run on the merged result is required before a production merge, and R13-GATE-one-door is not to add one. That group's brief on main does not say so.
Carry: R13-GATE-one-door

Note: record: E13-OPEN-AT-BASELINE's ruling leaves out the log's "the 7 and the 5 first". The card's recommendation carries the same order.
Carry: R13-ARCHITECT-PLAN

Note: record: 17 rulings say of `gates_finders` false "put to the owner as holding no finder but those named". The log given to this seat records no such question, so that sentence is not verified here. The value itself agrees with section 4 of the approved review: no card holds all finders. "One question per card" is also loose: E13-ESCAPE-FIELDS was asked item by item, and "Yes, both are right" answered cards 17 and 18 together but is entered on card 18 only.
Carry: dismissed: decision 0018 makes the owner's own approving review the confirmation of this transcription, and the owner sees this note before giving it

Note: record: `status` still reads `pending-review`, and `check` and `not_followed` still describe the state before the review and the rulings.
Carry: dismissed: round 12's evaluation stands on main with the same status, and those blocks are the evaluator's account of its own run

## 2. tests/closures.json

Only `inert_reads` moved: the three round-13 scripts are added under `tests/class_ratchet.py` and `tests/harness_headers.py`, nothing removed, `closures` equal. Rounds 11 and 12 have their evaluation scripts under the same two keys and no other.

Mutation proof, run here on fresh Linux recordings of both scripts. The body's author had checked only the first.

| closures.json | class_ratchet.py | harness_headers.py |
|---|---|---|
| this head | pass, rc 0 | pass, rc 0 |
| the copy at e5585be6e2 | `INERT READS UNDER-APPROXIMATED`, the three scripts, rc 1 | the same, rc 1 |

`closure.py no-copies`: rc 0. Both scripts exit 0 at this head. `tests/entities.py`: all 3498 checks passed, rc 0, in an untouched tree of this head.

## 3. check_scopes.py --round 13

At this head: `ok start evaluation round=13: 0 gap(s), 17 card(s) beside the finders`, rc 0. Null control on 718a1296a7 (main when the branch was joined): `FAIL start evaluation round=13`, the file is not in the tree, rc 1.

## 4. The body

Its head is the head read here and the tip of handoff-wip/r13-evaluation. Re-derived and right: six terms read and seven unread, by name; 233 objects, 220 keep, 13 change, 0 remove; 17 accepted and 1 rejected; the mutation proof; the null control; four new files. No claim file, golden, VERSION or notes heading is touched. It says the owner's approving review is owed, which is so.

main has since moved to 9fdad610b6 (one file, tools/policy/check-wave-script.mjs, not in this diff). `git merge-tree` against it is clean.

A pattern search of the added lines finds no box path, mail address or password.

## Not done

- No pull request exists yet, so there are no check runs to read, and the red history was not read here.
- No review packet came with the job, so its closing self-audit was not run.
- The evaluation's own figures were not measured again; they were approved at 39df9e3498.
- The full gate and the mutation table were not run.

RESULT verdict=merge notes=5 blocks=0
