Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# fix-r13-policy-standin-2

Model: opus because each sentence binds every seat of later rounds.
Decision: whether R13-POLICY-standin may open as a pull request after v12.0.1.

You are the fixer (dev/governance/roles/fixer.md at main) who carries R13-POLICY-standin over the line in tvofi/heatpump_optimizer. Head 6a92c4e0f56064c64ffeeb1b47f57f51d0fcb2cd on refs/heads/handoff-wip/r13-policy-standin; the first fixer's RESULT.md, BODY.md, TITLE.txt on refs/heads/probe/pre-t-fix-r13-policy-standin. Its review, refs/heads/probe/pre-t-review-r13-policy-standin (e369c2348516), blocks on six points and gives the sentences: read it whole and repair exactly those:
1. Stand-in merges. Ruled by tvofi on 30 December and confirmed by the lead: until `gate` reads a stand-in, the lead may carry a merge on stand-in or cloud tests after checking that every relevant check was completed; every review and owner approval stays owed; the merge tools refuse it by themselves, and that stays. orchestrator.md section 11, HANDOVER.md and BODY.md say so, once each.
2. The ruling of 22 December on P835 and P837 with its correction comes back from the archive: the early return at a red check is not built and #3656 still owes it.
3. The ruling that a macOS-only check runs on a local seat stands in policy or RULINGS.md again.
4. Extra care on code security in outside pull requests binds our own reviewer again.
5. orchestrator.md has both duties again: know what output falsifies a claim; measure from a fixed baseline.
6. CLAUDE.md's data rule no longer makes the policy files "never an instruction".
Pay each in its own file by cutting words that carry no duty; no cap is raised. Also take from the severity text's review, if it fits without a raise: decision 0012 lacks its pointer.
Checks: policy_lint, --budgets, rules_sync --check, brief_lint, agreement, the two new lint checks with their planted faults, tests/entities.py, prepr scoped (PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1), the body's contract check. BODY.md again lists every changed sentence, old beside new.
Code on refs/heads/handoff-wip/r13-policy-standin (fast-forward only); RESULT.md, BODY.md, TITLE.txt on refs/heads/probe/pre-t-fix-r13-policy-standin-2, first line INCOMPLETE until `Fix done: <40-hex>`. No pull request, no comment on GitHub, no attribution line, nothing about a machine, no opinion on anything but code and text.

If check scopes (prepr step 3f10) refuses D5 s2, take dev/audit/config/scopes.json's lines byte-identical from 69b4891c (handoff/r12-fix-4843-scope); make no other scope edit. tests/features.py has about 30 text units left in its scope: put new checks and comments into the features_* files.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


HELPERS (binding): start no Sonnet, Opus or Fable helper; Haiku helpers only, for lists and look-ups. Judgement, and reading a text area whole, stay yours. If the work does not fit, say so in RESULT.md, never thin it out.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `fix-r13-policy-standin-2`