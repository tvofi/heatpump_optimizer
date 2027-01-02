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
HPO_SEAT_KEY: role=fixer group=R13-CALENDAR-AND-SMALL-2 model=pro
- Role/Topic: `fixer` / `R13-CALENDAR-AND-SMALL-2`
- Repository: `tvofi/heatpump_optimizer`
- Target base/head SHA: `163c491bc426ebf288bd3a6d9e6b861b8fc87a2b`
- Expected return ref(s): `refs/heads/handoff-wip/r13-calendar-and-small-2`

---

# G39: R13-CALENDAR-AND-SMALL, two points

Head: 163c491bc426ebf288bd3a6d9e6b861b8fc87a2b on refs/heads/handoff-wip/r13-calendar-and-small-2; push to it, fast-forward. The review: refs/heads/probe/pre-t-review-r13-calendar-and-small RESULT.md, blocking points 1 and 2, note 4.
- The calendar shows no plan that is no longer in force: the gate every plan entity has (PLAN_IN_FORCE, one owner, in the branch already) AND no events from `async_get_events` where `has_plan` is false. A check that reads both the state and the events, red first: Off for two hours, a plan too old, a restart before the first plan.
- The README's list of what is off by default and why: one sentence, true for the calendar.
- Whole: features_surface, features_plan, entities, doc_claims, structure, guard_pins, mutation_table --scope changed --max 0.
RESULT.md on refs/heads/probe/agy-g39, at most 15 lines.
- RESULT.md (at most 20 lines, what is not done first), BODY.md, TITLE.txt, logs/ on refs/heads/probe/agy-g39. "done" only when all of it is pushed and every script ended with rc 0; else "partial".

## Rules for this job
- Public main and the branches named here only. Nothing about security, private reports, real homes' diagnostics or dimension D15: if you meet such a point, write one neutral line "a point for the lead" and stop there.
- No pull request, no comment, no merge, no push to any ref but the two named above. Never touch the Claude orchestrator's checkout, its servers or its queues.
- Commit name hpo-fixer, mail 70032254+tvofi@users.noreply.github.com. No attribution line, no session link, no machine path in a commit or a result.
- A result without its command, its return code and its log counts as not done. One such receipt ends the trial. "Not run" is a good answer; a guess is not.
- Long runs in the background; at most one full test script at a time on the Mac, better in your cloud.
- Result: the named files, then `bridge.py complete` or a message to claude with the job's id. A first line INCOMPLETE until it is whole.

## Mandatory Rules
- Push a `PROGRESS` line to `refs/heads/probe/agy-g39` within 10 minutes of claiming and every 30 minutes thereafter.
- If your diff adds any file under `custom_components/heatpump_optimizer`, run `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` and commit its two output files.
