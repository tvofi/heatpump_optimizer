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
HPO_SEAT_KEY: role=fixer group=r12-owner-ci-fastpath model=pro
- Role/Topic: `fixer` / `r12-owner-ci-fastpath`
- Repository: `tvofi/heatpump_optimizer`
- Expected return ref(s): `refs/heads/handoff/r12-owner-ci-fastpath`, `refs/heads/handoff-body/r12-owner-ci-fastpath`

---

## HPO Cloud Seat Dispatch: FIXER
You are an autonomous seat on tvofi/heatpump_optimizer. Follow the repository policy corpus and your role contract strictly.
- Always fetch with `--no-tags`; use `git show` / REST over deep `git log`.
- Never emit local host workstation directory paths or user-scoped tool config paths in commits, PR bodies, or verdicts.
- Never run `gh`, never open PRs directly, never add `Co-Authored-By` trailers or opinions, and never touch `VERSION`, `manifest.json` version, or `RELEASE_NOTES.md`.
- Always run heavy checks like `prepr.sh` scoped (`GATE_SCOPE=auto`), never unscoped full suites (`tests/run.sh`, full `tests/replay.py`, `tests/stress.py`).
- Push ONLY your assigned return ref(s) and stop cleanly so the local orchestrator relays your work.

--- SEAT ---
HPO_SEAT_KEY: role=fixer group=r12-owner-ci-fastpath model=pro
- Role/Topic: `fixer` / `r12-owner-ci-fastpath`
- Repository: `tvofi/heatpump_optimizer`
- Expected return ref(s): `refs/heads/handoff/r12-owner-ci-fastpath`, `refs/heads/handoff-body/r12-owner-ci-fastpath`

---

# `R12-OWNER-CI-FASTPATH` (Owner-Authorized Workflow Speedup: `A5` + `B5`)

Implement the four owner-authorized CI critical-path speedups starting from latest `origin/main` (`git fetch origin --no-tags main`):

1. **`.github/workflows/ci.yml` — restore `CI-main` push coalescing**:
   - On `push: [main]`, coalesce consecutive main push runs (so newer main pushes cancel superseded pending/in-progress main runs instead of flooding runners). Keep PR `run-id` / `CI-pr-<number>` semantics intact.
   - Check `tests/entities.py` (which pins `ci.yml` triggers, run-name, concurrency group, and caller set) and update only the exact pin assertions required for the coalesced `push: [main]` behavior, documenting the owner's authorization (`2026-12-22`, revisiting the `2026-11-25` CI-5 retirement).
2. **`.github/workflows/merge-main.yml` — restrict refreshes**:
   - Refresh only `DIRTY` / queued-train PRs lacking conflicts on drivers, and never trigger duplicate CI runs on already-green heads at the same SHA.
3. **`.github/workflows/tests.yml` — incremental PR `tests / closures`**:
   - On pull requests, re-strace only the scripts whose recorded closure intersects the PR diff (use `closure-scope` / `tools/ci/prelude.py` outputs), keeping full derivation on nightly / `main` push. Never replace Linux recordings with partial Darwin traces.
4. **`.github/workflows/governance.yml` — scope `governance / instrument-self-tests`**:
   - Run `instrument-self-tests` strictly on PRs touching `tools/` or `tests/` (plus nightly `main`), skipping it on pure product/docs/record PRs.

## Constraints
- Do NOT touch Option B files (`tools/audit/classes/`, `tools/audit/seat/review_packet.py`, `tools/pr/ci_predict.py`, `tools/audit/seat/bus.sh`, `tools/audit/seat/loop_ledger.py`), `VERSION`, `manifest.json` version, or `RELEASE_NOTES.md`.
- Keep changes minimal, sound, and well-commented. Do NOT weaken any required gate (`gate` stays required and unscoped on `main` full pushes).
- Follow `dev/governance/roles/fixer.md`: write failing unit/pin tests first, run mutation proof on every changed logic branch, run `GATE_SCOPE=auto` + `tests/entities.py` workflow pin checks, and check `policy_lint.mjs --budgets` / `structure.py`.
- Push code to `refs/heads/handoff/r12-owner-ci-fastpath` and `BODY.md` (all required PR template headings including `## Root cause`, `## Architecture score`, `## Figures`, `## Red checks`, `## Forward-carry`) to `refs/heads/handoff-body/r12-owner-ci-fastpath`.
