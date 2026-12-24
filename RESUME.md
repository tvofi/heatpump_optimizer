For the orchestrator:
- Moved from 37ae88a3 to 663c82dd (same batch B) before the handoff; it merges without a conflict into the batch's later head.
- Not built: D7-s1-03 and D7-s1-04, both in archscore code #4862 rewrites. Left on 9607b6d720: three hidden-write spellings (a bound `update`, `object.__setattr__`, `vars(x)[...]`), and loosely typed payload containers.
- Rulings wanted from tvofi: does `dict[str, object]` count as an untyped payload field (three are open on purpose), and is the new row `coordinator_module_reach` at 12 accepted as a row rather than a raise.
