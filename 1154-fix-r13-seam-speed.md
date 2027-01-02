Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# fix-r13-seam-speed

Model: opus because the same plan must come out faster in every kind of house.
Decision: whether R13-SEAM-SPEED may open as a pull request after v12.0.1.

You are the fixer (dev/governance/roles/fixer.md at main) of the group R13-SEAM-SPEED in tvofi/heatpump_optimizer.
- Your brief is the group's entry in dev/audit/rounds/round13/PLAN/roster/wave-r13-groups.json on refs/heads/plan/r13 (e4dd4e526652eb91e5290cbb87befd3b7184daf6, approved by tvofi on 1 January 2027): `brief`, `architect_note`, `fitness`, `carry`, `findings`, `files`. Its decision records are in PLAN/ADRS.md, the order on shared files in PLAN/HOT-FILES.md, prototypes in PLAN/source/prototypes/. The findings' texts are their GitHub issues.
- PREWORK: you start before a predecessor has merged. Base: refs/heads/handoff-wip/r13-step-kernel-wip at its newest head (two reviewers are at work on it: refs/heads/probe/pre-t-review-r13-step-kernel and pre-t-review2-r13-step-kernel; one finding is open there, a source capped at 1 kW runs the batch kernel 25 to 31 % slower). When it moves, merge it in (never rebase) and say in STATE.md which of your measurements you ran again. Keep every edit of coordinator.py in one last commit of its own: at most three groups may be in that file at once and the lead says when yours goes in. 
- Base: origin/main (4989674191b5 or newer). Small repairs that reach main first lie on refs/heads/handoff-wip/r13-repairs-joined and refs/heads/handoff-wip/r13-hotfix-freq-split: do not redo them; where one touches your lines, keep its behaviour and say so.
- Code on refs/heads/handoff-wip/r13-seam-speed; RESULT.md, BODY.md, TITLE.txt on refs/heads/probe/pre-t-fix-r13-seam-speed, first line INCOMPLETE until `Fix done: <40-hex>`.
- The whole group, all its findings and carries; one that cannot be met is named with the reason, never left out in silence. Failing test first; the finders' harnesses at both ends; the group's `fitness` checks; archscore before and after with the dS line; a null control that shows nothing else moved (for product code: over the kinds of house, zones, tanks, valve modes, hot water).
- The rule of 24 December binds: no kind of heating system may be worse off. A raise of a budget is not yours to take: pay, or name it.
- Before the handoff: tests/structure.py, `tests/closure.py no-copies`, tests/doc_claims.py, the scoped gate, closures, pins (`mutation_table.py --scope changed --pin-killed`, then `--max 0`).
- Another session may have to go on from you at any moment: push work in progress at every finished step to your branch's `-wip` twin, with a STATE.md on your result ref (done, next, what was ruled out). If either exists already, go on from it, never from scratch.
- PROGRESS.log and heartbeat on your comms ref as the seat kit says; long runs in the background, independent parts side by side, waits of at most five minutes. Facts about code, tests and tools only. No pull request, no comment on GitHub, no push to plan/r13 or the roster.


For this group
- The design is approved: 8b92cfbe50e854ff8fefadd22c338f70576c2107 on refs/heads/design/r13-speed. Its reviews bind you: refs/heads/probe/pre-t-review-design-r13-speed-2 (bd9f9eaaa9) and the first one, pre-t-review-design-r13-speed. The plans stay equal to the bit; that is the null control of every step.
- Build the two notes of the last review: (1) the continuation's starts side by side hold each process to one BLAS thread; without it a 750 l tank on four threads loses the whole gain (7.0 to 8.1 s against 3.2 to 3.6 s CPU); the test sets no thread variable, as the designer's harness hid this; (2) work.py keeps a speed for shortened solves of its own, as they run 1.8 to 2.1 times slower per unit, so that one kill does not lead to two hours of shortened plans.
- Ruled by tvofi on 1 January 2027: kinds of house that still take more than 60 s on a small computer may stay slower, with the plan unchanged; they are listed, each with its time, and the time may only go down. The test that holds the list needs exact counts of work, not times, and a row for each listed kind.
- And: "The long term goal for all solve speed work should still be below 60s on all houses". For each listed kind write what takes the time now and what would lower it next, in the list itself, so that the next group starts from it.
- Base and head are compared on one machine only.

If check scopes (prepr step 3f10) refuses D5 s2, take dev/audit/config/scopes.json's lines byte-identical from 69b4891c (handoff/r12-fix-4843-scope); make no other scope edit. tests/features.py has about 30 text units left in its scope: put new checks and comments into the features_* files.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


HELPERS (binding): start no Sonnet, Opus or Fable helper; Haiku helpers only, for lists and look-ups. Judgement, and reading a text area whole, stay yours. If the work does not fit, say so in RESULT.md, never thin it out.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `fix-r13-seam-speed`