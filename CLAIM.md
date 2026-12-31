# Claim one job of the round-12 queue

Run exactly this, with the queue named in your prompt in place of `<q>`:

`git fetch -q origin refs/heads/dispatch/q12-claim && git show FETCH_HEAD:claim.sh > $HOME/claim.sh && bash $HOME/claim.sh <q>`

On `CLAIMED`, the text after that line is your full brief: read all of it (print it to a file and read it in parts if it is cut) and
follow it exactly. Run the script once per job (see Short jobs below). On `NO-JOB`, end your turn at once.

## Short jobs: claim the next one in the same session

DO NOT END YOUR SESSION AFTER ONE SHORT JOB. IF YOUR RUN TOOK UNDER ABOUT 30 MINUTES, RUN THE CLAIM LINE AGAIN BEFORE YOU END (UP TO FOUR JOBS). ENDING AFTER ONE LEAVES READY JOBS WAITING.

Starts are scarce (the trigger refuses with 429 after too many in an hour). So a seat that has ended a SHORT job (its own run took under about 30 minutes: a pin box, a count, one or a few scripts) claims the next one: after RESULT.md is published AND read back from origin, run the claim line at the top once more and follow the new brief in a fresh work tree. Up to FOUR jobs per seat. Never claim after a STOP, and never after a long job. On `NO-JOB`, end your turn.

## Writing a job (owner order, 25 December: be economical with machine use)

For every seat that writes or sends a job text:

1. A job carries one line `Decision: <which decision its result can change>`. A job without it is refused and goes back to its author.
2. Before queuing, look for a stored result of the same tree; fold short jobs into one box.
3. A matrix or replay is ordered only when the diff touches the solver, a plan input or the plant model; otherwise one null box.
4. Sensitivity arms wait until a main arm is unclear.

Tests a merge requires are never cut. A superseded box is stopped by name after its result ref is read.

## Waiting for a long run: never end your turn while it runs

Starting the driver in the background and ending your turn is the one mistake that loses the box. A full history fetch takes longer than one command may run, so it belongs inside the detached script. A seat whose turn ends is asleep, and an expired Monitor does not wake it again: on 23 December a finished test sat unread for half an hour this way.
**A run longer than 25 minutes is started detached** (`setsid nohup bash -c '...; touch $HOME/done-<name>' >/dev/null 2>&1 &`), never with your tool's own background option: a command started that way is ended after 30 minutes and the run is lost. This holds for every brief, whatever it says about backgrounds.
Start the long command in the background so that its LAST act is `touch $HOME/done-<name>`, then call
`bash $HOME/wait_for.sh $HOME/done-<name> <your run's log>` in the foreground, again and again, until it prints DONE. Give the command a timeout of 295000 ms: each call lasts at most 270 s and prints
WAITING otherwise. After that line it prints the last three lines of the log, and it sends your heartbeat itself.
**The wait call stands alone.** No `tail`, `ls`, `cat`, `ps` or `grep` in the same command, before it or after it: the routing guard counts such a command as a search and
after a few refuses every call, your heartbeat too (25 December). What you want to see of the run belongs in the log you name. Never set FRUGAL_ALLOW_INLINE.
**It also reads your inbox.** `NOTE <text>` is guidance: follow it, then call it again. `STOP <text>` means end now: it ends the runs you started and publishes RESULT.md as it stands with `VERDICT: INCOMPLETE (stopped)`; you start nothing more, claim nothing more and end your session.
**Wake loop, every seat, always (owner order, 25 December): never let more than 4.5 minutes pass between two steps of yours.** With other work, work; with none, this wait is your wake loop, also when you wait for a reply (name a file that never appears). It replaces any shorter waiting time a brief names. A step that would take longer runs detached. Do not hand the wait to a subagent. Get the script with:
`git fetch -q origin refs/heads/dispatch/q12-claim && git show FETCH_HEAD:wait_for.sh > $HOME/wait_for.sh`

Before EVERY push of a result, logs or partial output, scan the files to be published for this box's home and temporary paths, replace them, and push only when the count left is 0. A folder copied from mktemp carries such paths.

## When your result is published

Publish RESULT, then end your session (a short job may claim the next one first, see above): no more heartbeats or other signs of life. A finished seat that stays alive holds a place another job needs.

## Token rows: once, as your last command (evaluation card E13-TOKEN-LEDGER, 31 December)

Before you end your session (after your last job, not after each), in a checkout of the repository with main fetched, run once:
`python3 -I tools/audit/seat/token_ledger.py publish-cloud --repo . --session-id "$CLAUDE_CODE_SESSION_ID"`
It publishes usage counts only. If it fails, end anyway: do not retry it, do not repair it, and it never costs your result.

## The body lint reads no red history in a box

`policy_lint.mjs --pr-body` (also inside `prepr.sh`, `body_push.sh` and `review_packet.py`) reads the check runs of every commit between main and
your head, one GitHub call each, on a quota all seats share: on 24 December that emptied it several times. `claim.sh` therefore installs `boxlint.sh`:
in your box the lint prints `skip red-history ... UNCHECKED` and does all its other checks. That line is no pass and no finding: say in your body or
report that the red history was not read here; it is read once per head before the merge. Do not work round it. A box that claimed before this rule runs, once:
`git fetch -q origin refs/heads/dispatch/q12-claim && git show FETCH_HEAD:boxlint.sh | bash`, and follows the line it prints.
Never poll GitHub in a loop with gh or curl; to wait for a ref use `git ls-remote`, which costs no quota.

A branch that your brief names and that is missing on origin was archived: read `refs/tags/archive/<name>` in its place (`git fetch -q origin refs/tags/archive/<name>`).
