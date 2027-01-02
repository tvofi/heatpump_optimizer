# R12-TEXT-comments-tests (G12) result
Base: `463533c559bff0b71d7bbfaf04ce4f56f1624565` (merge-base with `main` `307d9a2dff98b8aba4b1923a1c78984931011e71`).
Code ref: `refs/heads/handoff-wip/r12-text-comments-tests-agy` @ `ccf6ba31bc4ee7b1cc43b00bd609990f36d3155c`.
Commits (5): `bce821f78a` (22), `f6c6fb0d4f` (34), `fab5ee4eed` (15), `b23403f34e` (3), `ccf6ba31bc` (3 R4 fixes) -> 40 files.
R4 repair `ccf6ba31bc`: fixed `nightly_status.py:168-171`, `closure.py:245-249`, `issue996_count.py:36-38` (comment-only).
TABLE.tsv: 146 rows (145 findings from 11 item-bearing issues + 1 carry `late-review-carries.md:33`; `#5754` is parent tracker).
- done: 68 (66 comment/docstring edits + 2 comment-only notes for `#5758` and `#5760`; code fixes deferred).
- already true at the base: 4 (`D5-k3-137`, `D5-k3-138`, `D5-k3-142`, `D5-k1-36`).
- later: 70 (roster: `R13-MEASURES-HONEST` 8, `R13-FIX-LOOP-READING` 7, `R13-REPLAY-HOME` 6, `R12-LEDGERED-SURVIVORS` 6,
  `R13-SYSID-ONE-FIT` 4, `R13-FIX-TIBBER-HOME` 4, `R13-CARD-HOUSE` 3, `R13-FIX-STORE-SAVE` 3, `R13-OWNER-CI-TIME` 2,
  `R13-STRESS-GUARD` 2, `R12-OWNER-SETUP-TESTS` 2, `R13-FIX-BLOCK-FLOOR` 1, `R13-FIX-FREQ-SPLIT` 1, summary-only 2;
  r13 branches: `r13-input-ranking-agy` 3, `r13-checks-say-red` 3, `r13-batch-c` 2, `r13-hot-water-step` 2,
  `r13-message-path` 2, `r13-chain-trial` 2, `r13-replay-home` 1, `r13-seam-lifecycle` 1, `r13-backup-heater-agy` 1,
  `r13-emitter-known` 1, `r13-batch-chain` 1).
- not found: 2 (`tests/assistant.py`, `tests/hastub/homeassistant/components/ai_task.py`); not reached: 2 (`D5-s8-25`, `D5-s10-21`).
Verification at `ccf6ba31bc4ee7b1cc43b00bd609990f36d3155c` (burst Linux runner, `nice -n 10`, detached, `logs/*.rc`):
- `ast_check.py`: `rc=0` | `Checked 40 file(s) (36 .py, 4 non-.py), strings identical: 40/40: PASS` (`logs/ast_check.log`).
- `tests/closure.py no-copies`: `rc=0` | `closure: no test file defines a symbol production also defines` (`logs/closure_no_copies.log`).
- `tests/structure.py`: `rc=0` | `STRUCTURE RATCHET PASSED` (`logs/structure.log`); `tests/doc_claims.py`: `rc=0` | `ALL 493 checks PASSED` (`logs/doc_claims.log`).
- `tests/entities.py` (bytecode enabled): `rc=0` | `ALL 3527 ENTITY CHECKS PASSED` (`logs/entities.log`); server paths redacted in `logs/`.
