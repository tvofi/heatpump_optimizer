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
HPO_SEAT_KEY: role=fixer group=R13-HELP-PAGE-b5 model=pro
- Role/Topic: `fixer` / `R13-HELP-PAGE-b5`
- Repository: `tvofi/heatpump_optimizer`
- Target base/head SHA: `9c94995739ceb918e219b2812da50e4a81429110`
- Expected return ref(s): `refs/heads/handoff-wip/r13-help-page-b5`

---

# G17: R13-HELP-PAGE, one blocking point (size S), then the steps above it

The review: refs/heads/probe/pre-t-review-r13-help-page-e RESULT.md, point B5 and its remedy. Base: refs/heads/handoff-wip/r13-help-page 9c94995739ceb918e219b2812da50e4a81429110. Push to refs/heads/handoff-wip/r13-help-page-b5.
- "No update has worked since {read}" must name the last update that worked, also after a press of Boost during an outage, in all rows the review names. Failing check first, on real cycles; the review's own harness must read the right time at every row, one hour later too.
- The review says yes to the raise script_runs_per_push 76 to 78 and lists the payments tried: put that list in BODY.md under "## Raise justification" with the line "Payments tried:".
- Then merge the new head up through refs/heads/handoff-wip/r13-help-page-2, -3 and -4, each to a new ref ending in b5. A conflict: both sides' behaviour, read back against both parents.
- Whole at each of the four heads: help_checks, entities, structure, doc_claims; features_surface at the last.
- RESULT.md (at most 20 lines, what is not done first), BODY.md, TITLE.txt, logs/ on refs/heads/probe/agy-g17. "done" only when all of it is pushed and every script ended with rc 0; else "partial".

## Rules for this job
- Public main and the branches named here only. Nothing about security, private reports, real homes' diagnostics or dimension D15: if you meet such a point, write one neutral line "a point for the lead" and stop there.
- No pull request, no comment, no merge, no push to any ref but the two named above. Never touch the Claude orchestrator's checkout, its servers or its queues.
- Commit name hpo-fixer, mail 70032254+tvofi@users.noreply.github.com. No attribution line, no session link, no machine path in a commit or a result.
- A result without its command, its return code and its log counts as not done. One such receipt ends the trial. "Not run" is a good answer; a guess is not.
- Long runs in the background; at most one full test script at a time on the Mac, better in your cloud.
- Result: the named files, then `bridge.py complete` or a message to claude with the job's id. A first line INCOMPLETE until it is whole.
