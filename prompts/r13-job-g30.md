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
HPO_SEAT_KEY: role=fixer group=R13-QUICK-SOLVE-f model=pro
- Role/Topic: `fixer` / `R13-QUICK-SOLVE-f`
- Repository: `tvofi/heatpump_optimizer`
- Target base/head SHA: `5adcbc5fd0599f47608dd18b95fe731cc71ae302`
- Expected return ref(s): `refs/heads/handoff-wip/r13-quick-solve-f`

---

# G30: R13-QUICK-SOLVE, five places that swallow an error

The review: refs/heads/probe/pre-t-review-r13-quick-solve-e RESULT.md, with plants.py, parts.py and cure.diff beside it. Base: 5adcbc5fd0599f47608dd18b95fe731cc71ae302. Push to refs/heads/handoff-wip/r13-quick-solve-f.
- Point 1: an error taken in any of the five places is counted in `Work.lost`, as cure.diff tries. First each place red by a check of its own (the polish, a search that fails whole, `_served_space`, the hot-water re-plan, the duty-switch pass), then the cure, then plants.py and parts.py at 0. Is there a sixth? List every `except` in optimizer.py that a solve can reach, one line each: counted, or why not.
- The cure adds lines to two measures (class_excess_loc 3, module_excess_loc 5). Pay for them by code that gets simpler, not by a raised budget and not by lines squeezed together: five equal handlers may be one.
- Point 2: a check that fails when the count in `ranked_starts` is taken out. The linprog note: say in `Work.lost` that the greedy fallback is left out by design.
- The reviewer's 192 unbroken rows must stay equal, and 57 golden scenarios.
- Merge main's closures conflict as the joiner would. Whole: features_plan, guard_pins, features, features_model, entities, structure, doc_claims, mutation_table --max 0.
- RESULT.md (at most 20 lines, what is not done first), BODY.md, TITLE.txt, logs/ on refs/heads/probe/agy-g30. "done" only when all of it is pushed and every script ended with rc 0; else "partial".

## Rules for this job
- Public main and the branches named here only. Nothing about security, private reports, real homes' diagnostics or dimension D15: if you meet such a point, write one neutral line "a point for the lead" and stop there.
- No pull request, no comment, no merge, no push to any ref but the two named above. Never touch the Claude orchestrator's checkout, its servers or its queues.
- Commit name hpo-fixer, mail 70032254+tvofi@users.noreply.github.com. No attribution line, no session link, no machine path in a commit or a result.
- A result without its command, its return code and its log counts as not done. One such receipt ends the trial. "Not run" is a good answer; a guess is not.
- Long runs in the background; at most one full test script at a time on the Mac, better in your cloud.
- Result: the named files, then `bridge.py complete` or a message to claude with the job's id. A first line INCOMPLETE until it is whole.

## Mandatory Rules
- Push a `PROGRESS` line to `refs/heads/probe/agy-g30` within 10 minutes of claiming and every 30 minutes thereafter.
- If your diff adds any file under `custom_components/heatpump_optimizer`, run `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` and commit its two output files.
