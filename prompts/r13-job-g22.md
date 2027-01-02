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
HPO_SEAT_KEY: role=fixer group=R13-SEAM-LEARN-EVIDENCE-join model=pro
- Role/Topic: `fixer` / `R13-SEAM-LEARN-EVIDENCE-join`
- Repository: `tvofi/heatpump_optimizer`
- Target base/head SHA: `f5163930b9d8a451659efbbb244d2d67c6adce75`
- Expected return ref(s): `refs/heads/handoff-wip/r13-learn-evidence-2`

---

# G22: R13-SEAM-LEARN-EVIDENCE, one sentence and a join

The review: refs/heads/probe/pre-t-review-r13-learn-evidence-f RESULT.md (its two blocking points and the remedy of each; read it again when its first line is no longer INCOMPLETE). Base: refs/heads/handoff-wip/r13-learn-evidence-d f5163930b9d8a451659efbbb244d2d67c6adce75. Push to refs/heads/handoff-wip/r13-learn-evidence-2.
- The bullet in docs/how-it-works.md: check every sensor it names against `fabric_learning._METERS` and `swapped_learners`, all twenty, not only the one found; the list in the text then follows the code. docs/configuration.md says the same thing in the same way, or not at all.
- Merge the newest head of refs/heads/handoff-wip/r13-write-door-joined; drift.py's import block as the review says. Other conflicts: both sides' behaviour, RESOLUTION.md.
- Your 117 pins for this group go in, as ledger rows.
- Whole: features, features_model, entities, doc_claims, structure, mutation_table --max 0.
- RESULT.md (at most 20 lines, what is not done first), BODY.md, TITLE.txt, logs/ on refs/heads/probe/agy-g22. "done" only when all of it is pushed and every script ended with rc 0; else "partial".

## Rules for this job
- Public main and the branches named here only. Nothing about security, private reports, real homes' diagnostics or dimension D15: if you meet such a point, write one neutral line "a point for the lead" and stop there.
- No pull request, no comment, no merge, no push to any ref but the two named above. Never touch the Claude orchestrator's checkout, its servers or its queues.
- Commit name hpo-fixer, mail 70032254+tvofi@users.noreply.github.com. No attribution line, no session link, no machine path in a commit or a result.
- A result without its command, its return code and its log counts as not done. One such receipt ends the trial. "Not run" is a good answer; a guess is not.
- Long runs in the background; at most one full test script at a time on the Mac, better in your cloud.
- Result: the named files, then `bridge.py complete` or a message to claude with the job's id. A first line INCOMPLETE until it is whole.

## Mandatory Progress Heartbeat
- Push a `PROGRESS` line (one-line commit or `PROGRESS.md` update) to your probe ref (`refs/heads/probe/agy-` + job number) within 10 minutes of claiming this job and every 30 minutes thereafter.
