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
HPO_SEAT_KEY: role=fixer group=r12-cloud-brc-small-rad model=inherit
- Role/Topic: `fixer` / `r12-cloud-brc-small-rad`
- Repository: `tvofi/heatpump_optimizer`
- Target base/head SHA: `f24cf262ab6f829b5e3bc269699020f3df1e315d`
- Expected return ref(s): `refs/heads/handoff-wip/r12-cloud-brc-small-rad`

---

Restore or account for `main`'s removed check `'Small radiators that need 47.8 C water keep the rooms as warm under a hot-water limit'` (`tests/features_dhw.py:783` on `main`, removed in merge `7b86f1bdf1`) on top of `refs/heads/handoff-wip/r12-brc-ckpt2` (`f24cf262ab6f829b5e3bc269699020f3df1e315d`)!

1. Fetch `--no-tags origin refs/heads/handoff-wip/r12-brc-ckpt2`, `origin/main` (`5f85c2f1743fcf3e5db7ce83e10010721040c5d1`), and `origin/probe/pre-t-audit-lost-work-c`, checkout `f24cf262ab6f829b5e3bc269699020f3df1e315d`.
2. Inspect `origin/main:tests/features_dhw.py` around line 783 (`'Small radiators that need 47.8 C water keep the rooms as warm under a hot-water limit'`) and `origin/probe/pre-t-audit-lost-work-c:RESULT.md`.
3. Check whether an existing check in `tests/features_dhw.py` at `f24cf262ab` already covers a small-radiator house under a hot-water limit; if NOT (or to be 100% thorough), bring the check back cleanly into `tests/features_dhw.py` with the measured value the layered store gives and a concise comment stating the reason!
4. Run WHOLE (unpiped):
   - `python3 tests/features_dhw.py`
   - `python3 tests/comment_ratchet.py`
   - `python3 tests/closure.py canonical` and `python3 tests/closure.py no-copies`
5. Commit with author/committer `tvofi <70032254+tvofi@users.noreply.github.com>` (do NOT touch `tests/structure_budgets.json`, `VERSION`, `manifest.json`, `RELEASE_NOTES.md`), include exact unpiped `rc` + verbatim last line + NOT RUN list + exact note for the disappeared-checks list in the commit body and status note, push ONLY to `refs/heads/handoff-wip/r12-cloud-brc-small-rad`, and stop cleanly.
