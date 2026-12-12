R11-OUTSIDE-DHW-EVIDENCE, part 1 of 2 (the approved design's part order, design.md at 49fe4a31769018bf099cd253b10f86ec044beec7 section 7): user documentation of today's behaviour for a mode `select` built in ESPHome or a template, from outside issue #4243 by nickles-lee. A new section *A mode select you built yourself* in `docs/configuration.md` after *Pump duty control*, linked from both *Heat pump operating mode* rows, the *Heat pump DHW set-point entity* row and the ledger paragraph (no unlinked page, #3792). It states: the vocabulary `pump_mode.resolve` folds (`MODES[*].options` plus aliases); a room-thermostat `climate` as the space set-point with *Indoor temperature* (not on/off only); cooling left alone while *No cooling circuit* is off; the echo of an `optimistic` select in the duty ledger (`duty_ledger._actual`, `_against_plan`) and in the hold, with the tank sensor as the remedy, and that a DHW `climate`'s mode or action is not read as evidence. Part 2 (the code: `duty_ledger.py` precedence and `_actual(planned)`, `pump_arbiter._observe`, `inputs.py` readers, `tests/block_duty.py`) follows and closes the issue; this pull request does not.

Refs #4243

## Head

Code head measured: 01f0bad86a373574ea0c0858000171bd7181e928 (one commit on base 86376ab448247b5e178948834d01d488c32c617a). `origin/main` at measurement: 2a800b87acb76366ab2b3804afd40e61dc1d1116, 2026-12-12 (UTC).

Carry 0 of R11-OUTSIDE-DHW-EVIDENCE is this pull request's own part 2 (body item 8524d686 under `## Forward-carry`), not built here by the approved design's part order.

## Mutation proof

n/a: documentation only, no executable line added. The prose's vocabulary and "never written" claims are pinned by the companion probe under Figures, run against the production symbols `pump_mode.resolve`, `pump_mode.capability` and `pump_mode.option_for`.

## Null control

The finder's harness reads flat at both ends, as it must: this part changes no code. The probe's control words (`Standby`, `Auto`, `Off`) resolve to none and read full capability, the arm that would show had the documented vocabulary been wider than the code's.

## Figures

- Finder's harness, repro_echoed_mode.py of intake 4243 exported from b386d08b3dd78714b2999e5f19b1996f0b07c62b, sha1 29df849ae92dfc56f793b9dcaf7980a81faa606b, run as `PYTHONPATH=tests/hastub:tests:custom_components python3 $EXPORT/dev/audit/intake/4243/repro_echoed_mode.py`: at base 86376ab4 and at the head, `VERDICT mode_alone_decides=yes control_flat=no-rise`, exit 0; with `--mode-heating`, `VERDICT mode_alone_decides=no control_flat=space-instead`, exit 1, at both. Flat by construction (documentation part); part 2 moves it.
- Vocabulary probe (scratch, not landed: a one-off check of this prose), at the head: every word the section names (11, the five option labels, `Hot water`, `Heat + DHW`, `HEATDHW`, `COOLDHW` and two case/punctuation variants) resolves through `pump_mode.resolve`; `option_for` on a select offering `Heating` and `Heating + DHW` returns none for `DHW` and `Heating` for heat; `PROBE ok`, exit 0.
- Scoped gate: `python3 tests/closure.py select --diff $(git merge-base origin/main HEAD)` prints `MODE: SCOPED -- 4 script(s) run, 37 scoped out`; `tests/doc_claims.py` `ALL 473 checks PASSED`, `tests/harness_headers.py` `ALL 112 HARNESS HEADER CHECKS PASSED`, `node tests/md_tables.mjs` `doc_swallowed_prose_lines=0`, `doc_orphaned_table_rows=0`, `doc_misrendered_lines=0`; `tests/entities.py` `ALL 3073 ENTITY CHECKS PASSED`.
- Goldens: no file outside `docs/configuration.md` changed (`git diff --stat $(git merge-base origin/main HEAD)...HEAD`), so no golden or claim file moves.

## Red checks

none

## Forward-carry

- `dev/programme/rosters/wave-r11-groups.json` (the group's own roster entry): part 2 of this group (the code, its update of the echo caveat in this section once the climate is read, and the D12 matrix) is the split part the approved design names. Carry: R11-OUTSIDE-DHW-EVIDENCE

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
