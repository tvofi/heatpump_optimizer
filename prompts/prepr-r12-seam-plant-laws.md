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
HPO_SEAT_KEY: role=fixer group=prepr-r12-seam-plant-laws model=flash_lite
- Role/Topic: `fixer` / `prepr-r12-seam-plant-laws`
- Repository: `tvofi/heatpump_optimizer`
- Expected return ref(s): `refs/heads/handoff/prepr-r12-seam-plant-laws`, `refs/heads/handoff-body/prepr-r12-seam-plant-laws`

---

You are running `prepr.sh` on `refs/heads/handoff/r12-seam-plant-laws` (`6203c7f3228eaff00cc02067d9283ff8c6447b35`, body ref `refs/heads/handoff-wip/r12-seam-plant-laws-body` `a71a28a79fea927954b8518f46a19aa8f21d47e5`).

IMPORTANT: Do NOT run `prepr.sh` against `main`! Check out a dedicated worktree directly at `origin/handoff/r12-seam-plant-laws` (`6203c7f3228eaff00cc02067d9283ff8c6447b35`) and verify `git rev-parse HEAD` matches `6203c7f322*` before running `prepr.sh`.

Steps:
1. Fetch `origin/handoff/r12-seam-plant-laws`, `origin/handoff-wip/r12-seam-plant-laws-body`, and `main`.
2. Add a temporary worktree at `origin/handoff/r12-seam-plant-laws` and export the body markdown from `origin/handoff-wip/r12-seam-plant-laws-body` to a temp file.
3. Run `tools/pr/prepr.sh` in that worktree against `origin/main` so it writes and pushes the receipt ref `refs/prepr-receipts/*` to `origin`.
4. Confirm with `git ls-remote origin "refs/prepr-receipts/*"` that the receipt ref is pushed BEFORE removing the worktree!
5. Record `state: "done"` with `pushed_refs` listing the exact receipt ref, or `state: "failed"` with the exact `prepr.sh` refusal line. Never force-push or include literal host home paths.
