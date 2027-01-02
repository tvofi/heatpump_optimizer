# R12-TEXT-comments-tests (G12) result
Base: `463533c559bff0b71d7bbfaf04ce4f56f1624565` (merge-base with `main` `307d9a2dff98b8aba4b1923a1c78984931011e71`).
Code ref: `refs/heads/handoff-wip/r12-text-comments-tests-agy` @ `b23403f34ee0bc4bc089eb25f54cde1b73355051`.
Commits (4, each <=40 passages): `bce821f78a` (22), `f6c6fb0d4f` (34), `fab5ee4eed` (15), `b23403f34e` (3) -> 40 files, 74 passages.
TABLE.tsv: 146 rows (145 findings from 11 item-bearing issues + 1 carry `late-review-carries.md:33`; `#5754` is parent tracker).
- done: 68 (66 comment/docstring edits + 2 comment-only notes for `#5758` and `#5760`; code fixes deferred).
- already true at the base: 4 (`D5-k3-137`, `D5-k3-138`, `D5-k3-142`, `D5-k1-36`).
- later: 70 (roster: `R13-MEASURES-HONEST` 8, `R13-FIX-LOOP-READING` 7, `R13-REPLAY-HOME` 6, `R12-LEDGERED-SURVIVORS` 6,
  `R13-SYSID-ONE-FIT` 4, `R13-FIX-TIBBER-HOME` 4, `R13-CARD-HOUSE` 3, `R13-FIX-STORE-SAVE` 3, `R13-OWNER-CI-TIME` 2,
  `R13-STRESS-GUARD` 2, `R12-OWNER-SETUP-TESTS` 2, `R13-FIX-BLOCK-FLOOR` 1, `R13-FIX-FREQ-SPLIT` 1, `R13-MIXED-summary` 2;
  r13 branches: `r13-input-ranking-agy` 3, `r13-checks-say-red` 3, `r13-batch-c` 2, `r13-hot-water-step` 2,
  `r13-message-path` 2, `r13-chain-trial` 2, `r13-replay-home` 1, `r13-seam-lifecycle` 1, `r13-backup-heater-agy` 1,
  `r13-emitter-known` 1, `r13-batch-chain` 1).
- not found: 2 (`tests/assistant.py`, `tests/hastub/homeassistant/components/ai_task.py` absent at base).
- not reached: 2 (`#5783:D5-s8-25` `tests/deployment_shape.py`, `#5784:D5-s10-21` `tests/gate_lock.py`).
Verification at `b23403f34ee0bc4bc089eb25f54cde1b73355051` (burst Linux runner, `nice -n 18`, detached, `logs/*.rc`):
- `ast_check.py`: `rc=0` | `Checked 40 file(s) (36 .py, 4 non-.py), strings identical: 40/40: PASS` (`logs/ast_check.log`).
- `tests/closure.py no-copies`: `rc=0` | `closure: no test file defines a symbol production also defines` (`logs/closure_no_copies.log`).
- `tests/structure.py`: `rc=0` | `STRUCTURE RATCHET PASSED` (`logs/structure.log`); `tests/doc_claims.py`: `rc=0` | `ALL 493 checks PASSED` (`logs/doc_claims.log`).
- `tests/entities.py` (bytecode enabled): `rc=0` | `ALL 3527 ENTITY CHECKS PASSED` (`logs/entities.log`); server path prefixes redacted in `logs/`.
