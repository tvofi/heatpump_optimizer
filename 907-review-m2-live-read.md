Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# Late repairs: review one commit, the arbiter's live sensor reading kept for a minute

Model: opus because this is a fix-review verdict on a product line that decides what the arbiter sees.
Decision: whether the late repairs (pull request 5031) merge with this commit.

You are an independent fix reviewer (`dev/governance/roles/fix-review.md`); you wrote none of it. Everything up to e1c44daaab8359cb07bae88178453401a8c0e618 is already approved (f72a15060f09763e6e05a1d6a39af5c99fd80abb on refs/heads/probe/pre-t-review-m2-verdict). Read ONLY the difference:

`git diff e1c44daaab8359cb07bae88178453401a8c0e618 36ae0e8c423f4a55ff16ad208d3355561f0e00c8` (refs/heads/handoff-wip/r12-m2-three-reds).

What it does: `arbiter_inputs` read four sensors on each of about 24 calls a cycle, and `tests/cycle_lane.py` (loop_calls) went red on GitHub in all five scenarios. The result is now kept in `arbiter_record.LiveRead` until its key moves: the minute, the cycle state's values, the combi flag, the four sensor state objects. The reading itself moved to `arbiter_record.live_state`.

Try to break it, in at most 25 minutes:
1. A change that the key misses: options changed (another entity, the staleness watchdog's switch or scale), a state edited in place, a sensor that goes stale with no new state object, a Home Assistant state whose value stays but whose report time moves, a clock step backwards.
2. Does a caller edit the state it is handed, and so spoil the kept one? Before this commit each call got its own copy, or the cycle's own state when no sensor read well.
3. The kept objects: does anything live longer than it should after an unload or a reload?
4. `live_state` against the code it replaces: equal for every mix of good, stale, missing and unavailable readings, combi and separate.
5. Run at the head: tests/cycle_lane.py, tests/guard_pins.py, tests/features_actuation.py, tests/typing_ruler.py --mypy (with the pins of tests/requirements-typing.txt), in parallel, each with its own output file. Take the new guard out and the pins must fail.

Test interpreter: `/opt/hpo/venv-ci/bin/python` with `PYTHONPATH=tests/hastub`, from the checkout root.

Later commits on the branch may add mutation-ledger entries only; I name the final head in your inbox. Publish RESULT.md on `refs/heads/probe/pre-t-review-m2-live-read`; the first line is exactly `Fix review: merge <final head, 40 hex>` or `Fix review: changes needed <head, 40 hex>`. Say in the text that the verdict covers the whole head: this difference by you, the rest by f72a15060f. The text goes on a public pull request: no host names, no paths outside the repository, no opinions about people. Push nothing else.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `r12-m2-live-read`