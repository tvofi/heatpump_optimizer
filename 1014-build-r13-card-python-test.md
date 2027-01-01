Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# build-r13-card-python-test
Model: opus because it decides which card values are the program's own facts and repairs the ones that disagree.
Decision: whether the comparison of the card with the Python code goes to review.

tvofi approved this test on 31 December ("Agree all 4", about the study `RESULT.md` on `refs/heads/handoff/r12-single-source`, `6079e67ba6608a4a7a976bf7f0ff5e29f6b25de5`; read its sections 3, 6 and 8).
Build, on a branch from `origin/main`:
1. A test beside the one that compares the service form with the options (`tests/features_surface.py`, about line 6140, the pattern to copy). It reads the card's own source and compares with the Python code and `services.yaml`: the limits and steps of each slider and number field, each fallback value typed in the card for an attribute, and each attribute name the card reads against what the integration publishes. It lists the candidates itself from the source; a value it cannot place is a failure that names the line, never a skip. Prefer that to a hand-written list.
2. A name read but published by nobody (`zones`, `zone_forecast`) is declared in one place with its reason and owner group R13-NZONE-FULL-MODEL. The declaration fails when the name becomes published.
3. The disagreements the test finds in the card are repaired in the same change, the card taking the program's value: the day comfort slider ends at 24 and the settings at 26; the quiet-mode step is 0.01 against 0.05. Prefer that the card reads the limit from what the integration already publishes, if it does; otherwise the literal equals the constant and the test holds them together. No new sensor or attribute for it. A repair that needs more than the card is not made: name it.
4. The card's look does not change: no style, layout or text edit. Update the card fixtures by the project's own way (`dev/governance/rules/claim-files.md`).
Failing test first: show it red on main for the slider and the step, green after. Null control: a card with equal values passes; a planted wrong limit, a wrong fallback and an unknown attribute name each fail and name the line. Run the tests the diff selects, the structure budgets and the closure checks; no budget raise.
Commit without attribution lines, as hpo-fixer. Push to `refs/heads/handoff-wip/r13-card-python-test`. Report on `refs/heads/probe/pre-t-build-r13-card-python-test`: `RESULT.md` with the commit, the list the test compares, each disagreement found and what became of it, commands and output, what was not run; and `BODY.md` with the headings of `.github/PULL_REQUEST_TEMPLATE.md`. Open no pull request.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `build`