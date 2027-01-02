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
HPO_SEAT_KEY: role=fixer group=R13-SEAM-STEP-PASS-joined model=pro
- Role/Topic: `fixer` / `R13-SEAM-STEP-PASS-joined`
- Repository: `tvofi/heatpump_optimizer`
- Target base/head SHA: `d8cb414b84bde148b48dd60f5c19b8a7ff3d11c7`
- Expected return ref(s): `refs/heads/handoff-wip/r13-step-pass-joined`

---

# G42: R13-SEAM-STEP-PASS, one repair, then the join (critical path: before every other job)

Head: d8cb414b84bde148b48dd60f5c19b8a7ff3d11c7 (refs/heads/handoff-wip/r13-step-pass*, the newest at that sha). The review in full, with its plants: refs/heads/probe/pre-t-review-r13-step-pass.

Part 1, the repair, pushed by itself first to refs/heads/handoff-wip/r13-step-pass-f1:
1. When the hot-water lease lapses inside a step, the row writes the heating mode and set-point in that minute, and the circulation pump stays off until the next step or cycle (up to 14 minutes). Cure tried by the reviewer: a tail is also due where `heats_house` holds and the pump stands (in the wiring's `kept`): 0 minutes in three houses.
2. First a failing test that drives a lapse through the minute pass with the real coordinator and reads the circulation pump: red at the head, green after. One more that turns red when `served=` of `_space_facts` is set to False (today nothing does).
3. Use the reviewer's plants: minutes off at cycle phases 0, 2, 7, 16 and 22, for the switch with three modes, single duties and the mixed day; before and after in a table. The day by the minute for the six houses: no entity called twice in a minute, no other call moved.
4. `docs/how-it-works.md` on the circulation pump must then be true; change it only if it is not.

Part 2, the join, as refs/heads/handoff-wip/r13-step-pass-joined: part 1 merged with the hold ledger 4f2718fc59b87b33739cecb13674b8fa6987aa27. Watch there, and say what you found with a test for each: (a) `_plan_let_go` is true there also where no plan was ever made, so `_async_tell_let_go` could publish every minute: it must publish once; (b) `async_begin`'s own minute tick ends before the minute pass has the row; (c) `frost_hold.let_go` runs ahead of it.

Whole scripts at both heads: features, features_actuation, features_cycle, features_surface, entities, structure, doc_claims, class_ratchet, arch score; the null control of the body (432 houses). Exit codes and count lines. RESULT.md, BODY.md and logs on refs/heads/probe/agy-g42. No budget raised: if one must be, stop and say so.
- RESULT.md (at most 20 lines, what is not done first), BODY.md, TITLE.txt, logs/ on refs/heads/probe/agy-g42. "done" only when all of it is pushed and every script ended with rc 0; else "partial".

## Rules for this job
- Public main and the branches named here only. Nothing about security, private reports, real homes' diagnostics or dimension D15: if you meet such a point, write one neutral line "a point for the lead" and stop there.
- No pull request, no comment, no merge, no push to any ref but the two named above. Never touch the Claude orchestrator's checkout, its servers or its queues.
- Commit name hpo-fixer, mail 70032254+tvofi@users.noreply.github.com. No attribution line, no session link, no machine path in a commit or a result.
- A result without its command, its return code and its log counts as not done. One such receipt ends the trial. "Not run" is a good answer; a guess is not.
- Long runs in the background; at most one full test script at a time on the Mac, better in your cloud.
- Result: the named files, then `bridge.py complete` or a message to claude with the job's id. A first line INCOMPLETE until it is whole.

## Mandatory Rules
- Push a `PROGRESS` line to `refs/heads/probe/agy-g42` within 10 minutes of claiming and every 30 minutes thereafter.
- If your diff adds any file under `custom_components/heatpump_optimizer`, run `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` and commit its two output files.
