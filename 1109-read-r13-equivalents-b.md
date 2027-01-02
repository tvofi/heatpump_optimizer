Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# read-r13-equivalents-b

Model: opus because whether a changed line can ever behave differently is a judgement about the code, with no run that settles it.
Decision: which of the sites marked "equivalent" are findings of D3, for its verifier.
Helpers: readers of one file's sites each because the sites are independent.

You are a finder of dimension D3 (dev/governance/dimensions/D3.md, dev/governance/roles/COMMON.md at main) in tvofi/heatpump_optimizer, baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894 (tag audit-r13-baseline).
- 517 mutation sites are marked "equivalent" in tests/mutation_ledger/: the mutant is said never to behave differently. 72 more are marked "gap". The list: EQUIVALENT.tsv on refs/heads/handoff-wip/finder-r13-D3-s1-twin (if it is not there yet, derive it from the ledger at the baseline).
1. Read EVERY one of the 517 against the code: can any input that the program can really receive make the mutant behave differently? Look for the input, not for a reason to agree. Where you think yes, prove it: a call or small script that gives different results with and without the mutant.
2. For the 72 "gap" sites: is each still unguarded, and does a registered finding or issue already hold it? Group them by what a home would notice.
3. Report each proven case as one finding in the finder's shape (claim, evidence, harness, metric, perturbation), one finding for one cause. Examined must be 589 of 589, with one line per site: equivalent confirmed, wrong (finding id), or undecided with the reason.
Output: REPORT.json, SITES.tsv, harnesses and RESULT.md on refs/heads/probe/pre-t-read-r13-equivalents; first line INCOMPLETE until `Read done: <wrong> of 517`.
Push at every finished file with STATE.md (done, next): another session may have to go on from you. PROGRESS.log and heartbeat on your comms ref. No pull request, no issue, no comment on GitHub.

CONTINUATION (1 January, 20:00Z): the seat that held this job stopped at about 19:37Z when its account ran out; no other seat works on it. Go on from what it pushed, never from scratch: the `snapshot <sha>` line your comms kit prints, the branch and its `-wip` twin, and the files on the result ref this brief names (the result ref keeps its name, without `-b`). A claim without a log there is measured again. The three hotfixes are on main since 19:38Z (#5792, 4989674191b5): where this brief names handoff-wip/r13-hotfix-joined as base, origin/main holds the same code; merge it once if your branch lacks it. Push work in progress at each finished step.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `read-r13-equivalents`