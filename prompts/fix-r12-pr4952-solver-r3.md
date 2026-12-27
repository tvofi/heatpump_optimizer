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
HPO_SEAT_KEY: role=fixer group=r12-d2-combi-v1133-r3 model=pro
- Role/Topic: `fixer` / `r12-d2-combi-v1133-r3`
- Repository: `tvofi/heatpump_optimizer`
- Expected return ref(s): `refs/heads/handoff/r12-d2-combi-v1133-r3`, `refs/heads/handoff-body/r12-d2-combi-v1133-r3`

---

# Cloud Solver Fixer: PR #4952 (R12-D2-COMBI-V1133 -> v11.3.3) Final 6 Physics/Replay Blockers

You are an adversarial solver fixer repairing the remaining 6 physics/replay blockers on PR #4952 (`R12-D2-COMBI-V1133`, targeting `v11.3.3`) under `dev/governance/roles/fixer.md` and `CLAUDE.md`.

## Base & Target
- Fetch `origin/handoff/r12-d2-combi-v1133-r2` (`41d8c4ab792db99df3c49793d2ae7bac2c748337`), which ALREADY has 11 CI fixes (`arch-score +3.7071`, `structure PASS`, `features_actuation 654/654`, `doc_claims 487/487`, `manual_plan 187/187`) and is cleanly merged with `origin/main` (`5058e9d1086f`).
- Branch from `41d8c4ab792db99df3c49793d2ae7bac2c748337`.
- Push your repaired code to `refs/heads/handoff/r12-d2-combi-v1133-r3` and updated body (optional/summary) to `refs/heads/handoff-body/r12-d2-combi-v1133-r3`.

## Remaining 6 Blockers to Fix (simple, general, physics-grounded — NO per-house special cases)
1. `tests/features_plan.py:7349` (`_bp_hold`): valve-hold arm on 750 L combi store incurs `dhw_breach_cost=582864.63` vs `0.0` fixed-valve, so shipped `valve=False`. Find and fix the shortfall-descent / combi-hold physics defect.
2. `tests/features_surface.py:13319` (`_why_far`): non-DHW two-zone 500 L buffer house leaves `power_schedule[:20]=0.0` (idle_coasting) instead of pre-heating at step 0, dipping upper floor to `17.52 C` at step 67 (cascades to `KeyError: 'drivers'`).
3. `tests/features_dhw.py:743` (`_lim_small`): small radiators needing 47.77 C under 45 C combi limit cap at 45.44 C with shortfall `0.696 Kh` vs `0.452 Kh` unlimited (`> min(0.452,0.69)+0.1`).
4. `tests/backtest.py:379` (storage pays margin `+0.98 SEK/day` vs `>1.0` bar) & `tests/optimality.py:1047` (`dhw|two|winter_typical|winter_cold` ladder gap `0.5614%` vs `0.1000%` bar). Check if fixing blockers 1-3 resolves these too; if not, diagnose the shared solver cause.
5. `tests/features.py:12701`: combi flux exchange converging `[(6,6),(16,0)]` hits raised cap 16 without settling (4-round plan `89.7007` vs 16-round `89.6906`).
6. `replay cycle_cost` (`install-away.json`): `peak_kib 14754.9` vs `3740.0` budget (~3.95x — likely `lockstep.py:105` `np.concatenate(rows)` evaluating all concurrent lanes in one batch) and `loop_cpu_ratio 0.39` vs `0.2503`; `synthetic-dhw-only.json` `cpu_ratio 3.19` vs `2.708` and `loop_cpu_ratio 0.28` vs `0.184`.

## Verification
- Re-run each of the 6 failing tests (`features_plan.py` `_bp_hold`, `features_surface.py` `_why_far`, `features_dhw.py` `_lim_small`, `backtest.py`, `optimality.py`, `features.py:12701`, and `replay_one` on `install-away.json` + `synthetic-dhw-only.json`).
- Run `tests/structure.py`, `python3 tools/audit/archscore/gate.py --base 5058e9d1086f --head HEAD`, `ref_privacy.py`, `tmp_paths.py`.
- Never touch `VERSION`, `manifest.json`, `RELEASE_NOTES.md`, or raise `*_budgets.json` (including `mutation_budgets.json`). Plain English only.
