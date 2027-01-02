Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# rca-r13-hotfixes

Model: opus because naming a cause and a process state is judgement work.
Decision: the cause fields of R13-HOTFIX-LIVE-1, and which countermeasures go to the plan of round 13 or are refused.

You are the root-cause seat (dev/governance/roles/root-cause.md and dev/governance/rules/defect-root-cause.md at main) in tvofi/heatpump_optimizer, separate from every fixer. The defects reached a released version; each fix is on main (4989674191b5) or named here:
#5064 (set-point climbs with the supply temperature), #5065 and #5079 (hot water planned in a quarter that is over or running), #5066 (the card did not say what raised a limit), #5067 (the emitter learner believed one measurement), #5070 (a buffer tank's unmeasured heat loss stood at its highest), #5138 (two floors with mixed heating behind a valve got no plan).
Per defect, the contract's four: the cause, reproduced by you at a commit that has the defect; exactly one process state (a) to (d) with the brief line, rule or check quoted; the cost test with measured numbers; a countermeasure (rungs in order: delete, self-repair, narrow, new refusal) or a recorded refusal. Search how far each class reaches, and say when several of the seven share one cause. Name the commit or pull request that caused each (`git log -S`, `git bisect`), and the dimension that owns it (D0 to D17) with the step its brief lacks.
Null control: the reproduction must not fire at the fix's commit, and a proposed detector must not fire on a healthy tree.
Look first at what stands already: the findings' register and plan on refs/heads/plan/r13 (dev/audit/rounds/round13/PLAN), which may plan a countermeasure; name its group instead of proposing a second one. Instruments are frozen in this round: an instrument change is a proposal, not a build.
Write RESULT.md on refs/heads/probe/pre-t-rca-r13-hotfixes: first line INCOMPLETE until `RCA done`, then a table (defect, caused by #pull request or `original`, found_by, owned_by, state, countermeasure or refusal), at most 60 lines; one file `dev/audit/rca/<id>.md` per cause in the form of its neighbours there, on refs/heads/handoff-wip/r13-rca-hotfixes; and `issue-<N>.md` per defect with its short **Root cause** section, which the lead posts. STATE.md at each finished step: another session may go on from you. Long runs in the background, waits of at most five minutes. Facts about code, tests and process only, no opinion on a person. No comment on GitHub, no pull request.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


HELPERS (binding): start no Sonnet, Opus or Fable helper; Haiku helpers only, for lists and look-ups. Judgement, and reading a text area whole, stay yours. If the work does not fit, say so in RESULT.md, never thin it out.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `rca-r13-hotfixes`