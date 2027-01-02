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
HPO_SEAT_KEY: role=fixer group=R13-FIX-FREQ-SPLIT-6 model=pro
- Role/Topic: `fixer` / `R13-FIX-FREQ-SPLIT-6`
- Repository: `tvofi/heatpump_optimizer`
- Target base/head SHA: `22d6a213f683e595dd8dc0ce8a57decf6fd26566`
- Expected return ref(s): `refs/heads/handoff-wip/r13-freq-split-6`

---

# G31: R13-FIX-FREQ-SPLIT, two tried lines and a join

The review: refs/heads/probe/pre-t-review-r13-freq-split-5 RESULT.md (merge at 22d6a213f683e595dd8dc0ce8a57decf6fd26566), with repair.patch, g.py, capped.py, a.py, e.py, late.py beside it. Push to refs/heads/handoff-wip/r13-freq-split-6.
- Its point 2: where nothing of ours is commanded, `due` takes the number's own reading, as repair.patch tries. Red first with g.py (84, 54 and 74 minutes over the cap), then the patch, then the same scripts: no row worse than at 22d6a213f683 but the ones the review names. A reading that is missing, a fault code or stale lowers nothing.
- Its point 5: publish the harness of the 240 houses under dev/audit/harnesses/ if it is at hand, else the body names no figure from it.
- Then merge the newest head of refs/heads/handoff-wip/r13-write-door-joined (af587d87d7a3). RESOLUTION.md per conflict.
- Whole: features, features_actuation, features_cycle, features_surface, entities, structure, doc_claims, guard_pins, harness_headers, mutation_table --max 0.
- RESULT.md (at most 20 lines, what is not done first), BODY.md, TITLE.txt, logs/ on refs/heads/probe/agy-g31. "done" only when all of it is pushed and every script ended with rc 0; else "partial".

## Rules for this job
- Public main and the branches named here only. Nothing about security, private reports, real homes' diagnostics or dimension D15: if you meet such a point, write one neutral line "a point for the lead" and stop there.
- No pull request, no comment, no merge, no push to any ref but the two named above. Never touch the Claude orchestrator's checkout, its servers or its queues.
- Commit name hpo-fixer, mail 70032254+tvofi@users.noreply.github.com. No attribution line, no session link, no machine path in a commit or a result.
- A result without its command, its return code and its log counts as not done. One such receipt ends the trial. "Not run" is a good answer; a guess is not.
- Long runs in the background; at most one full test script at a time on the Mac, better in your cloud.
- Result: the named files, then `bridge.py complete` or a message to claude with the job's id. A first line INCOMPLETE until it is whole.

## Mandatory Rules
- Push a `PROGRESS` line to `refs/heads/probe/agy-g31` within 10 minutes of claiming and every 30 minutes thereafter.
- If your diff adds any file under `custom_components/heatpump_optimizer`, run `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` and commit its two output files.
