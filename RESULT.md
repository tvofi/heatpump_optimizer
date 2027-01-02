Status: partial

Not done:
- The 8 required scripts and `features_plan.py` passed at `a6e5129298`; they were not re-run at `5d8efe3135` after merging moved `r13-write-door-joined` (`af587d87d7`: 15 `killed_by` pins, `D6/claims.{json,md}` C35, `product_reads.py`; 0 bytes diff in code/tests/blueprints/docs/goldens/budgets/closures; `C42` unchanged).
- `features_actuation.py` did not render blueprint Jinja2 templates (`jinja2` absent in `venv-ci`); source checks passed.
- `env_drift.py --all` and the earlier-head companion harness were not re-run here.

Code: `refs/heads/handoff-wip/r13-blueprints-joined` at `5d8efe31357225fcde9fd5c35ca04e0afd5b821b`.
Parents joined: `af587d87d7` (`r13-write-door-joined`, via `4659d1b464` -> `a6e5129298`) and `ca34e95a6c` (`r13-blueprints-2`, holding `11dc306502` + `main` `8cc5845e0b`).
Conflicts resolved in `RESOLUTION.md`: `sensor.py`, `tests/structure_budgets.json` (kept `module_excess_loc: 16438`), `tests/golden/claimed_drift.txt`; `tests/features_actuation.py` and `tests/closures.json` auto-merged cleanly.
Results (`logs/`):
- At `5d8efe3135`: `mutation_table.py --scope changed --base af587d87d7 --max 0` rc 0 (0 unpinned); `archscore --diff af587d87d7` rc 0 (`dS +0.0000 NULL`).
- At `a6e5129298`: `manual_plan` rc 0 (187), `guard_pins` rc 0 (1248), `structure` rc 0 (25/25, `module_excess_loc 16438`), `doc_claims` rc 0 (493), `features_actuation` rc 0 (847, templates not rendered), `features_surface` rc 0 (1463), `entities` rc 0 (3530), `features` rc 0 (6454), `features_plan` rc 0 (725), `archscore --diff 4659d1b464` rc 0 (`dS +0.0000 NULL`).
- At `a6e5129298`: `mutation_table.py --scope changed --base 4659d1b464 --max 0` rc 1 (15 write-door sites pinned in `af587d87d7`).
Body and title: `BODY.md`, `TITLE.txt` (mended from `refs/heads/probe/pre-t-fix-r13-blueprints-text`).
