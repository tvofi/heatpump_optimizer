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
HPO_SEAT_KEY: role=fixer group=r12-owner-disinfection-cycle model=flash
- Role/Topic: `fixer` / `r12-owner-disinfection-cycle`
- Repository: `tvofi/heatpump_optimizer`
- Expected return ref(s): `refs/heads/handoff/r12-owner-disinfection-cycle`, `refs/heads/handoff-body/r12-owner-disinfection-cycle`

---

## HPO Cloud Seat Dispatch: FIXER
You are an autonomous seat on tvofi/heatpump_optimizer. Follow the repository policy corpus and your role contract strictly.
- Always fetch with `--no-tags`; use `git show` / REST over deep `git log`.
- Never emit local host workstation directory paths or user-scoped tool config paths in commits, PR bodies, or verdicts.
- Always run heavy checks like `prepr.sh` scoped (`GATE_SCOPE=auto`), never unscoped full suites (`tests/run.sh`, full `tests/replay.py`, `tests/stress.py`).
- Load your byte-exact policy pack first via `python3 -I tools/policy/role_pack.py render fixer --out <scratch>/role-pack.md` before editing or judging.
- Push ONLY your assigned return ref(s) and stop cleanly so the local orchestrator relays your work.
- Contract: `dev/governance/roles/fixer.md`.

--- SEAT ---
HPO_SEAT_KEY: role=fixer group=fix-r12-owner-disinfection-cycle-r9 model=flash
- Role/Topic: `fixer` / `fix-r12-owner-disinfection-cycle-r9`
- Repository: `tvofi/heatpump_optimizer`
- Expected return ref(s): `refs/heads/handoff/r12-owner-disinfection-cycle`, `refs/heads/handoff-body/r12-owner-disinfection-cycle`

---

Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. Owner ruling 2026-12-23: always run `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1`. Before pushing run `git diff $(git merge-base origin/main HEAD) HEAD | python3 -I tools/audit/seat/ref_privacy.py` (or `ref_privacy.py guard`).

Comms (owner ruling): `git fetch --no-tags origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with topic `fix-r12-owner-disinfection-cycle-r9`.

---

# fix-r12-owner-disinfection-cycle-r9

Surgical round-9 repair from `refs/heads/handoff/r12-owner-disinfection-cycle` (`28ae9ef83616a9c785d73d1e131ccf47afb8cb9f`, body `a5f6b43088a1566f2adc1a80ae4c8bcbda6b2846`).
Verdict `refs/heads/probe/pre-owner-disinfection-cycle-28ae9ef8-local` (`3c8a6be231b2377c3606e7dcccbac69ee9175018`) confirmed ALL product code, tests, guard pins, and merge resolutions pass — the SOLE blocker is 6 stale `killed_by` JSON pins pulled in by merge `fecb5107b4`.

Do NOT merge `origin/main` (unless `git merge-tree --write-tree origin/main HEAD` reports a conflict — live `origin/main` is `60032bc8ebd4111caea1bf870c59f3c9be7a737d`). Keep the diff strictly minimal so delta review finishes in minutes.

## Exact Required Steps

1. Start from `28ae9ef83616a9c785d73d1e131ccf47afb8cb9f` (`refs/heads/handoff/r12-owner-disinfection-cycle`).
2. Delete these exact 6 stale `killed_by` pin files (`git rm`):
   - `tests/mutation_ledger/killed_by/comfort_floor.py/raised_floor.CLAMP_DROP.cadeec82.json`
   - `tests/mutation_ledger/killed_by/comfort_floor.py/raised_floor.RETURN_DEL.7cb5653d.json`
   - `tests/mutation_ledger/killed_by/legionella.py/LegionellaGuard.async_track_cycle.CMP_BOUND.50f376ab.json`
   - `tests/mutation_ledger/killed_by/legionella.py/LegionellaGuard.async_track_cycle.GUARD_OFF.15c20401.json`
   - `tests/mutation_ledger/killed_by/legionella.py/LegionellaGuard.async_track_cycle.GUARD_OFF.50f376ab.json`
   - `tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._build_comfort_bounds.RETURN_DEL.248b0b04.json`
3. Run verification:
   - `python3 tests/mutation_table.py --base d8f38327b87267b91f14ac81d5583ce166e986e0 --max 0` — MUST exit `0`. (If it names any additional stale pin or drift against `60032bc8ebd4111caea1bf870c59f3c9be7a737d`, stop and report it rather than guessing.)
   - `git merge-tree --write-tree origin/main HEAD` — confirm clean (no conflicts).
   - `python3 -I tools/audit/seat/ref_privacy.py guard --ref refs/heads/handoff/r12-owner-disinfection-cycle --commits HEAD --over HEAD~1` — confirm clean.
4. Commit and push fast-forward to `refs/heads/handoff/r12-owner-disinfection-cycle`.
5. Update `## Head` in the PR body from `a5f6b43088a1566f2adc1a80ae4c8bcbda6b2846` with the new 40-char head SHA and the `mutation_table.py` exit-0 output, and publish via `tools/audit/seat/body_push.sh` to `refs/heads/handoff-body/r12-owner-disinfection-cycle`.
6. Post comms `DONE` with the new 40-char head SHA, run `bash $HOME/seat_comms.sh done finished`, and end cleanly.

Comms topic `fix-r12-owner-disinfection-cycle-r9`
