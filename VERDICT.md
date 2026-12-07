Fix review: blocked d27328c67fca4abfaa8ea22b83bc43fe70e05be7 class-open: axis d12 unenumerated (e.g. room list present, indoor sensor absent)

bus-nonce: acc13fc8454019b8d81cfebf412aae43

## Block

The registry's `indoor` axis bundles two independent optional sensors, `CONF_INDOOR_TEMP_ENTITY` and `CONF_ROOM_TEMPERATURE_ENTITIES`, set and removed together, so the universe never evaluates an install with one and not the other (D12: each optional sensor present/absent). Three rows gate on one key each: "Plan starts from the measured room temperature" (k2 `CONF_INDOOR_TEMP_ENTITY`), "House heat-loss learner" (`thermal_model.learner_room_unread`, which reads only `CONF_INDOOR_TEMP_ENTITY`, thermal_model.py:1631) and "Room thermometers and room lift" (k2 `CONF_ROOM_TEMPERATURE_ENTITIES`). All three render `needs indoor or room sensors`, which tells a room-list-only install it gets the measured-room start and the house learner; production gives it neither (the room list feeds `rooms.*` only, never the indoor reading). Footnote [7] corrects the third row by hand; the first two carry no correction.

The approved design (design.md at 4ffc77fa, lines 46-48, ev/design_rows_44_48.txt) expects `needs indoor sensor`, `needs indoor sensor` and `needs room list`, and `## Departures` in the body does not name this one.

Perturbation (null control of the claim): splitting the axis into `indoor` (`CONF_INDOOR_TEMP_ENTITY`) and `rooms` (`CONF_ROOM_TEMPERATURE_ENTITIES`) in a `git archive` copy of the head, nothing else changed, `enumerate.py d12-installs --markdown` exits 0 and renders exactly the design's cells: measured room `needs indoor sensor` / room list `yes`; learner the same; rooms `yes` / `needs room list` (ev/split_registry.json, ev/split_markdown.txt against ev/head_markdown.txt). No universe arm refuses the bundled axis, because each row's gate is monotone in it.

Repair: split the axis (or give the universe the per-key sub-installs) so the three rows render from the code, regenerate the block, drop footnote [7]'s hand correction, and add a planted arm that refuses an axis two of whose keys gate different rows.

## Evidence

- Head reviewed: d27328c67fca4abfaa8ea22b83bc43fe70e05be7 (ev/HEAD.txt); round 1 for this reviewer seat (no --reviewed-head).
- RESULT classify: `GREEN d27328c67fca4abfaa8ea22b83bc43fe70e05be7 pending: none red: none` (merge_train.py classify, rc 0). The packet's `head-ready` refusal is GraphQL being unavailable here; classify over REST read the head.
- RESULT merge: `git merge-tree --write-tree origin/main d27328c67fca4abfaa8ea22b83bc43fe70e05be7` at origin/main a470a20d rc 0; LEDGER-MERGE resolved tests/closures.json and both round4 D6 claim files.
- RESULT roles: `git diff $(git merge-base origin/main HEAD)...origin/main -- dev/governance/roles/` is empty.
- RESULT vacuous probe: `VACUOUS-PROBE: PASS -- 0 changed production file(s); rule A 0, B 0, C 0` (ev/vacuous_probe.txt).
- RESULT mutants re-run: enumerate.py:706, :720, :754 GUARD_OFF each print PROOF under `--self-test --production`, matching the body's lines.
- RESULT self-tests: `enumerate.py --self-test` 166 arms passed, `--self-test --production` 54 arms passed.
- RESULT block: the docs block in docs/setup.md is byte-identical to the generator's output at the head (ev/head_markdown.txt).
- No production file, VERSION, manifest version or RELEASE_NOTES heading moves; no golden or claim file moves.
- Red checks: `tests / nightly-status` is red at the head and outside `merge_train.py owed-reds`, so nothing is owed. The body answers the earlier `tests / closures` and `tests / mutation` reds, both in the owed set.
- The owner order's combination-matrix requirement for custom_components/** does not bind this diff, which touches none. The block above stands on fix-review.md step 6: the D12 axis this PR's own harness enumerates.
- Not re-derived: the D5 seat unit figures (4491/4499/4507/4271) and the 1 min 21 s doc_claims timing.
