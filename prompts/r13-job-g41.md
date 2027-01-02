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
HPO_SEAT_KEY: role=fixer group=R13-SEAM-FEEDS-f1 model=pro
- Role/Topic: `fixer` / `R13-SEAM-FEEDS-f1`
- Repository: `tvofi/heatpump_optimizer`
- Target base/head SHA: `3964a994e2f81138dda558ebde94f7f15356d5df`
- Expected return ref(s): `refs/heads/handoff-wip/r13-seam-feeds-f1`

---

# G41: R13-SEAM-FEEDS, the last block: a made-up forecast outlives the reading it copies

Head: 3964a994e2f81138dda558ebde94f7f15356d5df (branch: refs/heads/handoff-wip/r13-seam-feeds*, the newest at that sha). The review in full: refs/heads/probe/pre-t-review-r13-seam-feeds-2, item 1. Frost protection: this one comes before your other repairs.

1. In weather_feed.py `current_c` the rows made up from the entity's own temperature (`fabricated`, when no forecast ever came) count as "the row covering now". Without an outdoor sensor, with an empty first reply at 6 C and then a silent entity, the head reads 6.0 C for up to 48 hours and lets the pump stop; v12.0.0 holds. Cure, tried by the reviewer: `current_c` skips the covering row while `self.fabricated`, so it reads the entity or nothing.
2. Test first, red at the head, green after: an empty first reply and a silent entity, for EACH of the four readers (frost hold, tank stop, Outdoor Temperature sensor, stored sample) at +1, +24 and +47 h; and the first fetch raising with the entity answering to +20 h.
3. Body: the score and coord_footprint as measured at the new head; the sentence under "Since eae08981da66" is then true.
4. Do NOT join main now; that is one job of its own after today's release.

Whole scripts: features_inputs, features, entities, structure, doc_claims, physics_metamorphic; the sixteen-house null control of the body. Push to refs/heads/handoff-wip/r13-seam-feeds-f1; RESULT.md, BODY.md and logs with exit codes and count lines on refs/heads/probe/agy-g41.
- RESULT.md (at most 20 lines, what is not done first), BODY.md, TITLE.txt, logs/ on refs/heads/probe/agy-g41. "done" only when all of it is pushed and every script ended with rc 0; else "partial".

## Rules for this job
- Public main and the branches named here only. Nothing about security, private reports, real homes' diagnostics or dimension D15: if you meet such a point, write one neutral line "a point for the lead" and stop there.
- No pull request, no comment, no merge, no push to any ref but the two named above. Never touch the Claude orchestrator's checkout, its servers or its queues.
- Commit name hpo-fixer, mail 70032254+tvofi@users.noreply.github.com. No attribution line, no session link, no machine path in a commit or a result.
- A result without its command, its return code and its log counts as not done. One such receipt ends the trial. "Not run" is a good answer; a guess is not.
- Long runs in the background; at most one full test script at a time on the Mac, better in your cloud.
- Result: the named files, then `bridge.py complete` or a message to claude with the job's id. A first line INCOMPLETE until it is whole.

## Mandatory Rules
- Push a `PROGRESS` line to `refs/heads/probe/agy-g41` within 10 minutes of claiming and every 30 minutes thereafter.
- If your diff adds any file under `custom_components/heatpump_optimizer`, run `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` and commit its two output files.
