Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# fix-r13-owner-setup-tests-c

Model: opus because these tests decide which kinds of house are proven.
Decision: whether R12-OWNER-SETUP-TESTS may open as a pull request after v12.0.1.

You are the fixer (dev/governance/roles/fixer.md at main) of the group R12-OWNER-SETUP-TESTS in tvofi/heatpump_optimizer.
- Your brief is the group's entry in dev/audit/rounds/round13/PLAN/roster/wave-r13-groups.json on refs/heads/plan/r13 (e4dd4e526652eb91e5290cbb87befd3b7184daf6, approved by tvofi on 1 January 2027): `brief`, `architect_note`, `fitness`, `carry`, `findings`, `files`. Its decision records are in PLAN/ADRS.md, the order on shared files in PLAN/HOT-FILES.md, prototypes in PLAN/source/prototypes/. The findings' texts are their GitHub issues.
- PREWORK: you start before a predecessor has merged. Base: refs/heads/handoff-wip/r13-solve-record-wip at e6ede157b43f or newer. When it moves, merge it in (never rebase) and say in STATE.md which of your measurements you ran again. Keep every edit of coordinator.py in one last commit of its own: at most three groups may be in that file at once and the lead says when yours goes in. 
- Base: origin/main (4989674191b5 or newer). Small repairs that reach main first lie on refs/heads/handoff-wip/r13-repairs-joined and refs/heads/handoff-wip/r13-hotfix-freq-split: do not redo them; where one touches your lines, keep its behaviour and say so.
- Code on refs/heads/handoff-wip/r13-owner-setup-tests; RESULT.md, BODY.md, TITLE.txt on refs/heads/probe/pre-t-fix-r13-owner-setup-tests, first line INCOMPLETE until `Fix done: <40-hex>`.
- The whole group, all its findings and carries; one that cannot be met is named with the reason, never left out in silence. Failing test first; the finders' harnesses at both ends; the group's `fitness` checks; archscore before and after with the dS line; a null control that shows nothing else moved (for product code: over the kinds of house, zones, tanks, valve modes, hot water).
- The rule of 24 December binds: no kind of heating system may be worse off. A raise of a budget is not yours to take: pay, or name it.
- Before the handoff: tests/structure.py, `tests/closure.py no-copies`, tests/doc_claims.py, the scoped gate, closures, pins (`mutation_table.py --scope changed --pin-killed`, then `--max 0`).
- Another session may have to go on from you at any moment: push work in progress at every finished step to your branch's `-wip` twin, with a STATE.md on your result ref (done, next, what was ruled out). If either exists already, go on from it, never from scratch.
- PROGRESS.log and heartbeat on your comms ref as the seat kit says; long runs in the background, independent parts side by side, waits of at most five minutes. Facts about code, tests and tools only. No pull request, no comment on GitHub, no push to plan/r13 or the roster.


For this group
- The design is approved: refs/heads/design/r12-owner-setup-tests (40810414ff42), review refs/heads/design-verdict/r12-owner-setup-tests. Bring it up to today: the sweep of the stress guard (refs/heads/handoff-wip/r13-stress-guard-wip) and the kinds of house of tests/work_budgets.json (refs/heads/handoff-wip/r13-seam-speed-wip or the newest r13-*speed* branch) now name the houses; use one list of kinds, never a second. Show the gate seconds it adds (R13-OWNER-CI-TIME).

CONTINUATION (2 January 2027, 02:15Z): the seat before you stopped at a clean point before 02:00Z; no other seat works on this job. Go on from what it pushed, never from scratch: the branch and its `-wip` twin, the newer one, and STATE.md on the result ref this brief names (branch and result ref keep their names, without `-c`). Paths under /srv in STATE.md are on a machine you cannot reach: what you need of them is in the branch or is made again. Normal effort: no helpers, nothing speculative, long runs in the background and one wait for all of them. Every permission to use helpers or the highest effort in this brief or in an older note is over. Nothing merges before v12.0.1 is out (2 January, evening); this group goes into v12.1 or later.
Open for you: the cut in STATE.md (one list of kinds of house for the speed sweep and the setup tests; a house that commands a device; what is written compared with the plan; what stands on the devices after Off and unload; a night that finishes). Take the CPU seconds again on your quiet machine before you set any shard. A generated house that is refused is a finding about the house or about the program: say which.
When your own runs are in: freeze the head, `Fix done: <40-hex>`, end.

If check scopes (prepr step 3f10) refuses D5 s2, take dev/audit/config/scopes.json's lines byte-identical from 69b4891c (handoff/r12-fix-4843-scope); make no other scope edit. tests/features.py has about 30 text units left in its scope: put new checks and comments into the features_* files.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


HELPERS (binding): start no Sonnet, Opus or Fable helper; Haiku helpers only, for lists and look-ups. Judgement, and reading a text area whole, stay yours. If the work does not fit, say so in RESULT.md, never thin it out.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `fix-r13-owner-setup-tests-c`