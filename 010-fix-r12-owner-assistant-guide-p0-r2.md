Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# fix-r12-owner-assistant-guide-p0-r2

Model: sonnet because the test is spelled out.
Decision: whether part 0 of the assistant guide can enter a batch.

tvofi/heatpump_optimizer. Call the owner tvofi. Post your comms INIT line first. `git fetch --unshallow --tags origin`. Pin identity as above; export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1 before any push. No pull request. No home paths or account names.

Base: 06f04a4fbeb2d11f82e17c71f0d383c0f0a9b6a0 (handoff/r12-owner-assistant-guide-p0). The review blocked it, mutation-vacuous: refs/heads/probe/pre-owner-assistant-guide-p0-06f04a4f-local, verdict.md. Do:
1. Add one check in tests/assistant.py through async_step_assistant_setup_ai_task with a text under 12288 characters whose prompt is over the cap ("å" * 6000): `assistant_notes_too_long` on the description field and nothing sent. Show it red with the `raise DescriptionTooLong(str(err)) from err` replaced by a bare `raise`, green with it.
2. Note 2: a check that a description with a link is sent cleaned, shown red with the cleaning removed.
3. Note 3: the docstring says "No length cut", not "nothing is cut". Note 4: the body's Red checks section names the unpinned sites or drops the pointer. Note 5: #4898 is not this item: take that reference out of the body.
No production behaviour changes. Run tests/assistant.py alone (PYTHONPATH=tests/hastub). Push to refs/heads/handoff/r12-owner-assistant-guide-p0 with the body by tools/audit/seat/body_push.sh. DONE with head40, then end.

If check scopes (prepr step 3f10) refuses D5 s2, take dev/audit/config/scopes.json's lines byte-identical from 69b4891c (handoff/r12-fix-4843-scope); make no other scope edit. tests/features.py has about 30 text units left in its scope: put new checks and comments into the features_* files.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `fix-r12-owner-assistant-guide-p0-r2`