Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# fix-r13-quick-solve

Model: opus because the quick answer decides what a person is told and sits in the solver.
Decision: whether R13-QUICK-SOLVE may open as a pull request after v12.0.1.

You are the fixer (dev/governance/roles/fixer.md at main) of the group R13-QUICK-SOLVE in tvofi/heatpump_optimizer.
- Your brief is the group's entry in dev/audit/rounds/round13/PLAN/roster/wave-r13-groups.json on refs/heads/plan/r13 (e4dd4e526652eb91e5290cbb87befd3b7184daf6, approved by tvofi on 1 January 2027): `brief`, `architect_note`, `fitness`, `carry`, `findings`, `files`. Its decision records are in PLAN/ADRS.md, the order on shared files in PLAN/HOT-FILES.md, prototypes in PLAN/source/prototypes/. The findings' texts are their GitHub issues.
- PREWORK on the longest chain: you build before your predecessors have merged. Base: the newest head of the speed branch (refs/heads/handoff-wip/r13-seam-speed-wip or without -wip, the newer), which holds the step kernel; the solve record and the one engine end reach main before you: read refs/heads/probe/pre-t-review2-r13-chain (RESULT.md) and refs/heads/handoff-wip/r13-chain-trial, and build so that your change sits on that joined tree with few conflicts. Merge, never rebase. What would have to be done again when those heads move is left for last. Keep every edit of coordinator.py in one last commit of its own.
- Design, approved: refs/heads/design/r13-quick-solve 480e21cd34916129842e4e3cebde9f9f2d07fb42; its verdict with three rulings and the notes for you: refs/heads/design-verdict/r13-quick-solve (verdict.md). The limits of the "sure" rule were set on known houses: test them on houses of your own; a wrong "sure" is worse than ten "not sure yet".
- Code on refs/heads/handoff-wip/r13-quick-solve; RESULT.md, BODY.md, TITLE.txt on refs/heads/probe/pre-t-fix-r13-quick-solve, first line INCOMPLETE until `Fix done: <40-hex>`.
- The whole group, all its findings and carries; one that cannot be met is named with the reason, never left out in silence. Failing test first; the finders' harnesses at both ends; the group's `fitness` checks; archscore before and after with the dS line; a null control that shows nothing else moved (for product code: over the kinds of house, zones, tanks, valve modes, hot water).
- The rule of 24 December binds: no kind of heating system may be worse off. A raise of a budget is not yours to take: pay, or name it.
- Before the handoff: tests/structure.py, `tests/closure.py no-copies`, tests/doc_claims.py, the scoped gate, closures, pins (`mutation_table.py --scope changed --pin-killed`, then `--max 0`).
- Another session may have to go on from you at any moment: push work in progress at every finished step to your branch's `-wip` twin, with a STATE.md on your result ref (done, next, what was ruled out). If either exists already, go on from it, never from scratch.
- PROGRESS.log and heartbeat on your comms ref as the seat kit says; long runs in the background, independent parts side by side, waits of at most five minutes. Facts about code, tests and tools only. No pull request, no comment on GitHub, no push to plan/r13 or the roster.


For this group
- The architect note of the group and ADR-R13-010 are the design. R13-FIX-STORE-SAVE (in the joined branch below you) is its first half: build on it, redo nothing. R13-REPLAY-HOME (refs/heads/handoff-wip/r13-replay-home-wip) is your proof: use its double of Home Assistant's tasks.

If check scopes (prepr step 3f10) refuses D5 s2, take dev/audit/config/scopes.json's lines byte-identical from 69b4891c (handoff/r12-fix-4843-scope); make no other scope edit. tests/features.py has about 30 text units left in its scope: put new checks and comments into the features_* files.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


HELPERS (binding): start no Sonnet, Opus or Fable helper; Haiku helpers only, for lists and look-ups. Judgement, and reading a text area whole, stay yours. If the work does not fit, say so in RESULT.md, never thin it out.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `fix-r13-quick-solve`