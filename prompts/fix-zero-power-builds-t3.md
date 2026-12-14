## HPO Cloud Seat Dispatch (fixer / r11-zero-power-builds-t3)
- Repository: `tvofi/heatpump_optimizer` (pass `--no-tags` on git fetches; use `git show` / REST over deep `git log`)
- Always run heavy checks like `prepr.sh` scoped (`GATE_SCOPE=auto`), never unscoped full suites.
- Target base/head SHA: `f1c05f911444d9e4cd5a466d23ede937b2b6baa2`
- Expected return ref(s): `refs/heads/handoff/r11-zero-power-builds-t3`, `refs/heads/handoff-body/r11-zero-power-builds-t3`
- Never emit local host home paths in commits, PR bodies, or verdicts.
- Push ONLY your assigned return ref(s) and stop cleanly so the local orchestrator (`relayloop` / `agy_wake.sh`) relays your work.

---

# Fixer Dispatch: `R11-ZERO-POWER-BUILDS-T3` (`r11-zero-power-builds-t3`)

**TOP PRIORITY.** Implement the approved R3 design (`5b13f25a883e29ed9b48cfd8a6e5c73975bc0522` on `refs/heads/design/r11-zero-power-builds-t3`, approved by `f4d4afaabc8c6abbfbb059eef8822fc56edd6f73` on `refs/heads/design-verdict/r11-zero-power-builds-t3`) starting from `origin/main`.

## Exact Git & Design Setup
1. Fetch cleanly (`--no-tags`, NEVER `--depth=1`):
   ```bash
   git fetch origin --no-tags main \
     refs/heads/design/r11-zero-power-builds-t3:refs/remotes/origin/design/r11-zero-power-builds-t3 \
     refs/heads/design-verdict/r11-zero-power-builds-t3:refs/remotes/origin/design-verdict/r11-zero-power-builds-t3
   ```
2. Check out a detached worktree at `origin/main` (`f1c05f911444d9e4cd5a466d23ede937b2b6baa2` or latest `origin/main`).
3. Read `5b13f25a883e29ed9b48cfd8a6e5c73975bc0522:design.md`, `f4d4afaabc8c6abbfbb059eef8822fc56edd6f73:verdict.md`, and `dev/governance/roles/fixer.md` completely.

## Mandatory Implementation & Verdict Constraints
- **Pin preservation**: Keep `HeatPumpOptimizer._co_optimize` (`optimizer.py:4245`) and `_published_walk`'s guard `if arm != _OFF or wood is None:` (`optimizer.py:2205`) untouched, preserving `GUARD_OFF.255b914a`, `CMP_BOUND.674746fd`, and all existing `tests/mutation_ledger/` pins.
- **Signature preservation**: Keep `_avoid_priced_switches`'s positional signature and 3-tuple return (`tests/features.py` untouched). Note `_cr_avoid_spy` in `tests/features_plan.py:6725-6726` reads `arm` via frame locals; see verdict notes.
- **Zero-raise LOC/CC payments**: Apply all zero-raise `optimizer.py` payments from the approved design (`_coopt_due` helper, orphaned `_MULTI_START_SOLVES` comment removal, 2 dead locals in `_optimize_space_only`, `_space_breach_due` inline, 4 argument wrappings). Run `python3 tests/structure.py --record` ONLY on downward moves (**zero `--allow-regression`, zero budget raises**).
- **Mutation pinning**: Run `PYTHONPATH=tests/hastub python3 tests/mutation_table.py --pin-killed --base origin/main` so newly added lines (`arm_through` `_coopt_due` guard, `_published_walk`'s `wood is not None` branch, `_self_priced_rounds`, `_self_priced_descent`, inlined `_publish_breach_reports` guard) are pinned cleanly without altering existing pins.
- **Serial order**: Note `R11-COLD-RANK-BOUND-REMEASURE` takes `after: R11-ZERO-POWER-BUILDS-T3` (`T3` lands first).

## Verification & Evidence (Per Verdict + `fixer.md`)
Follow `fixer.md` steps 2–8 (failing test first, mutation proof `mutant_run.py --diff origin/main...HEAD`, null control):
1. `PYTHONPATH=tests/hastub python3 tests/features_model.py` under BOTH plain and `NPY_DISABLE_CPU_FEATURES="AVX512F,AVX512CD,AVX512BW,AVX512DQ,AVX512VL"` (`AVX512` off).
2. `PYTHONPATH=tests/hastub python3 tests/features_plan.py` under BOTH plain and `NPY_DISABLE_CPU_FEATURES` (`AVX512` off).
3. `PYTHONPATH=tests/hastub python3 tests/replay.py --one tests/replay/owner-2026-10-30-away.json` (confirm D9 `cpu_ratio <= 802.15`).
4. `PYTHONPATH=tests/hastub python3 tests/stress.py`
5. `PYTHONPATH=tests/hastub python3 tests/env_drift.py --all origin/main` (verify `tests/golden/claimed_drift.txt`: retain `# may-drift` or `# claims-for: 10.4.6` only if a new claim is genuinely needed; never claim a `# may-drift` fixture).
6. `PYTHONPATH=tests/hastub python3 tests/doc_claims.py` (ensure `docs/how-it-works.md:117-126` and all comment/doc sentences stay `<= 40` words).
7. `python3 tools/audit/archscore/score.py --diff origin/main` (`dS +0.0000 NULL`).
8. **IMPORTANT**: Do NOT run full `tests/run.sh` or unscoped `prepr.sh`. Write PR body `/tmp/body-t3.md` conforming to `.github/PULL_REQUEST_TEMPLATE.md` (`## Head`, `## Mutation proof`, `## Null control`, `## Figures`, `## Red checks`, `## Forward-carry`, `## Friction`, `## Contribution licence`) and verify:
   ```bash
   PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1 bash tools/pr/prepr.sh /tmp/body-t3.md
   ```

## Push Return Refs
1. Push the verified commit to:
   `git push origin HEAD:refs/heads/handoff/r11-zero-power-builds-t3`
2. Push the PR body via `body_push.sh`:
   `bash tools/pr/body_push.sh r11-zero-power-builds-t3 /tmp/body-t3.md`
   (which lands on `refs/heads/handoff-body/r11-zero-power-builds-t3`).
