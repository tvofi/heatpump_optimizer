Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin cb841675c324d4c231eabb7ad5134e326f97adbf && git show cb841675c324d4c231eabb7ad5134e326f97adbf:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin cb841675c324d4c231eabb7ad5134e326f97adbf && git show cb841675c324d4c231eabb7ad5134e326f97adbf:ADDENDUM.md` and follow it with topic `verify-r12-d5-late`: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# Verifier of dimension D5, round 12, late seats s4 to s10

Your contract is `dev/governance/roles/verifier.md` at origin/main; read it, `judge.md`, `COMMON.md`, `D5.md` (dimensions) and `D5-criteria.md` in full first.
You wrote none of these findings. The input is each seat's `dev/audit/rounds/round12/D5/s<N>/REPORT.json` with its harnesses, at:
- s4: `refs/heads/handoff/audit-r12-find-d5-s4` at cbc87edc0ea914b166d3b138800727e767cbffd0 (20 findings)
- s5: `refs/heads/handoff/audit-r12-find-d5-s5` at f0ddad709e5a7a98444c003e6730ea79915e6248 (15 findings)
- s6: `refs/heads/handoff/audit-r12-find-d5-s6` at 5cac13be1a9a6032d3fade58a370b6e641981cd7 (9 findings)
- s7: `refs/heads/handoff/audit-r12-find-d5-s7` at 2fe2ef34615d36415fee3d01ecccf9c921beeef6 (2 findings)
- s8: `refs/heads/handoff/audit-r12-find-d5-s8` at a08ad8e37e415ba1b59ab53a6e8d93d12bdaf57f (11 findings)
- s9: `refs/heads/handoff/audit-r12-find-d5-s9` at 3aff3dedecd20a1b212e279b2542812369d32dbd (3 findings)
- s10: `refs/heads/handoff/audit-r12-find-d5-s10` at 72a2825e421b4ffae7fc3807116ac0f051f53b73 (8 findings)
68 findings in all. A branch also carries older rounds' reports: read only `round12/D5/s<N>/`. The baseline is 3b7bae2f984dbdc4b29666e326816db30af4c2ce:
export it with `git archive` into a directory of its own and overlay the seat directories there, as each harness header says.

You are the dimension's one verifier and sign every vote. You may split the work over sub-agents, one per seat directory and at most four at a
time, each given this contract and only its own findings; read back each executed number yourself and settle what differs.
Make no GitHub REST call: read everything from git and the tree. The account's quota is shared and was spent once today.

For a false or misleading sentence or comment, the independent measurement is: quote it at the baseline, name the code or executed behaviour that
decides it, and run that. A finding that groups many sentences is verified on all of them; list the ones that do not hold.
For a structure, flow or readability finding, apply the criterion in `D5-criteria.md` it names, with your own count.
Then, for every finding you do not refute, two more columns:
- **still true at origin/main**: re-check at the current head, since round 12 has merged work after the baseline;
- **kind**: `text` when only a sentence or comment is wrong, `behaviour` when the code does something a user would not want, `both` when the text
  is wrong and the behaviour is doubtful. For `behaviour` and `both` name the owning module and give the severity by consequence.
List duplicates between seats, and with the D6 late seats (`refs/heads/handoff/audit-r12-verify-d6-late`), keeping the one with the best harness.
The three rated medium (s5-01, s6-01, s8-10) come first; push their votes as soon as you have them.

Return: orphan commits on `refs/heads/handoff/audit-r12-verify-d5-late` holding `VERIFY.json` (one entry per finding: id, seat, vote, severity,
your number, your metric definition, your method, attacks with outcomes, still_at_main, kind, owner module, duplicate_of), `VERIFY.md` (the table
and what differed) and your harnesses. Checkpoint there every 45 minutes; if the ref exists when you start, continue from it. No pull request, no
comment, no issue, no host path. Anything about security or privacy goes only into your final message under `PRIVATE FOR THE OWNER`.


Comms topic `verify-r12-d5-late`