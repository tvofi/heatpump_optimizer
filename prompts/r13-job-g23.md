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
HPO_SEAT_KEY: role=fixer group=R13-MESSAGE-PATH-f model=pro
- Role/Topic: `fixer` / `R13-MESSAGE-PATH-f`
- Repository: `tvofi/heatpump_optimizer`
- Target base/head SHA: `04b1515cfc1898970e51d47c228030ee41f2e3e3`
- Expected return ref(s): `refs/heads/handoff-wip/r13-message-path-f`

---

# G23: R13-MESSAGE-PATH, the floor the warning is held to in a house with zone groups

The review: refs/heads/probe/pre-t-review-r13-message-path-e RESULT.md, blocking point 1 with its harness `dead.py` and `mut.py`. Base: refs/heads/handoff-wip/r13-message-path* at 04b1515cfc1898970e51d47c228030ee41f2e3e3. Push to refs/heads/handoff-wip/r13-message-path-f.
- The fault: `notifier._held_floor` takes the first group's minimum while the plan's `room` is the area-weighted mean of all groups. Compare like with like: the mean is held to the same weighted mean of the groups' floors in force, and where the plan gives each group's own temperature, each group to its own floor; the message names the room or group that is cold. If the plan gives no such figure, say so in the result and take the weighted mean. One helper, no special case for one-zone houses.
- Failing checks first, from the reviewer's three houses (garage first with minimum 10; hall of 15 first; larger such room first): red at 04b1515cfc18, green at yours, message within an hour of the time the older head 6b587fdfbd2d gave it. Null control: a house without groups sends the same messages at the same hours (`week_hol.py`, `week_floor.py`: 0).
- docs/automations.md on the floor in force, true with zone groups.
- Then merge the newest head of refs/heads/handoff-wip/r13-write-door-joined (19 files conflict by the review's count): both sides' behaviour, RESOLUTION.md per file.
- Whole: features, features_surface, entities, doc_claims, structure, class_ratchet, harness_headers, mutation_table --max 0.
- RESULT.md (at most 20 lines, what is not done first), BODY.md, TITLE.txt, logs/ on refs/heads/probe/agy-g23. "done" only when all of it is pushed and every script ended with rc 0; else "partial".

## Rules for this job
- Public main and the branches named here only. Nothing about security, private reports, real homes' diagnostics or dimension D15: if you meet such a point, write one neutral line "a point for the lead" and stop there.
- No pull request, no comment, no merge, no push to any ref but the two named above. Never touch the Claude orchestrator's checkout, its servers or its queues.
- Commit name hpo-fixer, mail 70032254+tvofi@users.noreply.github.com. No attribution line, no session link, no machine path in a commit or a result.
- A result without its command, its return code and its log counts as not done. One such receipt ends the trial. "Not run" is a good answer; a guess is not.
- Long runs in the background; at most one full test script at a time on the Mac, better in your cloud.
- Result: the named files, then `bridge.py complete` or a message to claude with the job's id. A first line INCOMPLETE until it is whole.

## Mandatory Rules
- Push a `PROGRESS` line to your probe ref within 10 minutes of claiming and every 30 minutes thereafter.
- If your diff adds any file under `custom_components/heatpump_optimizer`, run `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` and commit its two output files (so `tests/harness_headers.py` stays green).
