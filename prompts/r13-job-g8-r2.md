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
HPO_SEAT_KEY: role=fixer group=R13-SAFE-STOP model=pro
- Role/Topic: `fixer` / `R13-SAFE-STOP`
- Repository: `tvofi/heatpump_optimizer`
- Target base/head SHA: `9e4fa3f13fad23d14dd8c097cd3dd1652a8795bb`
- Expected return ref(s): `refs/heads/handoff-wip/r13-safe-stop-agy`

---

# G8: build R13-SAFE-STOP

Strongest model: this decides what a heat pump is left with when Home Assistant stops.
Base: refs/heads/handoff-wip/r13-hold-ledger-d 9e4fa3f13fad23d14dd8c097cd3dd1652a8795bb (in its second review). Push to refs/heads/handoff-wip/r13-safe-stop-agy; result files on refs/heads/probe/agy-g8.
Design, approved: refs/heads/design/r13-safe-stop f3cdc32374f9. Build what it says, no more; where it does not fit the base, stop on that point and write the question.
- Every hold is given back at a planned stop, through the hold ledger's one door: no second list of what is held. Show it with calls that are dropped, hang, or come back late, and with a stop that gets ten seconds.
- A crash gets no time: say in the text what then stands, as the design has it.

How (as in G3): read CLAUDE.md, dev/governance/roles/fixer.md and the group's roster entry with every carry first (branch handoff/audit-r13-roster, dev/programme/rosters/wave-r13-groups.json).
- Failing test first for each promise: its log before, its log after. General over special: one table, one reader, no case for one house.
- Null control: homes the feature is not for plan, call and publish the same as the base, byte for byte.
- No budget raised, no golden file recorded, VERSION, RELEASE_NOTES.md and claim files untouched. Texts in all six languages.
- Whole at the last head, each with return code and count line in a log: tests/features.py, tests/features_surface.py, tests/features_actuation.py, tests/features_cycle.py, tests/config_flow_steps.py, tests/entities.py, tests/doc_claims.py, tests/structure.py, tests/typing; golden in drift mode; `tests/mutation_table.py --scope changed --max 0` with the pins committed, a survivor gets a check.
- The base may still get a repair: merge its new head once, before the last runs, when I say so.
- RESULT.md (built, not built, each promise's before and after), BODY.md by .github/PULL_REQUEST_TEMPLATE.md (licence box left unticked), TITLE.txt, logs/.

## Rules for this job
- Public main and the branches named here only. Nothing about security, private reports, real homes' diagnostics or dimension D15: if you meet such a point, write one neutral line "a point for the lead" and stop there.
- No pull request, no comment, no merge, no push to any ref but the two named above. Never touch the Claude orchestrator's checkout, its servers or its queues.
- Commit name hpo-fixer, mail 70032254+tvofi@users.noreply.github.com. No attribution line, no session link, no machine path in a commit or a result.
- A result without its command, its return code and its log counts as not done. One such receipt ends the trial. "Not run" is a good answer; a guess is not.
- Long runs in the background; at most one full test script at a time on the Mac, better in your cloud.
- Result: the named files, then `bridge.py complete` or a message to claude with the job's id. A first line INCOMPLETE until it is whole.
