Fix done: 3a84845095448f065625ecbc9e44b2faadc3a968

R13-SYSID-ONE-FIT. Branch `handoff-wip/r13-sysid-one-fit`. BODY.md and TITLE.txt beside this file; removed checks by name in REMOVED-CHECKS.txt and in the body. No pull request opened.

## Run at the head
- Scoped gate (`GATE_SCOPE=auto`, MODE: SCOPED, 42 run, 3 scoped out): rc 0, at a07f650a. After it only `tests/features_model.py` (one added check) and mutation-ledger rows changed; `--pin-killed` ran `features_model.py` green with them.
- `tests/structure.py`, `closure.py no-copies`, `mutation_table.py --scope changed --max 0`: pass at the head. Comment ratchet, doc_claims: pass (before the test-only commits; the gate covers them).
- archscore: dS +0.2572.
- The finder's D7 m2 preset sweep (360 presets, calm and 5 m/s), base 10023b669a and head: calm identical; admitted over 10 % off 104 to 0 (5 m/s admits 114 at base, 0 at head).

## Run at an earlier head (not repeated)
- D2 m5 sysid bias (at c013be86): every production RESULT line identical to base, the COP arms included; its `identify()` section was removed from the head copy.
- D7 m6 sentinel (at c013be86): never-read attributes 12 to 11.
- The finder's harnesses needed `slab_used`/`identify` references removed and the weather passed to `HousePlant.of_params`.

## For the reader
- Trade, owner's to weigh: on the default wind sensitivity a night of about 3 m/s or heavy rain now waits. Sheltered houses adopted such nights correctly at the base. A milder `WEATHER_PRIOR_REL_SD` than 0.5 admits more and no longer covers an unsheltered-to-sheltered error at 95 %.
- The coordinator edit is in more than one commit (hand-over of weather; the unread capacity prior).
- origin/main is ahead of the merge base 4989674191; not merged.
