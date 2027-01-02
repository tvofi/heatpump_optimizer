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
HPO_SEAT_KEY: role=fixer group=R13-TIMED-WISH-3 model=pro
- Role/Topic: `fixer` / `R13-TIMED-WISH-3`
- Repository: `tvofi/heatpump_optimizer`
- Target base/head SHA: `398e8a0072990a190b066073cb9b76f2d8335a6f`
- Expected return ref(s): `refs/heads/handoff-wip/r13-timed-wish-3`

---

# G32: R13-TIMED-WISH, two small points

The review: refs/heads/probe/pre-t-review-r13-timed-wish-2 RESULT.md, b1, b2, n1, n2, with its scripts/. Base: 398e8a0072990a190b066073cb9b76f2d8335a6f. Push to refs/heads/handoff-wip/r13-timed-wish-3.
- b1: the sentence in docs/configuration.md and the comment at const.py:921 say what the code does; look for the same words anywhere else.
- b2: after a refused sign-in the set-up is tried again only while something is owed that it can give back: once the hand-back has run and no key registered `stale=True` is left, it stops. Red first with the review's run (61 set-ups in 150 minutes, pump held off, mode and flow steered), and in four houses: no tank, a space pump, a power switch alone, a combi tank. After the cure: 1 or 2 set-ups, and everything still armed is given back at the next start that succeeds: show that too.
- n1: a stored end that reads as null is dropped, with Away off, as the design says. n2: one line for the release note, in BODY.md.
- One owner per fact: the plan-revision carry for this group is in the prompt's second half; build what touches these lines, name the rest as not built.
- Whole: features, features_actuation, features_cycle, entities, dst_checks in its time zone, structure, doc_claims, guard_pins, mutation_table --max 0.

## The carry

From the second look at the plan for facts with two owners (2 January 2027; read at 398e8a007299, not run). If the branch is already approved, this goes to R13-ONE-FACT-ONE-OWNER and holds nothing.
- The plan's row boost-hours says the card reads the published limit. The branch publishes none and does not touch the card: BOOST_MAX_MIN is 480, the pills end at 8, and services.yaml has max 480, beside const.BOOST_MAX_HOURS. Least cure: compare the three with const in tests/features_surface.py. Control: const at 6 hours turns it red.
- wishes.py:23-24 types "space" and "dhw" a fourth time (boost.py, manual_plan.py, heat_energy.py). Import them from one of these, or let the others import them from wishes.py.

- RESULT.md (at most 20 lines, what is not done first), BODY.md, TITLE.txt, logs/ on refs/heads/probe/agy-g32. "done" only when all of it is pushed and every script ended with rc 0; else "partial".

## Rules for this job
- Public main and the branches named here only. Nothing about security, private reports, real homes' diagnostics or dimension D15: if you meet such a point, write one neutral line "a point for the lead" and stop there.
- No pull request, no comment, no merge, no push to any ref but the two named above. Never touch the Claude orchestrator's checkout, its servers or its queues.
- Commit name hpo-fixer, mail 70032254+tvofi@users.noreply.github.com. No attribution line, no session link, no machine path in a commit or a result.
- A result without its command, its return code and its log counts as not done. One such receipt ends the trial. "Not run" is a good answer; a guess is not.
- Long runs in the background; at most one full test script at a time on the Mac, better in your cloud.
- Result: the named files, then `bridge.py complete` or a message to claude with the job's id. A first line INCOMPLETE until it is whole.

## Mandatory Rules
- Push a `PROGRESS` line to `refs/heads/probe/agy-g32` within 10 minutes of claiming and every 30 minutes thereafter.
- If your diff adds any file under `custom_components/heatpump_optimizer`, run `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` and commit its two output files.
