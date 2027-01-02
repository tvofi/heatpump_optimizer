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
HPO_SEAT_KEY: role=fixer group=R13-SETTINGS-TABLE-join model=pro
- Role/Topic: `fixer` / `R13-SETTINGS-TABLE-join`
- Repository: `tvofi/heatpump_optimizer`
- Target base/head SHA: `94c26a12f483601548fd569f0e57822ca9e401bb`
- Expected return ref(s): `refs/heads/handoff-wip/r13-settings-table-joined`

---

# G27: R13-SETTINGS-TABLE, join

Approved: refs/heads/probe/pre-t-review-r13-settings-table-e at 94c26a12f483601548fd569f0e57822ca9e401bb. Merge the newest head of refs/heads/handoff-wip/r13-write-door-joined into it and push to refs/heads/handoff-wip/r13-settings-table-joined.
- Any default, limit or required mark that main or the write door added since goes into the one table, not beside it: TABLE.tsv of every setting key on both sides and where it stands now.
- Note A of the verdict while you are there: `tools/audit/enumerate.py d1-inputs` must list all inputs at your head (71 on main), and read the keep-list from where it is now; no other tool change.
- RESOLUTION.md per conflict. Whole: features, features_surface, config_flow_steps, entities, doc_claims, structure, class_ratchet, harness_headers, mutation_table --max 0.
- RESULT.md (at most 20 lines, what is not done first), BODY.md, TITLE.txt, logs/ on refs/heads/probe/agy-g27. "done" only when all of it is pushed and every script ended with rc 0; else "partial".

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

## URGENT FIRST STEP (from G19 bench red on r13-settings-table 94c26a12f4)
- `tests/features_model.py` fails 1 of 1232 (`#5184: each weight becomes the one that costs the same...`). Start with this: check whether it fails at base `8864de170fb6` and on `main` too, cure the cause in the settings table or its reader (NEVER the check), then proceed with the join!
