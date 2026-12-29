Fix review: merge 03762c589f421b59c923fe3c3fad455043cc1c81
bus-nonce: 2993613490e6b89867183d0b2247e9c3

Round: `main-red` hotfix (`origin/handoff/r12-hotfix-main-policy-docs`, head `03762c589f421b59c923fe3c3fad455043cc1c81`, `origin/main` `a3e096eafddf831dd5ee68ae49285adeef60cbde`).

## Diff & verification

- `git diff --stat origin/main...HEAD`: `custom_components/heatpump_optimizer/fd_gradient.py` ONLY (`+2/-2`: rename `_ThreadHandle._library -> library` and `_bind_handle`'s keyword arg). Zero claim, budget, or `VERSION` edits.
- `tools.audit.archscore.counters.unread_private_globals`: **`HEAD = 0`** vs **`origin/main = 1`**.

## Independent checks

- RESULT `unread_private_globals`: rc=0 (`HEAD=0`, `origin/main=1`)
- RESULT `tests/typing_ruler.py`: rc=0 `ALL 11 typing-ruler source checks PASSED`
- RESULT `tests/structure.py`: rc=0 `STRUCTURE RATCHET PASSED` (`module_excess_loc 18142 <= 18142`, 0 raises)
- RESULT `tests/mutation_table.py --scope changed --base origin/main --max 0`: rc=0 `MUTATION TABLE PASSED (empty pool; 247 unpinned sites vs 247 at base)`
- RESULT `tests/guard_pins.py`: rc=0 `ALL 671 GUARD PIN CHECKS PASSED`
