## HPO Cloud Seat Dispatch: DESIGNER
You are an autonomous seat on tvofi/heatpump_optimizer. Follow the repository policy corpus and your role contract strictly.
- Always fetch with `--no-tags`; use `git show` / REST over deep `git log`.
- Never emit local host home directory paths or user-scoped tool config paths in commits, PR bodies, or verdicts.
- Always run heavy checks like `prepr.sh` scoped (`GATE_SCOPE=auto`), never unscoped full suites (`tests/run.sh`, full `tests/replay.py`, `tests/stress.py`).
- Load your byte-exact policy pack first via `python3 -I tools/policy/role_pack.py render <role> --out <scratch>/role-pack.md` (when applicable to your role) before editing or judging.
- Push ONLY your assigned return ref(s) and stop cleanly so the local orchestrator relays your work.
- Contract: `dev/governance/roles/designer.md` (architect note `design.md` at `refs/heads/design/<group>`, never production code).

--- SEAT ---
HPO_SEAT_KEY: role=designer group=R13-HYBRID-SOURCE-design3 model=pro
- Role/Topic: `designer` / `R13-HYBRID-SOURCE-design3`
- Repository: `tvofi/heatpump_optimizer`
- Target base/head SHA: `ea37d07963c89fa2a4b2757acb62217c725e5ecc`
- Expected return ref(s): `refs/heads/design/r13-hybrid-source-3`

---

# G28: design of R13-HYBRID-SOURCE, one blocking point with its remedy

The review: refs/heads/probe/pre-t-review-design-r13-hybrid-source-2 RESULT.md. Base: the note and its spikes at ea37d07963c89fa2a4b2757acb62217c725e5ecc. Push to refs/heads/design/r13-hybrid-source-3. A design note and its spikes only, no product code.
- Take remedy (a): after three hand-backs or failed tries with no two days of trust between, the tank stays the pump's until the season switch, the option or a restart; and at that moment a repair notice tells the person, in one sentence of plain words, what happened and what ends it. The option's own text says that a source which does not burn all day is not one that keeps the tank warm.
- Section 5 states the price of (a) with the review's figures, each rerun by you: the four houses with an evening source over 12 days, one day out, four days out, dead for good. A house that stays handed back after a long outage is named as a price.
- The note on "heating" inside a boost: one rule or one sentence, whichever is simpler.
- The prototype applies to the newest main (the `_solve_record` hunk).
- TABLE.tsv: each figure, the command, yours and the review's.
- RESULT.md (at most 20 lines, what is not done first), BODY.md, TITLE.txt, logs/ on refs/heads/probe/agy-g28. "done" only when all of it is pushed and every script ended with rc 0; else "partial".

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
