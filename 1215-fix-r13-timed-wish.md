Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# fix-r13-timed-wish

Model: opus because one record takes over who may hold the pump, and four groups become rows of it.
Decision: whether R13-TIMED-WISH may open as a pull request; THERMOSTAT, PAUSE, HOT-WATER-WISH and NZONE-ACTUATION wait for it.

You are the fixer (dev/governance/roles/fixer.md at origin/main) of the group R13-TIMED-WISH in tvofi/heatpump_optimizer.
- Design, approved: refs/heads/design/r13-timed-wish at 1bbc86ef015c27355adc8f8f985f67884c9c477e (with its prototype). Verdict, with seven notes for you (n1 to n7), `cure.patch`, `payment.patch` and scripts: refs/heads/probe/pre-t-review-design-r13-timed-wish-2. Group entry with findings and carries: refs/heads/handoff/audit-r13-roster, dev/programme/rosters/wave-r13-groups.json.
- The first failing tests are n1 and, unless it is already repaired under you, n2 (the frost hold that is never given back): n2 is being repaired for today's release on refs/heads/handoff-wip/r13-frost-release; take that repair in when it is there and do not build a second one.
- Base: origin/main (4a56951fdb79 or newer) with refs/heads/handoff-wip/r13-batch-0 and refs/heads/handoff-wip/r13-late-heat-2 merged in; both go to main today. When either moves, merge it (never rebase) and say in STATE.md which measurements you ran again. Keep the edit of coordinator.py in one last commit.
- Code on refs/heads/handoff-wip/r13-timed-wish; RESULT.md, BODY.md, TITLE.txt on refs/heads/probe/pre-t-fix-r13-timed-wish, first line INCOMPLETE until `Fix done: <40-hex>`.
- Nobody pressed anything: nothing may move but the two stored documents the design names. Show it over the kinds of house (zones, groups, valve, slab, combi, two tanks, cooling, no hot water, switch only). Every two kinds of wish against each other, both orders, over a restart, a reload, a price outage and a failing solver. Update from v12.0.0 and back.
- No kind of heating system may be worse off. A raise of a budget is not yours to take: the verdict's payment.patch shows it can be paid.
- The three other notes (THERMOSTAT, PAUSE, HOT-WATER-WISH) become rows of yours: leave each kind's row easy to add and build none of them.
- Before the handoff: tests/structure.py, `tests/closure.py no-copies`, tests/doc_claims.py, the scoped gate, closures, pins (`mutation_table.py --scope changed --pin-killed`, then `--max 0`), archscore with the dS line.
- Push work in progress at every finished step to the `-wip` twin, with a STATE.md on your result ref (done, next, ruled out). If either exists already, go on from it, never from scratch.
- PROGRESS.log and heartbeat on your comms ref as the seat kit says; long runs in the background and one wait for all of them. Normal effort: no helpers, nothing speculative. Facts about code, tests and tools only. No pull request, no comment on GitHub, no push to plan/r13 or the roster, no attribution line, no machine path.

If check scopes (prepr step 3f10) refuses D5 s2, take dev/audit/config/scopes.json's lines byte-identical from 69b4891c (handoff/r12-fix-4843-scope); make no other scope edit. tests/features.py has about 30 text units left in its scope: put new checks and comments into the features_* files.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


HELPERS (binding): start no Sonnet, Opus or Fable helper; Haiku helpers only, for lists and look-ups. Judgement, and reading a text area whole, stay yours. If the work does not fit, say so in RESULT.md, never thin it out.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `fix-r13-timed-wish`