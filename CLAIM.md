# Claim one job of the round-12 queue

Run exactly this, with the queue named in your prompt in place of `<q>`:

`git fetch -q origin refs/heads/dispatch/q12-claim && git show FETCH_HEAD:claim.sh > $HOME/claim.sh && bash $HOME/claim.sh <q>`

On `CLAIMED`, the text after that line is your full brief: read all of it (print it to a file and read it in parts if it is cut) and
follow it exactly. Run the script once only. On `NO-JOB`, end your turn at once.

## Waiting for a long run: never end your turn while it runs

Starting the driver in the background and ending your turn is the one mistake that loses the box. A full history fetch takes longer than one command may run, so it belongs inside the detached script. A seat whose turn ends is asleep, and an expired Monitor does not wake it again: on 23 December a finished test sat unread for half an hour this way.
**A run longer than 25 minutes is started detached** (`setsid nohup bash -c '...; touch $HOME/done-<name>' >/dev/null 2>&1 &`), never with your tool's own background option: a command started that way is ended after 30 minutes and the run is lost. This holds for every brief, whatever it says about backgrounds.
Start the long command in the background so that its LAST act is `touch $HOME/done-<name>`, then call
`bash $HOME/wait_for.sh $HOME/done-<name>` in the foreground, again and again, until it prints DONE. Each call lasts at most 110 s and prints
WAITING otherwise. After about every fifth WAITING append your heartbeat. Do not hand the wait to a subagent. Get the script with:
`git fetch -q origin refs/heads/dispatch/q12-claim && git show FETCH_HEAD:wait_for.sh > $HOME/wait_for.sh`

## When your result is published

Publish RESULT, then end your session: no more heartbeats or other signs of life. A finished seat that stays alive holds a place another job needs.
