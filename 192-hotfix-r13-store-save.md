Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# hotfix-r13-store-save

Model: sonnet because the form is decided in an ADR and each saver has the same check.
Decision: whether D1-s2-71 (#5143) goes into v12.0.1 on 2 January.

You are the fixer (dev/governance/roles/fixer.md at main) of one released fault in tvofi/heatpump_optimizer: D1-s2-71, issue #5143. Small and contained: no seam is moved here, the round's plan does that later and keeps this form.
- Base: refs/heads/handoff-wip/r13-hotfix-joined (its newest head; it holds the three hotfixes that land first). Push your commits to refs/heads/handoff-wip/r13-hotfix-store-save. No pull request, no comment on GitHub.
- A prototype, not reviewed: refs/heads/handoff-wip/r13-prework-patches, the folder that names D1-s2-71: PATCH.diff and NOTE.md. Take it as an idea; check it.
- The finding, its harness and perturbation: the text of issue #5143, and dev/audit/rounds/round13/ on the finder's branch it names.
Rule: no saver builds its payload from defaults while the startup load is still under way. The form is ADR-R13-010 (ADRS.md on refs/heads/plan/r13). All TEN savers of the finding, each with a failing test; the architect tried two. Look for an eleventh by the finding's own rule. Nothing may hang: a load that fails or never ends still lets Home Assistant stop, and a save wanted meanwhile is not lost.

Owed:
1. A failing test first, in the script that owns the behaviour; red on the base, green with the fix; the finder's harness at both ends.
2. Null control over the kinds of house (one and two zones, with and without buffer tank, each valve mode, hot water on and off) in tests/scenarios.py and the diagnostics examples in the tree: no house without the fault gets another plan, write or stored value. Name every one that moves.
3. Before the handoff: tests/structure.py, `tests/closure.py no-copies`, tests/doc_claims.py (docstrings under 40 words), the scoped gate (GATE_SCOPE=auto), closures recorded, `tests/mutation_table.py --scope changed --pin-killed` then `--max 0`, each survivor triaged. Run independent parts side by side, long ones in the background, in waits of at most five minutes.
4. Budgets: pay for growth by better code; a raise is refused here, say so instead.
5. RESULT.md, BODY.md, TITLE.txt on refs/heads/probe/pre-t-hotfix-r13-store-save; RESULT.md starts INCOMPLETE and ends with `Fix done: <40-hex>`. Publish it as soon as the code and its tests are done, with the gate marked as running, so that the review can start; add the rest later. BODY.md by the template, `Closes #5143` on its own line, with cause, process state (a to d), since which release, and the cost test.
6. A sentence for the release notes in plain words.
If the repair turns out to need more than about 80 production lines or a decision, stop and write what you found: it then goes to v12.1.
Facts about code, tests and tools only. PROGRESS.log and heartbeat on your comms ref as the seat kit says.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


HELPERS (binding): start no Sonnet, Opus or Fable helper; Haiku helpers only, for lists and look-ups. Judgement, and reading a text area whole, stay yours. If the work does not fit, say so in RESULT.md, never thin it out.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `hotfix-r13-store-save`