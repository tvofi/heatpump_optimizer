## HPO Cloud Seat Dispatch (fixer / r11-outside-cop-source-card-4282-repair-c)
- Repository: `tvofi/heatpump_optimizer` (pass `--no-tags` on git fetches; use `git show` / REST over deep `git log`)
- Always run heavy checks like `prepr.sh` scoped (`GATE_SCOPE=auto`), never unscoped full suites.
- Pull request: `#4282`
- Target base/head SHA: `274c1e11d855904dd967f0f374c84718f06f205a`
- Expected return ref(s): `refs/heads/handoff/r11-outside-cop-source-card-4282-repair-c`, `refs/heads/handoff-body/r11-outside-cop-source-card-4282-repair-c`
- Never emit local host home paths in commits, PR bodies, or verdicts.
- Push ONLY your assigned return ref(s) and stop cleanly so the local orchestrator (`relayloop` / `agy_wake.sh`) relays your work.

---

# Task: fix-4282-repair-c (`R11-OUTSIDE-COP-SOURCE-CARD`, PR #4282)

Supersedes stalled `fix-4282-repair-b` (>90m with no return push). Merge `origin/main` cleanly if needed, fix ALL 6 failing CI checks on PR `#4282`, answer `## Red checks`, and push verified code + body refs.

## Exact Git Setup
1. Fetch `origin/main` and `#4282` head commit cleanly (ALWAYS `--no-tags`, NEVER `--depth=1`):
   ```bash
   git fetch origin --no-tags main 274c1e11d855904dd967f0f374c84718f06f205a
   ```
   Check out a detached worktree at `274c1e11d855904dd967f0f374c84718f06f205a` (`origin/fix/r11-outside-cop-source-card`).
2. Merge `origin/main` (`a4dd3e429c2ba41c8ae7ddbedee0f5fda6f4f7c9` or latest `origin/main`) cleanly if needed (`claimnotes` installed; keep `tests/golden/claimed_drift.txt` byte-identical to `origin/main` if `#4282` claims none, or `# claims-for: 10.4.6` retaining ONLY `#4282`'s own claims).

## Repair ALL 6 Failing Checks on `#4282`
Inspect `gh run view 49178360000 --repo tvofi/heatpump_optimizer --log-failed` (or per-job logs for `tests / fast (3.14, 1/4)`, `3/4`, `4/4`, `tests / replay`, `tests / mutation`, `tests / mutation-autofix`) and fix every failure cleanly without silently raising budgets:
1. `tests / mutation` & `tests / mutation-autofix`: `sensor.py:1783 GUARD_OFF` survivor / guard invariant.
2. `tests / fast (3.14, 1/4)`: `tests/entities.py` `STRAY [('sensor.py', 'extra_state_attributes', 'CONF_COP_SCALE')]`.
3. `tests / fast (3.14, 3/4)`: `tests/doc_claims.py` 40-word comment ratchet on `tests/card.mjs` & `tests/features_surface.py`.
4. `tests / fast (3.14, 4/4)`: `tests/structure.py` `module_excess_loc 21591` ratchet (pay down excess LOC cleanly; never silently widen budget).
5. `tests / replay`: inspect and fix any replay failure caused by `#4282` or stale base.

## Update PR Body (`## Red checks`) & Fast Checks Only
1. Fetch PR `#4282` body (`gh pr view 4282 --repo tvofi/heatpump_optimizer --json body -q .body > /tmp/body-4282.md`).
2. Update `/tmp/body-4282.md` with `## Head` and explicit `## Red checks` answers clearing `RED unanswered #4282` (including `gate` and root-cause explanation per `dev/governance/rules/defect-root-cause.md`). Keep all required `checkPrBody` headings intact.
3. **IMPORTANT FOR SPEED — RUN ONLY FAST TARGETED CHECKS**:
   ```bash
   python3 tests/structure.py
   PYTHONPATH=tests/hastub python3 tests/doc_claims.py
   PYTHONPATH=tests/hastub python3 tests/entities.py
   # plus targeted sensor/card/replay script checks and mutant_run.py --diff on changed lines only
   PYTHONPATH=tests/hastub:tests:custom_components PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1 bash tools/pr/prepr.sh /tmp/body-4282.md
   ```
   **EXPLICITLY FORBIDDEN**: Do NOT run full `tests/run.sh`, `tests/stress.py`, or unscoped `prepr.sh` (without `PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1`)!

## Push Return Refs
1. Push repaired commit to:
   `git push origin HEAD:refs/heads/handoff/r11-outside-cop-source-card-4282-repair-c`
2. Push updated PR body via `body_push.sh`:
   `bash tools/pr/body_push.sh r11-outside-cop-source-card-4282-repair-c /tmp/body-4282.md`
   (which lands on `refs/heads/handoff-body/r11-outside-cop-source-card-4282-repair-c`).
