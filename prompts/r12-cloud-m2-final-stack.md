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
HPO_SEAT_KEY: role=fixer group=r12-cloud-m2-final-stack model=inherit
- Role/Topic: `fixer` / `r12-cloud-m2-final-stack`
- Repository: `tvofi/heatpump_optimizer`
- Target base/head SHA: `3321d46ddbdfb4b95b8ee18c4b5d18e83ac9785d`
- Expected return ref(s): `refs/heads/handoff-wip/r12-cloud-m2-final-stack`

---

Assemble the unified **Merge 2 (`handoff/r12-m2-joined`)** head strictly on top of **`3321d46ddbdfb4b95b8ee18c4b5d18e83ac9785d`** (`origin/handoff-wip/r12-cloud-m2-joined`) on clean Linux cloud hardware!

## HARD CONSTRAINT: NEVER REBASE OR REWRITE `..3321d46ddbdfb4b95b8ee18c4b5d18e83ac9785d`!
Two independent difference reviews (`review-m2j-houses-3321d46d` and `review-m2j-rest-3321d46d`) are running on `3321d46ddb`. Start strictly at `3321d46ddbdfb4b95b8ee18c4b5d18e83ac9785d` and **ONLY add new commits strictly on top**!

## Exact Pieces to Stack Strictly on Top of `3321d46ddb`
Fetch `--no-tags` all refs below first (including `origin/probe/pre-t-review-m2j-rest-3321d46d`!):
1. `origin/handoff-wip/r12-cloud-m2-1152705b` (`e6494df9f1..d21651edf9`, 1 commit: `1152705b`/`ece1b506`/`07b78c43` test hunks).
2. `origin/handoff-wip/r12-cloud-m2-polish` (`e6494df9f1..bf5863b844`, 2 commits: `874b7d6d3a` `RUNNER_CONDITIONAL_5030` 2 text fixes + `bf5863b844` `closeout.py` refusing 7/7 planted round `1..n` docs).
3. `origin/handoff-wip/r12-cloud-m2-c1-actuation` (`e6494df9f1..1a48707ef8`, 1 commit: `C1` check in `tests/features_actuation.py`).
4. `origin/handoff-wip/r12-cloud-m2-a1-and-l2`:
   - Cherry-pick `2ccffb1567` (`tests/stress.py` `CALLS_PROBE_DRIVER` `second_source` baseline guard)
   - Cherry-pick `129ff01183` (`L2` `_r12_p3_survivor_pins` + 10 ledger entries + cleared `mutation_survivors.json`, reducing `main`'s 13 unpinned sites -> 0; note `0675061164` is already covered by `3321d46ddb` `EntryConfig.heat_pump_power_entity` — skip `0675061164` so we don't churn `3321d46ddb`!).
5. `origin/handoff-wip/r12-cloud-m2-late-text` (`e6494df9f1..6299060a26`, 1 commit: `S1–S6`, `C1–C3`, `C`/`W` user text repairs + moved `entities.py`/`doc_claims.py` pins).
6. **Check & fix if needed (1 tiny commit)**:
   - Verify `custom_components/heatpump_optimizer/topology.py` has `fe8fa4f60f`'s `'or the heating circuits (without one)'` side (and its English key) in all 5 places (NOT L1's `'slab'`).
   - Verify `dev/audit/harnesses/r11_honest_starts_runs_mutants.json` has `COORD_ARGUMENT` and `WHATIF_ARGUMENT` aimed at `duty_switch.solve_fields` and `solved_fields` (if missing, add them cleanly!).
7. **`msg-r12-m2-claims-1822` (`tests/golden/claimed_drift.txt` 6 `coord_*` claims)**:
   - Read `origin/probe/pre-t-review-m2j-rest-3321d46d:RESULT.md` (at `a30959fd38`) to see the exact 6 `coord_*` fixtures and 4 text leaves each that moved from L1 Part B's setup catalogue text.
   - Verify ONLY those text leaves move (NO fixture re-recorded!), add the 6 claim lines to `tests/golden/claimed_drift.txt` with `claims-for:` equal to `VERSION`, each line with its direction and concise reason.
   - Run `python3 tests/env_drift.py --claims-only e6494df9f1ae41f006d10eac922fbf4f9bd0d47b` (`rc=0`)!
8. **Final hygiene**:
   - Check `tests/structure.py` — if `rc=2` (downward improvement only), run `python3 tests/structure.py --record` ONCE and commit; verify `python3 tests/structure.py` `rc=0` AND `python3 tools/policy/budget_raise_gate.py --base e6494df9f1ae41f006d10eac922fbf4f9bd0d47b --head HEAD --pr 0` `rc=0` (ZERO budget raises!).
   - Run `python3 tests/mutation_table.py --scope changed --base e6494df9f1ae41f006d10eac922fbf4f9bd0d47b --max 0` (`rc=0`!).

## Fast + Medium Verification at Committed HEAD (exact unpiped `rc` + verbatim last line + NOT RUN list)
- `python3 tests/structure.py`
- `python3 tools/policy/budget_raise_gate.py --base e6494df9f1ae41f006d10eac922fbf4f9bd0d47b --head HEAD --pr 0`
- `python3 tests/mutation_table.py --scope changed --base e6494df9f1ae41f006d10eac922fbf4f9bd0d47b --max 0`
- `python3 tests/comment_ratchet.py`
- `python3 tests/closure.py canonical` and `python3 tests/closure.py no-copies`
- `python3 tests/env_drift.py --claims-only e6494df9f1ae41f006d10eac922fbf4f9bd0d47b`
- `python3 tests/guard_pins.py`
- `python3 tests/doc_claims.py`
- `python3 tests/features_actuation.py`
- `python3 tests/open_meteo.py`
- `python3 tools/audit/seat/closeout.py --self-test`
- `node tests/card.mjs` and `node tests/card_drift.mjs e6494df9f1ae41f006d10eac922fbf4f9bd0d47b`
- `python3 tests/entities.py` (WHOLE!)

Author & Committer: `tvofi <70032254+tvofi@users.noreply.github.com>`. Push ONLY to `refs/heads/handoff-wip/r12-cloud-m2-final-stack` (do NOT touch `handoff/*` or `handoff-body/*`), record all exact `rc` + last lines + NOT RUN list in the final commit body and status note, and stop cleanly!
