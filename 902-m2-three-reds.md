Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# m2-three-reds

Model: opus because one of the three may be a fault in stored learning, where a wrong repair is silent.
Decision: the last commit before the late-repairs merge.

tvofi/heatpump_optimizer, full history (`git fetch -q --unshallow --tags origin`). Head: 960fe257160de808328b51f3c9435e398dc3452e on refs/heads/handoff-wip/r12-m2-final-complete. No pull request. v12.0.0 waits for this merge: push each repair as soon as it is proven.
Three checks of tests/features.py are red (3 of 6440, seen at 334ce79f4b, refs/heads/probe/pre-t-m2-final-alt 40520781b5):
1. "a learners reset drops every learned key...": left behind is ('thermal_learning', 'buffer_tank_volume_anchor'). Is it a learned value a reset must drop, or a setting that must stay so that a standing-loss rate the owner has set by hand survives (84d8744ef7, _buffer_load_key)? What does a user see after the reset, a restart, and a changed volume? Repair the product or the check, whichever is wrong, and say why; the hand-set rate survives every one of these cases.
2. "without the probe the entry is invalid and the requirement says why": the wording changed to 'a wood-tank probe (top or bottom)'. If the new text is true, the check follows it.
3. "registry (d): a pass that restores nothing does not save the store...": trace the cause, with the commit that brought it (bisect 3321d46ddb..960fe257160de808328b51f3c9435e398dc3452e and main dfbf802919). A needless save each pass wears a small computer's card: if the product does that, repair the product.
Each repair: red before, green after, and for a product line a mutant that dies. Then tests/features.py, guard_pins.py, features_model.py, comment_ratchet.py, structure.py whole, side by side: exact rc and last line. Raise no budget.
Your result refs are exactly refs/heads/handoff-wip/r12-m2-three-reds (commits on 960fe257160de808328b51f3c9435e398dc3452e, no other history) and refs/heads/probe/pre-t-m2-three-reds (RESULT.md, first line INCOMPLETE until done).


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `m2-three-reds`