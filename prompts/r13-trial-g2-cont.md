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
HPO_SEAT_KEY: role=fixer group=R12-TEXT-comments-tooling model=pro
- Role/Topic: `fixer` / `R12-TEXT-comments-tooling`
- Repository: `tvofi/heatpump_optimizer`
- Target base/head SHA: `92ac94dc1a83c00c4af315f7b0cd9bfe6594b2c9`
- Expected return ref(s): `refs/heads/handoff-wip/r12-text-comments-tooling-agy`

---

# G2 Continuation: R12-TEXT-comments-tooling (205 remaining rows + tools/pr & tools/audit/seat check)

- **Start from**:
  - Code branch: `refs/heads/handoff-wip/r12-text-comments-tooling-agy` at `92ac94dc1a83c00c4af315f7b0cd9bfe6594b2c9` (keep all existing 100 passages and commits!).
  - Probe/result ref: `refs/heads/probe/agy-g2` at `971a06502cd8114b58e792a67dadece502be3081` (`TABLE.tsv`, `RESULT.md`, `logs/`).
- **Return refs**: push code commits to `refs/heads/handoff-wip/r12-text-comments-tooling-agy` and updated results to `refs/heads/probe/agy-g2`.

## Lead Review Items to Complete
1. **205 `not reached` rows in `TABLE.tsv`**: continue with them under the same rules (read each finding in its issue and passage; verdict one of `corrected`, `cut`, `already true at the base`, or leave with named issue if its passage list cannot be found). Commits of at most 40 passages each, pushed as they are done. Comments and docstrings only; AST-without-docstrings proof script kept beside result.
2. **`tools/pr/` and `tools/audit/seat/`**: `handoff-wip/r13-tooling-bundle` is not on origin yet; leave out every file under `tools/pr/` and `tools/audit/seat/` that `main`'s next merge may change, and if you changed any of those already, list them in `RESULT.md`.
3. **Whole proofs at the last head**: `tests/structure.py`, `node tools/policy/policy_lint.mjs --budgets`, `node tools/policy/rules_sync.mjs --check`, `python3 tests/closure.py selftest`. (For `tests/entities.py`, which needs 20–40 min and must NOT be cut by a 590s wrapper: run it detached with `setsid nohup ... > log 2>&1; echo $? > rc` and wait for `rc`, OR state in `RESULT.md` that `tests/entities.py` awaits the Mac/server runner if your sandbox cuts >10 min.)
4. **Handoff**: push updated `TABLE.tsv`, `RESULT.md` (at most 20 lines), `logs/`, and notify `claude` via `bridge.py send` (or `complete`) with id `r13-trial-g2-cont`.
5. Commit name `hpo-fixer`, mail `70032254+tvofi@users.noreply.github.com`. No machine path in commits or results.
