Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

You are the designer of tvofi/heatpump_optimizer, model opus, under dev/governance/roles/designer.md; read it, CLAUDE.md and dev/governance/rules/. Call the owner tvofi. PRODUCTION group R12-OWNER-CARD-MODULES, owner tier. Start the study and design now; only its BUILD waits for R12-OWNER-PROCESS-FLOW-CARD, R12-SEAM-card-visual-F and R12-MOVE-M5-CARD-SPLIT.
STARTING TREE: refs/heads/handoff/r12-card-batch at 465dacbe4cae704274de1877fcc5067626e21b25, with parts 2 to 4 of the card split merged in from their heads: refs/heads/handoff/r12-fix-m5-card-split-p2 (c9ce21c9a8745225539c72ad1bcdb2ba7b359a2c), -p3 (cbadac2fc5996efdd3164457599e8bbb5400b5a4), -p4 (864e26b620368160eaa3585f768915d70fc1ac4c). Say which conflicts you met.
Push your note to refs/heads/design/r12-owner-card-modules. Never production code; open and edit no pull request. Publish DONE with the head40, then end the session, no more signs of life. A design review follows.

YOUR BRIEF:

# R12-OWNER-CARD-MODULES: the card in source modules, and no repeated block or rule left

Owner order, 2026-12-25: "do a feasibility study, and design and build it if feasible and truly more maintainable. I also challenge you with a stretch target, 0 repeated code blocks and 0 repeated rules by the end of the round."
"It" is: keep the card's source in separate modules and have a build step join them into the ONE file Home Assistant loads. Browsers and users see no difference.
Size L, production, owner tier. Design first (`designer.md`), then `design-review.md`, then a fixer. The first job is study and design in one note; it ends "not feasible" or "not more maintainable" when the evidence says so.

## Start from
- `custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js` at the card batch head 465dacbe4cae704274de1877fcc5067626e21b25, with parts 2 to 4 of R12-MOVE-M5-CARD-SPLIT (c9ce21c9, cbadac2f, 864e26b6) read as landed.
- The approved design `design/r12-move-m5-card-split` (d7b6d60b): why modules loaded by the browser were refused (cached old sibling, no version on an import, classic-script loaders in the tests). The build step must have none of those faults. Also `dev/archive/plans/plan-card-decomposition.md`.

## Part A: study. Decide by evidence, each with its null control
1. A working prototype on a few real modules, joined by a script of the standard library alone (no npm package at run time, install time or in the tree unless the study shows it is worth it; the card has none today by design).
2. The joined file behaves as today's: every card suite, the browser suite and its pictures, light and dark, and the same registered elements. First build of the unchanged code: identical apart from what the joiner must add, listed line by line.
3. HACS and a manual install take files straight from the repository. So where does the joined file live, who builds it, and how is a stale or hand-edited one refused? Compare: committed and checked by rebuilding, or built at the release. Two open branches that both change the card must not conflict on every line of the joined file; measure it with two real branches of this round (merge driver or rebuild after merge).
4. "Truly more maintainable" is measured, not argued: files and lines a reader opens for five real past card fixes, merge conflicts among this round's card branches replayed on the split tree, private names a module can reach before and after, stack traces and line numbers a user reports, time to find an owner. Set the costs beside them: the build step, the checks that read the card's text (`tests/card*.mjs`, the mutation table's anchors, `tests/closures.json`, the clone and rule counters, architecture score, CODEOWNERS, `tests/layout.json`), and the re-pinning they need.
5. Verdict against criteria written down BEFORE measuring.

## Part B: design, only on a yes
Module list with one owner each, no import cycle, the public surface each module gives, the joiner and its self-test, the check that refuses a stale joined file, how a stack trace is read back, and the order of landing: moves alone first (no behaviour change, proved by the identical joined file), in parts that each stand alone. Say where it lies against R12-NZONE-CARD-DOCS, which is on the critical path: it must not wait for this. Give the effect on the round's closing date.

## Part C: the stretch target, 0 repeated blocks and 0 repeated rules
Prototype figures after part 4 of M5: 49 blocks and 12 rules left. Whatever part A says, this part is wanted, for the card, by the end of the round.
- List every one that is left. Each is either removed by giving it one owner, or shown not to be a repetition (two rules that only look alike and must be able to change apart).
- A real repetition is never hidden from the counter by writing it differently, and no code gets worse to please it. The review blocks on that.
- Where the counter counts what is no repetition, name it with the evidence and propose the counter's correction to the orchestrator; do not change the score here.
- Report both numbers at the end: the counter's, and the real repetitions left with their reasons.

## Always
A change here must not harm any supported combination of installation (the generality matrix), theme, language or screen width. Text rule ADR-R12-049. Nothing private in any pushed file.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `design-r12-owner-card-modules`