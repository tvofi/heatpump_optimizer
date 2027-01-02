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
HPO_SEAT_KEY: role=fixer group=R13-INPUT-RANKING model=pro
- Role/Topic: `fixer` / `R13-INPUT-RANKING`
- Repository: `tvofi/heatpump_optimizer`
- Target base/head SHA: `8864de170fb6992f4d573a2d837d290ef308207c`
- Expected return ref(s): `refs/heads/handoff-wip/r13-input-ranking-agy`

---

# G3: build R13-INPUT-RANKING

Your strongest model. This is the trial for a larger share of the building.
Base: refs/heads/handoff-wip/r13-settings-table 8864de170fb6992f4d573a2d837d290ef308207c (a small repair is running on that branch: merge its new head once, before your last run). Push to refs/heads/handoff-wip/r13-input-ranking-agy; result files on refs/heads/probe/agy-g3.
Design, approved: refs/heads/design/r13-input-ranking 93c0c40511ccb078b4b4c4313657ef9f2d61b205. Group: branch handoff/audit-r13-roster, dev/programme/rosters/wave-r13-groups.json, entry R13-INPUT-RANKING (issues 5101, 5183, 5207, 5466, 5488, 5506 and every carry). Role: dev/governance/roles/fixer.md at main; read it, CLAUDE.md and the design whole first.
- Build what the design says, no more. Where the design does not fit the tree, stop on that point and write the question; do not invent.
- Failing test first for each issue: its log before, its log after.
- General over special: one table, one reader; no case for one house. Features help a kind of house, leave its plan alone, or are off there with the reason.
- A null control: homes with every input set plan and show the same as the base, byte for byte.
- No budget raised, no golden file recorded, VERSION and RELEASE_NOTES.md untouched, claim files untouched unless a fixture truly moves.
- Another group changes config_flow.py and strings.json (R13-HELP-PAGE) and the card (R13-CARD-HOUSE): keep your edits there small and in one place.
- Whole at the last head, each with return code and log: tests/config_flow_steps.py, tests/features_surface.py, tests/features.py, tests/entities.py, tests/doc_claims.py, tests/structure.py, tests/typing; golden in drift mode; tests/mutation_table.py --scope changed (give the survivors, do not explain them away).
- Result files: RESULT.md (what is built, what is not, each issue's before and after), BODY.md by .github/PULL_REQUEST_TEMPLATE.md with the licence box left unticked, TITLE.txt, logs/.
- We run the same scripts ourselves and an independent reviewer reads the change. Findings come back to you once for repair.

## Rules for this job
- Public main and the branches named here only. Nothing about security, private reports, real homes' diagnostics or dimension D15: if you meet such a point, write one neutral line "a point for the lead" and stop there.
- No pull request, no comment, no merge, no push to any ref but the two named above. Never touch the Claude orchestrator's checkout, its servers or its queues.
- Commit name hpo-fixer, mail 70032254+tvofi@users.noreply.github.com. No attribution line, no session link, no machine path in a commit or a result.
- A result without its command, its return code and its log counts as not done. One such receipt ends the trial. "Not run" is a good answer; a guess is not.
- Long runs in the background; at most one full test script at a time on the Mac, better in your cloud.
- Result: the named files, then `bridge.py complete` or a message to claude with the job's id. A first line INCOMPLETE until it is whole.
