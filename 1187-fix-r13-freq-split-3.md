Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# fix-r13-freq-split-3

Model: opus because a wrong frequency goes to a running pump.
Decision: whether the repair of issue #5209 (finding D16-s2-01) goes into v12.1.

You are the fixer (dev/governance/roles/fixer.md at main) of one repair in tvofi/heatpump_optimizer: in a step that both heats the house and makes hot water, the pump gets the frequency of the duty it is serving.
- Start: refs/heads/probe/pre-t-ready-r13-freq-split-2 (STATE.md first, then RESULT.md, BODY.md) and the delta review refs/heads/probe/pre-t-review-freq-split-2 (RESULT.md, stuck_mode.py, sensor_mode.py, barred_live_mode.patch). Code: refs/heads/handoff-wip/r13-freq-split-ready at 38e8ece3d670dcb26a6155bd89bf3eff0a321a4c. Paths under /srv in those texts are on a machine you cannot reach; what you need is in the refs.
- The one open blocker: `pump_arbiter.barred` asks which mode the arbiter would write, never which mode the pump shows. A pump that refuses the mode, takes it late, or has a read-only mode sensor gets the frequency of a duty it is not in. The draft patch closes those cells, fails two of the three new checks and sends the frequency one minute late at every change of duty. Keep that null control green: where the pump takes its mode at once, every minute writes as before. STATE.md names two ways to look at; measure before you choose.
- Failing check first, in tests/features_actuation.py: a select that ignores the mode write for some minutes and then takes it. Then the reviewer's two probes at v12.0.0, at 38e8ece3d670 and at your head, in one table: no cell worse than v12.0.0.
- Base after the repair: origin/main, or refs/heads/fix/r13-repairs-v12-0-1 while it has not merged. Code on refs/heads/handoff-wip/r13-freq-split-ready; RESULT.md, BODY.md, TITLE.txt on refs/heads/probe/pre-t-fix-r13-freq-split-3, first line INCOMPLETE until `Fix done: <40-hex>`.
- The rule of 24 December binds: no kind of heating system may be worse off. A raise of a budget is not yours to take: pay, or name it.
- Before the handoff: tests/structure.py, `tests/closure.py no-copies`, tests/doc_claims.py, the scoped gate, closures, pins (`mutation_table.py --scope changed --pin-killed`, then `--max 0`).
- Push work in progress at every finished step to your branch's `-wip` twin, with a STATE.md on your result ref (done, next, what was ruled out). If either exists already, go on from it, never from scratch. Normal effort: no helpers, nothing speculative; long runs in the background and one wait for all of them.
- PROGRESS.log and heartbeat on your comms ref as the seat kit says. Facts about code, tests and tools only. No pull request, no comment on GitHub, no push to plan/r13 or the roster, no attribution line, no machine path.

If check scopes (prepr step 3f10) refuses D5 s2, take dev/audit/config/scopes.json's lines byte-identical from 69b4891c (handoff/r12-fix-4843-scope); make no other scope edit. tests/features.py has about 30 text units left in its scope: put new checks and comments into the features_* files.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


HELPERS (binding): start no Sonnet, Opus or Fable helper; Haiku helpers only, for lists and look-ups. Judgement, and reading a text area whole, stay yours. If the work does not fit, say so in RESULT.md, never thin it out.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `fix-r13-freq-split-3`