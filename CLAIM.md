# Claim one job of the round-12 queue

Run exactly this, with the queue named in your prompt in place of `<q>`:

`git fetch -q origin refs/heads/dispatch/q12-claim && git show FETCH_HEAD:claim.sh > $HOME/claim.sh && bash $HOME/claim.sh <q>`

On `CLAIMED`, the text after that line is your full brief: read all of it (print it to a file and read it in parts if it is cut) and
follow it exactly. Run the script once only. On `NO-JOB`, end your turn at once.
