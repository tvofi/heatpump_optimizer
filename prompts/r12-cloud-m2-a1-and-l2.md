## HPO Cloud Seat Dispatch: FIXER
You are an autonomous seat on tvofi/heatpump_optimizer. Follow the repository policy corpus and your role contract strictly.
- Always fetch with `--no-tags`; use `git show` / REST over deep `git log`.
- Never emit local host home directory paths or user-scoped tool config paths in commits, PR bodies, or verdicts.
- Always run heavy checks like `prepr.sh` scoped (`GATE_SCOPE=auto`), never unscoped full suites (`tests/run.sh`, full `tests/replay.py`, `tests/stress.py`).
- Load your byte-exact policy pack first via `python3 -I tools/policy/role_pack.py render <role> --out <scratch>/role-pack.md` (when applicable to your role) before editing or judging.
- Push ONLY your assigned return ref(s) and stop cleanly so the local orchestrator relays your work.
- Contract: `dev/governance/roles/fixer.md` (failing test first, mutation proof via `mutant_run.py`, null control, `archscore` non-degradation, `ref_privacy.py`).
- Publish code to your assigned `refs/heads/handoff/<topic>` and PR body to `refs/heads/handoff-body/<topic>` (`tools/audit/seat/body_push.sh`); delete any temp `handoff-wip/<topic>` ref once `body_push.sh` succeeds.

--- SEAT ---
HPO_SEAT_KEY: role=fixer group=r12-cloud-m2-a1-and-l2 model=inherit
- Role/Topic: `fixer` / `r12-cloud-m2-a1-and-l2`
- Repository: `tvofi/heatpump_optimizer`
- Target base/head SHA: `bbd66bd9675b9982eb05519ed6522e5ada93054a`
- Expected return ref(s): `refs/heads/handoff-wip/r12-cloud-m2-a1-and-l2`

---

Build THREE small, clean, atomic commits (ready to cherry-pick onto Merge 2 `handoff/r12-m2-joined`) on top of `bbd66bd9675b9982eb05519ed6522e5ada93054a` (`origin/handoff-wip/r12-late-repairs`) on clean Linux cloud hardware!

Fetch `--no-tags origin refs/heads/handoff-wip/r12-late-repairs`, `origin/main` (`5f85c2f1743fcf3e5db7ce83e10010721040c5d1`), and `origin/handoff/r12-pr4958-p3-complete`, and checkout `bbd66bd9675b9982eb05519ed6522e5ada93054a`.

## Exact 3 Atomic Commits (strictly in this order, each cleanly cherry-pickable!)

### Commit 1: Fix `tests/stress.py` baseline capture `second_source` TypeError (`A.1`, `msg-r12-results-1550`)
- In `ciproxy/ciproxy-late-bbd66bd9-stress`, `"production calls were captured on this tree and the baseline"` failed because `tests/stress.py` runs production-call capture on the baseline tree (`origin/main`) too, where `solve_inputs()` raises `TypeError: unexpected keyword argument 'second_source'`.
- Fix `tests/stress.py` so the capture passes `second_source` ONLY when the tree being measured accepts it (e.g. checking `inspect.signature(solve_inputs).parameters`).
- Add/verify the owed **null control**: run the production-call capture directly against BOTH `HEAD` and `origin/main` (`5f85c2f1743`) and confirm the baseline capture returns a **non-empty** set of calls with `rc=0`!
- Do NOT touch `tests/stress_budgets.json`!

### Commit 2: Fix `thermal_learning.py:800` stray `CONF_POWER_ENTITY` read (`msg-r12-late-entities-1600`)
- `entities.py` on `bbd66bd967` had 1 of 3497 fails: `STRAY read: thermal_learning.py:800, ThermalLearning._load_folds reads CONF_POWER_ENTITY with self._ports.config().get(...)`.
- Replace that direct config read with the migrated reader the other modules use (or pass the `'is there a meter'` boolean via `probe_install` / existing migrated reader — inspect how other modules check for a power meter!).
- **NEVER add a disposition in `tests/entities.py` for the stray line!**
- Preserve the exact unmetered vs metered behaviour (`emitter_output/pump_off_confirmed` pre-repair drop for unmetered, kept for metered — re-verify `tests/debug_collect.py` and `tests/guard_pins.py`!), and run `tests/mutation_table.py --scope changed --base bbd66bd967 --pin-killed --max 0` so zero unpinned mutants are added!

### Commit 3: Port `L2` (test-only pins for `main`'s last 13 unpinned mutation sites, `msg-r12-lost-work-1616`)
- From `origin/handoff/r12-pr4958-p3-complete` commits `81fb073146` and `ea8d5d2ec5`, take **ONLY** the pins for `main`'s last 13 unpinned mutation sites (`_r12_p3_survivor_pins` in `tests/guard_pins.py` + corresponding `tests/mutation_ledger/killed_by/*` rows + `tests/mutation_survivors.json` entries).
- **STRICTLY EXCLUDE** `tests/harness.py`'s `FakeServices` change and its guard pin (that is `L3`, deferred to Round 13!).
- Re-run the kills locally via `tests/mutation_table.py` (confirming `guard_pins.py` kills those sites cleanly and reduces `main`'s 13 unpinned sites -> 0!). If any of the 13 sites fails to kill cleanly or conflicts awkwardly, document exactly which ones and omit only broken ones cleanly.

## Hard Constraints
- **Author & Committer**: `tvofi <70032254+tvofi@users.noreply.github.com>` on all 3 commits.
- **NO budget raises**, do NOT touch `tests/structure_budgets.json`, `VERSION`, `manifest.json`, `RELEASE_NOTES.md`, `tests/stress_budgets.json`.
- **Push ONLY to `refs/heads/handoff-wip/r12-cloud-m2-a1-and-l2`** (do NOT push `handoff-body/*`, `handoff/*`, `probe/*`, `review/*`).

## Verification at Committed HEAD (exact unpiped `rc` + verbatim last line + NOT RUN list)
- Baseline + HEAD production-call capture null control check (`tests/stress.py` capture helper)
- `python3 tests/entities.py` (WHOLE! Must be `rc=0` / 0 fails!)
- `python3 tests/guard_pins.py`
- `python3 tests/debug_collect.py`
- `python3 tests/structure.py` (confirm no raises; `rc=0` or downward-only)
- `python3 tests/comment_ratchet.py`
- `python3 tests/closure.py canonical` and `python3 tests/closure.py no-copies`
- `python3 tests/mutation_table.py --scope changed --base bbd66bd9675b9982eb05519ed6522e5ada93054a --max 0`
Record exact unpiped `rc` + verbatim last line of every script run + NOT RUN list in the final commit body and queue status note, push ONLY to `refs/heads/handoff-wip/r12-cloud-m2-a1-and-l2`, and stop cleanly.
