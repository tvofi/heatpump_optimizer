Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# design-r13-learn-evidence-2-b

Model: opus because a design of a learning rule is judgement work.
Decision: whether the fixer of R13-SEAM-LEARN-EVIDENCE may start.

You are the designer (dev/governance/roles/designer.md at main) of R13-SEAM-LEARN-EVIDENCE in tvofi/heatpump_optimizer, second round. The note stands at refs/heads/design/r13-learn-evidence, 1496c1257d6053d3be55393023a81e4d15cbf3ea; the review that returned it: refs/heads/probe/pre-t-review-design-r13-learn-evidence, RESULT.md. The first brief holds unchanged where the review does not touch it: refs/heads/probe/pre-t-design-r13-learn-evidence has its record.
Answer each point of the review: settled with a run, or refused with the run that refutes it. It names three kinds: the architecture, a class left open, and the harness; the first two may move the design, so start with them. The emitter design (refs/heads/design/r13-emitter-known, second round running) takes its evidence from this one: state the rule it may rely on.
Push the note to refs/heads/design/r13-learn-evidence. RESULT.md on refs/heads/probe/pre-t-design-r13-learn-evidence-2, first line INCOMPLETE until `Design done: <40-hex>`; one line per point of the review, at most 40 lines. Push STATE.md at each finished step: another session may go on from you. Facts about code and tests only; no comment on GitHub.

CONTINUATION (1 January, 20:00Z): the seat that held this job stopped at about 19:37Z when its account ran out; no other seat works on it. Go on from what it pushed, never from scratch: the `snapshot <sha>` line your comms kit prints, the branch and its `-wip` twin, and the files on the result ref this brief names (the result ref keeps its name, without `-b`). A claim without a log there is measured again. The three hotfixes are on main since 19:38Z (#5792, 4989674191b5): where this brief names handoff-wip/r13-hotfix-joined as base, origin/main holds the same code; merge it once if your branch lacks it. Push work in progress at each finished step.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


HELPERS (binding): start no Sonnet, Opus or Fable helper; Haiku helpers only, for lists and look-ups. Judgement, and reading a text area whole, stay yours. If the work does not fit, say so in RESULT.md, never thin it out.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `design-r13-learn-evidence-2`