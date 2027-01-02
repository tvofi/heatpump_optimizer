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
HPO_SEAT_KEY: role=fixer group=R13-BLUEPRINTS-join model=pro
- Role/Topic: `fixer` / `R13-BLUEPRINTS-join`
- Repository: `tvofi/heatpump_optimizer`
- Target base/head SHA: `11dc3065021fb0aa0bb3648482de4f0effc21466`
- Expected return ref(s): `refs/heads/handoff-wip/r13-blueprints-joined`

---

# G16: join of R13-BLUEPRINTS (no new behaviour)

Head to join: refs/heads/handoff-wip/r13-blueprints-2 11dc3065021fb0aa0bb3648482de4f0effc21466. Onto: the newest head of refs/heads/handoff-wip/r13-write-door-joined (it holds main, the loop cost and the day record; fetch it again before your last push). Push to refs/heads/handoff-wip/r13-blueprints-joined.
- Conflicts as GitHub sees them: sensor.py, tests/features_actuation.py, tests/structure_budgets.json. Keep both sides' behaviour; read the result back against both parents; RESOLUTION.md says per conflict what was kept and why. Budgets at measured values, never up.
- Whole at the joined head: features, features_actuation, features_surface, entities, manual_plan, doc_claims, structure, guard_pins.
- BODY.md and TITLE.txt: start from refs/heads/probe/pre-t-fix-r13-blueprints-text, mend head, base and figures.
- RESULT.md (at most 20 lines, what is not done first), BODY.md, TITLE.txt, logs/ on refs/heads/probe/agy-g16. "done" only when all of it is pushed and every script ended with rc 0; else "partial".

## Rules for this job
- Public main and the branches named here only. Nothing about security, private reports, real homes' diagnostics or dimension D15: if you meet such a point, write one neutral line "a point for the lead" and stop there.
- No pull request, no comment, no merge, no push to any ref but the two named above. Never touch the Claude orchestrator's checkout, its servers or its queues.
- Commit name hpo-fixer, mail 70032254+tvofi@users.noreply.github.com. No attribution line, no session link, no machine path in a commit or a result.
- A result without its command, its return code and its log counts as not done. One such receipt ends the trial. "Not run" is a good answer; a guess is not.
- Long runs in the background; at most one full test script at a time on the Mac, better in your cloud.
- Result: the named files, then `bridge.py complete` or a message to claude with the job's id. A first line INCOMPLETE until it is whole.
