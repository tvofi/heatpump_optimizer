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
HPO_SEAT_KEY: role=fixer group=R13-SEAM-POWER-LOOP-2 model=pro
- Role/Topic: `fixer` / `R13-SEAM-POWER-LOOP-2`
- Repository: `tvofi/heatpump_optimizer`
- Target base/head SHA: `a8eb6e05bacb2da6925f3d3fe6d2c13d57388e21`
- Expected return ref(s): `refs/heads/handoff-wip/r13-power-loop-2`

---

# G38: R13-SEAM-POWER-LOOP, the tank on a level (critical path)

Head: a8eb6e05bacb2da6925f3d3fe6d2c13d57388e21 (refs/heads/probe/pre-t-fix-r13-power-loop names the branch). The review: refs/heads/probe/pre-t-review-r13-power-loop RESULT.md, with plants/ and the cure it tried. Push to refs/heads/handoff-wip/r13-power-loop-2.
- The blocking point: a plan held on a level leaves a small tank uncharged, and the second solve does not look. Cure as tried there: the second solve also where `dhw_breach_cost` is over 0, and the lower one ships. Failing test first, in case w04 and the six forked loops (6.1 to 8.8 K colder before, as base after).
- The sentence in the documentation on the minimum names the tank and its limit.
- Then its own null control again (57 fixtures), the 44 room forks, the landing (rpl_lead.py), and the time the second solve adds over the houses of tests/stress.py: no budget raised.
- The join with the write door and the hold ledger is not yours here: list only what the review's last paragraph says and what you see.
- Whole: features_plan, features_actuation, features_model, optimality, stress, structure, entities, doc_claims, env_drift --all, mutation_table --scope changed --max 0.
RESULT.md on refs/heads/probe/agy-g38. An Opus reviewer reads the delta.
- RESULT.md (at most 20 lines, what is not done first), BODY.md, TITLE.txt, logs/ on refs/heads/probe/agy-g38. "done" only when all of it is pushed and every script ended with rc 0; else "partial".

## Rules for this job
- Public main and the branches named here only. Nothing about security, private reports, real homes' diagnostics or dimension D15: if you meet such a point, write one neutral line "a point for the lead" and stop there.
- No pull request, no comment, no merge, no push to any ref but the two named above. Never touch the Claude orchestrator's checkout, its servers or its queues.
- Commit name hpo-fixer, mail 70032254+tvofi@users.noreply.github.com. No attribution line, no session link, no machine path in a commit or a result.
- A result without its command, its return code and its log counts as not done. One such receipt ends the trial. "Not run" is a good answer; a guess is not.
- Long runs in the background; at most one full test script at a time on the Mac, better in your cloud.
- Result: the named files, then `bridge.py complete` or a message to claude with the job's id. A first line INCOMPLETE until it is whole.

## Mandatory Rules
- Push a `PROGRESS` line to `refs/heads/probe/agy-g38` within 10 minutes of claiming and every 30 minutes thereafter.
- If your diff adds any file under `custom_components/heatpump_optimizer`, run `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` and commit its two output files.
