## HPO Cloud Seat Dispatch: FIXER
You are an autonomous seat on tvofi/heatpump_optimizer. Follow the repository policy corpus and your role contract strictly.
- Always fetch with `--no-tags`; use `git show` / REST over deep `git log`.
- Never emit local host workstation directory paths or user-scoped tool config paths in commits, PR bodies, or verdicts.
- Always run heavy checks like `prepr.sh` scoped (`GATE_SCOPE=auto`), never unscoped full suites (`tests/run.sh`, full `tests/replay.py`, `tests/stress.py`).
- Load your byte-exact policy pack first via `python3 -I tools/policy/role_pack.py render <role> --out <scratch>/role-pack.md` (when applicable to your role) before editing or judging.
- Push ONLY your assigned return ref(s) and stop cleanly so the local orchestrator relays your work.
- Contract: `dev/governance/roles/fixer.md` (failing test first, mutation proof via `mutant_run.py`, null control, `archscore` non-degradation, `ref_privacy.py`).
- Publish code to your assigned `refs/heads/handoff/<topic>` and PR body to `refs/heads/handoff-body/<topic>` (`tools/audit/seat/body_push.sh`); delete any temp `handoff-wip/<topic>` ref once `body_push.sh` succeeds.

--- SEAT ---
HPO_SEAT_KEY: role=fixer group=fix-r12-text-dev-docs model=flash
- Role/Topic: `fixer` / `fix-r12-text-dev-docs`
- Repository: `tvofi/heatpump_optimizer`
- Expected return ref(s): `refs/heads/handoff/fix-r12-text-dev-docs`, `refs/heads/handoff-body/fix-r12-text-dev-docs`

---

## Antigravity Cloud Migration Header (Wave 2)
- Push to the exact return ref specified in the brief below (overriding the generic `fixer` ref when the brief specifies `ciproxy/*`, `probe/pre-*`, or `design*`).

Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | python3 -I tools/audit/seat/ref_privacy.py`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# fix-r12-text-dev-docs

Model: sonnet because specified text work with oracles.
Decision: whether the development-record text findings can land behind the tools batch.

You are a fixer of tvofi/heatpump_optimizer under dev/governance/roles/fixer.md; read it, CLAUDE.md and dev/governance/rules/. Call the owner tvofi. Post your comms INIT line first; publish DONE with the head40 and end the session.

Base: the tools batch head 25e21cba8e36db9b252c6994eee083f595340870 (refs/heads/handoff-wip/r12-batch-tools2) merged with batch F's head 266b007092f0f92ba9a32388a397227a610d4a72 (refs/heads/handoff-wip/r12-batch-f3 or as fetched by sha); you start stacked on both and say so in the body.
Your group is R12-TEXT-dev-docs: read its row on refs/heads/handoff/audit-r12-roster (dev/programme/rosters/wave-r12-groups.json) for the brief, the finding ids and the carries. Re-verify each finding at your base first: a sentence that is true there is reported as cured, not edited; skip what stateless-moves (19889418) and tools-stable already fixed. Write each text to the behaviour at your base. No file is deleted or moved. Run the text checks (brief_lint, policy_lint, tests/entities.py for what you touch) as the oracles.
Overlap, owners: stateless-moves (19889418) and platform-rules (8d8c15c19f) are in your base and own their moves; the playbook seat owns the playbook and closeout text.
NOT your files: tests/README.md (fix-r12-text-tests-readme owns it alone), dev/programme/HANDOVER.md, dev/audit/README.md and any closeout text (stateless-docs and the playbook own them); name those findings in the body. Sentences about the zone solver and the solve frame are not yours either: they are left to R12-CLASS-CLOSE-GOV, each listed in your DONE line and body as a named carry with its finding id, file and what must change. Name every policy file you edit (CLAUDE.md, dev/governance/, .claude/, .github/ and other code-owned paths) in a list in the body: the coordinator reviews those under the mandate. The other comment jobs own tools/ and tests/ comments.
Export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1 first; before prepr.sh, body_push.sh or policy_lint.mjs --pr-body run once `git fetch -q origin refs/heads/dispatch/q12-claim && git show FETCH_HEAD:boxlint.sh | bash` and follow the line it prints. Open no pull request. No home paths or account names in anything pushed.

Hand off as refs/heads/handoff/r12-text-dev-docs, body on refs/heads/handoff-body/r12-text-dev-docs (tools/audit/seat/body_push.sh).

If check scopes (prepr step 3f10) refuses D5 s2, take dev/audit/config/scopes.json's lines byte-identical from 69b4891c (handoff/r12-fix-4843-scope); make no other scope edit. tests/features.py has about 30 text units left in its scope: put new checks and comments into the features_* files.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `fix-r12-text-dev-docs`
