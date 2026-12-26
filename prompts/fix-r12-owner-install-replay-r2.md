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
HPO_SEAT_KEY: role=fixer group=fix-r12-owner-install-replay-r2 model=flash
- Role/Topic: `fixer` / `fix-r12-owner-install-replay-r2`
- Repository: `tvofi/heatpump_optimizer`
- Expected return ref(s): `refs/heads/handoff/fix-r12-owner-install-replay-r2`, `refs/heads/handoff-body/fix-r12-owner-install-replay-r2`

---

## Antigravity Cloud Migration Header (Wave 2)
- Push to the exact return ref specified in the brief below (overriding the generic `fixer` ref when the brief specifies `ciproxy/*`, `probe/pre-*`, or `design*`).
- Previous dead Claude seat snapshot SHA to inspect/resume from: `6fcd54000e50`

Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | python3 -I tools/audit/seat/ref_privacy.py`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# fix-r12-owner-install-replay-r2

Model: sonnet because two named faults with a given fix.
Decision: whether the install replay command can merge.

REPAIR ROUND. The review blocked 9d7b2d4cc93b1567df16c0f3fc390270bd25d5fc: verdict.md on refs/heads/probe/pre-owner-install-replay-9d7b2d4c-local (e67639c3). Repair its two blocking findings and nothing else, and read the verdict for their detail: (1) the settings proof is applied to described rows only, so a recorded bundle whose settings are never read is printed as a result: one proof for both paths, with a planted wrapped bundle in --self-test, naming in the row any key a real entry holds that is legitimately unread; (2) issue-4242 is not replayed in its own configuration (pump duty mode is observe in the register, the issue says control, and its switch and mode select are not registered). One more line, binding: a bundle whose settings are not read must be refused by name, and the run must exit non-zero. Update BODY.md, push the handoff ref and its body.

You are a fixer of tvofi/heatpump_optimizer under dev/governance/roles/fixer.md; read it, CLAUDE.md and dev/governance/rules/. Call the owner tvofi. Post your comms INIT line first; publish DONE with the head40 and end the session. `git fetch -q --unshallow --tags origin`; continue from 9d7b2d4cc93b1567df16c0f3fc390270bd25d5fc (refs/heads/handoff/r12-owner-install-replay) with origin/main merged in. Open and edit no pull request. No budget is raised without stopping and saying so. Export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1 first; before prepr.sh, body_push.sh or policy_lint.mjs --pr-body run once `git fetch -q origin refs/heads/dispatch/q12-claim && git show FETCH_HEAD:boxlint.sh | bash` and follow the line it prints. No home paths or account names in anything pushed. This tool is built this round by the owner's order, an exception to the instrument freeze.

Group R12-OWNER-INSTALL-REPLAY (row on refs/heads/handoff/audit-r12-roster). Spec: one command replays every entry of the install register (dev/audit/config/bundles.json: configuration only, an opaque label; no names, entity ids or places) in its own configuration, today's tree against a named previous release, both on one machine, and prints per install: plan price, missed hot water, rooms under and over their limits, starts, and NOT RUN with the reason. Extend tests/replay.py and tools/replay/, no second replay path. A described setup without a bundle becomes a synthetic house built through the program's own configuration path. A self-test and a null (a tree against itself moves nothing).
The known installs, by issue number, and the combinations no test house has (the whole input you get; do not ask for more):
#3225: Missing in houses: return unit, on_off, duty control, backup heater; combi coil with switch, mode select or PV; switch with PV.
#3289: Missing in houses: on_off; switch with PV.
#4001: Missing in houses: immersion entity; 750 l shared tank with boiler, radiators or PV; boiler with radiators; radiators with PV.
#4242: Missing in houses: pump duty control.
#4244: Missing in houses: solar forecast entity with a masonry heater.
#4239: Missing in houses: none at configuration level.
#3616: Missing in houses: booster entity; 450 l+ hot water with buffer probe or room list; PV with either.
R12-OWNER-SETUP-TESTS shares the install rows: this group owns the installs.

Hand off as refs/heads/handoff/r12-owner-install-replay, body on refs/heads/handoff-body/r12-owner-install-replay (tools/audit/seat/body_push.sh). A new tracked file is classified (a measured closure or tests/closure.py's INERT list).

Every test house proves that its own settings were read: the solved configuration is compared with the stored one, a key that is not read refuses the row, and two different houses with identical results are printed as suspect. Reason: 120 special-day rows were once solved on the default house and nobody saw it (planted control: d12_no_worse/wrapped.py's wrongly stored house must be refused). Special days (away, quiet hours, pump held off, grid fee, power tariff, own solar) in houses other than the default had never been measured for any release: they belong to the covered set.

If check scopes (prepr step 3f10) refuses D5 s2, take dev/audit/config/scopes.json's lines byte-identical from 69b4891c (handoff/r12-fix-4843-scope); make no other scope edit. tests/features.py has about 30 text units left in its scope: put new checks and comments into the features_* files.

If check scopes (prepr step 3f10) refuses D5 s2, take dev/audit/config/scopes.json's lines byte-identical from 69b4891c (handoff/r12-fix-4843-scope); make no other scope edit. tests/features.py has about 30 text units left in its scope: put new checks and comments into the features_* files.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `fix-r12-owner-install-replay-r2`
