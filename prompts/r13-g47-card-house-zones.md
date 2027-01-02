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
HPO_SEAT_KEY: role=fixer group=R13-CARD-HOUSE-ZONES model=pro
- Role/Topic: `fixer` / `R13-CARD-HOUSE-ZONES`
- Repository: `tvofi/heatpump_optimizer`
- Target base/head SHA: `1cc8529dce74`
- Expected return ref(s): `refs/heads/handoff-wip/r13-card-house-zones-agy`

---

# G47-4: build R13-CARD-HOUSE-ZONES

- **Base**: `1cc8529dce74` (house card) joined with `refs/heads/handoff-wip/r13-nzone-publish-agy` (`29bf5b4a4d4c56dc4bc2a069ee1e55f96d343c14`, or `r13-nzone-publish-2` if landed).
- **Group**: `R13-CARD-HOUSE-ZONES` in `origin/handoff/audit-r13-roster:dev/programme/rosters/wave-r13-groups.json`, PoC at `refs/heads/probe/pre-t-poc-r13-card-zones`.
- **Push**: `refs/heads/handoff-wip/r13-card-house-zones-agy` and `refs/heads/probe/agy-g47-card-house-zones` (`RESULT.md` <=20 lines, `BODY.md`, `TITLE.txt`, `logs/`).
- **Rules**: `dev/governance/roles/fixer.md` on `origin/main`. One source of truth: card reads what integration publishes. All 6 languages. Run `plan_view.py`, `node tests/card.mjs`, `node tests/card_drift.mjs`, `tests/features_surface.py`, `tests/entities.py`, `tests/structure.py`, `tests/doc_claims.py`. Commit author `hpo-fixer <70032254+tvofi@users.noreply.github.com>`, no machine paths. Push `PROGRESS` within 10 min and every 30 min.
