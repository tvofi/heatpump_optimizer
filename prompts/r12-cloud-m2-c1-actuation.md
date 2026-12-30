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
HPO_SEAT_KEY: role=fixer group=r12-cloud-m2-c1-actuation model=inherit
- Role/Topic: `fixer` / `r12-cloud-m2-c1-actuation`
- Repository: `tvofi/heatpump_optimizer`
- Target base/head SHA: `e6494df9f1ae41f006d10eac922fbf4f9bd0d47b`
- Expected return ref(s): `refs/heads/handoff-wip/r12-cloud-m2-c1-actuation`

---

Add check **C1** from `origin/probe/pre-t-audit-lost-work-c` (`a155ae16fac410e7981ddbdb5aea7d566e504d03`, `RESULT.md`) to `tests/features_actuation.py` cleanly as ONE atomic test-only commit on top of `e6494df9f1ae41f006d10eac922fbf4f9bd0d47b` (`origin/handoff/r12-m1-final`)!

1. Fetch `--no-tags origin refs/heads/handoff/r12-m1-final` and `origin/probe/pre-t-audit-lost-work-c`, checkout `e6494df9f1ae41f006d10eac922fbf4f9bd0d47b`.
2. Read `origin/probe/pre-t-audit-lost-work-c:RESULT.md` and insert check `C1` verbatim into `tests/features_actuation.py` right before the section `'R12-SEAM-actuation-release-F: what a let-go writes'`.
3. Test-only commit — touch ZERO other files!
4. Run WHOLE (unpiped):
   - `python3 tests/features_actuation.py`
   - `python3 tests/comment_ratchet.py`
   - `python3 tests/structure.py`
   - `python3 tests/closure.py canonical` and `python3 tests/closure.py no-copies`
5. Commit with author/committer `tvofi <70032254+tvofi@users.noreply.github.com>`, include exact unpiped `rc` + verbatim last line of every script run + NOT RUN list in the commit body and status note, push ONLY to `refs/heads/handoff-wip/r12-cloud-m2-c1-actuation`, and stop cleanly.
