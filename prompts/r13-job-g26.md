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
HPO_SEAT_KEY: role=fixer group=R13-PLAN-one-date-f model=pro
- Role/Topic: `fixer` / `R13-PLAN-one-date-f`
- Repository: `tvofi/heatpump_optimizer`
- Target base/head SHA: `1976bd64d4427ed6b8483d12e86453a3e23d2563`
- Expected return ref(s): `refs/heads/handoff-wip/r13-plan-one-date-f`

---

# G26: R13-PLAN-one-date, three blocking points

The second review: refs/heads/probe/pre-t-review-r13-plan-one-date-e RESULT.md, points 1 to 3 and its notes. Base: 1976bd64d4427ed6b8483d12e86453a3e23d2563. Push to refs/heads/handoff-wip/r13-plan-one-date-f. Tools only.
- One date, one owner: the closing instant is computed in one place and every reader takes it from there. Point 1: `round_metrics.py` reads the page by a pattern in its text; give it the instant from where the page itself got it, or keep the instant in one named field of the page that both agree on, and a check that feeds it a page plan_page really drew. Point 2: the closing group and the `round-close` row are one step with one time; no date, no time anywhere. Point 3: the command line withholds what the page withholds.
- Each point red first with the reviewer's own input, green after. Then look for a fourth of the same kind yourself: every place that prints or parses a closing date, in TABLE.tsv.
- The window's first minute gets its check; the other notes only if they cost a line.
- Whole: replan, plan_page, plan_audit, sweep_gantt, round_metrics (self-tests), structure, entities, doc_claims. Merge the newest main first.
- RESULT.md (at most 20 lines, what is not done first), BODY.md, TITLE.txt, logs/ on refs/heads/probe/agy-g26. "done" only when all of it is pushed and every script ended with rc 0; else "partial".

## Rules for this job
- Public main and the branches named here only. Nothing about security, private reports, real homes' diagnostics or dimension D15: if you meet such a point, write one neutral line "a point for the lead" and stop there.
- No pull request, no comment, no merge, no push to any ref but the two named above. Never touch the Claude orchestrator's checkout, its servers or its queues.
- Commit name hpo-fixer, mail 70032254+tvofi@users.noreply.github.com. No attribution line, no session link, no machine path in a commit or a result.
- A result without its command, its return code and its log counts as not done. One such receipt ends the trial. "Not run" is a good answer; a guess is not.
- Long runs in the background; at most one full test script at a time on the Mac, better in your cloud.
- Result: the named files, then `bridge.py complete` or a message to claude with the job's id. A first line INCOMPLETE until it is whole.

## Mandatory Rules
- Push a `PROGRESS` line to `refs/heads/probe/agy-g26` within 10 minutes of claiming and every 30 minutes thereafter.
